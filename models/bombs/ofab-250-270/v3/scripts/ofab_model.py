#!/usr/bin/env python3
"""OFAB-250-270 (ОФАБ-250-270) procedural mesh, v2, for Sea Power / ALM.

Model frame (mm): x right, y up, z forward (nose +z), origin on the axis at the suspension
point (mid-lug, 531 mm behind the nose apex).  Written to the OBJ in game units
(1 unit = 67.2 m  ->  1 mm = 1/67200 unit).  s = distance behind the nose apex (mm); model z = S_REF - s.

Dimensions: overall length 1456 mm, body diameter 325 mm, fin span 410 mm
(see research/models-to-make/ofab-250-270/RESEARCH.md).

v2 (Dec 20 2026, Brikan: "more detail, fix the lugs, do not include fuses"):
  * lugs = round-bar arches across the bomb on two chamfered pads each (as in the ArtStation reference)
  * NO fuze, no arming wire, no fuze boss: the nose ends in a plain flat pad, the tail in a plain flat disc
  * stepped nose face with ridge ring and weld bead, weld beads at the nose seam and the cone joint
  * eight fins with stamped ribs, flush at the aft plane, tied by two faceted (16-gon) rings = cellular box stabilizer
"""
import math
import numpy as np

# ------------------------------------------------------------------ layout
ATLAS = 2048
K = 1.254                  # atlas px per mm (body circumference 1021 mm -> 1280 px)
S_REF = 531.0              # mm behind the nose apex = pivot (mid-lug)
MM2U = 1.0 / 67200.0
NSEG = 32
NAME = "ofab_250_270"

BODY_S0 = 24.0             # first s of the cylindrical body strip
BODY_W = 1280.0            # px for 360 deg
BODY_S1 = 1220.0
ISL = dict(
    nose=(1500.0, 200.0, 200.0),            # cx, cy, radius px (planar from the front)
    tail=(1840.0, 200.0, 100.0),            # planar from behind
    bigP=(1296, 420, 640, 120), bigM=(1296, 545, 640, 120),      # x, y, w, h px
    smallP=(1296, 670, 630, 76), smallM=(1296, 750, 630, 76),
    lug=(1296, 835, 200, 64),               # lug arch (tube): u along the bar, v around it
    pad=(1510, 835, 96, 96),                # lug pads (planar from above)
    steel=(1296, 940, 60, 60),              # dark worn steel
    edge=(1370, 940, 60, 60),               # painted plate / ring edges
    ring_o=(0, 1510, 1320, 102), ring_i=(0, 1620, 930, 102),
    fuze_n=(1296, 1020, 474, 200), fuze_t=(1296, 1230, 474, 200),   # fuze side strips (u around, v along the profile)
    weld=(1296, 1440, 474, 44),            # weld beads: u along the bead (4 px/mm), v around it
    fuze_cn=(1900.0, 1110.0, 84.0), fuze_ct=(1900.0, 1320.0, 84.0),  # fuze front faces: cx, cy, radius px
)

R_BODY = 162.5
S_CONE0, S_CONE1, R_CONE1 = 905.0, 1196.0, 69.0
CONE_SLOPE = (R_BODY - R_CONE1) / (S_CONE1 - S_CONE0)


def cone_r(s):
    return R_BODY - (s - S_CONE0) * CONE_SLOPE


def base_r(s):
    return R_BODY if s <= S_CONE0 else cone_r(s)


def bump(x):
    """smooth weld-bead cross section, x in -1..1 -> 0..1"""
    return math.cos(0.5 * math.pi * min(1.0, abs(x))) ** 2


# ---- fuzes (AVU-ETM / AVU-ET: body dia 60 mm, 68 mm exposed; no safety wires, pins, caps or lanyards) -----------
KF = 2.0 * K               # px per mm on the fuze islands
FUZE = dict(r=30.0, r_band=31.0, r_col=38.5, exp=68.0, band=10.5, col=10.5, r_mem=24.0, rec=4.0)


def fuze_side(sign, s_base):
    """profile from the tip to the seat; sign -1 = nose fuze (tip toward -s), +1 = tail fuze. Returned tip -> base."""
    f = FUZE
    d = [(0.0, f["r_band"] - 2.0), (1.5, f["r_band"]), (f["band"] + 1.5, f["r_band"]), (f["band"] + 2.5, f["r"]),
         (f["exp"] - f["col"] - 1.5, f["r"]), (f["exp"] - f["col"] - 1.5, f["r_col"] - 1.5), (f["exp"] - f["col"], f["r_col"]),
         (f["exp"], f["r_col"])]                                  # d = distance behind the tip
    return [(s_base + sign * (f["exp"] - dd), r) for dd, r in d]


def fuze_cap(sign, s_base):
    f = FUZE
    tip = s_base + sign * f["exp"]
    return [(tip - sign * f["rec"], 0.0), (tip - sign * f["rec"], f["r_mem"]), (tip, f["r_mem"] + 1.5), (tip, f["r_band"] - 2.0)]


def fuze_len():
    pr = np.array(fuze_side(1, 0.0)); return float(np.hypot(*(pr[1:] - pr[:-1]).T).sum())


