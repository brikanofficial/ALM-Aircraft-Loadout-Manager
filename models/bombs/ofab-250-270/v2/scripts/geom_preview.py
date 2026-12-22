#!/usr/bin/env python3
"""quick geometry preview with placeholder textures: python3 geom_preview.py OUT.png [views]"""
import sys
import numpy as np
from PIL import Image
import ofab_model as M
import ofab_render as R

out = sys.argv[1] if len(sys.argv) > 1 else "geom.png"
which = sys.argv[2].split(",") if len(sys.argv) > 2 else None
for n, c in (("ph_diff.png", (150, 155, 165, 255)), ("ph_spec.png", (20, 20, 20, 140)), ("ph_nrm.png", (128, 128, 255, 255))):
    Image.new("RGBA", (4, 4), c).save(n)
tex = R.Tex("ph_diff.png", "ph_spec.png", "ph_nrm.png")
P, N, UV, F, part = M.build()
V = {
    "side": (90, 0, 6000, 8.0, (0, 0, -197), (1000, 340)),
    "34front": (38, 20, 6000, 8.0, (0, 0, -197), (1000, 420)),
    "34rear": (148, 20, 6000, 8.0, (0, 0, -197), (1000, 420)),
    "nose": (50, 12, 3000, 4.0, (0, 0, 380), (1000, 520)),
    "tail": (150, 18, 3000, 5.0, (0, 0, -820), (1000, 520)),
    "lug_34": (35, 22, 1200, 4.0, (0, 190, 125), (1000, 520)),
    "lug_side": (90, 4, 1200, 4.0, (0, 190, 125), (1000, 520)),
    "lug_front": (0, 6, 1200, 4.0, (0, 190, 125), (1000, 520)),
    "lug_top": (0, 80, 1200, 4.0, (0, 190, 125), (1000, 520)),
    "lug_bottom": (35, -22, 1200, 4.0, (0, -190, 0), (1000, 520)),
}
ims = []
for k, (az, el, d, fov, tgt, (W, H)) in V.items():
    if which and k not in which:
        continue
    cam = R.look(az, el, d, tgt)
    im = R.render(P, N, UV, F, tex, cam, tgt, W=W, H=H, fov=fov)
    R.label(im, k)
    ims.append(im)
sheet = Image.new("RGB", (1000, sum(i.height for i in ims)))
y = 0
for im in ims:
    sheet.paste(im, (0, y)); y += im.height
sheet.save(out)
print("saved", out, sheet.size)
