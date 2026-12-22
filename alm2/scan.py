"""scan: every aircraft ini as the game resolves it -> build/scan/*.json.

Reads only what the loaders read (ObjectBaseLoader, WeaponSystemHardpoint,
Utils.BuildLoadouts / ResolveDateBasedAmmo); see FORMAT.md section "How stock
data is read".
"""
import json
import os
import re

from . import config, ini as I

# keys of a hardpoint loadout section that act on the whole aircraft, not on one station
LOADOUT_EXTRA_KEYS = ("enablesensorsystems", "associatedsensorsreplace", "airoleoverride", "fuel",
                      "additionalmass", "lockwingsweep", "cooldowntime", "readyuptime", "transportcapacity",
                      "salvofireamount")
_WS = re.compile(r"^weaponsystem(\d+)(.*)$")
_STATION = re.compile(r"^station(\d+)$")
_SENSOR = re.compile(r"^sensorsystem(\d+)_(.+)$")


def split_list(v):
    """Comma list, entries not trimmed by the game; we trim and keep the raw flag elsewhere."""
    return [x for x in (p.strip() for p in (v or "").split(",")) if x]


def datebased(ini):
    """[WeaponSystems] DateBased_<Name>=year,ammo|year,ammo -> {lower name: [(year, ammo or None)]}."""
    out = {}
    for k, v in ini.items("WeaponSystems"):
        if not k.startswith("DateBased_"):          # the game's prefix test is case-sensitive
            continue
        alts = []
        for part in v.split("|"):
            p = [x.strip() for x in part.split(",")]
            if len(p) < 2:
                continue
            y = I.to_int(p[0], None)
            if y is None:
                continue
            ammo = p[1]
            alts.append((y, None if ammo.lower() == "none" or not ammo else ammo))
        alts.sort(key=lambda a: a[0])
        out[k.lower()] = {"name": k, "alternatives": alts}
    return out


def scan_sensors(ini):
    """3.7.19: the sensor systems of an aircraft file and what they are mounted on -> [{index, type, system_name, mount, nations}],
    one record per [SensorSystem<i>] section, i = 1..NumberOfSensorSystems (ObjectBaseLoader.loadSensorSystems).  `mount` is the
    Mount= value as written (a sub-model name, or "Dummy"); a loadout drops sensors by number with [WeaponSystems]
    <Loadout>_SensorsToRemove.  The game reads [SensorSystem<i>_<Nation>] instead for a unit of that nation: `nations` lists such
    sections ([{nation, system_name, mount}]), [] when there is none.  Read by alm2/partstores.py (a sensor on an optional
    sub-model that sits at a hardpoint station is a store)."""
    out = []
    if not ini.has("SensorSystems"):
        return out
    n = ini.get_int("SensorSystems", "NumberOfSensorSystems", 1)
    variants = {}
    for lk in ini.s:
        m = _SENSOR.match(lk)
        if m:
            name = ini.names[lk]
            variants.setdefault(int(m.group(1)), []).append({"nation": name[len("SensorSystem%s_" % m.group(1)):],
                                                             "system_name": ini.get(name, "SystemName", ""), "mount": ini.get(name, "Mount", "")})
    for i in range(1, n + 1):
        sec = "SensorSystem%d" % i
        if not ini.has(sec):
            continue
        out.append({"index": i, "type": ini.get(sec, "Type", ""), "system_name": ini.get(sec, "SystemName", ""),
                    "mount": ini.get(sec, "Mount", ""), "nations": sorted(variants.get(i, []), key=lambda v: v["nation"].lower())})
    return out


def loadout_names(ini):
    """Default, then AvailableLoadouts (of [WeaponSystems], else [Cargo]), then Ferry / Empty when a section exists."""
    src = ini.get("WeaponSystems", "AvailableLoadouts", None)
    if src is None:
        src = ini.get("Cargo", "AvailableLoadouts", "")
    names = ["Default"]
    for n in (x.strip() for x in src.split(",")):
        if n and n not in names and n.lower() not in ("random",):
            names.append(n)
    return names


