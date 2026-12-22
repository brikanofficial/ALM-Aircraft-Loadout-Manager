#!/usr/bin/env python3
"""Tiny software renderer (numpy visibility buffer + textured Blinn-Phong) for previews.
Follows Unity's conventions: left-handed (right = up x forward), front face = side cross(b-a, c-a) points to."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def srgb2lin(c):
    c = np.asarray(c, np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)


def lin2srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


class Tex:
    def __init__(self, diff, spec, nrm):
        self.diff = srgb2lin(np.asarray(Image.open(diff).convert("RGB"), np.float32) / 255)
        sp = np.asarray(Image.open(spec).convert("RGBA"), np.float32) / 255
        self.spec = srgb2lin(sp[..., :3])
        self.gloss = sp[..., 3]
        self.nrm = np.asarray(Image.open(nrm).convert("RGB"), np.float32) / 255 * 2 - 1
        self.H, self.W = self.diff.shape[:2]

    def _bil(self, arr, u, v):
        x = u * self.W - 0.5
        y = (1 - v) * self.H - 0.5
        x0 = np.floor(x).astype(np.int64); y0 = np.floor(y).astype(np.int64)
        fx = (x - x0).astype(np.float32); fy = (y - y0).astype(np.float32)
        xa = np.clip(x0, 0, self.W - 1); xb = np.clip(x0 + 1, 0, self.W - 1)
        ya = np.clip(y0, 0, self.H - 1); yb = np.clip(y0 + 1, 0, self.H - 1)
        if arr.ndim == 3:
            fx = fx[:, None]; fy = fy[:, None]
        top = arr[ya, xa] * (1 - fx) + arr[ya, xb] * fx
        bot = arr[yb, xa] * (1 - fx) + arr[yb, xb] * fx
        return top * (1 - fy) + bot * fy

    def sample(self, u, v):
        return self._bil(self.diff, u, v), self._bil(self.spec, u, v), self._bil(self.gloss, u, v), self._bil(self.nrm, u, v)


def _nrm(v):
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.maximum(n, 1e-12)


def render(P, N, UV, F, tex, cam, target, W=900, H=360, fov=18.0, up=(0, 1, 0), ss=2, bg=((236, 238, 242), (200, 205, 214)),
           ortho_h=None):
    P = np.asarray(P, np.float64); N = np.asarray(N, np.float64); UV = np.asarray(UV, np.float64); F = np.asarray(F)
    cam = np.asarray(cam, np.float64); target = np.asarray(target, np.float64)
    fwd = _nrm(target - cam); right = _nrm(np.cross(np.asarray(up, float), fwd)); upv = np.cross(fwd, right)
    rel = P - cam
    xc, yc, zc = rel @ right, rel @ upv, rel @ fwd
    Ws, Hs = W * ss, H * ss
    if ortho_h:
        f = Hs / ortho_h
        sx = Ws / 2 + f * xc; sy = Hs / 2 - f * yc
        zc_p = np.ones_like(zc)
    else:
        f = 0.5 * Hs / math.tan(math.radians(fov) / 2)
        sx = Ws / 2 + f * xc / zc; sy = Hs / 2 - f * yc / zc
        zc_p = zc
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    ng = np.cross(b - a, c - a)
    front = (ng * (cam - a)).sum(1) > 0
    zbuf = np.full((Hs, Ws), np.inf); idb = np.full((Hs, Ws), -1, np.int32)
    b0b = np.zeros((Hs, Ws), np.float32); b1b = np.zeros((Hs, Ws), np.float32)
    for t in np.nonzero(front)[0]:
        i0, i1, i2 = F[t]
        x0, y0, x1, y1, x2, y2 = sx[i0], sy[i0], sx[i1], sy[i1], sx[i2], sy[i2]
        mnx = max(int(math.floor(min(x0, x1, x2))), 0); mxx = min(int(math.ceil(max(x0, x1, x2))), Ws - 1)
        mny = max(int(math.floor(min(y0, y1, y2))), 0); mxy = min(int(math.ceil(max(y0, y1, y2))), Hs - 1)
        if mnx > mxx or mny > mxy:
            continue
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-9:
            continue
        X, Y = np.meshgrid(np.arange(mnx, mxx + 1) + 0.5, np.arange(mny, mxy + 1) + 0.5)
        l0 = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / den
        l1 = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / den
        l2 = 1 - l0 - l1
        m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        if not m.any():
            continue
        z0, z1, z2 = zc_p[i0], zc_p[i1], zc_p[i2]
        iw = l0 / z0 + l1 / z1 + l2 / z2
        z = 1.0 / iw
        sub = zbuf[mny:mxy + 1, mnx:mxx + 1]
        upd = m & (z < sub)
        if not upd.any():
            continue
        sub[upd] = z[upd]
        idb[mny:mxy + 1, mnx:mxx + 1][upd] = t
        b0b[mny:mxy + 1, mnx:mxx + 1][upd] = (l0 / z0 / iw)[upd]
        b1b[mny:mxy + 1, mnx:mxx + 1][upd] = (l1 / z1 / iw)[upd]
    # background gradient
    yy = np.linspace(0, 1, Hs)[:, None, None]
    top = np.array(bg[0], np.float32) / 255; bot = np.array(bg[1], np.float32) / 255
    img = (top * (1 - yy) + bot * yy) * np.ones((1, Ws, 1), np.float32)
    img = srgb2lin(img)
    cov = idb >= 0
    ys, xs = np.nonzero(cov)
    tid = idb[ys, xs]
    fb0 = b0b[ys, xs].astype(np.float64)[:, None]; fb1 = b1b[ys, xs].astype(np.float64)[:, None]; fb2 = 1 - fb0 - fb1
    tri = F[tid]
    pos = fb0 * P[tri[:, 0]] + fb1 * P[tri[:, 1]] + fb2 * P[tri[:, 2]]
    nrm = _nrm(fb0 * N[tri[:, 0]] + fb1 * N[tri[:, 1]] + fb2 * N[tri[:, 2]])
    uv = fb0 * UV[tri[:, 0]] + fb1 * UV[tri[:, 1]] + fb2 * UV[tri[:, 2]]
    # per-triangle tangent frame from UV derivatives
    e1 = P[F[:, 1]] - P[F[:, 0]]; e2 = P[F[:, 2]] - P[F[:, 0]]
    d1 = UV[F[:, 1]] - UV[F[:, 0]]; d2 = UV[F[:, 2]] - UV[F[:, 0]]
    det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
    det = np.where(np.abs(det) < 1e-12, 1e-12, det)
    Tt = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det[:, None]
    Bt = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det[:, None]
    T = Tt[tid]; B = Bt[tid]
    T = _nrm(T - nrm * (T * nrm).sum(1, keepdims=True))
    B = _nrm(B - nrm * (B * nrm).sum(1, keepdims=True) - T * (B * T).sum(1, keepdims=True))
    alb, f0, gl, tn = tex.sample(uv[:, 0], uv[:, 1])
    tn = _nrm(tn)
    n = _nrm(T * tn[:, 0:1] + B * tn[:, 1:2] + nrm * tn[:, 2:3])
    V = _nrm(cam - pos)
    lights = [(np.array([-0.45, 0.80, -0.40]), np.array([1.00, 0.97, 0.92]) * 2.6),
              (np.array([0.70, 0.25, 0.65]), np.array([0.70, 0.78, 0.95]) * 0.9)]
    sky = np.array([0.62, 0.70, 0.85], np.float32); gnd = np.array([0.20, 0.19, 0.18], np.float32)
    hemi = (n[:, 1:2] * 0.5 + 0.5)
    col = alb * (gnd * (1 - hemi) + sky * hemi) * 0.9
    shin = 2.0 ** (2 + gl * 9)[:, None]
    for L, Lc in lights:
        L = _nrm(L)
        nl = np.clip((n * L).sum(1, keepdims=True), 0, 1)
        Hh = _nrm(L + V)
        nh = np.clip((n * Hh).sum(1, keepdims=True), 0, 1)
        col += alb * Lc * nl / math.pi
        col += f0 * Lc * (shin + 8) / (8 * math.pi) * nh ** shin * nl * 0.9
    img[ys, xs] = col
    out = lin2srgb(img)
    out = (out * 255 + 0.5).astype(np.uint8)
    im = Image.fromarray(out).resize((W, H), Image.LANCZOS)
    return im


def look(az_deg, el_deg, dist, target=(0, 0, 0)):
    az, el = math.radians(az_deg), math.radians(el_deg)
    d = np.array([math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)])
    return np.asarray(target) + d * dist


def label(im, text, xy=(8, 6)):
    dr = ImageDraw.Draw(im)
    try:
        ft = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    except Exception:
        ft = ImageFont.load_default()
    dr.text(xy, text, fill=(20, 20, 30), font=ft)
    return im
