"""Original stencils and height details for the newer J-11B-family wing pylon (J-11BG / J-16 universal type), baked
by common/bake_transfer.py (passes E / F). Wording is original, in Simplified Chinese (Noto Sans CJK SC Bold) and
Latin; part numbers are invented. Stencil textures: R = dark paint, G = red paint. Height: R = raised, G = grooves."""
import sys, json, math, importlib.util
sys.path.insert(0, '/home/claude/models/common')
import numpy as np
from mathutils import Vector
import decallib as D

R_DIR = '/home/claude/models/v3/new'
_spec = importlib.util.spec_from_file_location('bp_new', R_DIR + '/scripts/build_pylon.py')
P = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(P)
D.FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
D.FONT_INDEX = 2


def fx(z, s):
    zt = P.wing(s) + P.EMBED
    t = (z - P.F_BOT) / (zt - P.F_BOT)
    return P.FW_B / 2 + (P.FW_T - P.FW_B) / 2 * t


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


def side(name, s, z, w, h, tex, kind, sx, up=(0, 0, 1)):
    return D.planar(name, (sx * fx(z, s), -s, z), (sx, 0, 0), up, w, h, tex, kind, off=0.0012)


def build_all():
    D.set_src(R_DIR + '/textures_lp/decal_src')
    obs = []
    t_name = D.text_tex('st_name', 0.26, 0.036, [('通用挂架  GT-21', 1.0), ('翼下中 左/右', 0.7)], channel=0)
    t_load = D.text_tex('st_load', 0.20, 0.030, [('挂弹前检查锁钩', 1.0), ('CHECK HOOKS', 0.6)], channel=0)
    t_warn = D.text_tex('st_warn', 0.24, 0.016, [('弹射装置 注意安全', 1.0)], channel=1)
    t_pin = D.text_tex('st_pin', 0.09, 0.014, [('保险销', 1.0)], channel=1)
    t_hoist = D.text_tex('st_hoist', 0.07, 0.014, [('起吊点', 1.0)], channel=0)
    t_conn = D.text_tex('st_conn', 0.10, 0.013, [('电缆插座 X1', 1.0)], channel=0)
    t_earth = D.text_tex('st_earth', 0.05, 0.016, [('接地', 1.0)], channel=1)
    t_fwd = D.text_tex('st_fwd', 0.11, 0.020, [('前', 1.0)], channel=0, arrow='left')
    t_fwd_r = D.text_tex('st_fwd_r', 0.11, 0.020, [('前', 1.0)], channel=0, arrow='right')
    t_win = D.text_tex('st_win', 0.08, 0.012, [('勿擦伤', 1.0)], channel=0)
    for sx in (1, -1):
        obs += [side('name%d' % sx, 0.10, -0.150, 0.26, 0.036, t_name, 'stencil', sx),
                side('load%d' % sx, -0.45, -0.205, 0.20, 0.030, t_load, 'stencil', sx),
                side('warn%d' % sx, 0.0, -0.272, 0.24, 0.016, t_warn, 'stencil', sx),
                side('pin%d' % sx, 0.335, -0.272, 0.09, 0.014, t_pin, 'stencil', sx),
                side('hoist%d' % sx, 0.55, -0.242, 0.07, 0.014, t_hoist, 'stencil', sx),
                side('hoist2%d' % sx, -0.60, -0.242, 0.07, 0.014, t_hoist, 'stencil', sx),
                side('conn%d' % sx, -0.20, -0.272, 0.10, 0.013, t_conn, 'stencil', sx),
                side('earth%d' % sx, -0.85, -0.200, 0.05, 0.016, t_earth, 'stencil', sx),
                side('fwd%d' % sx, 0.62, -0.150, 0.11, 0.020, t_fwd if sx > 0 else t_fwd_r, 'stencil', sx)]
    # v3: label just behind the sensor window, on the nose underside (follows the shorter nose)
    s_l = P.S_NOSE + 0.10
    zt0 = P.wing(P.S_NOSE) + P.EMBED
    t = (s_l - P.S_NOSE) / (P.S_TIP - P.S_NOSE)
    z_l = zt0 - (zt0 - P.F_BOT) * (1 - t ** 2.0) ** 0.5
    obs.append(D.planar('win', (0.0, -s_l, z_l), (0, -0.25, -0.97), (1, 0, 0), 0.08, 0.012, t_win, 'stencil', off=0.0015))
    # height details
    t_door = panel('h_door', 0.34, 0.110)
    t_door2 = panel('h_door2', 0.22, 0.070, pitch=0.04)
    t_riv = rivet_row('h_riv', 0.40)
    for sx in (1, -1):
        obs += [side('doorA%d' % sx, -0.45, -0.170, 0.34, 0.110, t_door, 'height', sx),
                side('doorB%d' % sx, 0.42, -0.200, 0.22, 0.070, t_door2, 'height', sx)]
        for s0 in np.arange(0.80, -0.55, -0.40):
            s1 = s0 - 0.40
            sm = (s0 + s1) / 2
            zt = (P.wing(s0) + P.wing(s1)) / 2 - 0.012
            up = Vector((0, -(P.wing(s0) - P.wing(s1)) / 0.40, 1)).normalized()
            obs.append(side('rivT%+.2f_%d' % (sm, sx), sm, zt, 0.40, 0.010, t_riv, 'height', sx, tuple(up)))
            obs.append(side('rivB%+.2f_%d' % (sm, sx), sm, P.F_BOT + 0.014, 0.40, 0.010, t_riv, 'height', sx))
    t_bot = rivet_row('h_riv_bottom', 0.40, pitch=0.05, r=0.0026)
    for yc in (-0.65, 0.62):
        for xo in (0.055, -0.055):
            obs.append(D.planar('bot%+.2f%+.3f' % (yc, xo), (xo, yc, P.F_BOT), (0, 0, -1), (1, 0, 0), 0.40, 0.010, t_bot, 'height'))
    return obs
