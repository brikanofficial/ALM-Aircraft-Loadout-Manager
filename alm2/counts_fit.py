"""counts_fit: the ALM rack fit / lift / mount methods of the Solver (moved verbatim, Task 4 split)."""

import itertools

import numpy as np

from . import beamswap, geo, mesh, rackrules
from .families import BOMB_TYPES
from .counts_common import (CARRIER_NEAR_M, CARRIER_TOUCH_M, LIFT_CELL_M, LIFT_CLEAR_M, LIFT_DOWN_M, LIFT_GAP_M, LIFT_MIN_M, LIFT_UNDER_M, LIFT_UP_M, U, _PAIR_MEMO, _arr, _group, _station, unit_of)


class FitMixin:

    def alm_rack_extra(self, st, arr, store, inst):
        """TASK_371 (user 2026-12-06: J-16 x6 bombs overlapping on the Chinese rack): the rounds of ONE container are a single
        instance, so the pairwise check of evaluate() never compared them, and step `contacts` leaves container mounts out.  For an
        ALM rack: every pair of its placed rounds, exact triangle test (geo.tri_contacts: fins passing through each other count) and
        the sampled depth (pair_distance); and the lowest point of rack + rounds above the ground plane.
        -> {"contacts": pairs that intersect, "self_m": min distance (negative = overlap depth) or None, "ground_m": m or None}"""
        from .check import pair_distance
        key = ("X", arr["container"], tuple(arr["attachments"]), store)
        if key not in self.memo:
            pcs = inst["pieces"][1:] if self.lib.get(arr["container"]) is not None else inst["pieces"]
            atts = list(arr["attachments"]) if len(arr["attachments"]) == len(pcs) else list(range(1, len(pcs) + 1))
            n, dmin = 0, None
            for (ia, a), (ib, b) in itertools.combinations(list(zip(atts, pcs)), 2):
                pk = (arr["container"], store) + tuple(sorted((ia, ib)))     # the pair's relative geometry: container + store only
                if pk not in _PAIR_MEMO:
                    ba = (a["pts"].min(axis=0), a["pts"].max(axis=0))
                    bb = (b["pts"].min(axis=0), b["pts"].max(axis=0))
                    if (ba[0] > bb[1] + self.margin).any() or (bb[0] > ba[1] + self.margin).any():
                        _PAIR_MEMO[pk] = (0, None)
                    else:
                        k, _ = geo.tri_contacts(a["tris"], b["tris"])
                        pr = pair_distance({"pieces": [a], "box": ba}, {"pieces": [b], "box": bb}, self.margin, self.rng)
                        _PAIR_MEMO[pk] = (1 if k else 0, (-pr[2] if pr[0] == "overlap" else pr[1]) if pr else None)
                k, d = _PAIR_MEMO[pk]
                n += k
                if d is not None:
                    dmin = d if dmin is None else min(dmin, d)
            self.memo[key] = {"contacts": n, "self_m": None if dmin is None else round(float(dmin), 3)}
            rec = self.stores.get(arr["container"]) or {}
            if (rec.get("pylon_single") or rec.get("pylon_type")) and self.lib.get(arr["container"]) is not None:
                # TASK_373: an ALM pylon container's rounds against the pylon / rack mesh (sway braces touch; a store inside the pylon fails)
                rk, rmin = 0, None
                for b in pcs:
                    k, _ = geo.tri_contacts(inst["pieces"][0]["tris"], b["tris"])
                    rk += k
                    pr = pair_distance({"pieces": [inst["pieces"][0]], "box": (inst["pieces"][0]["pts"].min(axis=0), inst["pieces"][0]["pts"].max(axis=0))},
                                       {"pieces": [b], "box": (b["pts"].min(axis=0), b["pts"].max(axis=0))}, self.margin, self.rng)
                    if pr:
                        d = -pr[2] if pr[0] == "overlap" else pr[1]
                        rmin = d if rmin is None else min(rmin, d)
                self.memo[key].update(rack_store_tris=rk, rack_store_m=None if rmin is None else round(float(rmin), 3))
        out = dict(self.memo[key], ground_m=None)
        gp = self.ac.get("ground_pivot")
        if gp:
            th = np.radians(self.ac.get("grounded_pitch") or 0.0)
            g_n = np.array([0.0, np.cos(th), -np.sin(th)])
            g_p = np.asarray(gp, float) * U
            out["ground_m"] = round(min(float(((p["pts"].astype(np.float64) - g_p) @ g_n).min()) for p in inst["pieces"]), 3)
        return out

    def stock_ground(self, st):
        """TASK_371: the lowest ground clearance of the station's stock options (build/check), None when not measured."""
        g = [r.get("ground_m") for (sid, _), r in self.geo_rows.items() if sid == st["id"] and r.get("ground_m") is not None]
        return min(g) if g else None

    def clears(self, st_id, arr, versions):
        """Stock options of other stations whose stores overlap this arrangement -> [(station, option)]."""
        from .check import pair_distance, HIT_DEPTH
        out = set()
        if self.by_id[st_id]["bay"] or not self.parts:
            return []
        mine = [i for v in versions[:1] for i in self.instances(st_id, arr, v)]
        if not mine:
            return []
        lo = np.min([i["box"][0] for i in mine], axis=0)
        hi = np.max([i["box"][1] for i in mine], axis=0)
        reach = self.margin + 0.02
        p0 = np.asarray(self.by_id[st_id]["pos_m"], float)
        for sid, other in self.by_id.items():
            if sid == st_id or other["bay"] or other["kind"] == "buoy" or np.abs(np.asarray(other["pos_m"]) - p0).max() > 6.0:
                continue
            for oid, ii in self.stock_insts(sid).items():
                for ib in ii:
                    if (ib["box"][0] > hi + reach).any() or (lo > ib["box"][1] + reach).any():
                        continue
                    hit = False
                    for ia in mine:
                        pk = (ia["key"], ("S", sid, oid, tuple(np.round(ib["pos"], 4))))
                        if pk not in self.pmemo:
                            self.pmemo[pk] = pair_distance(ia, ib, self.margin, self.rng)
                        pr = self.pmemo[pk]
                        if pr and pr[0] == "overlap" and pr[2] >= HIT_DEPTH:
                            hit = True
                            break
                    if hit:
                        out.add((sid, oid))
                        break
        return sorted(out)

    # -- candidates
    def ref_option(self, st, member, arr, family):
        """The stock option of this game station whose mount (position group, or rack container) the arrangement
        uses: part rules treat the arrangement like it (FORMAT.md 5: `parts_option`)."""
        best = None
        for o in st["options"][1:]:
            if (o["system"], o["station"]) != (member["system"], member["station"]):
                continue
            store = [v["store"] for v in o["variants"] if v["store"]][-1]
            if arr["mount"] == "container":
                ok = store == arr["container"] and o["group"].lower() == arr["group"].lower()
            else:
                g = arr["group"] or arr["source_group"]
                ok = bool(g) and o["group"].lower() == g.lower() and unit_of(store, self.stores)[1] == 1
            if ok:
                rank = (o["family"] == family, len(o["loadouts"]))
                if best is None or rank > best[0]:
                    best = (rank, o["id"])
        if best is None and arr["mount"] == "container" and (self.stores.get(arr["container"]) or {}).get("alm_rack"):
            return self.rack_ref_option(st, member, family)
        return best[1] if best else ""

    def rack_ref_option(self, st, member, family):
        """TASK_370: an ALM rack hangs where the pylon's own bomb holder is: the part rules treat it like the station's stock bomb option on
        that game station (the family's own first, a single store before a rack, then the most used), so the bomb pylon sub-model shows."""
        best = None
        for o in st["options"][1:]:
            if (o["system"], o["station"]) != (member["system"], member["station"]):
                continue
            store = [v["store"] for v in o["variants"] if v["store"]][-1]
            unit, per = unit_of(store, self.stores)[:2]
            if (self.stores.get(unit) or {}).get("type") not in BOMB_TYPES:
                continue
            rank = (o["family"] == family, per == 1 and o["count"] <= 1, len(o["loadouts"]))
            if best is None or rank > best[0]:
                best = (rank, o["id"])
        return best[1] if best else ""

    # -- TASK_370b: where an ALM rack hangs
    def alm_mount(self, st, family):
        """(game station, stock option) an ALM rack hangs like: the station's own bomb holder - the stock bomb option of any member of
        the station: one store on the pylon's holder before a rack, then the one that shows the fewest parts beyond the default (the pylon,
        not a BRU-55 or a data-link pod), the family's own, the most used. On a merged station (Hornet W1S3:
        the AAM rail 1.3 + the A/G pylon 1.13) this is the pylon's bomb station, so the rack hangs there and the pylon's part rules
        hold. None = the station has no stock bomb option (the candidate's own member stays)."""
        key = ("M", st["id"], family)
        memo = self.__dict__.setdefault("_almmount", {})
        if key in memo:
            return memo[key]
        best = None
        for o in st["options"][1:]:
            store = [v["store"] for v in o["variants"] if v["store"]][-1]
            unit = unit_of(store, self.stores)[0]
            if (self.stores.get(unit) or {}).get("type") not in BOMB_TYPES:
                continue
            # the parts this stock option shows beyond the default (its pylon; a TER / BRU-55 / data-link pod it also shows counts against it)
            extra = sum(1 for r in self.sheet["parts"] if r["name"] in self.default_hidden and self.parts_mod.part_visible(r, {st["id"]: o}))
            rank = (self._single_holder(o), -extra, o["family"] == family, len(o["loadouts"]), o["id"])
            if best is None or rank > best[0]:
                best = (rank, o)
        memo[key] = None if best is None else ({"system": best[1]["system"], "station": best[1]["station"]}, best[1])
        return memo[key]

    def _single_holder(self, o):
        """The stock option is one store directly on the pylon's own holder: one store, no rack, no group or a one-position group."""
        store = [v["store"] for v in o["variants"] if v["store"]][-1]
        if unit_of(store, self.stores)[1] != 1 or o["count"] > 1 or (o.get("rack") or "none") != "none":
            return False
        if not o["group"]:
            return True
        w, _ = _station(self.ac, o["system"], o["station"])
        g = _group(w, o["group"])
        return g is not None and len(g["positions"]) == 1

    def _alm_fit(self, st, family, a):
        """TASK_370b: an ALM rack arrangement hangs from the station's bomb holder (alm_mount: its game station; part rules as that
        stock option - parts_option, and for a single store on a position group that group as source_group, the arrangement then
        being an in-memory container) and is raised (or lowered) along the station's up axis until its top contact face meets the
        visible pylon / fuselage (alm_lift) - written as `container_place` (FORMAT.md 3g), which the plugin turns into a
        one-position group of its own (the game places a container at station point + group position)."""
        mo = self.alm_mount(st, family)
        if mo is not None:
            member, o = mo
            a["_member"] = member
            a["parts_option"] = o["id"]
            pyl_c = (self.stores.get(a["container"]) or {}).get("pylon_type")   # TASK_373: an ALM pylon brings its own holder
            if o["group"] and self._single_holder(o) and not pyl_c:
                w, _ = _station(self.ac, member["system"], member["station"])
                a["source_group"] = _group(w, o["group"])["name"]
                a["in_memory"] = True
        a["_family"] = family
        a.pop("_cplace", None)
        a.pop("container_place", None)
        a.pop("parts_hide", None)
        # the stock option's rules may also show its own carriage (the model's MER / TER / BRU-55 / launcher, a pod): only pylons stay
        hidden0 = self.hidden_for(st["id"], a)
        made = [r for r in self.sheet["parts"] if r["name"] not in hidden0 and r["name"] in self.default_hidden and not r.get("split")]
        hide = sorted(r["name"] for r in made if self._carriage_part(st, a["_member"], r["name"]))
        bsr = beamswap.rule(self.ac["name"])
        if bsr and a["container"] in bsr["racks"]:
            hide = sorted(set(hide) | {beamswap.beam_name(bsr["part"])})   # FORMAT.md 3n: the rack replaces this wing's stock beam
        if hide:
            a["parts_hide"] = hide
        ps = self.pyl.get(st["id"])
        if ps and a["container"] in (ps["pylon"], ps["combo"]):
            # TASK_373: an ALM pylon container hangs with its origin at the pylon's wing contact (MESH_INFO container_place), not lifted
            p = [round(float(x), 6) for x in ps["container_place"]]
            a["container_place"] = p
            a["_cplace"] = (np.array(p, float), np.zeros(3), np.zeros(3))
            return a
        lift = self.alm_lift(st["id"], a)
        if lift:
            p = [0.0, round(lift / U, 6), 0.0]
            a["container_place"] = p
            a["_cplace"] = (np.array(p, float), np.zeros(3), np.zeros(3))
        return a

    def pylon_single(self, st, fam, ps):
        """TASK_373 (FORMAT.md 3j): one bomb on the ALM pylon's own lock (250 mm lugs, up to max_store_kg) - an in-memory copy of the pylon
        container per store (`unit_positions_by_store` where the versions hang at different heights). None when a version is not such a bomb
        or a mesh is missing (the station's other candidates follow)."""
        c = self.stores.get(ps["pylon"])
        if c is None or self.lib.get(ps["pylon"]) is None or not fam["versions"]:
            return None
        lim = float(ps.get("max_store_kg") or 500.0) * (1 + rackrules.TOLERANCE) + 1e-6
        for v in fam["versions"]:
            if unit_of(v, self.stores)[1] != 1 or (self.stores.get(v) or {}).get("type") not in BOMB_TYPES or self.masses.get(v, 0.0) > lim:
                return None
        ys = {v: self.pylon_y(ps, v) for v in fam["versions"]}
        if any(y is None for y in ys.values()):
            return None
        d = fam.get("default") if fam.get("default") in ys else fam["versions"][0]
        a = _arr(mount="container", container=ps["pylon"], in_memory=True, attachments=[1], unit_positions=[[0.0, ys[d], 0.0]],
                 unit_rotations=[[0.0, 0.0, 0.0]], rack="", rack_label=c.get("alm_label") or "pylon", rack_own=False,
                 rack_mass_kg=float(c["mass"]), source="alm_pylon")
        if len({round(y, 6) for y in ys.values()}) > 1:
            a["unit_positions_by_store"] = {v: [[0.0, y, 0.0]] for v, y in sorted(ys.items())}
        return a

    def pylon_y(self, ps, v):
        """TASK_373: the attachment height (game units, pylon frame) of store v on the pylon: MESH_INFO's value for the stores it lists, else the
        store's top near its lugs (|z| < 0.3 m) at body_top_m under the pylon origin, lowered in 5 mm steps (at most 0.10 m) while it
        intersects the pylon mesh (sway braces, fairing)."""
        key = ("PY", ps["pylon"], v)
        if key in self.memo:
            return self.memo[key]
        g, gp = self.lib.get(v), self.lib.get(ps["pylon"])
        y = (ps.get("single_y") or {}).get(v)
        if y is None and g is not None and gp is not None:
            P = np.asarray(g["pts"], np.float64)
            near = P[np.abs(P[:, 2]) < 0.30]
            top = float((near if len(near) else P)[:, 1].max())
            y = -(float(ps["body_top_m"]) + top) / U
            rp = geo._place(ps["pylon"], gp, np.eye(3), np.zeros(3))
            for _ in range(20):
                sp = geo._place(v, g, np.eye(3), np.array([0.0, y * U, 0.0]))
                if not geo.tri_contacts(rp["tris"], sp["tris"])[0]:
                    break
                y -= 0.005 / U
        self.memo[key] = None if y is None else round(float(y), 6)
        return self.memo[key]

    def _carriage_part(self, st, member, name):
        """TASK_370b: an optional part the ALM pick's part rules show that is not its pylon: it does not come within CARRIER_TOUCH_M of the
        airframe the station has without any pick (fixed body + parts visible by default) - a rack / launcher / pod hung from the pylon - or
        it lies further than CARRIER_NEAR_M from the station point (another station's part the stock option happens to show). A part named
        as a pylon ("pyl") always stays."""
        af = self.af_for(st)
        key = ("CP", id(af), member["system"], member["station"], name)
        c = self.__dict__.setdefault("_carrmemo", {})
        if key in c:
            return c[key]
        idx = [i for i, p in enumerate(af.parts) if p["name"] == name and p["cls"] == "body"]
        pts = af._points(idx).astype(np.float64) if idx else np.zeros((0, 3))
        res = False
        if "pyl" in name.lower():                          # a pylon by name stays (Mirage 2000D pyl_bomb_center hangs from pyl_center)
            pts = pts[:0]
        if len(pts):
            gk = ("CG", id(af))
            if gk not in c:
                base = tuple(i for i, p in enumerate(af.parts) if p["cls"] == "body" and (not p["optional"] or p["name"] not in self.default_hidden))
                bp = self._af_points(af, base)
                c[gk] = geo.PointGrid(bp, 0.10) if len(bp) else None
            g = c[gk]
            d = float(g.nearest(pts).min()) if g is not None else np.inf
            _, gst = _station(self.ac, member["system"], member["station"])
            ds = float(np.linalg.norm(pts - np.asarray(gst["position"], float) * U, axis=1).min())
            res = not (np.isfinite(d) and d <= CARRIER_TOUCH_M) or ds > CARRIER_NEAR_M
        c[key] = res
        return res

    def _af_points(self, af, body):
        k = (id(af), body)
        c = self.__dict__.setdefault("_afpts", {})
        if k not in c:
            c[k] = af._points(list(body)).astype(np.float64)
        return c[k]

    def alm_lift(self, st_id, a):
        """TASK_370b: meters to raise an ALM rack (negative: lower) along its station's up axis so that its top meets the visible
        airframe above it (LIFT_CLEAR_M left). Height-field match in the station frame: per LIFT_CELL_M column under the rack, the lowest
        visible body sample above the rack's lowest point in that column minus the rack's top there; the smallest over all columns.
        0.0 = nothing within LIFT_UP_M above (the rack stays at the station point, the floating check decides) or a correction below
        LIFT_MIN_M."""
        st = self.by_id[st_id]
        if st["bay"] or not self.parts:
            return 0.0
        g = self.lib.get(a["container"])
        if g is None:
            return 0.0
        m = a["_member"]
        _, gst = _station(self.ac, m["system"], m["station"])
        hidden = self.hidden_for(st_id, a)
        af = self.af_for(st)
        body = tuple(af.select("body", hidden))
        key = ("L", a["container"], m["system"], m["station"], body)
        if key in self.memo:
            return self.memo[key]
        R = mesh.euler(gst["rotation"])
        base = np.asarray(gst["position"], float) * U
        rl = np.asarray(g["pts"], np.float64)              # the rack's samples in its own (= the station's) frame
        afp = self._af_points(af, body)
        lift = 0.0
        if len(afp) and len(rl):
            al = (afp - base) @ R                          # airframe samples in the station frame
            lo, hi = rl.min(axis=0), rl.max(axis=0)
            c = LIFT_CELL_M
            sel = ((al[:, 0] >= lo[0] - c) & (al[:, 0] <= hi[0] + c) & (al[:, 2] >= lo[2] - c) & (al[:, 2] <= hi[2] + c)
                   & (al[:, 1] > lo[1]) & (al[:, 1] < hi[1] + LIFT_UP_M + 0.05))
            al = al[sel]
            if len(al):
                ri = np.floor((rl[:, [0, 2]] - lo[[0, 2]]) / c).astype(np.int64)
                nx, nz = int(ri[:, 0].max()) + 1, int(ri[:, 1].max()) + 1
                cid = ri[:, 0] * nz + ri[:, 1]
                top = np.full(nx * nz, -np.inf)
                bot = np.full(nx * nz, np.inf)
                np.maximum.at(top, cid, rl[:, 1])
                np.minimum.at(bot, cid, rl[:, 1])
                ai = np.floor((al[:, [0, 2]] - lo[[0, 2]]) / c).astype(np.int64)
                ok = (ai[:, 0] >= 0) & (ai[:, 0] < nx) & (ai[:, 1] >= 0) & (ai[:, 1] < nz)
                ai, al = ai[ok], al[ok]
                aid = ai[:, 0] * nz + ai[:, 1]
                above = np.isfinite(top[aid]) & (al[:, 1] > bot[aid] + 0.005)
                if above.any():
                    d = float((al[above, 1] - top[aid[above]]).min()) - LIFT_CLEAR_M
                    if d <= LIFT_UP_M:
                        lift = max(d, -LIFT_DOWN_M)
                # the pick's own pylon (an optional part its rules show) hanging below the rack (Mirage 2000D centerline: the station point is
                # the fuselage hardpoint, pyl_bomb_center hangs under it): the rack goes under that pylon
                pyl = tuple(i for i in body if af.parts[i]["optional"] and af.parts[i]["name"] in self.default_hidden)
                if pyl:
                    pp = (self._af_points(af, pyl) - base) @ R
                    pi = np.floor((pp[:, [0, 2]] - lo[[0, 2]]) / c).astype(np.int64)
                    okp = (pi[:, 0] >= 0) & (pi[:, 0] < nx) & (pi[:, 1] >= 0) & (pi[:, 1] < nz)
                    pp, pid = pp[okp], pi[okp, 0] * nz + pi[okp, 1]
                    okp = np.isfinite(top[pid])
                    pp, pid = pp[okp], pid[okp]
                    if len(pp):
                        low = np.full(nx * nz, np.inf)
                        np.minimum.at(low, pid, pp[:, 1])
                        cols = np.isfinite(low)
                        if np.median(low[cols]) < np.median(bot[cols]):
                            dp = float((low[cols] - top[cols]).min()) - LIFT_CLEAR_M
                            if -LIFT_UNDER_M <= dp < lift - 0.02:
                                lift = dp
                if lift:
                    lift = self._lift_refine(st, a, g, R, base, body, lift)
        if abs(lift) < LIFT_MIN_M:
            lift = 0.0
        self.memo[key] = round(lift, 4)
        return self.memo[key]

    def _lift_refine(self, st, a, g, R, base, body, lift):
        """The height-field columns are LIFT_CELL_M wide: where the rack mesh alone is still further than LIFT_GAP_M from the visible airframe
        (nearest-sample distance, as the floating check measures it), raise it by the rest (twice at most) unless that makes it hit."""
        from .check import check_instance, SECTOR_COS
        af = self.af_for(st)
        up = R @ np.array([0.0, 1.0, 0.0])
        gear = af.select("gear", self.hidden_for(st["id"], a))

        def gap(l):
            pc = geo._place(a["container"], g, R, base + up * l)
            inst = {"pieces": [pc], "up": up, "pos": base + up * l, "station_up": up, "axis": R @ np.array([0.0, 0.0, 1.0])}
            r = check_instance(af, inst, list(body), gear, self.margin, self.rng, SECTOR_COS)
            return r["gap_m"], r["status"]

        for _ in range(2):
            gm, stt = gap(lift)
            if gm is None or gm <= LIFT_GAP_M or lift + gm - 0.006 > LIFT_UP_M:
                break
            nl = lift + gm - 0.006
            g2, s2 = gap(nl)
            if s2 == "hit" or g2 is None or g2 >= gm:
                break
            lift = nl
        return lift

    def _rack_pylon(self, st, fam):
        """TASK_352: the pylon (racks.pylon_map) when this family is one its rack positions carry (or was added from them)."""
        rp = self.rack_pylon.get(st["id"])
        if rp is None:
            return None
        pos = set(rp["positions"])
        if not fam["options"] or any("%d.%d" % (o["system"], o["station"]) in pos for o in st["options"][1:] if o["id"] in fam["options"]):
            return rp
        return None

    def _member(self, st, fam):
        rp = self._rack_pylon(st, fam)
        if rp is not None:
            return {"system": rp["system"], "station": rp["station"]}
        o = next((o for o in st["options"][1:] if o["id"] in fam["options"]), None)
        if o is None:                                       # TASK_366 CHART_NEW_FAMILY: a family without stock options here
            m = st["members"][0]
            return {"system": m["system"], "station": m["station"]}
        return {"system": o["system"], "station": o["station"]}

    @staticmethod
    def _single_index(w, gname, rack):
        """The position of a TER / MER group that carries ONE store: the bottom (center) station, front first."""
        pos = [np.asarray(p, float) for p in _group(w, gname)["positions"]]
        return min(range(len(pos)), key=lambda i: (round(pos[i][1], 5), -round(pos[i][2], 5), abs(pos[i][0])))
