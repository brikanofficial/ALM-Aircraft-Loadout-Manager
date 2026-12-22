"""counts_solver: the per-aircraft Solver; its methods come from counts_fit, counts_candidates and counts_strict (moved verbatim, Task 4 split)."""

import itertools

import numpy as np

from . import almracks, beamswap, pylons, charts, config, geo, mesh, rackrules
from .counts_common import (BAY_FIT_M, FLOAT_M, GEAR_TOUCH, GROUND_MIN_M, RACK_BY_COUNT, RACK_STORE_MAX_M, U, _group, _station, container_arrangement, container_place, group_arrangement, ter_drop_order, unit_of, world_points)
from .counts_sig import (alm_rack_ids, carriage_info)
from .counts_candidates import CandidatesMixin
from .counts_fit import FitMixin
from .counts_strict import StrictMixin


# ------------------------------------------------------------------ the per-aircraft solver
class Solver(FitMixin, CandidatesMixin, StrictMixin):
    def __init__(self, models, lib, ac, sheet, stores, base_racks, margin=config.MARGIN_M):
        from . import parts as parts_mod
        self.parts_mod = parts_mod
        self.models = models
        self.ac, self.sheet, self.stores, self.lib = ac, sheet, stores, lib
        self._bay_env = {}                                  # 3.7.13: bay station -> stock load envelope
        self.margin = margin
        self.rng = np.random.default_rng(4321)
        self.base_racks = base_racks
        self.by_id = {st["id"]: st for st in sheet["stations"]}
        self._parts = None
        self._af, self._stock = {}, {}
        self.geo_rows = {(r["station"], r["option"]): r for r in sheet["geometry"]["airframe"]}
        self.memo, self.pmemo = {}, {}
        self.default_hidden = {r["name"] for r in sheet["parts"] if not parts_mod.part_visible(r, {})}
        # TASK_352: how one store hangs on each pylon (carriage single rule), the USAF F-4 adapter alternative, and the pylons
        # whose rack positions build merges into them (count 1 is solved on the pylon's own game station)
        self.rack_pylon, self.carriage, self.adapters = carriage_info(ac, sheet)
        # TASK_359: the multiple bomb racks each pylon has (stock evidence) and the research rules (research/rack_research.json)
        self.st_racks = {st["id"]: rackrules.station_racks(ac, st, self.by_id.get(st["pair"]), stores) for st in sheet["stations"]}
        self.rr = {st["id"]: rackrules.rule(ac["name"], st, sheet["stations"]) for st in sheet["stations"]}
        self.allowed = {sid: rackrules.allowed(r) for sid, r in self.rr.items()}
        self.masses = {v["store"]: float(v.get("unit_mass_kg") or 0.0) for f in sheet.get("families", []) for v in f["versions"]}
        self.research_report = {"tolerance": [], "stock_over": [], "dropped": []}
        # TASK_366: loading charts (research/charts/*.json) - the chart of each station, its capacity C and the chart plan per family
        self.charts = {st["id"]: charts.station(ac["name"], st, sheet["stations"]) for st in sheet["stations"]}
        self.cap_c = {sid: charts.capacity(c, self.by_id[sid], self.by_id.get(self.by_id[sid]["pair"]), self.rr.get(sid), self.masses)
                      for sid, c in self.charts.items() if c is not None}
        self.cap_c = {k: v for k, v in self.cap_c.items() if v is not None}
        self._plans = {}
        # TASK_371: aircraft whose racks ALM models - every generated container arrangement gets the same-rack store check
        self.has_alm = bool({r for r in alm_rack_ids(ac, sheet) if almracks.container_for(r)})
        # TASK_373 (FORMAT.md 3j): ALM pylon containers on stations whose model has no pylon for bombs (research/pylons_373.json)
        self.pyl = {st["id"]: p for st in sheet["stations"] for p in [pylons.spec(ac["name"], st["id"])] if p}
        self.chart_report = {"capacity": {k: v for k, v in sorted(self.cap_c.items())}, "chart_counts": [], "not_drawn": [],
                             "recorded": [], "unmatched": []}

    # -- TASK_366 loading charts
    def plan(self, st, fam):
        """The chart plan of this family on this station ({count, rack, kind, store, rows}) or None."""
        key = (st["id"], fam["family"])
        if key not in self._plans:
            c = self.charts.get(st["id"])
            self._plans[key] = charts.family_plan(c, fam["family"], self.rr.get(st["id"])) if c is not None else None
        return self._plans[key]

    def base_cap(self, st, fam):
        """The family's cap without the chart (annotate's rule): the largest stock count here or on the mirror, the racks' capacity."""
        pair = self.by_id.get(st["pair"])
        fc = [o["family_count"] for s in (st, pair) if s is not None for o in s["options"][1:] if o.get("family") == fam["family"]]
        rc = 0
        if fam["stepper"]:
            st_r = self.st_racks.get(st["id"]) or {}
            al = self.allowed.get(st["id"])
            rc = rackrules.research_cap(al, st_r) if al is not None else rackrules.capacity(st_r)
        return max(fc + [rc, 1])

    def allowed_for(self, st, fam):
        """The research racks of the pylon plus the chart rack of this family (TASK_366: a certified / tested load hangs on its chart
        rack even where the rack research did not list it), or None (no restriction)."""
        al = self.allowed.get(st["id"])
        p = self.plan(st, fam)
        if al is None or p is None or not p["kind"]:
            return al
        k = p["kind"]
        cap_k = min(p["count"], rackrules.CAPACITY.get(k, p["count"]))
        out = {kk: dict(v, racks=list(v["racks"]), by_rack=[list(r) for r in v["by_rack"]]) for kk, v in al.items()}
        cur = out.setdefault(k, {"capacity": 0, "max_store_kg": None, "racks": [], "by_rack": []})
        cur["capacity"] = max(cur["capacity"], cap_k)
        cur["racks"].append("chart:" + p["rack"])
        cur["by_rack"].append([cap_k, None, [fam["family"]]])
        return out

    def alm_racks_for(self, st, fam, n):
        """TASK_370: [(research rack id, ALM container, kind)] that hold n of this family here - the chart rack first (up to its chart
        count), then the research racks of the pylon - with the research store limits (max_store_kg with the tolerance, families)."""
        key = (st["id"], fam["family"], n)
        memo = self.__dict__.setdefault("_almmemo", {})
        if key in memo:
            return memo[key]
        recs = (rackrules.load() or {}).get("racks") or {}
        light = min([self.masses.get(v, 0.0) for v in fam["versions"]] or [0.0])
        cand = []
        p = self.plan(st, fam)
        if p is not None and p.get("rack") and n <= p["count"]:
            rid = charts.rack_id(p["rack"], recs)
            if rid:
                rec = recs.get(rid) or {}
                cand.append((rid, rec.get("capacity"), rec.get("max_store_kg"), rec.get("families")))
        for kind, v in (self.allowed.get(st["id"]) or {}).items():
            for rid, row in zip(v.get("racks") or [], v.get("by_rack") or []):
                cand.append((rid, row[0], row[1], row[2] if len(row) > 2 else None))
        out, seen = [], set()
        for rid, cap, msk, fams in cand:
            cname = almracks.container_for(rid)
            if not cname or cname in seen or cname not in self.stores:
                continue
            if n > (almracks.capacity(rid, cap) or 0):
                continue
            if msk and light > float(msk) * (1 + rackrules.TOLERANCE) + 1e-6:
                continue
            if fams and fam["family"] not in fams:
                continue
            seen.add(cname)
            out.append((rid, cname, rackrules.drawn_kind(self.rr.get(st["id"]), rid, recs.get(rid))))
        memo[key] = out
        return out

    def subset_candidates(self, st, fam, n):
        """TASK_366 (missiles / rockets, families without the stepper): n of the family on its own stock multi-position group of this
        station (subsets in stock-frequency order), where stock carries more than n there."""
        out, seen = [], set()
        for o in sorted((o for o in st["options"][1:] if o["family"] == fam["family"] and o["family_count"] > n and o["group"]),
                        key=lambda o: -len(o["loadouts"])):
            store = [v["store"] for v in o["variants"] if v["store"]][-1]
            if unit_of(store, self.stores)[1] != 1:
                continue
            member = {"system": o["system"], "station": o["station"]}
            w, _ = _station(self.ac, member["system"], member["station"])
            g = _group(w, o["group"])
            if g is None or len(g["positions"]) <= n:
                continue
            for idx in self._subsets(st, member, g["name"], n, self._freq(st, member)):
                a = group_arrangement(w, g["name"], idx, "derived", False)
                sig = (member["system"], member["station"], g["name"], tuple(idx))
                if sig in seen:
                    continue
                seen.add(sig)
                a["_member"] = member
                a["parts_option"] = self.ref_option(st, member, a, fam["family"]) or o["id"]
                out.append(a)
        return out

    def chart_extra(self, st, fam, stock_counts):
        """TASK_366 rule 5: counts a chart adds to a family without the stepper - only where ALM already carries more than one of it
        on this station (a stock multi-position group): 1..min(chart count, stock count); otherwise the chart count is recorded only."""
        p = self.plan(st, fam)
        if p is None:
            return set()
        m = max(stock_counts or [0])
        if m <= 1:
            if p["count"] > 1:
                self.chart_report["recorded"].append({"station": st["id"], "family": fam["family"], "chart": p["count"], "rack": p["rack"],
                                                      "why": "ALM carries one of it on this station (no multi-store rail / rack in stock)"})
            return set()
        if p["count"] > m:
            self.chart_report["recorded"].append({"station": st["id"], "family": fam["family"], "chart": p["count"], "rack": p["rack"],
                                                  "why": "stock positions here hold %d" % m})
        return set(range(1, min(p["count"], m) + 1)) - set(stock_counts)

    @property
    def parts(self):
        if self._parts is None:
            self._parts = geo.assemble(self.models, self.ac, keep_optional=True)
            bsr = beamswap.rule(self.ac["name"])
            if bsr:
                self._parts = beamswap.split_parts(self._parts, bsr)    # FORMAT.md 3n: "<part>:beam" hidden where a rack replaces it
        return self._parts

    def af_for(self, st):
        """Airframe samples around one station only (a whole airliner sampled at 2 cm is slow)."""
        from .check import Airframe
        p = np.asarray(st["pos_m"], float)
        for center, af in self._af.values():                 # stations close together share one sampled region
            if (np.abs(p - center) <= np.array([1.2, 1.2, 2.0])).all():
                return af
        af = Airframe(self.parts, config.SAMPLE_M)
        af.set_region(p - np.array([2.7, 2.7, 4.5]), p + np.array([2.7, 2.7, 4.5]))
        self._af[st["id"]] = (p, af)
        return af

    def stock_insts(self, sid):
        """{option id: [instances of its first store]} for one station (lazy)."""
        if sid not in self._stock:
            from .check import build_instances
            sub = {"stations": [self.by_id[sid]]}
            self._stock[sid] = {oid: (per[0][1] if per else []) for (_, oid), per in build_instances(self.lib, self.ac, sub).items()}
        return self._stock[sid]

    # -- placed geometry
    def instances(self, st_id, arr, store):
        st = self.by_id[st_id]
        ups = arr.get("unit_positions_by_store")
        if ups and store in ups:                            # TASK_373: per-store attachment (pylon single-store container)
            arr = dict(arr, unit_positions=ups[store])
        m = st["members"][0] if not arr.get("_member") else arr["_member"]
        w, gst = _station(self.ac, m["system"], m["station"])
        st_up = mesh.euler(gst["rotation"]) @ np.array([0.0, 1.0, 0.0])
        out = []
        if arr["mount"] == "container":
            c = self.stores.get(arr["container"])
            g = self.lib.get(arr["container"])
            gr = self.lib.get(store)
            base, rot = container_place(gst, arr)
            pieces = []
            if g is not None:
                pieces.append(geo._place(arr["container"], g, mesh.euler(rot), base * U))
            if gr is not None:
                for p, r in world_points(gst, arr):
                    pieces.append(geo._place(store, gr, mesh.euler(r), p * U))
            if pieces:
                out.append(self._inst(pieces, rot, base, st_up, ("C", arr["container"], tuple(arr["attachments"]), store,
                                                                 tuple(np.round(base, 5)))))
            return out
        g = self.lib.get(store)
        if g is None:
            return out
        for p, r in world_points(gst, arr):
            pc = geo._place(store, g, mesh.euler(r), p * U)
            out.append(self._inst([pc], r, p, st_up, ("G", store, tuple(np.round(p, 5)), tuple(np.round(r, 3)))))
        return out

    def _inst(self, pieces, rot, pos, st_up, key):
        R = mesh.euler(rot)
        inst = {"pieces": pieces, "up": R @ np.array([0.0, 1.0, 0.0]), "pos": np.asarray(pos, float) * U,
                "station_up": st_up, "axis": R @ np.array([0.0, 0.0, 1.0]), "key": key}
        lo = np.min([p["pts"].min(axis=0) for p in pieces], axis=0)
        hi = np.max([p["pts"].max(axis=0) for p in pieces], axis=0)
        inst["box"] = (lo, hi)
        return inst

    def bay_envelope(self, st_id):
        """3.7.13: (lo, hi) m of every stock load of this bay station (all its stock groups with their stores), or None."""
        if st_id in self._bay_env:
            return self._bay_env[st_id]
        st, los, his = self.by_id[st_id], [], []
        for o in st["options"][1:]:
            store = next((v["store"] for v in o["variants"] if v["store"]), "")
            if not o["group"] or not store:
                continue
            w, _ = _station(self.ac, o["system"], o["station"])
            g = _group(w, o["group"])
            if g is None:
                continue
            a = group_arrangement(w, g["name"], list(range(len(g["positions"]))), "stock", True)
            a["_member"] = {"system": o["system"], "station": o["station"]}
            for inst in self.instances(st_id, a, store):
                los.append(inst["box"][0]); his.append(inst["box"][1])
        m = st["members"][0]
        _, gst = _station(self.ac, m["system"], m["station"])
        base = np.asarray(gst["position"], float) * U
        for r in (self.charts.get(st_id) or {}).get("cleared", []):     # a researched layout's own bay space (station-local m)
            sp = (r.get("layout") or {}).get("space")
            if sp:
                los.append(base + np.asarray(sp[0], float)); his.append(base + np.asarray(sp[1], float))
        self._bay_env[st_id] = (np.min(los, axis=0), np.max(his, axis=0)) if los else None
        return self._bay_env[st_id]

    def hidden_for(self, st_id, arr):
        pick = dict(arr, count=len(arr["unit_positions"]) or 1)
        picks = {st_id: pick}
        picks.update(arr.get("_extra_picks") or {})        # TASK_359: rack positions modeled as stations show their rack parts
        hid = {r["name"] for r in self.sheet["parts"] if not self.parts_mod.part_visible(r, picks)} | set(arr.get("parts_hide") or ())
        bsr = beamswap.rule(self.ac["name"])
        if bsr and bsr["part"] in hid:
            hid.add(beamswap.beam_name(bsr["part"]))           # FORMAT.md 3n: the beam goes with its part
        return hid

    # -- evaluation of one arrangement for a set of versions
    def evaluate(self, st_id, arr, versions, baseline):
        from .check import check_instance, pair_distance, SECTOR_COS, HIT_DEPTH
        st = self.by_id[st_id]
        res = {"status": "ok", "airframe": "ok", "gear_m": -999.0, "gap_m": -999.0, "self_m": -999.0, "fails": []}
        if st["bay"] and (not arr.get("bay_layout") or not self.parts):
            res.update(status="exempt-bay", airframe="exempt-bay")
            return res
        if st["bay"]:                                       # 3.7.13: a researched bay layout stays inside the bay space the aircraft's own
            env = self.bay_envelope(st_id)                  # stock bay loads take (+ BAY_FIT_M) - bay models are not hollow, so the
            for store in (arr.get("_versions") or versions):   # airframe test hits stock loads too
                for inst in self.instances(st_id, arr, store):
                    lo, hi = inst["box"]
                    if env is None or (lo < env[0] - BAY_FIT_M).any() or (hi > env[1] + BAY_FIT_M).any():
                        res.update(status="hit", airframe="hit")
                        res["fails"].append("outside_bay")
                        return res
            res.update(status="ok", airframe="bay-fit")
            return res
        if not self.parts:
            res.update(status="unchecked", airframe="no-airframe")
            return res
        hidden = self.hidden_for(st_id, arr)
        af = self.af_for(st)
        body_idx, gear_idx = af.select("body", hidden), af.select("gear", hidden)
        recessed = st["carriage"].lower() in ("semirecessed", "conformal", "tangential")
        worst = 0
        rank = {"ok": 0, "close": 1, "hit": 2}
        any_inst = False
        # TASK_370: an ALM rack must itself reach the visible airframe (FLOAT_M) - the check below measures rack + stores together,
        # so a rack could hang free while one of its stores touches the airframe or the gear (review renders, Mirage 2000D / Su-24KM)
        alm_rack = arr["mount"] == "container" and bool((self.stores.get(arr["container"]) or {}).get("alm_rack")) \
            and self.lib.get(arr["container"]) is not None
        is_alm = alm_rack                                   # TASK_371: same-rack stores and ground clearance (ALM racks)
        same_rack = arr["mount"] == "container" and arr.get("source") != "stock" and (is_alm or self.has_alm)
        for store in versions:
            insts = self.instances(st_id, arr, store)
            if not insts:
                continue
            any_inst = True
            if alm_rack:
                inst = insts[0]
                rk = ("R", arr["container"], inst["key"][-1], tuple(body_idx), tuple(gear_idx))
                if rk not in self.memo:
                    self.memo[rk] = check_instance(af, dict(inst, pieces=[inst["pieces"][0]]), body_idx, gear_idx, self.margin,
                                                   self.rng, 0.0 if recessed else SECTOR_COS)
                rg = self.memo[rk]["gap_m"]
                if rg is None or rg > FLOAT_M:
                    res["fails"].append("floating")
                alm_rack = False
            for inst in insts:
                k = (inst["key"], tuple(body_idx), tuple(gear_idx))
                if k not in self.memo:
                    self.memo[k] = check_instance(af, inst, body_idx, gear_idx, self.margin, self.rng,
                                                  0.0 if recessed else SECTOR_COS)
                r = self.memo[k]
                stt = "ok" if (recessed and r["status"] == "close") else r["status"]
                if rank[stt] > worst:
                    worst = rank[stt]
                    res["airframe"] = stt
                if r["gear_m"] is not None:
                    res["gear_m"] = r["gear_m"] if res["gear_m"] == -999.0 else min(res["gear_m"], r["gear_m"])
                if r["gap_m"] is None or r["gap_m"] > FLOAT_M:
                    res["fails"].append("floating")
                else:
                    res["gap_m"] = round(r["gap_m"], 3) if res["gap_m"] == -999.0 else min(res["gap_m"], round(r["gap_m"], 3))
            if same_rack:
                rx = self.alm_rack_extra(st, arr, store, insts[0])
                if rx["contacts"]:
                    res["fails"].append("rack-overlap")
                if rx["self_m"] is not None:
                    res["self_m"] = rx["self_m"] if res["self_m"] == -999.0 else min(res["self_m"], rx["self_m"])
                if rx.get("rack_store_m") is not None:          # TASK_373: pylon container vs its own store
                    res["rack_store_m"] = rx["rack_store_m"] if res.get("rack_store_m") is None else min(res["rack_store_m"], rx["rack_store_m"])
                    if rx["rack_store_m"] < -RACK_STORE_MAX_M:
                        res["fails"].append("rack-store")
                if is_alm and rx["ground_m"] is not None:
                    res["ground_m"] = rx["ground_m"] if res.get("ground_m") is None else min(res["ground_m"], rx["ground_m"])
                    sg = self.stock_ground(st)
                    if rx["ground_m"] < GROUND_MIN_M and (sg is None or rx["ground_m"] < sg - 0.02):
                        res["fails"].append("ground")
            for a, b in itertools.combinations(insts, 2):
                if (a["box"][0] > b["box"][1] + self.margin).any() or (b["box"][0] > a["box"][1] + self.margin).any():
                    continue
                pk = (a["key"], b["key"])
                if pk not in self.pmemo:
                    self.pmemo[pk] = pair_distance(a, b, self.margin, self.rng)
                pr = self.pmemo[pk]
                if pr:
                    v = -pr[2] if pr[0] == "overlap" else pr[1]
                    res["self_m"] = v if res["self_m"] == -999.0 else min(res["self_m"], v)
        if not any_inst:
            res.update(status="no-mesh", airframe="no-mesh")
            return res
        if res["airframe"] == "hit" and not baseline["hit"]:
            res["fails"].append("hit")
        if res["gear_m"] != -999.0 and res["gear_m"] <= GEAR_TOUCH and not (baseline["gear_m"] is not None and baseline["gear_m"] <= GEAR_TOUCH):
            res["fails"].append("gear")
        if res["self_m"] != -999.0 and res["self_m"] <= -HIT_DEPTH and not (baseline["self_m"] is not None and baseline["self_m"] <= res["self_m"] + 0.01):
            res["fails"].append("self-overlap")
        res["fails"] = sorted(set(res["fails"]))
        res["status"] = res["fails"][0] if res["fails"] else res["airframe"]
        return res

    # -- one station x family
    def solve(self, st, fam, mirrored_from=None):
        entries = []
        versions = self.versions_for(fam) if not st["bay"] else []
        base = self.baseline(st, fam)
        cap = fam["cap"]
        mc = (self.carriage.get(st["id"]) or {}).get("max_count") or 0
        if mc:
            cap = min(cap, mc)                              # TASK_352: research limit (USN F-4 inboard: TER only, no MER)
        plan = self.plan(st, fam)
        if plan is not None and fam["stepper"]:
            cap = max(cap, plan["count"])                   # TASK_366: chart first
        al = self.allowed_for(st, fam)
        stock_counts = sorted({o["family_count"] for o in st["options"][1:] if o["id"] in fam["options"]})
        counts = range(1, cap + 1) if fam["stepper"] else sorted(set(stock_counts) | self.chart_extra(st, fam, stock_counts))
        new_family = not fam["options"]                     # TASK_366 CHART_NEW_FAMILY
        if new_family and not fam["stepper"]:
            counts = [1] if plan is not None else []
        for n in counts:
            if new_family and not fam["stepper"]:
                own = self.candidates(st, fam, 1)           # one missile / pod on the pylon or a one-position group
            elif not fam["stepper"] and n not in stock_counts:
                own = self.subset_candidates(st, fam, n)    # TASK_366 rule 5: a smaller count on the family's own stock group
            else:
                own = self.candidates(st, fam, n)
            if not fam["stepper"] and n in stock_counts:
                own = [a for a in own if a["source"] == "stock"][:1]
            cands = list(own)
            if mirrored_from is not None:
                src = next((e for e in mirrored_from if e["count"] == n), None)
                if src is not None and src.get("_arr") is not None:
                    m = self.mirror(self.by_id[st["pair"]], src["_arr"], st)
                    if m is not None and m["mount"] == "container" and m["attachments"] and \
                            self.unusable_locks(st, fam, self._rack_id_of(m)) & {i - 1 for i in m["attachments"]}:
                        m = None                            # TASK_375: the mirror uses a lock research rules out on this station
                    if m is not None:
                        # stock of this size and rack on this side first, then the mirror of the pair's choice
                        pref = RACK_BY_COUNT.get(n)
                        k = 0
                        while k < len(cands) and cands[k]["source"] == "stock" and (cands[k]["rack"] or "none") in (pref, "other"):
                            k += 1
                        cands.insert(k, m)
            chosen, best, tried, failed = None, None, 0, []
            rack_full = False                               # TASK_371: an ALM rack candidate failed 'rack-overlap'
            for a in cands:
                tried += 1
                if a["source"] == "stock" and a.get("_stock") is not None:
                    chosen = (a, self.stock_geometry(st, a["_stock"]), True)
                    break
                if rack_full and a["source"] == "base_container":
                    # the nation's own rack (ALM model) cannot hold n of these stores without them intersecting: the base-game
                    # US TER / MER stand-in does not stand in for it (MBD3-U6-68: FAB-250 M-62 three per rack, on locks 1, 4, 6)
                    failed.append({"source": a["source"], "status": "rack-geometry"})
                    continue
                if not self.parts and not st["bay"] and a["source"] in ("station_point", "base_container", "mirror"):
                    failed.append({"source": a["source"], "status": "unchecked"})
                    continue
                g = self.evaluate(st["id"], a, versions, base)
                if not g["fails"]:
                    chosen = (a, g, True)
                    break
                if a["source"] == "alm_rack" and "rack-overlap" in g["fails"]:
                    rack_full = True
                failed.append({"source": a["source"], "status": g["status"]})
                if best is None or len(g["fails"]) < len(best[1]["fails"]):
                    best = (a, g, False)
            chosen = chosen or best
            if chosen is None:
                continue
            a, g, ok = chosen
            stock_ids = [o["id"] for o in st["options"][1:] if o["id"] in fam["options"] and o["family_count"] == n]
            # a mirrored arrangement that equals a stock option of this station is that stock option
            if not a["option"] and a["mount"] == "group" and not a["in_memory"]:
                for o in st["options"][1:]:
                    if o["id"] in stock_ids and o["group"].lower() == a["group"].lower() and o["system"] == a["_member"]["system"] \
                            and o["station"] == a["_member"]["station"]:
                        a["option"] = o["id"]
                        a["source"] = "stock"
                        break
            is_stock = a["source"] == "stock" and bool(a["option"])
            ent = {"count": n, "_arr": a, "geometry": dict(g, tried=tried, failed=failed[:6]), "offered": bool(ok),
                   "stock_options": stock_ids, "versions_checked": versions}
            if fam["stepper"] and not st["bay"]:
                self._weight(st, fam, n, ent, is_stock or bool(stock_ids), al)
                self._store_limit(st, fam, n, ent, is_stock or bool(stock_ids))
            # TASK_352: the USAF F-4 adapter alternative of one store (the plugin uses it while a rail station of the pylon is loaded)
            spec = self.adapters.get(st["id"])
            if n == 1 and spec and fam["stepper"] and (a["group"] or "").lower() != spec["group"].lower():
                member = self._member(st, fam)
                w, _ = _station(self.ac, member["system"], member["station"])
                if _group(w, spec["group"]) is not None:
                    a2 = group_arrangement(w, spec["group"], [0], "stock_group", True)
                    a2["_member"] = member
                    a2["parts_option"] = self.ref_option(st, member, a2, fam["family"])
                    g2 = self.evaluate(st["id"], a2, versions, base)
                    ent["adapter"] = {"_arr": a2, "geometry": dict(g2, tried=1, failed=[]), "offered": not g2["fails"], "when": spec["when"]}
            # TASK_359 research adapter_with_aim9: the model's TER hangs on the Special Weapons Adapter (the arrangement while the
            # pylon's rails are loaded); without AIM-9s the TER mounts directly on the pylon's own rack - the base-game TER at
            # the station point (the model's TER and adapter are hidden by the part rules, carriage.research_part_conditions)
            td = (self.carriage.get(st["id"]) or {}).get("ter_direct")
            if n >= 2 and td and fam["stepper"] and a["rack"] == "TER" and a["mount"] == "group" and ent["offered"]:
                member = self._member(st, fam)
                for c in self.ter_layouts(fam["versions"]):
                    k = len(c["attachments"])
                    if n > k:
                        continue
                    order = ter_drop_order(c["attachments"], st["side"])
                    a3 = container_arrangement(c, sorted(order[:n]), "base_container")
                    a3["_member"] = member
                    a3["parts_option"] = ""
                    g3 = self.evaluate(st["id"], a3, versions, base)
                    if not g3["fails"]:
                        if td["adapter"]:
                            ent["adapter"] = {"_arr": a, "geometry": ent["geometry"], "offered": True, "when": td["when"]}
                        ent["_arr"] = a3
                        ent["geometry"] = dict(g3, tried=1, failed=[])
                        break
            entries.append(ent)
        if plan is not None:                                # TASK_366: chart counts no arrangement could draw (rack / geometry / clash)
            top = plan["count"] if fam["stepper"] else min(plan["count"], max(stock_counts or [0]))
            off = {e["count"] for e in entries if e["offered"]}
            miss = [k for k in range(1, top + 1) if k not in off and (fam["stepper"] or max(stock_counts or [0]) > 1)]
            if miss:
                why = sorted({e["geometry"]["status"] for e in entries if e["count"] in miss}) or ["no arrangement on the chart rack"]
                self.chart_report["not_drawn"].append({"station": st["id"], "family": fam["family"], "chart": plan["count"],
                                                       "rack": plan["rack"], "kind": plan["kind"], "missing": miss, "why": why})
        return entries
