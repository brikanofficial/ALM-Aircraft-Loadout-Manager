"""J-11B family inner-wing pylon, NEWER type (J-11BG / J-11BHG mid-life update; J-16 "universal adapter pylon",
新一代通用适配挂架) for W1S5 / W1S6 - original geometry for ALM.

Layout (review/pylon_j11b_v2/REFERENCES.md section 5): one slab-sided fairing from the wing to a flat bottom,
blunt rounded nose standing ahead of the wing leading edge with a round sensor window underneath, wedge tail;
in the flat bottom a narrow slot (hook bay) with two hooks 250 mm apart, and at both ends of the slot a cross-shaped
ejector / sway-brace unit (round ejector foot in the middle, transverse arm with screw pads at both ends), as on the
J-16 underside close-up (R08) and the J-11BG with PL-15 (R24). Umbilical connector in the slot.

Frame: Blender meters, +X = pylon LEFT, +Y = aft, +Z = up; origin = top attachment point = the wing underside
directly above the lock (game: station x, y 0.2860, z -1.922 on J-11B.obj). s = distance forward of the lock.
python3 build_pylon.py
"""
import sys, os, math, json
sys.path.insert(0, '/home/claude/models/common')
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
import mbdlib as L
from mbdlib import box_minmax, cylinder_between, prism, loft, tube_along
from pylhelp import uv_and_cleanup, bar

D = '/home/claude/models/v3/new'
OBJ = 'ALM_PYL_J11B_NEW_W'
PREFIX = 'alm_pyl_j11b_new_w'
PAINT, STEEL, PLATED, BLACK, RUBBER, CABLE, CONN, LABEL, PRIMER = range(9)
MATS = ['PAINT', 'STEEL', 'PLATED', 'BLACK', 'RUBBER', 'CABLE', 'CONNECTOR', 'LABEL', 'PRIMER']

WC = json.load(open('/home/claude/models/pyl_j11b/wing_contour.json'))
_S, _DY = np.array(WC['s']), np.array(WC['dy'])


def wing(s):
    return float(np.interp(min(s, 0.93), _S, _DY))


# ------------------------------------------------------------------ main dimensions (meters)
S_TIP, S_NOSE = 1.24, 0.82          # v3: nose tip (0.23 m ahead of the leading edge at s = 1.012) / end of the nose
S_TAIL0, S_TIP_T = -0.86, -1.36     # v3: tail wedge start / tail tip -> 2.60 m long (R22 / R25 against the 1.03 m main wheel)
EMBED = 0.006
F_BOT = -0.300                      # flat bottom
FW_T, FW_B = 0.180, 0.168           # width at the wing / at the bottom
SLOT = 0.245                        # hook slot from -0.245 to +0.245
SLOT_W, SLOT_Z = 0.092, -0.262      # slot width, slot ceiling
LUG = 0.125                         # hooks at +-125 mm (250 mm lugs)
LOCK_FACE = -0.295                  # store lug tops (inside the slot)
STORE_TOP = LOCK_FACE - 0.048        # 48 mm: lugs + sway-brace pad clearance (game FAB-250 / FAB-500 clear)
UNIT_S = 0.335                      # ejector / sway-brace units at +-0.335 m
ARM_HW = 0.112                      # transverse arm half length
PAD_C = Vector((0.084, LOCK_FACE - 0.072))     # pad face center (x, z), FAB-250 setting
PAD_D = Vector((-0.33, -0.944))     # screw axis (inward-down)


def X(x, s, z):
    return Vector((x, -s, z))


