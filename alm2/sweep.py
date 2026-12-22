"""sweep: swing wings (ALM 2.0.3) - which options keep the wings of a variable-sweep aircraft from sweeping.

How the game moves the wings (AircraftAnimation.updateWingSweep, build 261130): the [WingSweep] wing models turn to the
angle of the Mach step (localEulerAngles (0, -a, 0) left, (0, a, 0) right) and the listed WingPylons turn the other way
((x, +a, z) / (x, -a, z)), so they keep pointing ahead while their wing sweeps.  A store goes with its Station<j>Parent;
a store without one stays where it was placed.

For every option of the sheet the step sweeps the wings from the lowest to the highest step angle, one degree at a time,
and records the first angle where
    touch   the store sinks into a part that moves differently: 2 cm inside it (alm2 check's "hit" depth) and 1 cm deeper
            than at the reference poses,
    fixed   the store does not swivel: it stays put while the wing that carries it sweeps away (the part it rests on, or
            the first part straight above it, moves), or it turns with the wing (a pylon that does not swivel),
and for two options of different stations that move differently, the first angle where the two stores overlap 2 cm
(check.pair_distance "overlap") while they did not at the reference poses.  Coming close or grazing is no clash: the
model's stores and airframe are not exact to the centimeter.  The reference poses are the lowest step angle and the
model's own pose (the spawn pose, where alm2 check measures the stores) when the sweep passes it.  The sheet gets
`wing_sweep` (FORMAT.md section 17); the plugin holds the wings at the last step before the first step a loadout cannot
reach.
"""
import hashlib
import json
import math
import os
import time

import numpy as np

from . import check, config, geo, layers as layers_mod, mesh, scan

VERSION = 1
U = config.UNIT_M
STEP_DEG = 1.0        # sampling of the sweep between the steps
TURN_DEG = 0.5        # a store that turns more than this with its wing hangs on a pylon that does not swivel
PART_M = 0.02         # the part carrying a store without parent has moved this far from it: it no longer carries it
UNDER_M = 0.5         # a store without parent whose first part straight above (this close) sweeps hangs on the wing
DEEPER_M = 0.01       # deeper than at the reference poses by this much (a clash is check.HIT_DEPTH inside and this deeper)


# ---------------------------------------------------------------- the [WingSweep] section
def _get(sec, key, default=""):
    for k, v in sec.items():
        if k.lower() == key.lower():
            return v
    return default


def _num(v, default=0.0):
    try:
        return float(str(v).strip())
    except ValueError:
        return default


def spec(sec):
    """[WingSweep] as AircraftLoader reads it (key -> value, any case) ->
    {left, right, left_pylons, right_pylons, rate, steps [{angle, mach}]} or None (no sweep).
    steps: the distinct angles of SweepAngle1..NumberOfAngles (a missing one reads 0), ascending, each with the
    SweepSpeed of its first entry.  The pylon lists are split on commas as the game splits them (no trimming)."""
    left, right = _get(sec, "LeftWingModel").strip(), _get(sec, "RightWingModel").strip()
    n = int(_num(_get(sec, "NumberOfAngles", "1"), 1.0))
    if not left or not right or n < 2:
        return None
    steps = {}
    for i in range(1, n + 1):
        steps.setdefault(_num(_get(sec, "SweepAngle%d" % i, "0")), _num(_get(sec, "SweepSpeed%d" % i, "0")))
    if len(steps) < 2:
        return None

    def pylons(key):
        v = _get(sec, key).strip()
        return [p for p in v.split(",") if p] if v else []
    return {"left": left, "right": right, "left_pylons": pylons("LeftWingPylons"), "right_pylons": pylons("RightWingPylons"),
            "rate": _num(_get(sec, "WingSweepDegreesPerSecond", "10"), 10.0),
            "steps": [{"angle": a, "mach": steps[a]} for a in sorted(steps)]}


def aircraft_spec(lay, ac):
    ini = lay.open("aircraft/%s.ini" % ac["name"])
    if ini is None or not ini.has("WingSweep"):
        return None
    return spec(dict(ini.items("WingSweep")))