def add_fuze(mesh, sign, s_base, nseg):
    side = fuze_side(sign, s_base)                 # tip -> base
    cap = fuze_cap(sign, s_base)                   # centre -> rim
    if sign > 0:                                   # tail: traverse base -> tip -> centre (outward normals)
        side = side[::-1]; cap = cap[::-1]
    pr = np.array(side)
    cum = np.concatenate([[0.0], np.cumsum(np.hypot(*(pr[1:] - pr[:-1]).T))])
    x0, y0, w, h = ISL["fuze_n" if sign < 0 else "fuze_t"]

    def uv_side(s, r, th, xy):
        i = int(np.argmin(np.hypot(pr[:, 0] - s, pr[:, 1] - r)))
        return px2uv(x0 + th / (2 * math.pi) * w, y0 + 4 + cum[i] * KF)
    cx, cy, _ = ISL["fuze_cn" if sign < 0 else "fuze_ct"]

    def uv_cap(s, r, th, xy):
        return px2uv(cx + sign * xy[0] * KF, cy - xy[1] * KF)
    if sign < 0:
        revolve_auto(mesh, cap, uv_cap, "fuze", nseg, ang=20.0, ratio=1e9)
        revolve_auto(mesh, side, uv_side, "fuze", nseg, ang=20.0, ratio=1e9)
    else:
        revolve_auto(mesh, side, uv_side, "fuze", nseg, ang=20.0, ratio=1e9)
        revolve_auto(mesh, cap, uv_cap, "fuze", nseg, ang=20.0, ratio=1e9)


# ---- profiles (s, r) in mm -------------------------------------------------------------------------------
def surf2(r):
    """s of the outer nose plateau at radius r (slightly conical)"""
    return 15.0 + 0.34 * (r - 108.5)


def nose_profile():
    """flat nose: plain central pad (no fuze), conical inner plateau, ridge ring, outer plateau with weld bead"""
    p = [(0.0, FUZE["r_col"]), (0.0, 44.0), (1.6, 47.5), (5.0, 47.5), (14.6, 98.0),
         (12.0, 101.5), (12.0, 105.0), (15.0, 108.5)]
    rb, hw, h = 141.0, 7.0, 3.2
    for r in (rb - hw, rb - hw / 2, rb, rb + hw / 2, rb + hw):
        p.append((surf2(r) - h * bump((r - rb) / hw), r))
    p.append((surf2(150.0), 150.0))
    return p


def bead_pts(s_c, hw, h, n=5):
    out = []
    for k in range(n):
        x = -1.0 + 2.0 * k / (n - 1)
        s = s_c + x * hw
        out.append((s, base_r(s) + h * bump(x)))
    return out


def body_profile():
    """rolled lip, nose groove, seam bead, cylinder, cone joint bead (cylindrical UV strip)"""
    p = [(surf2(150.0), 150.0), (33.5, 156.5), (39.5, 161.2), (47.0, 163.7), (57.0, 164.45), (68.0, 164.5),
         (95.0, 161.0), (106.0, 155.5), (114.0, 153.8), (140.0, 158.5), (170.0, 163.0), (200.0, 163.5)]
    p += bead_pts(212.0, 7.0, 2.2)
    p += bead_pts(S_CONE0, 12.0, 3.0)[1:]            # first point would duplicate the cylinder end
    return p


def cone_profile():
    p = [(S_CONE0 + 12.0, cone_r(S_CONE0 + 12.0) + 0.0)]
    s_end = 1204.0
    r_end = cone_r(s_end)
    # rounded shoulder into the flat tail disc (no tail fuze, no cup)
    t0 = np.array([1.0, -CONE_SLOPE]); t0 /= np.linalg.norm(t0)
    rc = 10.0
    nr = np.array([t0[1], -t0[0]])                   # right-hand normal (clockwise turn)
    C = np.array([s_end, r_end]) + rc * nr
    th0 = math.atan2(s_end * 0 + (r_end - C[1]), (s_end - C[0]))
    ang0 = math.atan2(r_end - C[1], s_end - C[0])
    pts = [(s_end, r_end)]
    nseg = 4
    for k in range(1, nseg + 1):
        a = ang0 * (1 - k / nseg)                    # turn clockwise down to angle 0
        pts.append((C[0] + rc * math.cos(a), C[1] + rc * math.sin(a)))
    return p + pts


def tail_face_profile(cone_pts):
    s_e, r_e = cone_pts[-1]
    return [(s_e, r_e), (s_e, FUZE["r_col"])]


# ---- fins: polygons in (s, rho) -----------------------------------------------------------------------------
BIG_FIN = [(945.0, cone_r(945.0) - 6.0), (945.0, cone_r(945.0)), (1097.0, 205.0), (1431.0, 205.0),
           (1446.0, 190.0), (1446.0, 117.0), (1047.0, 117.0), (1047.0, cone_r(1047.0) - 6.0)]
BIG_FIN_RIM = [2, 3, 4, 5, 6]          # edge i = (pt i -> pt i+1); free edges only
SMALL_FIN = [(958.0, cone_r(958.0) - 6.0), (958.0, cone_r(958.0)), (1010.0, 164.0), (1438.0, 164.0),
             (1446.0, 156.0), (1446.0, 117.0), (1047.0, 117.0), (1047.0, cone_r(1047.0) - 6.0)]
SMALL_FIN_RIM = [2, 3, 4, 5, 6]
FIN_T = 3.0
BIG_RIB = dict(s=1225.0, rho=161.0, L=270.0, W=24.0, hgt=3.0)
SMALL_RIB = dict(s=1215.0, rho=141.0, L=250.0, W=18.0, hgt=2.6)
BIG_RNG = ((945.0, 1446.0), (110.0, 205.0))
SMALL_RNG = ((958.0, 1446.0), (110.0, 164.0))

RING_S0, RING_S1 = 1366.0, 1446.0
RING_O = dict(r_out=168.0, t=3.0)
RING_I = dict(r_out=118.5, t=3.0)

LUGS = [  # (z_mm model frame, radial direction y sign): two on top 250 mm apart, one single at the bottom (CG)
    (+125.0, +1.0), (-125.0, +1.0), (0.0, -1.0)]
LUG = dict(pad_top=R_BODY + 6.0, pad_base=155.0, pad_hb=(20.0, 23.0), pad_ht=(12.0, 15.0), x_leg=21.0, x_top=16.5,
           bend=11.0, r_top=7.0, r_flare=4.0, flare_len=8.0, top_outer=R_BODY + 50.8)


# ------------------------------------------------------------------ helpers
def px2uv(xp, yp):
    return np.stack([np.asarray(xp, float) / ATLAS, 1.0 - np.asarray(yp, float) / ATLAS], -1)


