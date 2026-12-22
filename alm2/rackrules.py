"""rackrules: every bomb rack offers its full count, and the research rules for racks per nation and pylon weight limits
(TASK_359, FORMAT.md 3e).

User 2026-12-05: "really this should go for every bomb rack. If there is a specific pylon/hardpoint weight restriction, it would
have to be researched."  Every pylon that can carry a multiple bomb rack offers every bomb it carries at every count the rack
holds (TER 1-3, MER 1-6, another rack its own size), subject to the clash checks of the count tables (counts.py: airframe, gear,
floating, rounds against each other; contacts.py: exact round contacts; clears against other stations) and to the research.

station_racks()  - the multiple bomb racks the airframe has on a pylon: every stock BOMB option (bomb / air depth charge rounds)
                   of the station and of its mirror that uses a rack -> {"TER": 3, "MER": 6, "other": size of the largest other
                   rack's position group / container}; missile and rocket launchers are not bomb racks.  Bay and buoy stations
                   have none.
capacity()       - the most stores a pylon's racks hold (the count tables' cap).

research/rack_research.json (TASK_360 schema D) - optional; absent = stock behavior and the note `rack_research_missing`:
  racks.<rack id>        {name, nation, capacity, max_store_kg?, kind?, families?}: (TASK_361 `families`: the stores families the rack
                         carries, absent = any) kind TER / MER / other from `kind`, else from the id /
                         name (TER, ITER, BRU-42 -> TER; MER, IMER, BRU-41 -> MER; anything else -> other, e.g. BRU-33, MBD3).
  aircraft.<sheet id>.pylons.<sheet station id | k.j game station>
                         {single: direct | rack | adapter, racks: [rack ids], max_kg, max_kg_source, adapter_with_aim9?, notes,
                          draw_as?: {rack id: TER | MER | other}}
                         TASK_361: `draw_as` maps a researched rack to the rack part the game model draws on that pylon (the Mirage 5
                         four-bomb RPK / centerline launcher and the Dagger 'Nafgan' twin are drawn by the model's own TER): the rack
                         then counts as that kind there.  A rack of kind TER / MER holds at most the part's positions (3 / 6).
  rule()      - the pylon entry of a sheet station (its own id, one of its game stations, or else its mirror station's entry);
  allowed()   - None (no restriction: `racks` missing / null) or {kind: {capacity, max_store_kg, by_rack}} of the racks the nation
                         used there ([] = no multiple rack: one store only); by_rack = [[capacity, max_store_kg], ...] per rack;
  kind_cap()  - TASK_361: the most stores of one mass the racks of a kind hold (a rack whose max_store_kg the store exceeds, with
                         the tolerance, does not count: MBD3-U6-68 holds six 250 kg bombs, MBD3-U2T two 500 kg bombs, so a 500 kg
                         bomb gets 2, not 6);
  single()    - count 1: direct (on the pylon's own rack) / TER / MER / other (one store on that rack: the first allowed rack
                the pylon has) / adapter, or None (stock rule);
  max_kg()    - per-pylon limit: count x store mass <= max_kg (stores only; a rack's own mass is not counted).
  store_limit() - TASK_372b: aircraft.<sheet id>.store_limits.<station>: [{family, count, store, status, source, language?, translation?,
                note?}] = the documented most of that family's store on the station (the variant the game's store is); generated counts
                above it are not offered (counts.Solver._store_limit, status `store_limit`); a stock count is never removed.

TASK_363 (user 2026-12-05, "what the nation could muster"): stock loadouts are a baseline; a pylon's `racks` are the racks the operating
nation had (research `inventory`, domestic or imported, any aircraft) that physically fit the pylon (rating with the tolerance, suspension or
an adapter the nation had, the model's geometry checks, the rack's store limits); documented use on that pylon is not required.  The fields
`inventory`, pylon `basis` (documented | inventory) and `fit` are documentation: the rules above read `racks` / `draw_as` / `max_kg` as
before.  counts.Solver: at a count where the station has a stock option on an 'other' rack the research allows, that rack comes first
(the Hornet's BRU-33 twin keeps x2 when the nation's TER / MER are added for the larger counts).
TASK_364: on pylons whose racks come from the nation's inventory (`basis` inventory) a stock option of the family at a count keeps its rack (CF-18
MER x3), else the station's own 'other' rack comes first when it holds the count.  Per pylon `max_kg_status` (user_ai: Mirage / Dagger ratings
from the user's AI answer) and per aircraft `total_external_kg` are documentation."""
import json
import os
import re

