# TER-9/A MOD triple ejector rack (faceted high-speed nose) - model notes (Dec 22 2026)

Original model for ALM, built because Brikan sent the TER-9/A to the modelling thread ("send the TER-9A to the modeling thread").
ALM uses the base-game `usn_ter` mesh for the bare TER today. **Not yet seen in the game**: checked with ALM's `objcheck` and a software renderer only.
**Version modelled: TER-9/A MOD** (faceted high-speed nose, blunt faceted tail, wedge covers at the sway braces). Brikan asked for both versions (Dec 22 05:17 UTC: "both"); the rounded-nose rack is `ter9a`, in models/ter-9a/. Same scripts, built with `TER_MOD=1`.

## Files (`game-ready/assets/alm_racks/`)
`ter9a_mod.obj`, `.mtl`, `_mat.ini`, `_diff.png`, `_spec.png`, `_nrm.png` (same folder and material form as the other ALM racks).

## Mesh
- One object `ter9a_mod`, one material, 1,844 triangles, 2,898 vertices, `f v/vt/vn`, 7 decimals. No LOD children.
- Game units (1 unit = 67.2 m). Axes x right, y up, z forward (nose +z).
- **Pivot = top of the suspension lugs, midway between them** (same rule as the other ALM racks). The nose tip is at z = +856 mm, the tail at z = -846 mm.
- Size 1702 x 533 x 407 mm (length x width x height). Data sheet: 67 x 15 x 16 in = 1702 x 381 x 406 mm. Length and height match. The width here includes the extended sway braces of the shoulder units; across the shoulder unit bodies it is 318 mm (wind-tunnel report: 307 to 330 mm).
- objcheck: faces  1844  vn-agree 100.0%  closed  37 (vol<0   0, flat  0)  zero-vn   0 OK.
- Parts: faceted nose fairing (520 mm: flat top, two upper side panels, two lower panels, keel ahead of the centreline unit, raked stem), hexagonal strongback, lug rail with two lugs 762 mm (30 in) apart (the front lug stands through the nose fairing top), blunt tapered tail, wedge covers at the sway braces, three identical ejector units (centreline and two shoulders at 45 deg), each with two hooks 356 mm (14 in) apart, a piston foot, two bowed sway braces with four screw pads, and a cartridge breech.

## Stations (store hung with its own pivot at mid-lug on its axis, nose forward)
Lock point = middle of the two hooks on the unit face. The store axis lies further out along the same direction by the store's radius plus its lug height; the column below uses a Mk 82 (168.5 mm) as in the earlier racks.

| station | lock point mm (right, up, fwd) | Mk 82 axis m | Mk 82 axis game units | rotation |
|---|---|---|---|---|
| 1 centre | (0, -333, 0) | (0.000, -0.501, 0.000) | 0.00000, -0.00746, 0.00000 | 0,0,0 |
| 2 left | (-131, -171, 0) | (-0.250, -0.290, 0.000) | -0.00372, -0.00431, 0.00000 | 0,0,-45 |
| 3 right | (131, -171, 0) | (0.250, -0.290, 0.000) | 0.00372, -0.00431, 0.00000 | 0,0,45 |

Firing order: centre, left, right. Rotation sign follows the earlier racks (left = -45, right = +45); check against `usn_ter` when the container is written.

## Textures (2048 x 2048, 1.0 px per mm, ALM rack conventions)
diff = sRGB(albedo x (1 - metal) x (0.55 + 0.45 AO)); spec RGB = F0, alpha = gloss; nrm = OpenGL tangent space (+Y). Every patch keeps T x B = -N_out. Gloss light grey paint, fasteners, hook slots, panel lines, chipped edges, `TER-9/A` and `CAUTION` markings (markings are generic, not copied from a real rack). The three ejector units share one set of atlas patches.

## Hooking it up (nothing in ALM2 or the mod was changed)
Copy `game-ready/assets/alm_racks/` into the payload next to the other racks and add the container the same way as `mer5e` / `bru33`, with the three stations above. Suggested Mass: 48 kg (105 lb).

## Known limits and estimates
- Positions along the rack (nose cone length, lug rail, sway braces at 597 and 1113 mm, station centre 856 mm) are scaled from the USAF Weapons File side drawing. Cross-section sizes are estimates checked against photos.
- Cables, safety pins and streamers are not modelled. The nose facets are laid out from two maker photos and the Weapons File three-quarter drawing (research images 02, 07, 08); no dimensioned drawing of the MOD nose was found, so its facet positions are estimates. The tail is an estimate too (the photos show a plain beam end). Stations, lugs and ejector units are identical to `ter9a`.
- Research and pictures: research/models-to-make/families/F01/ter-9a/ in the project files.
