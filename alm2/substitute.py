"""substitute: store files a mod names but no enabled layer ships (TASK_354 B, FORMAT.md 10b).

When a loadout value names an ammunition file that no layer has (not the mod itself, not the base game, not any other loaded
layer, by exact name), the game stops loading that weapon system there.  ALM's own copy of the stock loadout and the station's
options use a substitute instead, looked up first in the BASE GAME, then in EUROMOD - MAIN PACK (Workshop 3629144864, the weapon
and sensor repository other mods rely on), by designation AND weapon type:

  * designation: the FIRST token of the file name after its nation / mod prefix (launch-form and type marker tokens left out:
    `air`, `ship`, `asroc`, `dc`), as letters + number (a word followed by a number token counts as one): gre_mk_54 -> mk-54, usn_mk54_air -> mk-54, rn_dc_mk11 -> mk-11, br_mk_11 -> mk-11,
    rn_as11 / fr_as11 / wp_as-11 -> as-11, usa_lau-3a -> lau-3; ods_ter_mk82_3 (a TER) has none.  A name without letters +
    number (litening, sonoflash, shehab_pod) has no designation: never substituted;
  * weapon type: torpedo, air depth charge, bomb, aerial rocket, missile split into AAM (`TargetType=Air`) and ASM, rocket pod
    (a container whose rounds are aerial rockets).  Fuel tanks, sensor / ECM pods, sonobuoys and cargo are never substituted.
    The missing file's type is not known (there is no file): it is taken from evidence, never guessed across types -
      - a type marker in the missing name (`dc` -> air depth charge; designation letters AIM -> AAM, AGM -> ASM) restricts the
        candidates and settles the type;
      - with candidates of ONE type: at least one reference must support it (a weapon store of that type in the same loadout
        section, a store of that type on the same game station in another loadout, or the loadout name: Bomb -> bomb / depth
        charge, ASW -> torpedo / depth charge, both -> depth charge, AirToAir -> AAM, AntiShip / CAS / Strike / SEAD -> ASM ...);
      - with candidates of SEVERAL types (gre_mk_54: the base game's usn_mk54_dc is a Mk 54 DEPTH CHARGE, the Main Pack's
        usn_mk54_air a torpedo): every reference votes with the first non-empty of (weapon stores of the same loadout section,
        other loadouts on the same game station, the loadout name), restricted to the candidates' types; all votes must name the
        same single type, otherwise nothing is substituted;
  * air-launched form for aircraft: candidates whose name marks a ship / ASROC form are left out, `_air` forms are preferred;
  * order: the base game's candidates first, then the Main Pack's; inside a pool the closest name wins (same name after the
    prefix, then the same designation + version letters, then fewer extra tokens, then the name).

`python3 -m alm2 substitutes` (also run at the end of `scan`) writes build/scan/substitutes.json and adds the substitutes' store
records to build/scan/stores.json; `build` uses the table (option fields `substituted_from` / `substitute_layer`, note
`ammunition_substituted`).  A DateBased_ table entry that names a missing file is not substituted (the game resolves the key
itself; ALM writes the key)."""
import json
import os
import re

from . import config

