"""v3 (ALM 3.7.3 final) Su-27-type inner-wing pylon for the J-11 family: ONE fixed transition beam ("переходная
балка" / 过渡梁) bolted to the wing and, under it, a straight BD3-USK-type beam holder (hollow U-section beam with
slanted ends, one D3-UM-type lock with two hooks 250 mm apart, two sway-brace yokes with screw pads, hoist trunnions,
pull-off connector). Original geometry for ALM.

Why one beam (REFERENCES.md section 7): the bare stations of the J-11B 70605 and the Su-27UBK at Changchun 2025 show a
single box-shaped beam per station (about 0.7 m long, 0.33-0.39 m deep, vertical front face, slanted rear face, fittings
on its bottom edge); the PL-12 launcher of the J-11B hangs from the same beam. v2's two small 0.24 m blocks and
v1's full-length fairing are replaced.

Frame: Blender meters, +X = pylon LEFT, +Y = aft, +Z = up; origin = top attachment point = the wing underside
directly above the lock. s = distance forward of the lock.
Use: python3 build_pylon.py (in <rack>/scripts) which sets CFG and calls main().
"""
import sys, os, math, json
sys.path.insert(0, '/home/claude/models/common')
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
import mbdlib as L
from mbdlib import box_minmax, cylinder_between, prism, loft, tube_along
from pylhelp import uv_and_cleanup, bar

PAINT, STEEL, PLATED, BLACK, RUBBER, CABLE, CONN, LABEL, PRIMER = range(9)
MATS = ['PAINT', 'STEEL', 'PLATED', 'BLACK', 'RUBBER', 'CABLE', 'CONNECTOR', 'LABEL', 'PRIMER']

CFG = {}          # set by the rack's build_pylon.py: dir, obj, prefix, wing_contour, wing_clamp, paint
WC = _S = _DY = None

# ------------------------------------------------------------------ main dimensions (meters)
BEAM_F, BEAM_RT, BEAM_RB = 0.40, -0.30, -0.20    # transition beam: vertical front face; rear face top / bottom
BEAM_HW = 0.055                                  # 0.110 m wide
BEAM_BOT = -0.335                                # beam bottom face: J-11B 0.335 m below the wing at the lock (J-11: setup beam_bot)
FIT = 0.012                                      # holder top fittings under the beam
H_TOP = BEAM_BOT - FIT                           # -0.347 straight holder top
H_BOT = H_TOP - 0.215                            # 0.215 m deep (BD3-USK-A product photo: depth / length 0.10)
HW = 0.064                                       # holder half width (0.128 m)
H_F0, H_F1 = 1.06, 0.92                          # holder front: top end, bottom end (slanted face)
H_R0, H_R1 = -1.06, -0.93                        # holder rear -> 2.12 m long (GWH Su-27UB drawing: 0.77 x B-8M1)
DZ = H_BOT - (-0.340)                            # shift of the v1/v2 lock and yoke detail heights
BAY = 0.30                                       # lock bay from -0.30 to +0.30
BAY_Z, BAY_HW = -0.300 + DZ, 0.048
LUG = 0.125                                      # hooks at +-125 mm (250 mm lugs, D3-UM)
YOKE_S = 0.36                                    # sway-brace yokes at +-0.36 m
LOCK_FACE = H_BOT + 0.010                        # store lug tops (inside the bay opening)
STORE_TOP = LOCK_FACE - 0.041                    # store body top under 41 mm lugs
PAD_C = Vector((0.070, -0.388 + DZ))
PAD_D = Vector((-0.522, -0.853))                 # screw axis direction (inward-down, toward a 0.134 m bomb's axis)


def setup(cfg):
    """cfg: dir, obj, prefix, wing_contour, wing_clamp, paint, optional beam_bot (transition beam bottom, m below the origin)."""
    global WC, _S, _DY, BEAM_BOT, H_TOP, H_BOT, DZ, BAY_Z, LOCK_FACE, STORE_TOP, PAD_C
    CFG.update(cfg)
    WC = json.load(open(cfg['wing_contour']))
    _S, _DY = np.array(WC['s']), np.array(WC['dy'])
    BEAM_BOT = cfg.get('beam_bot', BEAM_BOT)
    H_TOP = BEAM_BOT - FIT
    H_BOT = H_TOP - 0.215
    DZ = H_BOT - (-0.340)
    BAY_Z = -0.300 + DZ
    LOCK_FACE = H_BOT + 0.010
    STORE_TOP = LOCK_FACE - 0.041
    PAD_C = Vector((0.070, -0.388 + DZ))


def wing(s):
    """wing underside height above the origin at s (meters); flat forward of the clamp (leading-edge curl)."""
    return float(np.interp(min(s, CFG['wing_clamp']), _S, _DY))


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


# ------------------------------------------------------------------ transition beam (fixed to the wing)
def transition_beam(hi):
    """box beam: top follows the wing contour (sunk 6 mm), flat bottom, vertical front face, slanted rear face.
    Built as a loft along s; the slanted rear is made by raising the bottom over the last sections."""
    n = 2 if hi else 1
    secs = []
    w = 2 * BEAM_HW
    ss = list(np.linspace(BEAM_F, BEAM_RB, 9 if hi else 4)) + list(np.linspace(BEAM_RB, BEAM_RT, 5 if hi else 3))[1:]
    for s in ss:
        s = float(s)
        zt = wing(s) + 0.006
        if s >= BEAM_RB:
            zb = BEAM_BOT
        else:                                    # slanted rear face: bottom rises to 40 mm under the wing
            t = (BEAM_RB - s) / (BEAM_RB - BEAM_RT)
            zb = BEAM_BOT + t * (zt - 0.040 - BEAM_BOT)
        secs.append((s, sec(w, w, zt, zb, 0.010, 0.006, n)))
    return loft_s(secs)


