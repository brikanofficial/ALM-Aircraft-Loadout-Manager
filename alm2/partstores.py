"""partstores: optional sub-models that are stores (ALM 3.7.19 / 3.7.20, FORMAT.md sections 15 and 16).

Some aircraft files model a pod as a SUB-MODEL of the aircraft, not as a store: the EA-6B's three AN/ALQ-99 pods are the sub-models
ALQ-99_Pod_L / _C / _R with the jammer sensor systems 6 / 5 / 7 mounted on them, and a stock loadout handles a pod with three
loadout-wide keys (SubModelsToHide, <Loadout>_SensorsToRemove, AdditionalMass).  Such a part is an OPTION of its station.

Rule ("part store").  An optional sub-model becomes an option of a sheet station when
  1. it is equipment: a sensor system is mounted on it ([SensorSystem<n>] Mount=<sub-model>, scan field `sensors`; no nation's own
     sensor section moves a sensor on or off it) - whatever the mode of its part rule (3.7.20) - or, without a sensor, its part rule
     is mode `preset` and it has a share of the stock loadouts' AdditionalMass;
  2. it sits at a hardpoint station (parts facts, `python3 -m alm2 parts`, build/parts/<aircraft>.json `near`: station points within
     0.30 m of a mesh - the game editor's own RackParts radius; the sub-model's ini position does not count):
       a. its whole mesh at exactly ONE external station (not a bay, not a buoy row): one option there; or
       b. (3.7.20, sensor parts) a clean side-split part (facts `side_split`: islands on both sides of the centerline, none on it)
          whose halves "<part>#L" / "<part>#R" each sit at exactly one external station, the two being each other's mirror: one
          option per side, `part:<SubModel>#L` / `#R`, which shows its own half (the rule's `split`, FORMAT.md 5);
  3. a part WITHOUT a sensor only: stock never shows it while that station carries a store (the strict rule of 3.7.19);
and, for the aircraft as a whole (one failure and no part of it becomes a store):
  4. mass: the stock loadouts' AdditionalMass is one base value + one mass per visible part, exactly (0.5 kg).  Parts that stock
     always shows and hides together share their sum equally when they are the same equipment (same label and sensor types).
Left as it is, with the reason (build/part_stores.json): a part at several stations without clean halves, two sensor parts at one
station, a part whose rule is already split another way, a split part that another part goes with.
3.7.20: stock that contradicts itself no longer stops the rule for a sensor part (a loadout that shows the pod beside a store on its
station, or removes the sensor of a pod it shows): the stock presets stay verbatim and such presets are listed (`stock_differs`).

A part that goes WITH a part store (3.7.20): another optional sub-model without a sensor that touches it (parts facts `part_touch`),
sits at no other station and has the same stock visibility in every stock loadout (the MAD's casing, the targeting pod's glass)
follows the option: its rule becomes `shown_when` that option too.

What the sheet gets (apply(), at the end of build - the resumable steps keep measuring the sheet as it was, build/stations_merge):
  * an option `part:<SubModel>` (`#L` / `#R` for a half) on that station (kind `part`, value "": nothing is written to the game
    station) with a `part` object {submodel, label, sensors, mass_kg, icon, mirror, half?}, its family (type `part`) in the sheet
    and station families with one count entry (mount / carriage `part`);
  * the part rule becomes `shown_when` its option(s), default hidden, whatever it was before;
  * a stock preset picks the option where stock really shows the part (stock_shows) and that station carries no store; hide,
    sensors_to_remove and extras stay verbatim;
  * `part_stores` {sensors, base_mass_kg, mass_system, options, presets, presets_reproduced}: what the plugin needs to write
    SensorsToRemove (a sensor is removed when NONE of the part options that list it is picked) and AdditionalMass;
  * clash rows of the option against the other stations' stores, measured mesh against mesh as the geometry check measures two
    stores (`python3 -m alm2 partstores`, build/partstores/<aircraft>.json; note `part_stores_not_measured` without it).

Rule C (3.7.20, sensor_parts / follow_sensors, FORMAT.md 16e): a pod that is NO part store (it sits at no station) and follows the
base stock loadout takes its jammer / laser designator with it - the sheet names such parts and their sensors in `part_sensors`.

3.7.20b (FORMAT.md 16f): alm2/data/part_store_info.json (load_info, check_info) gives the part stores FOUND by the rule their real
designation, a sourced mass per pod (`part.mass_source`, `part.mass_estimated`) and, for a side-split pair, a label, sensors and icon
per half (the Su-30SM's left pod is the receiver of the jammer on the right).  An entry never makes a part store."""
import hashlib
import json
import os
import re
import time

import numpy as np

from . import config, scan

VERSION = 1
KIND = "part"                    # option kind, family type, count entry mount and carriage
PREFIX = "part:"                 # option id and version name = PREFIX + sub-model name; family id = PREFIX + label key
CATEGORY = "Pod"                 # the chip of the type list (sheet families[].category)
MASS_TOL_KG = 0.5
HALVES = ("L", "R")
GENERIC_NAME = "aircraft"        # a sensor SystemName that starts so is a template of the game's sensor list, not a designation
_NATION_PREFIX = re.compile(r"^[a-z]{2,5}_(?=[A-Z0-9])")       # a mod's own prefix of a sensor name ("eu_DHAX-3")
INFO_KEYS = ("label", "label_source", "mass_kg", "mass_source", "mass_estimated", "halves")
HALF_KEYS = ("label", "sensors", "mass_kg", "icon_sensor_types")
_info_cache = {}
_SIDE_WORDS = {"left", "l", "port", "right", "r", "stbd", "starboard", "center", "centre", "c", "middle", "mid"}


def label(pr):
    return pr["name"] + ("@" + pr["nation"] if pr.get("nation") else "")


def option_id(part, half=""):
    return PREFIX + part + ("#" + half if half else "")


def mesh_name(c):
    """Name of a part store's mesh in the geometry: the sub-model, or its side half "<part>#L" / "<part>#R"."""
    return c["submodel"] + ("#" + c["half"] if c.get("half") else "")


def stock_shows(ac, preset, part):
    """True stock visibility of a sub-model in a stock loadout: not hidden by the loadout, not invisible by its own section, and
    no sub-model it is parented to hidden or invisible."""
    subs = {s["name"]: s for s in ac.get("submodels") or [] if isinstance(s, dict)}
    seen, p = set(), part
    while p and p not in seen:
        seen.add(p)
        if p in preset["hide"]:
            return False
        sub = subs.get(p)
        if sub is None:
            break
        if sub.get("visible") is False:
            return False
        p = sub.get("parent") or ""
    return True


def is_part_store(rule):
    """A part rule this module already turned into a part store (a finished sheet read again)."""
    return any((c.get("option") or "").startswith(PREFIX) for c in rule.get("shown_when", []))


def family_id(text):
    """Family of a part store: PREFIX + its label in lower case, blanks as '-' ('|' never: it separates a pick code)."""
    return PREFIX + "-".join(text.lower().replace("|", "/").split())


def _plain_name(part):
    toks = [t for t in part.replace("-", " - ").replace("_", " ").split() if t]
    if len(toks) > 1 and toks[-1].lower() in _SIDE_WORDS:
        toks = toks[:-1]
    return " ".join(toks).replace(" - ", "-")