def scan_aircraft(layers, name):
    """One aircraft -> dict (json-ready).  `name` is the ini base name, lower case."""
    ini = layers.open("aircraft/%s.ini" % name)
    if ini is None:
        return None
    rec = {"name": name, "file": ini.rel, "layer": ini.layer.ident(), "layer_title": ini.layer.title,
           "modified_by": [list(m) for m in ini.modified_by], "issues": []}
    # TASK_367: an ALM station overlay is checked against the aircraft's own file (the weapon-system records stay stock)
    from . import overlays
    ovr = overlays.scan_record(name, ini)
    if ovr is not None:
        rec["overlay"] = ovr
    issues = rec["issues"]
    rec["unit_type"] = ini.get("General", "UnitType", "")
    rec["ground_pivot"] = I.to_vec3(ini.get("General", "GroundPivot", None))
    rec["grounded_pitch"] = ini.get_float("General", "GroundedPitchAngle", 0.0)
    # AircraftLoader reads [Performance] EmptyMass / MaxFuel, HelicopterLoader [Physics] EmptyMass / MaxFuel
    msec = "Physics" if rec["unit_type"].lower() == "helicopter" else "Performance"
    if not ini.has(msec, "EmptyMass") and ini.has("Physics" if msec == "Performance" else "Performance", "EmptyMass"):
        msec = "Physics" if msec == "Performance" else "Performance"
    rec["mass"] = {"section": msec,
                   "empty_given": ini.has(msec, "EmptyMass"), "empty_kg": ini.get_float(msec, "EmptyMass", 0.0),
                   "fuel_given": ini.has(msec, "MaxFuel"), "max_fuel_kg": ini.get_float(msec, "MaxFuel", 0.0)}

    # ---- model ------------------------------------------------------------
    M = "Models"
    rec["model"] = {k: ini.get(M, k, "") for k in ("ResourcesFolder", "ResourcesRoot", "ResourcesMesh")}
    rec["model"]["mesh_position"] = I.to_vec3(ini.get(M, "ResourcesMeshPosition", None)) or (0.0, 0.0, 0.0)
    rec["model"]["mesh_rotation"] = I.to_vec3(ini.get(M, "ResourcesMeshRotation", None)) or (0.0, 0.0, 0.0)
    subs = []
    if ini.has("Submodels"):
        sub_names = [v for _, v in ini.items("Submodels") if v]      # GetAllValuesOfSection
    else:
        n = ini.get_int(M, "NumberOfSubModels", 0)
        sub_names = [ini.get(M, "SubModel%d" % i, "") for i in range(1, n + 1)]
        sub_names = [s for s in sub_names if s]
    for sn in sub_names:
        if not ini.has(sn):
            continue
        subs.append({
            "name": sn, "mesh": ini.get(sn, "Mesh", ""),
            "mesh_folder": ini.get(sn, "ResourcesMeshFolder", ""), "root_mesh": ini.get(sn, "RootMesh", ""),
            "position": ini.get_vec3(sn, "Position"), "rotation": ini.get_vec3(sn, "Rotation"),
            "scale": ini.get_vec3(sn, "Scale", (1.0, 1.0, 1.0)), "scale_given": ini.has(sn, "Scale"), "parent": ini.get(sn, "Parent", ""),
            "visible": ini.get_bool(sn, "IsVisible", True)})
    rec["submodels"] = subs
    sub_lookup = {s["name"]: s for s in subs}          # the game's dictionary is case-sensitive on names

    # ---- weapon systems -----------------------------------------------------
    nws = ini.get_int("WeaponSystems", "NumberOfWeaponSystems", 0)
    systems = []
    bad_pos = []
    for k in range(1, nws + 1):
        sec = "WeaponSystem%d" % k
        if not ini.has(sec):
            continue
        typ = ini.get(sec, "Type", "")
        ws = {"index": k, "type": typ, "system_name": ini.get(sec, "SystemName", ""),
              "hardpoint": typ.lower() == "hardpoint"}
        if ws["hardpoint"]:
            n = ini.get_int(sec, "NumberOfStations", 1)
            open_anim = ini.get(sec, "OpenSystemAnimation", "")
            hide_key = ini.get(sec, "HideWeaponsInsideSystem", "")
            sys_car = ini.get(sec, "Carriage", "")
            ws.update(number_of_stations=n, open_animation=open_anim, hide_weapons_key=hide_key, carriage=sys_car)
            stations = []
            for j in range(1, n + 1):
                key = "Station%d" % j
                st = {"index": j, "defined": ini.has(sec, key),
                      "position": ini.get_vec3(sec, key), "rotation": ini.get_vec3(sec, key + "Rotation"),
                      "parent": ini.get(sec, key + "Parent", ""), "comment": ini.comment(sec, key),
                      "carriage_key": ini.get(sec, key + "Carriage", "")}
                if st["defined"] and not I.game_vec3_ok(ini.get(sec, key, None)):
                    # TASK_350: the game cannot read this position (it then uses 0,0,0); kept at aircraft level so that the
                    # cached step signatures (which hash the weapon-system records) stay valid
                    bad_pos.append({"system": k, "station": j, "text": ini.get(sec, key, "")})
                car = st["carriage_key"] or sys_car
                if not car:
                    car = "Internal" if (open_anim or hide_key) else "External"
                st["carriage"] = car
                st["parent_found"] = bool(st["parent"]) and st["parent"] in sub_lookup
                stations.append(st)
            ws["stations"] = stations
            groups = {}
            for key, val in ini.items(sec):
                lk = key.lower()
                if lk.endswith("positions") and len(lk) > 9:
                    g = key[:-9]
                    groups[g] = {"name": g, "positions": ini.get_vec3_list(sec, key),
                                 "rotations": ini.get_vec3_list(sec, g + "Rotations"),
                                 "offset": I.to_vec3(ini.get(sec, g + "Offset", None)),
                                 "raw_positions": val, "raw_rotations": ini.get(sec, g + "Rotations", ""),
                                 "raw_offset": ini.get(sec, g + "Offset", "")}
            ws["groups"] = [groups[g] for g in sorted(groups)]
        systems.append(ws)
    rec["weapon_systems"] = systems
    rec["unparsed_stations"] = bad_pos
    rec["sensors"] = scan_sensors(ini)                # 3.7.19 (part stores): kept at aircraft level, no step signature reads it
    hp = {w["index"]: w for w in systems if w["hardpoint"]}

    # ---- loadouts -----------------------------------------------------------
    db = datebased(ini)
    rec["datebased"] = [{"name": v["name"], "alternatives": [[y, a] for y, a in v["alternatives"]]}
                        for _, v in sorted(db.items())]
    names = loadout_names(ini)
    # every loadout-suffixed weapon system section in the file
    suffixes = {}
    for lk, d in ini.s.items():
        m = _WS.match(lk)
        if m and m.group(2):
            suffixes.setdefault(m.group(2), []).append(int(m.group(1)))
    low_names = {n.lower(): n for n in names}
    for extra in ("Ferry", "Empty"):
        if extra.lower() in suffixes and extra.lower() not in low_names:
            names.append(extra)
            low_names[extra.lower()] = extra
    variants = []                                    # (loadout, nation or "")
    for n in names:
        variants.append((n, ""))
    for suf in sorted(suffixes):
        if suf in low_names:
            continue
        base = None
        for ln in sorted(low_names, key=len, reverse=True):
            if suf.startswith(ln + "_") and len(suf) > len(ln) + 1:
                base = ln
                break
        if base:
            nation = ini.names["weaponsystem%d%s" % (suffixes[suf][0], suf)][-(len(suf) - len(base) - 1):]
            variants.append((low_names[base], nation))
        else:
            issues.append({"kind": "orphan_loadout_section", "detail": "sections '*%s' belong to no offered loadout"
                           % ini.names["weaponsystem%d%s" % (suffixes[suf][0], suf)][len("weaponsystem%d" % suffixes[suf][0]):]})
    all_hide = set()
    loadouts = []
    for lname, nation in variants:
        lo = {"name": lname, "nation": nation, "date": ini.get_int("WeaponSystems", "LoadoutDate_" + lname, 0),
              "hide": [], "sensors_to_remove": ini.get("WeaponSystems", lname + "_SensorsToRemove", ""),
              "systems": [], "other_sections": [], "extras": []}
        hide = split_list(ini.get("WeaponSystems", lname + "_SubModelsToHide", ""))
        any_section = False
        for w in systems:
            k = w["index"]
            sec = "WeaponSystem%d%s" % (k, lname)
            if nation and w["hardpoint"] and ini.has(sec + "_" + nation):
                sec = sec + "_" + nation
            elif nation and w["hardpoint"]:
                pass                                   # this system has no nation section: plain loadout applies
            if not ini.has(sec):
                if lname == "Empty" and w["hardpoint"]:
                    hide += split_list(ini.get("WeaponSystem%d" % k, "SubModelsToHide", ""))
                continue
            any_section = True
            if not w["hardpoint"]:
                lo["other_sections"].append({"system": k, "section": ini.names[sec.lower()],
                                             "replaces": ini.has(sec, "SystemName"),
                                             "keys": [[a, b] for a, b in ini.items(sec)]})
                hide += split_list(ini.get(sec, "SubModelsToHide", ""))
                continue
            hide += split_list(ini.get(sec, "SubModelsToHide", ""))
            entry = {"system": k, "section": ini.names[sec.lower()], "stations": []}
            for key, val in ini.items(sec):
                lk = key.lower()
                if lk in LOADOUT_EXTRA_KEYS or lk.startswith("supplysystem_"):
                    lo["extras"].append({"system": k, "key": key, "value": val})
            aborted = False
            for st in w["stations"]:
                j = st["index"]
                raw = ini.get(sec, "Station%d" % j, "")
                parts = raw.split("|")
                ref = parts[0]
                if not ref:
                    continue
                group = parts[1] if len(parts) > 1 else ""
                if aborted:
                    issues.append({"kind": "station_not_loaded", "loadout": lname, "system": k, "station": j,
                                   "detail": "an earlier station of this system names a missing ammunition file; "
                                             "the game stops loading the system there"})
                    continue
                if ref.lower() == "none":
                    continue
                if ref.startswith("DateBased_"):
                    d = db.get(ref.lower())
                    if d is None:
                        issues.append({"kind": "datebased_undefined", "loadout": lname, "system": k, "station": j,
                                       "detail": ref})
                        aborted = True
                        continue
                    alts = [[y, a] for y, a in d["alternatives"]]
                else:
                    alts = [[0, ref]]
                entry["stations"].append({"station": j, "raw": raw, "ref": ref, "group": group,
                                          "alternatives": alts})
            lo["systems"].append(entry)
        for k_extra in sorted(k for k in suffixes.get(lname.lower(), []) if k > nws):
            issues.append({"kind": "loadout_section_beyond_systems", "loadout": lname, "system": k_extra,
                           "detail": "NumberOfWeaponSystems=%d" % nws})
        lo["hide"] = sorted(set(hide), key=str.lower)
        lo["has_sections"] = any_section
        all_hide.update(lo["hide"])
        loadouts.append(lo)
    rec["loadouts"] = loadouts
    rec["optional_parts"] = sorted(all_hide, key=str.lower)
    for p in rec["optional_parts"]:
        if p not in sub_lookup:
            issues.append({"kind": "hidden_part_not_a_submodel", "detail": p})
    return rec