class Mesh:
    def __init__(self):
        self.P, self.N, self.UV, self.F, self.part, self.n = [], [], [], [], [], 0

    def add(self, P, N, UV, F, part):
        P = np.asarray(P, float); N = np.asarray(N, float); UV = np.asarray(UV, float)
        F = np.asarray(F, int).reshape(-1, 3)
        self.P.append(P); self.N.append(N); self.UV.append(UV)
        self.F.append(F + self.n); self.part.append(np.full(len(F), part, object)); self.n += len(P)

    def finish(self):
        P = np.concatenate(self.P); N = np.concatenate(self.N); UV = np.concatenate(self.UV)
        F = np.concatenate(self.F); part = np.concatenate(self.part)
        a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
        cr = np.cross(b - a, c - a)
        area = 0.5 * np.linalg.norm(cr, axis=1)
        keep = area > 1e-6
        F, cr, part = F[keep], cr[keep], part[keep]
        nv = N[F[:, 0]] + N[F[:, 1]] + N[F[:, 2]]
        flip = (cr * nv).sum(1) < 0
        F[flip] = F[flip][:, [0, 2, 1]]
        return P, N, UV, F, part


def _norm(v):
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.where(n == 0, 1, n)


# ------------------------------------------------------------------ revolution surfaces
def revolve(mesh, profile, uvfun, part, nseg=NSEG):
    prof = np.asarray(profile, float)
    m = len(prof)
    seg = prof[1:] - prof[:-1]
    L = np.hypot(seg[:, 0], seg[:, 1])
    n2 = np.stack([-seg[:, 1], seg[:, 0]], 1) / L[:, None]
    pn = np.zeros((m, 2))
    pn[0], pn[-1] = n2[0], n2[-1]
    for i in range(1, m - 1):
        v = n2[i - 1] + n2[i]
        pn[i] = v / np.linalg.norm(v)
    P, N, UV = [], [], []
    for i in range(m):
        s, r = prof[i]
        for j in range(nseg + 1):
            th = 2 * math.pi * j / nseg
            sn, cs = math.sin(th), math.cos(th)
            P.append((r * sn, r * cs, S_REF - s))
            N.append((pn[i, 1] * sn, pn[i, 1] * cs, -pn[i, 0]))
            UV.append(uvfun(s, r, th, (r * sn, r * cs)))
    F = []
    w = nseg + 1
    for i in range(m - 1):
        for j in range(nseg):
            a, b = i * w + j, (i + 1) * w + j
            F += [(a, b, b + 1), (a, b + 1, a + 1)]
    mesh.add(P, _norm(np.array(N)), UV, F, part)


def revolve_auto(mesh, profile, uvfun, part, nseg=NSEG, ang=28.0, ratio=6.0):
    """revolve with automatic hard edges: split where the profile turns by more than `ang` degrees or where a long
    flat segment meets a short one (keeps long cylinders free of interpolated normal gradients)"""
    prof = np.asarray(profile, float)
    keepi = [0]
    for i in range(1, len(prof)):
        if np.hypot(*(prof[i] - prof[keepi[-1]])) > 1e-6:
            keepi.append(i)
    prof = prof[keepi]
    seg = prof[1:] - prof[:-1]
    L = np.hypot(seg[:, 0], seg[:, 1])
    n2 = np.stack([-seg[:, 1], seg[:, 0]], 1) / L[:, None]
    br = [0]
    for i in range(1, len(prof) - 1):
        c = float(np.clip(n2[i - 1] @ n2[i], -1, 1))
        a = math.degrees(math.acos(c))
        rr = max(L[i - 1], L[i]) / max(1e-9, min(L[i - 1], L[i]))
        if a > ang or rr > ratio:
            br.append(i)
    br.append(len(prof) - 1)
    for a, b in zip(br[:-1], br[1:]):
        revolve(mesh, prof[a:b + 1], uvfun, part, nseg)


def uv_body(s, r, th, xy):
    return px2uv(th / (2 * math.pi) * BODY_W, (s - BODY_S0) * K)


def uv_nose(s, r, th, xy):
    cx, cy, _ = ISL["nose"]
    return px2uv(cx - xy[0] * K, cy - xy[1] * K)


def uv_tail(s, r, th, xy):
    cx, cy, _ = ISL["tail"]
    return px2uv(cx + xy[0] * K, cy - xy[1] * K)


def uv_steel(*a, **k):
    x0, y0, w, h = ISL["steel"]
    return px2uv(x0 + w / 2.0, y0 + h / 2.0)


def uv_edge(*a, **k):
    x0, y0, w, h = ISL["edge"]
    return px2uv(x0 + w / 2.0, y0 + h / 2.0)


# ------------------------------------------------------------------ faceted rings (cellular box stabilizer)
import os as _os
LITE = bool(_os.environ.get('OFAB_LITE'))
RING_N = 32 if LITE else 48


def ring_round(mesh, r_out, t, s0, s1, isl_name, part, n=RING_N):
    """round band (n segments, smooth normals); same island layout as the old 16-gon (u = angle)."""
    x0, y0, w, h = ISL[isl_name]
    wmax = 2 * r_out * math.sin(math.pi / 16) * K * 16
    r_in = r_out - t
    ku = (r_in / r_out)
    hv = (s1 - s0) * K

    def pt(r, th, s):
        return (r * math.sin(th), r * math.cos(th), S_REF - s)
    Po, No, Uo, Pi, Ni, Ui, F = [], [], [], [], [], [], []
    for k in range(n + 1):
        th = 2 * math.pi * k / n
        nr = (math.sin(th), math.cos(th), 0.0)
        for s, v in ((s0, y0), (s1, y0 + hv)):
            Po.append(pt(r_out, th, s)); No.append(nr); Uo.append(px2uv(x0 + k / n * wmax, v))
            Pi.append(pt(r_in, th, s)); Ni.append((-nr[0], -nr[1], 0.0)); Ui.append(px2uv(x0 + (1 - k / n) * wmax * ku, v))
    for k in range(n):
        a = 2 * k
        F += [(a, a + 2, a + 3), (a, a + 3, a + 1)]
    mesh.add(Po, No, Uo, F, part)
    mesh.add(Pi, Ni, Ui, F, part)
    for s, nz in ((s0, +1.0), (s1, -1.0)):
        P, Fe = [], []
        for k in range(n + 1):
            th = 2 * math.pi * k / n
            P += [pt(r_in, th, s), pt(r_out, th, s)]
        for k in range(n):
            a = 2 * k
            Fe += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
        mesh.add(P, [(0.0, 0.0, nz)] * len(P), [uv_edge()] * len(P), Fe, part)