# ---------------------------------------------------------------- how the parts move
def motion_keys(ac, sw):
    """Sub-model name -> what it moves with: the nearest listed pylon or wing up its parent chain (its name), else None."""
    subs = {s["name"]: s for s in ac["submodels"]}
    movers = {sw["left"], sw["right"]} | set(sw["left_pylons"]) | set(sw["right_pylons"])
    out = {}
    for s in ac["submodels"]:
        key, cur, depth = None, s, 0
        while cur is not None and depth < 20:
            if cur["name"] in movers:
                key = cur["name"]
                break
            cur = subs.get(cur["parent"]) if cur["parent"] else None
            depth += 1
        out[s["name"]] = key
    return out


def apply(M, pts):
    pts = np.asarray(pts, np.float64)
    return pts @ M[:3, :3].T + M[:3, 3]


def yaw(M):
    """Turn about the vertical of a move (degrees, + = nose to the right)."""
    f = M[:3, :3] @ np.array([0.0, 0.0, 1.0])
    return math.degrees(math.atan2(f[0], f[2]))


class Mover:
    """World transforms of the sub-models (meters) with the wings at a sweep angle, and the move of a sub-model from its
    spawn pose (the ini rotations, where the stores are placed) to that angle."""

    def __init__(self, ac, sw, scale_of=None):
        self.subs = {s["name"]: s for s in ac["submodels"]}
        self.sw = sw
        self.scale_of = scale_of or (lambda s: s["scale"])
        self.lp, self.rp = set(sw["left_pylons"]), set(sw["right_pylons"])
        self._inv = {}

    def _local(self, s, theta):
        rot = [float(v) for v in s["rotation"]]
        if theta is not None:
            n = s["name"]
            if n == self.sw["left"]:
                rot = [0.0, -theta, 0.0]
            elif n == self.sw["right"]:
                rot = [0.0, theta, 0.0]
            elif n in self.lp:
                rot = [rot[0], theta, rot[2]]
            elif n in self.rp:
                rot = [rot[0], -theta, rot[2]]
        M = np.eye(4)
        M[:3, :3] = mesh.euler(rot) @ np.diag(np.asarray(self.scale_of(s), float))
        M[:3, 3] = np.asarray(s["position"], float) * U
        return M

    def world(self, name, theta=None):
        """theta None = spawn pose."""
        chain, s = [], self.subs.get(name)
        while s is not None and len(chain) < 20:
            chain.append(s)
            s = self.subs.get(s["parent"]) if s["parent"] else None
        M = np.eye(4)
        for s in reversed(chain):
            M = M @ self._local(s, theta)
        return M

    def motion(self, key, theta):
        if key is None:
            return np.eye(4)
        if key not in self._inv:
            self._inv[key] = np.linalg.inv(self.world(key))
        return self.world(key, theta) @ self._inv[key]


def thetas(angles):
    """The angles to look at: every step angle and every STEP_DEG between the lowest and the highest; the first is the
    reference."""
    a0, a1 = min(angles), max(angles)
    out = {float(a) for a in angles}
    n = int(math.ceil((a1 - a0) / STEP_DEG - 1e-9))
    for i in range(n + 1):
        out.add(min(a1, a0 + i * STEP_DEG))
    return sorted(out)


def first_step(angles, theta):
    """Index of the first step the wings cannot reach when the stores clash at sweep `theta` (None: no clash)."""
    if theta is None:
        return None
    for k, a in enumerate(sorted(angles)):
        if a >= theta - 1e-9:
            return max(k, 1)
    return None


# ---------------------------------------------------------------- the measurement
class _Part:
    def __init__(self, p, step):
        self.name, self.key = p["name"], p["key"]
        self.only_with = bool(p.get("only_with"))        # shown only with the options that name it in their `with`
        self.tris = np.asarray(p["tris"], np.float32).reshape(-1, 3, 3)
        flat = self.tris.reshape(-1, 3)
        self.box = (flat.min(axis=0), flat.max(axis=0))
        self.pts = geo.sample(self.tris, step)
        self._grid = None

    @property
    def grid(self):
        if self._grid is None:
            self._grid = geo.PointGrid(self.pts, check.CELL)
        return self._grid