def additional_mass(preset):
    """-> (kg, systems): the loadout's AdditionalMass summed over its hardpoint sections, as the game adds them up."""
    kg, systems = 0.0, []
    for e in preset.get("extras", []):
        if e["key"].lower() == "additionalmass":
            try:
                kg += float(e["value"])
            except ValueError:
                continue
            systems.append(e["system"])
    return kg, systems


def removed_sensors(preset):
    out = set()
    for t in (preset.get("sensors_to_remove") or "").split(","):
        try:
            out.add(int(t.strip()))
        except ValueError:
            pass
    return out


def _halves(p, rule, near, facts, by_id, ext, rename):
    """Rule 2b: the stations of a clean side-split part's halves -> ({"L": station id, "R": station id}, split record) or a reason."""
    hl, hr = (list(dict.fromkeys(rename.get(s, s) for s in near.get(p + "#" + sd, []) if rename.get(s, s) in ext)) for sd in HALVES)
    if p + "#L" not in near and p + "#R" not in near:
        return "no single station to offer it on, and its mesh has no clean side halves"
    if len(hl) != 1 or len(hr) != 1:
        return "its side halves sit at %s / %s: not one station each" % (", ".join(hl) or "none", ", ".join(hr) or "none")
    if (by_id[hl[0]].get("pair") or "") != hr[0] or (by_id[hr[0]].get("pair") or "") != hl[0]:
        return "the stations of its side halves (%s, %s) are not each other's mirror" % (hl[0], hr[0])
    inf = next((x for x in facts.get("side_split") or [] if x["part"] == p), None)
    rec = next((x for x in facts.get("side_split_mesh") or [] if x["part"] == p), None)
    if inf is None or inf.get("error") or rec is None or rec.get("error") or not rec.get("lods"):
        return "its mesh does not split cleanly per side (%s)" % ((inf or {}).get("error") or (rec or {}).get("error") or "no mesh record")
    if rule.get("split") and rule["split"].get("by") != "side":
        return "its rule is split another way (%s)" % rule["split"].get("by")
    return {"L": hl[0], "R": hr[0]}, rec


# ---------------------------------------------------------------------------------------------------- 3.7.20b: the sourced table
def load_info(path=None):
    """alm2/data/part_store_info.json (config.PART_STORE_INFO): {aircraft: {sub-model: {label, label_source, mass_kg, mass_source,
    mass_estimated, halves: {L | R: {label, sensors, mass_kg, icon_sensor_types}}}}} - no file, no entries.  Its form is checked here
    (ValueError); check_info checks its names against the scan."""
    path = path or config.PART_STORE_INFO
    if not os.path.isfile(path):
        return {}
    key = (path, os.path.getmtime(path))
    if key not in _info_cache:
        with open(path, encoding="utf-8") as fh:
            table = json.load(fh).get("aircraft") or {}
        bad = []
        num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0
        text = lambda v: isinstance(v, str) and v.strip() != ""
        for a, parts in sorted(table.items()):
            for p, e in sorted(parts.items()):
                at = "%s %s" % (a, p)
                bad += ["%s: unknown key %s" % (at, k) for k in sorted(set(e) - set(INFO_KEYS))]
                if "label" in e and not text(e["label"]):
                    bad.append("%s: label must be a text" % at)
                if "mass_kg" in e or any("mass_kg" in h for h in (e.get("halves") or {}).values()):
                    if "mass_kg" in e and not num(e["mass_kg"]):
                        bad.append("%s: mass_kg must be a number >= 0" % at)
                    if not text(e.get("mass_source")) or not isinstance(e.get("mass_estimated"), bool):
                        bad.append("%s: a mass needs mass_source (text) and mass_estimated (true / false)" % at)
                elif "mass_source" in e or "mass_estimated" in e:
                    bad.append("%s: mass_source / mass_estimated without a mass" % at)
                halves = e.get("halves") or {}
                if not isinstance(halves, dict) or set(halves) - set(HALVES):
                    bad.append("%s: halves must be {L: ..., R: ...}" % at)
                    continue
                for side, h in sorted(halves.items()):
                    bad += ["%s half %s: unknown key %s" % (at, side, k) for k in sorted(set(h) - set(HALF_KEYS))]
                    if "label" in h and not text(h["label"]):
                        bad.append("%s half %s: label must be a text" % (at, side))
                    if "mass_kg" in h and not num(h["mass_kg"]):
                        bad.append("%s half %s: mass_kg must be a number >= 0" % (at, side))
                    if "sensors" in h and not (isinstance(h["sensors"], list) and all(isinstance(i, int) for i in h["sensors"])):
                        bad.append("%s half %s: sensors must be a list of sensor numbers" % (at, side))
                    if "icon_sensor_types" in h and not (isinstance(h["icon_sensor_types"], list) and all(text(t) for t in h["icon_sensor_types"])):
                        bad.append("%s half %s: icon_sensor_types must be a list of sensor types" % (at, side))
        if bad:
            raise ValueError("%s: %s" % (path, "; ".join(bad)))
        _info_cache[key] = table
    return _info_cache[key]


def check_info(table, aircraft):
    """The table's names against the scan (aircraft = {name: scan record}); ValueError, so that the build stops instead of leaving
    an entry unused: an unknown aircraft, a sub-model that is no optional part of it, half sensors that are not mounted on the part
    or that leave one of its sensors out."""
    bad = []
    for a in sorted(table):
        ac = aircraft.get(a)
        if ac is None:
            bad.append("unknown aircraft %s" % a)
            continue
        optional = set(ac.get("optional_parts") or [s["name"] for s in ac.get("submodels") or []])
        for p, e in sorted(table[a].items()):
            if p not in optional:
                bad.append("%s: %s is no optional sub-model of it" % (a, p))
                continue
            halves = e.get("halves") or {}
            if any("sensors" in h for h in halves.values()):
                mine = sorted(s["index"] for s in ac.get("sensors") or [] if s["mount"] == p)
                got = set()
                for side in HALVES:
                    have = (halves.get(side) or {}).get("sensors", mine)
                    if set(have) - set(mine):
                        bad.append("%s %s: half %s lists sensors %s, the part carries %s" % (a, p, side, have, mine))
                    got |= set(have)
                if got != set(mine):
                    bad.append("%s %s: the two halves carry %s of its sensors %s" % (a, p, sorted(got), mine))
    if bad:
        raise ValueError("part_store_info.json: " + "; ".join(bad))


def _apply_info(ac, cands, entries):
    """The table's entries of this aircraft on the part stores found (the options of one sub-model: one, or a half each):
    family_label (the family's name), label, mass_kg + mass_source + mass_estimated, per half sensors and the icon's sensor types."""
    types = {s["index"]: s["type"] for s in ac.get("sensors") or []}
    for c in cands:
        c["family_label"], c["icon_types"] = c["label"], list(c["sensor_types"])
        e = entries.get(c["submodel"])
        if not e:
            continue
        h = ((e.get("halves") or {}).get(c["half"]) or {}) if c["half"] else {}
        c["family_label"] = e.get("label") or c["label"]
        c["label"] = h.get("label") or c["family_label"]
        if "sensors" in h:
            c["sensors"] = sorted(h["sensors"])
            c["sensor_types"] = [types[i] for i in c["sensors"]]
        c["icon_types"] = list(h.get("icon_sensor_types") or c["sensor_types"])
        if "mass_kg" in h or "mass_kg" in e:
            c["mass_kg"] = round(float(h.get("mass_kg", e.get("mass_kg", 0.0))), 1)
            c["mass_source"], c["mass_estimated"] = e["mass_source"], e["mass_estimated"]


