"""addopts: stores a sourced research table clears for a station, added as ordinary options of that station (ALM 3.7.20c,
FORMAT.md section 17).

User 2026-12-10 (AN/ALQ-167, review/fix3720/alq167): "add it only where a source shows the station".  alm2/data/added_options.json
keeps the research rows (the row format of research/charts, each with its source, quote and status) per aircraft and sheet
station.  Rule D (build.special_stores, before the part-store and launcher rules) adds ONE option per row:

  * the store the row's `family` names (a store file of the scan), one store, written as stock text: `k.j:<store>` at the game
    station's point or `k.j:<store>|<group>` on a one-position stock position group - the first count-1 arrangement of the counts
    step's order (counts.Solver.candidates: the station point, then the station's one-position stock groups by use) that passes
    the same geometry test (no hit, gear or floating store); an arrangement that needs an in-memory group (no stock text) is not
    used;
  * the game station is the member that carries the station's bombs, tanks and pods (the pylon's own ejector rack - BRU-32, Aero
    7A-3 in the rows), not an air-to-air launcher member;
  * a row whose station offers the store already adds nothing (usn_f-14b W2S2: the stock option of the Recon loadout).

Everything that belongs to an option is written as build writes it for a stock option, from the results of this rule's own cached
step (`python3 -m alm2 addopts`, build/addopts/<aircraft>.json; the check / counts / contacts caches are neither read nor written):
the option (year by the store's IOC rules, icon, layer - the plugin's "installed" check hides it without the store's mod), its
station family with one stock count entry (geometry = the option's check row), the sheet family, the geometry row (`alm2 check`,
the parts the rules show for this pick alone as the context), the conflict rows against the other stations' options (overlap /
clearance as the check measures them; the F-14 pallet islands; contact rows with the parts another station of the pylon group
shows; shared stations, research/shared_stations.json), and the clears: of the new entry, of the other stations' stock entries
(overlap rows) and of their generated count entries (whose stores overlap the new option by HIT_DEPTH or more).  Nothing else of
the sheet changes; build rehashes the stations and writes `brought_over_from`."""
import copy
import hashlib
import json
import os
import time

import numpy as np

from . import config, scan

VERSION = 1
NOTE = "added_options"
CTX = "ALM added option "              # + station id: the check's context loadout of an added option (no stock loadout uses it)
ROW_KEYS = ("store", "family", "kind", "count", "rack", "mass_each_kg", "rack_mass_kg", "operator_scope", "status", "source",
            "language", "quote", "translation", "note", "source_kind")
CARRIED = ("bomb", "airdepthcharge", "torpedo", "fueltank", "container")
REACH_M = 6.0                          # counts.Solver.clears: stations farther apart than this are not compared
_cache = {}


# ---------------------------------------------------------------------------------------------------- the table
def load_table(path=None):
    """alm2/data/added_options.json (config.ADDED_OPTIONS) -> {aircraft: {"stations": {station: {"cleared": [row, ...]}},
    "station_map": {...}}}; no file = no rows.  The form is checked here (ValueError); check_table checks the names."""
    path = path or config.ADDED_OPTIONS
    if not os.path.isfile(path):
        return {}
    key = (path, os.path.getmtime(path))
    if key not in _cache:
        with open(path, encoding="utf-8") as fh:
            table = json.load(fh).get("aircraft") or {}
        bad = []
        text = lambda v: isinstance(v, str) and v.strip() != ""
        for a, e in sorted(table.items()):
            for sid, sc in sorted((e.get("stations") or {}).items()):
                rows = (sc or {}).get("cleared") or []
                if not rows:
                    bad.append("%s %s: no cleared row" % (a, sid))
                seen = set()
                for i, r in enumerate(rows):
                    at = "%s %s row %d" % (a, sid, i + 1)
                    bad += ["%s: unknown key %s" % (at, k) for k in sorted(set(r) - set(ROW_KEYS))]
                    if not text(r.get("family")):
                        bad.append("%s: family (the store file) missing" % at)
                    elif r["family"] in seen:
                        bad.append("%s: %s twice on one station" % (at, r["family"]))
                    seen.add(r.get("family"))
                    if r.get("count") != 1:
                        bad.append("%s: count must be 1 (one store per option)" % at)
                    if not text(r.get("source")) or not text(r.get("status")):
                        bad.append("%s: a row needs its source and status" % at)
        if bad:
            raise ValueError("%s: %s" % (path, "; ".join(bad)))
        _cache[key] = table
    return _cache[key]


