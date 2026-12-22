"""counts_common: the constants, shared module state (_PAIR_MEMO, CLEARED) and the pure helpers of counts.py (moved verbatim, Task 4 split)."""

import re

import numpy as np

from . import charts, config, mesh, rackrules, refdata
from .families import BOMB_TYPES, WEAPON_TYPES, alm_versions, alm_versions_not_on


VERSION = 6
U = config.UNIT_M
RACK_BY_COUNT = {1: "none", 2: "TER", 3: "TER", 4: "MER", 5: "MER", 6: "MER"}
LAUNCHER = re.compile(r"^(LAU|BRU|APU|AKU|PU|ADU|MAU|BRU)-?\d", re.I)
RACK_MESH = {"usn_ter": "TER", "usn_mer": "MER"}
SAME_M = 0.02            # m: two positions this close are the same place
MAX_SUBSETS = 20         # alternatives tried per source group
GEAR_TOUCH = 0.0         # m: gear_m at or below = the store touches the (lowered) gear
_PAIR_MEMO = {}              # TASK_371: (container, store, attachment i, attachment j) -> (intersect 0/1, distance)
GROUND_MIN_M = 0.15      # m: TASK_371 - an ALM rack + its stores lower than this above the ground plane (GroundPivot, grounded pitch)
                         # fails 'ground' unless the station's stock loads come lower (MIL-STD-1289: 6 in static minimum)
RACK_STORE_MAX_M = 0.05  # m: TASK_373 - a store deeper than this inside its ALM pylon / rack mesh fails (pads and lugs touch)
FLOAT_M = 0.10           # m: a store or rack further than this from visible airframe floats (parts.GAP)
MAX_VERSIONS_CHECKED = 3
# TASK_370b: an ALM rack hangs with its top contact face on the visible pylon / fuselage (Solver.alm_lift)
LIFT_UP_M = 0.60         # m: the most a rack is raised from the station point to meet the airframe above it
LIFT_DOWN_M = 0.10       # m: the most it is lowered out of the airframe
LIFT_UNDER_M = 1.00      # m: the most it is lowered to hang under the pick's own pylon when that pylon hangs below the station point
LIFT_CLEAR_M = 0.004     # m: gap left between the rack's top and the airframe
LIFT_CELL_M = 0.025      # m: column size of the height-field match
LIFT_MIN_M = 0.003       # m: smaller corrections are not written
LIFT_GAP_M = 0.018       # m: a rack still further than this from the airframe after the height-field match is raised by the rest
CARRIER_TOUCH_M = 0.10   # m: an optional part this close to the airframe the station has without the pick is a pylon, else carriage
CARRIER_NEAR_M = 0.60    # m: ... and only a part this close to the station point belongs to this station


# ------------------------------------------------------------------ racks and families (pure)
def rack_of_group(group, count):
    """-> (rack family, display label) of a stock position group."""
    if not group:
        return "none", ""
    if "MER" in group:
        return "MER", "MER"
    if "TER" in group:
        return "TER", "TER"
    if count <= 1:
        return "none", group if LAUNCHER.match(group) else ""
    return "other", group


def unit_of(store, stores):
    """A container that carries weapons (TER / MER / launcher rack with rounds) counts its rounds:
    -> (unit store, units per placed store, rack family of the container or "", label)."""
    s = stores.get(store) or {}
    if s.get("type") == "container" and s.get("round") and s.get("attachments"):
        r = stores.get(s["round"]) or {}
        mesh_name = (s.get("model") or {}).get("ResourcesMesh", "").lower()
        if mesh_name in RACK_MESH or r.get("type") in BOMB_TYPES or store.lower() in rackrules.own_racks():
            # a bomb rack; launchers / pods are the store - except the loaded launchers / rails ALM adopts (FORMAT.md 3m)
            fam = RACK_MESH.get(mesh_name, "other")
            return s["round"], len(s["attachments"]), fam, fam if fam != "other" else store
    return store, 1, "", ""


