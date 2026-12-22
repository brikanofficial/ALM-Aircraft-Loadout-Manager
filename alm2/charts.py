"""charts: per-station loading charts - certified / tested store counts and the station capacity (TASK_366, FORMAT.md 3f).

User 2026-12-06: "work backwards off the heaviest real world equipped store on a pylon to determine max capacity, number of pieces, for a
certified/tested weapon, obviously taking into account rail, rack, and space limitations ... a generator change so a chart count takes
priority over the weight-based count. if a certified/test weapon is heavier, that would be the new max for count based determination."

research/charts/*.json - one file per research group (G1_us_built, G2_european_other, G3_eastern); a missing or unreadable file = no data
from it (the research agents write while the generator runs):
  {"<sheet id>": {airframe, operator, same_as, station_map, stations: {<sheet station id>: {cleared: [row], heaviest, limits}}, searched,
                  summary}}
  row       {store, family, kind, count, rack, mass_each_kg, rack_mass_kg, operator_scope, status, source, language, quote, translation, note}
  heaviest  {load_kg, what, status, source}: the heaviest real-world load on the station (stores x count + rack when sourced; a full tank)
  status    sourced | user_ai: drive counts and the capacity;  ai_lead: recorded only, never drives anything.
  flags     `same_station` (TASK_371, with `same_station_as`): the store is carried on this real station through ANOTHER game station
            (F-14 tunnel stations: the Sparrow in its semi-recessed well W1S5-8, the Phoenix pallet / bomb rail W2S1-4) - recorded only.
            `pod_family` (3.7.12): the row may add a rocket / missile pod family (store type container) under CHART_NEW_FAMILY=game, which
            otherwise adds weapon types only; it hangs on the station's stock pod group where a sub-model shows only for that group
            (counts.add_chart_families / Solver._candidates). Opt-in per row: no G1-G3 row has it.
  same_as   "<sheet id>": the stations (and station map) of that sheet; the entry's own stations, if any, replace single stations.

load()          every group file, validated: rows / entries that break the schema are dropped and listed in `problems`; same_as resolved.
station()       the chart of a sheet station: by its id, one of its game stations ("k.j"), else its mirror station's; None for bays / buoys
                and where no usable (sourced / user_ai, with a source) row or heaviest load is there.
family_plan()   the chart count of a stores family on a station: {count, rack, kind, rows} (the usable row with the most stores; kind =
                the rack part that draws the chart rack there: rack_research.json rack id + the pylon's draw_as, else TER / MER / other by
                name, "" for one store).
capacity()      C = max(heaviest usable chart load, the pylon's existing SOURCED rating, the heaviest stock load) with its basis.  The
                TASK_364 / 365 Mirage / Dagger formula caps (max_kg_status user_ai / stock / documented) are not a sourced rating: where
                a chart is present, C replaces them.
The count rules that use these are in counts.py (annotate, Solver); the notes in build.py."""
import contextlib
import glob
import json
import os
import re

from . import config, rackrules

DIR = os.environ.get("ALM2_CHARTS", os.path.join(config.ROOT, "research", "charts"))     # ALM2_CHARTS: a snapshot (builds, tests)
USABLE = ("sourced", "user_ai")
STATUSES = ("sourced", "user_ai", "ai_lead")
SIG = 1
_DESIG = re.compile(r"^([a-z]+)-?(\d+)(?:-(\d+))?")
_cache = {}
_frozen = {"depth": 0, "res": {}}      # frozen(): depth of the open blocks, and the results loaded in them per (dir, settings)
SWITCHES = {"CHART_SECONDARY": ("count", ("count", "record")), "H6_BAY_TU16": ("on", ("on", "off")),
            "CHART_NEW_FAMILY": ("game", ("game", "aircraft_stock", "none")), "CLEARANCE_UNKNOWN": ("offer", ("offer", "withhold"))}


def switch(name):
    """TASK_366 phase 2 switches (environment ALM2_<name>; an unknown value = the default):
    CHART_SECONDARY  count (default; counts from secondary sources drive counts, marked by the note `chart_secondary`) | record
    H6_BAY_TU16      on (default, user 2026-12-06: the Tu-16 manual bay variants, rows `airframe_baseline` Tu-16, count) | off (stock only)
    CHART_NEW_FAMILY game (default, user 2026-12-06 10:39: any matching store of the enabled layers, nation-gated by the aircraft's store
                     prefixes, dated by the clearance year - cleared_year()) | aircraft_stock (a charted store the aircraft carries elsewhere in
                     stock) | none
    CLEARANCE_UNKNOWN offer (default, until the user decides) | withhold (a chart-added family whose clearance year is only the
                     first in-service default - flag cleared_from_unknown - is not published)"""
    default, allowed = SWITCHES[name]
    v = os.environ.get("ALM2_" + name, default).strip().lower()
    return v if v in allowed else default


