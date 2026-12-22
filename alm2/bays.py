"""bays: exact clash check between the stores of DIFFERENT internal-bay positions (TASK_354 A) -> build/bays/<aircraft>.json.

Bay stations (`bay` true, not sonobuoy chutes) are exempt from the geometry check (check.py): their stores hide inside the
fuselage, so nothing ever compared two bay positions.  On some aircraft the positions overlap: the J-35's PL-15 at B10 passes
through the LS-6 250 at B3, the LS-6 250 at B4 through every store at B8 (the mod's intent: each bay half carries missiles OR
bombs).  This pass places every store a bay position can carry - each stock option (every store of its year table) and each
offered count entry of its families (every version the station takes, bay subsets included) - as PIECES (one placed store,
rack container or round; key = store geometry + game station + position + rotation) and measures every pair of pieces of two
different bay positions exactly (geo.tri_contacts: an edge of one crosses a triangle of the other; plus full containment, a
piece whose center lies inside the other's closed surface).  It also measures every piece against the optional sub-models
(racks, launchers, doors) whose part rule another bay position's option shows.

build (into_sheet, before layout.apply so the blocking fix sees the result): two arrangements of different positions clash
when any of their pieces touch (any version: the worst case, as on the wings) - unless every touching piece pair also touches in a
pair of options a stock loadout carries together (the stock is the baseline: a subset of a stock-carried load never clashes more
than the load itself; versions of one family on the same placement count alike):
  * stock option x stock option -> a `conflicts` row, kind `overlap` (or `part` for a part a position's option shows),
    `enforce` true; `in_stock` = the stock loadouts that carry both, then `enforce` false with override
    `a stock loadout carries both`;
  * a generated count entry (source not `stock`) -> its `clears` ({station, option} for a stock option of the other position,
    {station, family, count} for a generated entry, both ways);
  * layout.fix_blocking then drops / unenforces relations that a stock loadout (or its mirror image) carries at game-station
    level and adds missing mirror relations, exactly as for the wings.
Positions of one stack column (layout.bay.columns) load together by the column rule; a clash between two levels of one
column is listed (build/bay_check.json `column_clashes`) and written like any other relation."""
import hashlib
import json
import os
import time

import numpy as np

from . import config, geo, layers as layers_mod, mesh, meshsig, scan

VERSION = 1
U = config.UNIT_M


def bay_stations(sheet):
    return [st for st in sheet["stations"] if st.get("bay") and st.get("kind") != "buoy"]


def _gst(ac, k, j):
    w = next(w for w in ac["weapon_systems"] if w["index"] == k)
    return w, next(s for s in w["stations"] if s["index"] == j)


def _key(stores, store, k, j, pos, rot):
    s = stores.get(store) or {}
    g = hashlib.sha1(json.dumps([s.get("model"), s.get("layer") if ".obj" in str(s.get("model")) else ""],
                                sort_keys=True).encode()).hexdigest()[:10]
    return "%s|%d.%d|%s|%s" % (g, k, j, ",".join("%.6f" % (float(c) + 0.0) for c in pos), ",".join("%.2f" % (float(c) + 0.0) for c in rot))


def _store_pieces(stores, store, k, j, pos, rot):
    """A store placed at pos / rot (game units / degrees): itself and, for a container with rounds, each round."""
    out = [(store, np.asarray(pos, float), np.asarray(rot, float))]
    s = stores.get(store)
    if s and s.get("round") and s.get("attachments"):
        for att in s["attachments"]:
            out.append((s["round"], np.asarray(pos, float) + np.asarray(att["position"], float), np.asarray(rot, float) + np.asarray(att["rotation"], float)))
    return out


def option_pieces(ac, stores, o):
    """[(key, store, pos, rot)] of every store of a stock option (each year-table entry)."""
    out = []
    for store in dict.fromkeys(v["store"] for v in o.get("variants", []) if v.get("store")):
        for pos, rot in geo.placements(ac, o["system"], o["station"], o.get("group", "")):
            for st, p, r in _store_pieces(stores, store, o["system"], o["station"], pos, rot):
                out.append((_key(stores, st, o["system"], o["station"], p, r), st, p, r))
    return out


