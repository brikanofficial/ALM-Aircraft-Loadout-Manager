"""J-11B family inner-wing pylon (W1S5 / W1S6) - original geometry for ALM.

Layout (see review/pylon_j11b/REFERENCES.md): a Su-27-lineage transition fairing whose top follows the J-11B wing
underside at the station (game mesh contour, wing_contour.json), with a rounded nose just ahead of the wing leading
edge and a long tapered tail, and under it a BD3-USK-type beam holder (U-section beam, one D3-UM-type lock with
two hooks 250 mm apart, an ejector foot, two sway-brace yokes with screw pads, pull-off connector, hoist trunnions).

Frame: Blender meters, +X = pylon LEFT, +Y = aft, +Z = up; origin = top attachment point = the wing underside
directly above the lock (game: station x, y 0.286, z -1.922). s = distance forward of the lock (Y = -s).

Writes in RACK_DIR: pyl_j11b_low_work.blend (HIGH + game mesh), layout.json, bake_low.json, scripts/rackcfg.py,
scripts/decals.py, palette.json.
python3 build_pylon.py
"""
import sys, os, math, json
sys.path.insert(0, '/home/claude/models/common')
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
import mbdlib as L
from mbdlib import box_minmax, cylinder_between, prism, loft, tube_along

D = '/home/claude/models/pyl_j11b'
OBJ = 'ALM_PYL_J11B_W'
PREFIX = 'alm_pyl_j11b_w'
PAINT, STEEL, PLATED, BLACK, RUBBER, CABLE, CONN, LABEL, PRIMER = range(9)
MATS = ['PAINT', 'STEEL', 'PLATED', 'BLACK', 'RUBBER', 'CABLE', 'CONNECTOR', 'LABEL', 'PRIMER']

WC = json.load(open(D + '/wing_contour.json'))
_S, _DY = np.array(WC['s']), np.array(WC['dy'])


def wing(s):
    """wing underside height above the origin at s (meters); flat forward of s = 0.93 (leading-edge curl)."""
    return float(np.interp(min(s, 0.93), _S, _DY))


# ------------------------------------------------------------------ main dimensions (meters)
S_TIP, S_NOSE = 1.25, 0.97          # nose tip (0.24 m ahead of the leading edge at s = 1.012) / end of the nose
S_TAIL0, S_TIP_T = -0.96, -1.34     # tail taper start / tail tip
EMBED = 0.006                       # top sunk into the wing (no light gaps over the 1.7 deg spanwise slope)
F_BOT = -0.135                      # fairing underside (holder top at -0.125 overlaps it)
FW_T, FW_B = 0.160, 0.150           # fairing width at top / bottom
H_TOP, H_BOT, HW = -0.125, -0.340, 0.064     # holder (beam) top, bottom, half width
H_F0, H_F1 = 0.985, 0.865           # holder front: top end, bottom end (slanted front face)
H_R0, H_R1 = -1.085, -0.935         # holder rear: top end, bottom end
BAY = 0.30                          # lock bay from -0.30 to +0.30, ceiling at BAY_Z
BAY_Z, BAY_HW = -0.300, 0.048
LUG = 0.125                         # hooks at +-125 mm (250 mm lugs)
YOKE_S = 0.36                       # sway-brace yokes at +-0.36 m
LOCK_FACE = -0.330                  # store lug tops (inside the bay opening)
STORE_TOP = -0.371                  # store body top under the lugs (game FAB-250 / FAB-500 at axis -0.371 - r)
PAD_C = Vector((0.070, -0.388))     # brace pad face center (x, z), bomb setting
PAD_D = Vector((-0.522, -0.853))    # screw axis direction (inward-down, toward a 0.134 m bomb's axis)
MBD3_EXT = 0.037                    # screw extension for the MBD3-U6-68 beam (preview / combined asset)


def X(x, s, z):
    return Vector((x, -s, z))