_BASE_COPIES = {}


def base_copies(path=None):
    """Stores the [BaseCopy] section of ALM's names file lists (config.STORE_NAMES, shipped as ui/store_names_alm.ini): the
    plugin loads the base game's own file of these while a mod's copy wins (Game/BaseCopies.cs), so scan_store reads their
    records from the base layer (FORMAT.md 10d). Lines 'store = base ; why'; other values are left out as the plugin does."""
    path = path or config.STORE_NAMES
    try:
        stamp = os.stat(path).st_mtime_ns
    except OSError:
        return set()
    hit = _BASE_COPIES.get(path)
    if hit and hit[0] == stamp:
        return hit[1]
    out, section = set(), ""
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            t = line.strip()
            if not t or t.startswith((";", "#")):
                continue
            if t.startswith("[") and t.endswith("]"):
                section = t[1:-1].strip().lower()
                continue
            if section != "basecopy" or "=" not in t:
                continue
            key, value = t.split("=", 1)
            key, value = key.strip().lower(), value.split(";", 1)[0].strip().lower()
            if value == "base" and key and not any(c in key for c in " \t|/"):
                out.add(key)
    _BASE_COPIES[path] = (stamp, out)
    return out


_TYPES = {}


def type_overrides(path=None):
    """{store: type} ALM uses instead of the ammunition file's [General] Type (alm2/data/store_types.json, FORMAT.md 3m): 2026-12-12
    Brikan on the PLAAF pack's LS-6 ("These are bombs, guided glide bombs.") - a bomb gets the count stepper and a container of them
    is a bomb rack (counts.unit_of). scan_store keeps the file's own type as `game_type`."""
    path = path or config.STORE_TYPES
    try:
        stamp = os.stat(path).st_mtime_ns
    except OSError:
        return {}
    hit = _TYPES.get(path)
    if hit and hit[0] == stamp:
        return hit[1]
    with open(path, encoding="utf-8") as fh:
        out = {k.strip().lower(): str(v).strip().lower() for k, v in json.load(fh).items() if not k.startswith("_")}
    _TYPES[path] = (stamp, out)
    return out


