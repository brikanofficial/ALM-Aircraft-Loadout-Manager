# BRU-42/A improved triple ejector rack (ITER) - model notes, v2, full detail (Dec 22 2026)

Original model for ALM, asked for by Brikan on Dec 22 2026 ("model the BRU-42/A"). Built from zero at **full detail first**
(Brikan: "do not build straight to optimized."). An optimized version is a separate pass, made only after this one is approved.
**Not yet seen in the game.** Checked with ALM's `objcheck` and a software preview renderer, and compared with the real photos and
manual drawings from the same angles (`renders/bru42a_vs_real.png`).

## What changed from v1 (Brikan, Dec 22: "Missing top rail that contacts the pylon, this what the lugs would mount to if we modeled
## the lugs as well." and "Nose and tail profile/detailed shape not correct.")
- **Top rail added**: a channel of two upright walls (12 mm thick, 36 mm apart, 40 mm tall, ends sloped) along the top centre line
  from just behind the nose skirt front to the tail joint, with the four lug bolt holes at the 14 in and 30 in lug positions.
  Its top is the face against the pylon. Traced from the USS Essex photo (research image 21) and the neck in drawing 02.
- **Pylon brace pads rebuilt** as four box blocks beside the rail on the shoulder units, plus two small pads on the tail shell top
  (photo 21, photo 17, drawing 01 items 10 and 6). The v1 flat slabs on brackets are gone.
- **Nose reshaped** after photo 21 and photos 16, 18, 20: 80 mm longer, nearly straight taper to a blunt tip set high, flat top with a
  sharp edge on each side right to the tip, belly sweeping up; skirt window moved aft to sit right ahead of the shoulder unit.
- **Tail reshaped** after photos 21, 17 and 19: 80 mm shorter, rounder body, top line straight, belly sweeping up over the whole
  length to a smaller rounded-rectangle end with a thick rolled rim.
- Ejector units, sway braces, stations and overall length are unchanged.

## What it is built from
- Length 1697 mm (66.813 in, data). Hooks 14 in apart.
- Cross-section from the Navy manual figure 10-25 (research image 02): six-sided adapter, half widths 44 mm at the top face, 87.5 mm
  at 81 mm below, 56.5 mm at the bottom face 177 mm below. Shoulder units lean 45 degrees and stand 22 mm above the adapter top.
  The centre unit hangs 222 mm below the adapter top on two pairs of hanger plates.
- Ejector unit from figures 10-26 and 10-28 (images 03, 04) scaled by the hook spacing, and from the AV-8B close-up (photo 13):
  housing 647 x 123 x 40 mm, side plates cut back between the two windowed hook castings, ejector foot, two gun retaining pins with
  knurled heads, bare lever just aft of the front hook, aluminium nameplate, one small black label, breech tube along the top with the
  cartridge chamber and cap behind the housing, a curved sway brace at each end with stud, jam nut and swivel pad at both tips.
- Nose cone: long taper to a blunt tip set high, flat top with a sharp edge each side, then a six-sided skirt with a rounded window
  in each upper face right ahead of the shoulder unit (photo 21, drawing 01 item 3, photos 16, 18).
- Tail cone: short rounded shell, top straight, belly rising to a rounded-rectangle end with a rolled rim and a flat plate set back
  inside it (photos 17, 21).
- Top rail: twin-wall channel along the top centre line; its top face is what touches the pylon (photo 21, drawing 02).
- Pylon brace pads: four box blocks beside the rail on the shoulder units and two small pads on the tail shell, where the pylon's
  sway brace feet bear (photo 21, photo 17, drawing 01 items 10 and 6).
- Braided firing leads from the tail cone to the three breech caps (photos 15, 17).
- Colour: worn light grey overall, bare steel studs, nuts, levers and pins.

## Rules followed (Brikan's decisions on the TER-9/A)
- **No lugs**: on the aircraft they sit inside the pylon. The rail they bolt to is modelled, with the bolt holes.
- **No invented rivets, fasteners or plates.** Bolt heads are only where photo 13 or the manual drawings show them. The only markings
  are the aluminium nameplate and the small black EJECTOR ASSEMBLY label on each unit, both visible in photo 13; their print is
  unreadable bars on purpose.