def entry_pieces(ac, stores, e, versions):
    """[(key, store, pos, rot)] of a count entry for every version the station may load."""
    from . import counts as counts_mod
    k, j = e.get("system", 0), e.get("station", 0)
    if not k:
        return []
    w, gst = _gst(ac, k, j)
    arr = dict(e)
    arr.setdefault("unit_offset", [0.0, 0.0, 0.0])
    up, ur = list(arr.get("unit_positions") or []), list(arr.get("unit_rotations") or [])
    if len(ur) < len(up):                   # fewer rotations than positions: the last one repeats (as the game reads a group)
        ur += [ur[-1] if ur else [0.0, 0.0, 0.0]] * (len(up) - len(ur))
    arr["unit_positions"], arr["unit_rotations"] = up, ur
    if arr.get("mount") == "container" and arr.get("group"):
        g = counts_mod._group(w, arr["group"])
        if g is not None and g["positions"]:
            arr = counts_mod.place_by_group(arr, w, arr["group"])
    out = []
    if arr.get("mount") == "container":
        base, crot = counts_mod.container_place(gst, arr)
        if arr.get("container"):
            out.append((arr["container"], base, crot))
        for v in versions:
            for p, r in counts_mod.world_points(gst, arr):
                out.append((v, p, r))
    elif arr.get("container"):                # a stock container placed by a multi-position group: the stock value only
        for p, r in counts_mod.world_points(gst, arr):
            out.extend(_store_pieces(stores, arr["container"], k, j, p, r))
    else:
        for v in versions:
            for p, r in counts_mod.world_points(gst, arr):
                out.extend(_store_pieces(stores, v, k, j, p, r))
    return [(_key(stores, st, k, j, p, r), st, p, r) for st, p, r in out]


def arrangements(ac, stores, sheet):
    """{station id: [(kind, ref, [piece keys])]}: kind "o" (stock option, ref = option id) or "e" (generated count entry,
    ref = (family, count)); and {key: (store, pos, rot, station id)} of every piece."""
    arrs, pieces = {}, {}
    for st in bay_stations(sheet):
        lst = []
        for o in st["options"][1:]:
            ps = option_pieces(ac, stores, o)
            lst.append(("o", o["id"], sorted({p[0] for p in ps})))
            for key, s_, p, r in ps:
                pieces.setdefault(key, (s_, p, r, st["id"]))
        for f in st.get("families") or []:
            for e in f.get("counts") or []:
                if not e.get("offered") or e.get("source") == "stock":
                    continue                    # a stock entry is its option's arrangement (conflict rows cover it)
                ps = entry_pieces(ac, stores, e, f.get("versions") or [f.get("default", "")])
                lst.append(("e", (f["family"], e["count"]), sorted({p[0] for p in ps})))
                for key, s_, p, r in ps:
                    pieces.setdefault(key, (s_, p, r, st["id"]))
        arrs[st["id"]] = lst
    return arrs, pieces


def part_rules(sheet):
    """Part rules whose shown_when names a bay station: {part name: rule}."""
    ids = {st["id"] for st in bay_stations(sheet)}
    return {r["name"]: r for r in sheet.get("parts", []) if any(c["station"] in ids for c in r.get("shown_when", []))}


def signature(ac, sheet, stores):
    arrs, pieces = arrangements(ac, stores, sheet)
    used = sorted({v[0] for v in pieces.values()})
    blob = json.dumps([VERSION, ac["model"], ac["submodels"],
                       [{k: w[k] for k in ("index", "stations", "groups")} for w in ac["weapon_systems"] if w["hardpoint"]],
                       sorted((k, v[3]) for k, v in pieces.items()),
                       [(n, (stores.get(n) or {}).get("model"), (stores.get(n) or {}).get("attachments"), (stores.get(n) or {}).get("round")) for n in used],
                       sorted((n, r.get("shown_when")) for n, r in part_rules(sheet).items())]
                      + meshsig.element(ac, stores, used), sort_keys=True, default=str)          # TASK_358
    return hashlib.sha1(blob.encode()).hexdigest()


def needed(sheet):
    """Worth measuring: two or more bay positions, or one bay position and a part rule another one shows."""
    return len(bay_stations(sheet)) >= 2


