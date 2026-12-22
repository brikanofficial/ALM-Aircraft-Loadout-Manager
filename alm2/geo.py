"""Geometry of an aircraft with stores, assembled as the game does, in meters.

Frames: the unit's local frame (x right, y up, z forward), origin = model origin.
Store placement (WeaponSystemHardpoint constructor, build 261130):
    base  = Station<j>  (+ <group>Offset, unrotated)
    pos_k = base + Euler(Station<j>Rotation) * <group>Positions[k]
    rot_k = Station<j>Rotation + <group>Rotations[k]   (last rotation reused; none -> station rotation)
    the store's mesh origin is put on pos_k; Station<j>Parent does not move the point.
Container rounds: pos + AttachmentPosition<i> (not rotated), rot + AttachmentRotation<i>.
"""
import re

import numpy as np

from . import config
from .mesh import Mesh, child, euler

U = config.UNIT_M

# sub-models that are never part of the clearance check
SKIP = re.compile(r"_lod\d|(^|_)d\d*$|_d_|damage|coll|crew|pilot|light|afterburner|flame|rotor|prop|blade|"
                  r"modex|decal|carrier|hook|door|chute|effect|smoke|wake|fx", re.I)
GEAR = re.compile(r"gear|wheel|strut|skid|tyre|tire", re.I)


# ---------------------------------------------------------------- airframe
def part_class(name, mesh_name):
    if SKIP.search(name) or SKIP.search(mesh_name or ""):
        return "skip"
    if GEAR.search(name) or GEAR.search(mesh_name or ""):
        return "gear"
    return "body"


def assemble(models, ac, keep_optional=False):
    """-> list of parts {name, cls, optional, tris (n,3,3) float32 in meters}; [] when the model is missing."""
    m = ac["model"]
    prefab = models.prefab(m["ResourcesFolder"] + m["ResourcesRoot"]) if m["ResourcesRoot"] else None
    if not prefab:
        return []
    optional = set(ac["optional_parts"])
    parts, world = [], {}
    main = child(prefab, m["ResourcesMesh"])
    if main is None:
        main = child(prefab, m["ResourcesRoot"].split(",")[0].replace(".obj", ""))
    if main is not None:
        R = euler(m["mesh_rotation"]) @ np.diag(main.ls)
        t = np.asarray(m["mesh_position"], float)
        parts.append({"name": "(main)", "cls": "body", "optional": False,
                      "tris": (main.transformed(R, t).triangles() * U).astype(np.float32)})
    subs = {s["name"]: s for s in ac["submodels"]}

    def find(s):
        mesh = child(prefab, s["mesh"])
        if mesh is None and s["mesh_folder"] and s["root_mesh"]:
            alt = models.prefab(s["mesh_folder"] + s["root_mesh"])
            mesh = child(alt, s["mesh"])
            if mesh is None and alt and len(alt) == 1:
                mesh = next(iter(alt.values()))
        return mesh

    def resolve(s, depth=0):
        if s["name"] in world:
            return world[s["name"]]
        own = find(s) if s["mesh"] else None
        scale = s["scale"] if (s.get("scale_given") or own is None) else own.ls
        R = euler(s["rotation"]) @ np.diag(scale)
        t = np.asarray(s["position"], float)
        par = subs.get(s["parent"])
        if par is not None and depth < 20 and par is not s:
            PR, Pt = resolve(par, depth + 1)
            R, t = PR @ R, PR @ t + Pt
        world[s["name"]] = (R, t)
        return R, t

    for s in ac["submodels"]:
        if not s["mesh"]:
            continue
        cls = part_class(s["name"], s["mesh"])
        is_opt = s["name"] in optional
        if cls == "skip" and not (keep_optional and is_opt):
            continue
        if not s["visible"] and not (keep_optional and is_opt):
            continue
        if cls == "skip":
            cls = "other"
        mesh = find(s)
        if mesh is None or not len(mesh.f):
            continue
        R, t = resolve(s)
        parts.append({"name": s["name"], "cls": cls, "optional": s["name"] in optional,
                      "tris": (mesh.transformed(R, t).triangles() * U).astype(np.float32)})
    return parts


