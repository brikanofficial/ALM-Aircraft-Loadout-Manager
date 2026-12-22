"""2.0.4: researched sonobuoy lists (research/buoys/buoy_research.json).

Sonobuoys are tied to the AIRFRAME with no end of life (Brikan, 2026-12-11): an airframe may use the buoys that were
certified, tested, designed or proposed for it (modernization programs included), from the year it could first use them,
never before the buoy existed (its first test or service year in the research catalog, and the store's own year); a buoy
type never ends (`until` is always 0).

research/buoys/buoy_research.json:
  catalog.<key>     {designation, nation, kind, service_year, first_test_year, game_store, operators[], sources[], status, ...}
  airframes.<sheet> {airframe, operator, service_from, acoustic_system, launcher, notes,
                     buoys: [{designation, key, basis, from, program, source, quote, status}],
                     ruled_out: [{buoys: [key, ...] | "all", why, source, quote, status}],
                     own_equivalents: [{buoys: {foreign key: own key}, hand_over, why, source, status}]}
A link or a ruled_out entry applies when its status is sourced or user_ai and it has a source; an ai_lead one is recorded in
the sheet notes (`buoy_research_recorded`). Applied links ADD and DATE buoys; a stock buoy type stays offered unless an
applied ruled_out entry rules it out (Brikan: keep) - then it stays in `types` with `withdrawn: true` (stock presets keep
loading it, the plugin does not offer it; note `buoy_ruled_out`).
A nation's own version of a buoy that the aircraft already carries (same name after the nation prefix, e.g. spa_ssq-53 for
usn_ssq-53) is used for that aircraft, unless it is a straight copy (same mass and buoy fields - the transmitter range aside,
see scan.scan_store): then the producing nation's store is offered and the copy is withdrawn with `same_as` (the plugin loads
presets and saved designs that carry the copy as that store; note `buoy_straight_copy`). This holds for every stock buoy,
researched or not (Brikan 2026-12-11: "just use the primary nation that built it version, keep it simple"; the Spanish
SSQ-53/62 differ only by a 100 nmi range: "just reuse the US files", the range is his next step).
A catalog entry's `alm_store` (a store ALM makes in ALM2/additions) stands in when the primary `game_store` is not available to
the aircraft (e.g. Barra: ran_ssq-801 is in a mod UK aircraft do not require).
`own_equivalents` (Brikan 2026-12-11: "no need to have those particular US buoys available to the Japanese when they have
their own, effectively a copy"): a foreign buoy type the aircraft carries, stock or researched, gives way to the nation's own
copy - withdrawn with `same_as` (presets load as the own store), the own store offered from the later of the foreign type's
date and the own buoy's date, or from its own researched date if that is earlier (note `buoy_own_equivalent`).
With `hand_over` (Brikan 2026-12-11, Korea: "SSQ-53D from 1995 until KAN-53D (2015)") the foreign buoy is not withdrawn: it stays
offered until the own copy takes over (`replaced_from` / `replaced_by` on the foreign type; the plugin stops offering it from
that year). `until` stays 0: the no-end-of-life rule is unchanged for every other buoy.
Procurement rule (Brikan 2026-12-11): a nation's aircraft gets a weapon or buoy only if that nation bought, tested or planned
it, or holds a licence agreement or licence purchase for it (the weapon or the equipment that uses it).
It is checked for the nation as a whole as well as per airframe (Brikan 2026-12-11): forces buy weapons and equipment for the
whole force, so working back from one airframe misses some. For a licence, the licence date is enough, with the start of
licence production from it where known.
A researched buoy with no store this aircraft can rely on (the base game, Euromod - Main Pack, ALM's own additions, or the
aircraft's own layer) is a note (`buoy_no_store`): a candidate for an ALM-made store."""
import json
import os

from . import config

PATH = os.path.join(config.ROOT, "research", "buoys", "buoy_research.json")
USABLE = ("sourced", "user_ai")
SHARED_LAYERS = ("base", "workshop:3629144864", "local:ALM additions")
_cache = {}


def load(path=None):
    p = path or PATH
    if not os.path.isfile(p):
        return {"catalog": {}, "airframes": {}}
    key = (p, os.path.getmtime(p))
    if key not in _cache:
        with open(p, encoding="utf-8") as fh:
            d = json.load(fh)
        _cache.clear()
        _cache[key] = {"catalog": d.get("catalog") or {}, "airframes": d.get("airframes") or {}}
    return _cache[key]