BASE = "base"
MAIN_PACK = "workshop:3629144864"
POOLS = (BASE, MAIN_PACK)
POOL_TITLE = {BASE: "base game", MAIN_PACK: "Euromod - Main Pack"}
# Outdated mods (Brikan, 2026-12-12; FORMAT.md 10c): the French Air Force (Workshop 3758943352) and French Helicopter Package
# (Workshop 3567228449) mods are outdated and preferably not used.  A PLAIN loadout value naming one of the stores below - the
# outdated mod installed or not - loads a straight replacement in ALM's options and its copy of the stock loadout: the same
# weapon in the same version, from a Euromod mod first, then from the base game.  Only exact matches are listed; the mods'
# other stores stay.  A store the base game or a Euromod mod ships under the SAME file name (fr_as11, fr_sneb, adf_lau-3a,
# usa_agm-114m_bf ...) needs no entry: the game loads the file of whichever layer wins the load order.
OUTDATED_LAYERS = {"workshop:3758943352": "French Air Force", "workshop:3567228449": "French Helicopter Package"}
OUTDATED_SWAPS = {
    "fr_r550-2": ("fr_r550_magic_2", MAIN_PACK),          # R.550 Magic 2: same model and figures
    "fr_mistral_air": ("fr_mistral", MAIN_PACK),          # Mistral: same figures
    "fr_a244s_mod1": ("mm_a244s_mod1_air", MAIN_PACK),    # A.244/S Mod. 1, air-launched form
    "it_mu_90_air": ("mm_mu_90", MAIN_PACK),              # MU 90 (Italian name of eu_mu_90_air)
    "fr_gbu-12": ("usn_gbu-12", BASE),                    # GBU-12: the French file is a copy of the base game's
    # AS.11 / AS.12: the base game ships fr_as11 / fr_as12 too, but the French Helicopter Package's copies override them
    # (TV homing; its AS.12 weighs 522 kg).  Brikan (2026-12-12): always load Euromod's, wire guided like the base game's.
    "fr_as11": ("gre_as11", MAIN_PACK),
    "fr_as12": ("gre_as12", MAIN_PACK),
}
# 2026-12-13 (Brikan, card review of the 47 outdated-mod stores without a straight match: "lets review them one by one"): close
# replacements he chose, from any current mod. All 47 are carried only by the outdated mods' own aircraft; the other 36 stay those mods'
# stores. A replacement applies only where its mod is installed (outdated_for: the record must exist); in game an option whose store the
# game does not have is not offered (plugin Rules.Installed).
US_NAVAL_AVIATION, ITALIAN_NAVY, SWEDISH_AF, EUROMOD_RAAF = ("workshop:3737267013", "workshop:3505420313", "workshop:3836992660",
                                                             "workshop:3820759806")
OUTDATED_SWAPS.update({
    "fr_super-530d": ("fr_super-530f", BASE),             # Super 530D -> the base game's Super 530F ("Use the base game's 530F")
    "uav_agm-114k": ("usa_agm-114k_hh", US_NAVAL_AVIATION),  # AGM-114K, the copy chosen Dec 8 over the helicopter package's
    "iaf_agm-142_tv": ("raaf_agm-142e", EUROMOD_RAAF),    # Popeye TV -> Euromod RAAF's AGM-142E ("Use Euromod's AGM-142E")
    "fr_am-39_b2": ("fr_am-39_blk2_mod1", MAIN_PACK),     # AM39 Block 2 (taken as Mod 0) -> Euromod's Block 2 Mod 1
    "uav_gbu-12d": ("usn_gbu-12d", ITALIAN_NAVY),         # GBU-12D: the same designation
    "fr_gbu-24": ("usn_gbu-24", US_NAVAL_AVIATION),       # GBU-24: the same designation and mass
    "fr_gbu-49": ("mr_gripen_gbu49", SWEDISH_AF),         # GBU-49 (after a side-by-side: the French files use a GBU-12D mesh, 363 kg)
    "uav_gbu-49": ("mr_gripen_gbu49", SWEDISH_AF),
    "fr_tv-ct_cldp": ("am_cldp", ITALIAN_NAVY),           # CLDP: the same sensors (designator + visual)
    "iaf_litening": ("usn_aaq-28_litening", US_NAVAL_AVIATION),  # Litening: the same sensors, plus seeker glass and drag areas
    "iaf_radio_guide_pod": ("idaf_radio_guide_pod", EUROMOD_RAAF),  # the AGM-142E's guidance pod, identical figures
})
# 2026-12-13 (Brikan, explicit decision for this one weapon; it overrides ALM's older own-nation-copy rule): the AGM-119B Penguin comes
# from the Spanish Navy mod (Workshop 3731208477; 392 kg, IOC 1993, FOC 1994), not from US Naval Aviation (usn_agm-119_air, 380 kg, no
# IOC/FOC in its file).  This is not an outdated-mod swap but it is expressed the same way: shipped with build 2.0.5.  Where the Spanish
# Navy mod is not installed the sheet's substituted_from fallback (plugin Sheet.Substitutes) restores the US Naval Aviation copy.
SPANISH_NAVY = "workshop:3731208477"
OUTDATED_SWAPS["usn_agm-119_air"] = ("spa_agm-119b", SPANISH_NAVY)
POOL_TITLE.update({US_NAVAL_AVIATION: "US Naval Aviation", ITALIAN_NAVY: "Italian Navy mod", SWEDISH_AF: "Swedish Armed Forces",
                   EUROMOD_RAAF: "Euromod - Modern Royal Australian Navy Mod", SPANISH_NAVY: "Spanish Navy mod"})
