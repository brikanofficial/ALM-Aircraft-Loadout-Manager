"""contacts: exact in-arrangement contacts (TASK_349, plugin 3.4.8) -> build/contacts/<aircraft>.json (resumable).

The geometry check (check.py) and the count tables (counts.py) measure stores with surface samples about 2 cm apart.  That cannot
see two thin parts passing through each other (fins, rails) and it leaves out the part a store hangs on (its carrier: launcher, rack,
pylon adapter) on purpose - a store touches its carrier.  This pass looks at every count-table entry that places 2 or more rounds
(stock groups and the generated arrangements) and measures, with triangle-against-triangle tests:
  * self: do the rounds of one arrangement intersect each other (any version the entry may load);
  * carrier: how deep the carrier sub-model sinks into a round (carrier sample points inside the round's closed surface; a rail
    sunk more than CARRIER_SINK_M into the body is clipping, a rail flush with it is the mount).
It also looks at every stock option against every optional sub-model that ANOTHER station's stores show (the part rules'
`shown_when`): a store that intersects such a part (F-4E: the side Maverick of the LAU-88 cuts through the MAU-12_LAU-7 shoulder
adapter that the inner shoulder Sidewinder shows) cannot share the aircraft with the stores that show it - conflict rows of kind
`part` (the geometry check only ever saw the parts of the option's own stock loadout).
build: a generated (non-stock) arrangement with a contact is not offered; a stock one stays as the game defines it and gets a note
`stock_rack_clips`; part contacts become `part` conflicts (stock loadouts that carry both keep them unenforced)."""
import hashlib
import json
import os
import time

import numpy as np

from . import config, geo, layers as layers_mod, mesh, meshsig, scan

VERSION = 1
CARRIER_SINK_M = 0.01      # a carrier rail sunk deeper than this into a round is clipping


def _signature(ac, sheet, stores, carriers):
    ents = []
    for st in sheet["stations"]:
        for f in st.get("families", []):
            for e in f.get("counts", []):
                if len(e.get("positions") or []) >= 2 and e.get("mount") != "container" and e.get("source") != "bay_subset":
                    ents.append((st["id"], f["family"], e["count"], e.get("group"), e.get("source_group"), e.get("positions"),
                                 [r["store"] for r in e.get("ready", [])]))
    used = sorted({s for x in ents for s in x[6]})
    prt = [(r["name"], r.get("shown_when")) for r in sheet.get("parts", [])]
    opts = [(st["id"], o["id"], o.get("group"), [v["store"] for v in o.get("variants", [])]) for st in sheet["stations"] for o in st["options"][1:]]
    from . import split
    blob = json.dumps([VERSION, ac["model"], ac["submodels"], [w for w in ac["weapon_systems"] if w["hardpoint"]], ents, carriers, prt, opts,
                       [(n, stores[n]["model"]) for n in used if stores.get(n)]] + split.side_signature(split.sheet_side_parts(sheet))
                      + meshsig.element(ac, stores, set(used) | {v for o in opts for v in o[3] if v}),     # TASK_358
                      sort_keys=True, default=str)
    return hashlib.sha1(blob.encode()).hexdigest()


def _carriers(name, sheet):
    """(station, group) -> carrier sub-model of the stock option that uses that group there (the geometry check's carrier_part)."""
    p = os.path.join(config.BUILD, "check", name + ".json")
    if not os.path.isfile(p):
        return {}
    with open(p, encoding="utf-8") as fh:
        chk = json.load(fh)
    opts = {(st["id"], o["id"]): o for st in sheet["stations"] for o in st["options"][1:]}
    out = {}
    for r in chk.get("airframe", []):
        o = opts.get((r["station"], r["option"]))
        if o is not None and r.get("carrier_part") and o.get("group"):
            cp = r["carrier_part"]
            out["%s|%s" % (r["station"], o["group"].lower())] = cp[:-2] if cp.endswith(("#L", "#R")) else cp   # a side half: its part
    return out