def check_table(table, aircraft, stores):
    """The table's names against the scan (aircraft = {name: record}): ValueError for an unknown aircraft or store file, so that the
    build stops instead of leaving a row unused.  Stations are checked against the sheet when the rule runs (rows())."""
    bad = []
    for a in sorted(table):
        if a not in aircraft:
            bad.append("unknown aircraft %s" % a)
            continue
        for sid, sc in sorted((table[a].get("stations") or {}).items()):
            for r in sc.get("cleared") or []:
                if r["family"] not in stores:
                    bad.append("%s %s: %s is no store file of the scan" % (a, sid, r["family"]))
    if bad:
        raise ValueError("added_options.json: " + "; ".join(bad))


def rows(name, sheet, table=None):
    """[(station, row)] of one aircraft in station order; ValueError for a station the sheet does not have."""
    table = load_table() if table is None else table
    e = table.get(name) or {}
    order = {st["id"]: i for i, st in enumerate(sheet["stations"])}
    out = []
    for sid, sc in (e.get("stations") or {}).items():
        if sid not in order:
            raise ValueError("added_options.json: %s has no station %s" % (name, sid))
        out += [(sid, r) for r in sc.get("cleared") or []]
    return sorted(out, key=lambda x: (order[x[0]], x[1]["family"]))


def member_for(st):
    """The game station of a sheet station that carries its bombs, tanks and pods (the pylon's own ejector rack): the member with
    the most stock uses of such stores; with none, the first member."""
    best, score = st["members"][0], 0
    for m in st["members"]:
        n = 0
        for o in st["options"][1:]:
            if (o["system"], o["station"]) == (m["system"], m["station"]) and (
                    o["kind"] in ("tank", "pod", "rack") or {v.get("type") for v in o["variants"] if v["store"]} & set(CARRIED)):
                n += max(1, len(o["loadouts"]))
        if n > score:
            best, score = m, n
    return {"system": best["system"], "station": best["station"]}


def expressible(a):
    """A count-1 arrangement that stock text can write: the station point, or a whole one-position stock group."""
    return a["mount"] == "group" and not a["container"] and not a["in_memory"] and (bool(a["group"]) or not a["unit_positions"])


def option_order(o):
    return (o["kind"], o["value"].lower(), o["system"], o["station"])          # build: the order of a station's real options


# ---------------------------------------------------------------------------------------------------- the step
def load(name):
    p = os.path.join(config.BUILD, "addopts", name + ".json")
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def families_index():
    p = os.path.join(config.BUILD, "families.json")
    if not os.path.isfile(p):
        return {}
    with open(p, encoding="utf-8") as fh:
        fams = json.load(fh).get("families") or []
    return {f["id"]: f for f in fams}


def signature(ac, sheet, stores, rws, families):
    from . import meshsig
    used = sorted({v["store"] for st in sheet["stations"] for o in st["options"] for v in o["variants"] if v["store"]}
                  | {r["family"] for _, r in rws})
    of = {v["store"]: f["id"] for f in families.values() for v in f["versions"]}
    fams = {r["family"]: families.get(of.get(r["family"], r["family"])) for _, r in rws}
    blob = json.dumps([VERSION, config.MARGIN_M, sheet, ac, rws, fams, [(n, stores.get(n)) for n in used]] + meshsig.element(ac, stores, used),
                      sort_keys=True, default=str)
    return hashlib.sha1(blob.encode()).hexdigest()


def _solver(models, lib, ac, sheet, stores):
    from . import counts

    class _Solver(counts.Solver):
        forced = {}

        def _member(self, st, fam):                 # the member that carries bombs, tanks and pods (member_for)
            return self.forced.get((st["id"], fam["family"])) or super()._member(st, fam)
    return _Solver(models, lib, ac, sheet, stores, counts.base_rack_records(stores))