def measure(models, lib, ac, sheet, stores):
    arrs, pieces = arrangements(ac, stores, sheet)
    geom = {}
    for key, (store, p, r, sid) in pieces.items():
        g = lib.get(store)
        if g is None:
            continue
        T = g["tris"].astype(np.float64) @ mesh.euler(r).T + np.asarray(p, float) * U
        geom[key] = (T, T.reshape(-1, 3).min(axis=0), T.reshape(-1, 3).max(axis=0), sid)
    keys = sorted(geom)
    contacts = []
    for i, a in enumerate(keys):
        Ta, la, ha, sa = geom[a]
        for b in keys[i + 1:]:
            Tb, lb, hb, sb = geom[b]
            if sa == sb or (la > hb).any() or (lb > ha).any():
                continue
            n, _ = geo.tri_contacts(Ta, Tb)
            if not n:
                # full containment: the center of one inside the other's closed surface
                ca, cb = Ta.reshape(-1, 3).mean(axis=0), Tb.reshape(-1, 3).mean(axis=0)
                if (np.all((ca >= lb) & (ca <= hb)) and geo.parity_inside(ca, Tb, need=5)[0]) or \
                        (np.all((cb >= la) & (cb <= ha)) and geo.parity_inside(cb, Ta, need=5)[0]):
                    n = -1
            if n:
                contacts.append([a, b, int(n)])
    parts_out = []
    rules = part_rules(sheet)
    if rules:
        parts = {p["name"]: p for p in geo.assemble(models, ac, keep_optional=True)}
        for name in sorted(rules):
            if name not in parts or not len(parts[name]["tris"]):
                continue
            P = np.asarray(parts[name]["tris"], np.float64)
            lp, hp = P.reshape(-1, 3).min(axis=0), P.reshape(-1, 3).max(axis=0)
            for key in keys:
                T, l, h, _ = geom[key]
                if (l > hp).any() or (lp > h).any():
                    continue
                n, _ = geo.tri_contacts(T, P)
                if n:
                    parts_out.append([key, name, int(n)])
    return {"pieces": len(pieces), "measured": len(geom), "contacts": contacts, "parts": parts_out}


def run(only=None, budget=140, fresh=False, verbose=True):
    t0 = time.time()
    aircraft, stores = scan.load()
    out = os.path.join(config.BUILD, "bays")
    os.makedirs(out, exist_ok=True)
    models = lib = None
    done = left = 0
    for ac in aircraft:
        if only and ac["name"] not in only:
            continue
        sp = scan.step_sheet_path(ac["name"])          # TASK_358: an unarmed sheet as build merged into
        if not os.path.isfile(sp):
            continue
        with open(sp, encoding="utf-8") as fh:
            sheet = json.load(fh)
        if not needed(sheet):
            continue
        sig = signature(ac, sheet, stores)
        fp = os.path.join(out, ac["name"] + ".json")
        if not fresh and os.path.isfile(fp):
            with open(fp, encoding="utf-8") as fh:
                if json.load(fh).get("signature") == sig:
                    continue
        if time.time() - t0 > budget:
            left += 1
            continue
        if models is None:
            models = mesh.Models(layers_mod.open_layers())
            lib = geo.StoreLibrary(models, stores, config.SAMPLE_M)
        try:
            res = measure(models, lib, ac, sheet, stores)
        except MemoryError:
            raise
        except Exception as ex:
            res = {"pieces": 0, "measured": 0, "contacts": [], "parts": [], "error": repr(ex)}
        res.update(aircraft=ac["name"], version=VERSION, signature=sig)
        scan.dump(fp, res)
        done += 1
        if verbose:
            print("  %-28s %d pieces, %d contacts, %d part contacts%s" % (ac["name"], res["measured"], len(res["contacts"]), len(res["parts"]),
                                                                      " ERROR " + res["error"] if res.get("error") else ""))
    print("bays: %d aircraft measured this run, %d left" % (done, left))
    return 2 if left else 0


def load(name):
    p = os.path.join(config.BUILD, "bays", name + ".json")
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