def classify_option(o, stores, fam_of):
    """-> dict of the option fields added in revision 5: family, family_count, rack, rack_label."""
    real = [v["store"] for v in o["variants"] if v["store"]]
    if not real:
        return {"family": "", "family_count": 0, "rack": "", "rack_label": ""}
    unit, per, crack, clabel = unit_of(real[-1], stores)
    rack, label = rack_of_group(o["group"], o["count"])
    if crack and (rack == "none" or o["count"] == 1):
        rack, label = crack, clabel
    return {"family": fam_of.get(unit, unit), "family_count": o["count"] * per, "rack": rack if rack != "none" else "",
            "rack_label": label}


def _prefix(name):
    return name.split("_", 1)[0] if "_" in name else ""


def _dedupe_versions(cands, stock_stores, ac_layer):
    """Versions with the same label from different layers: keep one (stock store > aircraft's layer > base > name)."""
    best = {}
    for v in cands:
        k = v["label"]
        rank = (0 if v["store"] in stock_stores else 1, 0 if v["layer"] == ac_layer else 1, 0 if v["layer"] == "base" else 1, v["store"])
        if k not in best or rank < best[k][0]:
            best[k] = (rank, v)
    return sorted((b[1] for b in best.values()), key=lambda v: (v["year"], v["label"], v["store"]))