def usable(link):
    return str(link.get("status") or "").lower() in USABLE and bool(str(link.get("source") or "").strip())


def _int(v):
    """A year from a link or from year_of: an int, a numeric string, or (year, source) as alm2.dates.Dates.year gives it."""
    if isinstance(v, (list, tuple)):
        v = v[0] if v else 0
    try:
        return int(v or 0)
    except (TypeError, ValueError):
        return 0


def _note(notes, kind, detail):
    notes.append({"kind": kind, "station": "", "loadout": "", "detail": detail})


def _suffix(store):
    """The buoy part of a store name: usn_ssq-53 and spa_ssq-53 -> ssq-53."""
    return store.split("_", 1)[1] if "_" in store else store


def _straight_copy(a, b):
    """Two stores are the same buoy when their mass and every buoy field match, the transmitter range aside."""
    if not (a and b and a.get("buoy") and b.get("buoy")):
        return False
    core = lambda d: {k: v for k, v in d.items() if k != "transmitter_range"}
    return core(a["buoy"]) == core(b["buoy"]) and a.get("mass") == b.get("mass")


def _primary_for(v, stores):
    """The producing nation's store a nation's copy stands for: a store of the shared layers with the same buoy name (after
    the nation prefix) that it is a straight copy of - the base game first, then Euromod, then ALM's own."""
    sv = stores.get(v) or {}
    if not sv or sv.get("layer") in SHARED_LAYERS:
        return None
    best = None
    for k, s in stores.items():
        if k != v and s and s.get("layer") in SHARED_LAYERS and _suffix(k) == _suffix(v) and _straight_copy(sv, s):
            rank = SHARED_LAYERS.index(s["layer"])
            if best is None or rank < best[0]:
                best = (rank, k)
    return best[1] if best else None


def _swap(types, v, p, stores, year_of, icon_of, notes):
    """Withdraws the copy `v` in favor of the producing nation's store `p` (added with the copy's dates if not there)."""
    types[v]["withdrawn"], types[v]["same_as"] = True, p
    if p not in types:
        sy = _int(year_of(p))
        types[p] = {"store": p, "from": types[v].get("from", 0), "until": 0, "unit_mass_kg": stores[p].get("mass", 0.0),
                    "store_year": sy, "icon": icon_of(p, sy)}
    _note(notes, "buoy_straight_copy", "%s is a straight copy of %s: the Custom editor offers %s" % (v, p, p))


def _matches(v, k, catalog):
    """Store `v` is the buoy of catalog key `k`: the same buoy name after the nation prefix as the key's store, a stock or
    Euromod store whose ALM copy the key names (`replaces`), or that ALM copy itself."""
    c = catalog.get(k) or {}
    if _suffix(v) == _suffix((c.get("game_store") or k).lower()):
        return True
    return v in {str(s).lower() for s in c.get("replaces") or []} or v == str(c.get("alm_copy") or "").lower()


def _existed(c):
    """First year the buoy existed per the research catalog: its first test or service year, whichever is earlier."""
    ys = [y for y in (_int(c.get("first_test_year")), _int(c.get("service_year"))) if y > 0]
    return min(ys) if ys else 0


NATIONS = {"usn": "US", "usmc": "US", "rcaf": "Canada", "rcn": "Canada", "rn": "UK", "raf": "UK", "jmsdf": "Japan",
           "rok": "South Korea", "ran": "Australia", "raaf": "Australia", "rnzaf": "New Zealand", "spa": "Spain",
           "mm": "Italy", "ita": "Italy", "ara": "Argentina", "ch": "Chile", "gre": "Greece", "hn": "Greece",
           "nl": "Netherlands", "de": "Germany", "ger": "Germany", "be": "Belgium", "dk": "Denmark", "fr": "France",
           "wp": "USSR", "sov": "USSR", "plan": "China", "pla": "China", "mgp": "Peru", "irina": "Iran", "pak": "Pakistan"}


def _nation_key(n):
    n = str(n or "").strip()
    return "USSR" if n in ("Russia", "Soviet Union", "USSR / Russia") else n


def _families(catalog):
    """family -> [(order, key, ALM store)] in order, for the catalog entries with an ALM store."""
    fam = {}
    for k, c in catalog.items():
        cp = (c.get("alm_copy") or "").lower()
        if cp and c.get("family"):
            fam.setdefault(c["family"], []).append((_int(c.get("order")), k, cp))
    for f in fam:
        fam[f].sort()
    return fam


