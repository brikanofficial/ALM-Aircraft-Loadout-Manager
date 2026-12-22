"""refdata: the reference sheets' research applied to station families (Brikan 2026-12-19: "make build 2.0.5 using all the new
research, and mod updates").

Data: alm2/data/reference/ - verbatim copies of the approved files of research/airframe-config (its README, "APPLY FOR 2.0.5"):

  versions.json       {"aircraft": aircraft -> station family id -> [{store, nations {game nation: first year}, stations [...]}]}
                      versions to offer next to the family's own; a nation that is not listed does not get the version
  removals*.json      {"aircraft": aircraft -> station family id -> [{store, stations [...]}]}   versions to stop offering
  nation_years.json   {"years": aircraft -> store -> {game nation: first year}}   a nation's own later first year of a store

Rules
  * Stock loadouts are never touched (Brikan 2026-12-19, "we do not touch the stock loadouts"): a store that one of the aircraft's
    stock loadouts carries is never removed. Years only date what a player builds: version_nations and version_years are read
    for ALM's own picks ("@family|version|count"), never for a stock option, so every stock loadout loads as before - as the
    stores' own researched years do (build._option caps a stock option's year at its loadouts' dates).
  * A nation year at or before the store's own year is left out (it changes nothing).
  * One weapon, one line: a version is not added where the station family already offers the same weapon under another mod's
    file name (the same name after the prefix: usaf_aim-120a beside usn_aim-120a) - the close-up would show one name twice.
  * A removal never leaves the worse copy behind: a store that a [Prefer] line of ALM's names file ranks above a version that
    stays on the station (the stock copy of an outdated mod) stays too, so the preferred copy is still the one offered.
  * An added version must be in the scan and of the station family's [General] Type; it goes on the stations its row lists.
  * A station family left without a version leaves the station (only a family ALM added, one without a stock option).

A station family that takes any of it gets
  version_nations  [{store, only, nations [{nation, year}]}]   only = offered to these nations alone (an added version);
                                                               otherwise the listed nations get it from their own year
  version_years    [{store, year}]   an added version's earliest nation year (the plugin's "in service here from"; it also holds
                                     while the player has the nation rules switched off)
and the sheet gets `reference` with what was applied (counts, dropped families, skipped rows).

ALM2_REFERENCE=<folder> reads another folder; ALM2_REFERENCE=none switches the research off (tests of other things)."""
import json
import os

from . import config

_CACHE = {}
_DATES = {}
_PREFER = {}


def preferred(path=None):
    """The [Prefer] section of ALM's names file (config.STORE_NAMES): {store: the store ranked above it}."""
    path = path or config.STORE_NAMES
    try:
        stamp = os.stat(path).st_mtime_ns
    except OSError:
        return {}
    hit = _PREFER.get(path)
    if hit and hit[0] == stamp:
        return hit[1]
    out, section = {}, ""
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            t = line.strip()
            if not t or t.startswith((";", "#")):
                continue
            if t.startswith("[") and t.endswith("]"):
                section = t[1:-1].strip().lower()
                continue
            if section == "prefer" and "=" in t:
                key, value = t.split("=", 1)
                key, value = key.strip().lower(), value.split(";", 1)[0].strip().lower()
                if key and value:
                    out[key] = value
    _PREFER[path] = (stamp, out)
    return out


def folder():
    v = os.environ.get("ALM2_REFERENCE")
    if v is not None and v.strip().lower() == "none":
        return None
    return v or os.path.join(config.PKG, "data", "reference")