def candidates(ac, sheet, facts, rename=None, info=None):
    """_candidates; the report also names the table entries of this aircraft that found no part store (`info_not_applied`).
    info = the table (load_info(); None = the shipped one)."""
    table = load_info() if info is None else info
    out, rep = _candidates(ac, sheet, facts, rename, table)
    missing = sorted(set(table.get(ac["name"]) or {}) - {c["submodel"] for c in out})
    if missing:
        rep["info_not_applied"] = [{"part": p, "reason": "no part store of this sheet (an entry makes none)"} for p in missing]
    return out, rep


def _candidates(ac, sheet, facts, rename=None, table=None):
    """The part stores of a finished sheet (before this rule): -> (parts, report), one entry per OPTION.
    parts  = [{submodel, half, option, station, system, game_station, sensors, sensor_types, label, family, mass_kg, mirror,
               mode, attached}]
    report = {parts, skipped [{part, reason}], reason (why the whole aircraft was left), base_mass_kg, mass_system, sensors}
    rename = {launcher station: main station} of launchers.detect: the two are one station for this rule."""
    rename = rename or {}
    rep = {"parts": [], "skipped": [], "reason": "", "base_mass_kg": 0.0, "mass_system": 0, "sensors": []}
    presets = sheet.get("presets") or []
    sens = ac.get("sensors")
    mounted = {}
    for s in sens or []:
        mounted.setdefault(s["mount"], []).append(s)
    rules = [r for r in sheet.get("parts", []) if (r.get("mode") == "preset" or r["name"] in mounted) and not is_part_store(r)]
    if not rules or not presets:
        return [], rep
    if sens is None:
        rep["reason"] = "the scan has no `sensors` field for this aircraft (python3 -m alm2 scan --sensors; left out when its file changed since the scan)"
        return [], rep
    have_geo = bool(facts) and facts.get("model") == "ok"
    near = (facts.get("near") or {}) if have_geo else {}
    by_id = {st["id"]: st for st in sheet["stations"]}
    ext = {sid for sid, st in by_id.items() if not st["bay"] and st["kind"] != "buoy"}
    odd_nation = {s["mount"] for s in sens if any(n["mount"] != s["mount"] for n in s.get("nations") or [])} | \
                 {n["mount"] for s in sens for n in s.get("nations") or [] if n["mount"] != s["mount"]}
    cands = []

    def skip(part, why):
        rep["skipped"].append({"part": part, "reason": why})

    for r in rules:
        p = r["name"]
        mine = sorted(mounted.get(p, []), key=lambda s: s["index"])
        if not have_geo:
            skip(p, "no parts geometry for this sheet (python3 -m alm2 parts)")
            continue
        around = list(dict.fromkeys(rename.get(s, s) for s in near.get(p, []) if rename.get(s, s) in by_id))
        at = [s for s in around if s in ext]
        places, split = {"": at[0]} if len(at) == 1 else None, None
        if places is None:
            why = "within 0.30 m of %d stations (%s): no single station to offer it on" % (len(at), ", ".join(at)) if at else \
                  "only bay / buoy stations within 0.30 m of its mesh (%s): no hardpoint station" % ", ".join(around) if around else \
                  "sits at no hardpoint station (none within 0.30 m of its mesh)"
            got = _halves(p, r, near, facts, by_id, ext, rename) if mine and len(at) > 1 else None        # 3.7.20, rule 2b
            if not isinstance(got, tuple):
                skip(p, why + ("; " + got if got else ""))
                continue
            places, split = got
        if not mine:                              # a part without a sensor: the strict rule of 3.7.19
            group = {at[0]} | {a for a, b in rename.items() if b == at[0]}
            bad = [label(pr) for pr in presets if p not in pr["hide"] and any(k["station"] in group for k in pr["picks"])]
            if bad:
                skip(p, "stock shows it with a store on %s (%s)" % (at[0], ", ".join(bad[:4])))
                continue
        if p in odd_nation:
            skip(p, "a nation's own sensor section moves a sensor on or off it")
            continue
        names = list(dict.fromkeys(_NATION_PREFIX.sub("", s["system_name"]) for s in mine if s["system_name"]))   # "eu_DHAX-3" -> "DHAX-3"
        real = [n for n in names if not n.lower().startswith(GENERIC_NAME)]          # "AircraftDECM_Med": a template, no designation
        text = " + ".join(real) if real else (_plain_name(p) + " pod" if names else _plain_name(p))
        for half, sid in places.items():
            m = by_id[sid]["members"][0]
            cands.append({"submodel": p, "half": half, "option": option_id(p, half), "station": sid, "system": m["system"],
                          "game_station": m["station"], "sensors": [s["index"] for s in mine], "sensor_types": [s["type"] for s in mine],
                          "label": text, "mass_kg": 0.0, "mirror": "", "mode": r.get("mode", ""), "attached": [], "_split": split})
    # two parts with sensors at one station: which one is the station's pod?  Left as they are.
    for sid in sorted({c["station"] for c in cands}):
        there = sorted({c["submodel"] for c in cands if c["station"] == sid and c["sensors"]})
        if len(there) > 1:
            for p in there:
                skip(p, "%d parts with sensors at %s (%s): not one store" % (len(there), sid, ", ".join(there)))
            cands = [c for c in cands if c["submodel"] not in there]
    # 3.7.20: a part that goes with a part store (the MAD's casing, the pod's glass) follows its option
    rule_of = {r["name"]: r for r in sheet.get("parts", [])}
    touch = {}
    for a, b in (facts.get("part_touch") or []) if have_geo else []:
        touch.setdefault(a, set()).add(b)
        touch.setdefault(b, set()).add(a)
    taken = {c["submodel"] for c in cands}
    for p in list(dict.fromkeys(c["submodel"] for c in cands if c["sensors"])):
        mine_c = [c for c in cands if c["submodel"] == p]
        sts = {c["station"] for c in mine_c}
        with_it = []
        for q in sorted(touch.get(p, ())):
            if q in taken or q not in rule_of or q in mounted or is_part_store(rule_of[q]):
                continue
            if {rename.get(s, s) for s in near.get(q, []) if rename.get(s, s) in ext} - sts:
                continue
            if all(stock_shows(ac, pr, q) == stock_shows(ac, pr, p) for pr in presets):
                with_it.append(q)
        if with_it and mine_c[0]["half"]:
            skip(p, "split per side, and %s goes with it: left as it is" % ", ".join(with_it))
            cands = [c for c in cands if c["submodel"] != p]
            continue
        for c in mine_c:
            c["attached"] = with_it
        taken |= set(with_it)
    if not cands:
        return [], rep
    # ---- 4. mass: AdditionalMass(L) = base + sum of the visible parts' masses (the halves of a part share its mass)
    am = [additional_mass(pr) for pr in presets]
    y = np.array([a[0] for a in am], float)
    classes = {}
    for c in cands:
        classes.setdefault(tuple(stock_shows(ac, pr, c["submodel"]) for pr in presets), []).append(c)
    keys = sorted(classes, key=lambda k: classes[k][0]["submodel"].lower())
    base = 0.0
    if np.abs(y).max() > MASS_TOL_KG:
        A = np.array([[1.0 if k[i] else 0.0 for k in keys] + [1.0] for i in range(len(presets))])
        x, _, rank, _ = np.linalg.lstsq(A, y, rcond=None)
        if rank < A.shape[1]:
            rep["reason"] = "AdditionalMass cannot be split between the parts and a base value (stock never shows them apart)"
            return [], rep
        if np.abs(A @ x - y).max() > MASS_TOL_KG:
            rep["reason"] = "AdditionalMass is not one base value + a constant per part (%s)" % ", ".join(
                "%s %g" % (label(pr), v) for pr, v in zip(presets, y) if abs(v) > MASS_TOL_KG)
            return [], rep
        base = float(x[-1])
        for k, total in zip(keys, x[:-1]):
            members = classes[k]
            if total < -MASS_TOL_KG:
                rep["reason"] = "AdditionalMass would give %s a negative mass" % members[0]["submodel"]
                return [], rep
            if abs(total) > MASS_TOL_KG and len({(c["label"], tuple(c["sensor_types"])) for c in members}) > 1:
                rep["reason"] = "%s always go together but are different equipment: their masses cannot be told apart" % ", ".join(
                    c["submodel"] for c in members)
                return [], rep
            for c in members:
                c["mass_kg"] = round(max(0.0, float(total)) / len(members), 1)
    out = []
    for c in cands:
        if not c["sensors"] and c["mass_kg"] <= MASS_TOL_KG:
            skip(c["submodel"], "no sensor is mounted on it and it has no share of AdditionalMass: not equipment")
            continue
        out.append(c)
    _apply_info(ac, out, (table or {}).get(ac["name"]) or {})            # 3.7.20b: designation, mass, half sensors
    for c in out:
        c["family"] = family_id(c["family_label"])
    out.sort(key=lambda c: (by_id[c["station"]]["order"], c["submodel"], c["half"]))
    # mirror pairs: a part's other half; else the part of the same family on the pair station
    for c in out:
        pair = by_id[c["station"]].get("pair") or ""
        if c["half"]:
            c["mirror"] = next((d["option"] for d in out if d["submodel"] == c["submodel"] and d["half"] != c["half"]), "")
            continue
        twins = [d for d in out if d is not c and d["station"] == pair and d["family"] == c["family"]]
        if pair and len(twins) == 1 and sum(1 for d in out if d["station"] == c["station"] and d["family"] == c["family"]) == 1:
            c["mirror"] = twins[0]["option"]
    systems = sorted({s for a in am for s in a[1]})
    hard = sorted({m["system"] for st in sheet["stations"] for m in st["members"]})
    rep.update(parts=[mesh_name(c) for c in out], base_mass_kg=round(base, 1) + 0.0,
               mass_system=systems[0] if systems else (hard[0] if hard else 0),
               sensors=sorted({i for c in out for i in c["sensors"]}))
    return out, rep