def ring16(mesh, r_out, t, s0, s1, isl_name, part, n=16):
    """16-gon band, thickness t measured across the flats, vertices on the fin planes (theta = k * 22.5 deg)."""
    x0, y0, w, h = ISL[isl_name]
    a_out = r_out * math.cos(math.pi / n)
    a_in = a_out - t
    r_in = a_in / math.cos(math.pi / n)
    fw = 2 * r_out * math.sin(math.pi / n) * K            # facet width px on the outer face
    fw_i = 2 * r_in * math.sin(math.pi / n) * K
    wmax = fw * n
    for k in range(n):
        t0, t1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        tm = 0.5 * (t0 + t1)
        nout = np.array([math.sin(tm), math.cos(tm), 0.0])

        def pt(r, th, s):
            return (r * math.sin(th), r * math.cos(th), S_REF - s)
        # outer face
        P = [pt(r_out, t0, s0), pt(r_out, t1, s0), pt(r_out, t1, s1), pt(r_out, t0, s1)]
        UV = [px2uv(x0 + k * fw, y0), px2uv(x0 + (k + 1) * fw, y0), px2uv(x0 + (k + 1) * fw, y0 + (s1 - s0) * K),
              px2uv(x0 + k * fw, y0 + (s1 - s0) * K)]
        mesh.add(P, [nout] * 4, UV, [(0, 1, 2), (0, 2, 3)], part)
        # inner face (u mirrored so that T x B = -N_out)
        P = [pt(r_in, t0, s0), pt(r_in, t1, s0), pt(r_in, t1, s1), pt(r_in, t0, s1)]
        ku = fw_i / fw
        UV = [px2uv(x0 + (n - k) * fw * ku, y0), px2uv(x0 + (n - k - 1) * fw * ku, y0),
              px2uv(x0 + (n - k - 1) * fw * ku, y0 + (s1 - s0) * K), px2uv(x0 + (n - k) * fw * ku, y0 + (s1 - s0) * K)]
        mesh.add(P, [-nout] * 4, UV, [(0, 1, 2), (0, 2, 3)], part)
        # fore and aft edges
        for s, nz in ((s0, +1.0), (s1, -1.0)):
            P = [pt(r_in, t0, s), pt(r_out, t0, s), pt(r_out, t1, s), pt(r_in, t1, s)]
            mesh.add(P, [(0.0, 0.0, nz)] * 4, [uv_edge()] * 4, [(0, 1, 2), (0, 2, 3)], part)


