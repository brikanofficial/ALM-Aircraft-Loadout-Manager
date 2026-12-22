"""racks: game stations that are the positions of a rack become members of their pylon station (TASK_352, FORMAT.md 3d).

User decision 2026-12-05: one store type per rack and no separate stations for the positions of a rack - one station per pylon
with a store and a count; the carriage follows the count.  Some aircraft files model a TER as one game station per position
(usmc_av-8b+ / mm_av-8b_plus: "Inner / Outer Ter" 18-29).  This module finds those positions and folds them into the pylon:

detect()  - a TER = three single-store game stations of one weapon system that stock loads together: the middle one at least
            0.10 m below the other two (shoulders at one height, the same distance either side, one fore-aft point); its pylon
            = a used game station of that system right above the middle one (0.06 m sideways, 0.6 m fore-aft) that stock never
            loads together with a position.  Stations of other rotations than the pylon's are left alone.
augment() - before the count tables: the pylon's sheet station gets every family its positions carry (count 1 only: the
            counts step solves the single on the pylon itself, alpha.carriage rule; 2-3 come from the positions here).
merge()   - after every per-station result is in the sheet (build keeps the unmerged sheet in build/stations_merge/ for the
            resumable steps): the sheet stations holding the pylon or a position become ONE station (the pylon's id); the
            position options leave the sheet; each family the positions carry gets count entries 2..n made from the stock
            position patterns (an in-memory position group on the pylon's game station at exactly the positions stock loads,
            `rack_positions`; 2 = the shoulders where stock has no pattern of 2); count 1 is the pylon's own entry; conflicts,
            clears, part conditions (a position -> {rack: TER}), presets (position picks -> a pick code), split halves, strip
            points and notes are remapped."""
import copy
import itertools

import numpy as np

from . import config, mesh

U = config.UNIT_M
TER_DROP_M = 0.10
SAME_H_M = 0.03
SAME_Z_M = 0.05
SPAN_M = (0.10, 0.50)
PYLON_DX_M = 0.06
PYLON_DZ_M = 0.60
BOMB_TYPES = ("bomb", "airdepthcharge")


def _kj(k, j):
    return "%d.%d" % (k, j)


def _gst(ac):
    out = {}
    for w in ac["weapon_systems"]:
        if w["hardpoint"]:
            for s in w["stations"]:
                out[_kj(w["index"], s["index"])] = (np.asarray(s["position"], float) * U, np.asarray(s["rotation"], float))
    return out


def _opts_by_game(stations):
    out = {}
    for st in stations:
        for o in st["options"][1:]:
            out.setdefault(_kj(o["system"], o["station"]), []).append((st, o))
    return out


def _station_of(stations):
    return {_kj(m["system"], m["station"]): st["id"] for st in stations for m in st["members"]}


def _loaded_sets(stations, presets):
    opt = {(st["id"], o["id"]): o for st in stations for o in st["options"]}
    out = []
    for pr in presets:
        out.append({_kj(opt[(p["station"], p["option"])]["system"], opt[(p["station"], p["option"])]["station"])
                    for p in pr["picks"] if (p["station"], p["option"]) in opt and p["option"] != "empty"})
    return out