def scan_store(layers, name, base_layer_cache=None):
    """One ammunition file -> dict, or None when no layer has it. A [BaseCopy] store (FORMAT.md 10d) is read from the base
    layer when the base game has it: `base_copy` = the layer whose file the game would use instead."""
    rel = "ammunition/%s.ini" % name
    won = None
    if name.lower() in base_copies() and layers.find(rel, only="base")[0]:
        won = layers.find(rel)[1]
    a = layers.open(rel, only="base" if won is not None and won.ident() != "base" else None)
    if a is None:
        return None
    G = "General"
    typ = a.get(G, "Type", "")
    rec = {"name": name.lower(), "layer": a.layer.ident(), "type": typ.lower(),
           "modified_by": [list(m) for m in a.modified_by],
           "mass_raw": a.get(G, "Mass", ""), "fuel_raw": a.get(G, "Fuel", ""),
           "ioc": a.get_int(G, "IOCDate", 0), "foc": a.get_int(G, "FOCDate", 0),
           "service_entry": a.get_int(G, "ServiceEntryDate", 0),
           "target_type": a.get(G, "TargetType", "").lower(),
           "target_type2": a.get(G, "SecondaryTargetType", "").lower(),
           "guidance": a.get_int("Guidance", "GuidanceType", 0),
           "rear_aspect_only": (a.get_bool("Guidance", "IsRearAspectOnly", False)
                                if a.has("Guidance", "IsRearAspectOnly") else None),
           "warhead": a.get_int("WarheadData", "WarheadType", 0) if a.has("WarheadData", "WarheadType") else None,
           "has_submunition": a.has("Submunition"),
           "parachute": bool(a.get("Physics", "ParachuteVelocities", "") or a.get("Physics", "ParachuteDeployDelay", "")),
           "on_hit_spawn": bool(a.get(G, "OnHitWaterSpawn", "") or a.get(G, "OnHitGroundSpawn", "")),
           "always_display": a.get_bool(G, "AlwaysDisplayWhenSpawned", False),
           "has_models": a.has("Models")}
    if a.layer.ident() == "base" and won is not None and won.ident() != "base":
        rec["base_copy"] = won.ident()
    ov = type_overrides().get(rec["name"])
    if ov and ov != rec["type"]:                       # FORMAT.md 3m: ALM's type; the file's own stays as game_type
        rec["game_type"], rec["type"] = rec["type"], ov
    if rec["type"] == "sonobuoy":       # 2.0.4: a buoy's gameplay fields tell a nation's straight copy from its own version
        O = "OnBoardSystems"
        rec["buoy"] = {"sonar": a.get(O, "Sonar", "").strip(), "sonar_depth": a.get(O, "SonarDepth", "").strip(),
                       "transmitter_range": a.get(O, "TransmitterRange", "").strip(), "lifetime": a.get(G, "LifeTime", "").strip()}
    is_container = rec["type"] == "container"
    if is_container:                       # read as int by the game: a decimal value counts as 0
        rec["mass"] = float(I.to_int(rec["mass_raw"], 0))
        rec["fuel"] = float(I.to_int(rec["fuel_raw"], 0))
    else:
        rec["mass"] = I.to_float(rec["mass_raw"], 0.0)
        rec["fuel"] = I.to_float(rec["fuel_raw"], 0.0)
    M = "Models"
    rec["model"] = {k: a.get(M, k, "") for k in ("ResourcesFolder", "ResourcesRoot", "ResourcesMesh",
                                                  "ResourcesMeshForLaunch", "AssetBundleMesh")}
    rec["model"]["position"] = I.to_vec3(a.get(M, "ResourcesMeshPosition", None)) or (0.0, 0.0, 0.0)
    rec["model"]["rotation"] = I.to_vec3(a.get(M, "ResourcesMeshRotation", None)) or (0.0, 0.0, 0.0)
    rec["model"]["scale"] = I.to_vec3(a.get(M, "ResourcesMeshScale", None)) or (1.0, 1.0, 1.0)
    rec["model"]["launch_scale"] = I.to_vec3(a.get(M, "ResourcesMeshForLaunchScale", None)) or (1.0, 1.0, 1.0)
    rec["model"]["scale_given"] = a.has(M, "ResourcesMeshScale")
    rec["model"]["launch_scale_given"] = a.has(M, "ResourcesMeshForLaunchScale")
    rec["round"] = ""
    rec["attachments"] = []
    rec["container_sensors"] = []
    rec["container_weapons"] = []
    rec["supply"] = a.has("SupplySystem")
    if is_container:
        if a.has("Ammunition"):
            rec["round"] = a.get("Ammunition", "Ammunition", "").lower()
            n = a.get_int("Ammunition", "NumberOfAttachments", 0)
            for i in range(1, n + 1):
                rec["attachments"].append({"position": a.get_vec3("Ammunition", "AttachmentPosition%d" % i),
                                           "rotation": a.get_vec3("Ammunition", "AttachmentRotation%d" % i)})
        for i in range(1, a.get_int("SensorSystems", "NumberOfSensorSystems", 0) + 1):
            rec["container_sensors"].append(a.get("SensorSystem%d" % i, "Type", "").lower())
        for i in range(1, a.get_int("WeaponSystems", "NumberOfWeaponSystems", 0) + 1):
            rec["container_weapons"].append(a.get("WeaponSystem%d" % i, "Type", "").lower())
    return rec


