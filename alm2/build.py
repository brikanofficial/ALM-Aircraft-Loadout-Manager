"""build: one sheet per aircraft (format v2, see FORMAT.md) -> build/stations/<aircraft>.json

A sheet is derived from the scan records only (plus, when present, the geometry
results in build/check/), so running build twice gives byte-identical files.
"""
import hashlib
import json
import os

import csv

import numpy as np

from . import FORMAT_REVISION, FORMAT_VERSION, config, scan
from . import split as split_mod
from . import contacts as contacts_mod
from . import substitute as substitute_mod
from . import buoyres
from . import bays as bays_mod
from .mesh import euler
from . import parts as parts_mod
from . import counts as counts_mod
from . import families as families_mod
from . import strip as strip_mod
from . import layout as layout_mod
from . import mirror as mirror_mod
from . import carriage as carriage_mod
from . import racks as racks_mod
from . import charts, rackrules
from . import overlays as overlays_mod
from . import launchers as launchers_mod
from . import partstores as partstores_mod
from . import addopts as addopts_mod
from . import sweep as sweep_mod
from .dates import Dates
from .icons import Icons

U = config.UNIT_M
MERGE_DX, MERGE_DY, MERGE_DZ = 0.25, 0.60, 1.20      # meters: alternative stations of one pylon
PAIR_TOL = 0.05                                       # meters


overlay_reports = {}


def r3(x):
    return round(float(x) + 0.0, 3)


def station_id(k, j):
    return "W%dS%d" % (k, j)


def _stock_usage(ac, stores, issues):
    """-> (uses, loaded)
    uses[(k, j)][(ref, group)] = {"loadouts": [...], "dates": [...], "nations": set(), "table": [(from, store or None)]}
        ref = the store name, or the DateBased_<Name> key as written in the aircraft file
    loaded[loadout index][(k, j)] = (ref, group) as the game would load it"""
    hp = {w["index"]: w for w in ac["weapon_systems"] if w["hardpoint"]}
    uses, loaded = {}, []
    for lo in ac["loadouts"]:
        cur = {}
        for entry in lo["systems"]:
            w = hp[entry["system"]]
            groups = {g["name"].lower(): g for g in w["groups"]}
            aborted = False
            for st in entry["stations"]:
                key = (w["index"], st["station"])
                if aborted:
                    issues.append({"kind": "station_not_loaded", "loadout": lo["name"], "station": station_id(*key),
                                   "detail": "the game stops loading this weapon system at the missing file above"})
                    continue
                grp = st["group"]
                n_pos = 1
                if grp:
                    g = groups.get(grp.lower())
                    n_pos = len(g["positions"]) if g else 0
                    if n_pos == 0:
                        issues.append({"kind": "group_without_positions", "loadout": lo["name"],
                                       "station": station_id(*key),
                                       "detail": "'%s': %sPositions missing or empty - the game places nothing" % (st["raw"], grp)})
                        continue
                alts = st["alternatives"]
                is_db = st["ref"].startswith("DateBased_")
                seq = []
                subst = None
                for year, ammo in alts:
                    if ammo is None:
                        seq.append((year, None))
                        continue
                    od = None if is_db else substitute_mod.outdated_for(ammo, stores)
                    if od is not None:
                        # outdated mods (Brikan 2026-12-12, FORMAT.md 10c): ALM loads the straight replacement instead
                        issues.append({"kind": "outdated_substituted", "loadout": lo["name"], "station": station_id(*key),
                                       "detail": "%s is a store of an outdated mod (%s): ALM uses %s (%s) instead" % (
                                           ammo, substitute_mod.OUTDATED_LAYERS.get(od["outdated_layer"], "not installed"),
                                           od["substitute"], substitute_mod.POOL_TITLE.get(od["layer"], od["layer"]))})
                        subst = (ammo.lower(), od)
                        seq.append((year, od["substitute"]))
                        continue
                    if stores.get(ammo.lower()) is None:
                        # TASK_354: a plain value naming a file no layer ships takes the substitute (base game, then Euromod -
                        # Main Pack; alm2/substitute.py) in ALM's options and its copy of the stock loadout
                        sub = None if is_db else substitute_mod.substitute_for(ammo, stores)
                        if sub is not None and substitute_mod.outdated_for(sub["substitute"], stores) is not None:
                            od2 = substitute_mod.outdated_for(sub["substitute"], stores)    # 10c: a substitute of an outdated mod
                            sub = dict(sub, substitute=od2["substitute"], layer=od2["layer"])
                        if sub is not None:
                            issues.append({"kind": "ammunition_substituted", "loadout": lo["name"], "station": station_id(*key),
                                           "detail": "ammunition/%s.ini is in no enabled layer: ALM uses %s (%s) instead; the game's own "
                                                     "loadout stops loading this weapon system there" % (
                                                         ammo, sub["substitute"], substitute_mod.POOL_TITLE.get(sub["layer"], sub["layer"]))})
                            subst = (ammo.lower(), sub)
                            seq.append((year, sub["substitute"]))
                            continue
                        issues.append({"kind": "missing_ammunition", "loadout": lo["name"], "station": station_id(*key),
                                       "detail": "ammunition/%s.ini is in no enabled layer" % ammo})
                        if not is_db:
                            aborted = True
                        seq.append((year, None))
                        continue
                    seq.append((year, ammo.lower()))
                if not any(a[1] for a in seq):
                    continue
                ref = st["ref"] if is_db else (subst[1]["substitute"] if subst else st["ref"].lower())
                u = uses.setdefault(key, {}).setdefault((ref, grp), {
                    "loadouts": [], "dates": [], "nations": set(), "all_nations": False, "table": seq})
                if subst:
                    u.setdefault("substituted_from", [])
                    if subst[0] not in u["substituted_from"]:
                        u["substituted_from"].append(subst[0])
                    u["substitute_layer"] = subst[1]["layer"]
                label = lo["name"] + ("@" + lo["nation"] if lo["nation"] else "")
                if label not in u["loadouts"]:
                    u["loadouts"].append(label)
                u["dates"].append(lo["date"])
                if lo["nation"]:
                    u["nations"].add(lo["nation"])
                else:
                    u["all_nations"] = True
                cur[key] = (ref, grp)
        loaded.append(cur)
    return uses, loaded


