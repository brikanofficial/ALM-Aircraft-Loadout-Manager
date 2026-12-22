"""build_overrides: the per-aircraft override files the build reads (limits, mass, origin, shared stations, part clears, VTO limits)."""
import csv
import json
import os

from . import config


def load_limits(path=None):
    """research/limits.csv (aircraft_file, mtow_kg, source_url, confidence, ...) -> {aircraft: row}."""
    path = path or os.path.join(config.ROOT, "research", "limits.csv")
    out = {}
    if os.path.isfile(path):
        with open(path, encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                name = (row.get("aircraft_file") or "").strip().lower()
                if name.endswith(".ini"):
                    name = name[:-4]
                try:
                    kg = float((row.get("mtow_kg") or "").strip())
                except ValueError:
                    continue
                if name and kg > 0:
                    out[name] = {"mtow_kg": kg, "source": (row.get("source_url") or "").strip(),
                                 "confidence": (row.get("confidence") or "").strip()}
    return out


def load_mass_overrides(path=None):
    """TASK_371: research/mass_overrides.csv (aircraft_file, layer, game_empty_kg, game_max_fuel_kg, empty_kg, max_fuel_kg, source_url,
    confidence, note) -> {aircraft: row}; `layer` (scan layer id, e.g. workshop:3505420313; empty = any) = the file the row is for.  A row replaces the sheet's mass.empty_kg / max_fuel_kg (the plugin's takeoff weight) ONLY
    while the aircraft file still has the recorded game values: an implausible figure in another mod's file (S-2F EmptyMass 18,234
    kg) is not copied into ALM's weight check, and a fixed file ends the override by itself (note `mass_override_skipped`)."""
    path = path or os.path.join(config.ROOT, "research", "mass_overrides.csv")
    out = {}
    if os.path.isfile(path):
        with open(path, encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                name = (row.get("aircraft_file") or "").strip().lower()
                try:
                    vals = {k: float((row.get(k) or "").strip()) for k in ("game_empty_kg", "game_max_fuel_kg", "empty_kg", "max_fuel_kg")}
                except ValueError:
                    continue
                if name and vals["empty_kg"] > 0:
                    out[name] = dict(vals, layer=(row.get("layer") or "").strip(), source=(row.get("source_url") or "").strip(), confidence=(row.get("confidence") or "").strip(),
                                     note=(row.get("note") or "").strip())
    return out


def apply_mass_override(sheet, ac, ovr):
    """TASK_371: see load_mass_overrides.  Keeps the game's figures in mass.game_empty_kg / game_max_fuel_kg."""
    if not ovr or (ovr.get("layer") and ovr["layer"] != ac["layer"]):
        return                                      # the row is for another mod's file of this aircraft (e.g. a disabled mod)
    m = sheet["mass"]
    if abs(m["empty_kg"] - ovr["game_empty_kg"]) > 0.5 or abs(m["max_fuel_kg"] - ovr["game_max_fuel_kg"]) > 0.5:
        sheet["notes"].append({"kind": "mass_override_skipped", "station": "", "loadout": "",
                               "detail": "research/mass_overrides.csv expects %s %g kg / %s %g kg, the file has %g / %g kg: the game's "
                                         "figures are used" % (m["empty_key"], ovr["game_empty_kg"], m["fuel_key"], ovr["game_max_fuel_kg"],
                                                               m["empty_kg"], m["max_fuel_kg"])})
        return
    m.update(game_empty_kg=m["empty_kg"], game_max_fuel_kg=m["max_fuel_kg"], empty_kg=ovr["empty_kg"], max_fuel_kg=ovr["max_fuel_kg"],
             override={"source": ovr["source"], "confidence": ovr["confidence"], "note": ovr["note"]})
    sheet["notes"].append({"kind": "mass_override", "station": "", "loadout": "",
                           "detail": "takeoff weight uses empty %g kg / internal fuel %g kg (research/mass_overrides.csv, %s) instead of the "
                                     "file's %s %g kg / %s %g kg (layer %s)" % (ovr["empty_kg"], ovr["max_fuel_kg"], ovr["source"],
                                     m["empty_key"], m["game_empty_kg"], m["fuel_key"], m["game_max_fuel_kg"], ac["layer"])})


_ORIGIN = {}


def origin_for(name, path=None):
    """TASK_371 (plugin FORMAT_REQUESTS 8): the airframe design's country of origin (game nation name) from research/origin_371.json -
    `aircraft` first, then the first `rules` regex that matches the designation (sheet id without its operator prefix); "" = unknown."""
    import re
    path = path or os.path.join(config.ROOT, "research", "origin_371.json")
    try:
        mt = os.path.getmtime(path)
    except OSError:
        return ""
    if _ORIGIN.get("k") != (path, mt):
        try:
            with open(path, encoding="utf-8") as fh:
                d = json.load(fh)
        except (OSError, ValueError):
            d = {}
        _ORIGIN.update(k=(path, mt), aircraft={k.lower(): v for k, v in (d.get("aircraft") or {}).items()},
                       rules=[(re.compile(r[0]), r[1]) for r in (d.get("rules") or []) if isinstance(r, list) and len(r) >= 2])
    if name in _ORIGIN["aircraft"]:
        return _ORIGIN["aircraft"][name]
    des = name.split("_", 1)[1] if "_" in name else name
    return next((o for rx, o in _ORIGIN["rules"] if rx.search(des)), "")


def load_shared_stations(path=None):
    """TASK_371: research/shared_stations.json -> {aircraft: [[station, station], ...]} (same_as resolved)."""
    path = path or os.path.join(config.ROOT, "research", "shared_stations.json")
    try:
        with open(path, encoding="utf-8") as fh:
            raw = {k: v for k, v in json.load(fh).items() if not k.startswith("_")}
    except (OSError, ValueError):
        return {}
    out = {}
    for k, v in raw.items():
        seen, cur = {k}, v
        while isinstance(cur, dict) and cur.get("same_as") and cur["same_as"] not in seen and cur["same_as"] in raw:
            seen.add(cur["same_as"])
            cur = raw[cur["same_as"]]
        if isinstance(cur, dict) and cur.get("groups"):
            out[k] = [list(g) for g in cur["groups"] if isinstance(g, list) and len(g) >= 2]
    return out


def apply_shared_stations(sheet, groups):
    """TASK_371 (user 2026-12-06: the F-14 fuselage took six AIM-7): game stations that are one real station carry one load.
    Every pair of options of two such stations becomes an enforced conflict row (kind `shared_station`), and every offered count
    entry of one clears every pick of the other (stock options and offered count entries), both ways - unless a stock loadout
    carries both (the stock baseline).  -> number of station pairs applied."""
    if not groups:
        return 0
    by = {st["id"]: st for st in sheet["stations"]}
    order = {st["id"]: i for i, st in enumerate(sheet["stations"])}
    picks_of = {}
    for st in sheet["stations"]:
        refs = [("o", o["id"]) for o in st["options"][1:]]
        for f in st.get("families", []):
            for e in f.get("counts", []):
                if e.get("offered") and not (e.get("source") == "stock" and e.get("option")):
                    refs.append(("f", f["family"], e["count"]))
        picks_of[st["id"]] = refs
    stock_together = set()
    for pr in sheet.get("presets", []):
        ids = {p["station"] for p in pr.get("picks", [])}
        for g in groups:
            for a in g:
                for b in g:
                    if a != b and a in ids and b in ids:
                        stock_together.add((a, b))
    n = 0
    for g in groups:
        for i, a in enumerate(g):
            for b in g[i + 1:]:
                if a not in by or b not in by or (a, b) in stock_together:
                    continue
                if order[a] > order[b]:
                    a, b = b, a
                n += 1
                have = {(c["a"], c["a_option"], c["b"], c["b_option"]) for c in sheet["conflicts"]}
                for oa in by[a]["options"][1:]:
                    for ob in by[b]["options"][1:]:
                        if (a, oa["id"], b, ob["id"]) in have:
                            for c in sheet["conflicts"]:
                                if (c["a"], c["a_option"], c["b"], c["b_option"]) == (a, oa["id"], b, ob["id"]) and not c["enforce"] and not c["in_stock"]:
                                    c["enforce"], c["override"] = True, ""
                            continue
                        sheet["conflicts"].append({"a": a, "a_option": oa["id"], "b": b, "b_option": ob["id"], "kind": "shared_station",
                                                   "distance_m": 0.0, "depth_m": 0.0, "in_stock": [], "a_store": "", "b_store": "",
                                                   "enforce": True, "override": ""})
                for x, y in ((a, b), (b, a)):
                    for f in by[x].get("families", []):
                        for e in f.get("counts", []):
                            if not e.get("offered"):
                                continue
                            cl = e.setdefault("clears", [])
                            known = {(c["station"], c.get("option", ""), c.get("family", ""), c.get("count", 0)) for c in cl}
                            for r in picks_of[y]:
                                ref = (y, r[1], "", 0) if r[0] == "o" else (y, "", r[1], r[2])
                                if ref not in known:
                                    cl.append({"station": ref[0], "option": ref[1], "family": ref[2], "count": ref[3]})
                                    known.add(ref)
    return n


def load_part_clears(path=None):
    """TASK_372: research/part_clears_372.json -> {aircraft: [row, ...]} for the rows of class `clash` (the other rows document the
    benign / unclear contacts; FORMAT.md 3i)."""
    path = path or os.path.join(config.ROOT, "research", "part_clears_372.json")
    out = {}
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as fh:
            for r in json.load(fh).get("rows", []):
                if r.get("class") == "clash" and r.get("owners"):
                    out.setdefault(r["aircraft"], []).append(r)
    return out


def apply_part_clears(sheet, rows):
    """TASK_372 (user 2026-12-07, item 3): an offered ALM-rack entry whose rack or rounds intersect a sub-model that another station's
    pick shows (research/part_clears_372.json, class `clash`: the part is that station's hardware) clears every pick of that station
    which shows the part - its stock options and its offered count entries, by the sheet's own part rules - unless a stock loadout
    carries both (this station's stock option of the entry's family and count beside that pick).  The plugin applies a clears list
    both ways.  -> (entries changed, clears added, rows whose entry is not in the sheet)"""
    if not rows:
        return 0, 0, 0
    from .parts import part_visible
    by = {st["id"]: st for st in sheet["stations"]}
    rules = {r["name"]: r for r in sheet.get("parts", [])}
    presets = [{p["station"]: p["option"] for p in pr.get("picks", [])} for pr in sheet.get("presets", [])]
    changed, added, missing = set(), 0, 0
    for r in rows:
        st = by.get(r["station"])
        rule = rules.get(r["part"])
        ent = None
        for f in (st or {}).get("families", []):
            if f["family"] != r["family"]:
                continue
            for e in f.get("counts", []):
                if e.get("offered") and e["count"] == r["count"] and e.get("container") == r["container"]:
                    ent = e
        if ent is None or rule is None:
            missing += 1
            continue
        own_stock = set(ent.get("stock_options") or [])
        cl = ent.setdefault("clears", [])
        known = {(c["station"], c.get("option", ""), c.get("family", ""), c.get("count", 0)) for c in cl}
        for b in r["owners"]:
            ob = by.get(b)
            if ob is None:
                continue
            targets = [((b, o["id"], "", 0), {o["id"]}) for o in ob["options"][1:] if part_visible(rule, {b: o})]
            for f in ob.get("families", []):
                for e in f.get("counts", []):
                    if e.get("offered") and part_visible(rule, {b: e}):
                        targets.append(((b, "", f["family"], e["count"]), set(e.get("stock_options") or []) | ({e["option"]} if e.get("option") else set())))
            for ref, their_stock in targets:
                if ref in known:
                    continue
                if any(p.get(r["station"]) in own_stock and p.get(b) in their_stock for p in presets):
                    continue                                   # the stock baseline carries both
                cl.append({"station": ref[0], "option": ref[1], "family": ref[2], "count": ref[3]})
                known.add(ref)
                added += 1
                changed.add((r["station"], r["family"], r["count"]))
    return len(changed), added, missing


def load_vto_limits(path=None):
    """research/vto_limits.csv (aircraft_file, vto_kg, source_url, confidence, note) -> {aircraft: row}.
    Only rows with a vertical takeoff weight > 0; a blank vto_kg means no vertical figure (sheet field 0)."""
    path = path or os.path.join(config.ROOT, "research", "vto_limits.csv")
    out = {}
    if os.path.isfile(path):
        with open(path, encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                name = (row.get("aircraft_file") or "").strip().lower()
                if name.endswith(".ini"):
                    name = name[:-4]
                try:
                    kg = float((row.get("vto_kg") or "").strip())
                except ValueError:
                    continue
                if name and kg > 0:
                    out[name] = {"vto_kg": kg, "source": (row.get("source_url") or "").strip(),
                                 "confidence": (row.get("confidence") or "").strip()}
    return out