def sec_notch(wt, wb, zt, zb, rt, rb, n, nw, nd):
    """box section (CCW) with different top / bottom widths and radii and a slot of width nw, depth nd in the bottom."""
    pts = []
    rt = min(rt, wt / 2 * 0.98, (zt - zb) / 2 * 0.98)
    rb = min(rb, wb / 2 * 0.98, (zt - zb) / 2 * 0.98)
    for cx, cz, r, a0 in ((wt / 2 - rt, zt - rt, rt, 0), (-wt / 2 + rt, zt - rt, rt, 90), (-wb / 2 + rb, zb + rb, rb, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    nw = min(nw, wb - 2 * rb - 0.004)
    pts += [(-nw / 2, zb), (-nw / 2, zb + nd), (nw / 2, zb + nd), (nw / 2, zb)]
    for k in range(n + 1):
        a = math.radians(270 + 90 * k / n)
        pts.append((wb / 2 - rb + rb * math.cos(a), zb + rb + rb * math.sin(a)))
    return pts


def loft_s(secs):
    return loft([(-s, p) for s, p in secs])


def slot_depth(s):
    a = abs(s)
    if a <= SLOT:
        return SLOT_Z - F_BOT
    if a >= SLOT + 0.025:
        return 0.0
    return (SLOT_Z - F_BOT) * (1 - (a - SLOT) / 0.025)


# ------------------------------------------------------------------ fairing
def fairing(hi):
    n = 4 if hi else 3
    secs = []
    zt0 = wing(S_NOSE) + EMBED
    # nose: rounded "chin" in side view (bottom sweeps up to the top line), rounded tip in plan view
    tn = [0.0, 0.10, 0.22, 0.36, 0.50, 0.64, 0.77, 0.87, 0.94, 0.98, 1.0] if hi else [0.0, 0.25, 0.5, 0.72, 0.88, 0.97, 1.0]
    for t in reversed(tn):
        s = S_NOSE + t * (S_TIP - S_NOSE)
        if t >= 1.0:
            secs.append((s, [(0.0, zt0 - 0.105)]))
            continue
        kz = (1 - t ** 2.0) ** (1 / 2.0)           # bottom rise (ellipse)
        kw = (1 - t ** 2.6) ** (1 / 2.6)           # plan view
        zb = zt0 - (zt0 - F_BOT) * kz
        zb = min(zb, zt0 - 0.09)
        top = zt0 - 0.045 * t ** 3                 # top edge drops a little at the very tip
        w = max(FW_B * kw, 0.03)
        secs.append((s, sec_notch(w * FW_T / FW_B, w, top, zb, 0.010 + 0.03 * t, min(0.024 + 0.05 * t, 0.06), n, 0.0, 0.0)))
    body = list(np.linspace(S_NOSE - 0.03, SLOT + 0.06, 9 if hi else 7)) + [SLOT + 0.025, SLOT + 0.001, 0.0, -SLOT - 0.001, -SLOT - 0.025]
    body += list(np.linspace(-SLOT - 0.06, S_TAIL0, 12 if hi else 9))
    for s in body:
        s = float(s)
        secs.append((s, sec_notch(FW_T, FW_B, wing(s) + EMBED, F_BOT, 0.010, 0.024, n, SLOT_W, slot_depth(s))))
    tt = np.linspace(0, 1, 9 if hi else 5)[1:]
    for t in tt:
        s = S_TAIL0 + t * (S_TIP_T - S_TAIL0)
        zt = wing(s) + EMBED
        zb = F_BOT + (zt - 0.014 - F_BOT) * t ** 1.25
        w = FW_B * (1 - t) + 0.026 * t
        secs.append((float(s), sec_notch(w * FW_T / FW_B, w, zt, zb, 0.010 * (1 - t) + 0.004, 0.024 * (1 - t) + 0.006, n, 0.0, 0.0)))
    return loft_s(secs)


# ------------------------------------------------------------------ slot contents and ejector / sway-brace units
def slot_parts(B, hi):
    ch = 0.003 if hi else 0.0
    # slot ceiling plate (primer) - closes the slot top
    B.add(box_minmax(-SLOT_W / 2 - 0.002, SLOT_W / 2 + 0.002, -SLOT, SLOT, SLOT_Z - 0.0, SLOT_Z + 0.03), PRIMER)
    # hook housing and hooks (250 mm)
    B.add(box_minmax(-0.030, 0.030, -0.20, 0.20, SLOT_Z - 0.016, SLOT_Z + 0.001, 0.004 if hi else 0.0), STEEL, group='small2')
    zc = SLOT_Z - 0.016
    for sy in (1, -1):
        prof = [(-0.013, zc), (0.013, zc), (0.013, LOCK_FACE - 0.006), (0.008, LOCK_FACE - 0.016), (-0.006, LOCK_FACE - 0.021),
                (-0.024, LOCK_FACE - 0.018), (-0.033, LOCK_FACE - 0.010), (-0.033, LOCK_FACE + 0.001), (-0.022, LOCK_FACE - 0.004),
                (-0.013, LOCK_FACE + 0.002)]
        if not hi:
            prof = [prof[i] for i in (0, 1, 2, 4, 6, 7, 8)]
        M = L.T(0, -sy * LUG, 0) @ L.R('Z', 90) @ L.R('X', 90)
        if sy > 0:
            M = M @ Matrix.Diagonal((-1, 1, 1, 1))
        B.add(prism(prof, -0.008, 0.008), PLATED, M, group='small2')
    # umbilical (MIL-STD-1760-like) connector in the middle of the slot, pull-off plug
    seg = 14 if hi else 8
    B.add(cylinder_between(X(0.0, 0.0, SLOT_Z - 0.016), X(0.0, 0.0, SLOT_Z - 0.032), 0.022, seg), CONN, group='small1')
    if hi:
        B.add(cylinder_between(X(0.0, 0.0, SLOT_Z - 0.032), X(0.0, 0.0, SLOT_Z - 0.036), 0.016, seg), BLACK)
        for s in (0.215, -0.215):   # arming solenoids at the slot ends
            B.add(box_minmax(-0.026, 0.026, -s - 0.018, -s + 0.018, SLOT_Z - 0.014, SLOT_Z + 0.001, 0.002), BLACK)


def units(B, hi):
    """cross-shaped ejector / sway-brace units at both ends of the slot."""
    seg_b, seg_s, seg_p, seg_e = (16, 12, 20, 20) if hi else (8, 6, 10, 10)
    ch = 0.003 if hi else 0.0
    for s in (UNIT_S, -UNIT_S):
        # transverse arm under the flat bottom
        B.add(box_minmax(-ARM_HW, ARM_HW, -s - 0.026, -s + 0.026, F_BOT - 0.022, F_BOT + 0.002, ch), PRIMER, group='small2')
        # ejector cylinder housing + foot (round, flush with the arm)
        B.add(cylinder_between(X(0, s, F_BOT + 0.001), X(0, s, F_BOT - 0.030), 0.036, seg_e), STEEL, group='small2')
        B.add(cylinder_between(X(0, s, F_BOT - 0.030), X(0, s, F_BOT - 0.038), 0.030, seg_e), STEEL, group='small1')
        if hi:   # bolts through the arm
            for sx in (1, -1):
                for ds in (-0.014, 0.014):
                    B.add(cylinder_between(X(sx * 0.060, s + ds, F_BOT - 0.022), X(sx * 0.060, s + ds, F_BOT - 0.026), 0.006, 6), PLATED)
        for sx in (1, -1):
            c = Vector((sx * PAD_C.x, PAD_C.y))
            d = Vector((sx * PAD_D.x, PAD_D.y))
            P = lambda u: X(c.x - d.x * u, s, c.y - d.y * u)
            # arm end boss and screw barrel
            B.add(*bar(X(sx * (ARM_HW - 0.012), s, F_BOT - 0.012), P(0.052), 0.046, 0.022, ch, mat=PRIMER), group='small2')
            B.add(cylinder_between(P(0.060), P(0.022), 0.015, seg_b), PRIMER, group='small2')
            B.add(cylinder_between(P(0.060), P(0.008), 0.0072, seg_s), STEEL, group='brace_screw')
            B.add(cylinder_between(P(0.008), P(0.0), 0.017, seg_p), STEEL, group='brace_screw')
            if hi:
                B.add(cylinder_between(P(0.026), P(0.019), 0.012, 6), PLATED, group='brace_screw')


def details(B, hi):
    # round sensor window on the nose underside (camera / warner window on the J-16 pylon, R08)
    s_w = 1.03
    zt0 = wing(S_NOSE) + EMBED
    t = (s_w - S_NOSE) / (S_TIP - S_NOSE)
    zb = zt0 - (zt0 - F_BOT) * (1 - t ** 2.0) ** 0.5
    B.add(cylinder_between(X(0, s_w, zb + 0.004), X(0, s_w, zb - 0.004), 0.030, 18 if hi else 10), BLACK, group='small1')
    if hi:
        B.add(cylinder_between(X(0, s_w, zb + 0.003), X(0, s_w, zb - 0.002), 0.038, 18), PLATED)
        # wing attachment bolt fairings on the sides, hoist sockets
        for s in (0.62, -0.62):
            for sx in (1, -1):
                z0 = wing(s) - 0.032
                B.add(box_minmax(*sorted((sx * (FW_T / 2 - 0.004), sx * (FW_T / 2 + 0.003))), -s - 0.055, -s + 0.055, z0 - 0.036, z0, 0.002), PAINT)
        for s in (0.55, -0.60):
            for sx in (1, -1):
                B.add(cylinder_between(X(sx * (FW_B / 2 - 0.004), s, -0.215), X(sx * (FW_B / 2 + 0.006), s, -0.215), 0.013, 10), STEEL)


def build(hi):
    B = L.Builder()
    B.add(fairing(hi), PAINT, smooth=True, group='uvA')
    slot_parts(B, hi)
    units(B, hi)
    details(B, hi)
    return B


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = [bpy.data.materials.new(nm) for nm in MATS]
    high = build(True).to_object('HIGH', mats)
    high.data.set_sharp_from_angle(angle=math.radians(35))
    low = build(False).to_object(OBJ, [bpy.data.materials.new('LOWMAT')])
    low.data.set_sharp_from_angle(angle=math.radians(35))
    # zero-area slot strips outside the slot
    for o in (high, low):
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.dissolve_degenerate(bm, dist=0.0004, edges=bm.edges)
        bm.to_mesh(o.data); bm.free()
    AU, pxm = uv_and_cleanup(low, high, rotate_method='AXIS_ALIGNED', bands=[-0.62, 0.30])
    me = low.data
    co = np.array([v.co for v in me.vertices])
    print('%s: HIGH tris %d  LOW tris %d  UV fill %.3f  %.0f px/m' % (OBJ, len(high.data.loop_triangles), len(me.loop_triangles), AU, pxm))
    print('LOW bbox', co.min(0).round(3), co.max(0).round(3), 'size', (co.max(0) - co.min(0)).round(3))
    st = {'number': 1, 'kind': 'B', 'side': 0, 'label': 'S', 'store': 'fab250', 'lock_point': [0.0, 0.0, LOCK_FACE]}
    lay = {'units': 'meters, Blender frame +X left, +Y aft (nose -Y), +Z up, origin = top attachment point on the wing underside above the lock',
           'stations': [st], 'triangles_low': len(me.loop_triangles), 'triangles_high': len(high.data.loop_triangles),
           'px_per_m_2048': pxm, 'bbox': [co.min(0).tolist(), co.max(0).tolist()],
           'length': S_TIP - S_TIP_T, 'lock_face_z': LOCK_FACE, 'store_top_z': STORE_TOP, 'lug_spacing': 2 * LUG,
           'units_s': UNIT_S, 'lug_allow': LOCK_FACE - STORE_TOP, 'pad_centre_xz': list(PAD_C), 'pad_dir_xz': list(PAD_D), 'bottom_z': F_BOT,
           'wing_underside_game_y': WC['y_station_underside'], 'station_game_y': WC['station_y'], 'station_game_z': WC['z_station']}
    json.dump(lay, open(D + '/layout.json', 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath='%s/%s_low_work.blend' % (D, PREFIX))
    json.dump({'blend': '%s/%s_low_work.blend' % (D, PREFIX), 'low': OBJ, 'raw': D + '/textures_lp/raw', 'res': 2048,
               'decals': [D + '/scripts', 'decals', 'build_all'], 'extrusion': 0.012, 'max_ray': 0.03},
              open(D + '/bake_low.json', 'w'), indent=1)
    json.dump({'paint': [146, 152, 158], 'stencil': [24, 26, 28], 'red': [176, 34, 30], 'plated': [148, 150, 152],
               'conn': [74, 76, 78], 'primer': [182, 185, 186], 'rubber': [62, 62, 62], 'chip_primer': [128, 132, 130]}, open(D + '/palette.json', 'w'))


if __name__ == '__main__':
    main()