# ------------------------------------------------------------------ clash data (step `partstores`)
def _others(sheet, cands, rename):
    """What the parts are measured against: the stock options and the generated count entries of the other external stations."""
    own = {}
    for c in cands:
        own.setdefault(mesh_name(c), set()).update({c["station"]} | {a for a, b in rename.items() if b == c["station"]})
    opts, ents = [], []
    for st in sheet["stations"]:
        if st["bay"] or st["kind"] == "buoy":
            continue
        for o in st["options"][1:]:
            if o.get("system"):
                opts.append((st["id"], o))
        for f in st.get("families") or []:
            for e in f.get("counts") or []:
                if e.get("offered") and e.get("source") != "stock" and e.get("system"):
                    ents.append((st["id"], f, e))
    return own, opts, ents


def signature(ac, sheet, stores, cands, rename=None):
    from . import meshsig
    own, opts, ents = _others(sheet, cands, rename or {})
    used = sorted({v["store"] for _, o in opts for v in o["variants"] if v["store"]} | {v for _, f, _ in ents for v in f["versions"]}
                  | {e["container"] for _, _, e in ents if e.get("container")})
    hp = [{k: w[k] for k in ("index", "stations", "groups")} for w in ac["weapon_systems"] if w["hardpoint"]]
    blob = json.dumps([VERSION, config.MARGIN_M, ac["model"], ac["submodels"], hp,
                       sorted([mesh_name(c), sorted(own[mesh_name(c)])] + ([c["attached"]] if c.get("attached") else []) for c in cands),
                       [(sid, o["id"], o["group"], [v["store"] for v in o["variants"]]) for sid, o in opts],
                       [(sid, f["family"], f["versions"], e["count"], e.get("mount"), e.get("group"), e.get("container"), e.get("attachments"),
                         e.get("unit_positions"), e.get("unit_rotations"), e.get("unit_offset")) for sid, f, e in ents],
                       [(n, (stores.get(n) or {}).get("model"), (stores.get(n) or {}).get("attachments"), (stores.get(n) or {}).get("round"))
                        for n in used]] + meshsig.element(ac, stores, used), sort_keys=True, default=str)
    return hashlib.sha1(blob.encode()).hexdigest()


def _instance(tris, step):
    from . import geo
    tris = np.asarray(tris, np.float32)
    pts = geo.sample(tris, step)
    return {"pieces": [{"tris": tris, "pts": pts, "step": step}], "box": (tris.reshape(-1, 3).min(axis=0), tris.reshape(-1, 3).max(axis=0))}