def sec(wt, wb, zt, zb, rt, rb, n):
    """Cross-section (x, z) of a box with different top / bottom widths and corner radii, CCW, 4 * (n + 1) points."""
    pts = []
    rt = min(rt, wt / 2 * 0.98, (zt - zb) / 2 * 0.98)
    rb = min(rb, wb / 2 * 0.98, (zt - zb) / 2 * 0.98)
    for cx, cz, r, a0 in ((wt / 2 - rt, zt - rt, rt, 0), (-wt / 2 + rt, zt - rt, rt, 90),
                          (-wb / 2 + rb, zb + rb, rb, 180), (wb / 2 - rb, zb + rb, rb, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def loft_s(secs):
    """[(s, pts)] -> part in the Blender frame (Y = -s)."""
    return loft([(-s, p) for s, p in secs])


# ------------------------------------------------------------------ fairing (transition beam + nose + tail)
def fairing(hi):
    n = 5 if hi else 4
    secs = []
    # nose: superellipse in side and plan view, centered a little above mid-height
    zt0 = wing(S_NOSE) + EMBED
    zc, hh, hw0 = (zt0 + F_BOT) / 2 + 0.012, (zt0 - F_BOT) / 2, FW_B / 2
    tn = [0.0, 0.12, 0.25, 0.4, 0.55, 0.7, 0.82, 0.91, 0.96, 0.99, 1.0] if hi else [0.0, 0.25, 0.5, 0.72, 0.87, 0.96, 1.0]
    for t in reversed(tn):
        s = S_NOSE + t * (S_TIP - S_NOSE)
        k = (1 - t ** 2.3) ** (1 / 2.3) if t < 1 else 0.0
        if k <= 0.0:
            secs.append((s, [(0.0, zc + 0.01)]))
            continue
        h, w = max(hh * k, 0.004), max(hw0 * k, 0.004)
        top = min(zt0, zc + h * 1.04)
        bot = zc - h * 1.04
        secs.append((s, sec(w * 2 * (FW_T / FW_B), w * 2, top, max(bot, F_BOT), 0.012 + 0.04 * (1 - k), 0.022 + 0.03 * (1 - k), n)))
    # body: stations dense enough to follow the wing curvature
    body = np.linspace(S_NOSE - 0.04, S_TAIL0, 34 if hi else 20)
    for s in body:
        secs.append((float(s), sec(FW_T, FW_B, wing(s) + EMBED, F_BOT, 0.010, 0.022, n)))
    # tail: underside rises to the wing, width closes to a 3 cm edge
    tt = np.linspace(0, 1, 9 if hi else 5)[1:]
    for t in tt:
        s = S_TAIL0 + t * (S_TIP_T - S_TAIL0)
        zt = wing(s) + EMBED
        zb = F_BOT + (zt - 0.012 - F_BOT) * t ** 1.15
        w = FW_B * (1 - t) + 0.030 * t
        secs.append((float(s), sec(w * FW_T / FW_B, w, zt, zb, 0.010 * (1 - t) + 0.004, 0.022 * (1 - t) + 0.006, n)))
    return loft_s(secs)


# ------------------------------------------------------------------ holder (BD3-USK-type beam)
def holder_block(s_a, s_b, hi, front=None, rear=None):
    """Beam piece between s_a (front) and s_b (rear); front / rear = (s_top, s_bottom) slanted end."""
    n = 2 if hi else 1
    r = 0.009 if hi else 0.006
    pts = lambda zb: sec(2 * HW, 2 * HW, H_TOP, zb, r, r, n)
    secs = []
    if front:
        st, sb = front
        for t in ((0.0, 0.5, 1.0) if hi else (0.0, 1.0)):
            secs.append((st + (sb - st) * t, pts(H_TOP - 0.012 + (H_BOT - H_TOP + 0.012) * t)))
    else:
        secs.append((s_a, pts(H_BOT)))
    if rear:
        st, sb = rear
        for t in ((1.0, 0.5, 0.0) if hi else (1.0, 0.0)):
            secs.append((st + (sb - st) * t, pts(H_TOP - 0.012 + (H_BOT - H_TOP + 0.012) * t)))
    else:
        secs.append((s_b, pts(H_BOT)))
    return loft_s(secs)


def holder(B, hi):
    B.add(holder_block(H_F0, BAY, hi, front=(H_F0, H_F1)), PAINT, group='uvA')
    B.add(holder_block(-BAY, H_R0, hi, rear=(H_R0, H_R1)), PAINT, group='uvA')
    # bay: side walls (U section open downwards) and ceiling
    ch = 0.003 if hi else 0.0
    for sx in (1, -1):
        B.add(box_minmax(*sorted((sx * BAY_HW, sx * HW)), -BAY, BAY, H_BOT, H_TOP - 0.01, ch), PAINT, group='uvA')
    B.add(box_minmax(-BAY_HW, BAY_HW, -BAY, BAY, BAY_Z, H_TOP - 0.01), PRIMER)
    # lock (D3-UM type): body, hooks, ejector foot
    B.add(box_minmax(-0.034, 0.034, -0.21, 0.21, BAY_Z - 0.020, BAY_Z + 0.001, 0.004 if hi else 0.0), STEEL, group='small2')
    for k, sy in enumerate((1, -1)):          # hooks: J profile in the s-z plane, lips facing the lock center
        prof = [(-0.014, BAY_Z - 0.018), (0.014, BAY_Z - 0.018), (0.014, -0.344), (0.008, -0.356), (-0.006, -0.361),
                (-0.024, -0.358), (-0.034, -0.349), (-0.034, -0.338), (-0.022, -0.343), (-0.014, -0.338)]
        if not hi:
            prof = [prof[i] for i in (0, 1, 2, 4, 6, 7, 8)]
        M = L.T(0, -sy * LUG, 0) @ L.R('Z', 90) @ L.R('X', 90)
        if sy > 0:
            M = M @ Matrix.Diagonal((-1, 1, 1, 1))
        B.add(prism(prof, -0.009, 0.009), PLATED, M, group='small2')
    seg = 16 if hi else 8
    B.add(cylinder_between(X(0, 0, BAY_Z - 0.02), X(0, 0, -0.326), 0.016, seg), STEEL, group='small1')
    B.add(cylinder_between(X(0, 0, -0.326), X(0, 0, -0.334), 0.024, seg), PLATED, group='small1')
    # arming units in the bay roof (MPI / MVN boxes) - high only, baked
    if hi:
        for s0, s1 in ((0.23, 0.29), (-0.29, -0.23)):
            B.add(box_minmax(-0.040, 0.040, -s1, -s0, BAY_Z - 0.012, BAY_Z + 0.001, 0.003), BLACK)
    # hoist trunnions
    tseg = 12 if hi else 6
    for s in (0.72, -0.80):
        for sx in (1, -1):
            B.add(cylinder_between(X(sx * HW, s, -0.235), X(sx * (HW + 0.018), s, -0.235), 0.016, tseg), STEEL, group='small1')
    # pull-off connector and stowed cable at the front of the holder bottom
    B.add(cylinder_between(X(0, 0.62, H_BOT + 0.004), X(0, 0.62, H_BOT - 0.022), 0.024, 14 if hi else 8), CONN, group='small1')
    B.add(cylinder_between(X(0, 0.62, H_BOT - 0.022), X(0, 0.62, H_BOT - 0.028), 0.019, 14 if hi else 8), BLACK, group='small1')
    path = [X(0.0, 0.66, H_BOT + 0.002), X(0.012, 0.70, H_BOT - 0.012), X(0.020, 0.76, H_BOT - 0.010),
            X(0.016, 0.80, H_BOT + 0.002)]
    B.add(tube_along(path, 0.007, 8 if hi else 4, 4 if hi else 1), CABLE, group='small1')


def bar(A, B, w, t, ch=0.0, mat=PAINT):
    """Flat bar from A to B (w across, along the store axis; t thick) -> (part, mat, M)."""
    u = (B - A)
    Lg = u.length
    M = L.T(*A) @ Vector((0, 0, 1)).rotation_difference(u.normalized()).to_matrix().to_4x4()
    return box_minmax(-t / 2, t / 2, -w / 2, w / 2, 0.0, Lg, ch), mat, M


# ------------------------------------------------------------------ sway-brace yokes
def yokes(B, hi):
    seg_b, seg_s, seg_p = (16, 12, 20) if hi else (8, 6, 10)
    ch = 0.003 if hi else 0.0
    for s in (YOKE_S, -YOKE_S):
        # strap round the holder bottom
        B.add(box_minmax(-HW - 0.010, HW + 0.010, -s - 0.030, -s + 0.030, H_BOT - 0.014, H_BOT + 0.002, ch), PAINT,
              group='small2')
        for sx in (1, -1):
            B.add(box_minmax(*sorted((sx * (HW - 0.001), sx * (HW + 0.010))), -s - 0.030, -s + 0.030, -0.255, H_BOT, ch), PAINT,
                  group='small2')
            if hi:   # cheek bolts
                for zz in (-0.275, -0.315):
                    B.add(cylinder_between(X(sx * (HW + 0.010), s, zz), X(sx * (HW + 0.016), s, zz), 0.007, 6), PLATED)
            c = Vector((sx * PAD_C.x, PAD_C.y))
            d = Vector((sx * PAD_D.x, PAD_D.y))
            P = lambda u: X(c.x - d.x * u, s, c.y - d.y * u)       # u = distance back from the pad face
            # bracket from the strap to the barrel
            B.add(*bar(X(sx * (HW + 0.004), s, -0.322), P(0.064), 0.050, 0.018, ch), group='small2')
            B.add(cylinder_between(P(0.074), P(0.028), 0.016, seg_b), PAINT, group='small2')            # barrel
            B.add(cylinder_between(P(0.074), P(0.008), 0.0075, seg_s), STEEL, group='brace_screw')      # screw
            B.add(cylinder_between(P(0.008), P(0.0), 0.017, seg_p), STEEL, group='brace_screw')                # pad
            if hi:   # lock nut
                B.add(cylinder_between(P(0.031), P(0.024), 0.012, 6), PLATED, group='brace_screw')


# ------------------------------------------------------------------ build
def build(hi):
    B = L.Builder()
    B.add(fairing(hi), PAINT, smooth=True, group='uvA')
    holder(B, hi)
    yokes(B, hi)
    if hi:   # attachment fittings: two flush bolt plates on the fairing sides (baked detail)
        for s in (0.62, -0.55):
            for sx in (1, -1):
                z0 = wing(s) - 0.030
                B.add(box_minmax(*sorted((sx * (FW_T / 2 - 0.004), sx * (FW_T / 2 + 0.002))), -s - 0.05, -s + 0.05,
                                 z0 - 0.035, z0, 0.002), PAINT)
    return B


def main():
    os.makedirs(D + '/scripts', exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = [bpy.data.materials.new(nm) for nm in MATS]
    Bh = build(True)
    high = Bh.to_object('HIGH', mats)
    high.data.set_sharp_from_angle(angle=math.radians(35))
    Bl = build(False)
    low = Bl.to_object(OBJ, [bpy.data.materials.new('LOWMAT')])
    me = low.data
    me.set_sharp_from_angle(angle=math.radians(35))
    # remove doubles inside each part is not needed; recalc normals outward
    for o in (high, low):
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data); bm.free()
    # drop LOW faces that are fully covered (holder tops under the fairing, faces inside the bay box, ...):
    # every sample point (center + corners pulled 15 % inwards) sees other geometry within 12 mm along its normal
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new(); bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(bm)
    kill = []
    for f in bm.faces:
        c = f.calc_center_median(); nrm = f.normal
        pts = [c] + [c + (v.co - c) * 0.85 for v in f.verts]
        def covered(p):
            loc, hn, idx, dist = tree.ray_cast(p + nrm * 0.0005, nrm, 0.30)
            return loc is not None and (dist < 0.003 or hn.dot(nrm) > 0.2)
        if all(covered(p) for p in pts):
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me); bm.free()
    print('hidden LOW faces removed:', len(kill))
    for o in bpy.context.scene.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = low
    low.select_set(True)
    gi = low.vertex_groups['uvA'].index
    uvA = {v.index for v in me.vertices if any(g.group == gi for g in v.groups)}
    for sel_a, ang in ((True, 35), (False, 60)):
        bm = bmesh.new(); bm.from_mesh(me)
        for f in bm.faces:
            f.select = all(v.index in uvA for v in f.verts) == sel_a
        bm.to_mesh(me); bm.free()
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(ang), island_margin=0.0, area_weight=0.0,
                                 correct_aspect=True, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, rotate_method='ANY', margin=0.002, margin_method='FRACTION', shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    me.calc_loop_triangles(); high.data.calc_loop_triangles()
    bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.active
    A3 = sum(f.calc_area() for f in bm.faces)
    AU = sum(abs(sum(l[uvl].uv.x * l.link_loop_next[uvl].uv.y - l.link_loop_next[uvl].uv.x * l[uvl].uv.y
                     for l in f.loops)) / 2 for f in bm.faces)
    bm.free()
    co = np.array([v.co for v in me.vertices])
    pxm = 2048 * math.sqrt(AU / A3)
    print('%s: HIGH tris %d  LOW tris %d  UV fill %.3f  %.0f px/m' % (OBJ, len(high.data.loop_triangles),
                                                                  len(me.loop_triangles), AU, pxm))
    print('LOW bbox', co.min(0).round(3), co.max(0).round(3), 'size', (co.max(0) - co.min(0)).round(3))
    # single-store station for the placeholder (FAB-250 on the lock) and the store attachment convention
    st = {'number': 1, 'kind': 'B', 'side': 0, 'label': 'S', 's_from_nose': S_TIP, 'store': 'fab250',
          'lock_point': [0.0, 0.0, LOCK_FACE], 'bomb_axis_point': [0.0, 0.0, STORE_TOP - 0.134], 'roll_deg_blender_y': 0.0}
    lay = {'units': 'meters, Blender frame +X left, +Y aft (nose -Y), +Z up, origin = top attachment point on the wing underside above the lock',
           'stations': [st], 'triangles_low': len(me.loop_triangles), 'triangles_high': len(high.data.loop_triangles),
           'px_per_m_2048': pxm, 'bbox': [co.min(0).tolist(), co.max(0).tolist()], 's0': 0.0,
           'body': {'w': 2 * HW, 'h': H_TOP - H_BOT, 'r': 0.009, 'top': H_TOP, 'bot': H_BOT},
           'length': S_TIP - S_TIP_T, 'lock_face_z': LOCK_FACE, 'store_top_z': STORE_TOP, 'lug_spacing': 2 * LUG,
           'yokes_s': YOKE_S, 'pad_centre_xz': list(PAD_C), 'pad_dir_xz': list(PAD_D), 'mbd3_screw_extension': MBD3_EXT,
           'mbd3_lug_top_z': LOCK_FACE, 'wing_underside_game_y': WC['y_station_underside'], 'station_game_y': WC['station_y']}
    json.dump(lay, open(D + '/layout.json', 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath='%s/%s_low_work.blend' % (D, PREFIX))
    json.dump({'blend': '%s/%s_low_work.blend' % (D, PREFIX), 'low': OBJ, 'raw': D + '/textures_lp/raw', 'res': 2048,
               'decals': [D + '/scripts', 'decals', 'build_all'], 'extrusion': 0.012, 'max_ray': 0.03},
              open(D + '/bake_low.json', 'w'), indent=1)
    json.dump({'paint': [152, 158, 164], 'stencil': [24, 26, 28], 'red': [176, 34, 30]}, open(D + '/palette.json', 'w'))


if __name__ == '__main__':
    main()