MIRROR_DX, MIRROR_DYZ = 0.12, 0.05    # meters: game stations that mirror each other (|x| within MIRROR_DX, y and z within MIRROR_DYZ)


def mirror_map(info):
    """Mirror partners of game stations, left <-> right (greedy by distance): {key: partner key}."""
    left = [k for k in info if info[k]["pos"][0] < -config.CENTER_TOL_M]
    right = [k for k in info if info[k]["pos"][0] > config.CENTER_TOL_M]
    cands = []
    for a in left:
        p = info[a]["pos"]
        for b in right:
            q = info[b]["pos"]
            if info[a]["bay"] != info[b]["bay"]:
                continue
            dx, dy, dz = abs(p[0] + q[0]), abs(p[1] - q[1]), abs(p[2] - q[2])
            if dx <= MIRROR_DX and dy <= MIRROR_DYZ and dz <= MIRROR_DYZ:
                cands.append((dx + dy + dz, a, b))
    out = {}
    for _, a, b in sorted(cands):
        if a not in out and b not in out:
            out[a], out[b] = b, a
    return out


def _slots(ac, uses, loaded, stores, completed=()):
    """Group game stations into sheet stations: alternatives on one pylon share a row.  Mirror-aware (revision 10): stations
    with a mirror partner are grouped on the pair's AVERAGE lateral position, the left side and the center first (nearest fitting
    row), then every right row is the mirror of a left row when all partners fit together; the rest of the right side (no
    partner, or a partner set that does not fit) is grouped on its own.  A small modeling offset between the two sides (F/A-18E
    aam9 +1.905 / aam10 -1.985) no longer puts a store in a different row on one side."""
    hp = {w["index"]: w for w in ac["weapon_systems"] if w["hardpoint"]}
    info = {}
    for k, w in hp.items():
        bay_sys = bool(w["open_animation"] or w["hide_weapons_key"])
        for st in w["stations"]:
            key = (k, st["index"])
            if key in uses:
                sono = all(stores[v]["type"] == "sonobuoy" for u in uses[key].values() for _, v in u["table"] if v)
                explicit = bool(st["carriage_key"] or w["carriage"])
                info[key] = {"pos": [c * U for c in st["position"]], "st": st,
                             "bay": bay_sys or st["carriage"].lower() == "internal" or (sono and not explicit)}
    co = set()
    for cur in loaded:
        ks = sorted(cur)
        for a in ks:
            for b in ks:
                if a < b:
                    co.add((a, b))

    def side(x):
        return "C" if abs(x) < config.CENTER_TOL_M else ("L" if x < 0 else "R")

    mirror = mirror_map(info)
    # TASK_350: stations filled by mirror completion are co-loaded like the mirror image of their sources' stock co-loading
    targets = set(completed)
    if targets:
        for a, b in sorted(co):
            a2, b2 = mirror.get(a), mirror.get(b)
            if a2 and b2 and a2 != b2 and (a2 in targets or b2 in targets):
                co.add((min(a2, b2), max(a2, b2)))
    eff = {}
    for key, v in info.items():
        p = list(v["pos"])
        m = mirror.get(key)
        if m is not None:
            ax = (abs(p[0]) + abs(info[m]["pos"][0])) / 2
            p[0] = ax if p[0] > 0 else -ax
        eff[key] = p

    def fits(key, sl):
        p = eff[key]
        for m in sl:
            q = eff[m]
            if (min(key, m), max(key, m)) in co or info[m]["bay"] != info[key]["bay"] or side(info[key]["pos"][0]) != side(info[m]["pos"][0]) \
                    or abs(p[0] - q[0]) > MERGE_DX or abs(p[1] - q[1]) > MERGE_DY or abs(p[2] - q[2]) > MERGE_DZ:
                return False
        return True

    def dist(key, sl):
        p = eff[key]
        return min(sum((a - b) ** 2 for a, b in zip(p, eff[m])) for m in sl)

    def place(keys, slots):
        for key in keys:
            cands = [sl for sl in slots if fits(key, sl)]
            if cands:
                min(cands, key=lambda sl: (dist(key, sl), slots.index(sl))).append(key)
            else:
                slots.append([key])

    first = sorted(k for k in info if side(info[k]["pos"][0]) != "R")
    slots = []
    place(first, slots)
    rest = sorted(k for k in info if side(info[k]["pos"][0]) == "R")
    taken = set()
    for sl in list(slots):
        if side(info[sl[0]]["pos"][0]) != "L":
            continue
        mates = [mirror.get(m) for m in sl]
        if any(m is None or m in taken for m in mates):
            continue
        ok = all((min(a, b), max(a, b)) not in co for a in mates for b in mates if a != b)
        if ok:
            slots.append(sorted(mates))
            taken.update(mates)
    right_slots = []
    place([k for k in rest if k not in taken], right_slots)
    slots += right_slots
    out = []
    for sl in slots:
        sl.sort()
        pos = list(info[sl[0]]["pos"])                 # the row is drawn at its first game station
        out.append({"members": sl, "pos": pos, "side": side(pos[0]), "bay": info[sl[0]]["bay"], "info": info, "mirror": mirror})
    return out