def detect(ac, stations, presets):
    """-> [{bottom, shoulders: [outboard, inboard], pylon, station (the pylon's sheet station id), merged: [sheet station ids],
           positions: [bottom, outboard, inboard]}]"""
    gp = _gst(ac)
    by_game = _opts_by_game(stations)
    loads = _loaded_sets(stations, presets)
    sof = _station_of(stations)
    single = {g for g, lst in by_game.items() if all(o.get("count", 1) == 1 and not o.get("rack") for _, o in lst)}
    racks, used = [], set()
    cands = sorted(single, key=lambda g: tuple(map(int, g.split("."))))
    for b in cands:
        if b in used:
            continue
        pb, rb = gp[b]
        sh = []
        for a, c in itertools.combinations([g for g in cands if g != b and g.split(".")[0] == b.split(".")[0]], 2):
            pa, pc = gp[a][0], gp[c][0]
            if abs(pa[1] - pc[1]) > SAME_H_M or min(pa[1], pc[1]) - pb[1] < TER_DROP_M:
                continue
            if max(abs(pa[2] - pb[2]), abs(pc[2] - pb[2])) > SAME_Z_M:
                continue
            da, dc = pa[0] - pb[0], pc[0] - pb[0]
            if da * dc >= 0 or abs(abs(da) - abs(dc)) > SAME_H_M or not (SPAN_M[0] <= abs(da) <= SPAN_M[1]):
                continue
            if not any(len({a, b, c} & s) >= 2 for s in loads):
                continue
            sh.append((abs(da), a, c))
        if not sh:
            continue
        _, a, c = min(sh)
        side = -1 if pb[0] < 0 else 1
        outboard, inboard = (a, c) if (gp[a][0][0] - pb[0]) * side > 0 else (c, a)
        pos = {b, a, c}
        # the pylon: a used game station right above the middle position, never loaded with a position
        best = None
        for g, lst in by_game.items():
            if g in pos or g.split(".")[0] != b.split(".")[0]:
                continue
            pg = gp[g][0]
            if abs(pg[0] - pb[0]) > PYLON_DX_M or pg[1] <= pb[1] or abs(pg[2] - pb[2]) > PYLON_DZ_M:
                continue
            if any(g in s and s & pos for s in loads):
                continue
            # the pylon point single stores hang on: a station with a bomb, else with any weapon (not a tank-only station),
            # the most used, then the nearest
            kinds = {o.get("kind", "") for _, o in lst}
            types = {(v.get("type") or "") for _, o in lst for v in o["variants"]}
            use = sum(len(o["loadouts"]) for _, o in lst)
            d = (not (types & set(BOMB_TYPES)), kinds <= {"tank"}, -use, round(abs(pg[0] - pb[0]), 3), round(abs(pg[2] - pb[2]), 3))
            if best is None or d < best[0]:
                best = (d, g)
        if best is None:
            continue
        p = best[1]
        if not all(np.allclose(gp[x][1], gp[p][1]) for x in pos):
            continue                                       # in-memory groups are written in the pylon's frame: same rotation only
        merged = sorted({sof[x] for x in pos | {p} if x in sof}, key=lambda sid: [st["id"] for st in stations].index(sid))
        # the stations that come along must not be loaded together with a position by any stock loadout
        mates = {_kj(m["system"], m["station"]) for st in stations if st["id"] in merged for m in st["members"]} - pos
        if any(s & mates and s & pos for s in loads):
            continue
        used |= pos
        racks.append({"bottom": b, "shoulders": [outboard, inboard], "positions": [b, outboard, inboard], "pylon": p,
                      "station": sof[p], "merged": merged})
    return racks


def pylon_map(ac, sheet):
    """{pylon sheet station id: {system, station, positions: [k.j]}} for the counts step (count 1 on the pylon itself)."""
    out = {}
    for r in detect(ac, sheet["stations"], sheet.get("presets", [])):
        k, j = map(int, r["pylon"].split("."))
        out[r["station"]] = {"system": k, "station": j, "positions": list(r["positions"])}
    return out