def measure(models, lib, ac, sheet, stores, dates, icons, families, rws, facts=None):
    """The rows [(station, row)] of one aircraft on its sheet before the end-of-build rules -> {"options": [...], "skipped": [...]}:
    per added option the option, its station family, count entry, sheet family, geometry row, conflict rows, the other stations'
    generated entries it clears, its island distances (F-14) and contact rows (parts other stations show).  facts = the parts facts
    of the sheet (build/parts, valid for it): the other stations' stores near the island of the new option's own station."""
    from . import build, check, counts, contacts, geo, layout as layout_mod, mesh, parts as parts_mod, split
    from .check import pair_distance, HIT_DEPTH
    S = _solver(models, lib, ac, sheet, stores)
    by_id = {st["id"]: st for st in sheet["stations"]}
    of = {v["store"]: f["id"] for f in families.values() for v in f["versions"]}
    own_tables = {a.lower() for d in ac["datebased"] for _, a in d["alternatives"] if a}
    stock_stores = {counts.unit_of(v["store"], stores)[0] for st in sheet["stations"] for o in st["options"][1:]
                    for v in o["variants"] if v["store"]}
    default_visible = {r["name"] for r in sheet["parts"]} - S.default_hidden
    made, skipped = [], []
    chose = {}                                          # (station, store) -> group: a right station tries its left partner's first
    rws = sorted(rws, key=lambda x: (by_id[x[0]]["side"] == "R", [st["id"] for st in sheet["stations"]].index(x[0])))
    for sid, r in rws:
        st, store = by_id[sid], r["family"]
        if st["bay"] or st["kind"] == "buoy":
            skipped.append({"station": sid, "store": store, "reason": "not an external station"})
            continue
        if any(v["store"] == store for o in st["options"][1:] for v in o["variants"]):
            skipped.append({"station": sid, "store": store, "reason": "the station offers it already (stock option)"})
            continue
        s = stores[store]
        fid = of.get(store, store)
        unit = counts.unit_of(store, stores)[0]
        f = families.get(fid)
        types = {s["type"]}
        prefixes = {counts._prefix(unit)}
        cands_v = [v for v in (f or {}).get("versions", []) if v["type"] in types and (counts._prefix(v["store"]) in prefixes or v["store"] in own_tables)]
        names = [v["store"] for v in counts._dedupe_versions(cands_v, stock_stores | {unit}, ac["layer"])] if cands_v else []
        if unit not in names:
            names.append(unit)
        fam = {"family": fid, "name": unit.split("_", 1)[-1].upper() if "_" in unit else unit.upper(), "type": s["type"],
               "stepper": s["type"] in counts.BOMB_TYPES, "default": unit, "versions": names, "options": [], "cap": 1, "counts": []}
        S.forced[(sid, fid)] = member_for(st)
        base = S.baseline(st, fam)
        chosen, failed = None, []
        cands = [a for a in S.candidates(st, fam, 1) if expressible(a)]
        mg = chose.get((st.get("pair") or "", store))
        if st["side"] == "R" and mg is not None:        # counts: the mirror station first tries its left partner's choice
            cands.sort(key=lambda a: a["group"].lower() != mg.lower())
        for a in cands:
            g = S.evaluate(sid, a, [unit], base)
            if not g["fails"]:
                chosen = a
                break
            failed.append({"source": a["source"], "group": a["group"], "status": g["status"]})
        if chosen is None:
            skipped.append({"station": sid, "store": store, "reason": "no stock-text arrangement passes the geometry check (%s)" % (
                ", ".join("%s %s: %s" % (x["source"], x["group"], x["status"]) for x in failed) or "none")})
            continue
        chose[(sid, store)] = chosen["group"]
        m = chosen["_member"]
        u = {"table": [(0, store)], "dates": [], "all_nations": True, "nations": [], "loadouts": []}
        o = build._option((m["system"], m["station"]), store, chosen["group"], u, ac, stores, dates, icons)
        o.update(counts.classify_option(o, stores, of))
        fam["options"] = [o["id"]]
        fam["cap"] = max(1, o["family_count"])
        made.append({"station": sid, "row": r, "option": o, "arr": chosen, "fam": fam, "tried": failed})
    if not made:
        return {"options": [], "skipped": skipped}
    # ---- the check as for a stock option: the sheet with the new options, each with a context of its own
    sheet2 = copy.deepcopy(sheet)
    ac2 = copy.deepcopy(ac)
    by2 = {st["id"]: st for st in sheet2["stations"]}
    for x in made:
        st2, o = by2[x["station"]], dict(x["option"], loadouts=[CTX + x["station"]])
        st2["options"] = st2["options"][:1] + sorted(st2["options"][1:] + [o], key=option_order)
        hide = sorted(S.hidden_for(x["station"], x["arr"]))
        m = x["arr"]["_member"]
        ac2["loadouts"].append({"name": CTX + x["station"], "nation": "", "hide": hide, "date": 0, "extras": [], "has_sections": True,
                                "other_sections": [], "sensors_to_remove": "",
                                "systems": [{"section": "", "system": m["system"], "stations": [
                                    {"station": m["station"], "alternatives": [[0, o["value"].split("|")[0]]], "group": o["group"],
                                     "raw": o["value"], "ref": o["value"].split("|")[0]}]}]})
        sheet2["presets"].append({"name": CTX + x["station"], "nation": "", "picks": [{"station": x["station"], "option": o["id"]}],
                                  "hide": hide, "sensors_to_remove": "", "extras": []})
        x["hide"] = hide
    res = check.check_aircraft(models, lib, ac2, sheet2, stores, config.MARGIN_M)
    check.apply_overrides(res, check.load_overrides())
    new = {(x["station"], x["option"]["id"]) for x in made}
    num = lambda v: -999.0 if v is None else v
    rows_af = {(a["station"], a["option"]): a for a in res["airframe"]}
    conflicts = [c for c in res["conflicts"] if (c["a"], c["a_option"]) in new or (c["b"], c["b_option"]) in new]
    # ---- the other stations' generated count entries whose stores the new option overlaps (counts: clears of an arrangement)
    insts = check.build_instances(lib, ac, {"stations": [dict(by2[x["station"]], options=[by2[x["station"]]["options"][0], x["option"]])
                                                          for x in made]})
    rng = np.random.default_rng(4321)
    for x in made:
        mine = [i for _, ii in insts.get((x["station"], x["option"]["id"]), []) for i in ii]
        x["entry_clears"] = []
        if not mine:
            continue
        lo = np.min([i["box"][0] for i in mine], axis=0)
        hi = np.max([i["box"][1] for i in mine], axis=0)
        p0 = np.asarray(by_id[x["station"]]["pos_m"], float)
        for T in sheet["stations"]:
            if T["id"] == x["station"] or T["bay"] or T["kind"] == "buoy" or np.abs(np.asarray(T["pos_m"]) - p0).max() > REACH_M:
                continue
            for fm in T.get("families") or []:
                for e in fm.get("counts") or []:
                    if not e.get("offered") or e.get("source") == "stock":
                        continue
                    hit = False
                    from . import bays
                    for _, st_name, pos, rot in bays.entry_pieces(ac, stores, e, [fm.get("default") or ""]):
                        g = lib.get(st_name)
                        if g is None:
                            continue
                        R = mesh.euler(rot).astype(np.float32)
                        t = (np.asarray(pos, float) * config.UNIT_M).astype(np.float32)
                        ib = {"pieces": [{"store": st_name, "tris": g["tris"] @ R.T + t, "pts": g["pts"] @ R.T + t, "step": g["step"]}]}
                        ib["box"] = check._bbox(ib)
                        if (ib["box"][0] > hi + 0.07).any() or (lo > ib["box"][1] + 0.07).any():
                            continue
                        for ia in mine:
                            pr = pair_distance(ia, ib, config.MARGIN_M, rng)
                            if pr and pr[0] == "overlap" and pr[2] >= HIT_DEPTH:
                                hit = True
                                break
                        if hit:
                            break
                    if hit:
                        x["entry_clears"].append({"station": T["id"], "family": fm["family"], "count": e["count"]})
    # ---- the F-14 pallet islands: the new store against the islands of other stations (parts facts, per island)
    reduced = dict(sheet2, stations=[dict(st, options=st["options"][:1] + [o for o in st["options"][1:] if (st["id"], o["id"]) in new])
                                     for st in sheet2["stations"]])
    island_d, island_near = {}, {}
    if split.spec(ac["name"]):
        sp_name = split.spec(ac["name"])[0]
        for x in made:                                  # the stores of other stations near this station's own island (add_blocks)
            iname = sp_name + split.SEP + "%d.%d" % (x["arr"]["_member"]["system"], x["arr"]["_member"]["station"])
            near_ = []
            for key, row in sorted(((facts or {}).get("options") or {}).items()):
                S_, so = key.split("|", 1)
                d = (row.get("parts") or {}).get(iname)
                if S_ != x["station"] and d is not None and d <= config.MARGIN_M and not (by_id.get(S_) or {}).get("bay", True):
                    near_.append({"station": S_, "option": so, "distance_m": d})
            island_near[x["option"]["id"]] = near_
        fr = parts_mod.facts_for(models, lib, ac, reduced)
        for x in made:
            island_d[x["option"]["id"]] = {k: v for k, v in ((fr.get("options") or {}).get(x["station"] + "|" + x["option"]["id"]) or {}).get("parts", {}).items()
                                            if split.SEP in k}
    # ---- contacts: the new store against the parts that other stations of its pylon group show (contacts.part_rows)
    carriers = {}
    for x in made:
        a = rows_af.get((x["station"], x["option"]["id"])) or {}
        cp = a.get("carrier_part") or ""
        if x["option"]["group"] and cp:
            carriers["%s|%s" % (x["station"], x["option"]["group"].lower())] = cp[:-2] if cp.endswith(("#L", "#R")) else cp
    cparts = {p["name"]: p for p in split.split_sides(geo.assemble(models, ac, keep_optional=True), ac,
                                                       names=split.sheet_side_parts(sheet), keep_whole=True)[0]}
    prow = contacts.part_rows(lib, ac, reduced, cparts, carriers)
    out = []
    for x in made:
        oid = x["option"]["id"]
        a = rows_af[(x["station"], oid)]
        geo_row = {"station": a["station"], "option": oid, "store": a.get("store", ""), "status": a["status"],
                   "clearance_m": num(a["clearance_m"]), "depth_m": a["depth_m"], "gap_m": num(a["gap_m"]), "direction": a["direction"],
                   "carrier_part": a.get("carrier_part", ""), "gear_m": num(a["gear_m"]), "ground_m": num(a["ground_m"]),
                   "group_m": num(a["group_m"]), "context": "", "instances": a["instances"], "override": a.get("override", "")}
        arr = {k: v for k, v in x["arr"].items() if not k.startswith("_")}
        ent = dict(arr, count=1, offered=True, system=x["arr"]["_member"]["system"], station=x["arr"]["_member"]["station"],
                   ready=counts._ready(S, by_id[x["station"]], x["fam"], x["arr"]), source="stock", option=oid, parts_option=oid,
                   stock_options=[oid], parts=sorted(n for n in default_visible ^ {r_["name"] for r_ in sheet["parts"]}
                                                     if n not in set(x["hide"])),
                   geometry={"status": geo_row["status"], "airframe": geo_row["status"], "gear_m": geo_row["gear_m"],
                             "gap_m": geo_row["gap_m"], "self_m": geo_row["group_m"], "tried": 1, "failed": []}, clears=[])
        out.append({"station": x["station"], "row": x["row"], "option": x["option"], "station_family": x["fam"], "entry": ent,
                    "arrangement": {"source": x["arr"]["source"], "member": "%d.%d" % (x["arr"]["_member"]["system"], x["arr"]["_member"]["station"]),
                                    "group": x["arr"]["group"], "rejected": x["tried"]},
                    "geometry": geo_row,
                    "conflicts": [{"a": c["a"], "a_option": c["a_option"], "b": c["b"], "b_option": c["b_option"], "kind": c["kind"],
                                   "distance_m": c["distance_m"], "depth_m": c["depth_m"], "in_stock": c["in_stock"],
                                   "a_store": c.get("a_store", ""), "b_store": c.get("b_store", ""), "enforce": c["enforce"],
                                   "override": c.get("override", "")}
                                  for c in conflicts if oid in (c["a_option"], c["b_option"]) and x["station"] in (c["a"], c["b"])],
                    "entry_clears": x["entry_clears"], "islands": island_d.get(oid, {}), "island_near": island_near.get(oid, []),
                    "contacts": [p for p in prow if (p["station"], p["option"]) == (x["station"], oid)],
                    "sheet_family": _sheet_family(x["fam"], families.get(x["fam"]["family"]), stores, icons)})
    return {"options": out, "skipped": skipped}