def _names_and_pairs(slots):
    slots.sort(key=lambda s: (round(s["pos"][0], 2), -round(s["pos"][2], 2), round(s["pos"][1], 2), s["members"][0]))
    for i, s in enumerate(slots):
        s["id"] = station_id(*s["members"][0])
        s["order"] = i + 1
        s["pair"] = ""
    left = [s for s in slots if s["side"] == "L" and not s["bay"]]
    right = [s for s in slots if s["side"] == "R" and not s["bay"]]
    cands = []
    for a in left:
        mir = a.get("mirror") or {}
        for b in right:
            d = min(max(abs(p[0] + q[0]), abs(p[1] - q[1]), abs(p[2] - q[2]))
                    for p in (a["info"][m]["pos"] for m in a["members"])
                    for q in (b["info"][m]["pos"] for m in b["members"]))
            # revision 10: rows whose game stations are mirror partners pair up even with a small lateral offset (MIRROR_DX)
            mates = sum(1 for m in a["members"] if mir.get(m) in b["members"])
            if d <= PAIR_TOL or mates:
                cands.append((0 if mates == len(a["members"]) == len(b["members"]) else 1, d, a["order"], b["order"], a, b))
    for _, d, _, _, a, b in sorted(cands, key=lambda c: c[:4]):
        if not a["pair"] and not b["pair"]:
            a["pair"], b["pair"] = b["id"], a["id"]
    # display names: bays, centerline front to back, sides numbered from the fuselage outward
    bays = [s for s in slots if s["bay"]]
    for i, s in enumerate(sorted(bays, key=lambda s: (-s["pos"][2], s["pos"][0], s["order"]))):
        s["name"] = "Bay" if len(bays) == 1 else "Bay %d" % (i + 1)
    center = [s for s in slots if s["side"] == "C" and not s["bay"]]
    for i, s in enumerate(sorted(center, key=lambda s: (-s["pos"][2], s["order"]))):
        s["name"] = "Center" if len(center) == 1 else "Center %d" % (i + 1)
    for side_slots, word in ((left, "Left"), (right, "Right")):
        for i, s in enumerate(sorted(side_slots, key=lambda s: (round(abs(s["pos"][0]), 2), -round(s["pos"][2], 2), s["order"]))):
            s["name"] = "%s %d" % (word, i + 1)


def option_kind(s):
    t = s["type"]
    if t == "sonobuoy":
        return "buoy"
    if t == "fueltank":
        return "tank"
    if t == "container":
        return "rack" if s["round"] else "pod"
    return "weapon"