def annotate(ac, stations, stores, fam, icons):
    """Add option fields (family, family_count, rack, rack_label) and station `families`; -> sheet `families`."""
    of = fam["of"]
    stock_stores = set()
    for st in stations:
        for o in st["options"]:
            if o["id"] == "empty":
                o.update(family="", family_count=0, rack="", rack_label="")
                continue
            o.update(classify_option(o, stores, of))
            for v in o["variants"]:
                if v["store"]:
                    stock_stores.add(unit_of(v["store"], stores)[0])
    by_id = {st["id"]: st for st in stations}
    own_tables = {a.lower() for d in ac["datebased"] for _, a in d["alternatives"] if a}
    all_units = {}
    for st in stations:
        for o in st["options"][1:]:
            if o["family"]:
                all_units.setdefault(o["family"], set()).update(unit_of(v["store"], stores)[0] for v in o["variants"] if v["store"])
    used, aliases = {}, {}
    CLEARED.pop(ac["name"], None)
    for st in stations:
        st["families"] = []
        if st["kind"] == "buoy":
            continue
        groups = {}
        for o in st["options"][1:]:
            if o["family"]:
                groups.setdefault(o["family"], []).append(o)
        pair = by_id.get(st["pair"])
        st_racks = rackrules.station_racks(ac, st, pair, stores)
        rack_cap = rackrules.capacity(st_racks)                                          # TASK_359: every count the racks hold
        rr_ = rackrules.rule(ac["name"], st, stations)
        al = rackrules.allowed(rr_)
        if al is not None:                                 # TASK_359 research: the racks the operator used on this pylon
            rack_cap = rackrules.research_cap(al, st_racks)
        cst = charts.station(ac["name"], st, stations)    # TASK_366: the station's loading chart (sourced / user_ai rows)
        for fid in sorted(groups, key=lambda f: min(st["options"].index(o) for o in groups[f])):
            opts = groups[fid]
            f = fam["families"].get(fid)
            units = [unit_of(v["store"], stores)[0] for o in opts for v in o["variants"] if v["store"]]
            types = {stores[u]["type"] for u in units if stores.get(u)}
            # same mount type: the stock store's [General] Type, and a version of the same origin - a file prefix
            # (usn_, wp_, spa_ ...) of the family's stock stores on this aircraft - or one of the aircraft's own
            # DateBased_ tables (an F-14A gets AIM-7E-2 / AIM-54C, not the Spanish AIM-9JULI or IRIS-T)
            prefixes = {_prefix(u) for u in all_units.get(fid, units)}
            if f:
                nott = alm_versions_not_on()
                alm = {x for u in units for x in alm_versions().get(u, []) if ac["name"].lower() not in nott.get(x, ())}  # alm_versions.json
                cands = [v for v in f["versions"] if v["type"] in types and (_prefix(v["store"]) in prefixes or v["store"] in own_tables
                                                                              or v["store"] in alm)]
            else:
                cands = []
            vers = _dedupe_versions(cands, stock_stores, ac["layer"]) if cands else []
            names = [v["store"] for v in vers]
            for u in units:                                 # stock stores are always offered
                if u not in names:
                    names.append(u)
            main = max(opts, key=lambda o: (len(o["loadouts"]), -st["options"].index(o)))
            default = unit_of([v["store"] for v in main["variants"] if v["store"]][-1], stores)[0]
            mirror = [o for o in (pair["options"][1:] if pair else []) if o.get("family") == fid]
            stepper = bool(types) and types <= set(BOMB_TYPES)
            own = bool(opts) and all(rackrules.own_rack_option(o) for o in opts)   # FORMAT.md 3m: a count on its own loaded rack only
            stepper = stepper or own
            plan = charts.family_plan(cst, fid, rr_) if (stepper and not own and cst is not None) else None
            split = None
            if plan is not None and plan["count"] > max([o["family_count"] for o in opts + mirror] or [0]):
                ey = charts.explicit_year(ac["name"], fid, plan["rows"])
                vmin = min([v["year"] for v in (f["versions"] if f else []) if v["store"] in names and v.get("year")] or [0])
                if (charts.clearance_for(ac["name"], fid) or {}).get("never"):
                    plan = None                             # never cleared for more than stock: the stock counts only
                elif ey and ey > vmin:                        # TASK_366 phase 4: counts above stock are dated by the clearance research:
                    split, plan = (ey, plan["count"]), None  # the stock family keeps its counts, an alias family carries them from ey
            st["families"].append({
                "family": fid, "name": default.split("_", 1)[-1].upper() if "_" in default else default.upper(),
                "type": sorted(types)[0] if types else "", "stepper": stepper,
                "default": default, "versions": names,
                "options": [o["id"] for o in opts],
                "cap": max([o["family_count"] for o in opts + mirror] + ([rack_cap] if stepper and not own else [])
                           + ([plan["count"]] if plan else [])),
                "counts": []})
            for n in names:
                used.setdefault(fid, set()).add(n)
            if split is not None:
                alias = "%s~%d" % (fid, split[0])
                aliases[alias] = (split[0], "clearance (counts above stock)", None)
                st["families"].append(dict(st["families"][-1], family=alias, options=[], cap=split[1], counts=[],
                                           name=st["families"][-1]["name"] + " (cleared %d)" % split[0]))
                CLEARED.setdefault(ac["name"], []).append({"station": st["id"], "family": fid, "alias": alias, "year": split[0],
                                                           "basis": "clearance (counts above stock)", "flag": "", "store_year": 0,
                                                           "until": None, "never": False})
                used.setdefault(alias, set()).update(names)
    add_chart_families(ac, stations, stores, fam, all_units, own_tables, stock_stores, used, aliases)
    # the reference sheets' research (refdata, 2026-12-19): versions added / removed per station family, per-nation years
    gy = {v["store"]: v["year"] for f_ in fam["families"].values() for v in f_["versions"]}
    ref_rows = {}

    def year_of(n):
        if n in gy:
            return gy[n]
        if n not in ref_rows and stores.get(n):
            ref_rows[n] = refdata.version_record(n, stores)
        return ref_rows[n]["year"] if n in ref_rows else 0
    log = refdata.apply(ac, stations, stores, stock_stores, year_of)
    APPLIED.pop(ac["name"], None)
    ref_added = set()
    if log is not None:
        APPLIED[ac["name"]] = log
        ref_added = {a["store"] for a in log["added"]}
        gone = {(d["station"], d["family"]) for d in log["families_dropped"]}
        if gone and ac["name"] in CLEARED:                  # no clearance note for a family that left its station
            CLEARED[ac["name"]] = [r for r in CLEARED[ac["name"]] if (r["station"], r["alias"]) not in gone]
        used = {}
        for st in stations:
            for f_ in st["families"]:
                used.setdefault(f_["family"], set()).update(f_["versions"])
    out = []
    for fid in sorted(used):
        f = fam["families"].get(charts.base_family(fid))
        vers = {v["store"]: v for v in (f["versions"] if f else [])}
        for n in used[fid] & ref_added:                     # an added version of another family (a home copy): its own record
            if n not in vers and n in ref_rows:
                vers[n] = ref_rows[n]
        rows = []
        for n in sorted(used[fid], key=lambda n: (vers[n]["year"] if n in vers else 0, n)):
            v = vers.get(n)
            s = stores.get(n) or {}
            if v is None:
                v = {"store": n, "label": n.upper(), "type": s.get("type", ""), "year": 0, "year_source": "none",
                     "unit_mass_kg": s.get("mass", 0.0), "layer": s.get("layer", "")}
            rows.append({"store": n, "label": v["label"], "type": v["type"], "year": v["year"], "year_source": v["year_source"],
                         "unit_mass_kg": v["unit_mass_kg"], "icon": icons.icon(n, v["year"]), "layer": v["layer"]})
        if fid in aliases:                                  # TASK_366 phase 4: a chart-added family dated from its clearance year
            for r in rows:
                if r["year"] < aliases[fid][0]:
                    r["year"], r["year_source"] = aliases[fid][0], "chart clearance (%s)" % aliases[fid][1]
                if len(aliases[fid]) > 2 and aliases[fid][2]:
                    r["until"] = aliases[fid][2]           # the research's until (the plugin of revision 11 does not read it on versions)
        out.append({"id": fid, "designation": f["designation"] if f else "", "type": f["type"] if f else "",
                    "tables": f["tables"][:12] if f else [], "versions": rows})
    return out