# ------------------------------------------------------------------ plates (fins) with stamped ribs
def ear_clip(pts):
    pts = [tuple(p) for p in pts]
    idx = list(range(len(pts)))
    area = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
        area += x1 * y2 - x2 * y1
    ccw = area > 0
    tris = []

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def inside(p, a, b, c):
        d1, d2, d3 = cross(a, b, p), cross(b, c, p), cross(c, a, p)
        neg = d1 < 0 or d2 < 0 or d3 < 0
        pos = d1 > 0 or d2 > 0 or d3 > 0
        return not (neg and pos)

    guard = 0
    while len(idx) > 3 and guard < 1000:
        guard += 1
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = pts[i0], pts[i1], pts[i2]
            cr = cross(a, b, c)
            if (cr > 0) != ccw or abs(cr) < 1e-9:
                continue
            if any(inside(pts[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append((i0, i1, i2)); idx.pop(k)
            break
        else:
            raise RuntimeError("ear clipping failed")
    tris.append(tuple(idx))
    return tris


def plate_flip(sign, theta0_deg=0.0):
    """True when u grows toward the nose on this plate face.  Rule used everywhere in this model: T x B = -N_out
    (same handedness as the body of revolution), v grows with the radius."""
    th0 = math.radians(theta0_deg)
    rhat = np.array([math.sin(th0), math.cos(th0), 0.0])
    that = np.array([math.cos(th0), -math.sin(th0), 0.0])
    Ts = np.array([0.0, 0.0, -1.0])
    return float(np.dot(np.cross(Ts, rhat), sign * that)) > 0.0


def stadium(s_c, rho_c, L, w_half, narc=8):
    """closed outline (s, rho) of a stadium of overall length L and half width w_half, plus outward 2D normals"""
    cs = max(L / 2.0 - w_half, 0.0)
    pts, nrm = [], []
    for k in range(narc + 1):
        a = -math.pi / 2 + math.pi * k / narc
        pts.append((s_c + cs + w_half * math.cos(a), rho_c + w_half * math.sin(a))); nrm.append((math.cos(a), math.sin(a)))
    for k in range(narc + 1):
        a = math.pi / 2 + math.pi * k / narc
        pts.append((s_c - cs + w_half * math.cos(a), rho_c + w_half * math.sin(a))); nrm.append((math.cos(a), math.sin(a)))
    return pts, nrm


def plate(mesh, poly, rim_edges, theta0_deg, thick, isl_pos, isl_neg, s_rng, rho_rng, part, rib=None, rib_part="fin_rib"):
    th0 = math.radians(theta0_deg)
    rhat = np.array([math.sin(th0), math.cos(th0), 0.0])
    that = np.array([math.cos(th0), -math.sin(th0), 0.0])
    zhat = np.array([0.0, 0.0, 1.0])
    poly = [tuple(p) for p in poly]
    h = thick / 2.0
    tris = ear_clip(poly)

    def p3(s, rho, t):
        return rho * rhat + t * that + (S_REF - s) * zhat

    s_min, s_max = s_rng
    rho_min, rho_max = rho_rng
    for sign in (+1, -1):
        Nout = sign * that
        flip_s = plate_flip(sign, theta0_deg)
        x0, y0, w, hh = ISL[isl_pos if sign > 0 else isl_neg]

        def uvmap(s, rho):
            u = x0 + ((s_max - s) if flip_s else (s - s_min)) * K
            vpx = y0 + (rho_max - rho) * K
            return px2uv(u, vpx)

        P, UV = [], []
        for (s, rho) in poly:
            P.append(p3(s, rho, sign * h)); UV.append(uvmap(s, rho))
        mesh.add(P, [Nout] * len(P), UV, tris, part)
        if rib is not None and sign > 0:
            flank = 2.0
            nf = Nout
            pb, nb = stadium(rib["s"], rib["rho"], rib["L"], rib["W"] / 2 + flank)
            pt_, _ = stadium(rib["s"], rib["rho"], rib["L"], rib["W"] / 2 - flank)
            hg = rib["hgt"]
            Pb, Pt, Nb, Nt, UVb = [], [], [], [], []
            for (sb, rb_), (st, rt_), (ns, nr) in zip(pb, pt_, nb):
                d3 = ns * (-zhat) + nr * rhat
                nfl = _norm(d3 * hg + nf * (2 * flank))
                nsm = _norm(nfl + nf)
                Pb.append(p3(sb, rb_, sign * h)); Nb.append(nfl); UVb.append(uvmap(sb, rb_))
                Pt.append(p3(st, rt_, sign * (h + hg))); Nt.append(nsm)
            n = len(Pb)
            Pall = Pb + Pt
            Nall = Nb + Nt
            UVall = UVb + [uvmap(s, r) for (s, r) in pt_]
            F = []
            for i in range(n):
                j = (i + 1) % n
                F += [(i, j, n + j), (i, n + j, n + i)]
            mesh.add(Pall, Nall, UVall, F, rib_part)
            # top cap (fan), pillow shading from the smooth rim normals
            ctr = p3(rib["s"], rib["rho"], sign * (h + hg))
            Pc = Pt + [ctr]
            Nc = Nt + [nf]
            UVc = [uvmap(s, r) for (s, r) in pt_] + [uvmap(rib["s"], rib["rho"])]
            Fc = [(i, (i + 1) % n, n) for i in range(n)]
            mesh.add(Pc, Nc, UVc, Fc, rib_part)
    # rim quads (free edges only)
    npts = len(poly)
    area = 0.0
    for i in range(npts):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % npts]
        area += x1 * y2 - x2 * y1
    for e in rim_edges:
        (s1, r1), (s2, r2) = poly[e], poly[(e + 1) % npts]
        d = np.array([s2 - s1, r2 - r1]); d /= np.linalg.norm(d)
        n2 = np.array([d[1], -d[0]]) if area > 0 else np.array([-d[1], d[0]])
        Nrim = n2[0] * np.array([0.0, 0.0, -1.0]) + n2[1] * rhat
        P = [p3(s1, r1, -h), p3(s2, r2, -h), p3(s2, r2, +h), p3(s1, r1, +h)]
        uv = uv_edge()
        mesh.add(P, [Nrim] * 4, [uv] * 4, [(0, 1, 2), (0, 2, 3)], part)


# ------------------------------------------------------------------ lugs: round-bar arch (across the bomb) on two chamfered pads
def smoothstep_s(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def arch_path():
    """centre line (x, y) and radius of the right half of the arch, from the top centre down to the leg base;
    returns the full path left base -> left leg -> top bar -> right leg -> right base"""
    L = LUG
    y_pad = L["pad_top"]
    P0 = np.array([L["x_leg"], y_pad - 1.5])
    xt, rb = L["x_top"], L["bend"]
    y_top_c = L["top_outer"] - L["r_top"]
    y1 = y_top_c - 0.85 * rb
    for _ in range(6):
        d = np.array([xt, y1]) - P0
        d /= np.linalg.norm(d)
        ell = np.array([-d[1], d[0]])               # left normal (counter-clockwise turn toward -x)
        y1 = y_top_c - rb * (1.0 + ell[1])
    P1 = np.array([xt, y1])
    C = P1 + rb * ell
    psi0 = math.atan2(P1[1] - C[1], P1[0] - C[0])
    pts, rad = [], []

    def radius_at(y):
        h = y - y_pad
        return L["r_top"] + L["r_flare"] * math.exp(-h / L["flare_len"])
    for t in (0.0, 0.07, 0.2, 0.4, 0.65, 1.0):
        p = P0 + (P1 - P0) * t
        pts.append(p); rad.append(radius_at(p[1]))
    na = 4
    for k in range(1, na + 1):
        psi = psi0 + (math.pi / 2 - psi0) * k / na
        pts.append(C + rb * np.array([math.cos(psi), math.sin(psi)])); rad.append(L["r_top"])
    right = np.array(pts); rr = np.array(rad)
    # `right` runs from the leg base up to the end of the bend (x = +C.x); the left half is its mirror image.
    left = right.copy(); left[:, 0] *= -1.0
    full = np.concatenate([left, right[::-1]])         # left base -> left bend end -> (top bar) -> right bend end -> right base
    radf = np.concatenate([rr, rr[::-1]])
    return full, radf


def tube(mesh, pts, radii, z, ysign, nsides, part):
    pts = np.asarray(pts, float); radii = np.asarray(radii, float)
    n = len(pts)
    T = np.zeros_like(pts)
    T[1:-1] = pts[2:] - pts[:-2]; T[0] = pts[1] - pts[0]; T[-1] = pts[-1] - pts[-2]
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    ell = np.stack([-T[:, 1], T[:, 0]], 1)               # z-hat x t in the xy plane
    seglen = np.linalg.norm(pts[1:] - pts[:-1], axis=1)
    arc = np.concatenate([[0.0], np.cumsum(seglen)])
    dr = np.gradient(radii, arc)
    x0, y0, w, hh = ISL["lug"]
    P, N, UV = [], [], []
    for i in range(n):
        for j in range(nsides + 1):
            phi = 2 * math.pi * j / nsides
            c, s_ = math.cos(phi), math.sin(phi)
            pos2 = pts[i] + radii[i] * c * ell[i]
            nrm2 = c * ell[i] - dr[i] * T[i]
            nrm = np.array([nrm2[0], nrm2[1], s_])
            nrm /= np.linalg.norm(nrm)
            P.append((pos2[0], ysign * pos2[1], z + radii[i] * s_))
            N.append((nrm[0], ysign * nrm[1], nrm[2]))
            vfrac = (1.0 - j / nsides) if ysign > 0 else (j / nsides)
            UV.append(px2uv(x0 + arc[i] * K, y0 + vfrac * hh))
    F = []
    wv = nsides + 1
    for i in range(n - 1):
        for j in range(nsides):
            a, b = i * wv + j, (i + 1) * wv + j
            F += [(a, b, b + 1), (a, b + 1, a + 1)]
    mesh.add(P, _norm(np.array(N)), UV, F, part)
    # end caps (buried in the pads)
    for idx, sgn in ((0, -1.0), (n - 1, +1.0)):
        ctr = (pts[idx][0], ysign * pts[idx][1], z)
        ring = [(pts[idx][0] + radii[idx] * math.cos(2 * math.pi * j / nsides) * ell[idx][0],
                 ysign * (pts[idx][1] + radii[idx] * math.cos(2 * math.pi * j / nsides) * ell[idx][1]),
                 z + radii[idx] * math.sin(2 * math.pi * j / nsides)) for j in range(nsides)]
        nrm = np.array([T[idx][0] * sgn, ysign * T[idx][1] * sgn, 0.0])
        uvc = px2uv(x0 + 4, y0 + hh / 2)
        Pc = [ctr] + ring
        Fc = [(0, 1 + j, 1 + (j + 1) % nsides) for j in range(nsides)]
        mesh.add(Pc, [nrm] * len(Pc), [uvc] * len(Pc), Fc, part)


SADDLE = dict(hb=(34.0, 23.0), ht=(27.0, 15.0), h=8.0)       # one saddle pad per lug: half sizes (across, along) at foot / top


def _skin(x, rho):
    y = math.sqrt(R_BODY ** 2 - x ** 2)
    return (x * rho / R_BODY, y * rho / R_BODY)


def pad(mesh, zc, ysign, part="lug_pad", ncol=8):
    """single saddle plate under both legs, curved to the skin, chamfered flanks (photo: Kuzmin, MAKS mock-up)"""
    S = SADDLE
    x0, y0, w, hh = ISL["pad"]
    rb, rt = R_BODY - 1.0, R_BODY + S["h"]
    (hbx, hbz), (htx, htz) = S["hb"], S["ht"]

    def uvp(x, z):
        return px2uv(x0 + 48 + x * K, y0 + 48 - ysign * (z - zc) * K)

    def P3(x, rho, z):
        px_, py_ = _skin(x, rho)
        return (px_, ysign * py_, z)

    def N3(x, nr, nx, nz):                                  # radial / across / along components
        ux, uy = _skin(x, 1.0)
        v = np.array([ux * nr + uy * nx, ysign * (uy * nr - ux * nx), nz])
        return v / np.linalg.norm(v)
    xs_t = np.linspace(-htx, htx, ncol + 1); xs_b = np.linspace(-hbx, hbx, ncol + 1)
    # top
    P, N, UV, F = [], [], [], []
    for i, x in enumerate(xs_t):
        for z in (zc - htz, zc + htz):
            P.append(P3(x, rt, z)); N.append(N3(x, 1, 0, 0)); UV.append(uvp(x, z))
    for i in range(ncol):
        a = 2 * i; F += [(a, a + 2, a + 3), (a, a + 3, a + 1)]
    mesh.add(P, N, UV, F, part)
    # long flanks (fore and aft)
    sl = (hbz - htz) / (rt - rb)
    for sg in (-1.0, 1.0):
        P, N, UV, F = [], [], [], []
        for i in range(ncol + 1):
            P.append(P3(xs_b[i], rb, zc + sg * hbz)); N.append(N3(xs_b[i], sl, 0, sg)); UV.append(uvp(xs_b[i], zc + sg * hbz))
            P.append(P3(xs_t[i], rt, zc + sg * htz)); N.append(N3(xs_t[i], sl, 0, sg)); UV.append(uvp(xs_t[i], zc + sg * htz))
        for i in range(ncol):
            a = 2 * i; F += [(a, a + 2, a + 3), (a, a + 3, a + 1)]
        mesh.add(P, N, UV, F, part)
    # side flanks
    sl = (hbx - htx) / (rt - rb)
    for sg in (-1.0, 1.0):
        vs = [(sg * hbx, rb, zc - hbz), (sg * hbx, rb, zc + hbz), (sg * htx, rt, zc + htz), (sg * htx, rt, zc - htz)]
        mesh.add([P3(*v) for v in vs], [N3(v[0], sl, sg, 0) for v in vs], [uvp(v[0], v[2]) for v in vs], [(0, 1, 2), (0, 2, 3)], part)


def pad_weld(mesh, zc, ysign, nmin=6, part="lug_weld"):
    """heavy weld bead around the foot of the saddle pad, following the curved skin"""
    x0, y0, w, h = ISL["weld"]
    hx, hz = SADDLE["hb"][0] + 0.5, SADDLE["hb"][1] + 0.5
    rc, rm = 5.0, 3.6
    path = []
    for (sx, sz, a0) in ((1, 1, 0.0), (-1, 1, 90.0), (-1, -1, 180.0), (1, -1, 270.0)):
        for k in range(4):
            a = math.radians(a0 + 90.0 * k / 3)
            path.append((sx * (hx - rc) + rc * math.cos(a), sz * (hz - rc) + rc * math.sin(a), math.cos(a), math.sin(a)))
    dense = []
    for i in range(len(path)):                               # subdivide the long sides so the bead hugs the curve
        p, q = path[i], path[(i + 1) % len(path)]
        n = 4 if abs(q[0] - p[0]) > 12 else 1
        for k in range(n):
            t = k / n
            dense.append(tuple(p[c] + (q[c] - p[c]) * t for c in range(4)))
    dense.append(dense[0])
    seg = [0.0]
    for i in range(1, len(dense)):
        seg.append(seg[-1] + math.hypot(dense[i][0] - dense[i - 1][0], dense[i][1] - dense[i - 1][1]))
    P, N, UV = [], [], []
    for i, (px_, pz_, ox, oz) in enumerate(dense):
        ux, uy = _skin(px_, 1.0)
        up = np.array([ux, uy, 0.0]); ex = np.array([uy, -ux, 0.0])
        e = ex * ox + np.array([0, 0, 1.0]) * oz
        e /= np.linalg.norm(e)
        c = up * (R_BODY - 0.4) + np.array([0, 0, zc + pz_])
        for j in range(nmin + 1):
            b = 2 * math.pi * j / nmin
            n = e * math.cos(b) + up * math.sin(b)
            q = c + rm * n
            P.append((q[0], ysign * q[1], q[2])); N.append((n[0], ysign * n[1], n[2]))
            UV.append(px2uv(x0 + 2 + seg[i] * 2.2, y0 + 2 + j / nmin * (h - 4)))
    F = []
    w1 = nmin + 1
    for i in range(len(dense) - 1):
        for j in range(nmin):
            a_, b_ = i * w1 + j, (i + 1) * w1 + j
            F += [(a_, b_, b_ + 1), (a_, b_ + 1, a_ + 1)]
    mesh.add(P, N, UV, F, part)


MOUND = dict(ht=(13.5, 17.0), w=8.5, h=6.0, rc=4.0, xoff=4.0)      # per leg: small pad top, big convex weld fillet down to the skin


def mound(mesh, xc, zc, ysign, nlev=None):
    nlev = nlev or (3 if LITE else 5)
    """lug leg pad whose whole outer edge is one large weld, from the pad top down to the bomb skin"""
    M_ = MOUND
    x0, y0, w, h = ISL["weld"]
    px0, py0, pw, ph = ISL["pad"]
    htx, htz = M_["ht"]; rc = M_["rc"]
    path = []
    for (sx, sz, a0) in ((1, 1, 0.0), (-1, 1, 90.0), (-1, -1, 180.0), (1, -1, 270.0)):
        for k in range(4):
            a = math.radians(a0 + 90.0 * k / 3)
            path.append((sx * (htx - rc) + rc * math.cos(a), sz * (htz - rc) + rc * math.sin(a), math.cos(a), math.sin(a)))
    path.append(path[0])
    seg = [0.0]
    for i in range(1, len(path)):
        seg.append(seg[-1] + math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]))

    def frame(x):
        ux, uy = _skin(x, 1.0)
        return np.array([ux, uy, 0.0]), np.array([uy, -ux, 0.0])
    P, N, UV = [], [], []
    for i, (qx, qz, ox, oz) in enumerate(path):
        for k in range(nlev):
            a = math.pi / 2 * k / (nlev - 1)
            x = xc + qx + ox * M_["w"] * math.sin(a)
            z = zc + qz + oz * M_["w"] * math.sin(a)
            rho = R_BODY - 1.0 + (M_["h"] + 1.0) * math.cos(a)
            up, ex = frame(x)
            q = up * rho + np.array([0, 0, z])
            n = (ex * ox + np.array([0, 0, oz])) * math.sin(a) * (M_["h"] + 1.0) + up * math.cos(a) * M_["w"]
            n /= np.linalg.norm(n)
            P.append((q[0], ysign * q[1], q[2])); N.append((n[0], ysign * n[1], n[2]))
            UV.append(px2uv(x0 + 2 + seg[i] * 5.0, y0 + 2 + k / (nlev - 1) * (h - 4)))
    F = []
    for i in range(len(path) - 1):
        for k in range(nlev - 1):
            a_, b_ = i * nlev + k, (i + 1) * nlev + k
            F += [(a_, b_, b_ + 1), (a_, b_ + 1, a_ + 1)]
    mesh.add(P, N, UV, F, "lug_weld")
    # flat pad top
    up, ex = frame(xc)
    Pt, Nt, Ut = [], [], []
    for (qx, qz, ox, oz) in [(0.0, 0.0, 0, 0)] + path[:-1]:
        u_, e_ = frame(xc + qx)
        q = u_ * (R_BODY + M_["h"]) + np.array([0, 0, zc + qz])
        Pt.append((q[0], ysign * q[1], q[2])); Nt.append((u_[0], ysign * u_[1], 0.0))
        Ut.append(px2uv(px0 + 48 + qx * K, py0 + 48 - ysign * qz * K))
    n = len(path) - 1
    mesh.add(Pt, Nt, Ut, [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)], "lug_pad")


