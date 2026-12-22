"""Original Chinese stencils and height details for the v3 Su-27-type pylons (transition beam + BD3-USK-type holder)
of the J-11B / J-11BH and the J-11 / J-11A. Baked by common/bake_transfer.py (passes E / F).
All wording and part numbers are invented (plausible Chinese technical stencils, nothing copied from photos);
Noto Sans CJK SC Bold. Stencil textures: R = dark paint, G = red paint. Height: R = raised (screws), G = grooves.
Call build(rack_dir, words) from the rack's scripts/decals.py."""
import sys
sys.path.insert(0, '/home/claude/models/common')
sys.path.insert(0, '/home/claude/models/v3/lib')
import decallib as D
import holderpyl as P

D.FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
D.FONT_INDEX = 2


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


def build(rack_dir, words):
    """words: dict holder_name, holder_no, beam_name"""
    D.set_src(rack_dir + '/textures_lp/decal_src')
    P.setup_needed = False
    HW, H_TOP, H_BOT = P.HW, P.H_TOP, P.H_BOT
    zc = (H_TOP + H_BOT) / 2
    obs = []
    # ---------------- holder sides
    t_load = D.text_tex('st_load', 0.20, 0.034, [('最大挂载 500 kg', 1.0), ('锁钩 250 mm  50~500 kg', 0.60)], channel=0)
    t_name = D.text_tex('st_name', 0.24, 0.036, [(words['holder_name'], 1.0), (words['holder_no'], 0.7)], channel=0)
    t_warn = D.text_tex('st_warn', 0.26, 0.016, [('挂弹前检查锁钩及保险', 1.0)], channel=1)
    t_hoist = D.text_tex('st_hoist', 0.07, 0.014, [('起吊点', 1.0)], channel=0)
    t_conn = D.text_tex('st_conn', 0.10, 0.013, [('脱落插头 X3', 1.0)], channel=0)
    t_fwd = D.text_tex('st_fwd', 0.11, 0.020, [('前', 1.0)], channel=0, arrow='left')
    t_fwd_r = D.text_tex('st_fwd_r', 0.11, 0.020, [('前', 1.0)], channel=0, arrow='right')
    t_earth = D.text_tex('st_earth', 0.05, 0.016, [('接地', 1.0)], channel=1)
    t_brace = D.text_tex('st_brace', 0.09, 0.012, [('顶紧 勿过力', 1.0)], channel=0)
    for sx in (1, -1):
        n = (sx, 0, 0)
        x = sx * HW
        obs += [D.planar('load%d' % sx, (x, -0.58, zc + 0.045), n, (0, 0, 1), 0.20, 0.034, t_load, 'stencil'),
                D.planar('name%d' % sx, (x, 0.62, zc + 0.045), n, (0, 0, 1), 0.24, 0.036, t_name, 'stencil'),
                D.planar('warn%d' % sx, (x, 0.0, H_BOT + 0.022), n, (0, 0, 1), 0.26, 0.016, t_warn, 'stencil'),
                D.planar('hoist%d' % sx, (x, -0.72, P.Z(-0.262)), n, (0, 0, 1), 0.07, 0.014, t_hoist, 'stencil'),
                D.planar('hoist2%d' % sx, (x, 0.80, P.Z(-0.262)), n, (0, 0, 1), 0.07, 0.014, t_hoist, 'stencil'),
                D.planar('conn%d' % sx, (x, -0.68, H_BOT + 0.022), n, (0, 0, 1), 0.10, 0.013, t_conn, 'stencil'),
                D.planar('fwd%d' % sx, (x, 0.0, H_TOP - 0.030), n, (0, 0, 1), 0.11, 0.020, t_fwd if sx > 0 else t_fwd_r, 'stencil'),
                D.planar('earth%d' % sx, (x, 0.95, H_TOP - 0.030), n, (0, 0, 1), 0.05, 0.016, t_earth, 'stencil'),
                D.planar('braceA%d' % sx, (x, -0.36, H_BOT + 0.040), n, (0, 0, 1), 0.09, 0.012, t_brace, 'stencil'),
                D.planar('braceB%d' % sx, (x, 0.36, H_BOT + 0.040), n, (0, 0, 1), 0.09, 0.012, t_brace, 'stencil')]
    # ---------------- transition beam sides
    bw = P.BEAM_HW
    zb = P.BEAM_BOT
    t_beam = D.text_tex('st_beam', 0.30, 0.032, [(words['beam_name'], 1.0), ('拧紧力矩 45 N·m', 0.62)], channel=0)
    t_step = D.text_tex('st_step', 0.16, 0.022, [('禁止踩踏', 1.0)], channel=1)
    t_pin = D.text_tex('st_pin', 0.12, 0.014, [('插座 X1 / X2', 1.0)], channel=0)
    for sx in (1, -1):
        n = (sx, 0, 0)
        x = sx * bw
        obs += [D.planar('beam%d' % sx, (x, -0.06, 0.55 * zb), n, (0, 0, 1), 0.30, 0.032, t_beam, 'stencil'),
                D.planar('step%d' % sx, (x, -0.06, 0.76 * zb), n, (0, 0, 1), 0.16, 0.022, t_step, 'stencil'),
                D.planar('pin%d' % sx, (x, -0.30, zb + 0.040), n, (0, 0, 1), 0.12, 0.014, t_pin, 'stencil')]
    # ---------------- height details: access doors, rivet rows (holder); panel lines and bolt rows (beam)
    t_door = panel('h_door_holder', 0.30, 0.12)
    t_riv_h = rivet_row('h_riv_holder', 0.60, pitch=0.035)
    t_bdoor = panel('h_door_beam', 0.22, min(0.14, -0.42 * P.BEAM_BOT), pitch=0.040)
    t_riv_b = rivet_row('h_riv_beam', 0.56, pitch=0.030)
    for sx in (1, -1):
        n = (sx, 0, 0)
        x = sx * HW
        obs += [D.planar('doorA%d' % sx, (x, -0.55, zc - 0.012), n, (0, 0, 1), 0.30, 0.12, t_door, 'height'),
                D.planar('doorB%d' % sx, (x, 0.60, zc - 0.012), n, (0, 0, 1), 0.30, 0.10, t_door, 'height')]
        for yc in (-0.75, 0.0, 0.75):
            obs.append(D.planar('rivT%+.2f%d' % (yc, sx), (x, yc, H_TOP - 0.014), n, (0, 0, 1), 0.60, 0.010, t_riv_h, 'height'))
        xb = sx * bw
        obs += [D.planar('bdoor%d' % sx, (xb, -0.20, 0.42 * zb), n, (0, 0, 1), 0.22, min(0.14, -0.42 * zb), t_bdoor, 'height'),
                D.planar('brivL%d' % sx, (xb, -0.04, zb + 0.012), n, (0, 0, 1), 0.56, 0.010, t_riv_b, 'height')]
    t_bot = rivet_row('h_riv_bottom', 0.50, pitch=0.05, r=0.0028)
    for yc in (-0.62, 0.62):
        for xo in (0.045, -0.045):
            obs.append(D.planar('bot%+.2f%+.3f' % (yc, xo), (xo, yc, H_BOT), (0, 0, -1), (1, 0, 0), 0.50, 0.010, t_bot, 'height'))
    return obs