def aircraft_names(layers):
    out = []
    for low in sorted(layers.list_dir("aircraft")):
        base = low[len("aircraft/"):-4]
        if base.endswith(("_squadrons", "_variants")):
            continue
        out.append(base)
    return out


RACK_MESHES = ("usn_ter", "usn_mer")


def repository_store_names(layers):
    """2.0.4: lowercased names of every ammunition file of the enabled repository layers (config.REPOSITORY_LAYERS), in
    file-name order. Each is then read through the layers as usual (a higher layer that ships the same file wins)."""
    out = []
    for lay in layers.layers:
        if lay.ident() not in config.REPOSITORY_LAYERS:
            continue
        d = os.path.join(lay.path, "ammunition")
        if os.path.isdir(d):
            out += sorted(os.path.splitext(f)[0].lower() for f in os.listdir(d) if f.lower().endswith(".ini"))
    return out


def base_rack_names():
    """Base-game ammunition files whose model is the TER or MER rack mesh and that carry rounds."""
    folder = os.path.join(config.SA, "original", "ammunition")
    out = []
    if not os.path.isdir(folder):
        return out
    for fn in sorted(os.listdir(folder)):
        if not fn.lower().endswith(".ini"):
            continue
        try:
            with open(os.path.join(folder, fn), encoding="utf-8", errors="replace") as fh:
                text = fh.read().lower()
        except OSError:
            continue
        if "[ammunition]" in text and "numberofattachments" in text and \
                any("resourcesmesh=%s" % m in text.replace(" ", "") for m in RACK_MESHES):
            out.append(fn[:-4].lower())
    return out


