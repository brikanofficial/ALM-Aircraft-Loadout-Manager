"""counts_sig: the stage / cache signatures of an aircraft's counts (moved verbatim, Task 4 split)."""

import hashlib
import json

from . import almracks, beamswap, pylons, carriage as carriage_mod, charts, meshsig, rackrules, racks as racks_mod
from .families import BOMB_TYPES
from .counts_common import (RACK_MESH, VERSION, _group, rack_of_group, unit_of)


def signature(ac, sheet, stores, base_racks):
    st = [(s["id"], s["side"], s["pair"], s["bay"], s["kind"], s["carriage"], s["members"],
           [(o["id"], o.get("family"), o.get("family_count"), o.get("rack"), o["group"], o["loadouts"]) for o in s["options"]],
           [(f["family"], f["versions"], f["options"], f["cap"], f["stepper"]) for f in s.get("families", [])]) for s in sheet["stations"]]
    used = sorted({v for s in sheet["stations"] for f in s.get("families", []) for v in f["versions"]})
    hp = [{k: w[k] for k in ("index", "stations", "groups")} for w in ac["weapon_systems"] if w["hardpoint"]]
    blob = json.dumps([VERSION, ac["model"], ac["submodels"], ac["optional_parts"], hp, st,
                       [(r["name"], r["mode"], r["default"], r["shown_when"], r["hidden_when"]) for r in sheet["parts"]],
                       [(r["station"], r["option"], r["status"], r["gear_m"], r["group_m"]) for r in sheet["geometry"]["airframe"]],
                       [(n, (stores.get(n) or {}).get("model"), (stores.get(n) or {}).get("attachments")) for n in used],
                       [(c["name"], c["model"], c["attachments"], c["round"]) for c in base_racks]]
                      + meshsig.element(ac, stores, set(used) | {c["name"] for c in base_racks})       # TASK_358
                      + carriage_signature(ac, sheet)                                                    # TASK_352
                      + rack_signature(ac, sheet, stores)                                                # TASK_359
                      + charts.signature_element(ac["name"])                                             # TASK_366
                      + alm_signature(ac, sheet)                                                         # TASK_370
                      + launcher_group_element(ac, sheet, stores)                                        # 2026-12-12
                      + beamswap.signature_element(ac["name"])                                           # 2026-12-12 (3n)
                      + pylons.signature_element(ac["name"]),                                            # TASK_373
                      sort_keys=True, default=str)
    return hashlib.sha1(blob.encode()).hexdigest()


RACK_SIG = 1


def alm_rack_ids(ac, sheet):
    """TASK_370: the research rack ids this aircraft's pylons and charts name (where one has an ALM model the count tables use it)."""
    rids = set()
    a = rackrules.aircraft_entry(ac["name"]) or {}
    for p in (a.get("pylons") or {}).values():
        if isinstance(p, dict):
            rids.update(p.get("racks") or [])
    e = charts.entry(ac["name"])
    if e:
        recs = (rackrules.load() or {}).get("racks") or {}
        for sc in e["stations"].values():
            for r in sc["cleared"]:
                rid = charts.rack_id(r.get("rack"), recs) if r.get("usable") else None
                if rid:
                    rids.add(rid)
    return rids


READY_LOADED_SIG = 1
LAUNCHER_GROUP_SIG = 1


def launcher_group_element(ac, sheet, stores):
    """2026-12-12 (FORMAT.md 3m): an aircraft with a launcher group (several places, named neither TER nor MER, only non-bomb stock
    stores on it) and a family with the count stepper recomputes its count tables (Solver sources no longer take those places); []
    for every other aircraft, which keeps its signature."""
    if not any(f.get("stepper") for st in sheet["stations"] for f in st.get("families", [])):
        return []
    by_sys = {w["index"]: w for w in ac["weapon_systems"]}
    other, bombs = set(), set()
    for st in sheet["stations"]:
        for o in st["options"][1:]:
            real = [v["store"] for v in o.get("variants", []) if v.get("store")]
            if not o.get("group") or not real:
                continue
            if (stores.get(unit_of(real[-1], stores)[0]) or {}).get("type") in BOMB_TYPES:
                bombs.add(o["group"].lower())
            w = by_sys.get(o["system"])
            g = _group(w, o["group"]) if w else None
            if g is not None and rack_of_group(g["name"], len(g["positions"]))[0] == "other":
                other.add(o["group"].lower())
    return [["launcher_groups", LAUNCHER_GROUP_SIG]] if other - bombs else []