APPLIED = {}               # refdata: aircraft -> the apply log of the last annotate (build writes the sheet's `reference`)
CLEARED = {}               # TASK_366 phase 4: aircraft -> [{station, family, alias, year, basis, flag, store_year}] (build writes notes)


def _stock_years(stations):
    """{family: earliest year of a stock option of it on the aircraft}, and the aircraft's earliest stock store year."""
    out, first = {}, []
    for st in stations:
        for o in st["options"][1:]:
            ys = [v.get("store_year") or 0 for v in o["variants"] if v.get("store")]
            first += [y for y in ys if y]
            y = o.get("year") or min([y for y in ys if y] or [0])
            if y and o.get("family"):
                out[o["family"]] = min(out.get(o["family"], 9999), y)
    return out, (min(first) if first else 0)


def add_chart_families(ac, stations, stores, fam, all_units, own_tables, stock_stores, used, aliases=None):
    """TASK_366 CHART_NEW_FAMILY (charts.switch): a chart-certified store family a charted pylon does not carry in stock becomes a new
    station family (options [], cap = the chart count for bombs, 1 otherwise; its counts come from the count tables with every check):
    aircraft_stock - only a family the aircraft carries elsewhere in stock (its versions as there); game - any family of the enabled
    layers with versions of the aircraft's own store prefixes (nation) or its DateBased_ tables; years are the plugin's version years.
    none (default) - nothing added."""
    mode = charts.switch("CHART_NEW_FAMILY")
    if mode == "none":
        return
    prefixes = {_prefix(u) for units in all_units.values() for u in units} - {""}
    by_id = {st["id"]: st for st in stations}
    stock_y, first = _stock_years(stations)
    aliases = {} if aliases is None else aliases
    for st in stations:
        if st["kind"] == "buoy":
            continue
        cst = charts.station(ac["name"], st, stations)
        if cst is None:
            continue
        if st["bay"]:                                       # 3.7.13: a bay takes a new family only from a researched layout
            cst = dict(cst, cleared=[r for r in cst["cleared"] if r.get("layout")])
            if not cst["cleared"]:
                continue
        have = {f["family"] for f in st["families"]}
        best = {}
        for r in cst["cleared"]:
            if r["usable"] and r["count"] >= 1 and r["family"] not in have:
                best[r["family"]] = max(best.get(r["family"], 0), r["count"])
        for fid, n in sorted(best.items()):
            f = fam["families"].get(fid)
            if mode == "aircraft_stock":
                src = next((g for s in stations for g in s["families"] if g["family"] == fid and g["options"]), None)
                if src is None:
                    continue
                names, default, types = list(src["versions"]), src["default"], {src["type"]}
            else:
                if not f:
                    continue
                # 3.7.12: a rocket / missile pod (store type container) only where a usable row of this family carries the flag
                # `pod_family` (opt-in per chart row: no G1-G3 row has it, so no earlier sheet gains a pod family)
                pod = any("pod_family" in r["flags"] for r in cst["cleared"] if r["usable"] and r["family"] == fid)
                kinds = WEAPON_TYPES + (("container",) if pod else ())
                cands = [v for v in f["versions"] if v["type"] in kinds and (_prefix(v["store"]) in prefixes or v["store"] in own_tables)]
                if not cands:
                    continue
                vers = _dedupe_versions(cands, stock_stores, ac["layer"])
                names = [v["store"] for v in vers]
                types = {v["type"] for v in vers}
                default = names[0]
            stepper = bool(types) and types <= set(BOMB_TYPES)
            # TASK_366 phase 4 (user 2026-12-06 10:39): the option dates from max(store year, the clearance year)
            vy = {v["store"]: v.get("year") or 0 for v in (f["versions"] if f else [])}
            sy = min([vy[x] for x in names if vy.get(x)] or [0])
            rows = [r for r in cst["cleared"] if r["usable"] and r["family"] == fid]
            g = charts.clearance_gate(ac["name"], fid, rows, first, sy, stock_year=stock_y.get(fid))
            year, basis, flag, until = g["year"], g["basis"], g["flag"], g["until"]
            rec = {"station": st["id"], "family": fid, "alias": fid, "year": year, "basis": basis, "flag": flag, "store_year": sy,
                   "until": until, "never": g["never"]}
            CLEARED.setdefault(ac["name"], []).append(rec)
            if g["never"]:
                continue                                    # the research: never cleared for that store - no new option
            if flag and charts.switch("CLEARANCE_UNKNOWN") == "withhold":
                rec["withheld"] = True
                continue                                    # TASK_369: no clearance year but the in-service default - withheld
            out_id = fid if (year <= sy and not until) else "%s~%d%s" % (fid, year, ("-%d" % until) if until else "")
            if out_id != fid:
                aliases[out_id] = (year, basis, until)
            rec["alias"] = out_id
            st["families"].append({"family": out_id, "name": default.split("_", 1)[-1].upper() if "_" in default else default.upper(),
                                   "type": sorted(types)[0] if types else "", "stepper": stepper, "default": default, "versions": names,
                                   "options": [], "cap": n if stepper else 1, "counts": []})
            for v in names:
                used.setdefault(out_id, set()).add(v)


