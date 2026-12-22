#!/usr/bin/env python3
"""Procedural textures for the OFAB-250-270 v2: diff / spec (alpha = gloss) / nrm, 2048x2048 atlas.
Conventions (ALM rack pipeline): diff = sRGB(albedo*(1-metal)*(0.55+0.45*AO)); spec RGB = F0 (0.04 paint, albedo for metal),
spec alpha = gloss (1-roughness); nrm = OpenGL tangent space (+Y), n*0.5+0.5.  Image rows go down, v goes up."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

import ofab_model as M

A = M.ATLAS
K = M.K
FONT_B = "/usr/local/lib/python3.13/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans-Bold.ttf"


def s2l(c):
    c = np.asarray(c, np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)


def l2s(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def rgb(r, g, b):
    return s2l(np.array([r, g, b], np.float32) / 255.0)


def fbm(shape, rng, sig=(48, 16, 5, 1.5), wts=(1.0, 0.7, 0.5, 0.35), wrap_x=False):
    out = np.zeros(shape, np.float32)
    for s, w in zip(sig, wts):
        n = rng.standard_normal(shape).astype(np.float32)
        n = gaussian_filter(n, s, mode=("nearest", "wrap") if wrap_x else "nearest")
        out += w * n / (n.std() + 1e-9)
    return out / (sum(w * w for w in wts) ** 0.5)


def streaks(shape, rng, sy=40, sx=1.2, wrap_x=False):
    n = rng.standard_normal(shape).astype(np.float32)
    n = gaussian_filter(n, (sy, sx), mode=("nearest", "wrap") if wrap_x else "nearest")
    return n / (n.std() + 1e-9)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bump_arr(x):
    return np.cos(0.5 * np.pi * np.clip(np.abs(x), 0, 1)) ** 2


class Atlas:
    def __init__(self, seed=7):
        self.rng = np.random.default_rng(seed)
        self.alb = np.zeros((A, A, 3), np.float32)
        self.metal = np.zeros((A, A), np.float32)
        self.gloss = np.full((A, A), 0.5, np.float32)
        self.h = np.zeros((A, A), np.float32)         # height in mm
        self.ao = np.ones((A, A), np.float32)

    def region(self, x0, y0, w, h):
        return (slice(int(y0), int(y0 + h)), slice(int(x0), int(x0 + w)))


PAINT = (97, 107, 118)        # blue-grey enamel, sampled from the Yugoimport photo (lit median 112,122,131)
BLUE = (34, 78, 150)          # HE-fragmentation rings
INK = (18, 20, 24)
WHITE = (205, 208, 210)
STEEL = (92, 95, 100)
RUBBER = (44, 48, 57)
PRIMER = (66, 56, 52)
RUST = (104, 66, 44)


def paint_base(at, sl, seed_off=0, wrap_x=False, tone=1.0):
    """base enamel with blotches, grain and gravity streaks over a region"""
    h = sl[0].stop - sl[0].start
    w = sl[1].stop - sl[1].start
    rng = np.random.default_rng(100 + seed_off)
    bl = fbm((h, w), rng, wrap_x=wrap_x)
    gr = fbm((h, w), rng, sig=(1.2, 0.7), wts=(1.0, 0.8), wrap_x=wrap_x)
    st = streaks((h, w), rng, wrap_x=wrap_x)
    base = rgb(*PAINT) * tone
    tone_v = 1.0 + 0.035 * bl + 0.018 * gr + 0.02 * st
    at.alb[sl] = base[None, None, :] * tone_v[..., None]
    at.metal[sl] = 0.0
    at.gloss[sl] = 0.50 + 0.04 * bl + 0.03 * st
    at.h[sl] = 0.05 * gr + 0.03 * bl
    at.ao[sl] = 1.0


def chip_blend(at, sl, c, t):
    """c = chip coverage 0..1, t = share of bare steel inside a chip (rest = dark primer)"""
    inner = rgb(*PRIMER)[None, None, :] * (1 - t[..., None]) + rgb(*STEEL)[None, None, :] * t[..., None]
    at.alb[sl] = at.alb[sl] * (1 - c[..., None]) + inner * c[..., None]
    at.metal[sl] = np.maximum(at.metal[sl], c * t * 0.85)
    at.gloss[sl] = at.gloss[sl] * (1 - c) + (0.30 + 0.12 * t) * c
    at.h[sl] -= 0.12 * c


def add_chips(at, sl, density, seed, wrap_x=False, mask=None):
    """worn paint: dark primer with some bare-steel flecks"""
    h = sl[0].stop - sl[0].start
    w = sl[1].stop - sl[1].start
    rng = np.random.default_rng(seed)
    n = fbm((h, w), rng, sig=(6, 2.0, 0.8), wts=(1.0, 0.8, 0.5), wrap_x=wrap_x)
    n2 = fbm((h, w), rng, sig=(3, 1.2), wts=(1.0, 0.7), wrap_x=wrap_x)
    thr = np.quantile(n, 1 - density)
    chip = smoothstep(thr, thr + 0.35, n)
    if mask is not None:
        chip = chip * mask
    chip_blend(at, sl, chip, smoothstep(0.1, 0.9, n2))


def text_mask(text, cap_mm, width_mm, ss=4):
    """alpha mask of the text, cap height cap_mm, width width_mm (condensed), sized in atlas px."""
    em = 100
    ft = ImageFont.truetype(FONT_B, em)
    bb = ft.getbbox(text, anchor="ls")
    tw, th = bb[2] - bb[0], -bb[1]
    im = Image.new("L", (tw + 8, int(th * 1.35)), 0)
    d = ImageDraw.Draw(im)
    d.text((4 - bb[0], int(th * 1.15)), text, font=ft, fill=255, anchor="ls")
    cap = ft.getbbox("H", anchor="ls")
    cap_h = -cap[1]
    base = int(th * 1.15)
    im = im.crop((0, base - cap_h - 2, im.width, base + 2))
    W = max(1, int(round(width_mm * K * ss)))
    Hh = max(1, int(round(im.height / cap_h * cap_mm * K * ss)))
    im = im.resize((W, Hh), Image.LANCZOS)
    out = im.resize((max(1, W // ss), max(1, Hh // ss)), Image.BOX)
    return np.asarray(out, np.float32) / 255.0


def stamp(mask, patch, cx, cy, wrap_w=None):
    """place patch centered at (cx, cy) into mask (max), wrapping horizontally when wrap_w is given"""
    ph, pw = patch.shape
    x0 = int(round(cx - pw / 2)); y0 = int(round(cy - ph / 2))
    for dx in ((0, -wrap_w, wrap_w) if wrap_w else (0,)):
        xs = x0 + dx
        xa, xb = max(xs, 0), min(xs + pw, mask.shape[1])
        ya, yb = max(y0, 0), min(y0 + ph, mask.shape[0])
        if xa >= xb or ya >= yb:
            continue
        sub = patch[ya - y0:yb - y0, xa - xs:xb - xs]
        mask[ya:yb, xa:xb] = np.maximum(mask[ya:yb, xa:xb], sub)


def seg_dist(S, R, a, b):
    (s1, r1), (s2, r2) = a, b
    ds, dr = s2 - s1, r2 - r1
    t = np.clip(((S - s1) * ds + (R - r1) * dr) / (ds * ds + dr * dr), 0, 1)
    return np.hypot(S - (s1 + t * ds), R - (r1 + t * dr))


def sd_stadium(S, R, s_c, rho_c, L, w_half):
    cs = max(L / 2.0 - w_half, 0.0)
    ds = np.maximum(np.abs(S - s_c) - cs, 0.0)
    return np.hypot(ds, R - rho_c) - w_half


def build_textures(seed=7):
    at = Atlas(seed)
    # 0. whole atlas filled with enamel (bleed for mip levels)
    full = (slice(0, A), slice(0, A))
    paint_base(at, full, 0)

    # ===================================================================== 1. body strip (lip, cylinder, cone, shoulder)
    bw, bh = int(M.BODY_W), int(math.ceil((M.BODY_S1 - M.BODY_S0) * K)) + 2
    sl = at.region(0, 0, bw, bh)
    paint_base(at, sl, 1, wrap_x=True)
    yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    s_mm = M.BODY_S0 + yy / K
    th = xx / bw * 2 * math.pi
    r_here = np.where(s_mm < M.S_CONE0, M.R_BODY, M.R_BODY - (s_mm - M.S_CONE0) * M.CONE_SLOPE).astype(np.float32)
    arc = th * M.R_BODY                         # arc length along the cylinder (mm)
    rng = np.random.default_rng(seed + 11)

    # 1a. blue rings (two, near the nose)
    ringm = np.zeros((bh, bw), np.float32)
    for s0, s1 in ((228.0, 248.0), (268.0, 288.0)):
        edge = 0.7 / K
        ringm = np.maximum(ringm, smoothstep(s0 - edge, s0 + edge, s_mm) * (1 - smoothstep(s1 - edge, s1 + edge, s_mm)))
    nz = fbm((bh, bw), rng, sig=(3, 1.2), wts=(1.0, 0.8), wrap_x=True)
    ringm = np.clip(ringm * (1.0 - 0.10 * np.clip(nz, 0, 2)), 0, 1)
    blue = rgb(*BLUE) * (1.0 + 0.05 * nz[..., None])
    at.alb[sl] = at.alb[sl] * (1 - ringm[..., None]) + blue * ringm[..., None]
    at.h[sl] += 0.06 * ringm

    # 1b. stencils: black name plate text, white ballistic data; read upright with the nose up on both sides
    ink = np.zeros((bh, bw), np.float32)
    t1 = text_mask("ОФАБ-250-270", 26.0, 205.0)
    t2 = text_mask("ТНТ", 34.0, 74.0)
    for ucx in (bw * 0.25, bw * 0.75):                    # theta = 90 deg (+x side), 270 deg (-x side)
        stamp(ink, t1, ucx, (384.0 - M.BODY_S0) * K, wrap_w=bw)
        stamp(ink, t2, ucx, (456.0 - M.BODY_S0) * K, wrap_w=bw)
    wear = fbm((bh, bw), rng, sig=(5, 1.8, 0.7), wts=(1.0, 0.8, 0.6), wrap_x=True)
    ink = ink * (1.0 - 0.45 * smoothstep(0.7, 1.6, wear))
    inkc = rgb(*INK)
    at.alb[sl] = at.alb[sl] * (1 - ink[..., None] * 0.96) + inkc[None, None, :] * ink[..., None] * 0.96
    at.gloss[sl] = at.gloss[sl] * (1 - ink) + 0.28 * ink
    at.h[sl] += 0.05 * ink
    wh = np.zeros((bh, bw), np.float32)                    # white lot / date stencil 20.92 over 15 near the tail
    ta = text_mask("20.92", 17.0, 66.0)
    tb = text_mask("15", 17.0, 26.0)
    for ucx in (bw * 0.25, bw * 0.75):
        stamp(wh, ta, ucx, (790.0 - M.BODY_S0) * K, wrap_w=bw)
        stamp(wh, tb, ucx, (822.0 - M.BODY_S0) * K, wrap_w=bw)
        bar = np.ones((max(2, int(2.2 * K)), int(70.0 * K)), np.float32)
        stamp(wh, bar, ucx, (805.5 - M.BODY_S0) * K, wrap_w=bw)
    wh = wh * (1.0 - 0.40 * smoothstep(0.8, 1.7, wear))
    whc = rgb(*WHITE)
    at.alb[sl] = at.alb[sl] * (1 - wh[..., None] * 0.93) + whc[None, None, :] * wh[..., None] * 0.93
    at.gloss[sl] = at.gloss[sl] * (1 - wh) + 0.32 * wh
    at.h[sl] += 0.05 * wh

    # 1c. weld beads (geometry carries the bead, the texture adds the ripple, the dark toe and wear)
    wob = fbm((bh, bw), rng, sig=(14, 5), wts=(1.0, 0.6), wrap_x=True)
    ripple_all = np.zeros((bh, bw), np.float32)
    for s_c, hw, lam, amp in ((212.0, 7.0, 3.4, 0.45), (M.S_CONE0, 12.0, 4.2, 0.6)):
        xloc = (s_mm - s_c) / hw
        m = bump_arr(xloc) * (np.abs(xloc) < 1)
        ph = 2 * math.pi * (arc / lam + 0.25 * xloc) + 1.4 * wob
        rip = m * (0.5 + 0.5 * np.sin(ph))
        at.h[sl] += amp * rip
        toe = np.exp(-((np.abs(xloc) - 0.92) / 0.22) ** 2) * (np.abs(xloc) < 1.25)
        at.ao[sl] *= 1 - 0.30 * toe
        ripple_all += rip * 0.5
        at.alb[sl] *= (1.0 + 0.05 * (rip - 0.5)[..., None] * (m[..., None] > 0.02))

    def line(s_c, half_w_mm, amp_mm):
        d = (s_mm - s_c) / half_w_mm
        return amp_mm * np.exp(-d * d)
    at.h[sl] += line(114.0, 2.5, -0.5) + line(300.0, 0.9, -0.5) + line(58.0, 1.0, -0.4)      # panel grooves
    at.ao[sl] *= 1 - 0.20 * np.exp(-((s_mm - 300.0) / 1.0) ** 2)

    # longitudinal fin-root welds on the cone (8 seams)
    cone_m = smoothstep(944.0, 962.0, s_mm) * (1 - smoothstep(1180.0, 1205.0, s_mm))
    for th_c in range(0, 360, 45):
        dth = np.angle(np.exp(1j * (th - math.radians(th_c))))
        d = dth * r_here / 5.0
        root = np.exp(-d * d) * cone_m
        phr = 2 * math.pi * (s_mm / 3.2 + 0.3 * d) + 1.2 * wob
        at.h[sl] += 0.5 * root * (0.5 + 0.5 * np.sin(phr))
        wd = 14.0 if th_c % 90 == 0 else 10.0
        at.ao[sl] *= 1 - 0.34 * cone_m * np.exp(-((dth * r_here) / wd) ** 2)

    # 1d. ambient occlusion: lip crease, lug pads, nose
    crease = np.exp(-((s_mm - 112.0) / 9.0) ** 2)
    at.ao[sl] *= 1 - 0.30 * crease
    at.ao[sl] *= 1 - 0.20 * np.exp(-((s_mm - 33.0) / 6.0) ** 2)

    def pad_ao(s_c, th_c_deg, depth=0.5):
        dth = np.angle(np.exp(1j * (th - math.radians(th_c_deg))))
        d = np.maximum(np.abs(s_mm - s_c) / 29.0, np.abs(dth * M.R_BODY) / 47.0)
        return depth * (1 - smoothstep(0.75, 1.5, d))
    for s_c, th_c in ((406.0, 0.0), (656.0, 0.0), (531.0, 180.0)):
        at.ao[sl] *= 1 - pad_ao(s_c, th_c)
    # soot / dirt streaks, heavier toward the tail
    dirt = np.clip(0.5 + 0.5 * streaks((bh, bw), rng, 60, 2.5, wrap_x=True), 0, 1) * smoothstep(110.0, 160.0, s_mm)
    at.ao[sl] *= 1 - 0.10 * dirt * smoothstep(0.0, 1300.0, s_mm)
    at.alb[sl] *= (1 - 0.06 * dirt[..., None] * smoothstep(300.0, 1200.0, s_mm)[..., None])
    # rust-brown bloom under the cone weld
    rustm = np.clip(0.5 + 0.5 * fbm((bh, bw), rng, sig=(10, 4), wts=(1.0, 0.7), wrap_x=True), 0, 1)
    rb = np.exp(-((s_mm - 925.0) / 18.0) ** 2) * smoothstep(0.62, 0.95, rustm) * 0.22
    at.alb[sl] = at.alb[sl] * (1 - rb[..., None]) + rgb(*RUST)[None, None, :] * rb[..., None]

    # 1e. chips on the nose lip, along the weld seams and around the pads
    lipm = (np.exp(-((s_mm - 62.0) / 6.0) ** 2) + 0.35 * np.exp(-((s_mm - 905.0) / 9.0) ** 2) +
            0.5 * np.exp(-((s_mm - 212.0) / 6.0) ** 2) + 0.6 * np.exp(-((s_mm - 38.0) / 6.0) ** 2))
    add_chips(at, sl, 0.055, seed + 21, wrap_x=True, mask=np.clip(lipm, 0, 1))
    add_chips(at, sl, 0.0012, seed + 22, wrap_x=True)

    # ===================================================================== 2. nose face island (planar from the front)
    cx, cy, rad = M.ISL["nose"]
    x0, y0 = int(cx - rad), int(cy - rad)
    n = int(2 * rad)
    sl = at.region(x0, y0, n, n)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    xm = -(xx - rad + 0.5) / K            # model x (u_px = cx - x*K)
    ym = -(yy - rad + 0.5) / K            # model y (v_px = cy - y*K)
    r_mm = np.hypot(xm, ym)
    ang = np.arctan2(xm, ym)
    rng = np.random.default_rng(seed + 31)
    nzd = fbm((n, n), rng, sig=(8, 2.5, 1.0), wts=(1.0, 0.8, 0.5))
    grain = fbm((n, n), rng, sig=(1.3, 0.7), wts=(1.0, 0.8))
    paint = rgb(*PAINT)[None, None, :] * (1 + 0.035 * nzd[..., None] + 0.015 * grain[..., None])
    cap = rgb(*RUBBER)[None, None, :] * (1 + 0.06 * nzd[..., None])
    steel_c = rgb(112, 118, 126)[None, None, :] * (1 + 0.06 * nzd[..., None])
    plug_c = rgb(84, 88, 95)[None, None, :] * (1 + 0.08 * nzd[..., None])
    a = paint
    inner_cap = (r_mm >= 47.5) & (r_mm < 98.0)
    a = np.where(inner_cap[..., None], cap, a)
    ridge = ((r_mm >= 97.5) & (r_mm < 109.5))
    a = np.where(ridge[..., None], steel_c, a)
    a = np.where(((r_mm >= 44.0) & (r_mm < 47.6))[..., None], steel_c, a)       # chamfer of the plug
    a = np.where((r_mm < 44.0)[..., None], plug_c, a)
    at.alb[sl] = a
    metal = np.where(ridge | ((r_mm >= 44.0) & (r_mm < 47.6)), 0.55, 0.0)
    metal = np.where(r_mm < 44.0, 0.5, metal)
    at.metal[sl] = metal.astype(np.float32)
    at.gloss[sl] = np.where(inner_cap, 0.42, np.where(r_mm < 44.0, 0.38, np.where(ridge, 0.44, 0.50 + 0.03 * nzd)))
    hh = 0.05 * nzd + 0.03 * grain
    hh += -0.9 * np.exp(-((r_mm - 30.0) / 1.2) ** 2) * (r_mm < 44)                       # plug groove ring
    slot = (np.abs(xm) < 22.0) & (np.abs(ym) < 2.4)
    hh += -1.2 * smoothstep(-1.0, 1.0, 1.0 - np.maximum(np.abs(ym) - 2.4, 0) * 2) * (np.abs(xm) < 22.0) * (np.abs(ym) < 3.4)
    hh += -0.6 * np.exp(-((r_mm - 98.0) / 1.2) ** 2) + 0.4 * np.exp(-((r_mm - 109.0) / 1.2) ** 2)
    # weld bead ripple at r = 141 (geometry bead 134..148)
    xl = (r_mm - 141.0) / 7.0
    mb = bump_arr(xl) * (np.abs(xl) < 1)
    wobn = fbm((n, n), rng, sig=(10, 4), wts=(1.0, 0.6))
    phn = 2 * math.pi * (ang * 141.0 / 3.6 + 0.25 * xl) + 1.4 * wobn
    ripn = mb * (0.5 + 0.5 * np.sin(phn))
    hh += 0.55 * ripn
    at.h[sl] = hh
    ao = np.ones((n, n), np.float32)
    ao *= 1 - 0.25 * smoothstep(60.0, 98.0, r_mm) * (r_mm < 98)
    ao *= 1 - 0.22 * np.exp(-((r_mm - 109.5) / 3.0) ** 2) * (r_mm > 109)
    ao *= 1 - 0.30 * np.exp(-((r_mm - 48.0) / 3.0) ** 2) * (r_mm > 47)
    ao *= 1 - 0.30 * np.exp(-((np.abs(xl) - 0.92) / 0.22) ** 2) * (np.abs(xl) < 1.25)
    at.ao[sl] = ao
    # chips on the ridge and the outer bead
    ch_mask = np.clip(np.exp(-((r_mm - 103.5) / 5.0) ** 2) + 0.7 * mb, 0, 1)
    n3 = fbm((n, n), rng, sig=(6, 2.0, 0.8), wts=(1.0, 0.8, 0.5))
    n4 = fbm((n, n), rng, sig=(3, 1.2), wts=(1.0, 0.7))
    chip = smoothstep(0.6, 1.1, n3) * ch_mask
    chip_blend(at, sl, chip, smoothstep(0.1, 0.9, n4))

    # ===================================================================== 3. tail disc island (planar from behind)
    cx, cy, rad = M.ISL["tail"]
    x0, y0 = int(cx - rad), int(cy - rad)
    n = int(2 * rad)
    sl = at.region(x0, y0, n, n)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    xm = (xx - rad + 0.5) / K             # u_px = cx + x*K
    ym = -(yy - rad + 0.5) / K
    r_mm = np.hypot(xm, ym)
    rng = np.random.default_rng(seed + 41)
    nzc = fbm((n, n), rng, sig=(6, 2.0, 0.9), wts=(1.0, 0.8, 0.5))
    a = rgb(*PAINT)[None, None, :] * (1 + 0.04 * nzc[..., None])
    plug = (r_mm < 33.0)[..., None]
    a = np.where(plug, rgb(80, 84, 90)[None, None, :] * (1 + 0.07 * nzc[..., None]), a)
    at.alb[sl] = a
    at.metal[sl] = np.where(r_mm < 33, 0.5, 0.0).astype(np.float32)
    at.gloss[sl] = np.where(r_mm < 33, 0.38, 0.5)
    at.h[sl] = (0.05 * nzc - 0.9 * np.exp(-((r_mm - 33.0) / 1.2) ** 2)
                - 1.0 * (np.abs(xm) < 2.2) * (np.abs(ym) < 26.0) * (r_mm < 33))
    at.ao[sl] = 1 - 0.30 * smoothstep(34.0, 57.0, r_mm) - 0.25 * np.exp(-((r_mm - 33.0) / 2.0) ** 2)

    # ===================================================================== 4. fin islands
    def fin_island(name, poly, rim, rib, seed_off, s_rng, rho_rng, tone=0.97):
        x0, y0, w, h = M.ISL[name]
        sl = at.region(x0, y0, w, h)
        paint_base(at, sl, seed_off, tone=tone)
        rng = np.random.default_rng(seed + seed_off)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        s_min, s_max = s_rng
        rho_min, rho_max = rho_rng
        flip = M.plate_flip(+1 if name.endswith("P") else -1)
        S = (s_max - (xx + 0.5) / K) if flip else (s_min + (xx + 0.5) / K)
        R = rho_max - (yy + 0.5) / K
        d = np.full((h, w), 1e9, np.float32)
        for e in rim:
            d = np.minimum(d, seg_dist(S, R, poly[e], poly[(e + 1) % len(poly)]))
        # AO: dark where the plate meets the cone
        cone = np.array([M.cone_r(float(s)) for s in np.linspace(900, 1300, 401)])
        gap = R - cone[np.clip(((S - 900) / 400 * 400).astype(int), 0, 400)]
        at.ao[sl] *= 1 - 0.40 * np.exp(-(np.clip(gap, 0, None) / 16.0) ** 2) * (S < 1110)
        edge_wear = np.exp(-(d / 2.0) ** 2)
        wn = fbm((h, w), rng, sig=(4, 1.5, 0.7), wts=(1.0, 0.8, 0.5))
        n2 = fbm((h, w), rng, sig=(3, 1.2), wts=(1.0, 0.7))
        chips = edge_wear * smoothstep(-0.1, 0.8, wn)
        chip_blend(at, sl, chips, smoothstep(0.2, 1.0, n2))
        # ring crossings: the 16-gon bands meet the plate at s = 1366..1456
        ringz = smoothstep(1372.0, 1378.0, S)
        at.ao[sl] *= 1 - 0.16 * ringz
        at.ao[sl] *= 1 - 0.30 * np.exp(-((S - 1366.0) / 3.0) ** 2)
        if rib is not None:
            sd = sd_stadium(S, R, rib["s"], rib["rho"], rib["L"], rib["W"] / 2)
            if name.endswith("P"):
                # raised rib (geometry): darken the foot, wear on the crown
                foot = np.exp(-((sd - 2.0) / 2.2) ** 2)
                at.ao[sl] *= 1 - 0.28 * foot
                crown = smoothstep(-0.8, -3.2, sd) * 0.0 + np.exp(-((sd + 1.5) / 1.6) ** 2)
                c2 = crown * smoothstep(0.3, 1.1, fbm((h, w), rng, sig=(3, 1.2), wts=(1.0, 0.7)))
                chip_blend(at, sl, c2 * 0.5, smoothstep(0.1, 0.9, n2))
            else:
                # recess on the back of the stamping (normal map only)
                inside = 1 - smoothstep(-1.0, 3.5, sd)
                at.h[sl] += -1.4 * inside * (1 - 0.0)
                at.ao[sl] *= 1 - 0.20 * inside
        at.ao[sl] *= 1 - 0.10 * np.clip(0.5 + 0.5 * streaks((h, w), rng, 14, 3), 0, 1)

    fin_island("bigP", M.BIG_FIN, M.BIG_FIN_RIM, M.BIG_RIB, 51, *M.BIG_RNG)
    fin_island("bigM", M.BIG_FIN, M.BIG_FIN_RIM, M.BIG_RIB, 52, *M.BIG_RNG)
    fin_island("smallP", M.SMALL_FIN, M.SMALL_FIN_RIM, M.SMALL_RIB, 53, *M.SMALL_RNG)
    fin_island("smallM", M.SMALL_FIN, M.SMALL_FIN_RIM, M.SMALL_RIB, 54, *M.SMALL_RNG)

    # ===================================================================== 5. ring bands (16 facets each)
    for name, rr, seed_off in (("ring_o", M.RING_O["r_out"], 61), ("ring_i", M.RING_I["r_out"], 62)):
        x0, y0, w, h = M.ISL[name]
        sl = at.region(x0, y0, w, h)
        paint_base(at, sl, seed_off, wrap_x=False, tone=0.96)
        rng = np.random.default_rng(seed + seed_off)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        fw = 2 * rr * math.sin(math.pi / 16) * K * 2         # round ring: only the eight fin joints leave a line
        xm = xx % fw
        fac = np.minimum(xm, fw - xm) / K                    # mm to the nearest facet edge
        at.h[sl] += -0.4 * np.exp(-(fac / 1.0) ** 2)
        edge = np.minimum(yy, h - 1 - yy) / K
        edge_wear = np.exp(-(edge / 2.2) ** 2)
        wn = fbm((h, w), rng, sig=(4, 1.5, 0.7), wts=(1.0, 0.8, 0.5))
        chips = np.clip(edge_wear * smoothstep(-0.3, 0.7, wn) + 0.35 * np.exp(-(fac / 1.4) ** 2) * smoothstep(0.2, 1.0, wn), 0, 1)
        n2 = fbm((h, w), rng, sig=(3, 1.2), wts=(1.0, 0.7))
        chip_blend(at, sl, chips, smoothstep(0.2, 1.0, n2))
        at.ao[sl] *= 1 - 0.14 * np.clip(0.5 + 0.5 * streaks((h, w), rng, 10, 6), 0, 1)
        at.ao[sl] *= 1 - 0.18 * np.exp(-(fac / 3.0) ** 2)

    # ===================================================================== 6. lug island (bare arch bar) and pad island
    x0, y0, w, h = M.ISL["lug"]
    sl = at.region(x0, y0, w, h)
    rng = np.random.default_rng(seed + 71)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nzl = fbm((h, w), rng, sig=(5, 2.0, 0.8), wts=(1.0, 0.8, 0.5))
    brush = streaks((h, w), rng, 14, 0.6)
    base = rgb(150, 155, 161)
    rustp = np.clip(0.5 + 0.5 * fbm((h, w), rng, sig=(7, 3), wts=(1.0, 0.7)), 0, 1)
    rm = smoothstep(0.74, 0.95, rustp) * 0.30
    alb = base[None, None, :] * (1 + 0.06 * nzl[..., None] + 0.03 * brush[..., None])
    alb = alb * (1 - rm[..., None]) + rgb(*RUST)[None, None, :] * rm[..., None]
    at.alb[sl] = alb
    at.metal[sl] = np.clip(0.50 * (1 - rm) + 0.1 * nzl, 0, 1).astype(np.float32)
    at.gloss[sl] = (0.42 + 0.06 * nzl - 0.12 * rm).astype(np.float32)
    at.h[sl] = 0.035 * nzl + 0.03 * brush
    at.ao[sl] = 1.0 - 0.12 * np.clip(0.5 + 0.5 * streaks((h, w), rng, 6, 2), 0, 1)

    x0, y0, w, h = M.ISL["pad"]
    sl = at.region(x0, y0, w, h)
    paint_base(at, sl, 72, tone=0.98)
    rng = np.random.default_rng(seed + 73)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dxm = np.abs(xx + 0.5 - w / 2) / K
    dzm = np.abs(yy + 0.5 - h / 2) / K
    # the top face is +-12 x 15 mm, the flank runs out to +-20 x 23 mm
    dd = np.maximum((dxm - 13.5) / 8.0, (dzm - 17.0) / 8.0)
    wn = fbm((h, w), rng, sig=(3, 1.2), wts=(1.0, 0.7))
    flank = smoothstep(-0.1, 0.2, dd) * (1 - smoothstep(0.9, 1.1, dd))
    ewear = (np.exp(-((dd - 0.0) / 0.12) ** 2) + np.exp(-((dd - 1.0) / 0.15) ** 2) * 0.6) * smoothstep(-0.2, 0.6, wn)
    chip_blend(at, sl, np.clip(ewear, 0, 1) * 0.7, smoothstep(0.2, 1.0, wn))
    at.ao[sl] *= 1 - 0.25 * flank

    # ===================================================================== 6b. fuzes (bare light alloy, white front band, red membrane)
    KF = M.KF
    f = M.FUZE
    Lt = M.fuze_len()
    for name, seed_off, flipv in (("fuze_n", 91, False), ("fuze_t", 92, True)):
        x0, y0, w, h = M.ISL[name]
        sl = at.region(x0, y0, w, h)
        rng = np.random.default_rng(seed + seed_off)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        t = (yy - 4) / KF                                   # mm along the profile
        if flipv:
            t = Lt - t                                      # t = 0 at the tip on both strips
        nzl = fbm((h, w), rng, sig=(6, 2.0, 0.8), wts=(1.0, 0.8, 0.5))
        brush = streaks((h, w), rng, 1.2, 18)               # turning marks run around the fuze
        alb = rgb(176, 178, 180)[None, None, :] * (1 + 0.05 * nzl[..., None] + 0.05 * brush[..., None])
        metal = np.full((h, w), 0.85, np.float32); gloss = 0.55 + 0.06 * nzl + 0.05 * brush
        hh = 0.04 * brush
        band = t < (f["band"] + 2.2)                        # white front band
        wn = smoothstep(0.25, 0.9, fbm((h, w), rng, sig=(4, 1.5), wts=(1.0, 0.7)))
        wb = band & ~((wn > 0.5) & (np.abs(t - (f["band"] + 2.2)) < 1.5))
        alb = np.where(wb[..., None], rgb(226, 226, 220)[None, None, :] * (1 + 0.03 * nzl[..., None]), alb)
        metal = np.where(wb, 0.0, metal); gloss = np.where(wb, 0.35, gloss)
        col = t > (f["exp"] - f["col"] - 1.8)                # seat collar: darker steel
        alb = np.where(col[..., None], rgb(104, 108, 114)[None, None, :] * (1 + 0.07 * nzl[..., None]), alb)
        metal = np.where(col, 0.6, metal); gloss = np.where(col, 0.42, gloss)
        # two rows of small holes and two turned grooves on the body
        um = xx / w * 2 * math.pi * f["r"]                  # mm around
        for tc, n_h, rh in ((24.0, 6, 1.6), (44.0, 4, 2.0)):
            pitch = 2 * math.pi * f["r"] / n_h
            du = (um + pitch / 2) % pitch - pitch / 2
            d = np.hypot(du, t - tc)
            hole = d < rh
            alb = np.where(hole[..., None], rgb(18, 18, 20)[None, None, :], alb)
            metal = np.where(hole, 0.0, metal); gloss = np.where(hole, 0.1, gloss)
            hh += -0.8 * np.clip(1 - d / (rh + 0.6), 0, 1)
        for tc in (18.0, 50.0):
            g = np.exp(-((t - tc) / 0.5) ** 2)
            hh += -0.35 * g
            alb = alb * (1 - 0.35 * g[..., None])
        at.alb[sl] = alb; at.metal[sl] = np.clip(metal, 0, 1).astype(np.float32)
        at.gloss[sl] = np.clip(gloss, 0, 1).astype(np.float32); at.h[sl] = hh
        ao = 1.0 - 0.30 * np.exp(-((t - (f["exp"] - f["col"] - 1.5)) / 2.5) ** 2) - 0.25 * np.exp(-((Lt - t) / 2.0) ** 2)
        at.ao[sl] = ao.astype(np.float32)
    for name, seed_off in (("fuze_cn", 93), ("fuze_ct", 94)):
        cx, cy, rad = M.ISL[name]
        x0, y0, w = int(cx - rad), int(cy - rad), int(2 * rad)
        sl = at.region(x0, y0, w, w)
        rng = np.random.default_rng(seed + seed_off)
        yy, xx = np.mgrid[0:w, 0:w].astype(np.float32)
        r_mm = np.hypot(xx + 0.5 - rad, yy + 0.5 - rad) / KF
        nzl = fbm((w, w), rng, sig=(6, 2.0, 0.8), wts=(1.0, 0.8, 0.5))
        alb = np.broadcast_to(rgb(226, 226, 220)[None, None, :], (w, w, 3)) * (1 + 0.03 * nzl[..., None])
        mem = r_mm < f["r_mem"]
        alb = np.where(mem[..., None], rgb(96, 38, 34)[None, None, :] * (1 + 0.08 * nzl[..., None]), alb)
        at.alb[sl] = alb; at.metal[sl] = 0.0
        at.gloss[sl] = np.where(mem, 0.30, 0.36).astype(np.float32)
        at.h[sl] = (0.05 * nzl - 0.3 * np.exp(-((r_mm - 12.0) / 0.6) ** 2) * mem).astype(np.float32)
        at.ao[sl] = (1.0 - 0.35 * np.exp(-((r_mm - f["r_mem"]) / 2.0) ** 2) * mem).astype(np.float32)

    # ===================================================================== 6c. weld beads (painted, rippled)
    x0, y0, w, h = M.ISL["weld"]
    sl = at.region(x0, y0, w, h)
    paint_base(at, sl, 95, tone=0.93)
    rng = np.random.default_rng(seed + 96)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wn = fbm((h, w), rng, sig=(5, 2, 0.8), wts=(1.0, 0.8, 0.5))
    mm = xx / 4.0 + 0.6 * wn + 0.8 * np.sin(yy / h * 2 * math.pi)       # stacked crescent ripples every 3.2 mm
    at.h[sl] += 0.9 * (0.5 + 0.5 * np.cos(mm / 3.2 * 2 * math.pi)) + 0.25 * wn
    at.ao[sl] *= 1 - 0.22 * (0.5 - 0.5 * np.cos(mm / 3.2 * 2 * math.pi))
    chip_blend(at, sl, 0.5 * smoothstep(0.35, 0.9, wn), smoothstep(0.2, 1.0, fbm((h, w), rng, sig=(3, 1.2), wts=(1.0, 0.7))))

    # ===================================================================== 7. solid colours
    x0, y0, w, h = M.ISL["steel"]
    sl = at.region(x0, y0, w, h)
    rng = np.random.default_rng(seed + 74)
    nzs = fbm((h, w), rng, sig=(5, 2.0, 0.8), wts=(1.0, 0.8, 0.5))
    at.alb[sl] = rgb(80, 84, 90)[None, None, :] * (1 + 0.10 * nzs[..., None])
    at.metal[sl] = 0.45 + 0.1 * np.clip(nzs, -1, 1)
    at.gloss[sl] = 0.38 + 0.05 * nzs
    at.h[sl] = 0.10 * nzs
    at.ao[sl] = 1.0
    x0, y0, w, h = M.ISL["edge"]
    sl = at.region(x0, y0, w, h)
    paint_base(at, sl, 81, tone=0.80)
    rng = np.random.default_rng(seed + 82)
    n2 = fbm((h, w), rng, sig=(3, 1.2), wts=(1.0, 0.7))
    cw = smoothstep(-0.3, 0.7, fbm((h, w), rng, sig=(5, 2, 0.8), wts=(1.0, 0.8, 0.5)))
    chip_blend(at, sl, cw * 0.55, smoothstep(0.2, 1.0, n2))
    at.ao[sl] = 0.9
    return at


def compose(at, out_prefix):
    diff = at.alb * (1 - at.metal)[..., None] * (0.55 + 0.45 * at.ao)[..., None]
    f0 = 0.04 * (1 - at.metal)[..., None] + at.alb * at.metal[..., None]
    diff8 = (l2s(diff) * 255 + 0.5).astype(np.uint8)
    spec8 = np.dstack([(l2s(f0) * 255 + 0.5).astype(np.uint8), (np.clip(at.gloss, 0, 1) * 255 + 0.5).astype(np.uint8)[..., None]])
    h = at.h
    dhdu = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2.0
    dhdv = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2.0
    g = K       # heights are in mm; gradients per px -> per mm
    n = np.dstack([-dhdu * g, -dhdv * g, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    nrm8 = ((n * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(diff8, "RGB").save(out_prefix + "_diff.png")
    Image.fromarray(spec8, "RGBA").save(out_prefix + "_spec.png")
    Image.fromarray(nrm8, "RGB").save(out_prefix + "_nrm.png")


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "out/ofab-250-270"
    at = build_textures()
    compose(at, out)
    print("textures written", out)