from . import config

PATH = os.path.join(config.ROOT, "research", "rack_research.json")
# TASK_370: pylon entries of the single-store sheets where the operating nation's own rack now has an ALM model (inventory rule): merged
# into `aircraft` (an aircraft the main file names keeps its own entry) and `inventory` (racks added per nation)
EXT_PATH = os.path.join(config.ROOT, "research", "rack_inventory_370.json")
BOMB_TYPES = ("bomb", "airdepthcharge")
CAPACITY = {"TER": 3, "MER": 6}
KIND_ORDER = ("TER", "MER", "other")
TOLERANCE = 0.05            # lead 2026-12-05: game store masses run above nominal (2 x Mk 83 = 918 kg on a 907 kg AV-8B pylon passes)
_TER = re.compile(r"(^|[^A-Z])(I?TER|BRU-?42)([^A-Z]|$)")
_MER = re.compile(r"(^|[^A-Z])(I?MER|BRU-?41)([^A-Z]|$)")
_cache = {}


# ------------------------------------------------------------------ the racks a pylon has (stock evidence)
def _unit_type(o, stores):
    """[General] Type of the rounds an option loads (a rack container: its round)."""
    real = [v["store"] for v in o.get("variants", []) if v.get("store")]
    if not real:
        return ""
    s = stores.get(real[-1]) or {}
    if s.get("type") == "container" and s.get("round"):
        return (stores.get(s["round"]) or {}).get("type", "")
    return s.get("type", "")


def _group_size(ac, system, name):
    if not name:
        return 0
    for w in ac.get("weapon_systems", []):
        if w["index"] == system:
            for g in w.get("groups", []):
                if g["name"].lower() == name.lower():
                    return len(g.get("positions") or [])
    return 0


def _option_rack_size(ac, o, stores):
    real = [v["store"] for v in o.get("variants", []) if v.get("store")]
    s = stores.get(real[-1]) or {} if real else {}
    size = len(s.get("attachments") or []) if s.get("type") == "container" and s.get("round") else 0
    return max(size, _group_size(ac, o.get("system", 0), o.get("group", "")), int(o.get("family_count") or 0))


_OWN = {}


def own_racks(path=None):
    """{container: kind} of the loaded racks ALM adopts as racks of their own round only (alm2/data/rack_containers.json, FORMAT.md
    3m): launchers / rocket rails and dedicated bomb racks (BRU-61/A, 4 x GJ). Their round gets a count on them alone."""
    p = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "rack_containers.json")
    try:
        mt = os.path.getmtime(p)
    except OSError:
        return {}
    if _OWN.get(p, (None,))[0] != mt:
        with open(p, encoding="utf-8") as fh:
            _OWN[p] = (mt, {k.lower(): v for k, v in (json.load(fh).get("own_racks") or {}).items()})
    return _OWN[p][1]


def own_rack_option(o):
    """The option loads one of those racks."""
    real = [v["store"] for v in o.get("variants", []) if v.get("store")]
    return bool(real) and real[-1].lower() in own_racks()