def lug(mesh, z, ysign, nsides=8):
    for xs in (+1.0, -1.0):
        mound(mesh, xs * (LUG["x_leg"] + MOUND["xoff"]), z, ysign)
    pts, rad = arch_path()
    tube(mesh, pts, rad, z, ysign, nsides, "lug_arch")


# ------------------------------------------------------------------ weld beads (fin roots, fin-to-ring joints)
WELD_R = 3.2


def bead(mesh, s0, s1, rho_fun, theta_deg, side, nsides=None, part="weld"):
    nsides = nsides or (4 if LITE else 6)
    """rounded bead along s, lying in the corner beside a fin (side = +-1 tangentially)"""
    x0, y0, w, h = ISL["weld"]
    th = math.radians(theta_deg)
    er = np.array([math.sin(th), math.cos(th), 0.0]); et = np.array([math.cos(th), -math.sin(th), 0.0])
    ss = np.linspace(s0, s1, 2 if abs(rho_fun(s1) - rho_fun(s0)) < 1e-6 or True else 2)
    P, N, UV = [], [], []
    for i, sv in enumerate(ss):
        c = er * rho_fun(sv) + et * side * (FIN_T / 2 + 0.8) + np.array([0, 0, S_REF - sv])
        for j in range(nsides + 1):
            a = 2 * math.pi * j / nsides
            n = er * math.cos(a) + et * math.sin(a)
            P.append(c + WELD_R * n); N.append(n)
            UV.append(px2uv(x0 + 2 + (sv - s0) * 4.0, y0 + 2 + j / nsides * (h - 4)))
    F = []
    w1 = nsides + 1
    for j in range(nsides):
        F += [(j, w1 + j, w1 + j + 1), (j, w1 + j + 1, j + 1)]
    mesh.add(P, N, UV, F, part)
    for i, nz in ((0, 1.0), (1, -1.0)):                       # end caps
        c = np.mean(P[i * w1:i * w1 + nsides], axis=0)
        Pc = [c] + P[i * w1:(i + 1) * w1]
        mesh.add(Pc, [(0, 0, nz)] * len(Pc), [UV[i * w1]] * len(Pc), [(0, j + 1, j + 2) for j in range(nsides)], part)