POOL_TITLE.update({k: v + " (outdated)" for k, v in OUTDATED_LAYERS.items()})
VERSION = 1
NOT_AIR = ("ship", "asroc", "sub", "surface", "ground")
FORM_TOKENS = ("air",) + NOT_AIR
MARKERS = {"dc": "airdepthcharge"}
DESIG_TYPES = {"aim": "missile/aam", "agm": "missile/asm"}     # US designation letters: air-intercept / air-to-ground missile
TYPE_WORDS = {"ASW": {"torpedo", "airdepthcharge"}, "Bomb": {"bomb", "airdepthcharge"}, "Torpedo": {"torpedo"},
              "AirToAir": {"missile/aam"}, "Intercept": {"missile/aam"}, "AntiShip": {"missile/asm"}, "SEAD": {"missile/asm"},
              "CAS": {"missile/asm", "aerialrocket", "rocketpod", "bomb"}, "Strike": {"missile/asm", "bomb", "aerialrocket", "rocketpod"},
              "AntiArmor": {"missile/asm", "aerialrocket", "rocketpod"}, "Rocket": {"aerialrocket", "rocketpod"}}
_LN = re.compile(r"^([a-z]+)-?(\d+)([a-z0-9-]*)$")


def rest(name):
    low = name.lower()
    return low.split("_", 1)[1] if "_" in low else low


def tokens(name):
    return [t for t in re.split(r"_", rest(name)) if t]


def designation(name):
    """(designation, version text) of a store file name, ("", "") when it has none (see the module text)."""
    tk = [t for t in tokens(name) if t not in FORM_TOKENS and t not in MARKERS]
    if not tk:
        return "", ""
    m = _LN.match(tk[0])                    # the FIRST token names the weapon (ods_ter_mk82_3 is a TER, not a Mk 82)
    if m:
        return "%s-%s" % (m.group(1), m.group(2)), m.group(3).strip("-") + "".join(tk[1:])
    if tk[0].isalpha() and len(tk) > 1 and tk[1].isdigit():
        return "%s-%s" % (tk[0], tk[1]), "".join(tk[2:])
    return "", ""


def norm(name):
    return "".join(t for t in tokens(name) if t not in FORM_TOKENS and t not in MARKERS).replace("-", "")


def type_key(rec, stores):
    """Weapon type of a store record for substitution, or None (not substituted: tanks, pods, sonobuoys, cargo ...)."""
    if not rec:
        return None
    t = rec.get("type", "")
    if t == "missile":
        return "missile/aam" if rec.get("target_type", "") in ("aaw", "air") else "missile/asm"
    if t in ("torpedo", "airdepthcharge", "bomb", "aerialrocket"):
        return t
    if t == "container" and rec.get("round"):
        r = stores.get(rec["round"]) if stores is not None else None
        if r and r.get("type") == "aerialrocket":
            return "rocketpod"
    return None


def loadout_hint(name):
    """Weapon types a loadout name speaks for (CamelCase words; several words: their common types), or None."""
    words = re.findall(r"[A-Z][a-z]+|[A-Z]+(?![a-z])", name or "")
    joined = "".join(words)
    sets = []
    for key, types in TYPE_WORDS.items():
        if key in joined:
            sets.append(set(types))
    if not sets:
        return None
    out = set.intersection(*sets)
    return out or set.union(*sets)