def run(layers, only=None, verbose=True):
    """-> (aircraft records, store records, layer table); also written to build/scan/."""
    names = aircraft_names(layers)
    if only:
        names = [n for n in names if n in only]
    aircraft, stores = [], {}

    def need(store):
        low = store.lower()
        if low in stores:
            return
        s = scan_store(layers, low)
        stores[low] = s
        if s and s["round"]:
            need(s["round"])

    for n in names:
        rec = scan_aircraft(layers, n)
        if rec is None:
            continue
        for lo in rec["loadouts"]:
            for e in lo["systems"]:
                for st in e["stations"]:
                    for _, a in st["alternatives"]:
                        if a:
                            need(a)
        # every store of every DateBased_ table, also tables no loadout uses (weapon families, FORMAT.md 3b)
        for d in rec["datebased"]:
            for _, a in d["alternatives"]:
                if a and a.lower() != "none":
                    need(a)
        aircraft.append(rec)
    # base-game rack containers (mesh usn_ter / usn_mer with [Ammunition] attachments): the TER / MER layouts
    # that derived counts may use (FORMAT.md 3c)
    for low in base_rack_names():
        need(low)
    # 2.0.4: every ammunition file of the weapon repository (Euromod - Main Pack), also those no aircraft names
    for low in repository_store_names(layers):
        need(low)
    # TASK_354: store files a mod names but no layer ships -> a substitute from the base game / Euromod - Main Pack
    from . import substitute
    os.makedirs(os.path.join(config.BUILD, "scan"), exist_ok=True)
    substitute.run(layers, aircraft, stores, scan_store, verbose=verbose)
    table = [{"priority": i, "id": l.ident(), "name": l.name, "title": l.title, "kind": l.kind,
              "path": l.path} for i, l in enumerate(layers.layers)]
    out = os.path.join(config.BUILD, "scan")
    os.makedirs(out, exist_ok=True)
    dump(os.path.join(out, "aircraft.json"), aircraft)
    dump(os.path.join(out, "stores.json"), {k: stores[k] for k in sorted(stores)})
    dump(os.path.join(out, "layers.json"), {"layers": table, "skipped": [list(s) for s in layers.skipped]})
    if verbose:
        hp = sum(1 for a in aircraft if any(w["hardpoint"] for w in a["weapon_systems"]))
        print("scan: %d layers, %d aircraft (%d with hardpoint systems), %d stores referenced (%d missing)"
              % (len(layers.layers), len(aircraft), hp, len(stores), sum(1 for s in stores.values() if s is None)))
    return aircraft, stores, table