def place(lib, ac, system, station, group, positions, store):
    """Placed rounds of an arrangement: positions (1-based) of the group's own placements -> [(n,3,3) triangles, meters]."""
    plc = geo.placements(ac, system, station, group)
    out = []
    for p in positions:
        if not 1 <= p <= len(plc):
            return []
        pos, rot = plc[p - 1]
        g = lib.get(store)
        if g is None:
            return []
        R = mesh.euler(rot)
        out.append((g["tris"].astype(np.float64) @ R.T + pos * config.UNIT_M))
    return out


def part_rows(lib, ac, sheet, parts, carriers):
    """Stock options against the optional parts other stations' stores show: [{station, option, part, pairs, shown_by}]."""
    from . import split
    sides_of = set(split.sheet_side_parts(sheet))
    # a per-station split part (F-14 pallets) is left out; a side-split part is tested per half, or whole when its split needs the
    # plugin's GPU read-back (TASK_356: not in sides_of)
    rules = [r for r in sheet.get("parts", []) if r.get("shown_when") and (not r.get("split") or r["split"].get("by") == "side")]
    if not rules:
        return []
    from .parts import cond_holds
    sp = split.spec(sheet["aircraft"])
    side = {x["id"]: x.get("side", "C") for x in sheet["stations"]}
    rows = []
    for st in sheet["stations"]:
        if st.get("kind") in ("buoy", "bay"):
            continue

        def side_ok(sid, me=st["side"] if "side" in st else "C"):
            return me == "C" or side.get(sid, "C") in (me, "C")
        for o in st["options"][1:]:
            carrier = carriers.get("%s|%s" % (st["id"], (o.get("group") or "").lower()), "")
            stores_ = list(dict.fromkeys(v["store"] for v in o.get("variants", []) if v.get("store")))
            placed = None
            for r in rules:
                if r["name"] == carrier or (sp and r["name"] == sp[0]) or r["name"] not in parts or not len(parts[r["name"]]["tris"]):
                    continue
                if any(c["station"] == st["id"] and cond_holds(c, {st["id"]: o}) for c in r["shown_when"]):
                    continue        # the option shows the part itself: its own rack / adapter
                # stations of the store's own side (or the center) that show the part; a part both sides show (one mesh for both
                # pylons) is not blocked across the aircraft - listed as `other_side`
                if r["name"] in sides_of and all((r["name"] + split.SEP + sd) in parts for sd in split.SIDES):
                    # TASK_350: a side-split part is tested per half; a half is shown only by the stations of its own side
                    sts = split.side_stations(r, sheet["stations"])
                    tests = []
                    for sd in split.SIDES:
                        mine = sorted(x for x in sts[sd] if x != st["id"])
                        own_side = st.get("side", "C") in (sd, "C")
                        tests.append((r["name"] + split.SEP + sd, sd, mine if own_side else [], [] if own_side else mine))
                else:
                    by = sorted({c["station"] for c in r["shown_when"] if c["station"] != st["id"] and side_ok(c["station"])})
                    other = sorted({c["station"] for c in r["shown_when"] if c["station"] != st["id"] and not side_ok(c["station"])})
                    tests = [(r["name"], "", by, other)]
                for pname, half, by, other in tests:
                    if not by and not other:
                        continue
                    if placed is None:
                        placed = []
                        for store in stores_:
                            for inst in lib.instances(ac, {"store": store, "system": o["system"], "station": o["station"], "group": o.get("group", "")}):
                                for pc in inst["pieces"]:
                                    placed.append(np.asarray(pc["tris"], np.float64))
                    pt = np.asarray(parts[pname]["tris"], np.float64)
                    if not len(pt):
                        continue
                    n = sum(geo.tri_contacts(t, pt)[0] for t in placed)
                    if n:
                        row = {"station": st["id"], "option": o["id"], "part": r["name"], "pairs": int(n), "shown_by": by, "other_side": other}
                        if half:
                            row["half"] = half
                        rows.append(row)
    return rows