def _option(key, ref, group, u, ac, stores, dates, icons):
    k, j = key
    w = next(w for w in ac["weapon_systems"] if w["index"] == k)
    g = next((g for g in w["groups"] if g["name"].lower() == group.lower()), None) if group else None
    count = len(g["positions"]) if g else 1
    is_db = ref.startswith("DateBased_")
    variants = []
    for year_from, store in u["table"]:
        if store is None:
            variants.append({"from": year_from, "store": "", "type": "", "kind": "", "round": "", "rounds": 0,
                             "mass_kg": 0.0, "fuel_kg": 0.0, "store_year": 0, "year_source": "", "icon": "",
                             "store_layer": ""})
            continue
        s = stores[store]
        rnd = stores.get(s["round"]) if s["round"] else None
        n_att = len(s["attachments"]) if rnd else 0
        unit_mass = s["mass"] + (n_att * rnd["mass"] if rnd else 0.0)
        unit_fuel = s["fuel"] + (n_att * rnd["fuel"] if rnd else 0.0)
        sy, src = dates.year(store)
        variants.append({"from": year_from, "store": store, "type": s["type"], "kind": option_kind(s),
                         "round": s["round"] if rnd else "", "rounds": count * n_att,
                         "mass_kg": round(count * unit_mass, 1), "fuel_kg": round(count * unit_fuel, 1),
                         "store_year": sy, "year_source": src, "icon": icons.icon(store, sy or year_from),
                         "store_layer": s["layer"]})
    lo_date = min(u["dates"]) if u["dates"] else 0
    if is_db:
        # availability of a date-based option follows its own table, as the game resolves it
        first = next(v for v in variants if v["store"])
        year = first["from"]
        until = variants[-1]["from"] - 1 if not variants[-1]["store"] else 0
        year_source = "datebased"
    else:
        year, year_source = variants[0]["store_year"], variants[0]["year_source"]
        if year == 0 and lo_date > 0:
            year, year_source = lo_date, "stock"
        elif u["dates"] and year > lo_date:
            # Brikan 2026-12-19: "we do not touch the stock loadouts". A store year never makes a stock option later than the
            # earliest stock loadout that carries it (an undated loadout: always), so every stock loadout stays loadable in ALM.
            year, year_source = lo_date, "stock loadout (store %d)" % year
        until = 0
    kinds = [v["kind"] for v in variants if v["store"]]
    extra = {"mirrored_from": u["mirrored_from"], "mirror_option": u["mirror_option"]} if u.get("mirrored_from") else {}
    if u.get("substituted_from"):         # TASK_354: the stock value names a missing file; ALM loads this store instead
        extra.update(substituted_from=",".join(u["substituted_from"]), substitute_layer=u["substitute_layer"])
    return dict({
        "id": "%d.%d:%s%s" % (k, j, ref, "|" + group if group else ""),
        "system": k, "station": j,
        "value": ref + ("|" + group if group else ""),
        "datebased": ref if is_db else "",
        "group": group, "count": count,
        "kind": kinds[0] if kinds else "",
        "year": year, "until": until, "year_source": year_source,
        "variants": variants,
        "nations": [] if u["all_nations"] else sorted(u["nations"]),
        "loadouts": list(u["loadouts"]),
    }, **extra)


def buoy_role(group):
    g = group.lower()
    if "vlad" in g:
        return "VLAD"
    if "active" in g:
        return "active"
    return "passive"

# the split (Task 5): every name that lived here still imports from here
from .build_overrides import load_limits, load_mass_overrides, apply_mass_override, _ORIGIN, origin_for, load_shared_stations, apply_shared_stations, load_part_clears, apply_part_clears, load_vto_limits
from .build_special import _buoys, special_stores, BROUGHT_OVER_BY_PLUGIN, SHIPPED_3719, run_special, UNARMED_PRESET, sheet_override, apply_unarmed, retire_sheet
from .build_notes import _counts_missing, apply_counts, prune_dead_clears, rack_research_note, prune_chart_families, chart_note
from .build_write import stations_hash, NOT_MEASURED, sheet_reports, mirror_reports, bay_reports, merge_sheets, special_sheets, rack_reports, part_reports, launcher_reports, added_reports, apply_check, write_sheet, _split_into_sheet, _side_split_into_sheet, load_check, write_buildwide