def references(aircraft, stores):
    """{missing store: [ref]} for every plain loadout value (not a DateBased_ table) that names a file no layer has.
    ref = {aircraft, layer, loadout, nation, system, station, siblings: [stores of the same loadout section], context: [stores
    of the same game station in other loadouts]}"""
    out = {}
    for ac in aircraft:
        on_station = {}
        for lo in ac["loadouts"]:
            for e in lo["systems"]:
                for st in e["stations"]:
                    for _, a in st["alternatives"]:
                        if a and stores.get(a.lower()):
                            on_station.setdefault((e["system"], st["station"]), set()).add(a.lower())
        for lo in ac["loadouts"]:
            for e in lo["systems"]:
                sib = sorted({a.lower() for st in e["stations"] for _, a in st["alternatives"] if a and stores.get(a.lower())})
                for st in e["stations"]:
                    if st["ref"].startswith("DateBased_"):
                        continue
                    for _, a in st["alternatives"]:
                        if a and stores.get(a.lower()) is None:
                            out.setdefault(a.lower(), []).append({
                                "aircraft": ac["name"], "layer": ac["layer"], "loadout": lo["name"], "nation": lo["nation"],
                                "system": e["system"], "station": st["station"], "siblings": sib,
                                "context": sorted(on_station.get((e["system"], st["station"]), set()))})
    return out


def pool_records(layers, scan_store):
    """{pool: {name: record}} of every ammunition file the base game and the Main Pack ship (records as the game reads them)."""
    out = {}
    for layer in layers.layers:
        ident = layer.ident()
        if ident not in POOLS:
            continue
        recs = {}
        for f in sorted(layer.files):
            if f.startswith("ammunition/") and f.endswith(".ini") and "/" not in f[len("ammunition/"):]:
                n = f[len("ammunition/"):-4]
                r = scan_store(layers, n)
                if r is not None:
                    recs[n] = r
        out[ident] = recs
    return out


def resolve(missing, refs, pools, stores):
    """-> {substitute, layer, type, reason, candidates}; substitute "" = not resolved (reason says why)."""
    d, ver = designation(missing)
    res = {"substitute": "", "layer": "", "type": "", "reason": "", "candidates": []}
    if not d:
        res["reason"] = "no designation in the name (not a weapon name: tanks, pods, sensors are never substituted)"
        return res
    marker = next((MARKERS[t] for t in tokens(missing) if t in MARKERS), None) or DESIG_TYPES.get(d.split("-")[0])
    allst = dict(stores)
    for recs in pools.values():
        for n, r in recs.items():
            allst.setdefault(n, r)
    cands, other = [], []
    for pool in POOLS:
        for n, r in sorted(pools.get(pool, {}).items()):
            if designation(n)[0] != d:
                continue
            tk = type_key(r, allst)
            if tk is None:
                other.append("%s (%s)" % (n, r.get("type", "")))
            if tk is None or any(t in NOT_AIR for t in tokens(n)):
                continue
            if marker and tk != marker:
                continue
            cands.append((pool, n, tk))
    res["candidates"] = ["%s %s (%s)" % (POOL_TITLE[p], n, t) for p, n, t in cands]
    if not cands:
        res["reason"] = ("no %s weapon in the base game or Euromod - Main Pack" % d.upper()) + (
            "; only %s, a type that is never substituted" % ", ".join(other[:3]) if other else "")
        return res
    s0 = sorted({t for _, _, t in cands})

    def keys(names):
        return {type_key(allst.get(n), allst) for n in names} - {None}

    def ref_sets(r):
        sib = keys([n for n in r["siblings"]]) & set(s0)
        ctx = keys(r["context"]) & set(s0)
        hint = (loadout_hint(r["loadout"]) or set()) & set(s0)
        return sib, ctx, hint
    if len(s0) == 1 and marker:
        typ = s0[0]
        why = "the name says %s (%s)" % (typ, "a 'dc' token" if typ == "airdepthcharge" and "dc" in tokens(missing) else "designation " + d.upper())
    elif len(s0) == 1:
        support = [r for r in refs if any(ref_sets(r))]
        if not support:
            res["reason"] = "the only %s candidates are %s; no reference shows that type (loadout, station, loadout name)" % (d.upper(), s0[0])
            return res
        typ = s0[0]
        why = "only type among the candidates, supported by %s %s" % (support[0]["aircraft"], support[0]["loadout"])
    else:
        votes = []
        for r in refs:
            sib, ctx, hint = ref_sets(r)
            v = sib or ctx or hint
            votes.append((r, frozenset(v)))
        kinds = {v for _, v in votes}
        if len(kinds) != 1 or len(next(iter(kinds))) != 1:
            res["reason"] = "candidates of several types (%s) and the references do not agree on one: %s" % (
                ", ".join(s0), "; ".join("%s %s -> %s" % (r["aircraft"], r["loadout"], "/".join(sorted(v)) or "?") for r, v in votes))
            return res
        typ = next(iter(next(iter(kinds))))
        why = "type %s by every reference (%s)" % (typ, "; ".join("%s %s" % (r["aircraft"], r["loadout"]) for r, _ in votes))
    pick = None
    for pool in POOLS:
        mine = [(n, tk) for p, n, tk in cands if p == pool and tk == typ]
        if not mine:
            continue

        def score(x):
            n = x[0]
            return (rest(n) != rest(missing), norm(n) != norm(missing), designation(n)[1] != ver,
                    "air" not in tokens(n), len(tokens(n)), n)
        pick = (pool, sorted(mine, key=score)[0][0])
        break
    res.update(substitute=pick[1], layer=pick[0], type=typ, reason=why)
    return res