def _pts(inst):
    if "all" not in inst:
        inst["all"] = np.concatenate([p["pts"] for p in inst["pieces"]])
    return inst["all"]


def _distances(q, part, reach):
    """Query points (in the part's spawn frame) -> (closest distance or inf, (points near the part's box, their
    distances))."""
    sel = ((q >= part.box[0] - reach) & (q <= part.box[1] + reach)).all(axis=1)
    if not sel.any():
        return np.inf, None
    qs = q[sel]
    d = part.grid.nearest(qs)
    return (float(d.min()) if np.isfinite(d).any() else np.inf), (qs, d)


def _depth(qd, part, rng):
    """How deep the points that lie inside the part's solid are (0 = none, at most check.CELL)."""
    if qd is None:
        return 0.0
    q, d = qd
    near = np.nonzero(np.isfinite(d))[0]
    if not len(near):
        return 0.0
    if len(near) > 300:
        near = near[rng.choice(len(near), 300, replace=False)]
    ins = geo.parity_inside(q[near], part.tris)
    if int(ins.sum()) < check.HIT_POINTS:
        return 0.0
    return float(d[near][ins].max())


def _moved(inst, M):
    pieces = [{"store": p.get("store", ""), "pts": apply(M, p["pts"]).astype(np.float32),
               "tris": apply(M, np.asarray(p["tris"]).reshape(-1, 3)).reshape(-1, 3, 3).astype(np.float32),
               "step": p["step"]} for p in inst["pieces"]]
    allp = np.concatenate([p["pts"] for p in pieces])
    return {"pieces": pieces, "all": allp, "box": (allp.min(axis=0), allp.max(axis=0))}


def _box_moved(box, M):
    lo, hi = box
    c = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    m = apply(M, c)
    return m.min(axis=0), m.max(axis=0)


def _apart(a, b, reach):
    return bool((a[0] > b[1] + reach).any() or (b[0] > a[1] + reach).any())


def _first_above(pt, parts):
    """The part a vertical ray up from pt hits first -> (part, height above pt) or (None, inf)."""
    x, y, z = (float(v) for v in pt)
    best, best_t = None, np.inf
    for p in parts:
        lo, hi = p.box
        if not (lo[0] <= x <= hi[0] and lo[2] <= z <= hi[2] and hi[1] >= y):
            continue
        T = p.tris
        sel = (T[:, :, 0].min(axis=1) <= x) & (T[:, :, 0].max(axis=1) >= x) & \
              (T[:, :, 2].min(axis=1) <= z) & (T[:, :, 2].max(axis=1) >= z)
        if not sel.any():
            continue
        A, B, C = (T[sel, i].astype(np.float64) for i in range(3))
        den = (B[:, 2] - C[:, 2]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 2] - C[:, 2])
        ok = np.abs(den) > 1e-12
        den = np.where(ok, den, 1.0)
        l1 = ((B[:, 2] - C[:, 2]) * (x - C[:, 0]) + (C[:, 0] - B[:, 0]) * (z - C[:, 2])) / den
        l2 = ((C[:, 2] - A[:, 2]) * (x - C[:, 0]) + (A[:, 0] - C[:, 0]) * (z - C[:, 2])) / den
        l3 = 1.0 - l1 - l2
        h = l1 * A[:, 1] + l2 * B[:, 1] + l3 * C[:, 1]
        h = h[ok & (l1 >= -1e-9) & (l2 >= -1e-9) & (l3 >= -1e-9) & (h >= y - 1e-6)]
        if len(h) and float(h.min()) - y < best_t:
            best, best_t = p, max(0.0, float(h.min()) - y)
    return best, best_t