def station_racks(ac, st, pair, stores):
    """{kind: capacity} of the multiple bomb racks stock hangs on this pylon or its mirror (see the module doc).  2026-12-12: an
    adopted rack of one round only (own_racks) is no rack for the pylon's other families."""
    out = {}
    if st is None or st.get("bay") or st.get("kind") == "buoy":
        return out
    for s in (st, pair):
        if s is None or s.get("bay") or s.get("kind") == "buoy":
            continue
        for o in s["options"][1:]:
            rk = o.get("rack") or ""
            if not rk or _unit_type(o, stores) not in BOMB_TYPES or own_rack_option(o):
                continue
            cap = CAPACITY.get(rk) or _option_rack_size(ac, o, stores)
            out[rk] = max(out.get(rk, 0), cap, int(o.get("family_count") or 0))
    return out


def capacity(racks):
    return max(racks.values()) if racks else 0


# ------------------------------------------------------------------ research/rack_research.json
def load(path=None):
    """The research file as a dict, or None when it is not there (cached per path and modification time)."""
    p = path or PATH
    try:
        mt = os.path.getmtime(p)
    except OSError:
        return None
    ext = EXT_PATH if path is None and os.path.isfile(EXT_PATH) else None
    key = (p, mt, ext and os.path.getmtime(ext))
    if key not in _cache:
        with open(p, encoding="utf-8") as fh:
            d = json.load(fh)
        if ext:
            with open(ext, encoding="utf-8") as fh:
                x = json.load(fh)
            for a, v in (x.get("aircraft") or {}).items():
                d.setdefault("aircraft", {}).setdefault(a, v)
            for n, v in (x.get("inventory") or {}).items():
                inv = d.setdefault("inventory", {}).setdefault(n, {})
                for rid, rv in v.items():
                    inv.setdefault(rid, rv)
        _cache[key] = d
    return _cache[key]


def aircraft_entry(aircraft, path=None):
    d = load(path)
    if not d:
        return None
    return (d.get("aircraft") or {}).get(aircraft)


def status(aircraft, path=None):
    """'missing' (no research file), 'absent' (no entry for this aircraft), 'excluded' (`_excluded`: the research found no bomb
    rack - MW-1 dispenser positions, helicopter launchers) or 'ok'."""
    d = load(path)
    if d is None:
        return "missing"
    if (d.get("aircraft") or {}).get(aircraft):
        return "ok"
    return "excluded" if aircraft in (d.get("_excluded") or {}) else "absent"


def _members(st):
    return ["%d.%d" % (m["system"], m["station"]) for m in st.get("members", [])]


def rule(aircraft, st, stations=None, path=None):
    """The research pylon entry of a sheet station: by its id, by one of its game stations, else its mirror station's (pair)."""
    if st is None or st.get("bay") or st.get("kind") == "buoy":
        return None
    a = aircraft_entry(aircraft, path)
    if not a:
        return None
    pylons = a.get("pylons") or {}
    for k in [st["id"]] + _members(st):
        if k in pylons and isinstance(pylons[k], dict):
            return pylons[k]
    if stations is not None and st.get("pair"):
        pr = next((s for s in stations if s["id"] == st["pair"]), None)
        if pr is not None:
            for k in [pr["id"]] + _members(pr):
                if k in pylons and isinstance(pylons[k], dict):
                    return pylons[k]
    return None


def rack_kind(rid, rec=None):
    rec = rec or {}
    k = (rec.get("kind") or "").strip()
    if k.upper() in ("TER", "MER"):
        return k.upper()
    if k:
        return "other"
    text = ("%s %s" % (rid, rec.get("name", ""))).upper()
    if _TER.search(text) or "TRIPLE EJECTOR" in text:
        return "TER"
    if _MER.search(text) or "MULTIPLE EJECTOR RACK" in text:
        return "MER"
    return "other"