def measure(models, lib, ac, sheet, stores, cands, rename=None, margin=None):
    """Every part store against the stores of the other stations, as check.pair_distance measures two stores: rows
    [{part, station, option | family + count, kind overlap / clearance, distance_m, depth_m, store}] (the worst store of a row)."""
    from . import bays, check, geo, mesh
    margin = config.MARGIN_M if margin is None else margin
    rng = np.random.default_rng(12345)
    parts = geo.assemble(models, ac, keep_optional=True)
    halved = {c["submodel"] for c in cands if c.get("half")}
    if halved:                                    # 3.7.20: a side-split part store is measured per half
        from . import split as split_mod
        parts, _ = split_mod.split_sides(parts, ac, names=halved, keep_whole=True)
    parts = {p["name"]: p for p in parts}
    own, opts, ents = _others(sheet, cands, rename or {})
    reach = margin + 0.02
    rows = []
    for c in cands:
        me = mesh_name(c)
        tris = [np.asarray(parts[n]["tris"], np.float32) for n in [me] + list(c.get("attached") or []) if n in parts and len(parts[n]["tris"])]
        if me not in parts or not len(parts[me]["tris"]):
            continue
        tris = tris[0] if len(tris) == 1 else np.concatenate(tris)          # with the parts that go with it (casing, glass)
        area = float(geo.tri_area(tris).sum())
        pin = _instance(tris, max(config.SAMPLE_M, float(np.sqrt(area / 6000.0))))

        def worst_of(insts):
            w = None
            for store, inst in insts:
                if (pin["box"][0] > inst["box"][1] + reach).any() or (inst["box"][0] > pin["box"][1] + reach).any():
                    continue
                pr = check.pair_distance(pin, inst, margin, rng)
                if pr and (w is None or (pr[2], -pr[1]) > (w[0][2], -w[0][1])):
                    w = (pr, store)
            return w

        for sid, o in opts:
            if sid in own[me]:
                continue
            insts = []
            for store in dict.fromkeys(v["store"] for v in o["variants"] if v["store"]):
                for inst in lib.instances(ac, {"store": store, "system": o["system"], "station": o["station"], "group": o["group"]}):
                    if inst["pieces"]:
                        inst["box"] = check._bbox(inst)
                        insts.append((store, inst))
            w = worst_of(insts)
            if w:
                rows.append({"part": me, "station": sid, "option": o["id"], "family": "", "count": 0, "kind": w[0][0],
                             "distance_m": w[0][1], "depth_m": w[0][2], "store": w[1]})
        for sid, f, e in ents:
            if sid in own[me]:
                continue
            insts = []
            for _, store, pos, rot in bays.entry_pieces(ac, stores, e, f.get("versions") or [f.get("default", "")]):
                g = lib.get(store)
                if g is None:
                    continue
                R = mesh.euler(rot).astype(np.float32)
                t = (np.asarray(pos, float) * config.UNIT_M).astype(np.float32)
                inst = {"pieces": [{"store": store, "tris": g["tris"] @ R.T + t, "pts": g["pts"] @ R.T + t, "step": g["step"]}]}
                inst["box"] = check._bbox(inst)
                insts.append((store, inst))
            w = worst_of(insts)
            if w:
                rows.append({"part": me, "station": sid, "option": "", "family": f["family"], "count": e["count"],
                             "kind": w[0][0], "distance_m": w[0][1], "depth_m": w[0][2], "store": w[1]})
    return rows


def special_sheet(name):
    """build/stations_special/<name>.json - the sheet as it was before the two end-of-build rules - when it belongs to the sheet in
    build/stations (its final_sha1), without that key; else None."""
    p = os.path.join(config.BUILD, "stations_special", name + ".json")
    f = os.path.join(config.BUILD, "stations", name + ".json")
    if not os.path.isfile(p) or not os.path.isfile(f):
        return None
    with open(p, encoding="utf-8") as fh:
        sheet = json.load(fh)
    with open(f, "rb") as fh:
        if sheet.pop("final_sha1", None) != hashlib.sha1(fh.read()).hexdigest():
            return None
    return sheet


def pre_rule_sheet(name):
    """The finished sheet before the two end-of-build rules: build/stations_special when the rules changed the sheet, else the
    sheet itself.  None: no sheet, or one the rules changed whose earlier state is not on file."""
    sheet = special_sheet(name)
    if sheet is not None:
        return sheet
    f = os.path.join(config.BUILD, "stations", name + ".json")
    if not os.path.isfile(f):
        return None
    with open(f, encoding="utf-8") as fh:
        sheet = json.load(fh)
    if "part_stores" in sheet or "part_sensors" in sheet or \
            any(n["kind"] in ("part_stores", "launcher_station", "added_options") for n in sheet.get("notes", [])):
        return None
    return sheet


# ---------------------------------------------------------------------------------------------------- 3.7.20, rule C: part_sensors
FOLLOWED = ("ECM", "LaserDesignator")      # the functions that go away with their pod: jammers and laser designators
COINCIDENCE = ("stock: shown exactly when this", "stock: hidden exactly when this")      # parts.py: one store / station that stock
                                                                                         # happens to load exactly with the part


def sensor_parts(sheet, ac, facts, taken=()):
    """Rule C (FORMAT.md 16e): the optional parts that are NO part store, carry a jammer or a laser designator ([SensorSystem<n>]
    Mount=<part>, type ECM / LaserDesignator) and follow the base stock loadout (part rule mode `preset`).  The sheet names them in
    `part_sensors` and the plugin removes their sensors from a custom loadout exactly when that loadout hides the part.
    A part whose rule is a coincidence of the stock loadouts falls back to `preset` first: mode `shown_when` / `hidden_when` on the
    one store or station that stock happens to load exactly with the part (basis COINCIDENCE), none of the named stations within
    0.30 m of its mesh (parts facts `near`) - the J-16D's jammer pods, which stock shows exactly with the PL-10 of another pylon.
    taken = the sub-models the part-store rule turns into options, and the parts that go with them.
    -> {"parts": [{part, sensors, fallback: the mode its rule had ("" = it was `preset`)}], "skipped": [{part, reason}]};
    nothing is changed here (follow_sensors does that)."""
    plan = {"parts": [], "skipped": []}
    sens = ac.get("sensors")
    if not sens or not sheet.get("presets"):
        return plan
    mounted = {}
    for s in sens:
        if s["type"] in FOLLOWED:
            mounted.setdefault(s["mount"], []).append(s["index"])
    odd_nation = {s["mount"] for s in sens if any(n["mount"] != s["mount"] for n in s.get("nations") or [])} | \
                 {n["mount"] for s in sens for n in s.get("nations") or [] if n["mount"] != s["mount"]}
    have_geo = bool(facts) and facts.get("model") == "ok"
    near = (facts.get("near") or {}) if have_geo else {}
    for r in sheet.get("parts", []):
        p = r["name"]
        if p not in mounted or p in taken or is_part_store(r):
            continue
        mode, conds = r.get("mode", ""), list(r.get("shown_when") or []) + list(r.get("hidden_when") or [])
        if p in odd_nation:
            plan["skipped"].append({"part": p, "reason": "a nation's own sensor section moves a sensor on or off it"})
        elif mode == "preset":
            plan["parts"].append({"part": p, "sensors": sorted(mounted[p]), "fallback": ""})
        elif mode in ("shown_when", "hidden_when"):
            named = sorted({c["station"] for c in conds})
            at = set(near.get(p, [])) | set(near.get(p + "#L", [])) | set(near.get(p + "#R", []))
            why = "" if have_geo else "no parts geometry for this sheet"
            why = why or ("" if conds and (r.get("basis") or "").startswith(COINCIDENCE) else
                          "its rule (%s) rests on the stores that use it" % mode)
            why = why or ("" if not set(named) & at else "it sits at %s, a station its rule names" % ", ".join(sorted(set(named) & at)))
            why = why or ("it is split per side" if r.get("split") else "")
            if why:
                plan["skipped"].append({"part": p, "reason": why + ": its sensor stays as the base stock loadout has it"})
            else:
                plan["parts"].append({"part": p, "sensors": sorted(mounted[p]), "fallback": mode})
        elif not (mode == "fixed" and r.get("default") == "visible"):          # always there: nothing to follow
            plan["skipped"].append({"part": p, "reason": "its rule is `%s` (%s): its sensor stays as the base stock loadout has it"
                                                         % (mode, r.get("default", ""))})
    return plan