def contacts_for(models, lib, ac, sheet, carriers, parts=None):
    parts = parts if parts is not None else {p["name"]: p for p in geo.assemble(models, ac, keep_optional=True)}
    rows = []
    self_memo, placed_memo = {}, {}

    def rounds(system, station, grp, store):
        g = lib.get(store)
        if g is None:
            return None, []
        key = (system, station, grp.lower(), id(g))
        if key not in placed_memo:
            plc = geo.placements(ac, system, station, grp)
            placed_memo[key] = [(g["tris"].astype(np.float64) @ mesh.euler(rot).T + pos * config.UNIT_M) for pos, rot in plc]
        return id(g), placed_memo[key]

    for st in sheet["stations"]:
        if st.get("kind") == "buoy" or st.get("bay"):
            continue        # internal carriage: hidden in flight, exempt as in the geometry check
        sys_, stn = (st["members"][0]["system"], st["members"][0]["station"]) if st.get("members") else (0, 0)
        for f in st.get("families", []):
            for e in f.get("counts", []):
                pos = e.get("positions") or []
                if len(pos) < 2 or e.get("mount") == "container" or e.get("source") == "bay_subset":
                    continue        # bay subsets are added by layout.apply after the merge (in-memory subsets of a stock group)
                grp = e.get("group") or e.get("source_group") or ""
                if not grp:
                    continue
                system, station = e.get("system") or sys_, e.get("station") or stn
                stores = list(dict.fromkeys(r["store"] for r in e.get("ready", []) if r.get("store"))) or [f.get("default") or ""]
                self_pairs, worst_store = 0, ""
                carrier = carriers.get("%s|%s" % (st["id"], grp.lower()), "")
                seen = set()
                for store in stores:
                    if not store:
                        continue
                    gid, plc = rounds(system, station, grp, store)
                    if gid is None or gid in seen or any(not 1 <= p <= len(plc) for p in pos):
                        continue
                    seen.add(gid)
                    for i in range(len(pos)):
                        for j in range(i + 1, len(pos)):
                            k = (system, station, grp.lower(), gid, pos[i], pos[j])
                            if k not in self_memo:
                                self_memo[k] = geo.tri_contacts(plc[pos[i] - 1], plc[pos[j] - 1])[0]
                            if self_memo[k] > self_pairs:
                                self_pairs, worst_store = self_memo[k], store
                if self_pairs:
                    rows.append({"station": st["id"], "family": f["family"], "count": e["count"], "source": e.get("source", ""),
                                 "option": e.get("option", ""), "group": grp, "positions": pos, "self_pairs": self_pairs,
                                 "self_store": worst_store, "carrier": carrier,
                                 "clips": True})
    return rows


def run(only=None, budget=140, fresh=False, verbose=True):
    t0 = time.time()
    aircraft, stores = scan.load()
    out = os.path.join(config.BUILD, "contacts")
    os.makedirs(out, exist_ok=True)
    models = mesh.Models(layers_mod.open_layers())
    lib = geo.StoreLibrary(models, stores, config.SAMPLE_M)
    done = left = 0
    for ac in aircraft:
        if only and ac["name"] not in only:
            continue
        sp = scan.step_sheet_path(ac["name"])          # TASK_358: an unarmed sheet as build merged into
        if not os.path.isfile(sp):
            continue
        with open(sp, encoding="utf-8") as fh:
            sheet = json.load(fh)
        carriers = _carriers(ac["name"], sheet)
        sig = _signature(ac, sheet, stores, carriers)
        fp = os.path.join(out, ac["name"] + ".json")
        if not fresh and os.path.isfile(fp):
            with open(fp, encoding="utf-8") as fh:
                if json.load(fh).get("signature") == sig:
                    continue
        if time.time() - t0 > budget:
            left += 1
            continue
        try:
            from . import split
            parts = {p["name"]: p for p in split.split_sides(geo.assemble(models, ac, keep_optional=True), ac,
                                                             names=split.sheet_side_parts(sheet), keep_whole=True)[0]}
            rows = contacts_for(models, lib, ac, sheet, carriers, parts)
            res = {"aircraft": ac["name"], "version": VERSION, "signature": sig, "rows": rows,
                   "parts": part_rows(lib, ac, sheet, parts, carriers)}
        except MemoryError:
            raise
        except Exception as ex:
            res = {"aircraft": ac["name"], "version": VERSION, "signature": sig, "rows": [], "parts": [], "error": repr(ex)}
        scan.dump(fp, res)
        done += 1
        if verbose and (res["rows"] or res["parts"]):
            print("  %-28s %d arrangement(s) with contacts, %d part contact(s)" % (ac["name"], len(res["rows"]), len(res["parts"])))
    print("contacts: %d aircraft measured this run, %d left" % (done, left))
    return 2 if left else 0