def build_sheet(ac, stores, dates, icons, check=None, limits=None, facts=None, fam=None, counts=None, strip=None,
                vto_limits=None, sonar_lookup=None):
    issues = [dict(kind=i["kind"], station=station_id(i["system"], i["station"]) if "station" in i else "",
                   loadout=i.get("loadout", ""), detail=i.get("detail", "")) for i in ac["issues"]
              if i["kind"] != "hidden_part_not_a_submodel"]
    new_issues = []
    uses, loaded = _stock_usage(ac, stores, new_issues)
    seen = set()
    for i in new_issues:
        t = (i["kind"], i["station"], i["detail"])
        if t in seen:
            continue
        seen.add(t)
        issues.append({"kind": i["kind"], "station": i["station"], "loadout": i["loadout"], "detail": i["detail"]})
    # TASK_350: unused game stations take the options of their used mirror station (alm2/mirror.py)
    mrep = mirror_mod.complete(ac, uses, stores)
    for b in ac.get("unparsed_stations", []):
        issues.append({"kind": "station_position_unreadable", "station": station_id(b["system"], b["station"]), "loadout": "",
                       "detail": "Station%d=%s: the game cannot read this position (float parse fails; a single '/' is no comment) "
                                 "and places the station at 0,0,0" % (b["station"], b["text"].strip())})
    slots = _slots(ac, uses, loaded, stores, [(int(a["target"].split(".")[0]), int(a["target"].split(".")[1])) for a in mrep["added"]])
    _names_and_pairs(slots)
    hp = {w["index"]: w for w in ac["weapon_systems"] if w["hardpoint"]}
    stations = []
    opt_id = {}                                         # (k, j, store, group) -> (station id, option id)
    for sl in slots:
        opts = [{"id": "empty", "system": 0, "station": 0, "value": "", "datebased": "", "group": "", "count": 0,
                 "kind": "", "year": 0, "until": 0, "year_source": "", "variants": [], "nations": [], "loadouts": []}]
        real = []
        for m in sl["members"]:
            for (ref, group), u in uses[m].items():
                o = _option(m, ref, group, u, ac, stores, dates, icons)
                real.append(o)
                opt_id[(m[0], m[1], ref, group)] = (sl["id"], o["id"])
        real.sort(key=lambda o: (o["kind"], o["value"].lower(), o["system"], o["station"]))
        st0 = sl["info"][sl["members"][0]]["st"]
        kinds = {o["kind"] for o in real}
        if kinds == {"buoy"}:
            kind = "buoy"
        elif sl["bay"]:
            kind = "bay"
        elif kinds == {"tank"}:
            kind = "tank"
        elif kinds == {"pod"}:
            kind = "pod"
        else:
            kind = "pylon"
        groups = list(dict.fromkeys(o["group"] for o in real if o["group"]))
        stations.append({
            "id": sl["id"], "order": sl["order"], "name": sl["name"],
            "stock_name": " / ".join(dict.fromkeys(sl["info"][m]["st"]["comment"] for m in sl["members"]
                                                   if sl["info"][m]["st"]["comment"])),
            "kind": kind,
            "role": buoy_role(groups[0] if groups else "") if kind == "buoy" else "",
            "role_group": (groups[0] if groups else "") if kind == "buoy" else "",
            "capacity": max(o["count"] for o in real),
            "side": sl["side"], "pair": sl["pair"], "bay": sl["bay"],
            "carriage": st0["carriage"],
            "pos_m": [r3(c) for c in sl["pos"]],
            "members": [{"system": m[0], "station": m[1]} for m in sl["members"]],
            "options": opts + real,
        })
    # internal rows are named after what they are: sonobuoy chutes by role, the rest as bays
    buoys = [st for st in stations if st["kind"] == "buoy"]
    for st in buoys:
        same = [b for b in buoys if b["role"] == st["role"]]
        st["name"] = "Buoys %s" % st["role"] + ("" if len(same) == 1 else " %d" % (same.index(st) + 1))
    bays = sorted((st for st in stations if st["bay"] and st["kind"] != "buoy"), key=lambda st: (-st["pos_m"][2], st["pos_m"][0], st["order"]))
    for i, st in enumerate(bays):
        st["name"] = "Bay" if len(bays) == 1 else "Bay %d" % (i + 1)
    presets = []
    for lo, cur in zip(ac["loadouts"], loaded):
        picks = []
        for key in sorted(cur):
            sid, oid = opt_id[(key[0], key[1], cur[key][0], cur[key][1])]
            picks.append({"station": sid, "option": oid})
        picks.sort(key=lambda p: next(s["order"] for s in stations if s["id"] == p["station"]))
        presets.append({
            "name": lo["name"], "nation": lo["nation"], "date": lo["date"],
            "picks": picks,
            "hide": lo["hide"],
            "sensors_to_remove": lo["sensors_to_remove"],
            "extras": [{"system": e["system"], "key": e["key"], "value": e["value"]} for e in lo["extras"]],
            "other_systems": [{"system": o["system"], "section": o["section"], "replaces": o["replaces"]}
                              for o in lo["other_sections"]],
        })
    # weapon families, option racks, station families (revision 5); before the part rules (rack conditions)
    fam = fam or families_mod.build_families([ac], stores, dates)
    sheet_families = counts_mod.annotate(ac, stations, stores, fam, icons)
    # TASK_352: rack positions modeled as game stations (AV-8B+ "Ter" 18-29) - the pylon carries their families (count 1 is
    # solved on the pylon itself); racks_mod.merge folds the positions into the pylon after every per-station result is in
    rack_list = racks_mod.augment(ac, stations, presets)
    if facts and facts.get("signature") != parts_mod._signature(ac, {"stations": stations}, stores):
        issues.append({"kind": "parts_geometry_stale", "station": "", "loadout": "",
                       "detail": "build/parts/%s.json was measured for other data; part rules use stock evidence only "
                                 "until `python3 -m alm2 parts` runs again" % ac["name"]})
        facts = None
    parts, parts_report = parts_mod.derive(ac, stations, presets, facts)
    carriage_mod.add_part_conditions(ac["name"], stations, parts)     # TASK_352: USAF F-4 single on the MAU-12 shows it
    carriage_mod.research_part_conditions(ac["name"], stations, parts)   # TASK_359: TER direct on the MAU-12 (research)
    lim = (limits or {}).get(ac["name"])
    vto = (vto_limits or {}).get(ac["name"])
    if not ac["mass"]["empty_given"]:
        issues.append({"kind": "empty_mass_not_given", "station": "", "loadout": "",
                       "detail": "[%s] EmptyMass missing: the game uses %s kg%s" % (
                           ac["mass"]["section"], "8669" if ac["mass"]["section"] == "Performance" else "1000",
                           "; takeoff weight against the researched limit cannot be computed" if lim else "")})
    unused = sum(1 for w in hp.values() for st in w["stations"] if (w["index"], st["index"]) not in uses)
    sheet = {
        "format": FORMAT_VERSION,
        "revision": FORMAT_REVISION,
        "aircraft": ac["name"],
        "layer": ac["layer"], "layer_title": ac["layer_title"],
        "unit_type": ac["unit_type"],
        **({"origin": origin_for(ac["name"])} if origin_for(ac["name"]) else {}),     # TASK_371: design's country of origin
        "stations_hash": stations_hash(ac, stations),
        "max_takeoff_weight_kg": lim["mtow_kg"] if lim else 0,
        "max_takeoff_weight_source": lim["source"] if lim else "",
        "max_takeoff_weight_confidence": lim["confidence"] if lim else "",
        "vertical_takeoff_weight_kg": vto["vto_kg"] if vto else 0,
        "vertical_takeoff_weight_source": vto["source"] if vto else "",
        "vertical_takeoff_weight_confidence": vto["confidence"] if vto else "",
        "mass": {"empty_kg": ac["mass"]["empty_kg"], "empty_key": "[%s] EmptyMass" % ac["mass"]["section"],
                 "empty_given": ac["mass"]["empty_given"],
                 "max_fuel_kg": ac["mass"]["max_fuel_kg"], "fuel_key": "[%s] MaxFuel" % ac["mass"]["section"],
                 "fuel_given": ac["mass"]["fuel_given"]},
        "unused_game_stations": unused,
        "fixed_systems": [{"system": w["index"], "type": w["type"], "name": w["system_name"],
                           "kind": "gun" if w["type"].lower() in ("ciws", "gun") else
                           "countermeasure" if w["type"].lower() in ("chaff", "noisemaker", "flare") else "fixed"}
                          for w in ac["weapon_systems"] if not w["hardpoint"]],
        "stations": stations,
        "families": sheet_families,
        "strip": strip_mod.empty_strip(),
        "layout": layout_mod.empty_layout(),
        "buoys": _buoys(ac, stations, stores, dates, icons),
        "conflicts": [],
        "parts": parts,
        "parts_check": {"geometry": parts_report["geometry"], "presets": parts_report["presets"],
                        "presets_reproduced": parts_report["presets_reproduced"],
                        "differences": parts_report["differences"],
                        "floating": parts_report["floating"]},
        "presets": presets,
        "geometry": {"checked": False, "margin_m": 0.0, "airframe": []},
        "notes": issues,
    }
    from . import counts_common as _cc, refdata as _refdata
    ref = _refdata.summary(_cc.APPLIED.get(ac["name"]))                     # 2026-12-19: what the reference research changed here
    if ref:
        sheet["reference"] = ref
    apply_mass_override(sheet, ac, load_mass_overrides().get(ac["name"]))    # TASK_371
    # 2.0.4: researched sonobuoy list (research/buoys/buoy_research.json): tied to the airframe, no end of life
    buoyres.apply(ac["name"], ac["layer"], sheet["buoys"], stores, dates.year, icons.icon, sheet["notes"])
    if check:
        apply_check(sheet, check)
    if counts is not None:
        apply_counts(sheet, ac, stores, counts)
    else:
        _counts_missing(sheet)
    rack_research_note(sheet, ac, stores, bool(rack_list), counts)        # TASK_359
    if strip is not None:
        strip_mod.apply(sheet, ac, strip)
    # revision 7 (TASK_34): family categories, buoy roles, the compact row (station grouping) and the internal-stores data
    buoy_stores = [t["store"] for t in sheet["buoys"]["types"]]
    gpos = {"%d.%d" % (w["index"], s["index"]): [c * U for c in s["position"]] for w in ac["weapon_systems"] if w["hardpoint"] for s in w["stations"]}
    # TASK_344b (F-14 only): the Phoenix pallet islands - shown per station by the plugin, colliders for other stations' stores
    if split_mod.spec(ac["name"]):
        _split_into_sheet(sheet, facts, parts_report)
    # TASK_350 / TASK_353: wing-spanning racks / rails / pylons split per side - each wing's half shown by its own side's stations
    if facts and facts.get("side_split"):
        _side_split_into_sheet(sheet, facts, parts_report)
    # TASK_349: exact contacts (rounds of one arrangement, stores vs parts other stations show) - `python3 -m alm2 contacts`
    contacts = contacts_mod.load(ac["name"])
    if contacts is None:
        if sheet["stations"]:
            sheet["notes"].append({"kind": "contacts_not_computed", "station": "", "loadout": "",
                                   "detail": "run `python3 -m alm2 contacts` (then build) to check rounds and parts exactly"})
    elif contacts.get("error") or contacts.get("signature") != contacts_mod.signature_for(ac, sheet, stores):
        sheet["notes"].append({"kind": "contacts_stale", "station": "", "loadout": "",
                               "detail": contacts.get("error", "")[:200] or "build/contacts/%s.json was computed for other data; "
                               "run `python3 -m alm2 contacts` again" % ac["name"]})
        contacts = None
    contacts_mod.into_sheet(sheet, contacts)
    # TASK_354: clashes between the stores of different internal-bay positions - `python3 -m alm2 bays`; the bay subsets first
    # (layout.add_bay_subsets, also called by layout.apply: a no-op then) so that their clears are written too
    bay_ids = {st["id"] for st in sheet["stations"] if st["kind"] == "bay"}
    if bay_ids:
        layout_mod.add_bay_subsets(sheet, bay_ids)
    if bays_mod.needed(sheet):
        bres = bays_mod.load(ac["name"])
        if bres is None:
            sheet["notes"].append({"kind": "bays_not_computed", "station": "", "loadout": "",
                                   "detail": "run `python3 -m alm2 bays` (then build) to check the bay positions against each other"})
        elif bres.get("error") or bres.get("signature") != bays_mod.signature(ac, sheet, stores):
            sheet["notes"].append({"kind": "bays_stale", "station": "", "loadout": "",
                                   "detail": bres.get("error", "")[:200] or "build/bays/%s.json was computed for other data; "
                                   "run `python3 -m alm2 bays` again" % ac["name"]})
            bres = None
        bay_reports[ac["name"]] = bays_mod.into_sheet(sheet, bres, ac, stores)
    if rack_list:
        # TASK_352: the steps measure the unmerged sheet (scan.step_sheet_path); the published one has one station per pylon
        pre = json.loads(json.dumps(sheet))
        layout_mod.apply(pre, stores, sonar_lookup(buoy_stores) if (sonar_lookup and buoy_stores) else {}, gpos)
        merge_sheets[ac["name"]] = pre
        rrep = racks_mod.merge(sheet, ac, rack_list, stores)
        for prob in rrep["problems"]:
            sheet["notes"].append({"kind": "rack_merge_problem", "station": "", "loadout": "", "detail": prob})
        sheet["stations_hash"] = stations_hash(ac, sheet["stations"])
        rack_reports[ac["name"]] = rrep
    # TASK_359: one report-only note per finding (the counts step and racks.merge may both see a merged rack entry)
    seen_n, notes_ = set(), []
    for x in sheet["notes"]:
        k = (x["kind"], x["station"], x["detail"])
        if x["kind"] in ("rack_cap_tolerance", "stock_over_max_kg") and k in seen_n:
            continue
        seen_n.add(k)
        notes_.append(x)
    sheet["notes"] = notes_
    chart_note(sheet, ac, counts)                                         # TASK_366 (after contacts and the rack merge)
    prune_dead_clears(sheet)                                              # TASK_359
    nshared = apply_shared_stations(sheet, load_shared_stations().get(ac["name"]))     # TASK_371: one real station, one load
    npc, npc_added, npc_missing = apply_part_clears(sheet, load_part_clears().get(ac["name"]))   # TASK_372: other stations' parts in the way
    if npc or npc_missing:
        sheet["notes"].append({"kind": "part_clears", "station": "", "loadout": "",
                               "detail": "%d ALM-rack entries clear %d picks of other stations whose sub-model (pylon rail, launcher, rack) "
                                         "is in the way (research/part_clears_372.json)%s" % (npc, npc_added,
                                         "; %d rows without their entry" % npc_missing if npc_missing else "")})
    if nshared:
        sheet["notes"].append({"kind": "shared_stations", "station": "", "loadout": "",
                               "detail": "%d pairs of game stations are one real station each (research/shared_stations.json): one load "
                                         "per pair" % nshared})
    # TASK_367: ALM station overlay - the steps keep measuring the stock rows (scan.step_sheet_path), then the overlay's rows and
    # option specs join the sheet before the layout is made
    ovr = ac.get("overlay")
    if ovr and overlays_mod.active(ac):
        pre = json.loads(json.dumps(sheet))
        layout_mod.apply(pre, stores, sonar_lookup(buoy_stores) if (sonar_lookup and buoy_stores) else {}, gpos)
        merge_sheets.setdefault(ac["name"], pre)
        orep = overlays_mod.into_sheet(sheet, ac, stores, dates, icons, fam)
        for prob in orep["problems"]:
            sheet["notes"].append({"kind": "overlay_problem", "station": "", "loadout": "", "detail": prob})
        sheet["notes"].append({"kind": "overlay_added", "station": ",".join(orep["rows"]), "loadout": "",
                               "detail": "overlay %s (%s): +%d rows, +%d station families; geometry of the overlay options unchecked"
                                         % (ovr["hash"], ovr["state"], len(orep["rows"]), len(orep["families"]))})
        for s_ in ovr["stations"]:
            gpos["%d.%d" % (s_["system"], s_["index"])] = [c * U for c in s_["position"]]
        sheet["stations_hash"] = stations_hash(ac, sheet["stations"])
        overlay_reports[ac["name"]] = orep
    elif ovr:
        sheet["notes"].append({"kind": "overlay_skipped", "station": "", "loadout": "", "detail": "overlay %s not applied: %s" % (ovr["hash"], ovr["reason"])})
    layout_mod.apply(sheet, stores, sonar_lookup(buoy_stores) if (sonar_lookup and buoy_stores) else {}, gpos)
    if prune_chart_families(sheet, ac):                                   # TASK_366: chart-added families nothing can draw
        prune_dead_clears(sheet)
        layout_mod.apply(sheet, stores, sonar_lookup(buoy_stores) if (sonar_lookup and buoy_stores) else {}, gpos)
    # TASK_356 (user 2026-12-05): overrides.json kind `unarmed` - the sheet offers nothing to carry
    unarmed = sheet_override(ac["name"], "unarmed")
    if not unarmed:
        special_stores(sheet, ac, stores, icons, facts)                   # 3.7.19: part stores and launcher stations
    if unarmed:
        merge_sheets[ac["name"]] = json.loads(json.dumps(sheet))     # TASK_358: the steps measure this one (scan.step_sheet_path)
        apply_unarmed(sheet, ac, unarmed)
    sheet_reports[ac["name"]] = parts_report
    mirror_reports[ac["name"]] = mrep
    return sheet