# ------------------------------------------------------------------ arrangement geometry helpers
def _mirror_rot(r):
    return np.array([r[0], -r[1], -r[2]], float)


def _station(ac, k, j):
    w = next(w for w in ac["weapon_systems"] if w["index"] == k)
    return w, next(s for s in w["stations"] if s["index"] == j)


def _group(w, name):
    return next((g for g in w["groups"] if g["name"].lower() == name.lower()), None)


def group_lists(g):
    """(positions, rotations per position, offset) of a stock group, game units."""
    pos = [np.asarray(p, float) for p in g["positions"]]
    rots = g["rotations"]
    rr = [np.asarray(rots[k] if len(rots) > k else (rots[-1] if rots else (0, 0, 0)), float) for k in range(len(pos))]
    off = np.asarray(g["offset"], float) if g["offset"] is not None else np.zeros(3)
    return pos, rr, off


def world_points(st, arr):
    """[(pos unit, rot deg)] of the placed stores (group mount) or of the rounds (container mount)."""
    base = np.asarray(st["position"], float)
    rot = np.asarray(st["rotation"], float)
    if arr["mount"] == "container":
        cpos, crot = container_place(st, arr)
        return [(cpos + np.asarray(p, float), crot + np.asarray(r, float)) for p, r in zip(arr["unit_positions"], arr["unit_rotations"])]
    if not arr["unit_positions"]:
        return [(base, rot)]
    R = mesh.euler(rot)
    off = np.asarray(arr["unit_offset"], float)
    return [(base + off + R @ np.asarray(p, float), rot + np.asarray(r, float)) for p, r in zip(arr["unit_positions"], arr["unit_rotations"])]