# ---------------------------------------------------------------- stores
def store_mesh(models, s):
    """Carried mesh of one ammunition record in its own frame (origin = mount point), game units; or None."""
    if s is None or not s["has_models"]:
        return None
    m = s["model"]
    if not m["ResourcesRoot"]:
        return None
    prefab = models.prefab(m["ResourcesFolder"] + m["ResourcesRoot"])
    if not prefab:
        return None
    launch = child(prefab, m["ResourcesMeshForLaunch"])
    if launch is not None:
        return Mesh(launch.v * np.asarray(m["launch_scale"] if m.get("launch_scale_given") else launch.ls), launch.f)
    mesh = child(prefab, m["ResourcesMesh"])
    if mesh is None:
        if len(prefab) == 1:
            mesh = next(iter(prefab.values()))
        else:
            mesh = child(prefab, m["ResourcesRoot"].split(",")[0].replace(".obj", ""))
    if mesh is None:
        return None
    R = euler(m["rotation"]) @ np.diag(m["scale"] if m.get("scale_given") else mesh.ls)
    return mesh.transformed(R, np.asarray(m["position"], float))


def placements(ac, system, station, group):
    """[(pos, rot)] in game units / degrees for one stock station value."""
    w = next(w for w in ac["weapon_systems"] if w["index"] == system)
    st = next(s for s in w["stations"] if s["index"] == station)
    base = np.asarray(st["position"], float)
    rot = np.asarray(st["rotation"], float)
    if not group:
        return [(base, rot)]
    g = next((g for g in w["groups"] if g["name"].lower() == group.lower()), None)
    if g is None:
        return []
    if g["offset"] is not None:
        base = base + np.asarray(g["offset"], float)
    R = euler(rot)
    out = []
    rots = g["rotations"]
    for k, p in enumerate(g["positions"]):
        r = rot.copy()
        if len(rots) > k:
            r = r + np.asarray(rots[k])
        elif rots:
            r = r + np.asarray(rots[-1])
        out.append((base + R @ np.asarray(p, float), r))
    return out


class StoreLibrary:
    """Store meshes and their surface samples (meters, store frame), loaded once."""

    def __init__(self, models, stores, step):
        self.models, self.stores, self.step = models, stores, step
        self._m = {}

    def get(self, name):
        """-> {"tris": (n,3,3), "pts": (k,3), "step": float} or None (no model)."""
        if name not in self._m:
            s = self.stores.get(name)
            mesh = store_mesh(self.models, s)
            ent = None
            if mesh is not None and len(mesh.f):
                tris = (mesh.triangles() * U).astype(np.float32)
                area = tri_area(tris).sum()
                step = max(self.step, float(np.sqrt(area / 6000.0)))
                ent = {"tris": tris, "pts": sample(tris, step), "step": step}
            self._m[name] = ent
        return self._m[name]

    def instances(self, ac, opt):
        """Placed geometry of one sheet option.
        -> list of instances; each {"up", "pieces": [{"store", "tris", "pts", "step"}]} in meters, unit frame.
        A container and its rounds are one instance.  Stores without a model give no piece."""
        out = []
        s = self.stores.get(opt["store"])
        for pos, rot in placements(ac, opt["system"], opt["station"], opt["group"]):
            R = euler(rot)
            t = pos * U
            pieces = []
            g = self.get(opt["store"])
            if g is not None:
                pieces.append(_place(opt["store"], g, R, t))
            if s and s["round"] and s["attachments"]:
                gr = self.get(s["round"])
                if gr is not None:
                    for att in s["attachments"]:
                        Rr = euler(rot + np.asarray(att["rotation"]))
                        pieces.append(_place(s["round"], gr, Rr, (pos + np.asarray(att["position"])) * U))
            out.append({"up": R @ np.array([0.0, 1.0, 0.0]), "pieces": pieces, "pos": t})
        return out


def _place(name, g, R, t):
    R32, t32 = R.astype(np.float32), np.asarray(t, np.float32)
    return {"store": name, "tris": g["tris"] @ R32.T + t32, "pts": g["pts"] @ R32.T + t32, "step": g["step"]}


# ---------------------------------------------------------------- sampling and distances
def tri_area(T):
    return 0.5 * np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)


def sample(T, step):
    """Points on the surface about `step` apart: centroids after longest-edge bisection, plus the vertices."""
    if len(T) == 0:
        return np.zeros((0, 3), np.float32)
    lim = step * 1.5
    out = [T.reshape(-1, 3)]
    cur = T
    for _ in range(60):
        e = np.stack([np.linalg.norm(cur[:, 1] - cur[:, 0], axis=1), np.linalg.norm(cur[:, 2] - cur[:, 1], axis=1),
                      np.linalg.norm(cur[:, 0] - cur[:, 2], axis=1)], axis=1)
        longest = e.max(axis=1)
        done = longest <= lim
        out.append(cur[done].mean(axis=1))
        cur, e = cur[~done], e[~done]
        if not len(cur):
            break
        k = e.argmax(axis=1)
        idx = np.arange(len(cur))
        v0, v1, v2 = cur[idx, k], cur[idx, (k + 1) % 3], cur[idx, (k + 2) % 3]
        mid = (v0 + v1) * 0.5
        cur = np.concatenate([np.stack([v0, mid, v2], axis=1), np.stack([mid, v1, v2], axis=1)])
    pts = np.concatenate(out).astype(np.float32)
    # thin out: at most one point per cell of one step (dense meshes, shared vertices)
    q = np.round(pts / step).astype(np.int64)
    _, keep = np.unique(q, axis=0, return_index=True)
    return pts[np.sort(keep)]