def add_sensors(layers, aircraft, verbose=True):
    """3.7.19: gives an EXISTING scan (build/scan/aircraft.json made before the `sensors` field) that field without a rescan:
    `python3 -m alm2 scan --sensors`.  An aircraft whose file reads today exactly as its scan record (every other field of
    scan_aircraft equal) gets `sensors`; one whose file changed since the scan (a mod update) or is gone is left without the
    field - the part-store rule then does not look at it - and is returned by name.  -> (added, already, changed, missing)"""
    added, already, changed, missing = [], [], [], []
    for ac in aircraft:
        if "sensors" in ac:
            already.append(ac["name"])
            continue
        rec = scan_aircraft(layers, ac["name"])
        if rec is None:
            missing.append(ac["name"])
            continue
        rec = json.loads(json.dumps(rec))             # tuples -> lists, as the record was stored
        sens = rec.pop("sensors")
        if any(rec.get(k) != ac.get(k) for k in set(rec) | set(ac)):
            changed.append(ac["name"])
            continue
        ac["sensors"] = sens
        added.append(ac["name"])
    if verbose:
        print("scan --sensors: %d aircraft got the field, %d had it, %d left out because their file changed since the scan%s, "
              "%d whose file is gone" % (len(added), len(already), len(changed),
                                         (" (%s)" % ", ".join(changed[:12])) if changed else "", len(missing)))
    return added, already, changed, missing


