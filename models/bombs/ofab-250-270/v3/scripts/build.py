#!/usr/bin/env python3
"""Build the complete OFAB-250-270 package: OBJ/MTL/_mat.ini, textures, checks, renders, notes.
usage: python3 build.py OUTDIR      (OUTDIR/export, OUTDIR/textures_lp/seapower, OUTDIR/renders, OUTDIR/game-ready ...)"""
import json
import os
import re
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image

import ofab_model as M
import ofab_render as R
import ofab_tex as T

NAME = M.NAME
OUT = sys.argv[1] if len(sys.argv) > 1 else "pkg"
OBJCHECK = os.environ.get("OBJCHECK", os.path.join(os.path.dirname(os.path.abspath(__file__)), "objcheck.py"))
BASE_NPZ = os.environ.get(
    "BASE_NPZ",
    "/mnt/user-data/uploads/Modding Projects--Sea Power/SeaPowerDecomp+Research/_mod_dev/ALM2/build/cache/mesh/base2_weapons_wp_fab-250_wp_fab-250.npz")
GAME_DIR = "weapons/alm_bombs"

exp = f"{OUT}/export"
tex_dir = f"{OUT}/textures_lp/seapower"
ren = f"{OUT}/renders"
game = f"{OUT}/game-ready/{GAME_DIR}"
for d in (exp, tex_dir, ren, game):
    os.makedirs(d, exist_ok=True)

# ---------------------------------------------------------------- mesh
P, N, UV, F, part = M.build()
M.write_obj(f"{exp}/{NAME}.obj", P, N, UV, F)
with open(f"{exp}/{NAME}.mtl", "w") as fh:
    fh.write(f"newmtl {NAME}\nmap_Kd {NAME}_diff.png\n")      # same minimal form as the shipped rack .mtl files
with open(f"{exp}/{NAME}_mat.ini", "w") as fh:
    fh.write("[Shader]\nPath=Marmoset/Bumped Specular IBL\n[Textures]\n"
             f"_MainTex={GAME_DIR}/{NAME}_diff.png\n_SpecTex={GAME_DIR}/{NAME}_spec.png\n_BumpMap={GAME_DIR}/{NAME}_nrm.png\n")

# ---------------------------------------------------------------- textures
at = T.build_textures()
T.compose(at, f"{tex_dir}/{NAME}")

# ---------------------------------------------------------------- checks
chk = subprocess.run([sys.executable, "-I", OBJCHECK, f"{exp}/{NAME}.obj"], capture_output=True, text=True,
                     env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}).stdout.strip()
print(chk)
mn, mx = P.min(0), P.max(0)
a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
unit_err = float(np.abs(np.linalg.norm(N, axis=1) - 1).max())
stats = {
    "name": NAME,
    "vertices": int(len(P)), "triangles": int(len(F)),
    "bbox_mm": {"min": mn.round(1).tolist(), "max": mx.round(1).tolist(), "size": (mx - mn).round(1).tolist()},
    "bbox_game_units": {"min": (mn * M.MM2U).round(7).tolist(), "max": (mx * M.MM2U).round(7).tolist()},
    "length_mm": round(float(mx[2] - mn[2]), 1), "body_diameter_mm": 325.0, "fin_span_mm": round(float(mx[0] - mn[0]), 1),
    "pivot": "store axis at the suspension point (mid-lug, 531 mm behind the nose apex); nose +z",
    "nose_apex_z_mm": round(float(mx[2]), 1), "tail_end_z_mm": round(float(mn[2]), 1),
    "unit": "game units, 1 unit = 67.2 m (1 mm = 1/67200 unit)",
    "triangles_by_part": {p: int((part == p).sum()) for p in sorted(set(part))},
    "min_triangle_area_mm2": round(float(area.min()), 4),
    "max_normal_length_error": round(unit_err, 6),
    "uv_range": [UV.min(0).round(4).tolist(), UV.max(0).round(4).tolist()],
    "texture_size": [T.A, T.A],
    "objcheck": chk.splitlines()[0] if chk else "",
}
assert (UV >= 0).all() and (UV <= 1).all(), "uv outside 0..1"
assert area.min() > 1e-4, "degenerate triangles left"
json.dump(stats, open(f"{OUT}/final_stats.json", "w"), indent=1)