def augment(ac, stations, presets, racks=None):
    """The pylon's sheet station gets the families its positions carry (options []): the counts step then solves one store of
    each on the pylon itself (carriage single rule) and, TASK_359, 2..n of every bomb family on the rack positions.  -> racks"""
    racks = detect(ac, stations, presets) if racks is None else racks
    by_id = {st["id"]: st for st in stations}
    by_game = _opts_by_game(stations)
    for r in racks:
        pyl = by_id[r["station"]]
        have = {f["family"]: f for f in pyl["families"]}
        touched = set()
        for g in r["positions"]:
            for st, o in by_game.get(g, []):
                f = next((x for x in st["families"] if o["id"] in x["options"]), None)
                if f is None:
                    continue
                mine = have.get(f["family"])
                if mine is None:
                    mine = dict(copy.deepcopy(f), options=[], cap=1, counts=[])
                    pyl["families"].append(mine)
                    have[f["family"]] = mine
                for v in f["versions"]:
                    if v not in mine["versions"]:
                        mine["versions"].append(v)
                touched.add(f["family"])
        # TASK_359: every bomb the pylon carries at every count its TER holds (the counts step checks 2..n on the positions) -
        # unless research says the operator did not use a TER there
        from . import rackrules
        al = rackrules.allowed(rackrules.rule(ac["name"], pyl, stations))
        n_max = len(r["positions"]) if al is None or "TER" in al else 1
        for f in pyl["families"]:
            if f.get("stepper"):
                f["cap"] = max(n_max, 1 if f["family"] in touched else f["cap"])
            elif f["family"] in touched:
                f["cap"] = 1
    return racks


def _unit_store(o, versions=()):
    """The version a pick code names: the store itself (a rocket pod's family is the pod), or the rounds of a bomb rack container
    (its family is its rounds) - whichever the family's versions list."""
    vs = [v for v in o["variants"] if v["store"]]
    if not vs:
        return ""
    v = vs[-1]
    if v["store"] in versions or not v.get("round"):
        return v["store"]
    return v["round"]


