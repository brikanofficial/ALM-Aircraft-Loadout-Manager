#!/usr/bin/env python3
"""textured preview: python3 preview.py PREFIX OUT.png [view,view,...]"""
import sys
import numpy as np
from PIL import Image
import ofab_model as M
import ofab_render as R

pref = sys.argv[1]
outp = sys.argv[2]
which = sys.argv[3].split(",") if len(sys.argv) > 3 else None
P, N, UV, F, part = M.build()
tex = R.Tex(pref + "_diff.png", pref + "_spec.png", pref + "_nrm.png")
c = (0, 0, -197)
V = {
    "side": (90, 0, 6000, 8.0, c, (1000, 340)),
    "side2": (-90, 0, 6000, 8.0, c, (1000, 340)),
    "34front": (38, 20, 6000, 8.0, c, (1000, 420)),
    "34rear": (148, 20, 6000, 8.0, c, (1000, 420)),
    "nose": (50, 12, 3000, 4.0, (0, 0, 380), (1000, 520)),
    "nose2": (20, 35, 2200, 4.0, (0, 0, 500), (1000, 520)),
    "tail": (150, 18, 3000, 5.0, (0, 0, -820), (1000, 520)),
    "tail_on": (180, 0, 6000, 5.0, c, (1000, 520)),
    "lug_34": (35, 22, 1200, 4.0, (0, 190, 125), (1000, 520)),
    "lug_front": (0, 6, 1200, 4.0, (0, 190, 125), (1000, 520)),
    "lug_bottom": (35, -22, 1200, 4.0, (0, -190, 0), (1000, 520)),
    "from_above": (0, 89, 6000, 8.0, c, (1000, 340)),
    "conefins": (60, 20, 3000, 5.0, (0, 0, -560), (1000, 520)),
    "finM": (-65, 12, 2200, 6.0, (0, 165, -690), (1000, 520)),
    "finP": (65, 12, 2200, 6.0, (0, 165, -690), (1000, 520)),
    "ringcross": (150, 35, 1800, 6.0, (0, 168, -870), (1000, 520)),
    "nose_side": (90, 5, 1800, 6.0, (0, 0, 480), (1000, 520)),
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
sheet.save(outp)
print("saved", outp, sheet.size)
