"""build_special: sonobuoy stores and the special / unarmed / retired sheets (split out of build.py, Task 5)."""
import hashlib
import json
import numpy as np
import os

from .icons import Icons
from . import addopts as addopts_mod
from . import config
from .mesh import euler
from . import launchers as launchers_mod
from . import layout as layout_mod
from . import parts as parts_mod
from . import partstores as partstores_mod
from . import scan
from .build_write import added_reports, launcher_reports, merge_sheets, part_reports, special_sheets, stations_hash, write_sheet


def _buoys(ac, stations, stores, dates, icons):
    """Sonobuoy chutes as one pool (DESIGN.md "Sonobuoys revised")."""
    hp = {w["index"]: w for w in ac["weapon_systems"] if w["hardpoint"]}
    pool, seen, st_list, types = [], set(), [], {}
    for st in stations:
        if st["kind"] != "buoy":
            continue
        for m in st["members"]:
            g_st = next(s for s in hp[m["system"]]["stations"] if s["index"] == m["station"])
            st_list.append({"id": st["id"], "system": m["system"], "station": m["station"],
                            "position": [float(c) for c in g_st["position"]],
                            "rotation": [float(c) for c in g_st["rotation"]], "parent": g_st.get("parent", "")})
        for o in st["options"][1:]:
            vs = o["variants"]
            for i, v in enumerate(vs):
                if v["store"]:
                    # last year this source offers it: a DateBased_ entry ends the year before the next entry
                    end = (vs[i + 1]["from"] - 1) if (o["datebased"] and i + 1 < len(vs)) else 0
                    t = types.setdefault(v["store"], {"store": v["store"], "from": v["from"], "until": end, "unit_mass_kg":
                                                      stores[v["store"]]["mass"], "store_year": v["store_year"],
                                                      "icon": v["icon"]})
                    t["from"] = min(t["from"], v["from"])
                    t["until"] = 0 if (t["until"] == 0 or end == 0) else max(t["until"], end)
            if not o["group"]:
                groups = [None]
            else:
                groups = [next(g for g in hp[o["system"]]["groups"] if g["name"].lower() == o["group"].lower())]
            g_st = next(s for s in hp[o["system"]]["stations"] if s["index"] == o["station"])
            base = np.asarray(g_st["position"], float)
            rot = np.asarray(g_st["rotation"], float)
            for g in groups:
                if g is None:
                    items = [(np.zeros(3), np.zeros(3), "")]
                    off = np.zeros(3)
                else:
                    rots = g["rotations"]
                    items = [(np.asarray(p, float), np.asarray(rots[k] if len(rots) > k else (rots[-1] if rots else (0, 0, 0)), float),
                              g["name"]) for k, p in enumerate(g["positions"])]
                    off = np.asarray(g["offset"], float) if g["offset"] is not None else np.zeros(3)
                R = euler(rot)
                for k, (p, r, gname) in enumerate(items):
                    up = base + off + R @ p
                    ur = rot + r
                    gk = (o["system"], o["station"], gname.lower(), k)
                    if gk in seen:
                        continue                      # the same group reached through another option
                    seen.add(gk)
                    pool.append({"system": o["system"], "station": o["station"], "group": gname, "index": k + 1,
                                 "unit_position": [round(float(c), 6) for c in up],
                                 "unit_rotation": [round(float(c), 4) for c in ur]})
    pool.sort(key=lambda c: (c["system"], c["station"], c["group"].lower(), c["index"]))
    first_at = {}
    out = []
    for i, c in enumerate(pool):
        key = tuple(c["unit_position"])
        dup = first_at.get(key, 0)
        first_at.setdefault(key, i + 1)
        out.append({"slot": i + 1, "system": c["system"], "station": c["station"], "group": c["group"],
                    "index": c["index"], "unit_position": c["unit_position"], "unit_rotation": c["unit_rotation"],
                    "same_place_as": dup})
    pool = out
    # other stations of the buoy weapon systems: candidates for extra buoy types (FORMAT_REQUESTS 2)
    used = {(b["system"], b["station"]) for b in st_list}
    sheet_of = {(m["system"], m["station"]): st["id"] for st in stations for m in st["members"]}
    spare = []
    for k in sorted({b["system"] for b in st_list}):
        for g_st in hp[k]["stations"]:
            key = (k, g_st["index"])
            if key in used:
                continue
            spare.append({"system": k, "station": g_st["index"], "position": [float(c) for c in g_st["position"]],
                          "rotation": [float(c) for c in g_st["rotation"]], "parent": g_st.get("parent", ""),
                          "sheet_station": sheet_of.get(key, "")})
    spare.sort(key=lambda x: (x["sheet_station"] != "", x["system"], x["station"]))
    return {"capacity": len(pool), "distinct_places": len(first_at), "stations": st_list,
            "types": [types[k] for k in sorted(types)], "pool": pool, "spare_stations": spare}