def merge(sheet, ac, racks, stores=None):
    """Fold the racks into their pylon stations (see the module doc).  -> report {stations, families, presets, problems}."""
    rep = {"racks": [], "problems": []}
    if not racks:
        return rep
    gp = _gst(ac)
    stations = sheet["stations"]
    by_id = {st["id"]: st for st in stations}
    opt_of = {(st["id"], o["id"]): o for st in stations for o in st["options"]}
    rename, pos_station = {}, {}                        # old sheet station id -> merged id; position k.j -> rack
    for r in racks:
        for sid in r["merged"]:
            rename[sid] = r["station"]
        for g in r["positions"]:
            pos_station[g] = r
    is_pos = lambda o: o is not None and o.get("system") and _kj(o["system"], o["station"]) in pos_station
    blocks = lambda c: c.get("enforce") and (c["kind"] != "clearance" or c.get("distance_m", 1) <= 0.0005)
    new_entries = {}                                    # (merged id, family, count) -> entry
    rep_opt = {}                                        # (merged id, family) -> the family's first position option id (parts_option)
    pattern_of = {}                                     # (merged id, family, count) -> set of positions
    for r in racks:
        mid = r["station"]
        old = [by_id[s] for s in r["merged"]]
        pyl = by_id[mid]
        k, pj = map(int, r["pylon"].split("."))
        p_pos, p_rot = gp[r["pylon"]]
        pos_opts = {}                                    # family -> {k.j: option}
        for st in old:
            for o in st["options"][1:]:
                if is_pos(o):
                    pos_opts.setdefault(o.get("family", ""), {}).setdefault(_kj(o["system"], o["station"]), o)
        for fid, d in pos_opts.items():
            first = next(g for g in r["positions"] if g in d)
            rep_opt[(mid, fid)] = d[first]["id"]
        # stock patterns per family from the presets
        patterns = {}
        for pr in sheet["presets"]:
            got = [(opt_of[(p["station"], p["option"])]) for p in pr["picks"] if p["station"] in r["merged"]]
            pp = [o for o in got if is_pos(o)]
            if not pp:
                continue
            fams = {o.get("family", "") for o in pp}
            if len(fams) != 1 or len(pp) != len(got):
                rep["problems"].append("%s: preset %s mixes stores on the rack of %s" % (sheet["aircraft"], pr["name"], mid))
                continue
            f = fams.pop()
            patterns.setdefault(f, {}).setdefault(frozenset(_kj(o["system"], o["station"]) for o in pp), []).append(pr["name"])
        fam_rows = {}
        for st in old:
            for f in st["families"]:
                fam_rows.setdefault(f["family"], []).append((st, f))
        merged_fams = []
        for fid, rows in fam_rows.items():
            base = next((f for st, f in rows if st["id"] == mid), rows[0][1])
            fnew = copy.deepcopy(base)
            fnew["versions"] = list(dict.fromkeys(v for _, f in rows for v in f["versions"]))
            fnew["options"] = [oid for _, f in rows for oid in f["options"] if not is_pos(opt_of.get((_sid_of(rows, oid), oid)))]
            fnew["options"] = list(dict.fromkeys(fnew["options"]))
            # count 1: the pylon's own entry (the counts step solved it on the pylon); other counts of non-position options
            ents = []
            for st, f in rows:
                for e in f.get("counts", []):
                    if is_pos({"system": e["system"], "station": e["station"]}):
                        continue
                    if st["id"] == mid or not any(x["count"] == e["count"] for x in ents):
                        ents = [x for x in ents if x["count"] != e["count"]] + [e]
            have_pos = pos_opts.get(fid, {})
            if have_pos:
                stock = patterns.get(fid, {})
                sizes = sorted({len(p) for p in stock} | (set(range(2, len(have_pos) + 1)) if fnew["stepper"] else set()))
                for n in sizes:
                    if n < 2 and any(x["count"] == 1 for x in ents):
                        continue
                    pat = _pattern(stock, n, r, have_pos)
                    if pat is None:
                        continue
                    e = _entry(sheet, ac, r, fid, n, pat, have_pos, p_pos, p_rot, k, pj, bool(stock.get(frozenset(pat))), blocks,
                               rename)
                    e["parts_option"] = rep_opt[(mid, fid)]          # part rules keyed on a position option of this family hold for it
                    if fnew.get("stepper"):
                        _weigh(sheet, ac, pyl, fnew, e, bool(stock.get(frozenset(pat))), rep)   # TASK_359 research weight limits
                    ents = [x for x in ents if x["count"] != n] + [e]
                    pattern_of[(mid, fid, n)] = set(pat)
                    new_entries[(mid, fid, n)] = e
            ents.sort(key=lambda e: e["count"])
            for e in ents:
                e["clears"] = [c for c in e.get("clears", []) if rename.get(c["station"], c["station"]) != mid]
            fnew["counts"] = ents
            if ents:
                fnew["cap"] = max(e["count"] for e in ents)
            merged_fams.append(fnew)
        # the merged station
        members, options = list(pyl["members"]), [pyl["options"][0]]   # the pylon's members first: the id stays W<k>S<j> of the first
        for st in [pyl] + [x for x in old if x is not pyl]:
            for m in st["members"]:
                if m not in members:
                    members.append(m)
            for o in st["options"][1:]:
                if not is_pos(o):
                    options.append(o)
        pyl["members"] = members
        pyl["options"] = options
        pyl["families"] = merged_fams
        pyl["capacity"] = max([o["count"] for o in options[1:]] + [max((e["count"] for f in merged_fams for e in f["counts"]), default=0)] + [0])
        pyl["stock_name"] = " / ".join(dict.fromkeys(x for st in old for x in st["stock_name"].split(" / ") if x))
        pyl["rack_positions"] = list(r["positions"])
        rep["racks"].append({"station": mid, "pylon": r["pylon"], "positions": list(r["positions"]),
                             "merged": list(r["merged"]),
                             "families": {f["family"]: [e["count"] for e in f["counts"]] for f in merged_fams}})
    gone = {sid for sid, m in rename.items() if sid != m}
    sheet["stations"] = [st for st in stations if st["id"] not in gone]
    # display names again, as build names them: sides numbered from the fuselage outward (no gaps where positions left)
    for side, word in (("L", "Left"), ("R", "Right")):
        sts = [st for st in sheet["stations"] if st["side"] == side and not st["bay"] and st["kind"] != "buoy"]
        for i, st in enumerate(sorted(sts, key=lambda st: (round(abs(st["pos_m"][0]), 2), -round(st["pos_m"][2], 2), st["order"]))):
            st["name"] = "%s %d" % (word, i + 1)

    def remap_ref(c):
        """a clears reference -> [references] on the merged stations"""
        sid = c["station"]
        if sid not in rename:
            return [c]
        mid = rename[sid]
        if c.get("option"):
            o = opt_of.get((sid, c["option"]))
            if not is_pos(o):
                return [dict(c, station=mid)]
            g = _kj(o["system"], o["station"])
            fam = o.get("family", "")
        else:
            fam = c.get("family", "")
            e = next((e for st in [by_id[sid]] for f in st["families"] if f["family"] == fam for e in f.get("counts", [])
                      if e["count"] == c.get("count")), None)
            if e is None or not is_pos({"system": e["system"], "station": e["station"]}):
                return [dict(c, station=mid)] if any(f["family"] == fam for f in by_id[mid]["families"]) else []
            g = _kj(e["system"], e["station"])
        return [{"count": n, "family": f, "option": "", "station": m} for (m, f, n), pat in sorted(pattern_of.items())
                if m == mid and f == fam and g in pat]

    # conflicts: rows inside one merged station go; rows of a position option became the entries' clears (above)
    keep = []
    for c in sheet.get("conflicts", []):
        a, b = rename.get(c["a"], c["a"]), rename.get(c["b"], c["b"])
        oa, ob = opt_of.get((c["a"], c["a_option"])), opt_of.get((c["b"], c["b_option"]))
        if a == b and (c["a"] in rename or c["b"] in rename):
            continue
        if is_pos(oa) or is_pos(ob):
            continue
        keep.append(dict(c, a=a, b=b))
    sheet["conflicts"] = keep
    # other stations' clears
    for st in sheet["stations"]:
        for f in st["families"]:
            for e in f.get("counts", []):
                if (st["id"], f["family"], e["count"]) in new_entries:
                    continue
                out = []
                for c in e.get("clears", []):
                    for x in remap_ref(c):
                        if x["station"] != st["id"] and x not in out:
                            out.append(x)
                e["clears"] = out
    # part conditions: a position -> the rack family on the merged station (an option, member or position group of a position,
    # or "any store" on a station that only held positions)
    pos_groups = {}
    for (sid, oid), o in opt_of.items():
        if sid in rename and o.get("group"):
            pos_groups.setdefault((rename[sid], o["group"].lower()), set()).add(bool(is_pos(o)))
    for p in sheet.get("parts", []):
        for key in ("shown_when", "hidden_when"):
            out = []
            for c in p.get(key, []):
                if c["station"] in rename:
                    mid = rename[c["station"]]
                    o = opt_of.get((c["station"], c["option"])) if c["option"] else None
                    pos_station_only = all(_kj(m["system"], m["station"]) in pos_station for m in by_id[c["station"]]["members"])
                    g = (c.get("group") or "").lower()
                    to_rack = (is_pos(o) or (c.get("member") or "") in pos_station
                               or (not c["option"] and not c.get("rack") and not c.get("member") and g not in ("", "*")
                                   and pos_groups.get((mid, g)) == {True})
                               or (not c["option"] and not c.get("rack") and not c.get("member") and pos_station_only))
                    if is_pos(o) and (mid, o.get("family", "")) in rep_opt:
                        c = {"station": mid, "option": rep_opt[(mid, o.get("family", ""))], "group": "", "rack": "", "member": ""}
                    elif to_rack:
                        c = {"station": mid, "option": "", "group": "", "rack": "TER", "member": ""}
                    else:
                        c = dict(c, station=mid)
                if c not in out:
                    out.append(c)
            p[key] = out
        sp = p.get("split")
        if sp:
            for lod in sp.get("lods", []):
                for h in lod.get("halves", []):
                    h["stations"] = list(dict.fromkeys(rename.get(s, s) for s in h["stations"]))
    # presets: position picks -> one pick code on the merged station
    for pr in sheet["presets"]:
        picks, by_m = [], {}
        for p in pr["picks"]:
            if p["station"] not in rename:
                picks.append(p)
                continue
            by_m.setdefault(rename[p["station"]], []).append(opt_of[(p["station"], p["option"])])
        for mid, lst in by_m.items():
            pp = [o for o in lst if is_pos(o)]
            if not pp:
                picks.append({"station": mid, "option": lst[0]["id"]})
                continue
            fam = pp[0].get("family", "")
            pat = {_kj(o["system"], o["station"]) for o in pp}
            n = next((n for (m, f, n), s in pattern_of.items() if m == mid and f == fam and s == pat), None)
            if n is None or len(pp) != len(lst):
                rep["problems"].append("%s: preset %s cannot be written on %s" % (sheet["aircraft"], pr["name"], mid))
                continue
            fv = next((f["versions"] for f in by_id[mid]["families"] if f["family"] == fam), [])
            picks.append({"station": mid, "option": "@%s|%s|%d" % (fam, _unit_store(pp[0], fv), n)})
        order = {st["id"]: st["order"] for st in sheet["stations"]}
        picks.sort(key=lambda p: order.get(p["station"], 0))
        pr["picks"] = picks
    # geometry rows, notes, strip points
    live = {(st["id"], o["id"]) for st in sheet["stations"] for o in st["options"]}
    sheet["geometry"]["airframe"] = [dict(g, station=rename.get(g["station"], g["station"])) for g in sheet["geometry"]["airframe"]
                                     if (rename.get(g["station"], g["station"]), g["option"]) in live]
    for n_ in sheet.get("notes", []):
        if n_.get("station") in rename:
            n_["station"] = rename[n_["station"]]
    strip = sheet.get("strip") or {}
    if strip.get("points"):
        strip["points"] = [p for p in strip["points"] if p["station"] not in gone]
    for col in strip.get("columns", []) or []:
        col["slots"] = [s for s in col.get("slots", []) if s.get("station") not in gone]
    if strip.get("columns"):
        strip["columns"] = [c for c in strip["columns"] if c.get("slots")]
    rep["gone"] = sorted(gone)
    return rep