def _anchor(inst, P):
    """What carries a store that has no moving parent: (part, point on it) when that part sweeps, else None.
    The part it rests on (most samples within check.CONTACT), else the first part straight above its top (two of three
    rays along the top, within UNDER_M)."""
    pts = _pts(inst)
    best, best_n, centroid = None, 0, None
    for p in P:
        if _apart(inst["box"], p.box, check.CONTACT):
            continue
        c = p.grid.nearest(pts) < check.CONTACT
        if int(c.sum()) > best_n:
            best, best_n, centroid = p, int(c.sum()), pts[c].mean(axis=0)
    if best is not None:
        return (best, centroid) if best.key is not None else None
    top = pts[pts[:, 1] >= pts[:, 1].max() - 0.03]
    cx, cz, y = float(top[:, 0].mean()), float(top[:, 2].mean()), float(pts[:, 1].max())
    half = 0.25 * float(top[:, 2].max() - top[:, 2].min())
    hits = [_first_above((cx, y, cz + dz), P) for dz in (0.0, -half, half)]
    moving = [(p, t) for p, t in hits if p is not None and p.key is not None and t <= UNDER_M]
    if len(moving) < 2:
        return None
    p, t = moving[0]
    return p, np.array([cx, y + t, cz])


def evaluate(parts, items, motion, ths, spawn=None, rng=None, step=config.SAMPLE_M):
    """parts: [{name, key, tris (n,3,3) m, spawn pose, only_with}]; items: [{station, option, key, insts [check instances],
    with [names of only_with parts the option shows]}]; motion(key, theta) -> 4x4 move from the spawn pose (key None =
    does not move); ths: ascending angles, the first is the lowest; spawn: the model's own angle (the second reference
    when inside the range).
    -> {"solo": {(station, option): (angle, kind, part)}, "pairs": {((s, o), (s, o)): angle}}, the first angle of each
    clash."""
    rng = rng if rng is not None else np.random.default_rng(12345)
    P_all = [_Part(p, step) for p in parts if len(p["tris"])]
    base = [p for p in P_all if not p.only_with]
    refs = [ths[0]]
    if spawn is not None and ths[0] < spawn <= ths[-1]:
        refs.append(float(spawn))
    rest = [t for t in ths[1:]]
    thr = step * 0.5                               # surfaces this close may be inside each other: measure the depth
    reach = thr + step
    solo, pairs = {}, {}
    # ---- each option against the airframe -------------------------------------------------------
    for it in items:
        key = it["key"]
        insts = [i for i in it["insts"] if i["pieces"]]
        if not insts:
            continue
        names = set(it.get("with", ()))
        P = base + [p for p in P_all if p.only_with and p.name in names]
        others = [p for p in P if p.key != key]
        anchors = [_anchor(inst, P) if key is None else None for inst in insts]
        ref_state = {}
        hit = None
        for th in rest:
            M = motion(key, th)
            if key is not None and abs(yaw(M)) > TURN_DEG:
                hit = (th, "fixed", key)
                break
            for n, inst in enumerate(insts):
                if anchors[n] is not None:
                    p, a = anchors[n]
                    if np.linalg.norm(apply(motion(p.key, th), [a])[0] - apply(M, [a])[0]) > PART_M:
                        hit = (th, "fixed", p.name)
                        break
                pts = _pts(inst)
                for j, p in enumerate(others):
                    rel = np.linalg.inv(motion(p.key, th)) @ M
                    if _apart(_box_moved(inst["box"], rel), p.box, reach):
                        continue
                    g, qd = _distances(apply(rel, pts), p, reach)
                    if g >= thr:
                        continue
                    dep = _depth(qd, p, rng)
                    if dep < check.HIT_DEPTH:
                        continue
                    if (n, j) not in ref_state:
                        ref_state[(n, j)] = max(_depth(_distances(apply(np.linalg.inv(motion(p.key, r)) @ motion(key, r), pts),
                                                                  p, reach)[1], p, rng) for r in refs)
                    if dep >= ref_state[(n, j)] + DEEPER_M:
                        hit = (th, "touch", p.name)
                        break
                if hit:
                    break
            if hit:
                break
        if hit:
            solo[(it["station"], it["option"])] = hit
    # ---- two options of different stations ------------------------------------------------------
    for a_i in range(len(items)):
        for b_i in range(a_i + 1, len(items)):
            a, b = items[a_i], items[b_i]
            if a["station"] == b["station"] or a["key"] == b["key"]:
                continue
            ia_list = [i for i in a["insts"] if i["pieces"]]
            ib_list = [i for i in b["insts"] if i["pieces"]]
            if not ia_list or not ib_list:
                continue
            first = None
            r0 = {}
            for th in rest:
                rel = np.linalg.inv(motion(b["key"], th)) @ motion(a["key"], th)
                for x, ia in enumerate(ia_list):
                    for y, ib in enumerate(ib_list):
                        if _apart(_box_moved(ia["box"], rel), ib["box"], reach):
                            continue
                        r = check.pair_distance(_moved(ia, rel), ib, 0.0, rng)
                        if r is None or r[0] != "overlap":
                            continue
                        if (x, y) not in r0:
                            r0[(x, y)] = [check.pair_distance(_moved(ia, np.linalg.inv(motion(b["key"], ref)) @ motion(a["key"], ref)),
                                                              ib, 0.0, rng) for ref in refs]
                        if all(v is None or v[0] != "overlap" for v in r0[(x, y)]):
                            first = th
                            break
                    if first is not None:
                        break
                if first is not None:
                    break
            if first is not None:
                pairs[((a["station"], a["option"]), (b["station"], b["option"]))] = first
    return {"solo": solo, "pairs": pairs}