def special_stores(sheet, ac, stores, icons, facts):
    """3.7.19 (FORMAT.md 15), on the finished sheet: optional sub-models that are stores become options of their station
    (alm2/partstores.py) and launcher stations are folded into the station whose stores they carry (alm2/launchers.py).  The resumable
    steps keep measuring the sheet as it was before (build/stations_merge, scan.step_sheet_path), so no cached result goes stale;
    a sheet no rule touches is written exactly as before.  3.7.20 (FORMAT.md 16): rule C names the sensors that follow a pod
    which is no part store (`part_sensors`; stations, options and the stations_hash stay).  3.7.20c (FORMAT.md 17): rule D, first,
    adds the options a sourced research table clears (alm2/addopts.py) - the other rules see them as stock options."""
    if not sheet["stations"]:
        return                                                            # no sheet is written for this aircraft
    before = sheet["stations_hash"]
    pre = json.loads(json.dumps(sheet))                                   # the sheet before the end-of-build rules
    arep = addopts_mod.apply(sheet, ac, stores)                           # 3.7.20c, rule D
    if arep is not None:
        added_reports[ac["name"]] = arep
    added = bool(arep and arep["added"])
    lplan = launchers_mod.detect(sheet, ac, stores)
    cands, prep = partstores_mod.candidates(ac, sheet, facts, lplan["rename"])
    # 3.7.20, rule C: the sensors that follow a pod which is no part store (`part_sensors`)
    splan = partstores_mod.sensor_parts(sheet, ac, facts, {c["submodel"] for c in cands} | {q for c in cands for q in c["attached"]})
    if splan["skipped"]:
        prep = dict(prep, part_sensors_skipped=splan["skipped"])
    if prep["skipped"] or prep["reason"] or cands or splan["parts"] or splan["skipped"] or prep.get("info_not_applied"):
        part_reports[ac["name"]] = prep
    if lplan["folds"] or lplan["skipped"]:
        launcher_reports[ac["name"]] = {"folded": [], "skipped": lplan["skipped"], "parts_changed": []}
    if not cands and not lplan["folds"] and not splan["parts"] and not added:
        return
    merge_sheets.setdefault(ac["name"], pre)                              # the steps measure this one
    special_sheets[ac["name"]] = json.loads(json.dumps(pre))              # 3.7.20: the sheet before the rules (stations_special)
    if cands:
        part_reports[ac["name"]] = partstores_mod.apply(sheet, ac, stores, icons, cands, prep, partstores_mod.load(ac["name"]),
                                                        lplan["rename"])
    if lplan["folds"]:
        launcher_reports[ac["name"]] = launchers_mod.fold(sheet, ac, stores, lplan)
    if splan["parts"]:
        part_reports[ac["name"]] = dict(part_reports[ac["name"]], part_sensors=partstores_mod.follow_sensors(sheet, splan))
    if splan["skipped"]:
        part_reports[ac["name"]] = dict(part_reports[ac["name"]], part_sensors_skipped=splan["skipped"])
    if not cands and not lplan["folds"] and not added:
        return                                                            # rule C alone: no station or option changes
    sheet["stations_hash"] = stations_hash(ac, sheet["stations"])
    if cands or lplan["folds"]:
        sheet["layout"] = layout_mod.build_layout(sheet)                 # rule D alone keeps the stations' grouping
    if ac["name"] not in BROUGHT_OVER_BY_PLUGIN and sheet["stations_hash"] != before:
        # 3.7.20 (FORMAT.md 16c): saved custom loadouts of the sheet as it was before the two rules can be brought over
        sheet["brought_over_from"] = [before]
    elif ac["name"] in SHIPPED_3719 and sheet["stations_hash"] != SHIPPED_3719[ac["name"]]:
        # 3.7.20 (EA-6B ALQ-167, rule D): a sheet whose 3.7.18 hash the 3.7.19 plugin table covers names the hash 3.7.19 shipped
        sheet["brought_over_from"] = [SHIPPED_3719[ac["name"]]]


# ALM 3.7.19 shipped these four sheets without `brought_over_from`: its plugin carries their earlier hashes in a table of its own
BROUGHT_OVER_BY_PLUGIN = ("usn_ea-6b", "wp_taifun", "wp_taifun_ew", "spa_md500")
# their stations_hash as ALM 3.7.19 shipped them (review/fix3719/REPORT_3719.md)
SHIPPED_3719 = {"usn_ea-6b": "1fdd018d0756a491", "wp_taifun": "4ce9e17466f0eeec", "wp_taifun_ew": "0be5855e4e732fad", "spa_md500": "e0f61c79cb28f03f"}