def signature_for(ac, sheet, stores):
    """The signature `run` writes for this sheet: build compares it before merging (stale results are not merged)."""
    return _signature(ac, sheet, stores, _carriers(ac["name"], sheet))


def load(name):
    p = os.path.join(config.BUILD, "contacts", name + ".json")
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def _short(st):
    from .layout import short_name
    return short_name(st.get("name", "")) or st.get("id", "")


def part_overrides(overrides=None):
    """overrides.json entries of kind `part` (TASK_349c): part contacts a person declared false (model artifacts).
    {aircraft, kind: "part", part, stations, store, shown_by, reason, reviewed}: `stations` = sheet stations whose stores touch the
    part, `shown_by` = stations whose option shows it, `store` = ammunition file name; "" / [] = any."""
    if overrides is None:
        from .check import load_overrides
        overrides = load_overrides()
    return [ov for ov in overrides if ov.get("kind") == "part"]


def _override_reason(ovs, aircraft, S, o, part, T):
    stores = [v["store"] for v in o.get("variants", []) if v.get("store")] or [o.get("value", "").split("|")[0]]
    for ov in ovs:
        if ov.get("aircraft", "*") not in ("*", aircraft) or ov.get("part", "") not in ("", part):
            continue
        if ov.get("stations") and S["id"] not in ov["stations"]:
            continue
        if ov.get("shown_by") and T["id"] not in ov["shown_by"]:
            continue
        if ov.get("store") and ov["store"] not in stores:
            continue
        return ov.get("reason", "") or "overrides.json"
    return ""