_OFF, _K = 1 << 20, 1 << 21
_NEIGH = np.array([(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)], dtype=np.int64)


def _keys(cells):
    return ((cells[:, 0] + _OFF) * _K + (cells[:, 1] + _OFF)) * _K + (cells[:, 2] + _OFF)


class PointGrid:
    """Nearest-sample queries within one cell size."""

    def __init__(self, pts, cell):
        self.cell = float(cell)
        pts = np.asarray(pts, np.float32).reshape(-1, 3)
        k = _keys(np.floor(pts / self.cell).astype(np.int64)) if len(pts) else np.zeros(0, np.int64)
        order = np.argsort(k, kind="stable")
        self.pts = pts[order]
        self.ukeys, self.start, self.count = np.unique(k[order], return_index=True, return_counts=True)

    def nearest(self, q, with_points=False):
        """Distance from each query point to the nearest stored sample (np.inf beyond one cell);
        with_points=True also returns that sample's coordinates."""
        q = np.asarray(q, np.float32).reshape(-1, 3)
        d = np.full(len(q), np.inf, np.float32)
        near = np.zeros((len(q), 3), np.float32) if with_points else None
        if not len(q) or not len(self.pts):
            return (d, near) if with_points else d
        qc = np.floor(q / self.cell).astype(np.int64)
        nu = len(self.ukeys)
        for off in _NEIGH:
            kk = _keys(qc + off)
            pos = np.searchsorted(self.ukeys, kk)
            pos[pos >= nu] = nu - 1
            rows = np.nonzero(self.ukeys[pos] == kk)[0]
            if not len(rows):
                continue
            c = self.count[pos[rows]]
            starts = np.concatenate([[0], np.cumsum(c)[:-1]])
            qi = np.repeat(rows, c)
            bi = np.repeat(self.start[pos[rows]], c) + (np.arange(c.sum()) - np.repeat(starts, c))
            diff = q[qi] - self.pts[bi]
            dd = np.sqrt(np.einsum("ij,ij->i", diff, diff))
            mins = np.minimum.reduceat(dd, starts)
            better = mins < d[rows]
            if with_points and better.any():
                flat = np.flatnonzero(dd == np.repeat(mins, c))
                grp = np.repeat(np.arange(len(rows)), c)[flat]
                _, first = np.unique(grp, return_index=True)
                arg = bi[flat[first]]
                near[rows[better]] = self.pts[arg[better]]
            d[rows] = np.minimum(d[rows], mins)
        return (d, near) if with_points else d


