"""Compose final PBR + Sea Power textures from baked raw passes (numpy only).

python3 compose.py <raw dir> <out dir> <px per meter at RES> <prefix> [palette.json]
out: <out>/<PREFIX>_{BaseColor,Metallic,Roughness,Normal,AO,ORM}_<res>.png and <out>/seapower/<prefix>_{diff,spec,nrm}.png
palette.json (optional): {"paint": [r,g,b] sRGB, "stencil": [r,g,b], "red": [r,g,b]}; optional part overrides
  "plated", "rubber", "conn", "primer" (defaults: yellow cadmium, red-brown rubber, olive connector, yellow-green primer)
"""
import os, sys, json
import numpy as np
import cv2
from PIL import Image

RAW, TEX, PX_PER_M, PREFIX = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
PAL = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else {}
os.makedirs(TEX + '/seapower', exist_ok=True)


def load(n):
    return np.load('%s/%s.npy' % (RAW, n), mmap_mode='r')


MM = {k: load(k) for k in ('A_edge_nz_id', 'B_noise', 'C_ao', 'D_normal', 'E_stencil', 'F_height')}
RES = MM['A_edge_nz_id'].shape[0]
TAG = '%dk' % (RES // 1024)
PAINT, STEEL, PLATED, BLACK, RUBBER, CABLE, CONN, LABEL, PRIMER = range(9)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def srgb2lin(c):
    c = np.asarray(c, np.float32) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin2srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def mix(a, b, t):
    t = t[..., None] if np.ndim(t) == 2 else t
    return a * (1 - t) + b * t


def strip(r0, r1):
    """All per-texel work for rows r0:r1 (caller adds overlap rows)."""
    g = lambda k: np.asarray(MM[k][r0:r1], np.float32)
    A, Bn, NB, ST, HT = g('A_edge_nz_id'), g('B_noise'), g('D_normal'), g('E_stencil'), g('F_height')
    AO = g('C_ao')[..., 0]
    edge, nz = A[..., 0], A[..., 1] * 2 - 1
    pid = np.clip(np.round(A[..., 2] * 16 - 0.5), 0, 15).astype(np.int32)
    n1, n2, n3 = Bn[..., 0], Bn[..., 1], Bn[..., 2]
    # ------------------------------------------------------------------ masks
    convex = ss(0.6, 0.92, AO)
    wear_raw = edge * convex
    chips = ss(0.50, 0.70, wear_raw * (0.55 + 0.9 * n2) + (n3 - 0.5) * 0.35)
    chips = np.maximum(chips, ss(0.80, 0.84, n3 * 0.55 + n2 * 0.45) * 0.8 * (pid == PAINT))   # rare flat-surface chips
    primer_ring = np.clip(ss(0.30, 0.50, wear_raw * (0.55 + 0.9 * n2) + (n3 - 0.5) * 0.35) - chips, 0, 1)
    grime = np.clip((1 - AO) ** 1.4 * (0.65 + 0.7 * n2), 0, 1)
    dust = ss(0.45, 0.95, nz) * (0.25 + 0.75 * n1) * 0.45
    hb = cv2.GaussianBlur(HT[..., 0], (0, 0), 0.6)
    hg = cv2.GaussianBlur(HT[..., 1], (0, 0), 0.7)
    sb, sr = ST[..., 0], ST[..., 1]

    # ------------------------------------------------------------------ per-part base color / metal / rough
    H, W = pid.shape
    base = np.zeros((H, W, 3), np.float32)
    metal = np.zeros((H, W), np.float32)
    rough = np.zeros((H, W), np.float32)


    def put(mask, col, met, rgh):
        base[mask] = col[mask] if np.ndim(col) == 3 else col
        metal[mask] = met[mask] if np.ndim(met) == 2 else met
        rough[mask] = rgh[mask] if np.ndim(rgh) == 2 else rgh


    paint = srgb2lin(PAL.get('paint', (156, 160, 156))) * (0.92 + 0.16 * n1)[..., None]
    paint = mix(paint, srgb2lin((156, 150, 128)), dust)
    paint = mix(paint, srgb2lin((62, 57, 50)), np.clip(grime * 0.75 + hg * 0.4, 0, 1))
    paint_r = 0.52 + 0.12 * (n2 - 0.5) + grime * 0.12 + dust * 0.15
    # stencils (worn with the paint)
    stl = np.clip(sb * (1 - chips), 0, 1)
    str_ = np.clip(sr * (1 - chips), 0, 1)
    paint = mix(paint, srgb2lin(PAL.get('stencil', (24, 24, 23))), stl * 0.95)
    paint = mix(paint, srgb2lin(PAL.get('red', (158, 32, 26))), str_ * 0.95)
    paint_r = paint_r * (1 - 0.15 * np.maximum(stl, str_))
    # chips: primer ring, then bare light alloy / steel
    pr_col = srgb2lin(PAL.get('chip_primer', (150, 156, 78)))
    bare = srgb2lin((168, 168, 170)) * (0.85 + 0.3 * n3)[..., None]
    p_col = mix(mix(paint, pr_col, primer_ring * 0.9), bare, chips)
    p_met = chips * 0.95
    p_rgh = mix(mix(paint_r[..., None], np.full((H, W, 1), 0.65), primer_ring[..., None] * 0.9),
                np.full((H, W, 1), 0.33), chips[..., None])[..., 0]
    put(pid == PAINT, p_col, p_met, p_rgh)

    steel = mix(srgb2lin((70, 71, 74)) * (0.9 + 0.2 * n1)[..., None], srgb2lin((150, 150, 152)), np.clip(edge * 0.8, 0, 1))
    steel = mix(steel, srgb2lin((60, 50, 40)), grime * 0.4)
    put(pid == STEEL, steel, 0.85, 0.42 - 0.12 * edge + grime * 0.1)

    if 'plated' in PAL:   # optional override (v3 pylons: plain zinc-plated steel instead of yellow cadmium)
        cad = srgb2lin(PAL['plated']) * np.ones_like(n1)[..., None]
    else:
        cad = mix(srgb2lin((205, 172, 88)), srgb2lin((176, 168, 82)), ss(0.35, 0.65, n1))
    cad = mix(cad * (0.9 + 0.2 * n2)[..., None], srgb2lin((80, 66, 40)), grime * 0.5)
    put(pid == PLATED, cad, 1.0, 0.30 + 0.1 * n2 + grime * 0.15)

    blk = mix(srgb2lin((22, 22, 22)), srgb2lin((70, 70, 70)), np.clip(edge * convex, 0, 1) * 0.6)
    blk = mix(blk, srgb2lin((120, 110, 95)), dust * 0.6)
    put(pid == BLACK, blk, 0.0, 0.5 - 0.15 * edge + dust * 0.2)

    rub = mix(srgb2lin(PAL.get('rubber', (98, 50, 40))) * (0.9 + 0.2 * n2)[..., None], srgb2lin((120, 108, 92)), dust)
    put(pid == RUBBER, rub, 0.0, 0.85)

    cab = srgb2lin((66, 68, 56)) * (0.85 + 0.3 * n3)[..., None]
    cab = mix(cab, srgb2lin((120, 112, 96)), dust * 0.7)
    put(pid == CABLE, cab, 0.0, 0.72)

    con = mix(srgb2lin(PAL.get('conn', (112, 114, 72))) * (0.9 + 0.2 * n1)[..., None], srgb2lin((170, 168, 150)), np.clip(edge * 0.7, 0, 1))
    put(pid == CONN, con, 0.75, 0.40)

    lab = mix(srgb2lin((214, 188, 96)) * (0.92 + 0.16 * n1)[..., None], srgb2lin((24, 24, 23)), np.clip(sb, 0, 1) * 0.95)
    lab = mix(lab, srgb2lin((80, 70, 55)), grime * 0.4)
    put(pid == LABEL, lab, 0.0, 0.45)

    pri = mix(srgb2lin(PAL.get('primer', (158, 164, 76))) * (0.9 + 0.2 * n1)[..., None], srgb2lin((60, 58, 40)), grime * 0.6)
    put(pid == PRIMER, pri, 0.0, 0.7)

    rough = np.clip(rough, 0.05, 1.0)
    metal = np.clip(metal, 0.0, 1.0)

    # ------------------------------------------------------------------ normal: baked bevel normal + painted details
    height = hb * 0.0012 - hg * 0.0005                  # meters
    hp = height * PX_PER_M                              # in texels
    dhdu = (np.roll(hp, -1, 1) - np.roll(hp, 1, 1)) * 0.5
    dhdv = -(np.roll(hp, -1, 0) - np.roll(hp, 1, 0)) * 0.5
    nd = np.dstack([-dhdu, -dhdv, np.ones_like(hp)])
    nd /= np.linalg.norm(nd, axis=2, keepdims=True)
    nb = NB * 2 - 1
    nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    nrm = np.dstack([nb[..., 0] + nd[..., 0], nb[..., 1] + nd[..., 1], nb[..., 2] * nd[..., 2]])
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    ao = np.clip(AO * (1 - 0.3 * hg), 0, 1)
    return base, metal, rough, nrm, ao


# ------------------------------------------------------------------ write (strip by strip, 4k and 2k)
def down(arr, f):
    return cv2.resize(arr, (arr.shape[1] // f, arr.shape[0] // f), interpolation=cv2.INTER_AREA)


O4 = {k: np.zeros((RES, RES, c), np.uint8) for k, c in (('base', 3), ('metal', 1), ('rough', 1), ('ao', 1), ('nrm', 3),
                                                         ('diff', 3), ('spec', 4))}
O2 = {k: np.zeros((RES // 2, RES // 2, v.shape[2]), np.uint8) for k, v in O4.items()}   # half-size copies
STEP, OV = 512, 8
q8 = lambda x: (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)
for r0 in range(0, RES, STEP):
    a0, a1 = max(0, r0 - OV), min(RES, r0 + STEP + OV)
    base, metal, rough, nrm, ao = strip(a0, a1)
    c0, c1 = r0 - a0, r0 - a0 + STEP
    base, metal, rough, nrm, ao = (x[c0:c1] for x in (base, metal, rough, nrm, ao))
    nrm = np.nan_to_num(nrm, nan=0.0); nrm[..., 2] = np.where(np.abs(nrm).sum(2) == 0, 1, nrm[..., 2])
    # Sea Power (Marmoset Bumped Specular IBL): diffuse = non-metal albedo with light AO,
    # spec RGB = F0 color (0.04 dielectric, albedo for metals), spec A = gloss (1 - roughness)
    diff = lin2srgb(base * (1 - metal[..., None]) * (0.55 + 0.45 * ao[..., None]))
    spec = np.dstack([lin2srgb(mix(np.full_like(base, 0.04), base, metal)), 1 - rough])
    layers = {'base': lin2srgb(base), 'metal': metal[..., None], 'rough': rough[..., None], 'ao': ao[..., None],
              'nrm': nrm, 'diff': diff, 'spec': spec}
    for k, v in layers.items():
        O4[k][r0:r0 + STEP] = q8(v * 0.5 + 0.5 if k == 'nrm' else v)
        d = down(v, 2)
        d = d[..., None] if d.ndim == 2 else d
        if k == 'nrm':
            d = d / np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-6) * 0.5 + 0.5
        O2[k][r0 // 2:(r0 + STEP) // 2] = q8(d)
    print('rows', r0, flush=True)

save = lambda path, a: Image.fromarray(a[..., 0] if a.shape[2] == 1 else a).save(path)
P = PREFIX.upper()
save('%s/%s_BaseColor_%s.png' % (TEX, P, TAG), O4['base'])
save('%s/%s_Metallic_%s.png' % (TEX, P, TAG), O4['metal'])
save('%s/%s_Roughness_%s.png' % (TEX, P, TAG), O4['rough'])
save('%s/%s_AO_%s.png' % (TEX, P, TAG), O4['ao'])
save('%s/%s_Normal_%s.png' % (TEX, P, TAG), O4['nrm'])
save('%s/%s_ORM_%s.png' % (TEX, P, TAG), np.dstack([O4['ao'], O4['rough'], O4['metal']]))
save('%s/seapower/%s_diff.png' % (TEX, PREFIX.lower()), O4['diff'])
save('%s/seapower/%s_spec.png' % (TEX, PREFIX.lower()), O4['spec'])
save('%s/seapower/%s_nrm.png' % (TEX, PREFIX.lower()), O4['nrm'])
print('composed', RES, P)
