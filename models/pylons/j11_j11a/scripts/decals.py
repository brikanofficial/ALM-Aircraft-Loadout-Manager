"""Original stencils and height details for the J-11 / J-11A (Su-27SK-type) wing pylon, baked by
common/bake_transfer.py (passes E / F). The holders of the licence-assembled J-11 came with the Russian kits, so the
stencils are Russian-style; all wording is original (DejaVu Sans Condensed Bold). Part numbers are invented.
Stencil textures: R = dark paint, G = red paint.  Height textures: R = raised (screw heads), G = grooves."""
import sys, json, math
sys.path.insert(0, '/home/claude/models/common')
sys.path.insert(0, '/home/claude/models/pyl_j11/scripts')
import numpy as np
from mathutils import Vector
import decallib as D
import build_pylon as P

R_DIR = '/home/claude/models/pyl_j11'
HW, H_TOP, H_BOT = P.HW, P.H_TOP, P.H_BOT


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
    zc = (H_TOP + H_BOT) / 2
    t_load = D.text_tex('st_load', 0.20, 0.034, [('НЕ БОЛЕЕ 500 кг', 1.0), ('Д3-УМ  50-500', 0.62)], channel=0)
    t_name = D.text_tex('st_name', 0.24, 0.036, [('ДЕРЖАТЕЛЬ БД3', 1.0), ('изд. 27-ПЛ  №0418', 0.7)], channel=0)
    t_warn = D.text_tex('st_warn', 0.26, 0.016, [('ПРОВЕРЬ ЗАКРЫТИЕ ЗАМКА', 1.0)], channel=1)
    t_hoist = D.text_tex('st_hoist', 0.07, 0.014, [('ПОДЪЁМ', 1.0)], channel=0)
    t_conn = D.text_tex('st_conn', 0.10, 0.013, [('ШР-3 ОТРЫВНОЙ', 1.0)], channel=0)
    t_fwd = D.text_tex('st_fwd', 0.11, 0.020, [('ВПЕРЁД', 1.0)], channel=0, arrow='left')
    t_fwd_r = D.text_tex('st_fwd_r', 0.11, 0.020, [('ВПЕРЁД', 1.0)], channel=0, arrow='right')
    t_earth = D.text_tex('st_earth', 0.06, 0.014, [('ЗАЗЕМЛ.', 1.0)], channel=1)
    for sx in (1, -1):
        n = (sx, 0, 0)
        x = sx * HW
        obs += [D.planar('load%d' % sx, (x, -0.55, zc + 0.045), n, (0, 0, 1), 0.20, 0.034, t_load, 'stencil'),
                D.planar('name%d' % sx, (x, 0.60, zc + 0.045), n, (0, 0, 1), 0.24, 0.036, t_name, 'stencil'),
                D.planar('warn%d' % sx, (x, 0.0, H_BOT + 0.022), n, (0, 0, 1), 0.26, 0.016, t_warn, 'stencil'),
                D.planar('hoist%d' % sx, (x, -0.72, P.Z(-0.262)), n, (0, 0, 1), 0.07, 0.014, t_hoist, 'stencil'),
                D.planar('hoist2%d' % sx, (x, 0.80, P.Z(-0.262)), n, (0, 0, 1), 0.07, 0.014, t_hoist, 'stencil'),
                D.planar('conn%d' % sx, (x, -0.68, H_BOT + 0.022), n, (0, 0, 1), 0.10, 0.013, t_conn, 'stencil'),
                D.planar('fwd%d' % sx, (x, 0.0, H_TOP - 0.030), n, (0, 0, 1), 0.11, 0.020, t_fwd if sx > 0 else t_fwd_r, 'stencil'),
                D.planar('earth%d' % sx, (x, 0.92, H_TOP - 0.030), n, (0, 0, 1), 0.06, 0.014, t_earth, 'stencil')]
    # height details: access doors and rivet rows on the holder sides, fastener rows on the bottom
    t_door = panel('h_door_holder', 0.30, 0.12)
    t_riv_h = rivet_row('h_riv_holder', 0.60, pitch=0.035)
    for sx in (1, -1):
        n = (sx, 0, 0)
        x = sx * HW
        obs += [D.planar('doorA%d' % sx, (x, -0.55, zc - 0.012), n, (0, 0, 1), 0.30, 0.12, t_door, 'height'),
                D.planar('doorB%d' % sx, (x, 0.60, zc - 0.012), n, (0, 0, 1), 0.30, 0.10, t_door, 'height')]
        for yc in (-0.75, 0.0, 0.75):
            obs.append(D.planar('rivT%+.2f%d' % (yc, sx), (x, yc, H_TOP - 0.014), n, (0, 0, 1), 0.60, 0.010, t_riv_h, 'height'))
    t_bot = rivet_row('h_riv_bottom', 0.50, pitch=0.05, r=0.0028)
    for yc in (-0.62, 0.62):
        for xo in (0.045, -0.045):
            obs.append(D.planar('bot%+.2f%+.3f' % (yc, xo), (xo, yc, H_BOT), (0, 0, -1), (1, 0, 0), 0.50, 0.010, t_bot, 'height'))
    return obs