def run(only=None, verbose=True, partial=None):
    aircraft, stores = scan.load()
    partstores_mod.check_info(partstores_mod.load_info(), {a["name"]: a for a in aircraft})      # 3.7.20b: the table's names
    addopts_mod.check_table(addopts_mod.load_table(), {a["name"]: a for a in aircraft}, stores)   # 3.7.20c: rule D's table
    dates, icons = Dates(stores=stores), Icons(stores)
    limits = load_limits()
    vto_limits = load_vto_limits()
    fam = families_mod.build_families(aircraft, stores, dates)
    n = n_st = n_opt = n_var = skipped = 0
    from .check import load_overrides
    overrides = load_overrides()
    excluded = []
    index = []
    order = next((i for i, ac in enumerate(aircraft) if not only or ac["name"] in only), 0)   # scan position of the first one built
    with charts.frozen():     # one check of the chart folder for the whole loop (it writes no chart file)
        for ac in aircraft:
            if only and ac["name"] not in only:
                continue
            ex = sheet_override(ac["name"], "exclude", overrides)
            if ex:
                # TASK_356: overrides.json kind `exclude` - no sheet (an old one is moved to build/excluded/)
                moved = retire_sheet(ac["name"])
                excluded.append(ac["name"])
                index.append({"aircraft": ac["name"], "layer": ac["layer"], "sheet": False, "stations": 0, "options": 0,
                              "excluded": ex.get("reason", "") or "overrides.json"})
                if verbose and moved:
                    print("excluded %s: old sheet moved to %s" % (ac["name"], moved))
                continue
            sheet = build_sheet(ac, stores, dates, icons, load_check(ac["name"]), limits, parts_mod.load_facts(ac["name"]),
                                fam, counts_mod.load(ac["name"]), strip_mod.load(ac["name"]), vto_limits,
                                layout_mod.sonar_active_map)
            if not sheet["stations"]:
                skipped += 1
                index.append({"aircraft": ac["name"], "layer": ac["layer"], "sheet": False, "stations": 0, "options": 0})
                continue
            ws = sweep_mod.for_sheet(ac["name"], sheet)          # 2.0.3: swing wings (alm2/sweep.py; `sweep` runs after `build`)
            if ws:
                sheet["wing_sweep"] = ws
            path = write_sheet(sheet)
            if overlays_mod.active(ac):                             # TASK_367: the overlay file the plugin reads (mod folder overlays/)
                overlays_mod.install_copy(ac)
            pre = merge_sheets.pop(ac["name"], None)
            if pre is not None:
                with open(path, "rb") as fh:
                    pre["final_sha1"] = hashlib.sha1(fh.read()).hexdigest()
                write_sheet(pre, os.path.join(config.BUILD, "stations_merge"))
            sp = special_sheets.pop(ac["name"], None)
            if sp is not None:                                      # 3.7.20: the sheet before the two rules (partstores step, special)
                with open(path, "rb") as fh:
                    sp["final_sha1"] = hashlib.sha1(fh.read()).hexdigest()
                write_sheet(sp, os.path.join(config.BUILD, "stations_special"))
            n += 1
            n_st += len(sheet["stations"])
            o = sum(len(s["options"]) - 1 for s in sheet["stations"])
            n_var += sum(len([v for v in o_["variants"] if v["store"]]) for s in sheet["stations"] for o_ in s["options"])
            n_opt += o
            index.append({"aircraft": ac["name"], "layer": ac["layer"], "sheet": True,
                          "stations": len(sheet["stations"]), "options": o})
    part = {"aircraft": [e["aircraft"] for e in index], "order": order, "index": index,
            "families": {"families": [fam["families"][k] for k in sorted(fam["families"])], "rejected_links": fam["rejected"]},
            "sheet_reports": sheet_reports, "mirror_reports": mirror_reports, "bay_reports": bay_reports,
            "part_reports": part_reports, "launcher_reports": launcher_reports, "added_reports": added_reports}
    if not only:
        write_buildwide([part])
    if partial:
        mine = set(part["aircraft"])
        for k in ("sheet_reports", "mirror_reports", "bay_reports", "part_reports", "launcher_reports", "added_reports"):
            part[k] = {n: v for n, v in part[k].items() if n in mine}
        scan.dump(partial, part)
    if verbose:
        print("limits: %d aircraft in research/limits.csv, %d with a vertical takeoff weight in research/vto_limits.csv"
              % (len(limits), len(vto_limits)))
        print("build: %d sheets, %d stations, %d options (+1 Empty each) covering %d store variants; "
              "%d aircraft without a loadable station" % (n, n_st, n_opt, n_var, skipped)
              + ("; excluded by overrides.json: %s" % ", ".join(excluded) if excluded else ""))
    return index