def beam_fittings(B, hi):
    ch = 0.002 if hi else 0.0
    # two attachment fittings on the beam bottom (holder attach nodes), steel, with the holder top lugs
    for s in (0.25, -0.12):
        B.add(box_minmax(-0.030, 0.030, -s - 0.035, -s + 0.035, H_TOP - 0.002, BEAM_BOT + 0.004, ch), STEEL, group='small2')
        if hi:
            B.add(cylinder_between(X(-0.034, s, H_TOP + 0.006), X(0.034, s, H_TOP + 0.006), 0.008, 8), PLATED)
    # wing attachment: base plate strip along the beam top and bolt heads on the sides
    if hi:
        for sx in (1, -1):
            for s in (0.32, 0.14, -0.04, -0.22):
                z0 = wing(s) - 0.030
                B.add(cylinder_between(X(sx * (BEAM_HW - 0.002), s, z0), X(sx * (BEAM_HW + 0.004), s, z0), 0.009, 6), PLATED)
            for s in (0.26, -0.12):   # lower attachment bolts through the beam
                B.add(cylinder_between(X(sx * (BEAM_HW - 0.002), s, BEAM_BOT + 0.040), X(sx * (BEAM_HW + 0.005), s, BEAM_BOT + 0.040),
                                       0.011, 8), PLATED)
        # electrical connector housing on the beam front face
        B.add(box_minmax(-0.030, 0.030, -BEAM_F - 0.020, -BEAM_F + 0.002, BEAM_BOT + 0.10, BEAM_BOT + 0.18, 0.003), PAINT)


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
    # lock (D3-UM type): body, hooks, ejector / release pusher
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
    B.add(cylinder_between(X(0, 0, Z(-0.326)), X(0, 0, Z(-0.334)), 0.024, seg), STEEL, group='small1')
    if hi:   # fuze-arming units in the bay roof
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
    # two upper connectors (holder to aircraft wiring) on the holder top, ahead of / behind the beam, short cables
    if hi:
        for s, s_end in ((0.50, BEAM_F), (-0.36, BEAM_RB + 0.02)):
            B.add(cylinder_between(X(0, s, H_TOP - 0.002), X(0, s, H_TOP + 0.022), 0.020, 12), CONN)
            ztop = H_TOP + 0.022
            path = [X(0, s, ztop), X(0, (s + s_end) / 2, ztop + 0.020), X(0, s_end + (0.012 if s > 0 else -0.012), ztop + 0.05)]
            B.add(tube_along(path, 0.008, 8, 4), CABLE)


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
    B.add(transition_beam(hi), PAINT, smooth=False, group='uvA')
    beam_fittings(B, hi)
    holder(B, hi)
    yokes(B, hi)
    return B


def main():
    D, OBJ, PREFIX = CFG['dir'], CFG['obj'], CFG['prefix']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = [bpy.data.materials.new(nm) for nm in MATS]
    high = build(True).to_object('HIGH', mats)
    high.data.set_sharp_from_angle(angle=math.radians(35))
    low = build(False).to_object(OBJ, [bpy.data.materials.new('LOWMAT')])
    low.data.set_sharp_from_angle(angle=math.radians(35))
    AU, pxm = uv_and_cleanup(low, high, rotate_method='AXIS_ALIGNED')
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
           'beam': {'front_s': BEAM_F, 'rear_top_s': BEAM_RT, 'rear_bottom_s': BEAM_RB, 'width': 2 * BEAM_HW, 'bottom_z': BEAM_BOT},
           'length': H_F0 - H_R0, 'lock_face_z': LOCK_FACE, 'store_top_z': STORE_TOP, 'lug_spacing': 2 * LUG,
           'lug_allow': LOCK_FACE - STORE_TOP,
           'yokes_s': YOKE_S, 'pad_centre_xz': list(PAD_C), 'pad_dir_xz': list(PAD_D),
           'wing_underside_game_y': WC['y_station_underside'], 'station_game_y': WC['station_y'], 'station_game_z': WC['z_station']}
    json.dump(lay, open(D + '/layout.json', 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath='%s/%s_low_work.blend' % (D, PREFIX))
    json.dump({'blend': '%s/%s_low_work.blend' % (D, PREFIX), 'low': OBJ, 'raw': D + '/textures_lp/raw', 'res': 2048,
               'decals': [D + '/scripts', 'decals', 'build_all'], 'extrusion': 0.012, 'max_ray': 0.03},
              open(D + '/bake_low.json', 'w'), indent=1)
    json.dump({'paint': CFG['paint'], 'stencil': [24, 26, 28], 'red': [176, 34, 30],
               'plated': [148, 150, 152], 'conn': [74, 76, 78], 'primer': [124, 128, 126], 'rubber': [62, 62, 62],
               'chip_primer': [128, 132, 130]},
              open(D + '/palette.json', 'w'))