def _sid_of(rows, oid):
    for st, f in rows:
        if oid in f["options"]:
            return st["id"]
    return ""


def _weigh(sheet, ac, pyl, fam, e, is_stock, rep):
    """TASK_359: the research weight limits on a merged rack entry (counts.Solver._weight does the same for the entries the counts
    step makes): a stock pattern is never removed (a note when over), a derived one is not offered when every version is over."""
    from . import rackrules
    r = rackrules.rule(ac["name"], pyl, sheet["stations"])
    al = rackrules.allowed(r) or {}
    mk, msk = rackrules.max_kg(r), (al.get("TER") or {}).get("max_store_kg")
    if not mk and not msk:
        return
    masses = {v["store"]: float(v.get("unit_mass_kg") or 0.0) for f in sheet.get("families", []) for v in f["versions"]}
    over, close = rackrules.weigh(e["count"], fam["versions"], masses, mk, msk)
    if not over and not close:
        return
    lim = rackrules.limit_text(mk, msk)
    if is_stock:
        sheet["notes"].append({"kind": "stock_over_max_kg", "station": pyl["id"], "loadout": "",
                               "detail": "%s x%d on the rack positions (stock pattern, %s) against the researched %s: offered as stock "
                                         "carries it" % (fam["family"], e["count"], ", ".join(sorted(over + close)), lim)})
        return
    if over and len(over) >= len(fam["versions"]):
        e["offered"] = False
        e["geometry"] = dict(e["geometry"], status="max_kg")
        e["geometry"]["failed"] = list(e["geometry"].get("failed") or []) + [{"source": "research", "status": "max_kg: over the researched %s" % lim}]
        return
    if over:
        e["over_max_kg"] = sorted(over)
    if close:
        sheet["notes"].append({"kind": "rack_cap_tolerance", "station": pyl["id"], "loadout": "",
                               "detail": "%s x%d (%s) passes the researched %s only with the 5 %% tolerance"
                                         % (fam["family"], e["count"], ", ".join(sorted(close)), lim)})


