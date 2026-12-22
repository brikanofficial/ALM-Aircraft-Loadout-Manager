"""TASK_367: ALM station overlays - hardpoint stations (and their options) ALM adds to one aircraft at run time.

Source files `overlays/<aircraft>.json` (format 1, maintained by hand like additions/; `ALM2_OVERLAYS` points elsewhere):
  target / expect / absent / keys   what the plugin puts into the aircraft ini when the game parses it (the plugin's
                                    Core/StationOverlay.cs applies exactly these, guarded by expect / absent);
  year                              first mission year of the added stations (sheet station families get `from_year`);
  rows                              the added game stations that become sheet rows ("k.j" -> stock_name); `helper`
                                    stations ("k.j") are overlay stations that are no row (companion stations);
  options                           option specs: families + count entries for added rows and for stock rows.
The generator
  * scan: checks the overlay against the aircraft's own ini exactly like the plugin (expect / absent / already) and records
    `ac["overlay"]` (state, hash, the added stations) - the weapon-system records stay stock, so every cached step result
    (check, parts, counts, contacts, bays, strips) stays valid and the steps keep measuring the stock rows;
  * build: adds the rows and option specs to the finished sheet (into_sheet), the stations_hash covers the overlay
    stations, the sheet gets `added_stations`, and build/overlays/<aircraft>.json is written for the mod folder.
"""
import copy
import hashlib
import json
import os
import re

from . import config
from . import payload

FORMAT = 1
U = config.UNIT_M


def folder():
    return os.environ.get("ALM2_OVERLAYS", os.path.join(config.ROOT, "overlays"))


def norm(p):
    return (p or "").replace("\\", "/").strip().lstrip("/").lower()


def ohash(target, keys):
    """The plugin's StationOverlay.HashOf: sha256 over target + section/key/value lines, first 16 hex digits."""
    s = norm(target) + "\n" + "".join("%s\n%s\n%s\n" % (k["section"], k["key"], k["value"]) for k in keys)
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


_CACHE = {}


def load_all(path=None):
    """-> {aircraft: overlay dict}; an unusable file is left out (problems in its `problems`)."""
    path = path or folder()
    key = (path, tuple(sorted((f, os.path.getmtime(os.path.join(path, f))) for f in os.listdir(path) if f.endswith(".json")))
           if os.path.isdir(path) else ())
    if key in _CACHE:
        return _CACHE[key]
    out = {}
    if os.path.isdir(path):
        for f in sorted(os.listdir(path)):
            if not f.endswith(".json"):
                continue
            with open(os.path.join(path, f), encoding="utf-8") as fh:
                ov = json.load(fh)
            ov["problems"] = problems(ov, f[:-5])
            if not ov["problems"]:
                ov["hash"] = ohash(ov["target"], ov["keys"])
                out[ov["aircraft"].lower()] = ov
    _CACHE.clear()
    _CACHE[key] = out
    return out


def problems(ov, stem=None):
    p = []
    if ov.get("format") != FORMAT:
        p.append("format %r is not %d" % (ov.get("format"), FORMAT))
    name = (ov.get("aircraft") or "").lower()
    if not name:
        p.append("no aircraft")
    if stem is not None and stem.lower() != name:
        p.append("file name is not the aircraft")
    ov.setdefault("target", "aircraft/%s.ini" % name)
    ov["target"] = norm(ov["target"])
    if not ov["target"].endswith(".ini") or ".." in ov["target"]:
        p.append("bad target")
    if not ov.get("keys"):
        p.append("no keys")
    if not ov.get("expect"):
        p.append("no expectations")
    for k in ov.get("keys", []) + ov.get("expect", []) + ov.get("absent", []):
        if not k.get("section") or not k.get("key"):
            p.append("key without section or name")
    return p


def find(name):
    return load_all().get((name or "").lower())


def same_value(a, b):
    a, b = (a or "").strip(), (b or "").strip()
    if a.lower() == b.lower():
        return True
    pa, pb = a.split(","), b.split(",")
    if len(pa) != len(pb):
        return False
    try:
        return all(abs(float(x) - float(y)) <= 1e-6 for x, y in zip(pa, pb))
    except ValueError:
        return False


