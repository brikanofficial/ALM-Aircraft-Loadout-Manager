# TER-9/A triple ejector rack - model notes, v5, rebuilt from zero (Dec 22 2026)

## This is the OPTIMIZED version (Brikan, Dec 22 09:58 UTC: "B+C" on the card = "Cut further, near 8,000" and "Also halve textures to 2048")
Same rack, same outline, same pivot and stations as the full v5 mesh, at half the triangles and with 2048 x 2048 textures (1 px per mm; painted at 4096 and halved, colour averaged in linear light, normal map renormalised; same UVs). Built with `TER_LITE=2 TER_TEX=2048`.
Cut on top of the lighter mesh (`v5-lighter\`): sway brace pads are 8-sided with a simpler profile, arm ends and studs coarser; brace pad blocks have a simpler section and a 12-sided dish; hook frames, hanger plates, clips and tie blocks have no edge bevel; breech collars have no groove; the three small bolt heads on each unit plate are gone; unit plate corners have one rounding step; firing leads are 5-sided.
Also left out, as in the lighter mesh: the four empty lug seats on the rail top (against the pylon, never seen), so the lines below about seat plugs do not apply here.
Untouched: nose, tail cone, spine, adapters, belly fairing, every painted detail.
Close up, the round pads show flat sides and small print is softer. The full mesh is in `v5\`, the lighter one in `v5-lighter\`.

Original model for ALM. **v5** answers Brikan's message on v4: "could you start from scratch, you keep using the old V1 model as a base."
Nothing from v1 to v4 was reused for the shape: the structure was read again from every photo and drawing (see `STRUCTURE_NOTES.md`) and the model code was written new (`scripts/ter9a_model.py`, `ter9a_tex.py`).
**Not yet seen in the game.** Checked with ALM's `objcheck` and a software preview renderer, and compared with five real photos and the side drawing (`renders/ter9a_vs_real.png`).

## What was wrong in v1 to v4 and is different now
All four earlier versions shared one cross-section, and that cross-section was wrong.
- Spine (strongback): was 224 mm wide, now 188 mm, a slim six-sided beam (end-on photo 19, section sketch 04).
- Shoulder units: were boxes tucked in at 132 mm from the centre line. Now flat-sided plates 130 mm high and 64 mm thick, centred 120 mm out and 69 mm down, so their outer faces span 381 mm, the data sheet width of 15 in.
- Ejector units: no invented cover plates or levers. Each is a plain plate with two open cast hook frames hanging about 30 mm below its lower edge, 14 in apart, a round ejector foot between them, an attach block at each end and a heavy curved sway brace at each end with stud, jam nut and pad at both tips.
- Nose: was a rounded dome 280 mm wide. Now a shell about 364 mm wide with flat 45 degree roof panels in line with the shoulder unit plates, a sharp edge along each side, an undercut band below it and a narrow keel (front photos 09 and 31, close-up 13, side drawing 01).
- Tail: six-sided section turning into a round flat end.
- Suspension lugs: **not modelled** (Brikan, Dec 22 09:20 UTC, card: "Remove the lugs entirely"). On an aircraft the lugs sit inside the pylon and cannot be seen. The rail keeps its four lug seats (14 in and 30 in, from drawing 01) as low plugs. Two lug styles stay in the code for a rack shown off the aircraft: `TER_LUG=small` (plain loops 14 in apart, photo 23 / 33) and `TER_LUG=bell` (bell lugs 30 in apart, MOD photos 07 and 08); with either, the origin moves to the lug top and the stations drop by the lug height (38 or 70 mm).
- Pylon brace pads (Brikan, Dec 22 09:29 UTC: "You are also missing the stabilizer brace pads that a pylon's stabilizer bar would sit against"): each of the four shoulder unit attach blocks is now a cast block with a dished pad on its upper face, where the pylon's sway brace foot bears, and one large bolt at its lower end (photo 13). The pad face leans 20 degrees up from the unit side plate, so it faces about 25 degrees off vertical; pad centres are at s 598 and 1114 on both sides.
- Fasteners (Brikan: "i see you added a bunch of rivets that don't exist"): all the painted rows of rivets and screws are gone from the unit plates, spine, nose cover, belly fairing and tail. What is left is what photo 13 shows: scattered holes, the hook pivots, three bolts on each unit plate, two bolts on each hook casting, the access door screws and two screws at the rear corners of each nose roof panel.
- Tail cone (Brikan: "can you remove plaques on the tail cone?"): no plaques, plain white. The black data plate on the access door of the spine is gone too (Brikan, 09:39 UTC: "remove the black data plate covering the access door"); the door is a plain white panel with its outline and four corner screws.
- Colour: the whole rack is gloss white (photos 23, 29, 30). The grey beam and tail of v4 were wrong.
- **The stations changed** (table below): the shoulders moved outward, and all three are measured from the rail top now, not from a lug top. Anything written for an earlier table must be updated.

## Files (`game-ready/assets/alm_racks/`)
`ter9a.obj`, `.mtl`, `_mat.ini`, `_diff.png`, `_spec.png`, `_nrm.png`.

## Mesh
- One object `ter9a`, one material, 8,395 triangles, 10,192 vertices, `f v/vt/vn`, 7 decimals. No LOD children.
- Game units (1 unit = 67.2 m). Axes x right, y up, z forward (nose +z).
- **Pivot = top of the adapter rail on the centre line** (the face that sits against the pylon), midway between the two 14 in lug seats. Nose tip at z = +856 mm, tail at z = -846 mm. The seat plugs stand 7 mm above this plane.
- Size 1703 x 545 x 451 mm (length x width x height) **with extended sway braces, without lugs**. Data sheet 1702 x 381 x 406 mm is without braces.
- objcheck: faces  8395  vn-agree 100.0%  closed  29 (vol<0   0, flat  0)  zero-vn   0 OK, 0 objects not OK.

## Stations (store hung with its own pivot at mid-lug on its axis, nose forward)
Lock point = middle of the two hooks (14 in apart), 3 mm outside the unit's lower face. The store axis lies further out along the same direction by the store's radius plus its lug height; the Mk 82 column uses 168.5 mm.

| station | lock point mm (right, up, fwd) | Mk 82 axis m | Mk 82 axis game units | rotation |
|---|---|---|---|---|
| 1 centre | (0, -387, 0) | (0.000, -0.555, 0.000) | 0.00000, -0.00827, 0.00000 | 0,0,0 |
| 2 left | (-168, -136, 0) | (-0.287, -0.255, 0.000) | -0.00427, -0.00380, 0.00000 | 0,0,-45 |
| 3 right | (168, -136, 0) | (0.287, -0.255, 0.000) | 0.00427, -0.00380, 0.00000 | 0,0,45 |

Earlier tables, do not use: v2 to v4 (shoulders at x = 132) and the three earlier v5 packages of Dec 22 (centre at -445, -457 and -425; they measured from a lug top).
Firing order: centre, left, right. Rotation sign follows the earlier racks (left = -45, right = +45); check against `usn_ter` when the container is written.

## Textures (2048 x 2048, 1 px per mm, ALM rack conventions)
diff = sRGB(albedo x (1 - metal) x (0.55 + 0.45 AO)); spec RGB = F0, alpha = gloss; nrm = OpenGL tangent space (+Y). Every patch keeps T x B = -N_out. The only markings left are the small black CAUTION placards, the two numbered dots on the spine and the small labels on the unit plates; their small print is unreadable bars on purpose (the real wording could not be read, so none was invented). If 4096 is too heavy in game, the three PNGs can be halved to 2048 without touching the mesh.

## Hooking it up (nothing in ALM2 or the mod was changed)
Copy `game-ready/assets/alm_racks/` into the payload next to the other racks and add the container the same way as `mer5e` / `bru33`, with the three stations above. Suggested Mass: 42 kg (93 lb).

## Sources and honest limits
- Lengths and heights are scaled from the USAF Weapons File side drawing (research image 01). The cross-section comes from the end-on photo (19), the section sketch (04) and the 15 in data sheet width. Hardware shapes come from photos 13, 23, 28, 30 and the high-resolution MOD photos 07 and 08 (same ejector units).
- There is no dimensioned top or front view. Nose width along its length, the sway brace spread (pads 82 mm either side of the station axis) and the hook frame size are estimates read from photos.
- The preview pictures use this thread's own renderer; the game's lighting will look different.
- Not modelled: ground safety pins and streamers, the linkages inside the units, the wiring between units, the adapter hardware of a particular pylon.
- Research and pictures: research/models-to-make/families/F01/ter-9a/ in the project files (images 27 to 33 are the seven photos Brikan sent on Dec 22).
