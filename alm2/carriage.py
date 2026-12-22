"""carriage: how one bomb hangs on a pylon, and the carriage of every count entry (TASK_352, FORMAT.md 3d).

User rule 2026-12-05: one store type per rack; count -> carriage per pylon, chosen automatically: 1 = direct on the pylon's
own rack (or on the standoff adapter while the pylon's rail stations are loaded, where the model has an adapter position), or
one bomb on a TER where the pylon cannot release a single bomb directly; 2-3 = TER (2 = the two shoulders); 4-6 = MER.

single_mode() - who decides count 1 on a sheet station:
  research  research/carriage.json names the pylon (USAF-type F-4 MAU-12: direct + adapter; USN F-4 LAU-17: always a TER,
            at most 3; AV-8B family: direct on the BRU-36A/A parent rack);
  stock     direct when a stock loadout hangs a single bomb directly on the station (a bomb-type store, one store, no
            TER / MER / other rack); otherwise one bomb on the rack stock uses there (TER before MER); stations whose stock
            racks are only `other` racks (BRU-33 twins ...) or none are direct.
adapter_spec() - the USAF F-4 adapter alternative of count 1: the adapter part's one-position group on the pylon (the part
            shows with it, the direct part does not) and the pylon's rail stations (the stations that show the rail part, same
            side, within 1 m sideways).
label()   - carriage of an entry: pylon / TER / MER / rack (other racks) / bay."""
import json
import os

from . import config

BOMB_TYPES = ("bomb", "airdepthcharge")
PATH = os.path.join(config.ROOT, "research", "carriage.json")
RAIL_DX_M = 1.0
_cache = {}


def load(path=None):
    p = path or PATH
    if p not in _cache:
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as fh:
                _cache[p] = json.load(fh).get("rules", [])
        else:
            _cache[p] = []
    return _cache[p]


def rules_for(aircraft, path=None):
    return [r for r in load(path) if aircraft in r.get("aircraft", {})]


def members(st):
    return ["%d.%d" % (m["system"], m["station"]) for m in st.get("members", [])]


def rule_for(aircraft, st, path=None):
    """The research rule that covers this sheet station, or None."""
    if st.get("bay") or st.get("kind") == "buoy":
        return None
    for r in rules_for(aircraft, path):
        pylons = r["aircraft"][aircraft]
        if pylons == "wing":
            if st.get("side") in ("L", "R"):
                return r
        elif set(pylons) & set(members(st)):
            return r
    return None


def _types(st):
    return {f["family"]: f.get("type", "") for f in st.get("families", [])}


def direct_single(o, types):
    """A stock option that hangs ONE bomb-type store directly on the pylon (no TER / MER / other rack)."""
    return o.get("id") != "empty" and o.get("family_count") == 1 and not o.get("rack") and types.get(o.get("family", "")) in BOMB_TYPES


def single_mode(aircraft, st, path=None, exclude=()):
    """How one bomb is carried on this sheet station -> {mode: direct | TER | MER, basis, rule (research id or ""), max_count}.
    exclude: game stations ("k.j") whose options do not count as stock evidence (rack positions merged into the pylon)."""
    r = rule_for(aircraft, st, path)
    if r is not None:
        return {"mode": "TER" if r.get("single") == "TER" else "direct", "basis": "research", "rule": r["id"],
                "max_count": int(r.get("max_count") or 0)}
    types = _types(st)
    # the rack stock uses for BOMBS here (a helicopter's "TERAGM114" missile launcher is no bomb rack)
    opts = [o for o in st["options"][1:] if "%d.%d" % (o.get("system", 0), o.get("station", 0)) not in exclude
            and types.get(o.get("family", "")) in BOMB_TYPES]
    if st.get("bay") or st.get("kind") == "buoy" or any(direct_single(o, types) for o in opts):
        return {"mode": "direct", "basis": "stock:direct", "rule": "", "max_count": 0}
    racks = {o.get("rack", "") for o in opts}
    for rk in ("TER", "MER"):
        if rk in racks:
            return {"mode": rk, "basis": "stock:rack", "rule": "", "max_count": 0}
    return {"mode": "direct", "basis": "stock:none", "rule": "", "max_count": 0}