def check(ov, ini):
    """The plugin's Apply decision on the aircraft's own parsed ini -> (state, reason): applied | already | skipped."""
    def val(k):
        return ini.get(k["section"], k["key"], None) if ini.has(k["section"], k["key"]) else None
    if all(val(k) is not None and same_value(val(k), k["value"]) for k in ov["keys"]):
        return "already", ""
    for k in ov["expect"]:
        v = val(k)
        if v is None:
            return "skipped", "[%s] %s missing (expected %s)" % (k["section"], k["key"], k["value"])
        if not same_value(v, k["value"]):
            return "skipped", "[%s] %s=%s (expected %s)" % (k["section"], k["key"], v, k["value"])
    for k in ov.get("absent", []):
        v = val(k)
        if v is not None:
            return "skipped", "[%s] %s=%s already defined by another file" % (k["section"], k["key"], v)
    return "applied", ""


def _vec(t):
    try:
        v = [float(x) for x in t.split(",")]
        return v if len(v) == 3 else None
    except ValueError:
        return None


def scan_record(name, ini):
    """scan.scan_aircraft: -> ac["overlay"] or None when no overlay names this aircraft."""
    ov = find(name)
    if ov is None:
        return None
    rel = norm(getattr(ini, "rel", ""))
    if rel and rel != ov["target"] and not rel.endswith("/" + ov["target"]):
        state, reason = "skipped", "file %s is not %s" % (rel, ov["target"])
    else:
        state, reason = check(ov, ini)
    keys = {(k["section"].lower(), k["key"].lower()): k["value"] for k in ov["keys"]}
    stations = []
    for (sec, key), v in keys.items():
        ms, mk = re.match(r"^weaponsystem(\d+)$", sec), re.match(r"^station(\d+)$", key)
        if not (ms and mk):
            continue
        k, j = int(ms.group(1)), int(mk.group(1))
        pos = _vec(v)
        rot = _vec(keys.get((sec, "station%drotation" % j), "0,0,0")) or [0.0, 0.0, 0.0]
        car = keys.get((sec, "station%dcarriage" % j)) or ini.get("WeaponSystem%d" % k, "Carriage", "") or "External"
        stations.append({"system": k, "index": j, "position": pos, "rotation": rot,
                         "parent": keys.get((sec, "station%dparent" % j), ""), "carriage": car,
                         "helper": "%d.%d" % (k, j) in ov.get("helper", []), "stock_name": ov.get("rows", {}).get("%d.%d" % (k, j), "")})
    stations.sort(key=lambda s: (s["system"], s["index"]))
    counts = {}
    for (sec, key), v in keys.items():
        ms = re.match(r"^weaponsystem(\d+)$", sec)
        if ms and key == "numberofstations":
            counts[ms.group(1)] = int(v)
    return {"hash": ov["hash"], "state": state, "reason": reason, "target": ov["target"], "year": int(ov.get("year") or 0),
            "stations": stations, "number_of_stations": counts}


def active(ac):
    o = ac.get("overlay")
    return bool(o) and o["state"] in ("applied", "already")


def hash_systems(ac):
    """The hardpoint records the stations_hash covers: stock, plus the overlay stations when the overlay is active."""
    ws = ac["weapon_systems"]
    if not active(ac):
        return ws
    ws = copy.deepcopy(ws)
    by = {w["index"]: w for w in ws if w["hardpoint"]}
    for s in ac["overlay"]["stations"]:
        w = by.get(s["system"])
        if w is not None and not any(x["index"] == s["index"] for x in w["stations"]):
            w["stations"].append({"index": s["index"], "position": s["position"], "rotation": s["rotation"], "parent": s["parent"]})
    return ws


# ---------------------------------------------------------------------------------------------------------- sheet
GEO = {"airframe": "unchecked", "failed": [], "gap_m": -999.0, "gear_m": -999.0, "self_m": -999.0, "status": "unchecked", "tried": 0}


def _r3(x):
    return round(x + 0.0, 3)


def _row(ac, s):
    k, j = s["system"], s["index"]
    pos = [_r3(c * U) for c in s["position"]]
    side = "C" if abs(pos[0]) < config.CENTER_TOL_M else ("L" if pos[0] < 0 else "R")
    empty = {"id": "empty", "system": 0, "station": 0, "value": "", "datebased": "", "group": "", "count": 0, "kind": "", "year": 0,
             "until": 0, "year_source": "", "variants": [], "nations": [], "loadouts": [], "family": "", "family_count": 0, "rack": "", "rack_label": ""}
    return {"id": "W%dS%d" % (k, j), "order": 0, "name": "", "stock_name": s["stock_name"], "kind": "pylon", "role": "", "role_group": "",
            "capacity": 0, "side": side, "pair": "", "bay": False, "carriage": s["carriage"], "pos_m": pos,
            "members": [{"system": k, "station": j}], "options": [empty], "families": []}