def run(layers, aircraft, stores, scan_store, out_dir=None, verbose=True):
    """Resolve every missing plain store reference; add the substitutes' records (and their rounds) to `stores` in place;
    write substitutes.json.  -> the table."""
    refs = references(aircraft, stores)
    pools = pool_records(layers, scan_store) if refs else {}
    table = {}
    for m in sorted(refs):
        r = resolve(m, refs[m], pools, stores)
        r["refs"] = [{"aircraft": x["aircraft"], "layer": x["layer"], "loadout": x["loadout"] + ("@" + x["nation"] if x["nation"] else ""),
                      "station": "%d.%d" % (x["system"], x["station"])} for x in refs[m]]
        table[m] = r
        sub = r["substitute"]
        while sub and stores.get(sub) is None:
            rec = scan_store(layers, sub)
            stores[sub] = rec
            sub = rec["round"] if rec and rec.get("round") else ""
    for sub, _ in OUTDATED_SWAPS.values():                 # outdated mods: the replacements' records (and their rounds)
        while sub and stores.get(sub) is None:
            rec = scan_store(layers, sub)
            stores[sub] = rec
            sub = rec["round"] if rec and rec.get("round") else ""
    out = {"version": VERSION, "pools": [{"id": p, "title": POOL_TITLE[p]} for p in POOLS], "missing": table,
           "outdated": {k: {"substitute": s, "layer": l} for k, (s, l) in sorted(OUTDATED_SWAPS.items())},
           "outdated_layers": OUTDATED_LAYERS}
    path = os.path.join(out_dir or os.path.join(config.BUILD, "scan"), "substitutes.json")
    from .scan import dump
    dump(path, out)
    _CACHE.clear()
    if verbose:
        ok = sum(1 for r in table.values() if r["substitute"])
        print("substitutes: %d missing store files referenced, %d resolved (%s)" % (
            len(table), ok, ", ".join("%s -> %s" % (m, r["substitute"]) for m, r in table.items() if r["substitute"])))
    return out


_CACHE = {}


def table():
    """{missing store: entry} from build/scan/substitutes.json ({} when not written yet)."""
    if "t" not in _CACHE:
        p = os.path.join(config.BUILD, "scan", "substitutes.json")
        t = {}
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as fh:
                t = json.load(fh).get("missing", {})
        _CACHE["t"] = t
    return _CACHE["t"]


def outdated_for(name, stores):
    """The straight replacement ALM loads for a store of an outdated mod ({substitute, layer, outdated_layer}), or None."""
    low = (name or "").lower()
    e = OUTDATED_SWAPS.get(low)
    if not e or stores.get(e[0]) is None:
        return None
    rec = stores.get(low) or {}
    return {"substitute": e[0], "layer": e[1], "outdated_layer": rec.get("layer", "")}


def substitute_for(name, stores):
    """The substitute store of a missing store name (with its record in `stores`), or None."""
    e = table().get((name or "").lower())
    if e and e.get("substitute") and stores.get(e["substitute"]) is not None:
        return e
    return None
