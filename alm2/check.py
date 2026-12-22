"""check: geometry of every sheet option, mesh against mesh.  Rules are documented in FORMAT.md
("Geometry check"); in short, with margin M (default 0.05 m):

store vs airframe   Every placed store is compared with the visible airframe (main mesh, sub-models
                    that the option's stock loadout does not hide).  The store legitimately touches
                    what carries it, so one "carrier sector" is exempt: the 75 degree half-angle
                    around the store's axis that holds most of its contact with the airframe, chosen
                    among five plausible mount directions (world up, the station's up, the store's
                    up, world down, inboard).  Outside that sector: airframe inside the store volume
                    = "hit", closer than M = "close".
store vs store      Options of different sheet stations whose volumes overlap ("overlap") or come
                    closer than M ("clearance") become rows of the conflicts table.
within one option   Stores of a multi-store position group against each other (reported only).
gear / ground       Distance to the landing gear sub-models in their modeled pose, and height above
                    the ground plane through [General] GroundPivot, where the aircraft has them.
bays                Stations whose stores are hidden inside a bay are not measured, only counted.
"""
import hashlib
import json
import os
import time

import numpy as np

from . import config, geo, layers as layers_mod, mesh, meshsig, scan, split

VERSION = 7
SECTOR_COS = float(np.cos(np.radians(75.0)))
CONTACT = 0.03        # m: a store sample this close to the airframe counts as touching it
CELL = 0.10           # m: grid cell = the largest distance that is measured
HIT_DEPTH = 0.02      # m
HIT_POINTS = 5
GROUP_PAIRS = 24     # closest store pairs measured inside one multi-store option