def container_place(st, arr):
    """Where a container sits: the station point, or the single position of the stock group it is placed by."""
    base = np.asarray(st["position"], float)
    rot = np.asarray(st["rotation"], float)
    cp = arr.get("_cplace")
    if not cp:
        return base, rot
    p, r, off = cp
    return base + np.asarray(off, float) + mesh.euler(rot) @ np.asarray(p, float), rot + np.asarray(r, float)


BAY_FIT_M = 0.10                # 3.7.13: how far a researched bay layout may reach past the stock bay loads' envelope


def _arr(**kw):
    a = {"mount": "group", "group": "", "source_group": "", "in_memory": False, "positions": [], "unit_positions": [],
         "unit_rotations": [], "unit_offset": [0.0, 0.0, 0.0], "container": "", "attachments": [], "rack": "",
         "rack_label": "", "rack_own": False, "rack_mass_kg": 0.0, "source": "", "option": "", "parts_option": ""}
    a.update(kw)
    return a


def group_arrangement(w, gname, idx, source, verbatim):
    g = _group(w, gname)
    verbatim = verbatim and not g.get("fixed")          # FORMAT.md 3n: a group ALM corrects is never the game file's own
    pos, rr, off = group_lists(g)
    rack, label = rack_of_group(g["name"], len(pos))
    return _arr(group=g["name"] if verbatim else "", source_group=g["name"], in_memory=not verbatim,
                positions=[i + 1 for i in idx], unit_positions=[[round(float(c), 6) for c in pos[i]] for i in idx],
                unit_rotations=[[round(float(c), 4) for c in rr[i]] for i in idx],
                unit_offset=[round(float(c), 6) for c in off], rack=rack if rack != "none" else "", rack_label=label,
                rack_own=rack in ("TER", "MER", "other"), source=source)


def container_arrangement(c, idx, source):
    atts = c["attachments"]
    fam = RACK_MESH.get((c.get("model") or {}).get("ResourcesMesh", "").lower(), "other")
    label, mass, fuel = (fam if fam != "other" else c["name"]), float(c["mass"]), 0.0
    if c.get("alm_rack"):                                  # TASK_370: ALM's own rack container: its research kind and name
        fam, label = c["alm_kind"], c["alm_label"]
        fuel = float(c.get("fuel") or 0.0)                 # TASK_370b: the RPK-10's tank fuel is fuel (rack_fuel_kg), not rack mass
    a = _arr(mount="container", container=c["name"], in_memory=len(idx) != len(atts), attachments=[i + 1 for i in idx],
             unit_positions=[[round(float(x), 6) for x in atts[i]["position"]] for i in idx],
             unit_rotations=[[round(float(x), 4) for x in atts[i]["rotation"]] for i in idx],
             rack=fam, rack_label=label, rack_own=False, rack_mass_kg=mass, source=source)
    if fuel > 0:
        a["rack_fuel_kg"] = fuel
    return a


def place_by_group(arr, w, gname):
    """Put a container arrangement on the single position of a stock group (A-4: TER container on group TER)."""
    g = _group(w, gname)
    pos, rr, off = group_lists(g)
    arr = dict(arr, group=g["name"], unit_offset=[round(float(c), 6) for c in off])
    arr["_cplace"] = (pos[0], rr[0], off)
    return arr


def ter_drop_order(atts, side):
    """Attachment indices of a TER in keeping order: bottom + outboard shoulder first (2 leaves the inboard
    shoulder empty); on the centerline both shoulders first."""
    ys = [a["position"][1] for a in atts]
    bottom = int(np.argmin(ys))
    sh = [i for i in range(len(atts)) if i != bottom]
    if side == "C":
        return sh + [bottom]
    outboard = sorted(sh, key=lambda i: atts[i]["position"][0] * (-1 if side == "L" else 1), reverse=True)
    return [bottom] + outboard