def adapter_spec(aircraft, sheet, st, path=None):
    """{group, part, when} of the adapter alternative of count 1 on this station, or None (no research adapter, no separate
    adapter position on the model, or no rail station)."""
    r = rule_for(aircraft, st, path)
    if r is None or not r.get("adapter_part"):
        return None
    parts = {p["name"]: p for p in sheet.get("parts", [])}
    ad, direct, rail = parts.get(r["adapter_part"]), parts.get(r.get("direct_part", "")), parts.get(r.get("rail_part", ""))
    if ad is None:
        return None
    direct_groups = {c["group"].lower() for c in (direct["shown_when"] if direct else []) if c["station"] == st["id"]}
    groups = []
    for c in ad["shown_when"]:
        if c["station"] != st["id"] or c["option"] or c.get("rack") or c.get("member") or c["group"] in ("", "*"):
            continue
        g = c["group"]
        if g.lower() in direct_groups or any(k in g.upper() for k in ("TER", "MER")):
            continue
        single = [o for o in st["options"][1:] if o["group"].lower() == g.lower() and o.get("count", 1) == 1 and not o.get("rack")]
        if single:
            groups.append(g)
    if not groups:
        return None
    when = []
    if rail is not None:
        x0 = st["pos_m"][0]
        by_id = {s["id"]: s for s in sheet["stations"]}
        for c in rail["shown_when"]:
            s = by_id.get(c["station"])
            if s is None or s["id"] == st["id"] or s["side"] != st["side"] or abs(s["pos_m"][0] - x0) > RAIL_DX_M:
                continue
            if s["id"] not in when:
                when.append(s["id"])
    if not when:
        return None
    return {"group": groups[0], "part": r["adapter_part"], "when": sorted(when), "rule": r["id"]}


def add_part_conditions(aircraft, stations, parts, path=None):
    """Research `direct_part` (USAF F-4 MAU-12): a single store on the pylon's own rack - an arrangement without a position
    group (the station point) - shows the part: {station, group: ""} in its shown_when.  Added only where no stock option of
    the station has an empty group, so every stock pick evaluates as before.  -> [(station id, part)] added."""
    added = []
    by_name = {p["name"]: p for p in parts}
    for st in stations:
        r = rule_for(aircraft, st, path)
        if r is None or not r.get("direct_part"):
            continue
        part = by_name.get(r["direct_part"])
        if part is None or any(o["group"] == "" for o in st["options"][1:]):
            continue
        c = {"station": st["id"], "option": "", "group": "", "rack": "", "member": ""}
        if c not in part["shown_when"]:
            part["shown_when"].append(c)
            note = "research %s: a single store on the pylon's own rack shows it" % r["id"]
            part["basis"] = (part.get("basis", "") + "; " + note).lstrip("; ")
            added.append((st["id"], part["name"]))
    return added


def label(entry, bay=False):
    """Carriage of a count entry: pylon / TER / MER / rack (another multi-store rack: BRU-33, AASM triple ...) / bay."""
    if bay:
        return "bay"
    rk = entry.get("rack") or ""
    if rk in ("TER", "MER"):
        return rk
    return "rack" if rk else "pylon"


def research_part_conditions(aircraft, stations, parts, path=None, research_path=None):
    """TASK_359 research `adapter_with_aim9` (research/rack_research.json, true or false): on a pylon whose model hangs its TER on
    the Special Weapons Adapter (USAF-type F-4 with a separate adapter position), the TER mounts directly on the pylon's own rack -
    the base-game TER at the station point (counts.py) - and, only where adapter_with_aim9 is true, on the adapter (the model's own
    TER) while the pylon's rails are loaded.  The rack-family
    conditions {station, rack: "TER"} that would show the model's TER and adapter with ANY TER pick are dropped on such a pylon,
    only where every stock option of the station shows exactly the same parts without them (the model's own TER arrangements keep
    their position-group conditions).  -> [(station id, part)] changed."""
    from . import rackrules
    from .parts import cond_holds
    changed = []
    sheet = {"parts": parts, "stations": stations}
    for st in stations:
        rr = rackrules.rule(aircraft, st, stations, research_path)
        if rackrules.adapter_with_aim9(rr) is None or adapter_spec(aircraft, sheet, st, path) is None:
            continue
        for part in parts:
            drop = [c for c in part["shown_when"] if c["station"] == st["id"] and (c.get("rack") or "").upper() == "TER"
                    and not c.get("option") and not c.get("member")]
            if not drop:
                continue
            rest = [c for c in part["shown_when"] if c not in drop]
            same = all(any(cond_holds(c, {st["id"]: o}) for c in part["shown_when"]) == any(cond_holds(c, {st["id"]: o}) for c in rest)
                       for o in st["options"][1:])
            if not same:
                continue
            part["shown_when"] = rest
            note = "research adapter_with_aim9: a TER directly on the pylon's own rack does not show it"
            part["basis"] = (part.get("basis", "") + "; " + note).lstrip("; ")
            changed.append((st["id"], part["name"]))
    return changed