def ready_loaded_element(sheet, rids):
    """2026-12-12 (FORMAT.md 3m): the count tables of an aircraft that can use an ALM rack and has a mod's ready-loaded rack container
    (a stock option whose container holds more than one round on a rack) follow the Solver's `ready` rule - [] for every other
    aircraft, so they keep their signature and cached tables."""
    if not almracks.signature_element(rids):
        return []
    for st in sheet["stations"]:
        for o in st["options"]:
            if any(v.get("type") == "container" and v.get("kind") == "rack" and int(v.get("rounds") or 0) > 1 for v in o.get("variants", [])):
                return [["alm_ready_loaded", READY_LOADED_SIG]]
    return []


def alm_signature(ac, sheet):
    rids = alm_rack_ids(ac, sheet)
    return (almracks.signature_element(rids) + almracks.stock_counts_element(ac["name"], rids)     # TASK_372: stock_counts_on_rack
            + ready_loaded_element(sheet, rids))                                                  # 2026-12-12: ready-loaded racks


def rack_signature(ac, sheet, stores):
    """TASK_359: the rack element of the signature, only for aircraft whose count tables the rack rules touch (a pylon with a
    multiple bomb rack, rack positions, or a research entry) - every other aircraft keeps its signature and cached result."""
    by_id = {st["id"]: st for st in sheet["stations"]}
    racks = sorted((st["id"], sorted(r.items())) for st in sheet["stations"]
                   for r in [rackrules.station_racks(ac, st, by_id.get(st["pair"]), stores)] if r)
    rp = racks_mod.pylon_map(ac, sheet)
    res = rackrules.signature_element(ac["name"], sheet["stations"])
    if not (racks or rp or res):
        return []
    return [["racks", RACK_SIG, racks, sorted(rp)]] + res


def carriage_info(ac, sheet):
    """TASK_352: (rack pylons {sheet station: {system, station, positions}}, single mode per sheet station, adapter spec per
    sheet station) - carriage.single_mode / adapter_spec, racks.pylon_map."""
    rp = racks_mod.pylon_map(ac, sheet)
    modes = {st["id"]: carriage_mod.single_mode(ac["name"], st, exclude=set(rp.get(st["id"], {}).get("positions", ())))
             for st in sheet["stations"]}
    ads = {st["id"]: carriage_mod.adapter_spec(ac["name"], sheet, st) for st in sheet["stations"]}
    # TASK_359: research/rack_research.json - the single-store rule (direct / rack / adapter) and adapter_with_aim9 per pylon
    by_id = {st["id"]: st for st in sheet["stations"]}
    for st in sheet["stations"]:
        r = rackrules.rule(ac["name"], st, sheet["stations"])
        if r is None:
            continue
        types = {f["family"]: f.get("type", "") for x in (st, by_id.get(st["pair"])) if x for f in x.get("families", [])}
        have = {o["rack"] for x in (st, by_id.get(st["pair"])) if x for o in x["options"][1:]
                if o.get("rack") and types.get(o.get("family", "")) in BOMB_TYPES} | {"TER", "MER"}
        sm = rackrules.single(r, have)
        if sm:
            modes[st["id"]] = {"mode": sm, "basis": "research", "rule": "rack_research",
                               "max_count": modes[st["id"]].get("max_count", 0)}
        awa = rackrules.adapter_with_aim9(r)
        if awa is not None and ads.get(st["id"]):
            # research: the TER mounts directly on the pylon's own rack (MAU-12); with adapter_with_aim9 it (and one store) hangs on
            # the Special Weapons Adapter while the pylon's rails are loaded, without it never
            modes[st["id"]] = dict(modes[st["id"]], ter_direct={"adapter": bool(awa), "when": list(ads[st["id"]]["when"])})
            if awa is False:
                ads[st["id"]] = None
    return rp, modes, {k: v for k, v in ads.items() if v}


def carriage_signature(ac, sheet):
    """The carriage element of the signature: only where it changes what count 1 is (a research rule, one store on a rack,
    an adapter, a rack pylon) - every other aircraft keeps its signature (and its cached result)."""
    rp, modes, ads = carriage_info(ac, sheet)
    live = {st["id"] for st in sheet["stations"] if not st["bay"] and st["kind"] != "buoy" and any(f["stepper"] for f in st.get("families", []))}
    hot = {sid: m for sid, m in modes.items() if sid in live and (m["basis"] == "research" or m["mode"] != "direct")}
    ads = {sid: a for sid, a in ads.items() if sid in live}
    if not (hot or ads or rp):
        return []
    return [["carriage", sorted(hot.items()), sorted(ads.items()), sorted(rp.items())]]


def base_rack_records(stores):
    """The base game's TER / MER containers (scan records them: scan.base_rack_names)."""
    return [s for n, s in sorted(stores.items()) if s and s["layer"] == "base" and s["type"] == "container" and s["attachments"]
            and s.get("round") and (s.get("model") or {}).get("ResourcesMesh", "").lower() in RACK_MESH]
