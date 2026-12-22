"""counts_candidates: the candidate arrangement and mirror methods of the Solver (moved verbatim, Task 4 split)."""

import itertools
import json

import numpy as np

from . import almracks, beamswap, geo, mesh, rackrules
from .families import BOMB_TYPES
from .counts_common import (MAX_SUBSETS, RACK_BY_COUNT, RACK_MESH, SAME_M, U, _arr, _group, _mirror_rot, _station, container_arrangement, group_arrangement, place_by_group, rack_of_group, ter_drop_order, unit_of, world_points)


class CandidatesMixin:

    def _freq(self, st, member):
        """Stock-frequency of placed positions on this station (and mirrored from its pair): [(point m, weight)]."""
        pts = []
        for s, flip in ((st, False), (self.by_id.get(st["pair"]), True)):
            if s is None:
                continue
            for o in s["options"][1:]:
                if not o["group"]:
                    continue
                for p, _ in geo.placements(self.ac, o["system"], o["station"], o["group"]):
                    q = np.asarray(p, float) * U
                    if flip:
                        q = q * np.array([-1.0, 1.0, 1.0])
                    pts.append((q, max(1, len(o["loadouts"]))))
        return pts

    def _subsets(self, st, member, gname, n, freq):
        w, gst = _station(self.ac, member["system"], member["station"])
        g = _group(w, gname)
        if g is None:
            return []
        m = len(g["positions"])
        if n > m:
            return []
        world = [np.asarray(p, float) * U for p, _ in geo.placements(self.ac, member["system"], member["station"], gname)]
        f = [sum(wt for q, wt in freq if np.linalg.norm(q - p) <= SAME_M) for p in world]
        outb = [abs(p[0]) for p in world]
        if m > 12:                                          # big bay clips: one greedy order, no search
            keep = sorted(range(m), key=lambda i: (-f[i], i))[:n]
            return [sorted(keep)]
        combos = list(itertools.combinations(range(m), n))
        combos.sort(key=lambda c: (-sum(f[i] for i in c), -round(sum(outb[i] for i in c), 3), c))
        return [list(c) for c in combos[:MAX_SUBSETS]]

    def _groups_used(self, st, member, side_only=False):
        """Stock position groups of the member's weapon system used on this station (or, side_only, on other
        stations of the same side), most used first."""
        use = {}
        stations = [st] if not side_only else [s for s in self.sheet["stations"]
                                                if s["id"] != st["id"] and s["side"] == st["side"] and not s["bay"]]
        for s in stations:
            for o in s["options"][1:]:
                if o["group"] and o["system"] == member["system"]:
                    use[o["group"]] = use.get(o["group"], 0) + max(1, len(o["loadouts"]))
        return [g for g, _ in sorted(use.items(), key=lambda kv: (-kv[1], kv[0].lower()))]

    def ter_layouts(self, versions):
        """Base-game TER containers, best layout for these versions first."""
        ters = [c for c in self.base_racks if RACK_MESH.get(c["model"]["ResourcesMesh"].lower()) == "TER"]
        exact = [c for v in versions for c in ters if c["round"] == v]
        rest = sorted([c for c in ters if c not in exact], key=lambda c: -max(abs(a["position"][0]) for a in c["attachments"]))
        out = []
        for c in exact + rest:
            if c not in out:
                out.append(c)
        return out

    def candidates(self, st, fam, n):
        """Arrangements for n stores of this family on this station, in order of preference (see module doc); TASK_359: only
        racks the research allows on this pylon (stock arrangements always stay), up to their capacity and store mass."""
        out = self._candidates(st, fam, n)
        p = self.plan(st, fam)
        if p is not None and n > 1 and n > self.base_cap(st, fam):
            # TASK_366: a count only the chart gives: on the chart rack's kind (a national 'other' rack never gets a US TER / MER stand-in)
            ok = ("other",) if p["kind"] == "other" else ("TER", "MER")
            out = [a for a in out if (a["rack"] or "") in ok or (a["source"] == "stock" and a.get("_stock") is not None) or a.get("_rack_first")]
        al = self.allowed_for(st, fam)
        if al is None or st["bay"]:
            return out
        light = min([self.masses.get(v, 0.0) for v in fam["versions"]] or [0.0])
        keep = []
        for a in out:
            if (a["source"] == "stock" and a.get("_stock") is not None) or a.get("_own_rack") or a.get("_rack_first"):
                keep.append(a)                              # stock, an adopted rack of its own round (FORMAT.md 3m), a rack_first rack (3n)
                continue
            k = a["rack"] or ""
            if not k:
                if n == 1:
                    keep.append(a)                          # one store on the pylon itself
                continue
            spec = al.get(k)
            if spec is None or n > rackrules.kind_cap(spec, light, fam["family"]):   # TASK_361: per rack, for this store mass / family
                continue
            keep.append(a)
        return keep

    def rack_position_arrangement(self, st, member, rp, pat):
        """TASK_359: n stores on the rack positions of a pylon whose TER the aircraft file models as stations (racks.py): an
        in-memory group on the pylon's game station at exactly the positions' points (racks.merge writes the same)."""
        k, j = member["system"], member["station"]
        _, gst = _station(self.ac, k, j)
        p_pos, p_rot = np.asarray(gst["position"], float), np.asarray(gst["rotation"], float)
        R = mesh.euler(p_rot)
        ups, urs, extra = [], [], {}
        sof = {"%d.%d" % (m["system"], m["station"]): s for s in self.sheet["stations"] for m in s["members"]}
        for g in pat:
            gk, gj = map(int, g.split("."))
            q, rot = geo.placements(self.ac, gk, gj, "")[0]
            ups.append([round(float(c), 6) for c in R.T @ (np.asarray(q, float) - p_pos)])
            urs.append([round(float(c), 4) for c in (np.asarray(rot, float) - p_rot)])
            s_ = sof.get(g)
            if s_ is not None and len(s_["options"]) > 1:
                extra[s_["id"]] = s_["options"][1]          # any store on the position shows the TER model
        a = _arr(in_memory=True, unit_positions=ups, unit_rotations=urs, rack="TER", rack_label="TER", rack_own=True, source="derived")
        a["rack_positions"] = list(pat)
        a["_extra_picks"] = extra
        return a

    def _candidates(self, st, fam, n):
        member = self._member(st, fam)
        w, gst = _station(self.ac, member["system"], member["station"])
        side = st["side"]
        pair = self.by_id.get(st["pair"])
        opts = [o for o in st["options"][1:] if o["family"] == fam["family"]]
        rp = self._rack_pylon(st, fam)
        if rp is not None and n == 1:                      # TASK_352: one store hangs on the pylon, not on a rack position
            opts = [o for o in opts if "%d.%d" % (o["system"], o["station"]) not in set(rp["positions"])]
        mopts = [o for o in (pair["options"][1:] if pair else []) if o["family"] == fam["family"]]
        racks = {(o["rack"] or "none") for o in opts + mopts}
        if racks <= {"none"}:                              # TASK_359: a bomb without a rack of its own here takes the pylon's racks
            racks = set(self.st_racks.get(st["id"]) or ()) or racks
        other_only = "other" in racks and not ({"TER", "MER"} & racks)
        al = self.allowed_for(st, fam)                     # TASK_359: research - the racks the nation used on this pylon (+ TASK_366 chart rack)

        def prefer(al, other_only):
            pref = RACK_BY_COUNT.get(n)
            if al is not None and pref in ("TER", "MER") and (pref not in al or al[pref]["capacity"] < n):
                ok = [k for k in ("TER", "MER") if k in al and al[k]["capacity"] >= n]
                if ok:
                    pref = ok[0]
                elif "other" in al:
                    other_only = True
            if al is not None and n > 1 and (self.rr.get(st["id"]) or {}).get("basis") == "inventory":
                sk = [o["rack"] for o in opts if o["family_count"] == n and o["rack"] in al]
                if sk:                                     # TASK_363/364, racks added by the nation's inventory: a stock option of this
                    pref, other_only = sk[0], sk[0] == "other"   # family at this count keeps its rack (CF-18 MER x3, Hornet BRU-33 x2)
                elif "other" in al and (self.st_racks.get(st["id"]) or {}).get("other", 0) >= n:
                    pref, other_only = "other", True       # TASK_364: the station's own 'other' rack (BRU-33 twin) before a TER / MER
            return pref, other_only

        pref, other_only0 = prefer(al, other_only)
        plan = self.plan(st, fam)
        if plan is not None and n >= 2:                    # TASK_366: the chart rack
            base_pref = prefer(self.allowed.get(st["id"]), other_only)
            k = plan["kind"]
            if k and (n == plan["count"] or (k == "other" and n > self.base_cap(st, fam))):
                if k in ("TER", "MER") and n <= rackrules.CAPACITY[k]:
                    pref, other_only0 = k, False           # the chart count on the chart rack
                elif k == "other" and (self.st_racks.get(st["id"]) or {}).get("other", 0) >= n:
                    pref, other_only0 = "other", True
            if (pref, other_only0) != base_pref:           # where the chart changes the rack, a stock option at this count keeps its own
                sk = [o["rack"] for o in opts if o["family_count"] == n and o["rack"] and (al is None or o["rack"] in al)]
                if sk:
                    pref, other_only0 = sk[0], sk[0] == "other"
        other_only = other_only0
        freq = self._freq(st, member)
        out, seen = [], set()

        def push(arr):
            sig = (arr["mount"], arr["container"], arr["group"], tuple(map(tuple, arr["unit_positions"])), tuple(arr["attachments"]),
                   arr["source_group"], arr["option"])
            if sig in seen:
                return
            seen.add(sig)
            arr["_member"] = member
            arr["parts_option"] = arr["option"] or self.ref_option(st, member, arr, fam["family"])
            out.append(arr)

        rpx = self.rack_pylon.get(st["id"])
        if rpx is not None and n >= 2 and not st["bay"]:  # TASK_359: n stores on the rack positions (2 = the shoulders, 3 = all)
            member = {"system": rpx["system"], "station": rpx["station"]}
            pat = {3: rpx["positions"], 2: rpx["positions"][1:3]}.get(n)
            if pat and len(pat) == n:
                push(self.rack_position_arrangement(st, member, rpx, pat))
            return out

        own_r = rackrules.own_racks()

        # rack sources on this station / this side: stock position groups and stock rack containers
        def sources(side_only):
            res, use = [], {}
            stations = [st] if not side_only else [s for s in self.sheet["stations"]
                                                    if s["id"] != st["id"] and s["side"] == side and not s["bay"]]
            # 2026-12-12 (FORMAT.md 3m, Brikan "look into it"): a group with several places that only missiles / rocket pods use
            # (twin rails, a rocket pod pair, a cruise-missile pylon) and whose name is no TER / MER is a launcher, no bomb rack
            bombs_on = set()
            for s_ in stations:
                for o in s_["options"][1:]:
                    real_ = [v["store"] for v in o["variants"] if v["store"]]
                    if o["group"] and real_ and (o["family"] == fam["family"]
                                                 or (self.stores.get(unit_of(real_[-1], self.stores)[0]) or {}).get("type") in BOMB_TYPES):
                        bombs_on.add(o["group"].lower())
            for s_ in stations:
                for o in s_["options"][1:]:
                    if o["system"] != member["system"] or (not side_only and o["station"] != member["station"]):
                        continue                            # groups are made for their own game station
                    store = [v["store"] for v in o["variants"] if v["store"]][-1]
                    unit, per, crack, _ = unit_of(store, self.stores)
                    if store.lower() in own_r and unit not in fam["versions"]:
                        continue                            # FORMAT.md 3m: an adopted rack carries its own round only
                    wt = max(1, len(o["loadouts"]))
                    if per > 1 and _group(w, o["group"] or "") is not None and len(_group(w, o["group"])["positions"]) == 1:
                        key = ("C", store, o["group"])
                        rack = crack
                    elif per > 1 and not o["group"]:
                        key = ("C", store, "")
                        rack = crack
                    elif o["group"] and per == 1:
                        g = _group(w, o["group"])
                        if g is None:
                            continue
                        rack = rack_of_group(g["name"], len(g["positions"]))[0]
                        if rack == "other" and o["group"].lower() not in bombs_on:
                            continue                        # a launcher's places, no bomb rack (FORMAT.md 3m)
                        key = ("G", g["name"], "")
                    else:
                        continue
                    if key not in use:
                        use[key] = [0, rack, False]
                        res.append(key)
                    use[key][0] += wt
                    use[key][2] = use[key][2] or o["family"] == fam["family"]
            # the aircraft's own position groups before containers, the family's own sources first, then by use
            res.sort(key=lambda k: (k[0] != "G", not use[k][2], -use[k][0]))
            return [(k, use[k][1]) for k in res]

        on_s, same_side = sources(False), [x for x in sources(True)]
        same_side = [x for x in same_side if x[0] not in {k for k, _ in on_s}]

        def from_source(src, rack_filter, source_name):
            (kind, name, via), rack = src
            if rack_filter and rack not in rack_filter:
                return
            if kind == "G":
                m = len(_group(w, name)["positions"])
                if m == n:
                    push(group_arrangement(w, name, list(range(m)), source_name, True))
                elif m > n:
                    for idx in self._subsets(st, member, name, n, freq):
                        push(group_arrangement(w, name, idx, "derived", False))
            else:
                c = self.stores[name]
                k = len(c["attachments"])
                if k < n:
                    return
                order = ter_drop_order(c["attachments"], side) if RACK_MESH.get(c["model"]["ResourcesMesh"].lower()) == "TER" else list(range(k))
                subsets = [sorted(order[:n])] + [list(x) for x in itertools.combinations(range(k), n)]
                for idx in subsets[:MAX_SUBSETS]:
                    a = container_arrangement(c, idx, source_name if k == n else "derived")
                    if via:
                        a = place_by_group(a, w, via)
                    push(a)

        def stock_opts(rack_filter=None, pred=None):
            for o in sorted(opts, key=lambda o: -len(o["loadouts"])):
                if o["family_count"] != n or (rack_filter and (o["rack"] or "none") not in rack_filter):
                    continue
                if pred is not None and not pred(o):
                    continue
                store = [v["store"] for v in o["variants"] if v["store"]][-1]
                unit, per, crack, _ = unit_of(store, self.stores)
                if per > 1:
                    c = self.stores[store]
                    a = container_arrangement(c, list(range(len(c["attachments"]))), "stock")
                    if o["group"] and _group(w, o["group"]) is not None and len(_group(w, o["group"])["positions"]) == 1:
                        a = place_by_group(a, w, o["group"])
                    elif o["group"]:
                        a = group_arrangement(w, o["group"], list(range(o["count"])), "stock", True)
                        a.update(container=store)          # containers placed by a multi-position group
                    a.update(option=o["id"], in_memory=False)
                elif o["group"] and (_group(w, o["group"]) or {}).get("fixed"):
                    # FORMAT.md 3n (2026-12-12, B-52G M117 points: "Correct them"): the count hangs on the corrected points, in memory;
                    # the stock loadout itself (its option) stays as the game has it
                    push(group_arrangement(w, o["group"], list(range(o["count"])), "derived", False))
                    continue
                elif o["group"]:
                    a = group_arrangement(w, o["group"], list(range(o["count"])), "stock", True)
                    a.update(option=o["id"])
                else:
                    a = _arr(source="stock", option=o["id"])
                a["_stock"] = o
                push(a)

        def base(kind, places):
            racks_ = [c for c in self.base_racks if RACK_MESH.get(c["model"]["ResourcesMesh"].lower()) == kind]
            if kind == "TER":
                racks_ = self.ter_layouts(fam["versions"])
            for via in places:
                for c in racks_:
                    k = len(c["attachments"])
                    if n > k:
                        continue
                    order = ter_drop_order(c["attachments"], side) if kind == "TER" else list(range(k))
                    for idx in ([sorted(order[:n])] + [list(x) for x in itertools.combinations(range(k), n)])[:MAX_SUBSETS]:
                        a = container_arrangement(c, idx, "base_container")
                        if via:
                            a = place_by_group(a, w, via)
                        push(a)

        def alm_sources(kinds=None, single=False):
            """TASK_370: the nation's own racks with an ALM model (chart rack first): count subsets = attachment subsets.
            2026-12-12 (FORMAT.md 3m): `single` - one store on the ALM rack, where it replaces a ready-loaded rack container."""
            if st["bay"] or (n < 2 and not single):
                return
            for rid, cname, kind in self.alm_racks_for(st, fam, n):
                if kinds is not None and kind not in kinds:
                    continue
                ps = self.pyl.get(st["id"])
                if ps and cname == ps["replaces"] and ps["combo"] in self.stores:
                    cname = ps["combo"]                     # TASK_373: the rack hangs on the ALM pylon - one combined container
                c = self.stores[cname]
                bad = self.unusable_locks(st, fam, rid)     # TASK_375: research - locks of the rack this station cannot use
                for idx in [i for i in almracks.order(c, n, side) if not bad & set(i)][:MAX_SUBSETS]:
                    a = container_arrangement(c, idx, "alm_rack")
                    a["rack_id"] = rid
                    k = len(out)
                    push(a)
                    if len(out) > k:
                        self._alm_fit(st, fam["family"], out[-1])   # TASK_370b: bomb holder + contact with the pylon / fuselage

        # TASK_370b (user 2026-12-06): on the aircraft payload/racks.json lists under an ALM rack's `stock_counts_on_rack`, the stock count
        # of the family on that rack's kind hangs on the ALM rack too (J-16 / J-15T / SH-5: x6 on the Chinese MER like x2-x5).
        # TASK_375: an "<aircraft>:<station>" entry lists one station (Su-24 side fuselage points: the MBD3-U6-68, not the MiG-25RB twin mesh)
        bsr = beamswap.rule(self.ac["name"])
        cfirst = (bsr or {}).get("rack_first", {}).get(fam["family"]) if not st["bay"] else None
        if cfirst and cfirst in self.stores:
            # FORMAT.md 3n (2026-12-12, B-52G card: "ALM's HSAB for x1-6"): the family hangs on that ALM rack at every count, one store too
            # (the stock beam of that wing hidden: _alm_fit)
            c = self.stores[cfirst]
            if n <= len(c["attachments"]):
                for idx in almracks.order(c, n, side)[:MAX_SUBSETS]:
                    a = container_arrangement(c, idx, "alm_rack")
                    a["rack_id"] = (c.get("rack_ids") or [""])[0]
                    a["_rack_first"] = True
                    k = len(out)
                    push(a)
                    if len(out) > k:
                        self._alm_fit(st, fam["family"], out[-1])
            return out

        if opts and all(rackrules.own_rack_option(o) for o in opts):
            # FORMAT.md 3m (card answers 2026-12-12): a loaded launcher / rocket rails / dedicated bomb rack ALM adopts - n of its round
            # on that rack only (in memory, balanced attachment subsets first); no ALM, base-game or other rack, no pylon point
            stock_opts()
            for (kind, name, via), _ in on_s:
                if kind != "C" or name.lower() not in own_r:
                    continue
                c = self.stores[name]
                k = len(c["attachments"])
                if k < n:
                    continue
                for idx in almracks.order(c, n, side)[:MAX_SUBSETS]:
                    a = container_arrangement(c, idx, "stock_group" if len(idx) == k else "derived")
                    if via:
                        a = place_by_group(a, w, via)
                    a["_own_rack"] = True
                    push(a)
            return out

        # 2026-12-12 (Brikan, master list thread 3c709fde: "#2 and yes, this should apply to every other ready-loaded rack"; FORMAT.md 3m):
        # a stock option of the family at this count that is a mod's ready-loaded rack container (a container holding the family's
        # rounds) hangs on the ALM rack too, on every aircraft - the airframe's own rack groups keep their stock drawing
        # (the stock option at this count is one; where there is none, the station's own rack of this branch is one - an 'other'
        # rack's stock subsets otherwise come before its ALM model; groups sort before containers, so a modelled rack wins)
        own = [src for src in on_s if src[1] == ("other" if other_only else pref)]
        ready = any(o["family_count"] == n and unit_of([v["store"] for v in o["variants"] if v["store"]][-1], self.stores)[1] > 1
                    for o in opts if any(v["store"] for v in o["variants"])) or (
            other_only and not any(o["family_count"] == n for o in opts) and bool(own) and own[0][0][0] == "C")
        alm_first = n >= 2 and not st["bay"] and (ready or any(
            almracks.stock_counts_listed(self.ac["name"], cn, st["id"]) for _, cn, _ in self.alm_racks_for(st, fam, n)))

        # 1-position groups that hold rack containers on this station: where a TER / MER container hangs
        rack_places = list(dict.fromkeys([via for (kind, name, via), _ in on_s if kind == "C" and via] + [""]))
        if n == 1 and not st["bay"] and self.pyl.get(st["id"]):
            a1 = self.pylon_single(st, fam, self.pyl[st["id"]])   # TASK_373: one bomb on the ALM pylon's own lock (FORMAT.md 3j)
            if a1 is not None:
                k = len(out)
                push(a1)
                if len(out) > k:
                    self._alm_fit(st, fam["family"], out[-1])
        if st["bay"] or pref is None:
            stock_opts()
            for src in on_s:
                from_source(src, None, "stock_group")
            alm_sources()                                   # TASK_370: more than six (HSAB 9, I-beam 12)
            if st["bay"]:                                   # 3.7.13: a researched bay layout (chart row flag bay_layout): its first n places,
                own = max([o["family_count"] for o in opts] or [0])   # first in line above the family's own stock count (not another group's places)
                for r in (self.plan(st, fam) or {}).get("rows", []):
                    lay = r.get("layout")
                    if lay and n <= len(lay["positions"]):
                        k = len(out)
                        push(_arr(in_memory=True, source="research_layout", bay_layout=True, rack="other", rack_own=True,
                                  rack_label=lay["rack"] or r["rack"], unit_positions=[[round(c / U, 6) for c in q] for q in lay["positions"][:n]],
                                  unit_rotations=[[0.0, 0.0, 0.0] for _ in range(n)], _versions=list(fam["versions"])))
                        if n > own and len(out) > k:
                            out.insert(0, out.pop())
            return out
        if n == 1:
            # TASK_352 (FORMAT 3d): how one store hangs on this pylon - carriage.single_mode
            cm = self.carriage.get(st["id"]) or {"mode": "direct", "basis": "stock:direct"}
            if cm["mode"] == "adapter" and not st["bay"]:  # TASK_359 research: one store always on the standoff adapter
                ad = self.adapters.get(st["id"]) or cm.get("adapter")
                if ad and _group(w, ad["group"]) is not None:
                    push(group_arrangement(w, ad["group"], [0], "stock_group", True))
            if cm["mode"] in ("TER", "MER", "other") and not st["bay"]:
                stock_opts({cm["mode"]})                    # stock carries one on that rack here
                for (kind, name, via), rack in on_s + same_side:
                    if kind == "G" and rack == cm["mode"]:
                        push(group_arrangement(w, name, [self._single_index(w, name, rack)], "derived", False))
                if any(src[0][0] == "C" and src[1] == cm["mode"] for src in on_s):
                    alm_sources({cm["mode"]}, single=True)  # 2026-12-12 (FORMAT.md 3m): one store on the ALM rack (that kind first),
                    alm_sources(single=True)                # not on the station's ready-loaded rack container
                for src in on_s:                            # the station's own stock rack container with one store
                    if src[0][0] == "C" and src[1] == cm["mode"]:
                        from_source(src, {cm["mode"]}, "derived")
                if cm["mode"] != "other":
                    base(cm["mode"], rack_places)           # the base-game rack with one store (TER: the bottom station)
            elif cm["basis"] == "research" or rp is not None:
                ad = self.adapters.get(st["id"])
                stock_opts({"none"}, (lambda o: o["group"].lower() != ad["group"].lower()) if ad else None)
                push(_arr(source="station_point"))          # direct on the pylon's own rack
            p_ = self.plan(st, fam)
            if not fam["options"] and p_ is not None and any("pod_family" in r["flags"] for r in p_["rows"]):
                # 3.7.12: a chart-added pod (chart row flag `pod_family`) hangs where this station's stock pods hang when a sub-model
                # (pylon / rail) is shown only for their group: that one-position group, used verbatim, so the part shows with it;
                # where the station's parts show for any store, the station point (as before)
                gp = {(c_.get("station"), (c_.get("group") or "").lower()) for pr in (self.sheet.get("parts") or [])
                      for c_ in (pr.get("shown_when") or [])}
                for o in st["options"][1:]:
                    g_ = _group(w, o["group"]) if o["group"] and o.get("kind") == "rack" else None
                    if g_ is not None and len(g_["positions"]) == 1 and (st["id"], o["group"].lower()) in gp:
                        push(group_arrangement(w, g_["name"], [0], "stock_group", True))
            stock_opts()
            push(_arr(source="station_point"))
            for src in on_s + same_side:
                if src[0][0] == "G" and len(_group(w, src[0][1])["positions"]) == 1:
                    from_source(src, None, "stock_group")
            for src in on_s:
                from_source(src, None, "stock_group")
            return out
        if other_only:
            if alm_first:
                alm_sources()
            stock_opts()
            for src in on_s:
                from_source(src, {"other"}, "stock_group")
            alm_sources()                                   # TASK_370: an 'other' rack without a stock part: its ALM model
        else:
            if alm_first:
                alm_sources()
            stock_opts({pref})
            alm_sources()                                   # TASK_370: the nation's own rack model before the model's / base-game TER / MER
            for src in on_s:
                from_source(src, {pref}, "stock_group")
            for src in same_side:
                from_source(src, {pref}, "stock_group")
            if not any(r == pref and k[0] == "G" for k, r in on_s):
                base(pref, rack_places)
        stock_opts()
        for src in on_s:
            from_source(src, None, "stock_group")
        if not any(r == pref and k[0] == "G" for k, r in on_s):
            base(pref, rack_places)                         # TASK_359: never a base-game rack beside the aircraft's own rack model
        if pair is not None:                                # cap from the mirror station: its stock, mirrored
            for o in sorted(mopts, key=lambda o: -len(o["loadouts"])):
                if o["family_count"] >= n and o["group"] and unit_of([v["store"] for v in o["variants"] if v["store"]][-1], self.stores)[1] == 1:
                    src = group_arrangement(_station(self.ac, o["system"], o["station"])[0], o["group"], list(range(o["count"])), "stock", True)
                    src["_member"] = {"system": o["system"], "station": o["station"]}
                    mir = self.mirror(pair, src, st)
                    if mir is not None and len(mir["unit_positions"]) >= n:
                        for idx in list(itertools.combinations(range(len(mir["unit_positions"])), n))[:MAX_SUBSETS]:
                            sub = dict(mir, positions=[], unit_positions=[mir["unit_positions"][i] for i in idx],
                                       unit_rotations=[mir["unit_rotations"][i] for i in idx], in_memory=True, group="",
                                       source="mirror")
                            push(sub)
        return out

    # -- mirror
    def mirror(self, src_st, arr, dst_st):
        """The arrangement `arr` of station src_st mirrored onto dst_st (its pair), or None."""
        a = self._mirror(src_st, arr, dst_st)
        if a is not None:
            a["parts_option"] = a["option"] or self.ref_option(dst_st, a["_member"], a, "")
            if a["mount"] == "container" and (self.stores.get(a["container"]) or {}).get("alm_rack") and not dst_st["bay"]:
                self._alm_fit(dst_st, arr.get("_family", ""), a)   # TASK_370b: the mirror station's own holder and contact
        return a

    def _mirror(self, src_st, arr, dst_st):
        sm = arr.get("_member") or src_st["members"][0]
        dm_opts = [o for o in dst_st["options"][1:]]
        dm = {"system": dm_opts[0]["system"], "station": dm_opts[0]["station"]} if dm_opts else dst_st["members"][0]
        # the member of dst that mirrors the source member (alternative stations of one pylon)
        _, sgst = _station(self.ac, sm["system"], sm["station"])
        sp = np.asarray(sgst["position"], float) * np.array([-1.0, 1.0, 1.0])
        best = None
        for m in dst_st["members"]:
            _, g2 = _station(self.ac, m["system"], m["station"])
            d = float(np.linalg.norm(np.asarray(g2["position"], float) - sp))
            if best is None or d < best[0]:
                best = (d, m)
        dm = best[1]
        dw, dgst = _station(self.ac, dm["system"], dm["station"])
        if arr["mount"] == "container" and (self.stores.get(arr["container"]) or {}).get("pylon_single"):
            a = json.loads(json.dumps({k: v for k, v in arr.items() if not k.startswith("_")}))   # TASK_373: one mesh for both wings
            a.update(source="mirror", option="", _member=dm)
            return a
        if arr["mount"] == "container":
            c = self.stores.get(arr["container"])
            atts = c["attachments"]
            idx = []
            for i in arr["attachments"]:
                p = np.asarray(atts[i - 1]["position"], float) * np.array([-1.0, 1.0, 1.0])
                j = min(range(len(atts)), key=lambda j: np.linalg.norm(np.asarray(atts[j]["position"], float) - p))
                idx.append(j)
            a = container_arrangement(c, sorted(set(idx)), "mirror")
            if arr.get("_cplace") and arr["group"]:
                via = [o["group"] for o in dst_st["options"][1:] if o["group"] and o["system"] == dm["system"]
                       and _group(dw, o["group"]) is not None and len(_group(dw, o["group"])["positions"]) == 1
                       and unit_of([v["store"] for v in o["variants"] if v["store"]][-1], self.stores)[1] > 1]
                if via:
                    a = place_by_group(a, dw, via[0])
            a.update(option="", _member=dm)
            return a
        if not arr["unit_positions"]:
            a = _arr(source="mirror")
            a["_member"] = dm
            return a
        pts = [(np.asarray(p, float) * np.array([-1.0, 1.0, 1.0]), _mirror_rot(r)) for p, r in world_points(sgst, arr)]
        # a stock group of the destination that places exactly (or at least) these points
        cands = list(dict.fromkeys(self._groups_used(dst_st, dm) + [g["name"] for g in dw["groups"]]))
        sizes = {g: len(_group(dw, g)["positions"]) for g in cands}
        cands = [g for g in cands if sizes[g] == len(pts)] + [g for g in cands if sizes[g] > len(pts)]   # exact first
        for gname in cands:
            gp = [np.asarray(p, float) for p, _ in geo.placements(self.ac, dm["system"], dm["station"], gname)]
            if len(gp) < len(pts):
                continue
            idx = []
            for p, _ in pts:
                d = [np.linalg.norm(q - p) * U for q in gp]
                j = int(np.argmin(d))
                if d[j] > SAME_M or j in idx:
                    break
                idx.append(j)
            else:
                verb = len(idx) == len(gp)
                a = group_arrangement(dw, gname, sorted(idx), "mirror", verb)
                a["_member"] = dm
                return a
        base = np.asarray(dgst["position"], float)
        rot = np.asarray(dgst["rotation"], float)
        Ri = np.linalg.inv(mesh.euler(rot))
        up = [[round(float(c), 6) for c in Ri @ (p - base)] for p, _ in pts]
        ur = [[round(float(c), 4) for c in (r - rot)] for _, r in pts]
        a = _arr(source="mirror", in_memory=True, source_group=arr["source_group"], unit_positions=up, unit_rotations=ur,
                 rack=arr["rack"], rack_label=arr["rack_label"], rack_own=arr["rack_own"])
        a["_member"] = dm
        return a