def _sheet_family(fam, f, stores, icons):
    """The sheet `families` entry of the new family as counts.annotate writes it (+ category, layout.family_category)."""
    from . import layout as layout_mod
    vers = {v["store"]: v for v in (f["versions"] if f else [])}
    rows_ = []
    for n in sorted(fam["versions"], key=lambda n: (vers[n]["year"] if n in vers else 0, n)):
        v = vers.get(n)
        s = stores.get(n) or {}
        if v is None:
            v = {"store": n, "label": n.upper(), "type": s.get("type", ""), "year": 0, "year_source": "none",
                 "unit_mass_kg": s.get("mass", 0.0), "layer": s.get("layer", "")}
        rows_.append({"store": n, "label": v["label"], "type": v["type"], "year": v["year"], "year_source": v["year_source"],
                      "unit_mass_kg": v["unit_mass_kg"], "icon": icons.icon(n, v["year"]), "layer": v["layer"]})
    out = {"id": fam["family"], "designation": f["designation"] if f else "", "type": f["type"] if f else fam["type"],
           "tables": f["tables"][:12] if f else [], "versions": rows_}
    out["category"] = layout_mod.family_category(out, stores)
    return out


def run(only=None, budget=140, fresh=False, verbose=True):
    """`python3 -m alm2 addopts`: the measurements of rule D for every aircraft of the table -> build/addopts/<aircraft>.json
    (resumable, signature over the sheet before the rules, the rows, the scan records and the stores' meshes)."""
    from . import geo, layers as layers_mod, mesh, partstores
    from .dates import Dates
    from .icons import Icons
    t0 = time.time()
    aircraft, stores = scan.load()
    table = load_table()
    check_table(table, {a["name"]: a for a in aircraft}, stores)
    out = os.path.join(config.BUILD, "addopts")
    os.makedirs(out, exist_ok=True)
    families = families_index()
    models = lib = dates = icons = None
    done = left = 0
    for ac in aircraft:
        if ac["name"] not in table or (only and ac["name"] not in only):
            continue
        sheet = partstores.pre_rule_sheet(ac["name"])
        if sheet is None:
            if verbose:
                print("  %-28s no sheet before the rules (build/stations_special) - build it first" % ac["name"])
            continue
        rws = rows(ac["name"], sheet, table)
        sig = signature(ac, sheet, stores, rws, families)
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
            dates, icons = Dates(stores=stores), Icons(stores)
        t1 = time.time()
        from . import parts as parts_mod
        facts = parts_mod.load_facts(ac["name"])
        sp = scan.step_sheet_path(ac["name"])
        if facts and os.path.isfile(sp):
            with open(sp, encoding="utf-8") as fh:
                if facts.get("signature") != parts_mod._signature(ac, json.load(fh), stores):
                    facts = None
        try:
            res = measure(models, lib, ac, sheet, stores, dates, icons, families, rws, facts)
        except Exception as ex:                                    # reported, the rule then adds nothing for this aircraft
            res = {"options": [], "skipped": [], "error": "%s: %s" % (type(ex).__name__, ex)}
        res.update(aircraft=ac["name"], version=VERSION, signature=sig, seconds=round(time.time() - t1, 1))
        scan.dump(fp, res)
        done += 1
        if verbose:
            print("  %-28s %d option(s) added, %d row(s) left%s (%.1f s)" % (ac["name"], len(res["options"]), len(res["skipped"]),
                                                                     ": " + res["error"][:120] if res.get("error") else "", res["seconds"]))
    if verbose:
        print("addopts: %d aircraft measured, %d left" % (done, left))
    return 0 if left == 0 else 3