def step_sheet_path(name):
    """TASK_358: the sheet the resumable steps (check, parts, counts, contacts, bays, strips) measure: build/stations/<name>.json,
    except for an aircraft whose finished sheet build changes after merging their results (overrides.json kind `unarmed`): then
    the sheet as build merged into, build/stations_merge/<name>.json, while it belongs to the sheet in build/stations (its
    `final_sha1`).  Otherwise the steps would re-measure the stripped sheet and build would find their results stale."""
    final = os.path.join(config.BUILD, "stations", name + ".json")
    merge = os.path.join(config.BUILD, "stations_merge", name + ".json")
    if os.path.isfile(merge) and os.path.isfile(final):
        import hashlib
        with open(final, "rb") as fh:
            sha = hashlib.sha1(fh.read()).hexdigest()
        with open(merge, encoding="utf-8") as fh:
            if json.load(fh).get("final_sha1") == sha:
                return merge
    return final


def dump(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    os.replace(tmp, path)


_FIXES = {}


def group_fixes(path=None):
    """{aircraft: {group: {positions: {1-based index: xyz}, rotations: [...]}}} - typos of a game file's position groups ALM corrects in
    its own count tables (alm2/data/group_fixes.json, FORMAT.md 3n; 2026-12-12 Brikan on the base game's B-52G M117 points: "Correct
    them")."""
    path = path or config.GROUP_FIXES
    try:
        stamp = os.stat(path).st_mtime_ns
    except OSError:
        return {}
    hit = _FIXES.get(path)
    if hit and hit[0] == stamp:
        return hit[1]
    with open(path, encoding="utf-8") as fh:
        out = {k.lower(): {g.lower(): f for g, f in v.items()} for k, v in json.load(fh).items() if not k.startswith("_")}
    _FIXES[path] = (stamp, out)
    return out


def apply_group_fixes(aircraft, fixes=None):
    """Put the corrected points on the groups `fixes` names (the file's own as game_positions / game_rotations, `fixed` true)."""
    fixes = group_fixes() if fixes is None else fixes
    for rec in aircraft:
        fx = fixes.get(rec["name"].lower())
        if not fx:
            continue
        for ws in rec.get("weapon_systems") or []:
            for g in ws.get("groups") or []:
                f = fx.get(g["name"].lower())
                if not f:
                    continue
                g["game_positions"] = [list(p) for p in g["positions"]]
                g["game_rotations"] = [list(r) for r in g["rotations"]]
                for k, xyz in (f.get("positions") or {}).items():
                    g["positions"][int(k) - 1] = [float(x) for x in xyz]
                if f.get("rotations") is not None:
                    g["rotations"] = [[float(x) for x in r] for r in f["rotations"]]
                g["fixed"] = True
    return aircraft


def load():
    out = os.path.join(config.BUILD, "scan")
    with open(os.path.join(out, "aircraft.json"), encoding="utf-8") as fh:
        aircraft = apply_group_fixes(json.load(fh))      # 2026-12-12 (FORMAT.md 3n): the game file's typos ALM corrects
    with open(os.path.join(out, "stores.json"), encoding="utf-8") as fh:
        stores = json.load(fh)
    from . import almracks                                # TASK_370: ALM's own rack containers (payload), as the installed mod adds them
    for name, rec in almracks.records().items():
        stores.setdefault(name, rec)
    return aircraft, stores
