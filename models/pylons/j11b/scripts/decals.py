"""Original stencils and height details for the J-11B wing pylon (baked by common/bake_transfer.py, passes E / F).
All wording is original, drawn here in Simplified Chinese (Noto Sans CJK SC Bold) and Latin.
Stencil textures: R = dark paint, G = red paint.  Height textures: R = raised (screw heads), G = grooves."""
import sys, json, math
sys.path.insert(0, '/home/claude/models/common')
sys.path.insert(0, '/home/claude/models/pyl_j11b/scripts')
import numpy as np
from mathutils import Vector
import decallib as D

R_DIR = '/home/claude/models/pyl_j11b'
D.FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
D.FONT_INDEX = 2
WC = json.load(open(R_DIR + '/wing_contour.json'))
_S, _DY = np.array(WC['s']), np.array(WC['dy'])
HW, H_TOP, H_BOT = 0.064, -0.125, -0.340
F_BOT = -0.135


def wing(s):
    return float(np.interp(min(s, 0.93), _S, _DY))


def fx(z, s):
    """fairing half width at height z (top 0.160 -> bottom 0.150 wide)."""
    zt = wing(s) + 0.006
    t = (zt - z) / (zt - F_BOT)
    return 0.080 - 0.005 * t


def panel(name, w, h, screws=True, pitch=0.045):
    a, W, H = D._canvas(w, h)
    m = 0.004
    for p0, p1 in (((m, m), (w - m, m)), ((w - m, m), (w - m, h - m)), ((w - m, h - m), (m, h - m)), ((m, h - m), (m, m))):
        D.line(a, p0, p1, 0.0012, 1)
    if screws:
        nx, ny = max(2, int(w / pitch)), max(2, int(h / pitch))
        pts = [(0.012 + (w - 0.024) * i / nx, yy) for i in range(nx + 1) for yy in (0.011, h - 0.011)]
        pts += [(xx, 0.011 + (h - 0.022) * j / ny) for j in range(1, ny) for xx in (0.011, w - 0.011)]
        D.dots(a, pts, 0.0030, profile='screw')
    return D.save(name, a)


def rivet_row(name, length, pitch=0.032, r=0.0022):
    a, W, H = D._canvas(length, 0.010)
    n = int(length / pitch)
    D.dots(a, [(0.006 + (length - 0.012) * i / n, 0.005) for i in range(n + 1)], r)
    return D.save(name, a)