# ---------------------------------------------------------------------------------------------------- into the sheet
_ENTRY_ORDER = ("attachments", "clears", "container", "count", "geometry", "group", "in_memory", "mount", "offered", "option", "parts",
                "parts_option", "positions", "rack", "rack_label", "rack_mass_kg", "rack_own", "ready", "source", "source_group",
                "station", "stock_options", "system", "unit_offset", "unit_positions", "unit_rotations", "carriage")


def _clear(e, station, option="", family="", count=0):
    cl = e.setdefault("clears", [])
    if not any(c["station"] == station and c.get("option", "") == option and c.get("family", "") == family and c.get("count", 0) == count
               for c in cl):
        cl.append({"station": station, "option": option, "family": family, "count": count})


def apply(sheet, ac, stores, res=None, table=None):
    """Rule D on the sheet before the end-of-build rules: the measured options of build/addopts/<aircraft>.json (res; None = read it)
    with everything that belongs to them.  -> report {added, skipped, not_measured} or None (no row for this aircraft).  Without a
    result that belongs to this sheet (signature) nothing is added and the sheet stays as it is (the report says so)."""
    from . import carriage as carriage_mod, contacts, layout as layout_mod, partstores, split
    from .parts import cond_holds
    table = load_table() if table is None else table
    if ac["name"] not in table or not sheet["stations"]:
        return None
    rws = rows(ac["name"], sheet, table)
    if res is None:
        res = load(ac["name"])
        if res is not None and res.get("signature") != signature(ac, sheet, stores, rws, families_index()):
            res = None
    if res is None or res.get("error"):                    # the sheet stays as it is; build/added_options.json says why
        return {"added": [], "skipped": [], "not_measured": True, "error": (res or {}).get("error", "") or
                "run `python3 -m alm2 addopts` (then build): %d row(s) wait for their measurement" % len(rws)}
    by_id = {st["id"]: st for st in sheet["stations"]}
    order = {st["id"]: st.get("order", i) for i, st in enumerate(sheet["stations"])}
    conflicts = sheet.setdefault("conflicts", [])
    rules = {r["name"]: r for r in sheet.get("parts", [])}
    mains, slot_of, _, _, _ = layout_mod.group(sheet)       # the pylon groups as the sheet has them (the options added keep them)
    grp = {}
    for m_ in mains:
        g = {m_["id"]} | {sid for sid, mid in slot_of.items() if mid == m_["id"]}
        for s_ in g:
            grp[s_] = g
    added = []
    # ---- the options, their station families and count entries, the sheet family, the geometry rows
    for x in res["options"]:
        st, o = by_id[x["station"]], copy.deepcopy(x["option"])
        if any(p["id"] == o["id"] for p in st["options"]):
            continue
        st["options"] = st["options"][:1] + sorted(st["options"][1:] + [o], key=option_order)
        st["capacity"] = max(st["capacity"], 1)
        st["kind"] = partstores._station_kind(st)
        ent = dict(x["entry"], carriage=carriage_mod.label(x["entry"], st["bay"]))
        ent = {k: copy.deepcopy(ent[k]) for k in _ENTRY_ORDER if k in ent}
        fam = dict(x["station_family"], counts=[ent])
        ids = [p["id"] for p in st["options"]]
        first = lambda f: min([ids.index(i) for i in f.get("options", []) if i in ids] or [len(ids)])
        at = next((n for n, f in enumerate(st["families"]) if first(f) > ids.index(o["id"])), len(st["families"]))
        st["families"].insert(at, fam)
        have = next((f for f in sheet["families"] if f["id"] == x["sheet_family"]["id"]), None)
        if have is None:
            sheet["families"].append(copy.deepcopy(x["sheet_family"]))
            sheet["families"].sort(key=lambda f: f["id"])
        else:
            for v in x["sheet_family"]["versions"]:
                if all(w["store"] != v["store"] for w in have["versions"]):
                    have["versions"].append(copy.deepcopy(v))
        sheet["geometry"]["airframe"].append(copy.deepcopy(x["geometry"]))
        added.append((x, st, o, ent))
    if not added:
        return {"added": [], "skipped": res.get("skipped", []), "not_measured": False}
    new = {(st["id"], o["id"]) for _, st, o, _ in added}
    index = {}
    for c in conflicts:
        index[(c["a"], c["a_option"], c["b"], c["b_option"])] = c
        index[(c["b"], c["b_option"], c["a"], c["a_option"])] = c

    def add_row(c):
        if (c["a"], c["a_option"], c["b"], c["b_option"]) in index:
            return index[(c["a"], c["a_option"], c["b"], c["b_option"])]
        conflicts.append(c)
        index[(c["a"], c["a_option"], c["b"], c["b_option"])] = c
        index[(c["b"], c["b_option"], c["a"], c["a_option"])] = c
        return c

    def entries(st_, oid):
        for f in st_.get("families", []):
            for e in f.get("counts", []):
                if e.get("option") == oid or oid in e.get("stock_options", []):
                    yield e

    def pair(S, so, T, to):
        return ((S, so), (T, to)) if order[S] <= order[T] else ((T, to), (S, so))

    # ---- check rows (overlap / clearance), then the clears of stock entries from the overlap rows (counts)
    for x, st, o, ent in added:
        for c in x["conflicts"]:
            add_row(copy.deepcopy(c))
    for x, st, o, ent in added:
        mine = sorted({(c["b"], c["b_option"]) if (c["a"], c["a_option"]) == (st["id"], o["id"]) else (c["a"], c["a_option"])
                       for c in x["conflicts"] if c["kind"] == "overlap"})
        for t, to in mine:
            _clear(ent, t, to)
            if (t, to) not in new:                           # the other stock option's entries: the same row, the other way
                for e in entries(by_id[t], to):
                    if e.get("source") == "stock":
                        _clear(e, st["id"], o["id"])
            else:
                pass                                         # both new: the other's own pass adds it
        for c in x["entry_clears"]:                          # generated entries of other stations that the new store overlaps
            T = by_id.get(c["station"])
            for f in (T or {}).get("families", []):
                if f["family"] == c["family"]:
                    for e in f.get("counts", []):
                        if e["count"] == c["count"] and e.get("offered") and e.get("source") != "stock":
                            _clear(e, st["id"], o["id"])
    # ---- the F-14 pallet islands (split.add_blocks): every option of an island's station blocks the stores near the island
    sp = split.spec(ac["name"])
    if sp:
        name = sp[0]
        by_member = {"%d.%d" % (m["system"], m["station"]): s for s in sheet["stations"] for m in s["members"]}
        store_of = {(s["id"], p["id"]): next((v["store"] for v in p.get("variants", []) if v.get("store")), "")
                    for s in sheet["stations"] for p in s["options"][1:]}

        def block(S, so, T, to, d):
            (a_, ao), (b_, bo) = pair(S, so, T, to)
            c = index.get((a_, ao, b_, bo))
            if c is None:
                c = add_row({"a": a_, "a_option": ao, "b": b_, "b_option": bo, "depth_m": 0.0,
                             "a_store": store_of.get((a_, ao), ""), "b_store": store_of.get((b_, bo), "")})
            elif c.get("kind") == "overlap" and c.get("enforce"):
                return
            c.update(kind="part", part=name, island=T, distance_m=round(float(d), 3), in_stock=[], enforce=True, override="")
            for e in entries(by_id[S], so):
                _clear(e, T, to)
            for e in entries(by_id[T], to):
                _clear(e, S, so)

        for x, st, o, ent in added:
            # the new option is an option of an island's station: the stores near that island block it too (parts facts)
            for n_ in x.get("island_near", []):
                if n_["station"] in by_id and any(p["id"] == n_["option"] for p in by_id[n_["station"]]["options"]):
                    block(n_["station"], n_["option"], st["id"], o["id"], n_["distance_m"])
            # the new store near another station's island blocks every option of that station
            for iname, d in sorted(x["islands"].items()):
                T = by_member.get(iname.split(split.SEP, 1)[1])
                if T is None or T["id"] == st["id"] or T.get("bay") or d > config.MARGIN_M:
                    continue
                for b in T["options"][1:]:
                    block(st["id"], o["id"], T["id"], b["id"], d)
    # ---- contacts (contacts.into_sheet): parts that another station of the same pylon group shows
    ovs = contacts.part_overrides()

    def part_row(S, so, T, to, part):
        Sst, Tst = by_id[S], by_id[T]
        o_ = next(p for p in Sst["options"] if p["id"] == so)
        why = contacts._override_reason(ovs, sheet.get("aircraft", ""), Sst, o_, part, Tst)
        c = index.get((S, so, T, to))
        if c is not None and (why or (c.get("enforce") and c.get("kind") != "clearance")):
            return
        if c is None:
            (a_, ao), (b_, bo) = pair(S, so, T, to)
            c = add_row({"a": a_, "a_option": ao, "b": b_, "b_option": bo, "depth_m": 0.0, "a_store": "", "b_store": ""})
        c.update(kind="part", part=part, island="", distance_m=0.0, in_stock=[], enforce=not why, override=why or "")

    for x, st, o, ent in added:
        for pr_ in x["contacts"]:                            # the new store cuts a part another station shows
            rule = rules.get(pr_["part"])
            if rule is None:
                continue
            mine_g = grp.get(st["id"], {st["id"]})
            for T in sheet["stations"]:
                if T is st or T["id"] not in pr_["shown_by"] or T["id"] not in mine_g:
                    continue
                for b in T["options"][1:]:
                    if any(cond_holds(c, {T["id"]: b}) for c in rule["shown_when"] if c["station"] == T["id"]):
                        part_row(st["id"], o["id"], T["id"], b["id"], pr_["part"])
        # the new option shows a part that other stations' stores cut: the rows its station's other options have for that part
        shows = {r["name"] for r in sheet.get("parts", []) if any(c["station"] == st["id"] and cond_holds(c, {st["id"]: o})
                                                                 for c in r.get("shown_when", []))}
        for c in list(conflicts):
            if c.get("kind") != "part" or c.get("island") or c.get("part") not in shows or st["id"] not in (c["a"], c["b"]):
                continue
            if (c["a"], c["a_option"]) in new or (c["b"], c["b_option"]) in new:
                continue
            (S, so) = (c["b"], c["b_option"]) if c["a"] == st["id"] else (c["a"], c["a_option"])
            to = c["a_option"] if c["a"] == st["id"] else c["b_option"]
            r_ = rules.get(c["part"])
            if r_ is None or not any(cc["station"] == st["id"] and cond_holds(cc, {st["id"]: next(p for p in st["options"] if p["id"] == to)})
                                     for cc in r_.get("shown_when", [])):
                continue                                     # that option is the store side, not the part's
            part_row(S, so, st["id"], o["id"], c["part"])
    # ---- shared stations (build.apply_shared_stations): one real station, one load
    from . import build as build_mod
    groups = build_mod.load_shared_stations().get(ac["name"]) or []
    together = set()
    for pr in sheet.get("presets", []):
        ids_ = {p["station"] for p in pr.get("picks", [])}
        for g in groups:
            for a_ in g:
                for b_ in g:
                    if a_ != b_ and a_ in ids_ and b_ in ids_:
                        together.add((a_, b_))
    for x, st, o, ent in added:
        for g in groups:
            if st["id"] not in g:
                continue
            for other in g:
                if other == st["id"] or other not in by_id or (st["id"], other) in together:
                    continue
                T = by_id[other]
                for b in T["options"][1:]:
                    (a_, ao), (b_, bo) = pair(st["id"], o["id"], other, b["id"])
                    c = index.get((a_, ao, b_, bo))
                    if c is None:
                        add_row({"a": a_, "a_option": ao, "b": b_, "b_option": bo, "kind": "shared_station", "distance_m": 0.0,
                                 "depth_m": 0.0, "in_stock": [], "a_store": "", "b_store": "", "enforce": True, "override": ""})
                    elif not c["enforce"] and not c["in_stock"]:
                        c["enforce"], c["override"] = True, ""
                    _clear(ent, other, b["id"])
                for f in T.get("families", []):
                    for e in f.get("counts", []):
                        if e.get("offered") and not (e.get("source") == "stock" and e.get("option")):
                            _clear(ent, other, "", f["family"], e["count"])
                        if e.get("offered"):
                            _clear(e, st["id"], o["id"])
    sheet["notes"].append({"kind": NOTE, "station": ",".join(st["id"] for _, st, _, _ in added), "loadout": "",
                           "detail": "%d option(s) a research table clears (alm2/data/added_options.json): %s" % (len(added), "; ".join(
                               "%s %s (%s, %s)" % (st["id"], o["id"], x["row"].get("status", ""), x["row"].get("source", ""))
                               for x, st, o, _ in added))})
    return {"added": [{"station": st["id"], "option": o["id"], "status": x["geometry"]["status"], "arrangement": x["arrangement"],
                       "row_status": x["row"].get("status", ""), "source": x["row"].get("source", "")} for x, st, o, _ in added],
            "skipped": res.get("skipped", []), "not_measured": False}
