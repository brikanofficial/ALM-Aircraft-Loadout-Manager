# TER-9/A triple ejector rack - model notes, v3 (Dec 22 2026)

Original model for ALM. Brikan sent the TER-9/A to the modelling thread and asked for both versions ("both").
**v3**: Brikan on v2: "I know you can see that it doesn’t use a circular aero cover." The round nose and tail cones of v2 were wrong. v3 replaces them with the real shapes read from photo 13 and drawing 01 (nose: s 0-547 incl. the collar plate; tail: s 1413-1702), lowers the beam top behind the rails to the drawing (26 mm under the rail seat), lays the shoulder breeches on the upper flat and runs the firing leads into plugs on the tail. Stations did not move.

**v2**: v1 was rejected by Brikan ("they both look fake and not like the real rack") and this is a rebuild from the photos; what changed is in models/ter-9a/REBUILD_NOTES.md.
**Not yet seen in the game**: checked with ALM's `objcheck` and a software renderer, and compared with the photos (`renders/ter9a_vs_real.png`).
**TER-9/A**: nose cover with a flat top, a sharp ridge along each side, a band tucked under the ridge and a belly tub below (not a round cone); six-sided tail turned down to a round blunt end; gloss white paint. The other version is `ter9a_mod`; same scripts (`TER_MOD=1` builds the MOD).

## Files (`game-ready/assets/alm_racks/`)
`ter9a.obj`, `.mtl`, `_mat.ini`, `_diff.png`, `_spec.png`, `_nrm.png`.

## Mesh
- One object `ter9a`, one material, 4,388 triangles, 5,283 vertices, `f v/vt/vn`, 7 decimals. No LOD children.
- Game units (1 unit = 67.2 m). Axes x right, y up, z forward (nose +z).
- **Pivot = top of the suspension lugs, midway between them.** Nose tip at z = +856 mm, tail at z = -846 mm.
- Size 1702 x 529 x 508 mm (length x width x height) **with lugs and extended sway braces**. Data sheet 1702 x 381 x 406 mm: that height is rail top to brace feet (here 450 mm with the brace pads screwed out; the lugs add 58 mm above the rail), and that width is without the extended sway braces (here 320 mm across the shoulder units).
- objcheck: faces  4388  vn-agree 100.0%  closed  53 (vol<0   0, flat  0)  zero-vn   0 OK.

## Stations (store hung with its own pivot at mid-lug on its axis, nose forward)
Lock point = middle of the two hooks (14 in apart) on the unit's hook face. The store axis lies further out along the same direction by the store's radius plus its lug height; the Mk 82 column uses 168.5 mm as in the earlier racks.
**These differ from v1**: the centreline unit hangs 112 mm lower (measured on the USAF Weapons File side drawing).

| station | lock point mm (right, up, fwd) | Mk 82 axis m | Mk 82 axis game units | rotation |
|---|---|---|---|---|
| 1 centre | (0, -445, 0) | (0.000, -0.614, 0.000) | 0.00000, -0.00913, 0.00000 | 0,0,0 |
| 2 left | (-132, -184, 0) | (-0.251, -0.303, 0.000) | -0.00374, -0.00451, 0.00000 | 0,0,-45 |
| 3 right | (132, -184, 0) | (0.251, -0.303, 0.000) | 0.00374, -0.00451, 0.00000 | 0,0,45 |

Firing order: centre, left, right. Rotation sign follows the earlier racks (left = -45, right = +45); check against `usn_ter` when the container is written.

## Textures (2048 x 2048, 1.0 px per mm, ALM rack conventions)
diff = sRGB(albedo x (1 - metal) x (0.55 + 0.45 AO)); spec RGB = F0, alpha = gloss; nrm = OpenGL tangent space (+Y). Every patch keeps T x B = -N_out. Fasteners, hook slots, access door, nameplates, black CAUTION placards, small stencils, chipped edges. Lugs, sway braces, pads, breeches and cables use flat colour tiles.

## Hooking it up (nothing in ALM2 or the mod was changed)
Copy `game-ready/assets/alm_racks/` into the payload next to the other racks and add the container the same way as `mer5e` / `bru33`, with the three stations above. Suggested Mass: 42 kg (93 lb).

## Sources and estimates
- Layout along and down the rack is scaled from the USAF Weapons File side drawing (research image 01): nose cone 406 mm, rails, lugs 30 in apart, sway braces at 598 and 1114 mm, strongback depth 208 mm, centreline unit 262 to 368 mm below the strongback top, tail from 1413 mm.
- Shoulder units: 45 deg, hook faces 187 mm from the point where their axes meet (320 mm across the bodies, wind-tunnel report 307 to 330 mm).
- Nose and tail cone sections, the saddle and the centre front fairing: shaped from the drawing and photo 13; cross-section sizes are estimates.
- Not modelled: ground safety pins and streamers, most cables, the hook linkages inside the units.
- Research and pictures: research/models-to-make/families/F01/ter-9a/ in the project files.