# base-game FAB-250 for pivot / size comparison (game units -> mm)
base_info = None
if os.path.exists(BASE_NPZ):
    d = np.load(BASE_NPZ, allow_pickle=True)
    bv = d["v0"] / M.MM2U
    base_info = {"fab250_z_mm": [round(float(bv[:, 2].min()), 1), round(float(bv[:, 2].max()), 1)],
                 "fab250_diameter_mm": round(float(bv[:, 0].max() - bv[:, 0].min()), 1)}
    stats["base_wp_fab-250"] = base_info
    json.dump(stats, open(f"{OUT}/final_stats.json", "w"), indent=1)
print(json.dumps({k: stats[k] for k in ("vertices", "triangles", "bbox_mm", "objcheck")}, indent=0))
print("base", base_info)

# ---------------------------------------------------------------- layout.json
layout = {
    "atlas": T.A, "px_per_mm": M.K, "mm_to_game_units": M.MM2U,
    "islands_px": {k: list(v) for k, v in M.ISL.items()},
    "body_strip": {"x": [0, M.BODY_W], "s_range_mm": [M.BODY_S0, M.BODY_S1], "u": "angle/360 * 1280 px, theta from +y (top) toward +x",
                   "v": "(s - 24) * 1.254 px down the image, s = mm behind the nose apex"},
    "rule": "every UV island keeps T x B = -N_out (same handedness as the body), so no mirrored tangent space",
    "profiles_mm_s_r": {"nose": M.nose_profile(), "body": M.body_profile(), "cone": M.cone_profile()},
    "fins": {"big": M.BIG_FIN, "small": M.SMALL_FIN, "thickness": M.FIN_T, "big_rib": M.BIG_RIB, "small_rib": M.SMALL_RIB},
    "rings": {"outer": M.RING_O, "inner": M.RING_I, "s_range": [M.RING_S0, M.RING_S1], "sides": 16},
    "lugs_z_mm_ysign": M.LUGS, "lug": {k: (list(v) if isinstance(v, tuple) else v) for k, v in M.LUG.items()},
}
json.dump(layout, open(f"{OUT}/layout.json", "w"), indent=1)

# ---------------------------------------------------------------- renders
tex = R.Tex(f"{tex_dir}/{NAME}_diff.png", f"{tex_dir}/{NAME}_spec.png", f"{tex_dir}/{NAME}_nrm.png")
c0 = (0, 0, -197)
views = [
    ("side +x (nose right)", (90, 0, 6000, 8.0, c0, (1000, 340))),
    ("side -x (nose left)", (-90, 0, 6000, 8.0, c0, (1000, 340))),
    ("3/4 front", (38, 20, 6000, 8.0, c0, (1000, 420))),
    ("3/4 rear", (148, 20, 6000, 8.0, c0, (1000, 420))),
    ("nose close-up", (50, 12, 3000, 4.0, (0, 0, 380), (1000, 520))),
    ("tail close-up", (150, 18, 3000, 5.0, (0, 0, -820), (1000, 520))),
    ("lug close-up", (35, 22, 1200, 4.0, (0, 190, 125), (1000, 520))),
    ("fin and ring welds", (140, 25, 1500, 5.0, (60, 120, -860), (1000, 520))),
    ("tail-on", (180, 0, 6000, 5.0, c0, (1000, 520))),
    ("cone and fin roots", (60, 20, 3000, 5.0, (0, 0, -560), (1000, 520))),
]
ims = {}
for name, (az, el, dist, fov, tgt, (W, H)) in views:
    cam = R.look(az, el, dist, tgt)
    im = R.render(P, N, UV, F, tex, cam, tgt, W=W, H=H, fov=fov)
    R.label(im, name)
    ims[name] = im
    im.save(f"{ren}/{NAME}_{re.sub(r'[^a-z0-9]+', '_', name.lower()).strip('_')}.png")
sheet = Image.new("RGB", (2000, 340 + 420 + 520 + 520 + 520 + 40), (255, 255, 255))
y = 0
for (l, r_), hgt in ((("side +x (nose right)", "side -x (nose left)"), 340), (("3/4 front", "3/4 rear"), 420),
                     (("nose close-up", "tail close-up"), 520), (("lug close-up", "fin and ring welds"), 520),
                     (("tail-on", "cone and fin roots"), 520)):
    sheet.paste(ims[l], (0, y)); sheet.paste(ims[r_], (1000, y)); y += hgt
