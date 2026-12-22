"""counts_strict: the strict clear / weight / store-limit methods of the Solver (moved verbatim, Task 4 split)."""

import numpy as np

from . import almracks, charts, geo, rackrules
from .counts_common import (MAX_VERSIONS_CHECKED)


class StrictMixin:

    # -- versions measured for a family on a station
    def versions_for(self, fam):
        from .check import geo_key
        out, keys = [], set()
        vs = [fam["default"]] + [v for v in fam["versions"] if v != fam["default"]]
        vols = []
        for v in vs:
            g = self.lib.get(v)
            if g is None:
                continue
            ext = g["pts"].max(axis=0) - g["pts"].min(axis=0)
            vols.append((v == fam["default"], float(np.prod(ext)), v))
        for _, _, v in sorted(vols, key=lambda t: (not t[0], -t[1], t[2])):
            k = geo_key(self.stores, v)
            if k in keys:
                continue
            keys.add(k)
            out.append(v)
            if len(out) >= MAX_VERSIONS_CHECKED:
                break
        return out

    def baseline(self, st, fam):
        rows = [self.geo_rows.get((st["id"], oid)) for oid in fam["options"]]
        rows = [r for r in rows if r]
        g = [r["gear_m"] for r in rows if r["gear_m"] != -999.0]
        s = [r["group_m"] for r in rows if r["group_m"] != -999.0]
        return {"hit": any(r["status"] == "hit" for r in rows), "gear_m": min(g) if g else None, "self_m": min(s) if s else None}

    def stock_geometry(self, st, o):
        r = self.geo_rows.get((st["id"], o["id"]))
        if not r:
            return {"status": "exempt-bay" if st["bay"] else "unchecked", "airframe": "", "gear_m": -999.0, "gap_m": -999.0,
                    "self_m": -999.0, "fails": []}
        return {"status": r["status"], "airframe": r["status"], "gear_m": r["gear_m"], "gap_m": r["gap_m"],
                "self_m": r["group_m"], "fails": []}

    # -- TASK_359 research weight limits
    def _weight(self, st, fam, n, ent, stock, al):
        """The pylon's max_kg (count x store mass) and the rack's max_store_kg, with the lead's 5 % tolerance (game masses run above
        nominal), on GENERATED loads only: a count a stock loadout uses here is never removed (reported when over).  All versions
        over -> not offered; some over -> `over_max_kg` (the plugin refuses those versions at this count)."""
        rr = self.rr.get(st["id"])
        mk = rackrules.max_kg(rr)
        spec_r = (al or {}).get(ent["_arr"]["rack"] or "") if al is not None else None
        msk = spec_r.get("max_store_kg") if spec_r else None
        cs = self.cap_c.get(st["id"])
        if cs is not None:                                 # TASK_366: a charted station
            p = self.plan(st, fam)
            if p is not None and n <= p["count"]:
                if not stock:                              # chart first: a certified / tested count is offered whatever the weight rule says
                    self.chart_report["chart_counts"].append({"station": st["id"], "family": fam["family"], "count": n, "rack": p["rack"]})
                return
            rk = ent["_arr"]["rack"] or ""
            # the weight-based count: C without the rack (the chart's rack mass when it gives one) / store mass
            mk = charts.stores_limit(cs, charts.rack_mass(self.charts.get(st["id"]), rk, rr) if rk else 0.0)
        if not mk and not msk:
            return
        over, close = rackrules.weigh(n, fam["versions"], self.masses, mk, msk)
        rep = self.research_report
        what = "%s %s x%d" % (st["id"], fam["family"], n)
        if stock:
            if over or close:
                rep["stock_over"].append({"station": st["id"], "family": fam["family"], "count": n, "versions": sorted(over + close),
                                          "max_kg": mk, "max_store_kg": msk})
            return
        if over and len(over) >= len(fam["versions"]):
            if ent["offered"]:
                ent["offered"] = False
                ent["geometry"] = dict(ent["geometry"], status="max_kg")
                ent["geometry"]["failed"] = (ent["geometry"].get("failed") or [])[:5] + [{"source": "chart" if cs is not None else "research",
                    "status": "max_kg: %d x %.0f kg over the %s %s" % (n, min(self.masses.get(v, 0.0) for v in fam["versions"]),
                                                                    "charted station capacity" if cs is not None else "researched",
                                                                    rackrules.limit_text(mk, msk))}]
                rep["dropped"].append(what)
            return
        if over:
            ent["over_max_kg"] = sorted(over)
        if close and ent["offered"]:
            rep["tolerance"].append({"station": st["id"], "family": fam["family"], "count": n, "versions": sorted(close),
                                     "max_kg": mk, "max_store_kg": msk})

    # -- TASK_375: exact clears for a stock count drawn on an ALM rack by a station entry of racks.json stock_counts_on_rack
    def strict_entry(self, sid, a):
        """The arrangement hangs on an ALM rack that payload/racks.json `stock_counts_on_rack` lists for this station ("<aircraft>:<station>",
        Su-24 side fuselage points): its clears use the exact triangle test (as the same-rack check, geo.tri_contacts) for every version
        of both loads - the rack replaces the stock carriage whose stock conflicts no longer apply (Picking.Matches needs a ready value)."""
        return a.get("mount") == "container" and bool((self.stores.get(a.get("container")) or {}).get("alm_rack")) \
            and almracks.station_listed(self.ac["name"], a.get("container"), sid)

    def _all_insts(self, sid, a, versions):
        return [i for v in versions for i in self.instances(sid, a, v)]

    @staticmethod
    def _tri_hit(ia, ib):
        for x in ia:
            for y in ib:
                if (x["box"][0] > y["box"][1]).any() or (y["box"][0] > x["box"][1]).any():
                    continue
                for p in x["pieces"]:
                    for q in y["pieces"]:
                        if geo.tri_contacts(p["tris"], q["tris"])[0]:
                            return True
        return False

    def strict_clears(self, sid, a, versions):
        """TASK_375 (strict_entry): stock options of other stations that any version of this load touches, any version of theirs (the
        family's versions on that station, else the option's own stores), exact triangle test -> [(station, option)]."""
        from .check import build_instances
        if not self.strict_entry(sid, a) or self.by_id[sid]["bay"] or not self.parts:
            return []
        mine = self._all_insts(sid, a, versions)
        if not mine:
            return []
        lo = np.min([i["box"][0] for i in mine], axis=0)
        hi = np.max([i["box"][1] for i in mine], axis=0)
        p0 = np.asarray(self.by_id[sid]["pos_m"], float)
        out = set()
        memo = self.__dict__.setdefault("_strictmemo", {})
        for oid_st, other in self.by_id.items():
            if oid_st == sid or other["bay"] or other["kind"] == "buoy" or np.abs(np.asarray(other["pos_m"]) - p0).max() > 6.0:
                continue
            fams = {f["family"]: f for f in other["families"]}
            for o in other["options"][1:]:
                k = (oid_st, o["id"])
                if k not in memo:
                    vers = list((fams.get(o["family"]) or {}).get("versions") or [])
                    oo = dict(o, variants=[{"store": v} for v in vers] or o["variants"])
                    per = build_instances(self.lib, self.ac, {"stations": [dict(other, options=[None, oo])]}).get(k) or []
                    memo[k] = [i for _, ii in per for i in ii]
                ii = memo[k]
                if not ii:
                    continue
                if np.min([i["box"][0] for i in ii], axis=0).__gt__(hi).any() or np.max([i["box"][1] for i in ii], axis=0).__lt__(lo).any():
                    continue
                if self._tri_hit(mine, ii):
                    out.add(k)
        return sorted(out)

    # -- TASK_375 research: rack locks a station cannot use
    def unusable_locks(self, st, fam, rid):
        """rack_research.json `store_limits` row `rack_locks_unusable` (FORMAT.md 3l): 1-based lock numbers of the row's `rack` that this
        station does not use for the row's family (Su-24 side fuselage points: the MBD3-U6-68's inner side frame faces the centerline
        holder's bomb and the other side point's rack) -> 0-based attachment indices; empty for any other rack, family or station."""
        if not rid:
            return set()
        lim = rackrules.store_limit(self.ac["name"], st, fam["family"], self.sheet["stations"])
        if not lim or lim.get("rack") != rid:
            return set()
        return {int(k) - 1 for k in (lim.get("rack_locks_unusable") or ())}

    def _rack_id_of(self, a):
        """the research rack id an ALM rack arrangement draws (its own, else the container's first in payload/racks.json)."""
        if a.get("rack_id"):
            return a["rack_id"]
        ids = (almracks.table().get(a.get("container") or "") or {}).get("rack_ids") or []
        return ids[0] if ids else ""

    # -- TASK_372b research store limits
    def _store_limit(self, st, fam, n, ent, stock):
        """rack_research.json `store_limits` (rackrules.store_limit): the documented most of this family's store on this station (the
        variant the game's store is). A generated count above it is not offered (status `store_limit`); a stock count is never removed
        (reported as `store_limit_stock`)."""
        lim = rackrules.store_limit(self.ac["name"], st, fam["family"], self.sheet["stations"])
        if lim is None or n <= int(lim["count"]):
            return
        rep = self.research_report
        what = {"station": st["id"], "family": fam["family"], "count": n, "limit": int(lim["count"]), "store": lim.get("store", ""),
                "source": lim.get("source", "")}
        if stock and not lim.get("drop_stock"):
            rep.setdefault("store_limit_stock", []).append(what)
            return
        if stock:                                       # FORMAT.md 3m: a row with drop_stock takes an undocumented stock count out of
            rep.setdefault("store_limit_stock_dropped", []).append(what)   # the stepper (the stock loadout itself still loads it)
        if ent["offered"]:
            ent["offered"] = False
            ent["geometry"] = dict(ent["geometry"], status="store_limit")
            ent["geometry"]["failed"] = (ent["geometry"].get("failed") or [])[:5] + [{"source": "research",
                "status": "store_limit: %d per pylon documented for %s (%s)" % (int(lim["count"]), lim.get("store") or fam["family"],
                                                                               lim.get("source", ""))}]
            rep.setdefault("store_limit", []).append(what)