def follow_sensors(sheet, plan):
    """Applies a sensor_parts plan: the fallback rules, `part_sensors`.  -> report rows [{part, sensors, fallback, stock_differs}]"""
    rules = {r["name"]: r for r in sheet["parts"]}
    presets = sheet.get("presets") or []
    out, recount = [], False
    for x in plan["parts"]:
        p, r = x["part"], rules[x["part"]]
        if x["fallback"]:
            vis = p not in (presets[0].get("hide") or [])                      # parts.py: a `preset` rule's default
            recount = recount or bool(r.get("differs"))
            r.update(mode="preset", default="visible" if vis else "hidden", shown_when=[], hidden_when=[],
                     basis="follows the base stock loadout (3.7.20): it carries sensor %s and sits at none of the stations its rule "
                           "named; before (%s): %s" % ("/".join(map(str, x["sensors"])), x["fallback"], r.get("basis", "")),
                     exact=True, differs=[], default_hidden=not vis, show_with=[])
            for st in sheet["stations"]:                                       # no store shows or hides it any more
                for f in st.get("families") or []:
                    for e in f.get("counts") or []:
                        if p in (e.get("parts") or []):
                            e["parts"] = [q for q in e["parts"] if q != p]
            sheet["conflicts"] = [c for c in sheet.get("conflicts", []) if c.get("part") != p]
        differs = []
        for pr in presets:
            hidden, gone = p in (pr.get("hide") or []), removed_sensors(pr)
            for i in x["sensors"]:
                if hidden != (i in gone):
                    differs.append({"loadout": label(pr), "kind": "sensor_kept_without_part" if hidden else "sensor_removed_with_part",
                                    "detail": ("stock keeps sensor %d although it hides %s" if hidden else
                                               "stock removes sensor %d although it shows %s") % (i, p)})
        out.append({"part": p, "sensors": list(x["sensors"]), "fallback": x["fallback"], "stock_differs": differs})
    pc = sheet.get("parts_check") or {}
    if recount and "presets_reproduced" in pc:
        bad = {d["loadout"] for r in sheet["parts"] for d in r.get("differs", [])}
        pc["presets_reproduced"] = sum(1 for pr in presets if label(pr) not in bad)
        pc["differences"] = sum(len(r.get("differs", [])) for r in sheet["parts"])
    sheet["part_sensors"] = [{"part": x["part"], "sensors": list(x["sensors"])} for x in plan["parts"]]
    return out


def _step_inputs(ac, stores):
    """The sheet before the two rules, the parts facts (valid for the sheet the steps measure) and the launcher stations folded
    into their mains."""
    from . import launchers, parts as parts_mod
    sheet = pre_rule_sheet(ac["name"])
    sp = scan.step_sheet_path(ac["name"])
    if sheet is None or not os.path.isfile(sp):
        return None, None, {}
    with open(sp, encoding="utf-8") as fh:
        step = json.load(fh)
    facts = parts_mod.load_facts(ac["name"])
    if facts and facts.get("signature") != parts_mod._signature(ac, step, stores):
        facts = None
    from . import addopts
    addopts.apply(sheet, ac, stores)          # 3.7.20c: rule D first - the part stores are measured against the options it adds
    return sheet, facts, launchers.detect(sheet, ac, stores)["rename"]


def run(only=None, budget=140, fresh=False, verbose=True):
    from . import geo, layers as layers_mod, mesh
    t0 = time.time()
    aircraft, stores = scan.load()
    out = os.path.join(config.BUILD, "partstores")
    os.makedirs(out, exist_ok=True)
    models = lib = None
    done = left = 0
    for ac in aircraft:
        if only and ac["name"] not in only:
            continue
        if not ac.get("sensors") and not ac.get("optional_parts"):
            continue
        sheet, facts, rename = _step_inputs(ac, stores)
        if sheet is None:
            continue
        cands, _ = candidates(ac, sheet, facts, rename)
        fp = os.path.join(out, ac["name"] + ".json")
        if not cands:
            continue
        sig = signature(ac, sheet, stores, cands, rename)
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
        t1 = time.time()
        try:
            res = {"aircraft": ac["name"], "version": VERSION, "signature": sig, "parts": [mesh_name(c) for c in cands],
                   "rows": measure(models, lib, ac, sheet, stores, cands, rename)}
        except MemoryError:
            raise
        except Exception as ex:
            res = {"aircraft": ac["name"], "version": VERSION, "signature": sig, "parts": [mesh_name(c) for c in cands], "rows": [],
                   "error": repr(ex)}
        res["seconds"] = round(time.time() - t1, 1)
        scan.dump(fp, res)
        done += 1
        if verbose:
            print("  %-28s %d part store(s), %d clash row(s)%s" % (ac["name"], len(cands), len(res["rows"]),
                                                               "  ERROR " + res["error"] if res.get("error") else ""))
    print("partstores: %d aircraft measured this run, %d left" % (done, left))
    return 2 if left else 0


def load(name):
    p = os.path.join(config.BUILD, "partstores", name + ".json")
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


# ------------------------------------------------------------------ into the sheet
_ENTRY_ORDER = ("attachments", "clears", "container", "count", "geometry", "group", "in_memory", "mount", "offered", "option", "parts",
                "parts_option", "positions", "rack", "rack_label", "rack_mass_kg", "rack_own", "ready", "source", "source_group",
                "station", "stock_options", "system", "unit_offset", "unit_positions", "unit_rotations", "carriage")


def _entry(c):
    oid = c["option"]
    e = {"attachments": [], "clears": [], "container": "", "count": 1,
         "geometry": {"airframe": KIND, "failed": [], "gap_m": -999.0, "gear_m": -999.0, "self_m": -999.0, "status": KIND, "tried": 0},
         "group": "", "in_memory": False, "mount": KIND, "offered": True, "option": oid, "parts": [c["submodel"]] + list(c.get("attached") or []),
         "parts_option": oid,
         "positions": [], "rack": "", "rack_label": "", "rack_mass_kg": 0.0, "rack_own": False, "ready": [], "source": "stock",
         "source_group": "", "station": c["game_station"], "stock_options": [oid], "system": c["system"],
         "unit_offset": [0.0, 0.0, 0.0], "unit_positions": [], "unit_rotations": [], "carriage": KIND}
    return {k: e[k] for k in _ENTRY_ORDER}


def _station_kind(st):
    kinds = {o["kind"] for o in st["options"][1:]}
    if kinds == {"buoy"}:
        return "buoy"
    if st["bay"]:
        return "bay"
    if kinds == {"tank"}:
        return "tank"
    if kinds == {"pod"}:
        return "pod"
    return "pylon"


def _split_record(rec, sts):
    """parts[].split of a side-split part store (FORMAT.md 5, `by` "side") from the parts facts' mesh record (build writes the same
    record for a rack both wings show, build._side_split_into_sheet); sts = {side: [the station of that half's option]}."""
    from . import split as split_mod
    out = {"by": "side", "mesh": rec["mesh"], "resource": rec["resource"], "readable": rec["readable"], "donor": rec["donor"],
           "weld": split_mod.WELD_UNITS,
           "lods": [{"lod": l["lod"], "mesh": l["mesh"], "triangles": l["triangles"],
                     "halves": [{"side": h["side"], "stations": sts[h["side"]], "centre": h["centre"], "size": h["size"],
                                 "triangles": h["triangles"], "pieces": h["pieces"]} for h in l["halves"]]}
                    for l in rec["lods"]]}
    if rec["readable"] is False and not rec.get("donor"):
        out["gpu_readback"] = True
    return out