def _sig(obj):
    return hashlib.sha1(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()


def signature(ac, sheet, stores, margin):
    """Everything the result depends on; aircraft that share model, stations and stores share a result."""
    used = set()
    for st in sheet["stations"]:
        for o in st["options"][1:]:
            for v in o["variants"]:
                if v["store"]:
                    used.add(v["store"])
                if v["round"]:
                    used.add(v["round"])
    hp = [{k: w[k] for k in ("index", "stations", "groups", "open_animation", "hide_weapons_key")}
          for w in ac["weapon_systems"] if w["hardpoint"]]
    return _sig([VERSION, margin, ac["model"], ac["submodels"], ac["ground_pivot"], ac["grounded_pitch"], hp,
                 [(l["name"], l["nation"], l["hide"]) for l in ac["loadouts"]],
                 [(st["id"], st["bay"], st["carriage"], [(o["id"], o["loadouts"][:1]) + ((o["mirror_option"],) if o.get("mirror_option") else ())
                                                          for o in st["options"][1:]])
                  for st in sheet["stations"]],
                 [(n, stores[n]["model"], stores[n]["layer"], stores[n]["attachments"], stores[n]["round"])
                  for n in sorted(used) if stores.get(n)],
                 [[p["station"], p["option"]] for pr in sheet["presets"] for p in pr["picks"]]] + split.signature_part(ac["name"])
                + split.side_signature(split.sheet_side_parts(sheet))
                + meshsig.element(ac, stores, used))          # TASK_358: models whose geometry differs from the baseline


class Airframe:
    def __init__(self, parts, step):
        self.parts = parts
        self.step = step
        self._grid = {}
        self.box = None

    def set_region(self, lo, hi):
        self.box = (np.asarray(lo, np.float32) - 0.3, np.asarray(hi, np.float32) + 0.3)
        self._grid.clear()

    def _local(self, tris):
        lo, hi = self.box
        tmin, tmax = tris.min(axis=1), tris.max(axis=1)
        return tris[((tmax >= lo) & (tmin <= hi)).all(axis=1)]

    def _points(self, idx):
        ts = [self._local(self.parts[i]["tris"]) for i in idx]
        ts = [t for t in ts if len(t)]
        if not ts:
            return np.zeros((0, 3), np.float32)
        pts = geo.sample(np.concatenate(ts), self.step)
        lo, hi = self.box
        return pts[((pts >= lo) & (pts <= hi)).all(axis=1)]

    def grid(self, key, idx):
        """One grid for a group of parts: 'body' = every fixed body part, 'gear', or one optional part."""
        if key not in self._grid:
            self._grid[key] = geo.PointGrid(self._points(idx), CELL)
        return self._grid[key]

    def select(self, cls, hidden):
        return [i for i, p in enumerate(self.parts) if p["cls"] == cls and not (p["optional"] and p["name"] in hidden)]

    def nearest(self, pts, idx):
        """-> (distance to the fixed parts of idx, nearest fixed sample, {optional part index: (distance, sample)})."""
        none = (np.full(len(pts), np.inf, np.float32), np.zeros((len(pts), 3), np.float32))
        if not idx:
            return none[0], none[1], {}
        cls = self.parts[idx[0]]["cls"]
        fixed = [i for i in idx if not self.parts[i]["optional"]]
        d, near = self.grid(cls, [i for i, p in enumerate(self.parts) if p["cls"] == cls and not p["optional"]]) \
            .nearest(pts, True) if fixed else none
        opt = {i: self.grid(("part", i), [i]).nearest(pts, True) for i in idx if self.parts[i]["optional"]}
        return d, near, opt

    def tris_of(self, idx):
        out = [self.parts[i]["tris"] for i in idx if len(self.parts[i]["tris"])]
        return np.concatenate(out) if out else np.zeros((0, 3, 3), np.float32)


def _directions(inst, x):
    """Plausible mount directions, in order of preference."""
    c = [("up", np.array([0.0, 1.0, 0.0])), ("station", inst["station_up"]), ("store", inst["up"]),
         ("down", np.array([0.0, -1.0, 0.0]))]
    if abs(x) > config.CENTER_TOL_M:
        c.append(("inboard", np.array([-np.sign(x), 0.0, 0.0])))
    out = []
    for n, v in c:
        if not any(np.allclose(v, w, atol=1e-3) for _, w in out):
            out.append((n, v))
    return out


def _radial_cos(pts, center, axis, d):
    """cos of the angle between each point's radial direction (about the store axis) and direction d."""
    rel = pts - center
    rad = rel - np.outer(rel @ axis, axis)
    dp = d - (d @ axis) * axis
    n1 = np.linalg.norm(rad, axis=1)
    n2 = np.linalg.norm(dp)
    if n2 < 1e-6:
        return np.full(len(pts), -1.0)
    out = (rad @ dp) / np.maximum(n1 * n2, 1e-9)
    out[n1 < 1e-4] = -1.0
    return out


def check_instance(af, inst, body_idx, gear_idx, margin, rng, sector_cos=SECTOR_COS):
    """One placed store (with its rounds) against the airframe."""
    pts = np.concatenate([p["pts"] for p in inst["pieces"]])
    step = max(p["step"] for p in inst["pieces"])
    res = {"status": "ok", "clearance_m": None, "depth_m": 0.0, "gap_m": None, "direction": "", "gear_m": None,
           "carrier_part": ""}
    d, near, d_opt = af.nearest(pts, body_idx)
    # an optional sub-model (rack, launcher, pylon that stock loadouts show and hide) in contact with
    # the store is what carries it: the one with the most contact is left out of the comparison
    carrier, best_n = None, 0
    for i, (di, _) in d_opt.items():
        n = int((di < CONTACT).sum())
        if n > best_n:
            carrier, best_n = i, n
    gap = d
    for i, (di, ni) in d_opt.items():
        gap = np.minimum(gap, di)
        if i != carrier:
            closer = di < d
            near = np.where(closer[:, None], ni, near)
            d = np.minimum(d, di)
    if carrier is not None:
        res["carrier_part"] = af.parts[carrier]["name"]
        body_idx = [i for i in body_idx if i != carrier]
    res["gap_m"] = float(gap.min()) if np.isfinite(gap).any() else None
    center = pts.mean(axis=0).astype(np.float64)
    axis = inst["axis"]
    # the carrier sector: the first plausible mount direction that holds (nearly) the most contact
    touching = d < CONTACT
    scored = []
    for name, v in _directions(inst, inst["pos"][0]):
        scored.append((int((touching & (_radial_cos(pts, center, axis, v) >= sector_cos)).sum()), name, v))
    top = max(s[0] for s in scored)
    _, dname, dvec = next(s for s in scored if s[0] >= 0.9 * top)
    res["direction"] = dname if touching.any() else ""
    exempt = _radial_cos(pts, center, axis, dvec) >= sector_cos
    free = ~exempt
    # clearance: airframe material outside the carrier sector closer than the margin
    m = d < margin + step * 0.5
    if m.any():
        outside = _radial_cos(near[m].astype(np.float64), center, axis, dvec) < sector_cos
        if outside.any():
            res["status"] = "close"
            res["clearance_m"] = round(max(0.0, float(d[m][outside].min()) - step * 0.5), 3)
    # penetration: store samples outside the carrier sector that lie inside the airframe solid
    cand = np.nonzero(free & touching)[0]
    probe = np.nonzero(free)[0]
    if len(probe) > 24:
        probe = probe[rng.choice(len(probe), 24, replace=False)]
    test = None
    if len(cand):
        if len(cand) > 300:
            cand = cand[rng.choice(len(cand), 300, replace=False)]
        test = np.unique(np.concatenate([cand, probe]))
    elif len(probe):
        test = probe
    if test is not None and len(test):
        T = af.tris_of(body_idx)
        ins = geo.parity_inside(pts[test], T)
        if not len(cand) and ins.sum() >= len(test) * 0.5 and len(probe):
            # nothing touches but the probes are inside: the store is buried; test a larger sample
            more = np.nonzero(free)[0]
            if len(more) > 300:
                more = more[rng.choice(len(more), 300, replace=False)]
            test = more
            ins = geo.parity_inside(pts[test], T)
        if int(ins.sum()) >= HIT_POINTS:
            dd = d[test][ins]
            depth = float(np.where(np.isfinite(dd), dd, CELL).max())
            if depth >= HIT_DEPTH:
                res["status"] = "hit"
                res["depth_m"] = round(depth, 3)
                res["clearance_m"] = 0.0
    if gear_idx:
        dg, _, dg_opt = af.nearest(pts, gear_idx)
        for di, _ in dg_opt.values():
            dg = np.minimum(dg, di)
        if np.isfinite(dg).any():
            res["gear_m"] = round(max(0.0, float(dg.min()) - step * 0.5), 3)
    return res


def pair_distance(a, b, margin, rng):
    """Two placed instances of different options -> (kind, distance, depth) or None when clear."""
    pa = a.setdefault("all", np.concatenate([p["pts"] for p in a["pieces"]]))
    pb = b.setdefault("all", np.concatenate([p["pts"] for p in b["pieces"]]))
    step = max(max(p["step"] for p in a["pieces"]), max(p["step"] for p in b["pieces"]))
    reach = margin + step
    sel = ((pa >= b["box"][0] - reach) & (pa <= b["box"][1] + reach)).all(axis=1)
    if not sel.any():
        return None
    pa = pa[sel]
    if "grid" not in b:
        b["grid"] = geo.PointGrid(pb, CELL)
    d = b["grid"].nearest(pa)
    if not np.isfinite(d).any():
        return None
    dm = float(d.min())
    if dm >= margin + step * 0.5:
        return None
    depth = 0.0
    near_a = np.nonzero(d < CONTACT)[0]
    if len(near_a):
        if len(near_a) > 200:
            near_a = near_a[rng.choice(len(near_a), 200, replace=False)]
        tb = np.concatenate([p["tris"] for p in b["pieces"]])
        ins = geo.parity_inside(pa[near_a], tb)
        if ins.sum() >= HIT_POINTS:
            depth = float(d[near_a][ins].max())
        if "grid" not in a:
            a["grid"] = geo.PointGrid(a["all"], CELL)
        selb = ((pb >= a["box"][0] - reach) & (pb <= a["box"][1] + reach)).all(axis=1)
        pb = pb[selb]
        d2 = a["grid"].nearest(pb)
        near_b = np.nonzero(d2 < CONTACT)[0]
        if len(near_b):
            if len(near_b) > 200:
                near_b = near_b[rng.choice(len(near_b), 200, replace=False)]
            ta = np.concatenate([p["tris"] for p in a["pieces"]])
            ins2 = geo.parity_inside(pb[near_b], ta)
            if ins2.sum() >= HIT_POINTS:
                depth = max(depth, float(d2[near_b][ins2].max()))
    if depth >= HIT_DEPTH:
        # how deep: samples of each store anywhere inside the other, distance to the other's surface
        for x, y in ((a, b), (b, a)):
            px, py = x["all"], y["all"]
            inside_box = ((px >= y["box"][0]) & (px <= y["box"][1])).all(axis=1)
            idx = np.nonzero(inside_box)[0]
            if len(idx) > 250:
                idx = idx[rng.choice(len(idx), 250, replace=False)]
            if len(idx):
                ins3 = geo.parity_inside(px[idx], np.concatenate([p["tris"] for p in y["pieces"]]))
                if ins3.any():
                    depth = max(depth, float(geo.brute_min(px[idx][ins3], py).max()))
        return "overlap", 0.0, round(depth, 3)
    return "clearance", round(max(0.0, dm - step * 0.5), 3), 0.0


def geo_key(stores, name):
    """Stores that share model and rounds have the same geometry."""
    s = stores.get(name) or {}
    return json.dumps([s.get("model"), s.get("round"), s.get("attachments"), s.get("layer") if ".obj" in str(s.get("model")) else ""],
                      sort_keys=True)


def _bbox(inst):
    lo = np.min([p["pts"].min(axis=0) for p in inst["pieces"]], axis=0)
    hi = np.max([p["pts"].max(axis=0) for p in inst["pieces"]], axis=0)
    return lo, hi


def build_instances(lib, ac, sheet):
    """{(station id, option id): [(store, [instances])]} - one entry per distinct store of the option
    (a date-based option has several) that has a mesh."""
    out = {}
    hp = {w["index"]: w for w in ac["weapon_systems"] if w["hardpoint"]}
    for st in sheet["stations"]:
        for o in st["options"][1:]:
            gst = next(s for s in hp[o["system"]]["stations"] if s["index"] == o["station"])
            st_up = mesh.euler(gst["rotation"]) @ np.array([0.0, 1.0, 0.0])
            placs = geo.placements(ac, o["system"], o["station"], o["group"])
            per_store = []
            for store in dict.fromkeys(v["store"] for v in o["variants"] if v["store"]):
                insts = []
                pseudo = {"store": store, "system": o["system"], "station": o["station"], "group": o["group"]}
                for (pos, rot), inst in zip(placs, lib.instances(ac, pseudo)):
                    if not inst["pieces"]:
                        continue
                    inst["station_up"] = st_up
                    inst["axis"] = mesh.euler(rot) @ np.array([0.0, 0.0, 1.0])     # the store's long axis
                    inst["box"] = _bbox(inst)
                    insts.append(inst)
                if insts:
                    per_store.append((store, insts))
            out[(st["id"], o["id"])] = per_store
    return out


def check_aircraft(models, lib, ac, sheet, stores, margin, overrides=()):
    rng = np.random.default_rng(12345)
    res = {"aircraft": ac["name"], "version": VERSION, "margin_m": margin, "model": "ok",
           "airframe": [], "conflicts": [], "pairs": [], "stats": {}}
    parts = geo.assemble(models, ac)
    # TASK_344b: a split sub-model (F-14 Phoenix pallets) is checked per island; an island is there only with its own station
    parts, _ = split.split_parts(parts, ac)
    # TASK_350 / TASK_353: a side-split part (the sheet's parts[].split.by "side") is checked per side half; a half is there only
    # while a station of its side shows the part by the sheet's rules in the context loadout
    parts, _ = split.split_sides(parts, ac, names=split.sheet_side_parts(sheet))
    rule_of = {r["name"]: r for r in sheet.get("parts", [])}
    opt_of = {(st_["id"], o["id"]): o for st_ in sheet["stations"] for o in st_["options"][1:]}
    preset_picks = {pr["name"] + ("@" + pr["nation"] if pr.get("nation") else ""):
                    {p_["station"]: opt_of[(p_["station"], p_["option"])] for p_ in pr["picks"] if (p_["station"], p_["option"]) in opt_of}
                    for pr in sheet.get("presets", [])}
    if not parts:
        res["model"] = "missing"
    af = Airframe(parts, config.SAMPLE_M)
    insts = build_instances(lib, ac, sheet)
    boxes = [i["box"] for v in insts.values() for _, ii in v for i in ii]
    if boxes and parts:
        af.set_region(np.min([b[0] for b in boxes], axis=0), np.max([b[1] for b in boxes], axis=0))
    lo_by_name = {l["name"] + ("@" + l["nation"] if l["nation"] else ""): l for l in ac["loadouts"]}
    # TASK_350: an option added by mirror completion has no stock loadout; its context is its source option's, seen from the
    # other side (side-specific parts of the hide list swapped for their mirror-named twins)
    from . import mirror as mirror_mod
    src_ctx = {}
    by_oid = {o["id"]: o for st_ in sheet["stations"] for o in st_["options"][1:]}
    sub_names = [s_["name"] for s_ in ac["submodels"]]
    for st_ in sheet["stations"]:
        for o in st_["options"][1:]:
            so = by_oid.get(o.get("mirror_option", ""))
            if so is not None and so["loadouts"] and so["loadouts"][0] in lo_by_name:
                src_ctx[o["id"]] = (so["loadouts"][0], set(mirror_mod.mirror_hide(lo_by_name[so["loadouts"][0]]["hide"], sub_names)))
    gp = ac["ground_pivot"]
    if gp:
        th = np.radians(ac["grounded_pitch"])
        g_n = np.array([0.0, np.cos(th), -np.sin(th)])
        g_p = np.asarray(gp, float) * config.UNIT_M
    inst_memo = {}
    rank_of = {"ok": 0, "close": 1, "hit": 2}
    # ---- store vs airframe, gear, ground, inside one option -----------------
    for st in sheet["stations"]:
        for o in st["options"][1:]:
            key = (st["id"], o["id"])
            row = {"station": st["id"], "option": o["id"], "store": "", "status": "ok", "clearance_m": None,
                   "depth_m": 0.0, "gap_m": None, "direction": "", "carrier_part": "", "gear_m": None,
                   "ground_m": None, "group_m": None,
                   "context": o["loadouts"][0] if o["loadouts"] else (src_ctx[o["id"]][0] if o["id"] in src_ctx else ""),
                   "instances": sum(len(ii) for _, ii in insts.get(key, []))}
            if st["bay"]:
                row["status"] = "exempt-bay"
                res["airframe"].append(row)
                continue
            if not insts.get(key):
                row["status"] = "no-mesh"
                res["airframe"].append(row)
                continue
            if not parts:
                row["status"] = "no-airframe"
                res["airframe"].append(row)
                continue
            ctx = lo_by_name.get(row["context"])
            hidden = set(ctx["hide"]) if ctx else set()
            if not o["loadouts"] and o["id"] in src_ctx:
                hidden = set(src_ctx[o["id"]][1])
            if ctx:
                on = split.loaded_members(ctx)
                mirrored_ctx = not o["loadouts"] and o["id"] in src_ctx
                for p_ in parts:
                    if p_.get("split_of") and p_.get("side"):
                        r_ = rule_of.get(p_["split_of"])
                        # an option mirror completion added is checked in its source's loadout seen from the other side
                        sd = {"L": "R", "R": "L"}[p_["side"]] if mirrored_ctx else p_["side"]
                        if p_["split_of"] in hidden or (r_ is not None and not split.side_present(
                                r_, sheet["stations"], sd, preset_picks.get(row["context"], {}))):
                            hidden.add(p_["name"])
                    elif p_.get("split_of") and (p_["split_of"] in hidden or p_["station"] not in on):
                        hidden.add(p_["name"])
            body_idx, gear_idx = af.select("body", hidden), af.select("gear", hidden)
            recessed = st["carriage"].lower() in ("semirecessed", "conformal", "tangential")
            worst = None
            for store, ii in insts[key]:
                for n_i, inst in enumerate(ii):
                    mk = (geo_key(stores, store), o["system"], o["station"], o["group"], n_i, tuple(body_idx), tuple(gear_idx))
                    if mk not in inst_memo:
                        inst_memo[mk] = check_instance(af, inst, body_idx, gear_idx, margin, rng,
                                                       0.0 if recessed else SECTOR_COS)
                    r = inst_memo[mk]
                    score = (rank_of[r["status"]], r["depth_m"], -(r["clearance_m"] if r["clearance_m"] is not None else 9))
                    if worst is None or score > worst[0]:
                        worst = (score, r, store)
                    if r["gear_m"] is not None:
                        row["gear_m"] = r["gear_m"] if row["gear_m"] is None else min(row["gear_m"], r["gear_m"])
                    if r["gap_m"] is not None:
                        row["gap_m"] = r["gap_m"] if row["gap_m"] is None else min(row["gap_m"], r["gap_m"])
                if gp:
                    h = min(float(((p["pts"].astype(np.float64) - g_p) @ g_n).min()) for i in ii for p in i["pieces"])
                    row["ground_m"] = round(h, 3) if row["ground_m"] is None else min(row["ground_m"], round(h, 3))
                if len(ii) > 1:
                    gkey = (geo_key(stores, store), o["system"], o["station"], o["group"], "group")
                    if gkey not in inst_memo:
                        gm = None
                        cand = []
                        for x in range(len(ii)):
                            for y in range(x + 1, len(ii)):
                                if (ii[x]["box"][0] > ii[y]["box"][1] + margin).any() or (ii[y]["box"][0] > ii[x]["box"][1] + margin).any():
                                    continue
                                cand.append((float(np.linalg.norm(ii[x]["pos"] - ii[y]["pos"])), x, y))
                        for _, x, y in sorted(cand)[:GROUP_PAIRS]:
                            pr = pair_distance(ii[x], ii[y], margin, rng)
                            if pr:
                                v = -pr[2] if pr[0] == "overlap" else pr[1]
                                gm = v if gm is None else min(gm, v)
                        inst_memo[gkey] = gm
                    gm = inst_memo[gkey]
                    if gm is not None:
                        row["group_m"] = gm if row["group_m"] is None else min(row["group_m"], gm)
            r = worst[1]
            row.update(status=r["status"], clearance_m=r["clearance_m"], depth_m=r["depth_m"], direction=r["direction"],
                       carrier_part=r["carrier_part"], store=worst[2])
            if row["gap_m"] is not None:
                row["gap_m"] = round(row["gap_m"], 3)
            if recessed and row["status"] == "close":
                row["status"] = "ok"            # the airframe is meant to be this close
            res["airframe"].append(row)
    # ---- store vs store between stations ------------------------------------
    stations = [st for st in sheet["stations"] if not st["bay"]]
    obox = {}
    for key, per in insts.items():
        bb = [i["box"] for _, ii in per for i in ii]
        if bb:
            obox[key] = (np.min([b[0] for b in bb], axis=0), np.max([b[1] for b in bb], axis=0))
    memo = {}
    together = {}
    for pr in sheet["presets"]:
        ids = {(p["station"], p["option"]) for p in pr["picks"]}
        label = pr["name"] + ("@" + pr["nation"] if pr["nation"] else "")
        for x in ids:
            together.setdefault(x, {})[label] = ids
    reach = margin + 0.02
    for a_i in range(len(stations)):
        for b_i in range(a_i + 1, len(stations)):
            sa, sb = stations[a_i], stations[b_i]
            for oa in sa["options"][1:]:
                ka = (sa["id"], oa["id"])
                if ka not in obox:
                    continue
                for ob in sb["options"][1:]:
                    kb = (sb["id"], ob["id"])
                    if kb not in obox:
                        continue
                    if (obox[ka][0] > obox[kb][1] + reach).any() or (obox[kb][0] > obox[ka][1] + reach).any():
                        continue
                    worst = None
                    for store_a, ia_list in insts[ka]:
                        for store_b, ib_list in insts[kb]:
                            mk = (geo_key(stores, store_a), oa["group"], oa["system"], oa["station"],
                                  geo_key(stores, store_b), ob["group"], ob["system"], ob["station"])
                            if mk not in memo:
                                w = None
                                for ia in ia_list:
                                    for ib in ib_list:
                                        if (ia["box"][0] > ib["box"][1] + reach).any() or (ib["box"][0] > ia["box"][1] + reach).any():
                                            continue
                                        pr = pair_distance(ia, ib, margin, rng)
                                        if pr and (w is None or (pr[2], -pr[1]) > (w[2], -w[1])):
                                            w = pr
                                memo[mk] = w
                            w = memo[mk]
                            if w and (worst is None or (w[2], -w[1]) > (worst[0][2], -worst[0][1])):
                                worst = (w, store_a, store_b)
                    if worst is None:
                        continue
                    w = worst[0]
                    stock = sorted(l for l, ids in together.get(ka, {}).items() if kb in ids)
                    res["conflicts"].append({"a": sa["id"], "a_option": oa["id"], "b": sb["id"], "b_option": ob["id"],
                                             "kind": w[0], "distance_m": w[1], "depth_m": w[2],
                                             "a_store": worst[1], "b_store": worst[2],
                                             "in_stock": stock, "enforce": not stock})
    # ---- left / right agreement ---------------------------------------------
    rows = {(r["station"], r["option"]): r for r in res["airframe"]}
    by_id = {st["id"]: st for st in sheet["stations"]}
    for st in sheet["stations"]:
        if st["side"] != "L" or not st["pair"]:
            continue
        other = by_id[st["pair"]]
        la = {(o["value"].split("|")[0], o["count"]): o for o in st["options"][1:]}
        ra = {(o["value"].split("|")[0], o["count"]): o for o in other["options"][1:]}
        for k in sorted(set(la) | set(ra)):
            if k not in la or k not in ra:
                res["pairs"].append({"left": st["id"], "right": other["id"], "store": k[0], "kind": "one-sided",
                                     "detail": "only on the %s station" % ("left" if k in la else "right")})
                continue
            a, b = rows.get((st["id"], la[k]["id"])), rows.get((other["id"], ra[k]["id"]))
            if not a or not b:
                continue
            ca = margin if a["clearance_m"] is None else a["clearance_m"]
            cb = margin if b["clearance_m"] is None else b["clearance_m"]
            if (a["status"] == "hit") != (b["status"] == "hit") or abs(ca - cb) > 0.03:
                res["pairs"].append({"left": st["id"], "right": other["id"], "store": k[0], "kind": "status",
                                     "detail": "%s %.3f / %s %.3f m clearance" % (a["status"], ca, b["status"], cb)})
            elif a["gap_m"] is not None and b["gap_m"] is not None and abs(a["gap_m"] - b["gap_m"]) > 0.03:
                res["pairs"].append({"left": st["id"], "right": other["id"], "store": k[0], "kind": "gap",
                                     "detail": "%.3f / %.3f m to the airframe" % (a["gap_m"], b["gap_m"])})
    c = {}
    for r in res["airframe"]:
        c[r["status"]] = c.get(r["status"], 0) + 1
    res["stats"] = {"options": len(res["airframe"]), "by_status": c, "conflicts": len(res["conflicts"]),
                    "conflicts_enforced": sum(1 for x in res["conflicts"] if x["enforce"]),
                    "pair_findings": len(res["pairs"])}
    return res


def load_overrides():
    if os.path.isfile(config.OVERRIDES):
        with open(config.OVERRIDES, encoding="utf-8") as fh:
            return json.load(fh).get("overrides", [])
    return []


def apply_overrides(res, overrides):
    """Mark findings a reviewer has declared false alarms (overrides.json); they stay in the reports."""
    name = res["aircraft"]
    for ov in overrides:
        if ov.get("aircraft", "*") not in ("*", name):
            continue
        if ov.get("kind") == "conflict":
            for c in res["conflicts"]:
                pair = {(c["a"], c.get("a_store", "")), (c["b"], c.get("b_store", ""))}
                want = {(ov.get("a", ""), ov.get("a_store", "")), (ov.get("b", ""), ov.get("b_store", ""))}
                if all(any((w[0] in ("", p[0])) and (w[1] in ("", p[1].split("|")[0])) for p in pair) for w in want):
                    c["override"] = ov.get("reason", "")
                    c["enforce"] = False
        elif ov.get("kind") == "airframe":
            for r in res["airframe"]:
                if ov.get("station", "") in ("", r["station"]) and \
                        ov.get("store", "") in ("", r.get("store", "")):
                    if r["status"] in ("hit", "close"):
                        r["override"] = ov.get("reason", "")
    return res


def run(only=None, margin=None, budget=150, fresh=False, verbose=True):
    t0 = time.time()
    margin = config.MARGIN_M if margin is None else margin
    aircraft, stores = scan.load()
    out = os.path.join(config.BUILD, "check")
    sig_dir = os.path.join(out, "_sig")
    os.makedirs(sig_dir, exist_ok=True)
    lay = layers_mod.open_layers()
    models = mesh.Models(lay)
    lib = geo.StoreLibrary(models, stores, config.SAMPLE_M)
    overrides = load_overrides()
    done = left = reused = 0
    for ac in aircraft:
        if only and ac["name"] not in only:
            continue
        sp = scan.step_sheet_path(ac["name"])
        if not os.path.isfile(sp):
            continue
        with open(sp, encoding="utf-8") as fh:
            sheet = json.load(fh)
        sig = signature(ac, sheet, stores, margin)
        rp = os.path.join(out, ac["name"] + ".json")
        if not fresh and os.path.isfile(rp):
            with open(rp, encoding="utf-8") as fh:
                old = json.load(fh)
            if old.get("signature") == sig:
                before = json.dumps(old, sort_keys=True)
                for row in old["conflicts"]:
                    if "override" in row:
                        del row["override"]
                        row["enforce"] = not row["in_stock"]
                for row in old["airframe"]:
                    row.pop("override", None)
                apply_overrides(old, overrides)
                if json.dumps(old, sort_keys=True) != before:
                    scan.dump(rp, old)                   # overrides.json changed
                continue
        if time.time() - t0 > budget:
            left += 1
            continue
        sf = os.path.join(sig_dir, sig + ".json")
        if os.path.isfile(sf) and not fresh:
            with open(sf, encoding="utf-8") as fh:
                res = json.load(fh)
            res["aircraft"] = ac["name"]
            res["same_as"] = res.get("first", "")
            reused += 1
        else:
            t1 = time.time()
            try:
                res = check_aircraft(models, lib, ac, sheet, stores, margin)
            except MemoryError:
                raise
            except Exception as e:                      # keep going; the failure is reported
                res = {"aircraft": ac["name"], "version": VERSION, "margin_m": margin, "model": "error: %r" % (e,),
                       "airframe": [], "conflicts": [], "pairs": [], "stats": {}}
            res["signature"] = sig
            res["first"] = ac["name"]
            res["seconds"] = round(time.time() - t1, 1)
            scan.dump(sf, res)
            if verbose:
                print("%-34s %5.1fs %s" % (ac["name"], res["seconds"], json.dumps(res["stats"])), flush=True)
        res["signature"] = sig
        apply_overrides(res, overrides)
        scan.dump(rp, res)
        done += 1
    print("check: %d aircraft done this run (%d by shared geometry), %d left" % (done, reused, left))
    if left == 0:
        from . import build
        build.run(only, verbose=verbose)
    return 2 if left else 0