def welds(mesh):
    big, small = (0, 90, 180, 270), (45, 135, 225, 315)
    ro, ri = RING_O["r_out"], RING_O["r_out"] - RING_O["t"]
    a, b = RING_S0 + 2.0, RING_S1 - 2.0
    for sd in (-1, 1):
        for th in big:
            bead(mesh, 948.0, 1045.0, lambda s: cone_r(s) + 0.6, th, sd)
            bead(mesh, a, b, lambda s: ro + 0.6, th, sd)
            bead(mesh, a, b, lambda s: ri - 0.6, th, sd)
        for th in small:
            bead(mesh, 961.0, 1045.0, lambda s: cone_r(s) + 0.6, th, sd)
            bead(mesh, a, b, lambda s: ri - 1.6, th, sd)
        for th in big + small:
            bead(mesh, a, b, lambda s: RING_I["r_out"] + 0.6, th, sd)


# ------------------------------------------------------------------ build
def build(nseg=NSEG, ribs=True, lug_sides=8):
    if LITE:
        nseg, ribs, lug_sides = 24, False, 6
    m = Mesh()
    revolve_auto(m, nose_profile(), uv_nose, "nose_face", nseg)
    revolve_auto(m, body_profile(), uv_body, "body", nseg)
    cone = cone_profile()
    revolve_auto(m, cone, uv_body, "cone", nseg)
    revolve_auto(m, tail_face_profile(cone), uv_tail, "tail_end", nseg)
    for th in (0, 90, 180, 270):
        plate(m, BIG_FIN, BIG_FIN_RIM, th, FIN_T, "bigP", "bigM", *BIG_RNG, "fin_big", BIG_RIB if ribs else None)
    for th in (45, 135, 225, 315):
        plate(m, SMALL_FIN, SMALL_FIN_RIM, th, FIN_T, "smallP", "smallM", *SMALL_RNG, "fin_small", SMALL_RIB if ribs else None)
    ring_round(m, RING_O["r_out"], RING_O["t"], RING_S0, RING_S1, "ring_o", "ring_outer")
    ring_round(m, RING_I["r_out"], RING_I["t"], RING_S0, RING_S1, "ring_i", "ring_inner")
    welds(m)
    add_fuze(m, -1, 0.0, nseg)
    add_fuze(m, +1, cone[-1][0], nseg)
    for z, ys in LUGS:
        lug(m, z, ys, lug_sides)
    return m.finish()