def into_sheet(sheet, res, overrides=None):
    """Merge the contacts into a built sheet (before layout.apply, so the blocking fix sees the new rows) -> summary.
    overrides: overrides.json entries (None = read the file); a part contact an entry of kind `part` matches does not block: a new
    row is written with `enforce` false and the reason in `override`, a row the geometry check wrote is left as it is."""
    if not res:
        return None
    ovs = part_overrides(overrides)
    by_id = {st["id"]: st for st in sheet["stations"]}
    out = {"not_offered": [], "stock_clips": [], "part_conflicts": 0}
    for r in res.get("rows", []):
        if not r.get("clips"):
            continue
        st = by_id.get(r["station"])
        fam = next((f for f in (st or {}).get("families", []) if f["family"] == r["family"]), None)
        e = next((x for x in (fam or {}).get("counts", []) if x["count"] == r["count"] and x.get("positions") == r["positions"]), None)
        if e is None:
            continue
        if st is None or st.get("bay"):
            continue
        what = "its rounds intersect each other (%d triangle pairs)" % r["self_pairs"]
        if e.get("source") == "stock":
            sheet["notes"].append({"kind": "stock_rack_clips", "station": r["station"], "loadout": "",
                                   "detail": "%s x%d on %s: %s (the game's own rack positions; offered as stock defines it)" % (r["family"], r["count"], r["group"], what)})
            out["stock_clips"].append("%s %s x%d" % (_short(st), r["family"], r["count"]))
        elif e.get("offered", True):
            e["offered"] = False
            g = e.setdefault("geometry", {})
            g["status"] = "hit"
            g.setdefault("failed", []).append({"source": "contacts", "status": what})
            out["not_offered"].append("%s %s x%d" % (_short(st), r["family"], r["count"]))
    # part contacts -> `part` conflicts against every option that shows the part, when the showing station belongs to the same
    # pylon group (the pylon square and its side slots: an adapter / rail of the pylon cutting through a store on it); contacts
    # with parts shown by other groups are counted, not blocked (a decision for later)
    from .parts import cond_holds
    from . import layout as layout_mod
    mains, slot_of, _, _, _ = layout_mod.group(sheet)
    grp = {}
    for m in mains:
        g = {m["id"]} | {sid for sid, mid in slot_of.items() if mid == m["id"]}
        for x in g:
            grp[x] = g
    out["part_other_group"] = 0
    out["part_overridden"] = []
    rules = {r["name"]: r for r in sheet.get("parts", [])}
    stock = {}
    for pr in sheet.get("presets", []):
        ids = {(p["station"], p["option"]) for p in pr["picks"]}
        for x in ids:
            stock.setdefault(x, []).append(ids)
    index = {}
    for c in sheet.get("conflicts", []):
        index[(c["a"], c["a_option"], c["b"], c["b_option"])] = c
        index[(c["b"], c["b_option"], c["a"], c["a_option"])] = c
    order = {st["id"]: st.get("order", i) for i, st in enumerate(sheet["stations"])}
    from . import mirror as mirror_mod
    mstock = mirror_mod.stock_mirror_pairs(sheet)         # TASK_350: mirror images of stock combinations count as stock
    for pr_ in res.get("parts", []):
        rule = rules.get(pr_["part"])
        S = by_id.get(pr_["station"])
        if rule is None or S is None:
            continue
        o = next((x for x in S["options"] if x["id"] == pr_["option"]), None)
        mine = grp.get(S["id"], {S["id"]})
        out["part_other_group"] += sum(1 for t in pr_["shown_by"] + pr_.get("other_side", []) if t not in mine)
        for T in sheet["stations"]:
            if T is S or T["id"] not in pr_["shown_by"] or T["id"] not in mine:
                continue
            for b in T["options"][1:]:
                if not any(cond_holds(c, {T["id"]: b}) for c in rule["shown_when"] if c["station"] == T["id"]):
                    continue
                in_stock = any((T["id"], b["id"]) in ids for ids in stock.get((S["id"], o["id"]), [])) or \
                    frozenset(((S["id"], o["id"]), (T["id"], b["id"]))) in mstock
                c = index.get((S["id"], o["id"], T["id"], b["id"]))
                why = _override_reason(ovs, sheet.get("aircraft", ""), S, o, pr_["part"], T)
                if why:
                    out["part_overridden"].append("%s %s | %s %s [%s]" % (_short(S), o["id"], _short(T), b["id"], pr_["part"]))
                    if c is None:
                        a_, b_ = ((S, o), (T, b)) if order[S["id"]] <= order[T["id"]] else ((T, b), (S, o))
                        c = {"a": a_[0]["id"], "a_option": a_[1]["id"], "b": b_[0]["id"], "b_option": b_[1]["id"], "depth_m": 0.0,
                             "a_store": "", "b_store": ""}
                        sheet.setdefault("conflicts", []).append(c)
                        index[(c["a"], c["a_option"], c["b"], c["b_option"])] = c
                        index[(c["b"], c["b_option"], c["a"], c["a_option"])] = c
                        c.update(kind="part", part=pr_["part"], island="", distance_m=0.0, in_stock=["stock"] if in_stock else [],
                                 enforce=False, override=why)
                    continue
                if c is not None and c.get("enforce") and c.get("kind") != "clearance":
                    continue
                if c is None:
                    a_, b_ = ((S, o), (T, b)) if order[S["id"]] <= order[T["id"]] else ((T, b), (S, o))
                    c = {"a": a_[0]["id"], "a_option": a_[1]["id"], "b": b_[0]["id"], "b_option": b_[1]["id"], "depth_m": 0.0,
                         "a_store": "", "b_store": ""}
                    sheet.setdefault("conflicts", []).append(c)
                    index[(c["a"], c["a_option"], c["b"], c["b_option"])] = c
                    index[(c["b"], c["b_option"], c["a"], c["a_option"])] = c
                c.update(kind="part", part=pr_["part"], island="", distance_m=0.0, in_stock=["stock"] if in_stock else [],
                         enforce=not in_stock, override="a stock loadout carries both" if in_stock else "")
                out["part_conflicts"] += 1
    return out