def parity_inside(P, T, need=4):
    """Which points lie inside the solid bounded by triangles T: rays along +-x, +-y, +-z,
    a point counts as inside when at least `need` of the six rays cross the surface an odd number of times."""
    P = np.asarray(P, np.float64).reshape(-1, 3)
    votes = np.zeros(len(P), np.int32)
    if not len(P) or not len(T):
        return votes >= need
    T = np.asarray(T, np.float64)
    lo, hi = P.min(axis=0), P.max(axis=0)
    tmin, tmax = T.min(axis=1), T.max(axis=1)
    for ax in range(3):
        u, v = [a for a in range(3) if a != ax]
        sel = (tmax[:, u] >= lo[u]) & (tmin[:, u] <= hi[u]) & (tmax[:, v] >= lo[v]) & (tmin[:, v] <= hi[v])
        S = T[sel]
        if not len(S):
            continue
        a, b, c = S[:, 0], S[:, 1], S[:, 2]
        den = (b[:, v] - c[:, v]) * (a[:, u] - c[:, u]) + (c[:, u] - b[:, u]) * (a[:, v] - c[:, v])
        ok = np.abs(den) > 1e-12
        a, b, c, den = a[ok], b[ok], c[ok], den[ok]
        if not len(a):
            continue
        chunk = max(1, int(4e6 // len(a)))
        for i in range(0, len(P), chunk):
            p = P[i:i + chunk]
            pu, pv = p[:, u][:, None], p[:, v][:, None]
            l1 = ((b[:, v] - c[:, v]) * (pu - c[:, u]) + (c[:, u] - b[:, u]) * (pv - c[:, v])) / den
            l2 = ((c[:, v] - a[:, v]) * (pu - c[:, u]) + (a[:, u] - c[:, u]) * (pv - c[:, v])) / den
            l3 = 1.0 - l1 - l2
            hit = (l1 >= 0) & (l2 >= 0) & (l3 >= 0)
            h = l1 * a[:, ax] + l2 * b[:, ax] + l3 * c[:, ax]
            above = (hit & (h > p[:, ax][:, None])).sum(axis=1)
            below = (hit & (h < p[:, ax][:, None])).sum(axis=1)
            votes[i:i + chunk] += (above % 2) + (below % 2)
    return votes >= need


def brute_min(P, Q):
    """Distance from each point of P to the nearest point of Q (small sets)."""
    P = np.asarray(P, np.float32)
    Q = np.asarray(Q, np.float32)
    out = np.full(len(P), np.inf, np.float32)
    if not len(Q):
        return out
    chunk = max(1, int(3e6 // len(Q)))
    for i in range(0, len(P), chunk):
        d = P[i:i + chunk, None, :] - Q[None, :, :]
        out[i:i + chunk] = np.sqrt((d * d).sum(axis=2).min(axis=1))
    return out


# ---------------------------------------------------------------- exact contact (TASK_349)
def _seg_tri_hits(P0, P1, V0, V1, V2, eps=1e-12):
    """Segments P0->P1 against triangles V0 V1 V2 (row-wise pairs): bool array, True where the segment crosses the triangle."""
    D = P1 - P0
    E1, E2 = V1 - V0, V2 - V0
    pvec = np.cross(D, E2)
    det = np.einsum("ij,ij->i", E1, pvec)
    ok = np.abs(det) > eps
    inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
    tvec = P0 - V0
    u = np.einsum("ij,ij->i", tvec, pvec) * inv
    qvec = np.cross(tvec, E1)
    v = np.einsum("ij,ij->i", D, qvec) * inv
    t = np.einsum("ij,ij->i", E2, qvec) * inv
    return ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t >= 0) & (t <= 1)


def tri_contacts(TA, TB, pad=0.0, cell=0.05, limit=4000000):
    """Pairs of triangles of two meshes (n,3,3 arrays, meters) that INTERSECT (an edge of one crosses the other) - the test
    point sampling cannot do: thin parts such as fins pass through each other between the sample points.
    -> (number of intersecting pairs, (box min, box max) of the intersecting triangles of A or None)."""
    TA = np.asarray(TA, np.float64).reshape(-1, 3, 3)
    TB = np.asarray(TB, np.float64).reshape(-1, 3, 3)
    if not len(TA) or not len(TB):
        return 0, None
    la, ha = TA.min(axis=1), TA.max(axis=1)
    lb, hb = TB.min(axis=1), TB.max(axis=1)
    box_lo, box_hi = np.maximum(la.min(0), lb.min(0)) - pad, np.minimum(ha.max(0), hb.max(0)) + pad
    if (box_lo > box_hi).any():
        return 0, None
    ia = np.nonzero(((ha >= box_lo) & (la <= box_hi)).all(axis=1))[0]
    ib = np.nonzero(((hb >= box_lo) & (lb <= box_hi)).all(axis=1))[0]
    if not len(ia) or not len(ib):
        return 0, None
    pa, pb = [], []
    chunk = max(1, int(2000000 // len(ib)))
    LB, HB = lb[ib], hb[ib]
    for k in range(0, len(ia), chunk):
        I = ia[k:k + chunk]
        ov = ((ha[I][:, None, :] >= LB[None, :, :]) & (la[I][:, None, :] <= HB[None, :, :])).all(axis=2)
        r, c = np.nonzero(ov)
        pa.append(I[r]); pb.append(ib[c])
    pa, pb = np.concatenate(pa), np.concatenate(pb)
    if not len(pa) or len(pa) > limit:
        return 0, None
    A, B = TA[pa], TB[pb]
    hit = np.zeros(len(A), bool)
    for k in range(3):
        hit |= _seg_tri_hits(A[:, k], A[:, (k + 1) % 3], B[:, 0], B[:, 1], B[:, 2])
        hit |= _seg_tri_hits(B[:, k], B[:, (k + 1) % 3], A[:, 0], A[:, 1], A[:, 2])
    n = int(hit.sum())
    if not n:
        return 0, None
    H = A[hit].reshape(-1, 3)
    return n, (H.min(axis=0), H.max(axis=0))
