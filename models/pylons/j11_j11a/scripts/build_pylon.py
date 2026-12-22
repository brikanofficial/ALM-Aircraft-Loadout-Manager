"""J-11 / J-11A inner-wing pylon (W1S5 / W1S6) - Su-27SK type, original geometry for ALM.

Layout (REFERENCES.md section 6): two short fixed transition blocks ("переходная балка" / 过渡梁, GWH Su-27UB kit
parts E38-E42, bare blocks on the 2025 J-11B / Su-27UBK static photos) bolted to the wing, and under them a straight
BD3-USK-A-type beam holder: hollow U-section beam with slanted ends, one D3-UM-type lock (two hooks 250 mm apart,
ejector foot), two sway-brace yokes with screw pads, hoist trunnions, pull-off connector, arming units in the bay.
The holder is parallel to the airframe axis, so the wing's convex underside leaves an open gap over the holder ends,
as on the real aircraft.

Frame: Blender meters, +X = pylon LEFT, +Y = aft, +Z = up; origin = top attachment point = the wing underside
directly above the lock (game: station x, y 0.2794, z -2.1157 on j-11.obj). s = distance forward of the lock.
python3 build_pylon.py
"""
import sys, os, math, json
sys.path.insert(0, '/home/claude/models/common')
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
import mbdlib as L
from mbdlib import box_minmax, cylinder_between, prism, loft, tube_along

D = '/home/claude/models/pyl_j11'
OBJ = 'ALM_PYL_J11_W'
PREFIX = 'alm_pyl_j11_w'
PAINT, STEEL, PLATED, BLACK, RUBBER, CABLE, CONN, LABEL, PRIMER = range(9)
MATS = ['PAINT', 'STEEL', 'PLATED', 'BLACK', 'RUBBER', 'CABLE', 'CONNECTOR', 'LABEL', 'PRIMER']

WC = json.load(open(D + '/wing_contour.json'))
_S, _DY = np.array(WC['s']), np.array(WC['dy'])


def wing(s):
    """wing underside height above the origin at s (meters); flat forward of s = 1.12 (leading-edge curl)."""
    return float(np.interp(min(s, 1.12), _S, _DY))


# ------------------------------------------------------------------ main dimensions (meters)
H_TOP = -0.055                      # straight holder top, 1 cm under the lowest wing point over its length
H_BOT = H_TOP - 0.215               # 0.215 m deep (BD3-USK-A product photo: depth / length 0.10)
HW = 0.064                          # holder half width (0.128 m)
H_F0, H_F1 = 1.06, 0.92             # holder front: top end, bottom end (slanted face)
H_R0, H_R1 = -1.06, -0.93           # holder rear: top end, bottom end   -> 2.12 m long (GWH drawing 0.77 x B-8M1)
DZ = H_BOT - (-0.340)               # shift of the v1 (J-11B) lock / yoke detail heights
BAY = 0.30                          # lock bay from -0.30 to +0.30
BAY_Z, BAY_HW = -0.300 + DZ, 0.048
LUG = 0.125                         # hooks at +-125 mm (250 mm lugs, D3-UM)
YOKE_S = 0.36                       # sway-brace yokes at +-0.36 m
LOCK_FACE = H_BOT + 0.010           # store lug tops (inside the bay opening)
STORE_TOP = LOCK_FACE - 0.041       # store body top under 41 mm lugs
PAD_C = Vector((0.070, -0.388 + DZ))
PAD_D = Vector((-0.522, -0.853))    # screw axis direction (inward-down, toward a 0.134 m bomb's axis)
TB = [(0.47, 0.24), (-0.43, 0.24)]  # transition blocks: center s, length
TB_HW = 0.052


def Z(z):
    return z + DZ


def X(x, s, z):
    return Vector((x, -s, z))


def sec(wt, wb, zt, zb, rt, rb, n):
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
    return loft([(-s, p) for s, p in secs])


# ------------------------------------------------------------------ transition blocks (fixed to the wing)
def transition_block(sc, ln, hi):
    """short block from the wing (top follows the contour, sunk 6 mm) down into the holder top; rounded front."""
    n = 3 if hi else 2
    secs = []
    s0, s1 = sc + ln / 2, sc - ln / 2
    ns = 7 if hi else 4
    for k in range(ns):
        t = k / (ns - 1)
        s = s0 - t * (s1 - s0) * -1
        s = s0 + (s1 - s0) * t
        # front 30 %: plan-view rounding of the leading end
        f = min(1.0, t / 0.30) if t < 0.30 else 1.0
        w = 2 * TB_HW * (0.55 + 0.45 * math.sin(f * math.pi / 2))
        secs.append((s, sec(w, w, wing(s) + 0.006, H_TOP - 0.012, 0.012, 0.004, n)))
    return loft_s(secs)