def _version_record(fam, store, stores, dates, icons):
    f = fam["families"].get(fam["of"].get(store, ""), {}) if fam else {}
    v = next((x for x in f.get("versions", []) if x["store"] == store), None)
    s = stores.get(store) or {}
    if v is None:
        y, src = dates.year(store) if dates else (0, "none")
        v = {"store": store, "label": store.split("_", 1)[-1].upper(), "type": s.get("type", ""), "year": y, "year_source": src,
             "unit_mass_kg": s.get("mass", 0.0), "layer": s.get("layer", "")}
    return {"store": store, "label": v["label"], "type": v["type"], "year": v["year"], "year_source": v["year_source"],
            "unit_mass_kg": v["unit_mass_kg"], "icon": icons.icon(store, v["year"]) if icons else "", "layer": v["layer"]}


def _entry(k, j, n, **kw):
    e = {"attachments": [], "clears": [], "container": "", "count": n, "geometry": dict(GEO), "group": "", "in_memory": False,
         "mount": "group", "offered": True, "option": "", "parts": [], "parts_option": "", "positions": [], "rack": "", "rack_label": "",
         "rack_mass_kg": 0.0, "rack_own": False, "ready": [], "source": "overlay", "source_group": "", "station": j, "stock_options": [],
         "system": k, "unit_offset": [0.0, 0.0, 0.0], "unit_positions": [], "unit_rotations": [], "carriage": "pylon"}
    e.update(kw)
    return e


def _counts(spec, k, j, versions, ac, stores, problems):
    m = spec["mount"]
    out = []
    if m == "container":                       # an ALM-owned container (pylon + launcher), one round per attachment
        for n in spec["counts"]:
            att = list(range(1, n + 1))
            out.append(_entry(k, j, n, mount="container", container=spec["container"], attachments=att, in_memory=True,
                              rack_mass_kg=float(spec.get("container_mass_kg", 0.0)), unit_positions=spec["attach"][:n],
                              unit_rotations=[[0.0, 0.0, 0.0]] * n, carriage=spec.get("carriage", "pylon"),
                              ready=[{"store": spec["round"], "value": spec["container"]}] if spec.get("round") in versions and n == len(spec["attach"]) else []))
    elif m in ("ter", "group_ter"):            # a base rack container's attachments (count -> which attachments)
        base = stores.get(spec["rack"]) or payload.container(spec["rack"])   # TASK_369: an ALM-owned rack (H2) from payload/ammunition
        if not base or not base.get("attachments"):
            problems.append("%s: rack %s has no attachments in the scan" % (spec["id"], spec["rack"]))
            return out
        atts = base["attachments"]
        for n, which in sorted((int(a), b) for a, b in spec["counts"].items()):
            pos = [atts[i - 1]["position"] for i in which]
            rot = [atts[i - 1]["rotation"] for i in which]
            if m == "ter":
                full = len(which) == len(atts) and which == list(range(1, len(atts) + 1))
                out.append(_entry(k, j, n, mount="container", container=spec["rack"], attachments=which, in_memory=not full,
                                  rack="TER", rack_label="TER", rack_mass_kg=float(base.get("mass", 0.0)), unit_positions=pos,
                                  unit_rotations=rot, carriage="TER",
                                  ready=[{"store": base["round"], "value": spec["rack"]}] if full and base.get("round") in versions else []))
            else:                              # pods at the rack's attachment points (in-memory group) + the rack shell on a helper station
                hk, hj = (int(x) for x in spec["companions"]["%d.%d" % (k, j)].split("."))
                out.append(_entry(k, j, n, mount="group", in_memory=True, rack="TER", rack_label="TER",
                                  rack_mass_kg=float(spec.get("shell_mass_kg", base.get("mass", 0.0))), unit_positions=pos,
                                  unit_rotations=rot, carriage="TER", companion={"system": hk, "station": hj, "value": spec["shell"]}))
    elif m == "group":                         # a stock position group of the aircraft file
        w = next((w for w in ac["weapon_systems"] if w["index"] == k), None)
        g = next((g for g in (w or {}).get("groups", []) if g["name"].lower() == spec["group"].lower()), None)
        if g is None:
            problems.append("%s: no group %s in [WeaponSystem%d]" % (spec["id"], spec["group"], k))
            return out
        for n in spec["counts"]:
            out.append(_entry(k, j, n, mount="group", group=g["name"], source_group=g["name"], positions=list(range(1, n + 1)),
                              unit_positions=[list(p) for p in g["positions"][:n]], unit_rotations=[[0.0, 0.0, 0.0]] * n))
    else:
        problems.append("%s: unknown mount %s" % (spec["id"], m))
    return out


