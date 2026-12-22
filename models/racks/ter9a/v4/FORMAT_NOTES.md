# TER-9/A triple ejector rack - model notes, v4 high detail (Dec 22 2026)

Original model for ALM. **v4** answers Brikan's question on v3 ("why such a low model quality?") and the choice made on the card that followed: "High detail, about 15k triangles".
**Not yet seen in the game.** Checked with ALM's `objcheck` and a software preview renderer, and compared with the real photo and drawing (`renders/ter9a_vs_real.png`).

## What changed from v3
- 17,898 triangles (v3: 4,388). This is above the "about 15k" on the card; the extra went into round studs, pads and lug bails.
- Every visible part has its real shape instead of a box or a tube: bevelled unit bodies with cover plates and screws, forged lug bails on bolted feet, flat curved sway brace straps on a clevis with threaded studs, jam nuts and swivel pads, hooks in their windows, release levers, ejector feet, breeches with retainer ring and connector, firing leads into plugs on the tail, hollow rubber buffers on the tail joint.
- 4096 x 4096 textures at 2 px per mm (v3: 2048 at 1 px per mm). Clean gloss white paint without streaks; beam and tail light grey as on the photographed rack; raised screw heads, panel seams, hook slots, nameplates and black CAUTION placards. Small print on the placards is unreadable bars on purpose (the real wording could not be read from the photos, so none was invented).
- Nose band under the ridge is deeper; the sway brace pads sit where they touch a Mk 82 on the hooks.
- Stations did not move (same table as v2 and v3).

## Files (`game-ready/assets/alm_racks/`)
`ter9a.obj`, `.mtl`, `_mat.ini`, `_diff.png`, `_spec.png`, `_nrm.png`.

## Mesh
- One object `ter9a`, one material, 17,898 triangles, 20,416 vertices, `f v/vt/vn`, 7 decimals. No LOD children.
- Game units (1 unit = 67.2 m). Axes x right, y up, z forward (nose +z).
- **Pivot = top of the suspension lugs, midway between them.** Nose tip at z = +856 mm, tail at z = -846 mm.
- Size 1702 x 512 x 519 mm (length x width x height) **with lugs and extended sway braces**. Data sheet 1702 x 381 x 406 mm is without them.
- objcheck: faces 17898  vn-agree 100.0%  closed  32 (vol<0   0, flat  0)  zero-vn   0 OK, 0 objects not OK.

## Stations (store hung with its own pivot at mid-lug on its axis, nose forward)
Lock point = middle of the two hooks (14 in apart) on the unit's hook face. The store axis lies further out along the same direction by the store's radius plus its lug height; the Mk 82 column uses 168.5 mm.

| station | lock point mm (right, up, fwd) | Mk 82 axis m | Mk 82 axis game units | rotation |
|---|---|---|---|---|
| 1 centre | (0, -445, 0) | (0.000, -0.614, 0.000) | 0.00000, -0.00913, 0.00000 | 0,0,0 |
| 2 left | (-132, -184, 0) | (-0.251, -0.303, 0.000) | -0.00374, -0.00451, 0.00000 | 0,0,-45 |
| 3 right | (132, -184, 0) | (0.251, -0.303, 0.000) | 0.00374, -0.00451, 0.00000 | 0,0,45 |

Firing order: centre, left, right. Rotation sign follows the earlier racks (left = -45, right = +45); check against `usn_ter` when the container is written.

## Textures (4096 x 4096, 2 px per mm, ALM rack conventions)
diff = sRGB(albedo x (1 - metal) x (0.55 + 0.45 AO)); spec RGB = F0, alpha = gloss; nrm = OpenGL tangent space (+Y). Every patch keeps T x B = -N_out. If 4096 is too heavy in game, the three PNGs can be halved to 2048 without touching the mesh.

## Hooking it up (nothing in ALM2 or the mod was changed)
Copy `game-ready/assets/alm_racks/` into the payload next to the other racks and add the container the same way as `mer5e` / `bru33`, with the three stations above. Suggested Mass: 42 kg (93 lb).

## Sources and honest limits
- Layout along and down the rack is scaled from the USAF Weapons File side drawing (research image 01); shapes, colours and hardware are read from the JASDF close-up photo (research image 13).
- There is no top or front view of the nose cover, so its width at each station is an estimate. The sway brace pad spread (208 mm) is an estimate.
- The preview pictures use this thread's own renderer; the game's lighting will look different.
- Not modelled: ground safety pins and streamers, the hook linkages inside the units, the wiring between units.
- Research and pictures: research/models-to-make/families/F01/ter-9a/ in the project files.