def load():
    """-> {"add": {aircraft: {family: [{store, nations, stations}]}}, "remove": {aircraft: {family: {store: {station ids}}}},
    "nation_years": {aircraft: {store: {nation: year}}}} (names lower case, nations as written)."""
    p = folder()
    files = sorted(f for f in os.listdir(p) if f.endswith(".json")) if p and os.path.isdir(p) else []
    key = (p, os.environ.get("ALM2_SHARED", ""), tuple((f, os.path.getmtime(os.path.join(p, f))) for f in files))
    if key in _CACHE:
        return _CACHE[key]
    add, rem, ny, shared = {}, {}, {}, {}
    for f in files:
        with open(os.path.join(p, f), encoding="utf-8") as fh:
            d = json.load(fh)
        if f == "versions.json":
            for ac, fams in d.get("aircraft", {}).items():
                for fid, rows in fams.items():
                    for r in rows:
                        add.setdefault(ac.lower(), {}).setdefault(fid, []).append(
                            {"store": r["store"].lower(), "nations": {n: int(y) for n, y in (r.get("nations") or {}).items()},
                             "stations": list(r.get("stations") or [])})
        elif f == "shared_airframes.json":                   # tools/shared_airframes.py; ALM2_SHARED=none leaves it out
            if os.environ.get("ALM2_SHARED", "").strip().lower() != "none":
                for ac, fams in d.get("aircraft", {}).items():
                    for fid, rows in fams.items():
                        for r in rows:
                            shared.setdefault(ac.lower(), {}).setdefault(fid, []).append(
                                {"store": r["store"].lower(), "nations": {n: int(y) for n, y in (r.get("nations") or {}).items()},
                                 "stations": list(r.get("stations") or [])})
        elif f.startswith("removals"):
            for ac, fams in d.get("aircraft", {}).items():
                for fid, rows in fams.items():
                    for r in rows:
                        rem.setdefault(ac.lower(), {}).setdefault(fid, {}).setdefault(r["store"].lower(), set()).update(
                            r.get("stations") or ["*"])
        elif f == "nation_years.json":
            for ac, sts in d.get("years", {}).items():
                for s, ns in sts.items():
                    ny.setdefault(ac.lower(), {})[s.lower()] = {n: int(y) for n, y in ns.items()}
    out = _CACHE[key] = {"add": add, "remove": rem, "nation_years": ny, "shared": shared}
    return out


def dates_for(stores):
    """One Dates per scan (for the year of a store that is in no family of the aircraft)."""
    from .dates import Dates
    k = id(stores)
    if k not in _DATES:
        _DATES.clear()
        _DATES[k] = Dates(stores=stores)
    return _DATES[k]


def version_record(store, stores):
    """The sheet family row of an added version no family of the aircraft holds (as families.build_families writes them)."""
    from .families import version_label
    s = stores[store]
    y, src = dates_for(stores).year(store)
    rnd = stores.get(s["round"]) if s.get("round") else None
    n_att = len(s["attachments"]) if rnd else 0
    return {"store": store, "label": version_label(store), "type": s["type"], "year": y, "year_source": src,
            "unit_mass_kg": round(s["mass"] + (n_att * rnd["mass"] if rnd else 0.0), 1), "layer": s["layer"]}


def _family_name(f, default):
    """The station family's display name for a new default version (a cleared-counts alias keeps its suffix)."""
    base = default.split("_", 1)[-1].upper() if "_" in default else default.upper()
    old = f.get("name") or ""
    i = old.find(" (cleared ")
    return base + (old[i:] if i >= 0 else "")