def apply(sheet, ac, stores, icons, cands, rep, res, rename=None):
    """Writes the part stores `cands` (candidates()) into the finished sheet; `res` = build/partstores/<aircraft>.json or None.
    -> report for build/part_stores.json."""
    from . import parts as parts_mod
    rename = rename or {}
    by_id = {st["id"]: st for st in sheet["stations"]}
    order = {st["id"]: st["order"] for st in sheet["stations"]}
    presets = sheet["presets"]
    rules = {r["name"]: r for r in sheet["parts"]}
    sig = signature(ac, sheet, stores, cands, rename)             # of the sheet as the step measured it: before anything is written
    measured = bool(res) and not res.get("error") and res.get("signature") == sig
    by_part = {}
    for c in cands:
        by_part.setdefault(c["submodel"], []).append(c)
    # a stock preset picks the option where stock really shows the part and that station carries nothing
    plan, picked_in = [], {}
    for pr in presets:
        busy = {rename.get(k["station"], k["station"]) for k in pr["picks"]}
        for c in cands:
            if stock_shows(ac, pr, c["submodel"]) and c["station"] not in busy:
                plan.append((pr, c))
                picked_in.setdefault(c["option"], []).append(label(pr))
    fam_rows = {}
    for c in cands:
        st = by_id[c["station"]]
        oid = c["option"]
        icon = icons.part_icon(c.get("icon_types", c["sensor_types"])) if icons is not None else ""
        part = {"submodel": c["submodel"], "label": c["label"], "sensors": list(c["sensors"]), "mass_kg": c["mass_kg"]}
        if "mass_source" in c:                                            # 3.7.20b: informational
            part.update(mass_source=c["mass_source"], mass_estimated=c["mass_estimated"])
        part.update(icon=icon, mirror=c["mirror"])
        if c["half"]:
            part["half"] = c["half"]
        opt = {"id": oid, "system": c["system"], "station": c["game_station"], "value": "", "datebased": "", "group": "", "count": 1,
               "kind": KIND, "year": 0, "until": 0, "year_source": "none", "variants": [], "nations": [],
               "loadouts": picked_in.get(oid, []), "family": c["family"], "family_count": 1, "rack": "", "rack_label": "", "part": part}
        real = st["options"][1:] + [opt]
        real.sort(key=lambda o: (o["kind"], o["value"].lower(), o["system"], o["station"]))
        st["options"] = st["options"][:1] + real
        st["capacity"] = max(st["capacity"], 1)
        st["kind"] = _station_kind(st)
        fam = {"family": c["family"], "name": c.get("family_label", c["label"]), "type": KIND, "stepper": False, "default": oid, "versions": [oid],
               "options": [oid], "cap": 1, "counts": [_entry(c)]}
        # families stand in the order of their first option (counts.annotate); the others keep their places
        ids = [o["id"] for o in st["options"]]
        first = lambda f: min([ids.index(i) for i in f.get("options", []) if i in ids] or [-1])
        at = next((n for n, f in enumerate(st["families"]) if first(f) > ids.index(oid)), len(st["families"]))
        st["families"].insert(at, fam)
        fam_rows.setdefault(c["family"], []).append({"store": oid, "label": c["label"], "type": KIND, "year": 0, "year_source": "none",
                                                     "unit_mass_kg": c["mass_kg"], "icon": icon, "layer": ac["layer"]})
    # ---- the part rules: shown when (one of) its option(s) is picked, whatever the rule was before
    follows = {}                    # rule name -> the part store it belongs to (itself, or the part it goes with)
    for p, cs in by_part.items():
        r = rules[p]
        conds = [{"station": c["station"], "option": c["option"], "group": "", "rack": "", "member": ""} for c in cs]
        if cs[0]["mode"] == "preset" and not cs[0]["half"]:
            basis = "part store (3.7.19): shown when it is picked on %s; before: %s" % (cs[0]["station"], r.get("basis", ""))
        else:
            basis = "part store (3.7.20): shown when it is picked on %s; before (%s): %s" % (
                " / ".join(c["station"] for c in cs), cs[0]["mode"], r.get("basis", ""))
        r.update(mode="shown_when", default="hidden", shown_when=conds, hidden_when=[], basis=basis,
                 exact=True, differs=[], default_hidden=True, show_with=[])
        follows[p] = p
        if cs[0]["half"]:
            sts = {c["half"]: [c["station"]] for c in cs}
            if r.get("split"):
                for lod in r["split"]["lods"]:
                    for h in lod["halves"]:
                        h["stations"] = sts[h["side"]]
            else:
                r["split"] = _split_record(cs[0]["_split"], sts)
            pc = sheet.get("parts_check")
            if pc is not None:
                row = {"part": p, "sides": [{"side": sd, "stations": sts[sd], "own_stores_carried": True, "not_carried": [],
                                             "other_side_touching": []} for sd in HALVES]}
                rows = [x for x in pc.get("split_sides") or [] if x["part"] != p] + [row]
                pc["split_sides"] = rows
        for q in cs[0]["attached"]:
            rq = rules[q]
            rq.update(mode="shown_when", default="hidden", shown_when=[dict(x) for x in conds], hidden_when=[],
                      basis="goes with the part store %s (3.7.20): shown when that is picked; before (%s): %s" % (
                          p, rq.get("mode", ""), rq.get("basis", "")),
                      exact=True, differs=[], default_hidden=True, show_with=[])
            follows[q] = p
    # nothing else shows these parts any more: the other stations' entries, and the contact rows that rested on their old rules
    for st in sheet["stations"]:
        for f in st.get("families") or []:
            for e in f.get("counts") or []:
                if e.get("mount") != KIND and any(x in follows for x in e.get("parts") or []):
                    e["parts"] = [x for x in e["parts"] if x not in follows]
    sheet["conflicts"] = [x for x in sheet["conflicts"] if x.get("part") not in follows]
    for pr, c in plan:
        # in station order; the picks that are there keep their places
        at = next((n for n, k in enumerate(pr["picks"]) if order.get(k["station"], 0) > order[c["station"]]), len(pr["picks"]))
        pr["picks"].insert(at, {"station": c["station"], "option": c["option"]})
    for fid, rows in fam_rows.items():
        sheet["families"].append({"id": fid, "designation": "", "type": KIND, "tables": [],
                                  "versions": sorted(rows, key=lambda v: (v["year"], v["label"], v["store"])), "category": CATEGORY})
    sheet["families"].sort(key=lambda f: f["id"])
    # ---- against stock: the rules, and the sensors and the mass a custom loadout would get from the same picks
    opt_of = {(st["id"], o["id"]): o for st in sheet["stations"] for o in st["options"]}
    sens_of = {}
    for c in cands:
        for i in c["sensors"]:
            sens_of.setdefault(i, []).append(c)
    good, stock_differs = 0, []
    for pr in presets:
        picks = {k["station"]: opt_of[(k["station"], k["option"])] for k in pr["picks"] if (k["station"], k["option"]) in opt_of}
        on = {c["option"] for c in cands if picks.get(c["station"], {}).get("id") == c["option"]}
        ok = True
        for name, p in follows.items():
            want, got = stock_shows(ac, pr, name), parts_mod.part_visible(rules[name], picks, pr["hide"])
            if want == got:
                continue
            ok = False
            busy = [c["station"] for c in by_part[p] if c["station"] in picks and c["option"] not in on]
            d = {"loadout": label(pr), "stock": "visible" if want else "hidden", "rule": "visible" if got else "hidden",
                 "reason": "stock_shows_with_store" if want else "other",
                 "detail": ("stock shows it although a store is on %s" % ", ".join(busy)) if want else "rule shows it, stock hides it"}
            rules[name]["differs"].append(d)
            rules[name]["exact"] = False
            if name == p:
                stock_differs.append({"loadout": label(pr), "part": p, "kind": "shown_with_store",
                                      "detail": "stock shows %s although %s" % (p, ", ".join(
                                          "%s carries %s" % (s, picks[s]["id"]) for s in busy))})
        gone = {i for i, cs in sens_of.items() if not any(c["option"] in on for c in cs)}
        stock_gone = removed_sensors(pr) & set(rep["sensors"])
        if gone != stock_gone:
            ok = False
            for i in sorted(gone ^ stock_gone):
                p = sens_of[i][0]["submodel"]
                stock_differs.append({"loadout": label(pr), "part": p, "kind": "sensor_removed_with_part" if i in stock_gone else "sensor_kept_without_part",
                                      "detail": ("stock removes sensor %d although the picks carry %s" if i in stock_gone else
                                                 "stock keeps sensor %d although the picks do not carry %s") % (i, p)})
        mass = rep["base_mass_kg"] + sum(c["mass_kg"] for c in cands if c["option"] in on)
        if abs(mass - additional_mass(pr)[0]) > MASS_TOL_KG * max(1, len(cands)):
            ok = False                                                    # 3.7.20b: a sourced pod mass where stock adds none
            stock_differs.append({"loadout": label(pr), "part": ", ".join(dict.fromkeys(c["submodel"] for c in cands if c["option"] in on)),
                                  "kind": "mass_differs", "detail": "stock AdditionalMass %g kg, the picks give %g kg" % (
                                      additional_mass(pr)[0], mass)})
        good += ok
    pc = sheet.get("parts_check") or {}
    if "presets_reproduced" in pc:
        bad = {d["loadout"] for r in sheet["parts"] for d in r.get("differs", [])}
        pc["presets_reproduced"] = sum(1 for pr in presets if label(pr) not in bad)
        pc["differences"] = sum(len(r.get("differs", [])) for r in sheet["parts"])
    sheet["part_stores"] = {"sensors": list(rep["sensors"]), "base_mass_kg": rep["base_mass_kg"], "mass_system": rep["mass_system"],
                            "options": [{"station": c["station"], "option": c["option"]} for c in cands],
                            "presets": len(presets), "presets_reproduced": good}
    # clash rows
    n_rows = 0
    if measured:
        ent_of = {(st["id"], f["family"], e["count"]): e for st in sheet["stations"] for f in st["families"] for e in f["counts"]}
        own = {mesh_name(c): c for c in cands}
        have = {(x["a"], x["a_option"], x["b"], x["b_option"]) for x in sheet["conflicts"]}
        for row in res.get("rows", []):
            c = own.get(row["part"])
            T = row["station"]              # a launcher station is still a station here: launchers.fold moves its rows
            if c is None or T not in by_id or rename.get(T, T) == c["station"]:
                continue
            S, oid = c["station"], c["option"]
            mine = ent_of[(S, c["family"], 1)]
            if row["option"]:
                if (T, row["option"]) not in opt_of:
                    continue
                both = [label(pr) for pr in presets if {"station": S, "option": oid} in pr["picks"]
                        and {"station": T, "option": row["option"]} in pr["picks"]]
                a, b = ((S, oid, ""), (T, row["option"], row["store"]))
                if order[T] < order[S]:
                    a, b = b, a
                if (a[0], a[1], b[0], b[1]) in have:
                    continue
                have.add((a[0], a[1], b[0], b[1]))
                sheet["conflicts"].append({"a": a[0], "a_option": a[1], "b": b[0], "b_option": b[1], "kind": row["kind"],
                                           "distance_m": row["distance_m"], "depth_m": row["depth_m"], "in_stock": both,
                                           "a_store": a[2], "b_store": b[2], "enforce": not both, "override": ""})
                n_rows += 1
                if row["kind"] == "overlap" and not both:
                    ref = {"count": 0, "family": "", "option": row["option"], "station": T}
                    if ref not in mine["clears"]:
                        mine["clears"].append(ref)
                    back = {"count": 0, "family": "", "option": oid, "station": S}
                    for f in by_id[T]["families"]:
                        for e in f["counts"]:
                            if e.get("source") == "stock" and e.get("option") == row["option"] and back not in e["clears"]:
                                e["clears"].append(back)
            elif row["kind"] == "overlap":
                e = ent_of.get((T, row["family"], row["count"]))
                if e is None or not e.get("offered"):
                    continue
                back = {"count": 0, "family": "", "option": oid, "station": S}
                if back not in e["clears"]:
                    e["clears"].append(back)
                ref = {"count": row["count"], "family": row["family"], "option": "", "station": T}
                if ref not in mine["clears"]:
                    mine["clears"].append(ref)
                n_rows += 1
    sheet["notes"].append({"kind": "part_stores", "station": ",".join(dict.fromkeys(c["station"] for c in cands)), "loadout": "",
                           "detail": "%d optional sub-model(s) are stores of their stations: %s; a custom loadout writes SensorsToRemove "
                                     "and AdditionalMass from the picks (base %g kg); %d of %d stock presets reproduced" % (
                                         len(by_part), ", ".join("%s on %s (%s%s%s%s)" % (
                                             mesh_name(c), c["station"], c["label"],
                                             ", sensor " + "/".join(map(str, c["sensors"])) if c["sensors"] else "",
                                             ", %g kg" % c["mass_kg"] if c["mass_kg"] else "",
                                             ", with " + " + ".join(c["attached"]) if c["attached"] else "") for c in cands),
                                         rep["base_mass_kg"], good, len(presets))})
    if not measured:
        sheet["notes"].append({"kind": "part_stores_not_measured", "station": "", "loadout": "",
                               "detail": (res or {}).get("error", "")[:200] or "run `python3 -m alm2 partstores` (then build) for the clash "
                               "data of the part stores against the other stations' stores"})
    return dict(rep, applied=[dict({k: c[k] for k in ("submodel", "half", "option", "station", "label", "family", "sensors", "mass_kg", "mirror",
                                                      "mode", "attached")},
                                   **{k: c[k] for k in ("family_label", "mass_source", "mass_estimated")      # 3.7.20b: the table's
                                      if k in c and (k != "family_label" or c[k] != c["label"])}) for c in cands],
                measured=measured, clash_rows=n_rows, presets=len(presets), presets_reproduced=good, stock_differs=stock_differs)