def run_special(only, verbose=True):
    """`python3 -m alm2 special --only <aircraft>` (3.7.20): the two end-of-build rules applied to the sheets AS THEY ARE in
    build/stations, without a rebuild - for aircraft whose step results are stale (a rebuild would drop their count tables and
    change far more than the rules).  The input is the sheet before the rules (partstores.pre_rule_sheet): the finished sheet, or
    its build/stations_special sheet when the rules were applied before (the result is then the same sheet again).  Writes
    build/stations, build/stations_special and build/stations_merge as build does.  -> {aircraft: outcome}"""
    aircraft, stores = scan.load()
    partstores_mod.check_info(partstores_mod.load_info(), {a["name"]: a for a in aircraft})      # 3.7.20b: the table's names
    addopts_mod.check_table(addopts_mod.load_table(), {a["name"]: a for a in aircraft}, stores)   # 3.7.20c: rule D's table
    icons = Icons(stores)
    out = {}
    for ac in aircraft:
        name = ac["name"]
        if only and name not in only:
            continue
        path = os.path.join(config.BUILD, "stations", name + ".json")
        if not os.path.isfile(path):
            continue
        with open(path, "rb") as fh:
            old_sha = hashlib.sha1(fh.read()).hexdigest()
        pre = partstores_mod.pre_rule_sheet(name)
        if pre is None:
            out[name] = "the rules were applied before and build/stations_special has no sheet for it: left as it is"
            continue
        if any(n["kind"] == "unarmed" for n in pre.get("notes", [])) or sheet_override(name, "unarmed"):
            out[name] = "nothing to do"
            continue
        with open(scan.step_sheet_path(name), encoding="utf-8") as fh:
            step = json.load(fh)
        earlier = step if "final_sha1" in step else None           # an earlier merge sheet (rack merge, overlay, chart prune)
        facts = parts_mod.load_facts(name)
        if facts and facts.get("signature") != parts_mod._signature(ac, step, stores):
            facts = None
        sheet = json.loads(json.dumps(pre))
        merge_sheets.pop(name, None)
        special_sheets.pop(name, None)
        special_stores(sheet, ac, stores, icons, facts)
        m, sp = merge_sheets.pop(name, None), special_sheets.pop(name, None)
        if sp is None:
            out[name] = "nothing to do"
            continue
        new = write_sheet(sheet)
        with open(new, "rb") as fh:
            sha = hashlib.sha1(fh.read()).hexdigest()
        if earlier is not None:
            m = earlier                                            # the steps keep measuring the sheet they measured
        m["final_sha1"] = sp["final_sha1"] = sha
        write_sheet(m, os.path.join(config.BUILD, "stations_merge"))
        write_sheet(sp, os.path.join(config.BUILD, "stations_special"))
        out[name] = "applied" if sha != old_sha else "unchanged"
    if verbose:
        for k in sorted(out):
            if out[k] != "nothing to do":
                print("  %-28s %s" % (k, out[k]))
        print("special: %d sheet(s) written, %d left as they are" % (sum(1 for v in out.values() if v in ("applied", "unchanged")),
                                                                       sum(1 for v in out.values() if v not in ("applied", "unchanged"))))
    return out


UNARMED_PRESET = "Unarmed (SAR)"


def sheet_override(aircraft, kind, overrides=None):
    """TASK_356: the overrides.json entry of kind `unarmed` or `exclude` for this aircraft (exact ini name), or None.
    `unarmed` {aircraft, kind, reason, reviewed, preset?}: the sheet keeps its pylon / bay stations with only "empty", drops buoy
    stations, the buoy pool, every conflict / block / geometry row / part condition that names a removed option, and every preset
    that carries anything (a plain `preset` - default "Unarmed (SAR)" - is added when none is left); fuel and weights unchanged.
    `exclude` {aircraft, kind, reason, reviewed}: no sheet is written (an old one is moved to build/excluded/)."""
    if overrides is None:
        from .check import load_overrides
        overrides = load_overrides()
    return next((ov for ov in overrides if ov.get("kind") == kind and ov.get("aircraft") == aircraft), None)