# ------------------------------------------------------------------ holder (BD3-USK-A type beam)
def holder_block(s_a, s_b, hi, front=None, rear=None):
    n = 2 if hi else 1
    r = 0.012 if hi else 0.008
    pts = lambda zb: sec(2 * HW, 2 * HW, H_TOP, zb, r, 0.009 if hi else 0.006, n)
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
    ch = 0.003 if hi else 0.0
    for sx in (1, -1):
        B.add(box_minmax(*sorted((sx * BAY_HW, sx * HW)), -BAY, BAY, H_BOT, H_TOP - 0.004, ch), PAINT, group='uvA')
    B.add(box_minmax(-BAY_HW, BAY_HW, -BAY, BAY, BAY_Z, H_TOP - 0.01), PRIMER)
    if hi:   # top cover strip of the bay span (closed U top)
        B.add(box_minmax(-HW + 0.004, HW - 0.004, -BAY - 0.01, BAY + 0.01, H_TOP - 0.006, H_TOP), PAINT)
    # lock (D3-UM type): body, hooks, ejector foot
    B.add(box_minmax(-0.034, 0.034, -0.21, 0.21, BAY_Z - 0.020, BAY_Z + 0.001, 0.004 if hi else 0.0), STEEL, group='small2')
    for k, sy in enumerate((1, -1)):
        prof = [(-0.014, BAY_Z - 0.018), (0.014, BAY_Z - 0.018), (0.014, Z(-0.344)), (0.008, Z(-0.356)), (-0.006, Z(-0.361)),
                (-0.024, Z(-0.358)), (-0.034, Z(-0.349)), (-0.034, Z(-0.338)), (-0.022, Z(-0.343)), (-0.014, Z(-0.338))]
        if not hi:
            prof = [prof[i] for i in (0, 1, 2, 4, 6, 7, 8)]
        M = L.T(0, -sy * LUG, 0) @ L.R('Z', 90) @ L.R('X', 90)
        if sy > 0:
            M = M @ Matrix.Diagonal((-1, 1, 1, 1))
        B.add(prism(prof, -0.009, 0.009), PLATED, M, group='small2')
    seg = 16 if hi else 8
    B.add(cylinder_between(X(0, 0, BAY_Z - 0.02), X(0, 0, Z(-0.326)), 0.016, seg), STEEL, group='small1')
    B.add(cylinder_between(X(0, 0, Z(-0.326)), X(0, 0, Z(-0.334)), 0.024, seg), PLATED, group='small1')
    if hi:   # fuze-arming units in the bay roof (MPI / MVN boxes)
        for s0, s1 in ((0.23, 0.29), (-0.29, -0.23)):
            B.add(box_minmax(-0.040, 0.040, -s1, -s0, BAY_Z - 0.012, BAY_Z + 0.001, 0.003), BLACK)
    tseg = 12 if hi else 6
    for s in (0.72, -0.80):     # hoist trunnions
        for sx in (1, -1):
            B.add(cylinder_between(X(sx * HW, s, Z(-0.235)), X(sx * (HW + 0.018), s, Z(-0.235)), 0.016, tseg), STEEL, group='small1')
    # pull-off connector and stowed cable
    B.add(cylinder_between(X(0, 0.62, H_BOT + 0.004), X(0, 0.62, H_BOT - 0.022), 0.024, 14 if hi else 8), CONN, group='small1')
    B.add(cylinder_between(X(0, 0.62, H_BOT - 0.022), X(0, 0.62, H_BOT - 0.028), 0.019, 14 if hi else 8), BLACK, group='small1')
    path = [X(0.0, 0.66, H_BOT + 0.002), X(0.012, 0.70, H_BOT - 0.012), X(0.020, 0.76, H_BOT - 0.010), X(0.016, 0.80, H_BOT + 0.002)]
    B.add(tube_along(path, 0.007, 8 if hi else 4, 4 if hi else 1), CABLE, group='small1')
    # upper connectors at the transition blocks (two upper plugs to the aircraft wiring)
    if hi:
        for s in (0.30, -0.27):
            B.add(cylinder_between(X(0, s, H_TOP - 0.002), X(0, s, H_TOP + 0.020), 0.020, 12), CONN)


def bar(A, B, w, t, ch=0.0, mat=PAINT):
    u = (B - A)
    Lg = u.length
    M = L.T(*A) @ Vector((0, 0, 1)).rotation_difference(u.normalized()).to_matrix().to_4x4()
    return box_minmax(-t / 2, t / 2, -w / 2, w / 2, 0.0, Lg, ch), mat, M