def research_cap(al, st_racks, rack_positions=False):
    """The most stores the racks research allows on a pylon can hold there: a TER / MER always (the aircraft's own, or the
    base-game rack), another rack only where the airframe has one of that kind (its stock group / container, at most its size)."""
    cap = 0
    for kind, v in (al or {}).items():
        if kind in ("TER", "MER"):
            c = v["capacity"] or CAPACITY[kind]
            if rack_positions and kind == "TER":
                c = min(c, 3)
        else:
            c = min(v["capacity"] or st_racks.get("other", 0), st_racks.get("other", 0))
            from . import almracks                         # TASK_370: an 'other' rack with an ALM model holds its own count
            for rid, row in zip(v.get("racks") or [], v.get("by_rack") or []):
                ac_ = almracks.capacity(rid, row[0])
                if ac_:
                    c = max(c, ac_)
        cap = max(cap, c)
    return cap


def drawn_kind(r, rid, rec=None):
    """TASK_361: the kind of rack part that draws research rack `rid` on this pylon: the pylon entry's `draw_as`, else rack_kind."""
    k = ((r or {}).get("draw_as") or {}).get(rid)
    from . import almracks
    if k and almracks.container_for(rid):                 # TASK_370: the rack's own ALM model replaces the model-part stand-in
        k = None
    if k:
        k = str(k).strip()
        return k.upper() if k.upper() in ("TER", "MER") else "other"
    return rack_kind(rid, rec)


def allowed(r, path=None):
    """None = no restriction; else {kind: {"capacity": n, "max_store_kg": kg or None, "racks": [ids], "by_rack": [[n, kg], ...]}}
    ({} = no multiple rack).  A TER / MER kind holds at most its part's positions (TASK_361)."""
    if r is None or r.get("racks") is None:
        return None
    d = load(path) or {}
    recs = d.get("racks") or {}
    out = {}
    for rid in r.get("racks") or []:
        rec = recs.get(rid) or {}
        kind = drawn_kind(r, rid, rec)
        cap = int(rec.get("capacity") or CAPACITY.get(kind, 0) or 0)
        if kind in CAPACITY:
            cap = min(cap, CAPACITY[kind])                  # TASK_361: a rack drawn as a TER / MER part has its positions only
        msk = rec.get("max_store_kg")
        cur = out.setdefault(kind, {"capacity": 0, "max_store_kg": None, "racks": [], "by_rack": [], "_nolimit": False})
        cur["capacity"] = max(cur["capacity"], cap)
        cur["racks"].append(rid)
        cur["by_rack"].append([cap, None if msk is None else float(msk), list(rec.get("families") or []) or None])
        if msk is None:
            cur["_nolimit"] = True
        else:
            cur["max_store_kg"] = max(cur["max_store_kg"] or 0.0, float(msk))
    for v in out.values():
        if v.pop("_nolimit"):
            v["max_store_kg"] = None                      # one of the nation's racks of that kind has no store limit
    return out


def kind_cap(spec, mass, family=None):
    """TASK_361: the most stores of `mass` kg (of stores family `family`) the racks of one allowed kind hold (0 = none of them takes
    such a store): a rack whose max_store_kg the store exceeds (with the tolerance) or whose `families` list does not name the family
    does not count (the JASDF F-1 FER / DER carry 500 lb bombs only; JM117 and cluster bombs go one per hardpoint)."""
    if not spec:
        return 0
    rows = spec.get("by_rack") or [[spec.get("capacity") or 0, spec.get("max_store_kg"), None]]
    best = 0
    for row in rows:
        cap, msk = row[0], row[1]
        fams = row[2] if len(row) > 2 else None
        if msk and mass > float(msk) * (1 + TOLERANCE) + 1e-6:
            continue
        if fams and family is not None and family not in fams:
            continue
        best = max(best, int(cap or 0))
    return best


def single(r, have=(), path=None):
    """Count 1 from research: direct / TER / MER / other / adapter, or None (stock rule).  `rack` = the first allowed rack
    whose kind the pylon has (`have`: kinds the station's racks or the base game provide), TER before MER before other."""
    if r is None:
        return None
    s = (r.get("single") or "").strip().lower()
    if s in ("direct", "adapter"):
        return s
    if s == "rack":
        recs = (load(path) or {}).get("racks") or {}
        kinds = list(dict.fromkeys(drawn_kind(r, x, recs.get(x)) for x in (r.get("racks") or []))) or list(KIND_ORDER)
        for k in kinds:
            if not have or k in have:
                return k
        return kinds[0]
    return None