def apply_unarmed(sheet, ac, ov):
    """overrides.json kind `unarmed` (see sheet_override): applied to the finished sheet, after every merge step, so the cached
    check / counts / contacts / bays results keep their signatures."""
    gone = {st["id"] for st in sheet["stations"] if st["kind"] == "buoy"}
    sheet["stations"] = [st for st in sheet["stations"] if st["id"] not in gone]
    for st in sheet["stations"]:
        st["options"] = st["options"][:1]
        st["capacity"] = 0
        if "families" in st:
            st["families"] = []
        if st.get("pod"):
            st["pod"] = ""
    keep = {st["id"] for st in sheet["stations"]}
    known = {(st["id"], o["id"]) for st in sheet["stations"] for o in st["options"]}
    sheet["families"] = []
    sheet["buoys"] = {"capacity": 0, "distinct_places": 0, "stations": [], "types": [], "pool": [], "spare_stations": []}
    sheet["conflicts"] = [c for c in sheet["conflicts"] if (c.get("a"), c.get("a_option")) in known and (c.get("b"), c.get("b_option")) in known]
    sheet["blocking"] = {"stock_dropped": 0, "mirror_added": 0, "geometry_kept": 0, "kept": []}
    sheet["geometry"]["airframe"] = [r for r in sheet["geometry"].get("airframe", []) if (r.get("station"), r.get("option")) in known]
    for part in sheet["parts"]:
        for key in ("shown_when", "hidden_when"):
            # every condition needs a store on its station (option "" = any store): none can hold any more
            part[key] = [c for c in part.get(key, []) if c.get("option") and (c["station"], c["option"]) in known]
    pc = sheet["parts_check"]
    pc["floating"] = [f for f in pc.get("floating", []) if (f.get("station"), f.get("option")) in known]
    if "split_sides" in pc:
        for x in pc["split_sides"]:
            for sd in x["sides"]:
                sd["not_carried"] = [y for y in sd["not_carried"] if (y.get("station"), y.get("option")) in known]
                sd["other_side_touching"] = [y for y in sd["other_side_touching"] if (y.get("station"), y.get("option")) in known]
    label = lambda p: p["name"] + ("@" + p["nation"] if p.get("nation") else "")
    dropped = [label(p) for p in sheet["presets"] if p["picks"]]
    sheet["presets"] = [p for p in sheet["presets"] if not p["picks"]]
    kept = {label(p) for p in sheet["presets"]} | {p["name"] for p in sheet["presets"]}
    if not sheet["presets"]:
        # nothing loaded: the parts a store would show stay hidden
        sheet["presets"].append({"name": ov.get("preset") or UNARMED_PRESET, "nation": "", "date": 0, "picks": [],
                                 "hide": [r["name"] for r in sheet["parts"] if r.get("default") == "hidden"],
                                 "sensors_to_remove": "", "extras": [], "other_systems": []})
    # the part rules' stock differences and the preset counts of the parts check, for the presets that are left (an empty preset's
    # outcome does not change: no removed condition could hold without a store)
    for part in sheet["parts"]:
        if "differs" in part:
            part["differs"] = [d for d in part["differs"] if d.get("loadout") in kept]
            part["exact"] = not part["differs"]
    bad = {d.get("loadout") for r in sheet["parts"] for d in r.get("differs", [])}
    pc["presets"] = len(sheet["presets"])
    pc["presets_reproduced"] = sum(1 for p in sheet["presets"] if label(p) not in bad and p["name"] not in bad)
    pc["differences"] = sum(len(r.get("differs", [])) for r in sheet["parts"])
    lay = sheet["layout"]
    lay["row"] = [r for r in lay.get("row", []) if r.get("kind") != "buoys" and (not r.get("station") or r["station"] in keep)]
    for r in lay["row"]:
        r["slots"] = [x for x in r.get("slots", []) if (x if isinstance(x, str) else x.get("station", "")) in keep]
        r["pods"] = []
    lay["pods"] = []
    if "bay" in lay:
        lay["bay"]["presets"] = []
        lay["bay"]["stock_breaks"] = []
    lay["buoys"] = {"stations": [], "presets": []}
    lay["buoys_under_bay"] = False
    st_ = sheet["strip"]
    st_["points"] = [x for x in st_.get("points", []) if x.get("station") in keep]
    st_["columns"] = [c for c in st_.get("columns", []) if all(x.get("station") in keep for x in c.get("slots", []))]
    sheet["stations_hash"] = stations_hash(ac, sheet["stations"])
    sheet["notes"].append({"kind": "unarmed", "station": "", "loadout": "",
                           "detail": "%s (%s). No weapon, sonobuoy or rocket-pod options; stock loadouts not offered: %s"
                                     % (ov.get("reason", ""), ov.get("reviewed", ""), ", ".join(dropped) or "-")})


def retire_sheet(name, folder=None):
    """TASK_356: an excluded aircraft's old sheet is moved out of build/stations to build/excluded/ (not deleted)."""
    folder = folder or os.path.join(config.BUILD, "stations")
    src = os.path.join(folder, name + ".json")
    if not os.path.isfile(src):
        return None
    dst_dir = os.path.join(os.path.dirname(folder.rstrip("/")), "excluded")
    os.makedirs(dst_dir, exist_ok=True)
    dst = os.path.join(dst_dir, name + ".json")
    os.replace(src, dst)
    return dst