# ------------------------------------------------------------------ merge into a built sheet
def into_sheet(sheet, res, ac, stores):
    """Write the clashes between bay positions into the sheet (conflict rows, count-entry clears) -> summary for the build-wide
    report build/bay_check.json, or None when the sheet has nothing to check.  Call after the bay subsets exist (layout.add_bay_subsets) and before layout.apply."""
    bays = bay_stations(sheet)
    if len(bays) < 2:
        return None
    summary = {"positions": len(bays), "measured": bool(res), "pairs": 0, "conflicts": 0, "unenforced_stock": 0, "clears": 0,
               "part_conflicts": 0, "column_clashes": [], "relations": []}
    if not res:
        return summary
    arrs, _ = arrangements(ac, stores, sheet)
    touch = {}
    for a, b, _n in res.get("contacts", []):
        touch.setdefault(a, set()).add(b)
        touch.setdefault(b, set()).add(a)
    ptouch = {}
    for key, part, _n in res.get("parts", []):
        ptouch.setdefault(key, set()).add(part)
    by_id = {st["id"]: st for st in sheet["stations"]}
    order = {st["id"]: st.get("order", i) for i, st in enumerate(sheet["stations"])}
    from . import layout as layout_mod
    from . import mirror as mirror_mod
    from .parts import cond_holds
    short = lambda sid: layout_mod.short_name(by_id[sid]["name"])
    stock = {}
    for pr in sheet.get("presets", []):
        ids = {(p["station"], p["option"]) for p in pr["picks"]}
        name = pr["name"] + ("@" + pr["nation"] if pr.get("nation") else "")
        for x in ids:
            stock.setdefault(x, []).append((ids, name))
    mstock = mirror_mod.stock_mirror_pairs(sheet)

    def carried(x, y):
        return sorted({nm for ids, nm in stock.get(x, []) if y in ids}) or (["mirror of a stock loadout"] if frozenset((x, y)) in mstock else [])
    index = {}
    for c in sheet.get("conflicts", []):
        index[(c["a"], c["a_option"], c["b"], c["b_option"])] = c
        index[(c["b"], c["b_option"], c["a"], c["a_option"])] = c
    entry_of = {}
    for st in bays:
        for f in st.get("families") or []:
            for e in f.get("counts") or []:
                if e.get("offered") and e.get("source") != "stock":
                    entry_of[(st["id"], f["family"], e["count"])] = e
    cols = {}
    for c in layout_mod.stack_columns(layout_mod.bay_positions(sheet, [st["id"] for st in bays])):
        for sid in c["stations"]:
            cols[sid] = c["id"]

    def add_clear(e, ref):
        lst = e.setdefault("clears", [])
        if ref not in lst:
            lst.append(ref)
            summary["clears"] += 1

    def conflict(A, a, B, b, kind, part=""):
        if (A["id"], a, B["id"], b) in index:
            c = index[(A["id"], a, B["id"], b)]
            if kind == "part" or c.get("kind") == "overlap":
                return
        ins = carried((A["id"], a), (B["id"], b))
        (sa, oa), (sb, ob) = ((A["id"], a), (B["id"], b)) if order[A["id"]] <= order[B["id"]] else ((B["id"], b), (A["id"], a))
        c = {"a": sa, "a_option": oa, "b": sb, "b_option": ob, "kind": kind, "distance_m": 0.0, "depth_m": 0.0, "in_stock": ins,
             "a_store": "", "b_store": "", "enforce": not ins, "override": "a stock loadout carries both" if ins else ""}
        if kind == "part":
            c["part"], c["island"] = part, ""
        sheet.setdefault("conflicts", []).append(c)
        index[(sa, oa, sb, ob)] = c
        index[(sb, ob, sa, oa)] = c
        summary["conflicts"] += 1
        if ins:
            summary["unenforced_stock"] += 1
    # the stock baseline at piece level: touching piece pairs of two bay options a stock loadout carries together; an
    # arrangement pair whose every touching piece pair is among them (a subset of a stock-carried load: B-52G M117 x5 next to
    # the stock x9) is no relation at all
    # (versions of one family on the same placement count alike, as everywhere else: a piece's slot = placement + family)
    fam_of = {(st["id"], o["id"]): o.get("family") or o["id"] for st in bays for o in st["options"][1:]}

    def slot(k, sid, kind, ref):
        return k.split("|", 1)[1] + "#" + (fam_of.get((sid, ref), ref) if kind == "o" else ref[0])
    opt_pieces = {(sid, ref): set(pk) for sid, lst in arrs.items() for kind, ref, pk in lst if kind == "o"}
    stock_touch = set()
    for pr in sheet.get("presets", []):
        picks = [(p["station"], p["option"]) for p in pr["picks"] if (p["station"], p["option"]) in opt_pieces]
        for x in range(len(picks)):
            for y in range(x + 1, len(picks)):
                if picks[x][0] == picks[y][0]:
                    continue
                for k1 in opt_pieces[picks[x]]:
                    for k2 in touch.get(k1, ()):
                        if k2 in opt_pieces[picks[y]]:
                            stock_touch.add(frozenset((slot(k1, picks[x][0], "o", picks[x][1]), slot(k2, picks[y][0], "o", picks[y][1]))))
    summary["covered_by_stock"] = 0
    # store against store
    for i, A in enumerate(bays):
        for B in bays[i + 1:]:
            for ka, ra, pa in arrs.get(A["id"], []):
                near = set().union(*(touch.get(k, set()) for k in pa)) if pa else set()
                if not near:
                    continue
                for kb, rb, pb in arrs.get(B["id"], []):
                    hits = {frozenset((slot(k1, A["id"], ka, ra), slot(k2, B["id"], kb, rb))) for k1 in pa for k2 in touch.get(k1, ()) if k2 in pb}
                    if not hits:
                        continue
                    if hits <= stock_touch and not (ka == "o" and kb == "o" and carried((A["id"], ra), (B["id"], rb))):
                        summary["covered_by_stock"] += 1
                        continue
                    summary["pairs"] += 1
                    la = ra if ka == "o" else "%s x%d" % ra
                    lb = rb if kb == "o" else "%s x%d" % rb
                    summary["relations"].append("%s %s | %s %s" % (short(A["id"]), la, short(B["id"]), lb))
                    if cols.get(A["id"]) and cols.get(A["id"]) == cols.get(B["id"]):
                        summary["column_clashes"].append("%s %s | %s %s" % (short(A["id"]), la, short(B["id"]), lb))
                    if ka == "o" and kb == "o":
                        conflict(A, ra, B, rb, "overlap")
                    elif ka == "e" and kb == "o":
                        add_clear(entry_of[(A["id"],) + ra], {"count": 0, "family": "", "option": rb, "station": B["id"]})
                    elif ka == "o" and kb == "e":
                        add_clear(entry_of[(B["id"],) + rb], {"count": 0, "family": "", "option": ra, "station": A["id"]})
                    else:
                        add_clear(entry_of[(A["id"],) + ra], {"count": rb[1], "family": rb[0], "option": "", "station": B["id"]})
                        add_clear(entry_of[(B["id"],) + rb], {"count": ra[1], "family": ra[0], "option": "", "station": A["id"]})
    # store against a part another position's option shows
    rules = part_rules(sheet)
    for A in bays:
        for ka, ra, pa in arrs.get(A["id"], []):
            hit = set().union(*(ptouch.get(k, set()) for k in pa)) if pa else set()
            for part in sorted(hit):
                r = rules.get(part)
                if r is None:
                    continue
                mine = by_id[A["id"]]
                own = ka == "o" and any(c["station"] == A["id"] and cond_holds(c, {A["id"]: next(o for o in mine["options"] if o["id"] == ra)})
                                        for c in r["shown_when"])
                if ka == "e":
                    e = entry_of[(A["id"],) + ra]
                    po = e.get("parts_option") or ""
                    po_o = next((o for o in mine["options"] if o["id"] == po), None)
                    own = po_o is not None and any(c["station"] == A["id"] and cond_holds(c, {A["id"]: po_o}) for c in r["shown_when"])
                if own:
                    continue                    # its own rack / launcher
                for B in bays:
                    if B is A:
                        continue
                    for b in B["options"][1:]:
                        if not any(c["station"] == B["id"] and cond_holds(c, {B["id"]: b}) for c in r["shown_when"]):
                            continue
                        summary["relations"].append("%s %s | %s %s [%s]" % (short(A["id"]), ra if ka == "o" else "%s x%d" % ra, short(B["id"]), b["id"], part))
                        if ka == "o":
                            conflict(A, ra, B, b["id"], "part", part)
                            summary["part_conflicts"] += 1
                        else:
                            add_clear(entry_of[(A["id"],) + ra], {"count": 0, "family": "", "option": b["id"], "station": B["id"]})
    summary["relations"] = sorted(set(summary["relations"]))
    summary["column_clashes"] = sorted(set(summary["column_clashes"]))
    summary["lifted"] = apply_lifts(sheet)
    return summary