def yokes(B, hi):
    seg_b, seg_s, seg_p = (16, 12, 20) if hi else (8, 6, 10)
    ch = 0.003 if hi else 0.0
    for s in (YOKE_S, -YOKE_S):
        B.add(box_minmax(-HW - 0.010, HW + 0.010, -s - 0.030, -s + 0.030, H_BOT - 0.014, H_BOT + 0.002, ch), PAINT, group='small2')
        for sx in (1, -1):
            B.add(box_minmax(*sorted((sx * (HW - 0.001), sx * (HW + 0.010))), -s - 0.030, -s + 0.030, Z(-0.255), H_BOT, ch), PAINT,
                  group='small2')
            if hi:
                for zz in (-0.275, -0.315):
                    B.add(cylinder_between(X(sx * (HW + 0.010), s, Z(zz)), X(sx * (HW + 0.016), s, Z(zz)), 0.007, 6), PLATED)
            c = Vector((sx * PAD_C.x, PAD_C.y))
            d = Vector((sx * PAD_D.x, PAD_D.y))
            P = lambda u: X(c.x - d.x * u, s, c.y - d.y * u)
            B.add(*bar(X(sx * (HW + 0.004), s, Z(-0.322)), P(0.064), 0.050, 0.018, ch), group='small2')
            B.add(cylinder_between(P(0.074), P(0.028), 0.016, seg_b), PAINT, group='small2')
            B.add(cylinder_between(P(0.074), P(0.008), 0.0075, seg_s), STEEL, group='brace_screw')
            B.add(cylinder_between(P(0.008), P(0.0), 0.017, seg_p), STEEL, group='brace_screw')
            if hi:
                B.add(cylinder_between(P(0.031), P(0.024), 0.012, 6), PLATED, group='brace_screw')


def build(hi):
    B = L.Builder()
    for sc, ln in TB:
        B.add(transition_block(sc, ln, hi), PAINT, smooth=False, group='uvA')
        if hi:   # attachment bolt heads on the block sides
            for sx in (1, -1):
                for ds in (-0.06, 0.06):
                    z0 = (wing(sc + ds) + H_TOP) / 2
                    B.add(cylinder_between(X(sx * (TB_HW - 0.002), sc + ds, z0), X(sx * (TB_HW + 0.004), sc + ds, z0), 0.011, 6), PLATED)
    holder(B, hi)
    yokes(B, hi)
    return B


def uv_and_cleanup(low, high):
    me = low.data
    for o in (high, low):
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data); bm.free()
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
    return AU, 2048 * math.sqrt(AU / A3)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = [bpy.data.materials.new(nm) for nm in MATS]
    high = build(True).to_object('HIGH', mats)
    high.data.set_sharp_from_angle(angle=math.radians(35))
    low = build(False).to_object(OBJ, [bpy.data.materials.new('LOWMAT')])
    low.data.set_sharp_from_angle(angle=math.radians(35))
    AU, pxm = uv_and_cleanup(low, high)
    me = low.data
    co = np.array([v.co for v in me.vertices])
    print('%s: HIGH tris %d  LOW tris %d  UV fill %.3f  %.0f px/m' % (OBJ, len(high.data.loop_triangles), len(me.loop_triangles), AU, pxm))
    print('LOW bbox', co.min(0).round(3), co.max(0).round(3), 'size', (co.max(0) - co.min(0)).round(3))
    st = {'number': 1, 'kind': 'B', 'side': 0, 'label': 'S', 'store': 'fab250',
          'lock_point': [0.0, 0.0, LOCK_FACE], 'roll_deg_blender_y': 0.0}
    lay = {'units': 'meters, Blender frame +X left, +Y aft (nose -Y), +Z up, origin = top attachment point on the wing underside above the lock',
           'stations': [st], 'triangles_low': len(me.loop_triangles), 'triangles_high': len(high.data.loop_triangles),
           'px_per_m_2048': pxm, 'bbox': [co.min(0).tolist(), co.max(0).tolist()],
           'body': {'w': 2 * HW, 'h': H_TOP - H_BOT, 'top': H_TOP, 'bot': H_BOT},
           'length': H_F0 - H_R0, 'lock_face_z': LOCK_FACE, 'store_top_z': STORE_TOP, 'lug_spacing': 2 * LUG,
           'yokes_s': YOKE_S, 'pad_centre_xz': list(PAD_C), 'pad_dir_xz': list(PAD_D), 'transition_blocks': TB,
           'wing_underside_game_y': WC['y_station_underside'], 'station_game_y': WC['station_y'], 'station_game_z': WC['z_station']}
    json.dump(lay, open(D + '/layout.json', 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath='%s/%s_low_work.blend' % (D, PREFIX))
    json.dump({'blend': '%s/%s_low_work.blend' % (D, PREFIX), 'low': OBJ, 'raw': D + '/textures_lp/raw', 'res': 2048,
               'decals': [D + '/scripts', 'decals', 'build_all'], 'extrusion': 0.012, 'max_ray': 0.03},
              open(D + '/bake_low.json', 'w'), indent=1)
    json.dump({'paint': [150, 160, 168], 'stencil': [24, 26, 28], 'red': [176, 34, 30]}, open(D + '/palette.json', 'w'))


if __name__ == '__main__':
    main()