def _station_of(sheet, key):
    k, j = (int(x) for x in key.split("."))
    return next((st for st in sheet["stations"] if {"system": k, "station": j} in st["members"]), None), k, j


def _versions(spec, sheet, key):
    vs = spec["versions"]
    if isinstance(vs, str) and vs.startswith("from_station:"):        # the versions a stock row's family takes
        src, _, _ = _station_of(sheet, vs.split(":", 1)[1])
        f = next((f for f in (src or {}).get("families", []) if f["family"] == spec["family"]), None)
        return [{"store": v} for v in (f["versions"] if f else [])]
    return vs


def renumber(sheet):
    """build._names_and_pairs on the finished rows: order, display names (sides from the fuselage outward, center front to
    back), pairs kept and new rows paired with their mirror (0.05 m)."""
    rows = sheet["stations"]
    rows.sort(key=lambda s: (round(s["pos_m"][0], 2), -round(s["pos_m"][2], 2), round(s["pos_m"][1], 2), s["members"][0]["system"], s["members"][0]["station"]))
    for i, s in enumerate(rows):
        s["order"] = i + 1
    ids = {s["id"] for s in rows}
    for s in rows:
        if s["pair"] and s["pair"] not in ids:
            s["pair"] = ""
    left = [s for s in rows if s["side"] == "L" and not s["bay"]]
    right = [s for s in rows if s["side"] == "R" and not s["bay"]]
    for a in left:
        if a["pair"]:
            continue
        for b in right:
            if not b["pair"] and max(abs(a["pos_m"][0] + b["pos_m"][0]), abs(a["pos_m"][1] - b["pos_m"][1]), abs(a["pos_m"][2] - b["pos_m"][2])) <= 0.05:
                a["pair"], b["pair"] = b["id"], a["id"]
                break
    center = [s for s in rows if s["side"] == "C" and not s["bay"] and s["kind"] != "buoy"]
    for i, s in enumerate(sorted(center, key=lambda s: (-s["pos_m"][2], s["order"]))):
        s["name"] = "Center" if len(center) == 1 else "Center %d" % (i + 1)
    for side_rows, word in ((left, "Left"), (right, "Right")):
        side_rows = [s for s in side_rows if s["kind"] != "buoy"]
        for i, s in enumerate(sorted(side_rows, key=lambda s: (round(abs(s["pos_m"][0]), 2), -round(s["pos_m"][2], 2), s["order"]))):
            s["name"] = "%s %d" % (word, i + 1)