def _pattern(stock, n, r, have_pos):
    """Positions for n stores: the most used stock pattern of that size, else (stepper) the rule: 3 = all, 2 = the shoulders,
    1 = the bottom - only positions where the family has a stock option."""
    pats = sorted(((len(v), sorted(p)) for p, v in stock.items() if len(p) == n), key=lambda t: (-t[0], t[1]))
    if pats:
        return pats[0][1]
    order = {3: r["positions"], 2: r["shoulders"], 1: [r["bottom"]]}.get(n)
    if order is None or not all(g in have_pos for g in order):
        return None
    return list(order)


def _entry(sheet, ac, r, fid, n, pat, have_pos, p_pos, p_rot, k, pj, is_stock, blocks, rename):
    from . import geo
    opos = sorted(pat, key=lambda g: r["positions"].index(g))
    R = mesh.euler(p_rot)
    ups, urs, sts, status = [], [], [], "ok"
    rank = {"ok": 0, "close": 1, "hit": 2}
    rows = {(g["station"], g["option"]): g for g in sheet["geometry"]["airframe"]}
    sof = {_kj(m["system"], m["station"]): st["id"] for st in sheet["stations"] for m in st["members"]}
    clears = []
    for g in opos:
        o = have_pos[g]
        gk, gj = map(int, g.split("."))
        pl = geo.placements(ac, gk, gj, o.get("group") or "")
        if not pl:
            pl = geo.placements(ac, gk, gj, "")
        q, rot = pl[0]
        local = R.T @ (np.asarray(q, float) - p_pos / U)
        ups.append([round(float(c), 6) for c in local])
        urs.append([round(float(c), 4) for c in (np.asarray(rot, float) - p_rot)])
        sts.append(o["id"])
        row = rows.get((sof.get(g, ""), o["id"]))
        if row and rank.get(row["status"], 0) > rank.get(status, 0):
            status = row["status"]
        sid = sof.get(g, "")
        for c in sheet.get("conflicts", []):
            if not blocks(c):
                continue
            for me, other in (("a", "b"), ("b", "a")):
                if c[me] == sid and c[me + "_option"] == o["id"] and rename.get(c[other], c[other]) != r["station"]:
                    ref = {"count": 0, "family": "", "option": c[other + "_option"], "station": c[other]}
                    if ref not in clears:
                        clears.append(ref)
        st = next(s for s in sheet["stations"] if s["id"] == sid)
        for f in st["families"]:
            if f["family"] != fid:
                continue
            for e in f.get("counts", []):
                if e["count"] == 1 and _kj(e["system"], e["station"]) == g:
                    for c in e.get("clears", []):
                        if rename.get(c["station"], c["station"]) != r["station"] and c not in clears:
                            clears.append(dict(c))
    return {"count": n, "offered": True, "system": k, "station": pj, "rack": "TER", "rack_label": "TER", "rack_own": True,
            "mount": "group", "group": "", "source_group": "", "in_memory": True, "positions": [], "unit_positions": ups,
            "unit_rotations": urs, "unit_offset": [0.0, 0.0, 0.0], "container": "", "attachments": [], "rack_mass_kg": 0.0,
            "ready": [], "source": "stock" if is_stock else "derived", "option": "", "parts_option": "", "stock_options": sts,
            "parts": [], "geometry": {"status": status, "airframe": status, "gear_m": -999.0, "gap_m": -999.0, "self_m": -999.0,
                                      "tried": 1, "failed": []},
            "clears": clears, "rack_positions": opos, "carriage": "TER"}