- Pylon brace pads are modelled.

## Files (`game-ready/assets/alm_racks/`)
`bru42a.obj`, `.mtl`, `_mat.ini`, `_diff.png`, `_spec.png`, `_nrm.png`.

## Mesh
- One object `bru42a`, one material, 18,942 triangles, 23,226 vertices, `f v/vt/vn`, 7 decimals. No LOD children.
- Game units (1 unit = 67.2 m). Axes x right, y up, z forward (nose +z).
- **Pivot = top of the pylon rail on the centre line, midway between the hooks.** This plane is 40 mm above the top face of the
  adapter (the same plane as the v1 pivot), so the stations below did not move; nothing of the rack is above the pivot plane.
  Nose tip at z = +928 mm, tail at z = -769 mm.
- Size 1697 x 530 x 444 mm (length x width x height) with the sway braces set for a 273 mm store, without lugs.
- objcheck: faces 18942  vn-agree 100.0%  closed  90 (vol<0   0, flat  0)  zero-vn   0 OK, 0 objects not OK.

## Stations (store hung with its own pivot at mid-lug on its axis, nose forward)
Lock point = middle of the two hooks, on the lug seat. The store axis lies further out along the same direction by the store's radius
plus its lug height; the Mk 82 column uses 168.5 mm.

| station | lock point mm (right, up, fwd) | Mk 82 axis m | Mk 82 axis game units | rotation |
|---|---|---|---|---|
| 1 centre | (0, -374, 0) | (0.000, -0.542, 0.000) | 0.00000, -0.00807, 0.00000 | 0,0,0 |
| 2 left | (-147, -111, 0) | (-0.266, -0.230, 0.000) | -0.00396, -0.00343, 0.00000 | 0,0,-45 |
| 3 right | (147, -111, 0) | (0.266, -0.230, 0.000) | 0.00396, -0.00343, 0.00000 | 0,0,45 |

Firing order: centre, left, right. Rotation sign follows the earlier racks (left = -45, right = +45); check against `usn_ter` when the
container is written.

## Textures (4096 x 4096, 2 px per mm, ALM rack conventions)
diff = sRGB(albedo x (1 - metal) x (0.55 + 0.45 AO)); spec RGB = F0, alpha = gloss; nrm = OpenGL tangent space (+Y). Every patch keeps
T x B = -N_out.

## Hooking it up (nothing in ALM2 or the mod was changed)
Copy `game-ready/assets/alm_racks/` into the payload next to the other racks and add the container the same way as `mer5e` / `bru33`,
with the three stations above. Suggested Mass: 51 kg (sources give 99 to 124 lb empty; 112 lb taken as the middle).

## Sources and honest limits
- No dimensioned drawing of the BRU-42/A was found. Width and height come from scaling the manual's schematic figures (hook spacing
  14 in, unit height) and agree with the 12 to 13 in width and 14 to 15.5 in height of this class of rack. Treat them as good to about 10 percent.
- The only photo of a whole BRU-42/A (image 21, USS Essex 2010) is a small watermarked preview taken from above. It gives the shapes
  and proportions of the rail, nose and tail; lengths read from it are only good to about 60 mm. The nose is 80 mm longer and the tail
  80 mm shorter than in v1 on that basis, with the units and the overall length unchanged.
- The rail's wall thickness, gap and height (12, 36 and 40 mm) are scaled from image 21 and the neck in drawing 02.
- Photos 13 and 14 probably show a BRU-70/A (digital ITER); they were used only for the ejector unit hardware the two racks share.
- Photos 18 to 20 show the sister rack BRU-41/A (IMER); they were used only for hardware the two racks share (ejector units, nose shape).
- The pivot is the top of the rail, 40 mm above the adapter top; the builder can move it if the rack sits wrong on a pylon.
- The preview pictures use this thread's own renderer; the game's lighting will look different.
- Not modelled: lugs and their fittings on the rail, ground safety pins and streamers, pin lanyards, the linkages inside the units, the wiring harness.
- Research and pictures: research/models-to-make/families/F01/bru-42a-ter/ in the project files (images 14 to 21 added Dec 22 2026).