def write_obj(path, P, N, UV, F, name=NAME, header=True):
    Pu = P * MM2U
    lines = []
    if header:
        lines += [
            f"# {name}: OFAB-250-270 HE-fragmentation bomb v2 (original model, no fuzes). Units: Sea Power game units (1 = 67.2 m, 1 mm = 0.00001488)",
            "# axes: x = right, y = up, z = forward (nose); origin = store axis at the suspension point (mid-lug, 531 mm behind the nose apex)",
            "# length 1456 mm, body diameter 325 mm, fin span 410 mm",
        ]
    lines += [f"mtllib {name}.mtl", f"o {name}", f"usemtl {name}"]
    lines += [f"v {x:.7f} {y:.7f} {z:.7f}" for x, y, z in Pu]
    lines += [f"vt {u:.6f} {v:.6f}" for u, v in UV]
    lines += [f"vn {x:.6f} {y:.6f} {z:.6f}" for x, y, z in N]
    lines += [f"f {a+1}/{a+1}/{a+1} {b+1}/{b+1}/{b+1} {c+1}/{c+1}/{c+1}" for a, b, c in F]
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    P, N, UV, F, part = build()
    print("verts", len(P), "tris", len(F))
    mn, mx = P.min(0), P.max(0)
    print("bbox mm min", mn.round(1), "max", mx.round(1), "ext", (mx - mn).round(1))
    for p in sorted(set(part)):
        print(f"  {p:12s} {int((part == p).sum()):5d} tris")
    print("UV range", UV.min(0).round(4), UV.max(0).round(4))