def le_sweep(tris, side=1):
    """Leading-edge sweep (degrees) of a wing panel: the most forward surface points across 30-90 % of its span,
    `side` +1 for a right wing (outboard = +x), -1 for a left one.  None when it cannot be measured."""
    pts = geo.sample(np.asarray(tris, np.float32).reshape(-1, 3, 3), 0.05)
    if len(pts) < 10:
        return None
    x, z = pts[:, 0] * side, pts[:, 2]
    x0, x1 = float(x.min()), float(x.max())
    span = x1 - x0
    if span < 0.5:
        return None
    edges = np.linspace(x0 + 0.3 * span, x0 + 0.9 * span, 13)
    xs, zs = [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = np.nonzero((x >= lo) & (x < hi))[0]
        if len(m):
            i = m[np.argmax(z[m])]
            xs.append(x[i])
            zs.append(z[i])
    if len(xs) < 3:
        return None
    slope = float(np.polyfit(xs, zs, 1)[0])
    return math.degrees(math.atan(-slope))


def sheet_data(sw, res, le0):
    """The sheet's wing_sweep block from the clash angles (step = the first step the wings cannot reach)."""
    angles = [s["angle"] for s in sw["steps"]]

    def deg(a):
        return None if le0 is None else int(math.floor(le0 + a + 0.5))
    solo = []
    for (st, opt), (th, kind, part) in sorted(res["solo"].items()):
        k = first_step(angles, th)
        if k is not None:
            solo.append({"station": st, "option": opt, "step": k, "kind": kind, "part": part})
    pairs = []
    for ((sa, oa), (sb, ob)), th in sorted(res["pairs"].items()):
        k = first_step(angles, th)
        if k is not None:
            pairs.append({"a": sa, "a_option": oa, "b": sb, "b_option": ob, "step": k})
    return {"steps": [{"angle": s["angle"], "deg": deg(s["angle"]), "mach": s["mach"]} for s in sw["steps"]],
            "solo": solo, "pairs": pairs}


# ---------------------------------------------------------------- one aircraft
def _scale_fn(models, ac):
    """Local scale of a sub-model exactly as geo.assemble resolves it (the ini Scale, else the prefab mesh's)."""
    m = ac["model"]
    prefab = models.prefab(m["ResourcesFolder"] + m["ResourcesRoot"]) if m["ResourcesRoot"] else None

    def find(s):
        own = mesh.child(prefab, s["mesh"]) if s["mesh"] else None
        if own is None and s["mesh"] and s["mesh_folder"] and s["root_mesh"]:
            alt = models.prefab(s["mesh_folder"] + s["root_mesh"])
            own = mesh.child(alt, s["mesh"])
            if own is None and alt and len(alt) == 1:
                own = next(iter(alt.values()))
        return own

    def scale_of(s):
        own = find(s) if s["mesh"] else None
        return s["scale"] if (s.get("scale_given") or own is None) else own.ls
    return scale_of


def _part_visibility(ac, sheet):
    """-> (visible(name) for parts shown whatever is picked, shown_with(station id, option) -> names of the parts the
    sheet's rules show only with that pick).  Rules as FORMAT.md section 5; hidden_when is not applied (a part a pick may
    hide stays in)."""
    from . import parts as parts_mod
    rules = {r["name"]: r for r in sheet.get("parts", [])}
    only = {n for n, r in rules.items() if r.get("default") == "hidden" or r.get("default_hidden")}
    subs = {s["name"]: s for s in ac["submodels"]}
    optional = set(ac.get("optional_parts", []))

    def visible(name):
        if name in only:
            return False
        if name in optional and name not in rules:
            return bool(subs.get(name, {}).get("visible", True))
        return True

    def shown_with(st_id, o):
        return [n for n in sorted(only) if any(parts_mod.cond_holds(c, {st_id: o}) for c in rules[n].get("shown_when", []))]
    return visible, only, shown_with


def sweep_aircraft(models, lib, ac, sheet, stores, sw, margin):
    res = {"aircraft": ac["name"], "version": VERSION, "status": "ok", "spec": sw, "le_deg": None, "data": None}
    subs = {s["name"]: s for s in ac["submodels"]}
    if sw["left"] not in subs or sw["right"] not in subs:
        res["status"] = "no-wings"
        return res
    keys = motion_keys(ac, sw)
    parts = geo.assemble(models, ac, keep_optional=True)
    if not parts:
        res["status"] = "no-model"
        return res
    visible, only, shown_with = _part_visibility(ac, sheet)
    use = [{"name": p["name"], "key": keys.get(p["name"]), "tris": p["tris"], "only_with": p["name"] in only} for p in parts
           if p["cls"] != "gear" and (p["name"] in only or visible(p["name"]))]
    mover = Mover(ac, sw, _scale_fn(models, ac))
    wing = next((p for p in parts if p["name"] == sw["right"]), None)
    if wing is not None:
        to0 = mover.world(sw["right"], 0.0) @ np.linalg.inv(mover.world(sw["right"]))
        le = le_sweep(apply(to0, wing["tris"].reshape(-1, 3)).reshape(-1, 3, 3), side=1)
        res["le_deg"] = None if le is None else round(le, 1)
    insts = check.build_instances(lib, ac, sheet)
    hp = {w["index"]: w for w in ac["weapon_systems"] if w["hardpoint"]}
    items = []
    for st in sheet["stations"]:
        if st["bay"]:
            continue
        for o in st["options"][1:]:
            gst = next((s for s in hp[o["system"]]["stations"] if s["index"] == o["station"]), None)
            parent = gst["parent"] if gst else ""
            items.append({"station": st["id"], "option": o["id"], "key": keys.get(parent) if parent else None,
                          "with": shown_with(st["id"], o),
                          "insts": [i for _, ii in insts.get((st["id"], o["id"]), []) for i in ii]})
    spawn = float(subs[sw["right"]]["rotation"][1]) % 360.0          # updateWingSweep reads the right wing's angle back
    ev = evaluate(use, items, mover.motion, thetas([s["angle"] for s in sw["steps"]]), spawn=spawn)
    res["data"] = sheet_data(sw, ev, res["le_deg"])
    return res


# ---------------------------------------------------------------- step
def _sig(obj):
    return hashlib.sha1(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()


def sheet_signature(sheet):
    """What the stored result refers to in a sheet: its stations and option ids."""
    return _sig([VERSION, [(st["id"], [o["id"] for o in st["options"][1:]]) for st in sheet["stations"]]])


def signature(ac, sheet, stores, sw, margin):
    return _sig([VERSION, sw, check.signature(ac, sheet, stores, margin)])


def load(name):
    p = os.path.join(config.BUILD, "sweep", name + ".json")
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    return None


def for_sheet(name, sheet):
    """The wing_sweep block for a sheet being built, when a result for exactly these stations and options exists."""
    res = load(name)
    if not res or not res.get("data") or res.get("sheet_signature") != sheet_signature(sheet):
        return None
    d = res["data"]
    if not d["solo"] and not d["pairs"]:
        return None                                   # nothing holds the wings: no block
    return d


def patch_sheet(name):
    """Put the current wing_sweep block into the built sheet (or take a stale one out) without rebuilding it - a rebuild
    would also refold every other step's result - and move the sheet's final_sha1 pins.  -> True when the sheet changed."""
    from . import build
    path = os.path.join(config.BUILD, "stations", name + ".json")
    if not os.path.isfile(path):
        return False
    with open(path, encoding="utf-8") as fh:
        sheet = json.load(fh)
    block = for_sheet(name, sheet)
    if sheet.get("wing_sweep") == block:
        return False
    sheet.pop("wing_sweep", None)
    if block:
        sheet["wing_sweep"] = block                   # last, as build.run adds it
    build.write_sheet(sheet)
    with open(path, "rb") as fh:
        sha = hashlib.sha1(fh.read()).hexdigest()
    for folder in ("stations_special", "stations_merge"):
        pin = os.path.join(config.BUILD, folder, name + ".json")
        if os.path.isfile(pin):
            with open(pin, encoding="utf-8") as fh:
                pre = json.load(fh)
            if "final_sha1" in pre:
                pre["final_sha1"] = sha
                build.write_sheet(pre, os.path.dirname(pin))
    return True


def run(only=None, budget=150, fresh=False, verbose=True):
    t0 = time.time()
    margin = config.MARGIN_M
    aircraft, stores = scan.load()
    out = os.path.join(config.BUILD, "sweep")
    os.makedirs(out, exist_ok=True)
    lay = layers_mod.open_layers()
    models = mesh.Models(lay)
    lib = geo.StoreLibrary(models, stores, config.SAMPLE_M)
    done = left = 0
    swept = []
    for ac in aircraft:
        if only and ac["name"] not in only:
            continue
        sp = os.path.join(config.BUILD, "stations", ac["name"] + ".json")
        if not os.path.isfile(sp):
            continue
        sw = aircraft_spec(lay, ac)
        if sw is None:
            continue
        swept.append(ac["name"])
        with open(sp, encoding="utf-8") as fh:
            sheet = json.load(fh)
        sig = signature(ac, sheet, stores, sw, margin)
        old = load(ac["name"])
        if not fresh and old and old.get("signature") == sig:
            continue
        if time.time() - t0 > budget:
            left += 1
            continue
        t1 = time.time()
        try:
            res = sweep_aircraft(models, lib, ac, sheet, stores, sw, margin)
        except MemoryError:
            raise
        except Exception as e:                        # keep going; the failure is reported
            res = {"aircraft": ac["name"], "version": VERSION, "status": "error: %r" % (e,), "spec": sw, "data": None}
        res["signature"] = sig
        res["sheet_signature"] = sheet_signature(sheet)
        res["seconds"] = round(time.time() - t1, 1)
        scan.dump(os.path.join(out, ac["name"] + ".json"), res)
        done += 1
        if verbose:
            d = res.get("data") or {"solo": [], "pairs": []}
            print("%-28s %5.1fs %-8s le %s  solo %d  pairs %d" % (ac["name"], res["seconds"], res["status"], res.get("le_deg"),
                                                                 len(d["solo"]), len(d["pairs"])), flush=True)
    print("sweep: %d aircraft done this run, %d left" % (done, left))
    if left:
        return 2
    patched = [name for name in swept if patch_sheet(name)]
    if patched:
        print("sweep: wing_sweep block changed in %d sheets: %s" % (len(patched), ", ".join(patched)))
    return 0