def _used_from(k, nation, catalog):
    """-1: the nation did not use this variant, or it goes only to aircraft with a researched link (`linked_only`); else
    the earliest year it could (0: no limit): the producing nation from the start, a sourced operator from its first year."""
    c = catalog.get(k) or {}
    if not nation or c.get("linked_only"):
        return -1
    if _nation_key(c.get("nation")) == _nation_key(nation):
        return 0
    ys = [_int(op.get("from")) for op in c.get("operators") or [] if _nation_key(op.get("nation")) == _nation_key(nation)]
    return min(ys) if ys else -1


def _current(fam, f, y, nation, catalog, year_of, stores, allowed, ruled_keys=()):
    """The family's variant in use in year `y`: the latest one (by order) not newer than `y` among the variants the
    nation used, or among all when it used none. Special-purpose (`special`), linked-only and ruled-out variants are
    skipped. -> (key, ALM store) or None."""
    def fits(k, cp):
        c = catalog.get(k) or {}
        return ((stores.get(cp) or {}).get("layer") in allowed and not c.get("special") and not c.get("linked_only")
                and k not in ruled_keys and max(_int(year_of(cp)), _existed(c), _used_from(k, nation, catalog)) <= y)
    for pool in ([x for x in fam.get(f, []) if _used_from(x[1], nation, catalog) >= 0], fam.get(f, [])):
        best = None
        for o, k, cp in pool:
            if fits(k, cp):
                best = (k, cp)
        if best:
            return best
    return None


def _alm_variants(aircraft, types, stores, year_of, icon_of, notes, catalog, allowed, ruled_keys=(), service_from=0):
    """ALM's own buoy copies (Brikan 2026-12-11). A carried stock or Euromod store with an ALM copy (catalog `alm_copy`,
    `replaces`) is withdrawn WITHOUT same_as - stock premade loadouts keep loading it - and an ALM store is offered in its
    place: for a Euromod (lettered) store its own copy; for the base game's generic store the family's variant in use when
    the aircraft began carrying it (the later of the type's date and the aircraft's service start), else its copy.
    The aircraft then gets every variant of the family that its nation used (the producing nation, or a sourced operator
    from its first year), starting with the variant in use when it began using the family (the latest one older than
    that year; from the first variant when the family is carried for the whole timeline), each from its own year.
    Ruled-out, linked-only and withdrawn variants are not added. No end of life."""
    fam = _families(catalog)
    copy_of_store, replaced = {}, {}
    for f, line in fam.items():
        for o, k, cp in line:
            copy_of_store[cp] = (f, k)
            for s in (catalog.get(k) or {}).get("replaces") or []:
                replaced[str(s).lower()] = (f, k, cp)
    nation = NATIONS.get(aircraft.split("_", 1)[0])

    def offer(store, y, **extra):
        t = types.get(store)
        if t is None:
            sy = _int(year_of(store))
            t = types[store] = {"store": store, "from": y, "until": 0, "unit_mass_kg": stores[store].get("mass", 0.0),
                                "store_year": sy, "icon": icon_of(store, sy), "researched": True}
            t.update(extra)
            return True
        if t.get("withdrawn"):
            return False
        t["from"] = min(_int(t.get("from")), y)                 # 0 (the whole timeline) stays 0
        return False

    start = {}                                                  # family -> the year the aircraft began using it (0 = always)
    for v in sorted(types):
        t = types[v]
        if t.get("withdrawn") or v not in replaced:
            continue
        f, k, cp = replaced[v]
        y0 = max(_int(t.get("from")), _int(service_from))
        if (stores.get(v) or {}).get("layer") == "base" and y0:
            cur = _current(fam, f, y0, nation, catalog, year_of, stores, allowed, ruled_keys)
            if cur:
                k, cp = cur
        if (stores.get(cp) or {}).get("layer") not in allowed:
            _note(notes, "buoy_no_store", "%s: ALM store %s is not available" % (v, cp))
            continue
        t["withdrawn"] = True                                   # no same_as: stock presets keep loading the original
        y = max(y0, _int(year_of(cp)), _existed(catalog.get(k) or {}))
        offer(cp, y, copy_of=v, **{h: t[h] for h in ("replaced_from", "replaced_by") if h in t})
        _note(notes, "buoy_alm_copy", "%s is offered as ALM's own %s from %d (stock presets keep loading %s)" % (
            v, cp, y, v))
        start[f] = min(start.get(f, y0), y0)
    for v, t in types.items():                                  # ALM variants offered by research or own equivalents
        if not t.get("withdrawn") and v in copy_of_store and "copy_of" not in t:
            f = copy_of_store[v][0]
            start[f] = min(start.get(f, _int(t.get("from"))), _int(t.get("from")))
    for f, y0 in sorted(start.items()):
        line = [(o, k, cp) for o, k, cp in fam.get(f, [])
                if (stores.get(cp) or {}).get("layer") in allowed and _used_from(k, nation, catalog) >= 0
                and k not in ruled_keys]
        if not line:
            continue
        yr = lambda cp, k: max(_int(year_of(cp)), _existed(catalog.get(k) or {}), _used_from(k, nation, catalog))
        older = [x for x in line if y0 and yr(x[2], x[1]) < y0]
        base = older[-1][0] if older else line[0][0]
        added = []
        for o, k, cp in line:
            if o < base or any(tt.get("ruled_out") and _matches(vv, k, catalog) for vv, tt in types.items()):
                continue
            y = max(y0, yr(cp, k))
            if offer(cp, y, alm_family=f):
                added.append("%s from %d" % (cp, y))
        if added:
            _note(notes, "buoy_alm_family", "%s family for %s: %s" % (f, nation, ", ".join(added)))


