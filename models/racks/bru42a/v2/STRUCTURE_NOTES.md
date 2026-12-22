# BRU-42/A (ITER) structure notes, Dec 22 2026 (modelling thread)
Checkpoint written before building v1. Sources: research/models-to-make/families/F01/bru-42a-ter/ (images 01-20, RESEARCH.md).

## Rules for this model (Brikan)
- Full detail first (about 15k triangles, 4096 textures). No optimized build until Brikan approves the full one.
- No lugs, no invented rivets/fasteners/plates, pylon brace pads required, real photos outrank drawings, no scale models.

## Measured sizes (mm)
- Length 1697 (66.813 in, data). Hooks 14 in apart: 670.6 and 1026.2 mm behind the nose tip (estimate from RESEARCH.md).
- Cross-section, drawing 02 (Fig 10-25) scaled by the unit height (1.04 px/mm; checks: 12.2 in across the shoulder bodies, 15.0 in high):
  adapter = six-sided, half widths 44 at the top face, 87.5 at 81 below, 56.5 at the bottom face 177 below.
  shoulder units lean 45 deg, the inner side plate starts at the top corner of the adapter; the top outer corner stands 22 above the adapter top.
  centre unit top is 222 below the adapter top, hung on hanger plates about 30 either side.
- Ejector unit, drawing 04 (Fig 10-28) scaled by the hook spacing (1.87 px/mm): housing 647 long, 123 high, about 40 thick;
  front end 200 ahead of the front hook, aft end 96 behind the aft hook; sway braces 120 ahead of the front hook and 70 behind the aft hook;
  breech tube (32 dia) on the top from the piston aft, chamber and cap end 160 behind the housing; store skin 144 below the housing top.
- Photo 13 (right = forward, checked against drawing 03): bare L lever just aft of the front hook, aluminium nameplate, small black
  EJECTOR ASSEMBLY label, two knurled gun retaining pins either side of the piston (piston about 923 behind the nose), windowed hook
  castings at both hooks, sway brace stud about 18 dia with jam nut and swivel pad, bracket with a flat top lip above the unit where the
  pylon brace foot bears (pylon brace pad), nose cone skirt with a rounded window.
- Nose cone: smooth rounded bullet (photos 16, 18), then a six-sided skirt with a window in each upper face (drawing 01 item 3, photo 13).
- Tail cone: rounded shell tapering to a rounded-rectangle end with a rolled rim and a recessed flat plate (photo 17); braided firing
  leads from the tail cone to the three breech caps (photos 15, 17).
- Colour: light grey overall, worn; bare steel studs, nuts, levers; aluminium nameplate.

## Build files
- scratch /tmp/bru42/build/ (bru42a_model.py, bru42a_tex.py, build_bru.py + kit.py, paintlib.py, render.py, objcheck.py from the TER-9/A v5 kit)
- copies go to /mnt/project-files/models/bru-42a/v1/scripts/

## v2 additions (Dec 22 2026, after Brikan's review of v1)
Stations along the rack are in mm behind the v1 nose tip (s = 0); the v2 nose tip is at s = -80 and the tail end at s = 1617.
- Top rail: two upright walls, each 12 thick, inner faces 36 apart, top 40 above the adapter top face, from s 330 to 1290, ends sloped
  26 mm; lug bolt holes in each wall at the 14 in and 30 in lug positions (two per lug, 42 apart). Source: image 21, neck in drawing 02.
- Pylon brace pad blocks: 54 x 122 x 38 mm boxes centred 73 mm either side of the centre line at s 541.5 and 1063; tail pads 44 x 60 x 26 mm
  at s 1425, 46 mm either side. Source: image 21, photo 17, drawing 01 items 10 and 6.
- Nose: tip at s -80, skirt joint at s 300, skirt to s 468; flat top with a sharp edge each side to the tip; window s 384 to 466.
- Tail: joint at s 1262, belly rises from s 1300, end is a rounded rectangle 96 x 74 mm with a rolled rim, centre 47 mm below the adapter top.
- Lengths from image 21 are only good to about 60 mm.