def max_kg(r):
    if r is None or r.get("max_kg") in (None, "", 0):
        return None
    try:
        return float(r["max_kg"])
    except (TypeError, ValueError):
        return None


def adapter_with_aim9(r):
    """True / False from research, None when research says nothing (TASK_352 behavior: research/carriage.json)."""
    if r is None or "adapter_with_aim9" not in r or r["adapter_with_aim9"] is None:
        return None
    return bool(r["adapter_with_aim9"])


def signature_element(aircraft, stations, path=None):
    """The research element of the count tables' signature: only for aircraft the research names (every other aircraft keeps its
    signature and its cached result).  TASK_372b: `store_limits` joins it only where the aircraft has them."""
    a = aircraft_entry(aircraft, path)
    if not a:
        return []
    d = load(path) or {}
    used = sorted({rid for p in (a.get("pylons") or {}).values() if isinstance(p, dict) for rid in (p.get("racks") or [])})
    out = [["rack_research", a.get("pylons") or {}, {rid: (d.get("racks") or {}).get(rid) for rid in used}]]
    if a.get("store_limits"):
        out.append(["store_limits", a["store_limits"]])
    return out


def store_limit(aircraft, st, family, stations=None, path=None):
    """TASK_372b: the documented most of one store family a station carries (rack_research.json aircraft.<sheet id>.store_limits
    .<sheet station id | k.j game station>: [{family, count, store, status, source, ...}], else its mirror station's), or None.
    Only rows with status sourced / user_ai and a source count; with several rows of the family the smallest count wins; a row of
    family F also covers F's clearance-dated aliases (F~year).  A limit
    names the store variant the game's store is (Su-24 fuselage MBD3-U6-68: 2 x FAB-250M-62 - the game's FAB-250 is the M-62 -
    where the shorter M-54 goes 4 to a holder)."""
    if st is None or st.get("bay") or st.get("kind") == "buoy":
        return None
    a = aircraft_entry(aircraft, path)
    lims = (a or {}).get("store_limits") or {}
    if not lims:
        return None
    base = str(family or "").split("~")[0]                 # a clearance-dated alias family (fab-250~1983) is the same store family
    keys = [st["id"]] + _members(st)
    if stations is not None and st.get("pair"):
        pr = next((s for s in stations if s["id"] == st["pair"]), None)
        if pr is not None:
            keys += [pr["id"]] + _members(pr)
    for k in keys:
        rows = [r for r in (lims.get(k) or []) if isinstance(r, dict) and r.get("family") in (family, base)
                and str(r.get("status") or "").lower() in ("sourced", "user_ai") and r.get("source") and int(r.get("count") or 0) >= 1]
        if rows:
            return min(rows, key=lambda r: int(r["count"]))
    return None


def weigh(n, versions, masses, mk=None, msk=None):
    """TASK_359: n stores of each version against the pylon limit mk (n x mass) and the rack station limit msk (one store's mass),
    with the 5 % tolerance -> (over: versions above limit x 1.05, close: versions above the limit but within the tolerance)."""
    tol = 1.0 + TOLERANCE
    over, close = [], []
    for v in versions:
        m = float(masses.get(v, 0.0) or 0.0)
        lim = ([(n * m, mk)] if mk else []) + ([(m, msk)] if msk else [])
        if any(x > y * tol + 1e-6 for x, y in lim):
            over.append(v)
        elif any(x > y + 1e-6 for x, y in lim):
            close.append(v)
    return over, close


def limit_text(mk=None, msk=None):
    return " and ".join(x for x in (("%.0f kg pylon limit" % mk) if mk else "", ("%.0f kg per rack station" % msk) if msk else "") if x)