def apply(aircraft, layer, buoys, stores, year_of, icon_of, notes, research=None):
    """Applies the researched buoy list of `aircraft` to the sheet's `buoys` (in place) and appends notes."""
    for t in buoys.get("types", []):
        t["until"] = 0                                          # no end of life
    types = {t["store"]: t for t in buoys.get("types", [])}
    for v in sorted(types):                                     # a nation's straight copy -> the producing nation's store
        p = None if types[v].get("withdrawn") else _primary_for(v, stores)
        if p:
            _swap(types, v, p, stores, year_of, icon_of, notes)
    r = research if research is not None else load()
    a = (r.get("airframes") or {}).get(aircraft)
    catalog = r.get("catalog") or {}
    allowed = set(SHARED_LAYERS) | {layer}
    if not a:
        _alm_variants(aircraft, types, stores, year_of, icon_of, notes, catalog, allowed)
        buoys["types"] = [types[k] for k in sorted(types)]
        return
    for l in a.get("buoys") or []:
        if not usable(l):
            _note(notes, "buoy_research_recorded", "%s (%s, from %s): recorded only - %s" % (
                l.get("designation") or l.get("key"), l.get("basis") or "", l.get("from") or "?", l.get("status") or "no status"))
    for ro in a.get("ruled_out") or []:                         # a source rules a stock buoy out
        keys = ro.get("buoys")
        what = "all buoys" if keys == "all" else ", ".join(keys or [])
        if not usable(ro):
            _note(notes, "buoy_research_recorded", "ruled out %s: %s - recorded only - %s" % (what, ro.get("why") or "",
                                                                                           ro.get("status") or "no status"))
            continue
        gone = set(types) if keys == "all" else {s for s in types for k in (keys or []) if _matches(s, k, catalog)}
        for s in gone:
            types[s]["withdrawn"] = types[s]["ruled_out"] = True
        _note(notes, "buoy_ruled_out", "%s: %s (%s)" % (", ".join(sorted(gone)) or "none carried", ro.get("why") or "",
                                                       ro.get("source") or ""))
    ruled_keys = {k for ro in a.get("ruled_out") or [] if usable(ro) and ro.get("buoys") != "all" for k in ro.get("buoys") or []}
    fams, nation = _families(catalog), NATIONS.get(aircraft.split("_", 1)[0])
    researched = {}
    serviced = {l.get("key") for l in a.get("buoys") or []      # Brikan 2026-12-12 (date rule): a trials year sets a
                if usable(l) and str(l.get("basis") or "").lower() != "tested"}  # buoy's year only when no service link exists
    for l in a.get("buoys") or []:
        if not usable(l):
            continue
        if l.get("key") in ruled_keys:                          # a sourced ruling-out wins over a link to the same buoy
            _note(notes, "buoy_ruled_out", "%s (from %s): link not applied - the buoy is ruled out for this aircraft" % (
                l.get("designation") or l.get("key"), l.get("from") or "?"))
            continue
        if str(l.get("basis") or "").lower() == "tested" and l.get("key") in serviced:
            _note(notes, "buoy_trial_link", "%s (tested, from %s): not used for the year - a service link to the same buoy "
                                            "sets it" % (l.get("designation") or l.get("key"), l.get("from") or "?"))
            continue
        c = catalog.get(l.get("key")) or {}
        f = c.get("family")
        if f and fams.get(f) and _int(c.get("order")) == fams[f][0][0] and _int(l.get("from")):
            cur = _current(fams, f, _int(l.get("from")), nation, catalog, year_of, stores, allowed, ruled_keys)
            if cur and cur[0] != l.get("key"):              # a link to the family name: the variant of the link's year
                _note(notes, "buoy_family_link", "%s from %s names the family: the %s of that year" % (
                    l.get("designation") or l.get("key"), l.get("from"), (catalog.get(cur[0]) or {}).get("designation") or cur[0]))
                c = catalog.get(cur[0]) or {}
        store = (c.get("game_store") or "").lower()
        s = stores.get(store) if store else None
        alt = (c.get("alm_store") or "").lower()                # ALM's own store where the primary one is not available
        if alt and (not s or s.get("layer") not in allowed) and (stores.get(alt) or {}).get("layer") in allowed:
            store, s = alt, stores.get(alt)
        if store:                                               # the aircraft's own version of this buoy
            primary_ok = bool(s and s.get("layer") in allowed)
            for v in sorted(types):
                sv = stores.get(v) or {}
                if v == store or _suffix(v) != _suffix(store) or sv.get("layer") not in allowed:
                    continue
                if primary_ok and _straight_copy(sv, s):
                    if not types[v].get("withdrawn"):
                        _swap(types, v, store, stores, year_of, icon_of, notes)
                    continue
                store, s = v, sv
                break
        if not s or s.get("layer") not in allowed:
            _note(notes, "buoy_no_store", "%s (%s, from %s): %s" % (
                l.get("designation") or l.get("key"), l.get("basis") or "", l.get("from") or "?",
                ("store %s is in %s, which this aircraft does not require" % (store, s.get("layer"))) if s else
                ("no game store%s" % (" (%s missing)" % store if store else ""))))
            continue
        y = max(_int(l.get("from")), _int(year_of(store)), _existed(c))
        researched[store] = min(researched.get(store, y), y)
    for store, y in researched.items():
        t = types.get(store)
        if t is None:
            sy = _int(year_of(store))
            t = types[store] = {"store": store, "from": y, "until": 0, "unit_mass_kg": stores[store].get("mass", 0.0),
                                "store_year": sy, "icon": icon_of(store, sy)}
        t["from"] = y
        t["researched"] = True
    for oe in a.get("own_equivalents") or []:                   # the nation's own copy of a foreign buoy replaces it
        pairs = oe.get("buoys") or {}
        if not usable(oe):
            _note(notes, "buoy_research_recorded", "own equivalents %s: recorded only - %s" % (
                ", ".join("%s = %s" % kv for kv in sorted(pairs.items())), oe.get("status") or "no status"))
            continue
        for fk, ok in sorted(pairs.items()):
            oc = catalog.get(ok) or {}
            own = (oc.get("game_store") or "").lower()
            if not own or (stores.get(own) or {}).get("layer") not in allowed:
                _note(notes, "buoy_no_store", "%s (own equivalent of %s): no game store%s" % (ok, fk, " (%s missing)" % own if own else ""))
                continue
            for v in sorted(types):
                t = types[v]
                if v == own or t.get("withdrawn") or not _matches(v, fk, catalog):
                    continue
                y = max(_int(t.get("from")), _int(year_of(own)), _existed(oc), _int(oe.get("from")))
                if oe.get("hand_over"):                         # Brikan 2026-12-11 (Korea): the foreign buoy until the own copy takes over
                    t["replaced_from"], t["replaced_by"] = y, own
                else:
                    t["withdrawn"], t["same_as"] = True, own
                o = types.get(own)
                if o is None:
                    sy = _int(year_of(own))
                    types[own] = {"store": own, "from": y, "until": 0, "unit_mass_kg": stores[own].get("mass", 0.0),
                                  "store_year": sy, "icon": icon_of(own, sy), "researched": True}
                else:
                    o["from"] = min(_int(o.get("from")) or y, y)
                _note(notes, "buoy_own_equivalent", ("%s hands over to %s from %d: %s (%s)" % (v, own, y, oe.get("why") or "", oe.get("source") or ""))
                      if oe.get("hand_over") else "%s: %s (%s) - the Custom editor offers %s" % (v, oe.get("why") or "", oe.get("source") or "", own))
    _alm_variants(aircraft, types, stores, year_of, icon_of, notes, catalog, allowed, ruled_keys, a.get("service_from"))
    buoys["types"] = [types[k] for k in sorted(types)]