def settings():
    return {k: switch(k) for k in sorted(SWITCHES)}


# ------------------------------------------------------------------ helpers
def norm(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-")


def desig(s):
    """Designation key of a name ("FAB-250M-54" -> fab-250, "Mk 82" -> mk-82, "LAU-10A" -> lau-10), or ""."""
    m = _DESIG.match(norm(s))
    if not m:
        return ""
    return "%s-%s" % (m.group(1), m.group(2)) + ("-%s" % m.group(3) if m.group(3) else "")


def _num(x):
    if x is None or x == "" or isinstance(x, bool):
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v > 0 else None


def _count(x):
    if isinstance(x, bool):
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return int(v) if v >= 1 and v == int(v) else None


# ------------------------------------------------------------------ loading and validation
def _row(r, where, problems):
    if not isinstance(r, dict):
        problems.append("%s: row is not an object" % where)
        return None
    st = str(r.get("status") or "").strip().lower()
    if st not in STATUSES:
        problems.append("%s: status %r (not sourced / user_ai / ai_lead) - dropped" % (where, r.get("status")))
        return None
    n = _count(r.get("count"))
    flags = list(r.get("flags") or [])
    if n is None and "count_null" in flags:
        n = 0                                            # normalized: per-station count not given - recorded only
    elif n is None:
        problems.append("%s: count %r is not a whole number >= 1 - dropped" % (where, r.get("count")))
        return None
    fam, store = str(r.get("family") or "").strip(), str(r.get("store") or "").strip()
    if not fam and not store:
        problems.append("%s: no family and no store - dropped" % where)
        return None
    for k in ("mass_each_kg", "rack_mass_kg"):
        if r.get(k) not in (None, "") and _num(r.get(k)) is None:
            problems.append("%s: %s %r is not a positive number - ignored" % (where, k, r.get(k)))
    src = str(r.get("source") or "").strip()
    sk = str(r.get("source_kind") or "primary").strip().lower()
    base = str(r.get("airframe_baseline") or "").strip()
    usable = st in USABLE and bool(src) and n >= 1 and _gate(sk, base) and "superseded_user_ai" not in flags   # the user's answer overrides
    if "same_station" in flags:          # TASK_371: the row's real station is another game station (F-14 tunnel: the Sparrow well) - recorded only
        usable = False
    if st in USABLE and not src:
        problems.append("%s: %s without a source - recorded only" % (where, st))
    return {"store": store, "family": fam, "kind": str(r.get("kind") or "").strip().lower(), "count": n,
            "rack": str(r.get("rack") or "").strip(), "mass_each_kg": _num(r.get("mass_each_kg")),
            "rack_mass_kg": _num(r.get("rack_mass_kg")), "status": st, "source": src, "usable": usable, "source_kind": sk,
            "airframe_baseline": base, "flags": flags, "note": str(r.get("note") or ""), "quote": str(r.get("quote") or ""),
            "cleared_from": _count(r.get("cleared_from")),
            "layout": _layout(r.get("layout")) if "bay_layout" in flags else None}


def _layout(x):
    """3.7.13: a researched bay layout - {"positions": [[x, y, z] m, station-local], "rack": cassette name}; positions in fill order."""
    if not isinstance(x, dict):
        return None
    pos = [p for p in (x.get("positions") or []) if isinstance(p, (list, tuple)) and len(p) == 3
           and all(isinstance(c, (int, float)) and not isinstance(c, bool) for c in p)]
    sp = x.get("space") if isinstance(x.get("space"), dict) else {}
    space = [[float(c) for c in sp[k]] for k in ("lo", "hi")] if all(isinstance(sp.get(k), list) and len(sp[k]) == 3 for k in ("lo", "hi")) else None
    return {"positions": [[float(c) for c in p] for p in pos], "rack": str(x.get("rack") or ""), "space": space} if pos else None


def _gate(source_kind, baseline):
    """The phase-2 switches: a secondary row counts unless CHART_SECONDARY=record; a Tu-16 baseline row only with H6_BAY_TU16=on."""
    if source_kind == "secondary" and switch("CHART_SECONDARY") == "record":
        return False
    if baseline == "Tu-16" and switch("H6_BAY_TU16") != "on":
        return False
    return True


def _heaviest(h, where, problems):
    if h in (None, {}, ""):
        return None
    if not isinstance(h, dict):
        problems.append("%s: heaviest is not an object - ignored" % where)
        return None
    st = str(h.get("status") or "").strip().lower()
    kg = _num(h.get("load_kg"))
    if st and st not in STATUSES:
        problems.append("%s: heaviest status %r - ignored" % (where, h.get("status")))
        return None
    src = str(h.get("source") or "").strip()
    if st in USABLE and kg and not src:
        problems.append("%s: heaviest %s without a source - recorded only" % (where, st))
    sk = str(h.get("source_kind") or "primary").strip().lower()
    base = str(h.get("airframe_baseline") or "").strip()
    return {"load_kg": kg, "what": str(h.get("what") or "").strip(), "status": st, "source": src, "source_kind": sk,
            "airframe_baseline": base, "usable": st in USABLE and bool(kg) and bool(src) and _gate(sk, base)}


def _station(sc, where, problems):
    if not isinstance(sc, dict):
        problems.append("%s: station is not an object - dropped" % where)
        return None
    rows = sc.get("cleared") or []
    if not isinstance(rows, list):
        problems.append("%s: cleared is not a list - dropped" % where)
        rows = []
    out = [x for i, r in enumerate(rows) for x in [_row(r, "%s cleared[%d]" % (where, i), problems)] if x]
    return {"cleared": out, "heaviest": _heaviest(sc.get("heaviest"), where, problems), "limits": str(sc.get("limits") or "")}


def _files(d):
    """The group files: every *.json of the folder except clearance*.json (the clearance research, read by clearance())."""
    return sorted(p for p in glob.glob(os.path.join(d, "*.json")) if os.path.isfile(p) and not os.path.basename(p).startswith("clearance"))


@contextlib.contextmanager
def frozen():
    """Re-entrant.  Inside the block load(d) lists the folder and checks the file times and sizes only on its first call per
    (d, settings); outside any block it checks on every call.  For a loop that reads no chart file it is not itself writing
    (a build, a count run, a test over generated sheets): a chart file changed inside the block is seen after the outermost block."""
    _frozen["depth"] += 1
    try:
        yield
    finally:
        _frozen["depth"] -= 1
        if not _frozen["depth"]:
            _frozen["res"].clear()


def load(d=None):
    """{"sheets": {sheet id: entry}, "problems": [text], "files": [file names]}; entry = {airframe, operator, same_as, station_map,
    stations: {sheet station id: {cleared: [row], heaviest, limits}}, file}.  Cached per directory and file times / sizes."""
    d = d or DIR
    fkey = (d, tuple(sorted(settings().items())))
    if _frozen["depth"] and fkey in _frozen["res"]:
        return _frozen["res"][fkey]
    files = _files(d) if os.path.isdir(d) else []
    key = (d, tuple((p, os.path.getmtime(p), os.path.getsize(p)) for p in files), tuple(sorted(settings().items())))
    if key in _cache:
        if _frozen["depth"]:
            _frozen["res"][fkey] = _cache[key]
        return _cache[key]
    problems, raw, origin = [], {}, {}
    for p in files:
        fn = os.path.basename(p)
        try:
            with open(p, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError) as e:
            problems.append("%s: unreadable (%s) - no data from this file" % (fn, str(e)[:80]))
            continue
        if not isinstance(data, dict):
            problems.append("%s: not an object - no data from this file" % fn)
            continue
        for sid, e in data.items():
            if sid.startswith("_"):
                continue
            if not isinstance(e, dict):
                problems.append("%s %s: entry is not an object - dropped" % (fn, sid))
                continue
            if sid in raw:
                problems.append("%s %s: also in %s - the first file's entry is used" % (fn, sid, origin[sid]))
                continue
            raw[sid], origin[sid] = e, fn
    parsed = {}
    for sid, e in raw.items():
        where = "%s %s" % (origin[sid], sid)
        sts = e.get("stations") or {}
        if not isinstance(sts, dict):
            problems.append("%s: stations is not an object - dropped" % where)
            sts = {}
        smap = e.get("station_map") or {}
        wd = [{"family": str(w.get("family") or "").strip(), "stations": [str(x) for x in (w.get("stations") or [])],
               "reason": "%s (%s)" % (str(w.get("why") or "not carried").strip(), str(w.get("source") or "").strip())}
              for w in (e.get("withdrawn") or []) if isinstance(w, dict) and str(w.get("status") or "").lower() in USABLE
              and str(w.get("source") or "").strip() and str(w.get("family") or "").strip()]
        parsed[sid] = {"withdrawn": wd, "airframe": str(e.get("airframe") or ""), "operator": str(e.get("operator") or ""),
                       "same_as": (str(e.get("same_as")).strip() or None) if e.get("same_as") else None,
                       "station_map": dict(smap) if isinstance(smap, dict) else {},
                       "stations": {k: x for k, v in sts.items() for x in [_station(v, "%s %s" % (where, k), problems)] if x},
                       "file": origin[sid]}
    sheets = {}
    for sid, e in parsed.items():
        chain, cur, ok = [sid], e, True
        while cur["same_as"]:
            nxt = cur["same_as"]
            if nxt in chain:
                problems.append("%s %s: same_as cycle %s - no data" % (e["file"], sid, " -> ".join(chain + [nxt])))
                ok = False
                break
            if nxt not in parsed:
                problems.append("%s %s: same_as %s is not in any chart file (yet) - no data" % (e["file"], sid, nxt))
                ok = False
                break
            chain.append(nxt)
            cur = parsed[nxt]
        if not ok:
            sheets[sid] = dict(e, stations={}, station_map={})
            continue
        stations, smap = {}, {}
        for x in reversed(chain):                       # the target's stations, then each variant's own on top
            stations.update(parsed[x]["stations"])
            smap.update(parsed[x]["station_map"])
        sheets[sid] = dict(e, stations=stations, station_map=smap, resolved_from=chain[-1] if len(chain) > 1 else None)
    res = {"sheets": sheets, "problems": problems, "files": [os.path.basename(p) for p in files]}
    _cache.clear()
    _cache[key] = res
    if _frozen["depth"]:
        _frozen["res"][fkey] = res
    return res


def entry(aircraft, d=None):
    return load(d)["sheets"].get(aircraft)


def usable(sc):
    return bool(sc) and (any(r["usable"] for r in sc["cleared"]) or bool(sc["heaviest"] and sc["heaviest"]["usable"]))


def _members(st):
    return ["%d.%d" % (m["system"], m["station"]) for m in st.get("members", [])]


def station(aircraft, st, stations=None, d=None):
    """The usable chart of a sheet station (its id, one of its game stations, else its mirror's), or None (bays / buoys too)."""
    if st is None or st.get("kind") == "buoy":
        return None
    e = entry(aircraft, d)
    if not e or not e["stations"]:
        return None
    S = e["stations"]
    if st.get("bay"):                                    # bays: the H-6 Tu-16 baseline rows (H6_BAY_TU16=on) and 3.7.13 researched layouts
        h6 = switch("H6_BAY_TU16") == "on"
        for k in [st["id"]] + _members(st):
            sc = S.get(k)
            if sc:
                rows = [r for r in sc["cleared"] if r["usable"] and ((h6 and r["airframe_baseline"] == "Tu-16") or r.get("layout"))]
                h = sc["heaviest"] if h6 and sc["heaviest"] and sc["heaviest"]["usable"] and sc["heaviest"]["airframe_baseline"] == "Tu-16" else None
                if rows or h:
                    return {"cleared": rows, "heaviest": h, "limits": sc["limits"]}
        return None
    cand = [st]
    if stations is not None and st.get("pair"):
        cand += [s for s in stations if s["id"] == st["pair"]]
    for s in cand:
        for k in [s["id"]] + _members(s):
            if k in S and usable(S[k]):
                return S[k]
    return None


# ------------------------------------------------------------------ families, racks, capacity
def base_family(fid):
    """The family id without a clearance alias suffix (mk-82~1995 -> mk-82)."""
    return str(fid or "").split("~", 1)[0]


def family_keys(fid):
    f = base_family(fid).lower()
    bare = f.split("_", 1)[1] if "_" in f else f
    return {norm(f), norm(bare)} - {""}, {desig(f), desig(bare)} - {""}


def matches(row, fid):
    """A chart row names this stores family: its family (or, without one, its store) equals the family id / the id without the nation
    prefix, or has the same designation key (mk-82, fab-250, lau-10)."""
    names, desigs = family_keys(fid)
    text = row["family"] or row["store"]
    if norm(text) in names:
        return True
    d = desig(text)
    if not d or d not in desigs:
        return False
    # a store-name family (usn_lau-10a, usn_f-35_gun_pod) matches by designation only a bare designation ("lau-10"), not "f-35_tank"
    return "_" not in base_family(fid) or bool(re.fullmatch(r"[a-z]+-?\d+(-\d+)?[a-z]?", norm(text)))


def rack_id(text, recs):
    """The rack_research.json rack id a chart rack names (longest id without its nation prefix found in the text, 4+ characters), or None."""
    t = re.sub(r"[^A-Z0-9]", "", str(text or "").upper())
    best = None
    for rid in recs or {}:
        bare = re.sub(r"[^A-Z0-9]", "", rid.split("_", 1)[1] if "_" in rid else rid)
        if len(bare) >= 4 and bare in t and (best is None or len(bare) > best[0]):
            best = (len(bare), rid)
    return best[1] if best else None


def rack_kind(text, count, rr=None, recs=None):
    """The rack part kind that draws a chart rack on a pylon: "" (one store), TER / MER / other."""
    if count <= 1:
        return ""
    if recs is None:
        recs = (rackrules.load() or {}).get("racks") or {}
    rid = rack_id(text, recs)
    if rid is not None:
        return rackrules.drawn_kind(rr, rid, recs.get(rid))
    return rackrules.rack_kind(str(text or ""))


def family_plan(sc, fid, rr=None, recs=None):
    """{count, rack, kind, store, rows} of the usable chart rows of this family on the station, or None."""
    if not sc:
        return None
    rows = [r for r in sc["cleared"] if r["usable"] and matches(r, fid)]
    if not rows:
        return None
    best = max(enumerate(rows), key=lambda t: (t[1]["count"], -t[0]))[1]
    return {"count": best["count"], "rack": best["rack"], "kind": rack_kind(best["rack"], best["count"], rr, recs), "store": best["store"],
            "rows": rows, "source_kind": best.get("source_kind", "primary"), "source": best["source"]}


def sourced_rating(rr):
    """The pylon's existing rating when it is sourced: rack_research max_kg without a TASK_364 / 365 formula status (or status sourced),
    not on an assumed pylon entry."""
    mk = rackrules.max_kg(rr)
    if not mk:
        return None
    s = rr.get("max_kg_status")
    if s is None:
        return None if rr.get("status") == "assumed" else mk
    return mk if s == "sourced" else None


def stock_load_kg(st, pair=None, masses=None):
    """(kg, option id, stores kg) of the heaviest stock load on the station or its mirror: the option's whole load (stores x count + rack
    container, a full tank's fuel); stores kg = the same load without the rack container (rounds x count x round mass, where `masses`
    knows the round)."""
    best = (0.0, "", 0.0)
    for s in (st, pair):
        if s is None:
            continue
        for o in s["options"][1:]:
            for v in o["variants"]:
                if v.get("store"):
                    kg = float(v.get("mass_kg") or 0.0) + float(v.get("fuel_kg") or 0.0)
                    sk = kg
                    if v.get("round") and int(v.get("rounds") or 0) > 0 and masses and masses.get(v["round"]):
                        sk = int(o.get("count") or 1) * int(v["rounds"]) * float(masses[v["round"]])
                    if kg > best[0]:
                        best = (kg, o["id"], min(sk, kg))
    return best


def chart_load_kg(sc):
    """(kg, what) of the heaviest usable chart load: the heaviest field, or a cleared row's count x mass (+ rack mass when given)."""
    best = (0.0, "")
    if not sc:
        return best
    h = sc["heaviest"]
    if h and h["usable"]:
        best = (h["load_kg"], "heaviest: " + (h["what"] or "chart"))
    for r in sc["cleared"]:
        if r["usable"] and r["mass_each_kg"]:
            kg = r["count"] * r["mass_each_kg"] + (r["rack_mass_kg"] or 0.0)
            if kg > best[0]:
                best = (kg, "%d x %s%s" % (r["count"], r["store"] or r["family"], (" on " + r["rack"]) if r["rack"] else ""))
    return best


def capacity(sc, st, pair=None, rr=None, masses=None):
    """C of a charted station: {C, basis (chart | rating | stock), chart_kg, chart_what, rating_kg, stock_kg, stock_stores_kg,
    stock_option}, or None (no usable chart: the station keeps the rack research behavior)."""
    if not usable(sc):
        return None
    ck, cw = chart_load_kg(sc)
    rk = sourced_rating(rr) or 0.0
    sk, so, ss = stock_load_kg(st, pair, masses)
    c = max(ck, rk, sk)
    basis = "chart" if c == ck and ck > 0 else ("rating" if c == rk and rk > 0 else "stock")
    return {"C": round(c, 1), "basis": basis, "chart_kg": round(ck, 1), "chart_what": cw, "rating_kg": rk, "stock_kg": round(sk, 1),
            "stock_stores_kg": round(ss, 1), "stock_option": so}


def stores_limit(cap, chart_rack_kg=0.0):
    """The most store mass a generated load may hang on a charted station (the weight-based count = this / store mass): C counted without
    the rack - the chart load minus the rack mass the chart gives for that rack (when known), the heaviest stock load without its rack
    container, the sourced rating (stores only, TASK_359)."""
    return max(cap["chart_kg"] - (chart_rack_kg or 0.0), cap["stock_stores_kg"], cap["rating_kg"] or 0.0, 1.0)


def rack_mass(sc, kind, rr=None, recs=None):
    """The heaviest rack mass a usable chart row gives for a rack of this kind on the station, or 0."""
    best = 0.0
    for r in (sc or {}).get("cleared", []):
        if r["usable"] and r["rack_mass_kg"] and rack_kind(r["rack"], max(r["count"], 2), rr, recs) == kind:
            best = max(best, r["rack_mass_kg"])
    return best


# ------------------------------------------------------------------ clearance years (TASK_366 phase 4, user 2026-12-06 10:39)
_YEAR = re.compile(r"(?<!\d)(19[4-9]\d|20[0-2]\d)(?!\d)")
_ccache = {}


def clearance_files(d=None):
    return sorted(p for p in glob.glob(os.path.join(d or DIR, "clearance*.json"))
                  if os.path.isfile(p) and os.path.basename(p) != "clearance_todo.json")


def clearance(d=None):
    """research/charts/clearance*.json (per group: clearance_G1_us_built.json ...; clearance_todo.json excluded) keyed
    "<airframe>|<family>" or "<sheet id>|<family>" (a sheet key overrides the airframe key for that sheet):
    {cleared_from, never, until, source, status, operator?, note} -> {key: {"year", "never", "until"}} of the usable entries (status
    sourced / user_ai with a source; an ai_lead entry, "never" included, is recorded, not applied).  Two files naming a key: the later
    cleared_from wins, "never" if either says so, the later until."""
    files = clearance_files(d)
    key = tuple((p, os.path.getmtime(p)) for p in files)
    if key not in _ccache:
        out = {}
        for p in files:
            try:
                with open(p, encoding="utf-8") as fh:
                    data = json.load(fh)
            except (OSError, ValueError):
                continue
            for k, v in (data.items() if isinstance(data, dict) else []):
                if k.startswith("_") or not isinstance(v, dict) or "|" not in k:
                    continue
                if str(v.get("status") or "").lower() not in USABLE or not str(v.get("source") or "").strip():
                    continue
                y, u = _count(v.get("cleared_from")), _count(v.get("until"))
                y = y if y and 1900 < y < 2100 else None
                u = u if u and 1900 < u < 2100 else None
                never = v.get("never") is True
                if not (y or u or never):
                    continue
                cur = out.setdefault(k, {"year": None, "never": False, "until": None})
                cur["year"] = max(cur["year"] or 0, y or 0) or None
                cur["until"] = max(cur["until"] or 0, u or 0) or None
                cur["never"] = cur["never"] or never
        _ccache.clear()
        _ccache[key] = out
    return _ccache[key]


def clearance_for(aircraft, family, d=None):
    """The clearance record of this sheet and family: the sheet key, else the airframe key; None when the research has neither."""
    e = entry(aircraft, d) or {}
    fam = base_family(family)
    c = clearance(d)
    return c.get("%s|%s" % (aircraft, fam)) or c.get("%s|%s" % (e.get("airframe") or aircraft, fam))


def doc_year(r):
    """The year of a dated primary document: a year in the source address (..._SAC_NOV-1979.pdf) or in the quote of a primary row."""
    if r.get("source_kind", "primary") != "primary":
        return None
    for t in (r.get("source") or "", r.get("quote") or ""):
        m = _YEAR.findall(t)
        if m:
            return int(m[-1])
    return None


def clearance_gate(aircraft, family, rows, first_year, store_year, d=None, stock_year=None):
    """{year, basis, flag, never, until} a chart-added family / count is offered with: the clearance research (clearance*.json: sheet key,
    else airframe key; it overrides every default, even an earlier year), else a row's own `cleared_from`, else - the aircraft carries
    the family in stock at another station - that stock option's earliest year (aircraft_stock), else a dated primary chart document's
    year, else the aircraft's first in-service year (flag cleared_from_unknown); never earlier than the store's own year.  `never`: the
    research says the airframe / operator was never cleared - no new option.  `until`: the year the store left that operator's use."""
    rec = clearance_for(aircraft, family, d) or {}
    g = {"never": bool(rec.get("never")), "until": rec.get("until")}
    if g["never"]:
        return dict(g, year=None, basis="never", flag="")
    if rec.get("year"):
        return dict(g, year=max(rec["year"], store_year or 0), basis="clearance", flag="")
    own = [r["cleared_from"] for r in rows if r.get("cleared_from")]
    if own:
        return dict(g, year=max(min(own), store_year or 0), basis="row", flag="")
    if stock_year:
        return dict(g, year=max(stock_year, store_year or 0), basis="aircraft_stock", flag="")
    dy = [doc_year(r) for r in rows if doc_year(r)]
    if dy:
        return dict(g, year=max(min(dy), store_year or 0), basis="document", flag="")
    return dict(g, year=max(first_year or 0, store_year or 0), basis="first_in_service", flag="cleared_from_unknown")


def cleared_year(aircraft, family, rows, first_year, store_year, d=None, stock_year=None):
    """(year, basis, flag) of clearance_gate (year None when the research says never)."""
    g = clearance_gate(aircraft, family, rows, first_year, store_year, d, stock_year)
    return g["year"], g["basis"], g["flag"]


def explicit_year(aircraft, family, rows, d=None):
    """A research clearance year (clearance*.json or a row's cleared_from), or None - the gate for counts above stock."""
    rec = clearance_for(aircraft, family, d) or {}
    if rec.get("year"):
        return rec["year"]
    own = [r["cleared_from"] for r in rows if r.get("cleared_from")]
    return min(own) if own else None


def signature_element(aircraft, d=None):
    """The chart element of the count tables' signature: only for aircraft with a chart entry (the rest keep their cached result)."""
    e = entry(aircraft, d)
    if not e or not e["stations"]:
        return []
    keep = {}
    for k, sc in sorted(e["stations"].items()):
        rows = [[r["family"], r["store"], r["count"], r["rack"], r["mass_each_kg"], r["rack_mass_kg"]] + ([r["layout"]] if r.get("layout") else [])
                for r in sc["cleared"] if r["usable"]]
        h = sc["heaviest"]["load_kg"] if sc["heaviest"] and sc["heaviest"]["usable"] else None
        if rows or h:
            keep[k] = [rows, h]
    allrows = [r for sc in e["stations"].values() for r in sc["cleared"]]
    if not keep and not allrows:
        return []
    sw = {"CHART_NEW_FAMILY": switch("CHART_NEW_FAMILY")}
    if switch("CLEARANCE_UNKNOWN") != "offer":
        sw["CLEARANCE_UNKNOWN"] = switch("CLEARANCE_UNKNOWN")   # only off the default: the default keeps every cached count table
    if any(r["source_kind"] == "secondary" for r in allrows):
        sw["CHART_SECONDARY"] = switch("CHART_SECONDARY")
    if any(r["airframe_baseline"] for r in allrows):
        sw["H6_BAY_TU16"] = switch("H6_BAY_TU16")
    c = clearance(d)
    pre = (e.get("airframe") or aircraft) + "|"
    cl = sorted((k, v["year"], v["never"], v["until"]) for k, v in c.items() if k.startswith(pre) or k.startswith(aircraft + "|"))
    return [["charts", SIG, keep, sw] + ([cl] if cl else [])]


def withdrawn(aircraft, d=None):
    """3.7.13: the entry's research-backed withdrawals [{family, stations ([] = every station), reason}] - stores the aircraft's file
    loads in stock that the airframe never carried: not offered in the Custom editor (stock presets keep loading them)."""
    e = entry(aircraft, d) or {}
    return list(e.get("withdrawn") or [])