def into_sheet(sheet, ac, stores, dates, icons, fam):
    """Adds the overlay's rows and option specs to a finished sheet -> report {rows, families, problems}."""
    ov = find(ac["name"])
    rep = {"rows": [], "families": [], "problems": []}
    if ov is None or not active(ac):
        return rep
    year = int(ov.get("year") or 0)
    for s in ac["overlay"]["stations"]:
        if s["helper"] or _station_of(sheet, "%d.%d" % (s["system"], s["index"]))[0] is not None:
            continue
        sheet["stations"].append(_row(ac, s))
        rep["rows"].append("W%dS%d" % (s["system"], s["index"]))
    sheet_fams = {f["id"]: f for f in sheet["families"]}
    made = set()                                  # (station id, family) the overlay created: later specs add counts to it
    for spec in ov.get("options", []):
        for key in spec["stations"]:
            st, k, j = _station_of(sheet, key)
            if st is None:
                rep["problems"].append("%s: no sheet row has game station %s" % (spec["id"], key))
                continue
            vers = _versions(spec, sheet, key)
            stores_ok = [v["store"] for v in vers if stores.get(v["store"])]
            for v in vers:
                if not stores.get(v["store"]):
                    rep["problems"].append("%s: store %s is not in the scan (left out)" % (spec["id"], v["store"]))
            if not stores_ok:
                continue
            fid = spec["family"]
            counts = _counts(spec, k, j, stores_ok, ac, stores, rep["problems"])
            if not counts:
                continue
            vy = [{"store": v["store"], "year": max(int(v.get("year") or 0), year)} for v in vers if v["store"] in stores_ok and int(v.get("year") or 0) > year]
            f = next((x for x in st["families"] if x["family"] == fid), None)
            created = f is None
            if f is None:
                default = spec.get("default") if spec.get("default") in stores_ok else stores_ok[-1]
                f = {"family": fid, "name": "", "type": (stores.get(default) or {}).get("type", ""), "stepper": bool(spec.get("stepper", False)),
                     "default": default, "versions": stores_ok, "options": [], "cap": 0, "counts": []}
                st["families"].append(f)
            else:
                f["versions"] = f["versions"] + [x for x in stores_ok if x not in f["versions"]]
            have = {c["count"] for c in f["counts"]}
            f["counts"] += [c for c in counts if c["count"] not in have]
            f["counts"].sort(key=lambda c: c["count"])
            f["cap"] = max([f["cap"]] + [c["count"] for c in f["counts"]])
            if created:
                made.add((st["id"], fid))
            if created and int(spec.get("from_year", year) or 0) > 0:     # never on a stock family: it would date the stock options too
                f["from_year"] = int(spec.get("from_year", year))
            elif not created and (st["id"], fid) not in made:
                rep["problems"].append("%s: family %s already on %s - counts added without a station year" % (spec["id"], fid, st["id"]))
            if vy:                                       # beside the years the reference research gave other versions (refdata)
                f["version_years"] = [x for x in f.get("version_years", []) if all(x["store"] != y_["store"] for y_ in vy)] + vy
            f["overlay"] = spec["id"]
            st["capacity"] = max(st["capacity"], f["cap"])
            rep["families"].append({"station": st["id"], "family": fid, "spec": spec["id"], "counts": sorted(c["count"] for c in counts)})
            sf = sheet_fams.get(fid)
            if sf is None:
                ff = fam["families"].get(fid, {}) if fam else {}
                sf = {"id": fid, "designation": ff.get("designation", fid), "type": ff.get("type", f["type"]), "tables": ff.get("tables", [])[:12], "versions": []}
                sheet["families"].append(sf)
                sheet_fams[fid] = sf
            for n in stores_ok:
                if not any(v["store"] == n for v in sf["versions"]):
                    sf["versions"].append(_version_record(fam, n, stores, dates, icons))
            sf["versions"].sort(key=lambda v: (v["year"], v["label"], v["store"]))
            label = next((v["label"] for v in sf["versions"] if v["store"] == f["default"]), f["default"].upper())
            f["name"] = f["name"] or label
    sheet["families"].sort(key=lambda f: f["id"])
    renumber(sheet)
    stock_rows = {"W%dS%d" % (s["system"], s["index"]) for s in ac["overlay"]["stations"]}
    sheet["added_stations"] = {"overlay_hash": ov["hash"], "year": year, "status": ov.get("status", ""),
                               "stations": [r for r in rep["rows"]],
                               "families": [dict(station=st_, family=f_) for st_, f_ in dict.fromkeys((x["station"], x["family"]) for x in rep["families"] if x["station"] not in rep["rows"])]}
    return rep


def install_copy(ac, out_dir=None):
    """build/overlays/<aircraft>.json: the overlay as the plugin reads it (with the generator's hash)."""
    ov = find(ac["name"])
    if ov is None or not active(ac):
        return None
    out_dir = out_dir or os.path.join(config.BUILD, "overlays")
    os.makedirs(out_dir, exist_ok=True)
    data = {k: v for k, v in ov.items() if k != "problems"}
    data["stations"] = ["W%sS%s" % tuple(k.split(".")) for k in sorted(ov.get("rows", {}), key=lambda k: tuple(int(x) for x in k.split(".")))]
    p = os.path.join(out_dir, ac["name"] + ".json")
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    os.replace(tmp, p)
    return p