def apply(ac, stations, stores, stock_stores, year_of):
    """Applies the research to the station families of one aircraft (in place) -> the log, or None when there is none for it.
    stock_stores: every store a stock loadout of the aircraft carries (a rack's rounds for a rack container).
    year_of(store) -> the store's year (the families' version year)."""
    data = load()
    name = ac["name"].lower()
    add, rem, ny = data["add"].get(name, {}), data["remove"].get(name, {}), data["nation_years"].get(name, {})
    shared = data.get("shared", {}).get(name, {})
    if not (add or rem or ny or shared):
        return None
    log = {"added": [], "removed": [], "families_dropped": [], "nation_years": [], "stock_kept": [], "skipped": [], "shared": []}
    met = set()
    from .families import version_label
    prefer = preferred()
    for st in stations:
        keep = []
        for f in st.get("families", []):
            fid = f["family"]
            vers = list(f["versions"])                       # its own list: a cleared-counts alias shares its family's
            vn = {}
            for e in add.get(fid, ()):
                s = e["store"]
                if e["stations"] and st["id"] not in e["stations"]:
                    continue
                met.add((fid, s, st["id"]))
                if s in vers:
                    continue                                  # offered here already (to every nation)
                rec = stores.get(s)
                if rec is None:
                    log["skipped"].append({"station": st["id"], "family": fid, "store": s, "why": "not in the scan"})
                    continue
                if f.get("type") and rec["type"] != f["type"]:
                    log["skipped"].append({"station": st["id"], "family": fid, "store": s,
                                           "why": "type %s on a %s family" % (rec["type"], f["type"])})
                    continue
                twin = next((x for x in vers if version_label(x) == version_label(s)), None)
                if twin:
                    log["skipped"].append({"station": st["id"], "family": fid, "store": s, "why": "same weapon already offered as " + twin})
                    continue
                y = year_of(s)
                i = next((k for k, x in enumerate(vers) if year_of(x) > y), len(vers))    # the list stays in year order
                vers.insert(i, s)
                if e["nations"]:
                    vn[s] = (True, dict(e["nations"]))
                log["added"].append({"station": st["id"], "family": fid, "store": s})
            for s, where in sorted(rem.get(fid, {}).items()):
                if not ("*" in where or st["id"] in where):
                    continue
                met.add((fid, "-" + s, st["id"]))
                if s not in vers:
                    log["skipped"].append({"station": st["id"], "family": fid, "store": s, "why": "removal: not offered here"})
                    continue
                if s in stock_stores:                         # a stock loadout of this aircraft carries it: it stays
                    log["stock_kept"].append({"station": st["id"], "family": fid, "store": s})
                    continue
                vers.remove(s)
                vn.pop(s, None)
                log["removed"].append({"station": st["id"], "family": fid, "store": s})
            for low in [x for x in vers if prefer.get(x) and prefer[x] not in vers]:     # its preferred copy was just removed
                top = prefer[low]
                gone = next((r for r in log["removed"] if r == {"station": st["id"], "family": fid, "store": top}), None)
                if gone is not None and top in f["versions"]:
                    log["removed"].remove(gone)
                    vers.insert(min(f["versions"].index(top), len(vers)), top)
                    log["skipped"].append({"station": st["id"], "family": fid, "store": top,
                                           "why": "removal: preferred to %s, which stays" % low})
            # shared airframes (tools/shared_airframes.py): what another operator's sheet of this airframe offers, as versions
            # only for that operator's nations - after the removals, which say what THIS aircraft's nations had
            for e in shared.get(fid, ()):
                s = e["store"]
                if (e["stations"] and st["id"] not in e["stations"]) or not e["nations"]:
                    continue
                if s in vers:
                    if s in vn and vn[s][0]:                  # an added version: the lending operators get it too
                        vn[s] = (True, dict(e["nations"], **vn[s][1]))
                    continue
                rec = stores.get(s)
                if rec is None or (f.get("type") and rec["type"] != f["type"]):
                    continue
                if any(version_label(x) == version_label(s) for x in vers) or any(version_label(x) == version_label(s) for g in st["families"] if g is not f for x in g["versions"]):
                    continue                                  # the same weapon under another file name, in any family of the station
                y = year_of(s)
                vers.insert(next((k for k, x in enumerate(vers) if year_of(x) > y), len(vers)), s)
                vn[s] = (True, dict(e["nations"]))
                log["shared"].append({"station": st["id"], "family": fid, "store": s})
            if not vers:
                if f.get("options"):                          # never: a stock option's store is in stock_stores
                    vers = list(f["versions"])
                else:
                    log["families_dropped"].append({"station": st["id"], "family": fid})
                    continue
            for s in vers:
                if s in vn or not ny.get(s):
                    continue
                own = year_of(s)
                years = {n: y for n, y in ny[s].items() if y > own}
                if years:
                    vn[s] = (False, years)
                    log["nation_years"].append({"station": st["id"], "family": fid, "store": s})
            f["versions"] = vers
            if f.get("default") not in vers:
                f["default"] = vers[0]
                f["name"] = _family_name(f, vers[0])
            if vn:
                f["version_nations"] = [{"store": s, "only": only, "nations": [{"nation": n, "year": y} for n, y in sorted(d.items())]}
                                        for s, (only, d) in sorted(vn.items())]
                vy = [{"store": s, "year": min(d.values())} for s, (only, d) in sorted(vn.items()) if only and min(d.values()) > 0]
                if vy:
                    f["version_years"] = vy
            keep.append(f)
        st["families"] = keep
    for fid, rows in sorted(add.items()):                     # rows whose station family is not on the aircraft (any more)
        for e in rows:
            for sid in e["stations"]:
                if (fid, e["store"], sid) not in met:
                    log["skipped"].append({"station": sid, "family": fid, "store": e["store"], "why": "no such station family"})
    for fid, rows in sorted(rem.items()):
        for s, where in sorted(rows.items()):
            for sid in sorted(where - {"*"}):
                if (fid, "-" + s, sid) not in met:
                    log["skipped"].append({"station": sid, "family": fid, "store": s, "why": "removal: no such station family"})
    return log


def summary(log):
    """The sheet's `reference` record of an apply log (None -> None)."""
    if not log or not any(log.values()):
        return None
    return {"added": len(log["added"]), "removed": len(log["removed"]), "nation_years": len(log["nation_years"]),
            "families_dropped": log["families_dropped"], "stock_kept": log["stock_kept"], "skipped": log["skipped"],
            **({"shared": len(log["shared"])} if log.get("shared") else {})}