def build_all():
    D.set_src(R_DIR + '/textures_lp/decal_src')
    obs = []
    # ---------------- stencils on the holder sides (both sides read nose-left / nose-right correctly)
    t_load = D.text_tex('st_load', 0.20, 0.034, [('最大载荷 500 kg', 1.0), ('MAX 500 kg', 0.62)], channel=0)
    t_name = D.text_tex('st_name', 0.24, 0.036, [('梁式挂弹架  GL-2', 1.0), ('J-11B 翼下内侧', 0.7)], channel=0)
    t_warn = D.text_tex('st_warn', 0.26, 0.016, [('挂弹前检查锁钩及保险', 1.0)], channel=1)
    t_hoist = D.text_tex('st_hoist', 0.07, 0.014, [('起吊点', 1.0)], channel=0)
    t_conn = D.text_tex('st_conn', 0.10, 0.013, [('插头 X3', 1.0)], channel=0)
    t_pyl = D.text_tex('st_pyl', 0.22, 0.020, [('GJ-11B-02   挂架', 1.0)], channel=0)
    t_earth = D.text_tex('st_earth', 0.05, 0.016, [('接地', 1.0)], channel=1)
    t_fwd = D.text_tex('st_fwd', 0.11, 0.020, [('前', 1.0)], channel=0, arrow='left')
    t_fwd_r = D.text_tex('st_fwd_r', 0.11, 0.020, [('前', 1.0)], channel=0, arrow='right')
    for sx in (1, -1):
        n = (sx, 0, 0)
        x = sx * HW
        obs += [D.planar('load%d' % sx, (x, -0.50, -0.205), n, (0, 0, 1), 0.20, 0.034, t_load, 'stencil'),
                D.planar('name%d' % sx, (x, 0.62, -0.200), n, (0, 0, 1), 0.24, 0.036, t_name, 'stencil'),
                D.planar('warn%d' % sx, (x, 0.0, -0.318), n, (0, 0, 1), 0.26, 0.016, t_warn, 'stencil'),
                D.planar('hoist%d' % sx, (x, -0.72, -0.262), n, (0, 0, 1), 0.07, 0.014, t_hoist, 'stencil'),
                D.planar('hoist2%d' % sx, (x, 0.80, -0.262), n, (0, 0, 1), 0.07, 0.014, t_hoist, 'stencil'),
                D.planar('conn%d' % sx, (x, -0.66, -0.318), n, (0, 0, 1), 0.10, 0.013, t_conn, 'stencil')]
        # fairing side: part number, earth point and forward arrow (arrow must point to the nose: -Y)
        for s, w, h, tex, nm, zoff in ((-0.25, 0.22, 0.020, t_pyl, 'pyl', 0.0), (-0.85, 0.05, 0.016, t_earth, 'earth', -0.01),
                                       (0.55, 0.11, 0.020, t_fwd if sx > 0 else t_fwd_r, 'fwd', 0.0)):
            z = (wing(s) + F_BOT) / 2 - 0.005 + zoff
            obs.append(D.planar('%s%d' % (nm, sx), (sx * fx(z, s), -s, z), (sx, 0, 0), (0, 0, 1), w, h, tex, 'stencil',
                                off=0.0012))
    # ---------------- height details
    t_door_h = panel('h_door_holder', 0.30, 0.13)
    t_door_f = panel('h_door_fair', 0.22, 0.060, pitch=0.04)
    t_riv = rivet_row('h_riv_fair', 1.6)
    t_riv_h = rivet_row('h_riv_holder', 0.60, pitch=0.035)
    t_rivT = rivet_row('h_rivT', 0.40)
    for sx in (1, -1):
        n = (sx, 0, 0)
        x = sx * HW
        obs += [D.planar('doorA%d' % sx, (x, -0.50, -0.250), n, (0, 0, 1), 0.30, 0.13, t_door_h, 'height'),
                D.planar('doorB%d' % sx, (x, 0.62, -0.262), n, (0, 0, 1), 0.30, 0.10, t_door_h, 'height'),
                D.planar('rivH%d' % sx, (x, 0.0, -0.140), n, (0, 0, 1), 0.60, 0.010, t_riv_h, 'height')]
        for s in (0.62, -0.55):
            z = wing(s) - 0.045
            obs.append(D.planar('doorF%+.2f_%d' % (s, sx), (sx * fx(z, s), -s, z), (sx, 0, 0), (0, 0, 1), 0.22, 0.060,
                                t_door_f, 'height', off=0.0012))
        # rivet rows along the fairing, top (wing joint) and bottom edges: short straight pieces following the contour
        for s0 in np.arange(0.80, -0.95, -0.40):
            s1 = s0 - 0.40
            sm = (s0 + s1) / 2
            zt = (wing(s0) + wing(s1)) / 2 - 0.012
            up = Vector((0, -(wing(s0) - wing(s1)) / 0.40, 1)).normalized() if sx > 0 else Vector((0, -(wing(s0) - wing(s1)) / 0.40, 1)).normalized()
            obs.append(D.planar('rivT%+.2f_%d' % (sm, sx), (sx * fx(zt, sm), -sm, zt), (sx, 0, 0), tuple(up), 0.40, 0.010,
                                t_rivT, 'height', off=0.0012))
            obs.append(D.planar('rivB%+.2f_%d' % (sm, sx), (sx * fx(F_BOT + 0.014, sm), -sm, F_BOT + 0.014), (sx, 0, 0),
                                (0, 0, 1), 0.40, 0.010, rivet_row('h_rivB', 0.40), 'height', off=0.0012))
    # holder underside: fastener rows on the closed bottom plates
    t_bot = rivet_row('h_riv_bottom', 0.50, pitch=0.05, r=0.0028)
    for yc in (-0.62, 0.62):
        for xo in (0.045, -0.045):
            obs.append(D.planar('bot%+.2f%+.3f' % (yc, xo), (xo, yc, H_BOT), (0, 0, -1), (1, 0, 0), 0.50, 0.010, t_bot, 'height'))
    return obs