def lift_overrides(aircraft, overrides=None):
    """overrides.json entries of kind `bay_conflict` (TASK_352 step 0) for this aircraft: bay clash rows a person lifted."""
    if overrides is None:
        from .check import load_overrides
        overrides = load_overrides()
    return [ov for ov in overrides if ov.get("kind") == "bay_conflict" and ov.get("aircraft") in ("*", aircraft)]


def apply_lifts(sheet, overrides=None):
    """Write the lifted bay clash rows unenforced: a `conflicts` row between {a, a_option} and {b, b_option} (either order) gets
    `enforce` false and the entry's reason in `override` (a stock-carried row keeps its own reason).  The rows are marked for
    layout.fix_blocking, which then never adds them back as the mirror of the other side (the marker is removed there).
    Returns the number of rows lifted."""
    ovs = lift_overrides(sheet.get("aircraft", ""), overrides)
    if not ovs:
        return 0
    n = 0
    for c in sheet.get("conflicts", []):
        pair = {(c["a"], c["a_option"]), (c["b"], c["b_option"])}
        for ov in ovs:
            if pair == {(ov.get("a", ""), ov.get("a_option", "")), (ov.get("b", ""), ov.get("b_option", ""))}:
                if c.get("enforce"):
                    c["enforce"] = False
                    c["override"] = ov.get("reason", "") or "overrides.json"
                    n += 1
                c["_lifted"] = True
                break
    return n