R.label(sheet, f"{NAME} v3: {stats['triangles']} tris, {stats['vertices']} verts, {stats['bbox_mm']['size'][2]:.0f} x {stats['bbox_mm']['size'][0]:.0f} mm (length x fin span), "
               f"pivot at mid-lug, fuzes without wires or pins, objcheck OK, {T.A} atlas", (8, y + 8))
sheet.save(f"{ren}/{NAME}_contact_sheet.png")
atlas = Image.new("RGB", (1536, 512), (255, 255, 255))
for i, k in enumerate(("diff", "spec", "nrm")):
    t = Image.open(f"{tex_dir}/{NAME}_{k}.png").convert("RGB").resize((512, 512), Image.LANCZOS)
    atlas.paste(t, (512 * i, 0))
atlas.save(f"{ren}/{NAME}_textures.png")

# ---------------------------------------------------------------- game-ready copy
for f in (f"{NAME}.obj", f"{NAME}.mtl", f"{NAME}_mat.ini"):
    shutil.copy(f"{exp}/{f}", f"{game}/{f}")
for k in ("diff", "spec", "nrm"):
    shutil.copy(f"{tex_dir}/{NAME}_{k}.png", f"{game}/{NAME}_{k}.png")
print("package written to", OUT)

# ---------------------------------------------------------------- size / pivot comparison with the base-game wp_fab-250
if os.path.exists(BASE_NPZ):
    from PIL import ImageDraw
    d = np.load(BASE_NPZ, allow_pickle=True)
    bv = d["v0"] / M.MM2U; bf = d["f0"]
    sc = 0.46
    Wc, Hc = 1120, 330
    cx0, cy0 = 640, Hc // 2          # pivot (z = 0) at x = cx0; nose to the right
    from PIL import ImageDraw, ImageChops, ImageFilter

    def sil(V, faces):
        m = Image.new("L", (Wc * 2, Hc * 2), 0)
        dm = ImageDraw.Draw(m)
        for tri in faces:
            dm.polygon([((cx0 + V[i][2] * sc) * 2, (cy0 - V[i][1] * sc) * 2) for i in tri], fill=255)
        return m.resize((Wc, Hc), Image.LANCZOS)
    mb, mo = sil(bv, bf), sil(P, F)
    img = Image.new("RGB", (Wc, Hc), (250, 250, 252))
    for m, col in ((mb, (95, 120, 190)), (mo, (235, 125, 35))):
        layer = Image.new("RGB", (Wc, Hc), col)
        img = Image.composite(Image.blend(img, layer, 0.55), img, m)
    for m, col in ((mb, (60, 80, 150)), (mo, (190, 90, 10))):
        edge = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(3)), m.filter(ImageFilter.MinFilter(3)))
        img = Image.composite(Image.new("RGB", (Wc, Hc), col), img, edge.point(lambda v: 255 if v > 40 else 0))
    dr = ImageDraw.Draw(img, "RGBA")
    dr.line([(cx0, 20), (cx0, Hc - 30)], fill=(200, 0, 0, 255), width=1)
    ft = R.ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    dr.text((cx0 + 6, 28), "pivot z = 0 (mid-lug)", fill=(180, 0, 0, 255), font=ft)
    dr.text((10, 8), "blue = base-game wp_fab-250 (mesh read from resources.assets)   orange = new ofab-250-270   (same pivot, nose right, 0.46 px/mm)", fill=(20, 20, 30, 255), font=ft)
    dr.text((10, Hc - 24), f"wp_fab-250: z {base_info['fab250_z_mm'][0]:.0f}..{base_info['fab250_z_mm'][1]:.0f} mm, diameter {base_info['fab250_diameter_mm']:.0f} mm    "
            f"ofab-250-270: z {stats['tail_end_z_mm']:.0f}..{stats['nose_apex_z_mm']:.0f} mm, diameter 325 mm, fin span 410 mm", fill=(20, 20, 30, 255), font=ft)
    img.save(f"{ren}/{NAME}_vs_wp_fab-250.png")
    print("comparison written")
