# OFAB-250-270 (ОФАБ-250-270) - model notes (Dec 20 2026)

Original model for the ALM store `alm_ofab-250-270` (Bombs sheet, tab OFAB-250; its ALM config row has `mesh = new`).
Built procedurally (numpy, no Blender) from the data sheet dimensions and two photos; the scripts are in `scripts/`.
**Not yet seen in the game**: checked with ALM's `objcheck` and a software renderer only.

## Files (copy `game-ready/weapons/alm_bombs/` as is)
`ofab_250_270.obj`, `.mtl`, `_mat.ini`, `_diff.png`, `_spec.png`, `_nrm.png` (names use underscores like `bru33`).

## Mesh
- One object `ofab_250_270`, one material, 2,030 triangles, 1,765 vertices, `f v/vt/vn`, 7 decimals, vt and vn 1:1 with v. No LOD children (the shipped rack OBJs have none either).
- Game units: 1 unit = 67.2 m, so 1 mm = 0.00001488 unit (checked on the base wp_fab-250: diameter 0.269 m = 0.004004 unit). Axes x right, y up, z forward (nose +z).
- **Pivot = store axis at the suspension point (mid-lug)**: top lugs at z = +/-125 mm, single bottom lug at z = 0. Nose apex z = +531 mm (0.007902 unit), fin aft edge z = -925 mm. For comparison the base wp_fab-250 spans z -1126..+790 mm (`renders/ofab_250_270_vs_wp_fab-250.png`).
- Size: length 1456 mm, body diameter 325 mm, fin span 410 mm (bbox 410 x 415 x 1456 mm incl. lugs).
- Parts (triangles): nose dome 408, body 624, tail cone 48, tail cup 264, 4 big fins 88, 4 small fins 88, outer ring 192, inner ring 192, 3 lugs 126.
- Shape (silhouette measured on the Yugoimport brochure photo, 2.54 mm/px, matches within about 2 px = 5 mm on the cylinder, cone and fins): flat nose face with rolled lip, crease and second band (s = 40..215 mm behind the apex), cylinder r 162.5 to s = 905, boat-tail cone 17.9 deg half angle to s = 1196, rounded cup; 4 big fins in a "+" (aligned with the lugs, r up to 205), 4 small fins in an "x", outer ring (diameter 336, 70 mm wide) and inner ring; lugs: two on top 250 mm apart (14 in), one opposite.
- Winding: `python3 -m alm2.objcheck` -> OK, faces 2030, vn agree 100 %, 3 closed shells, none inverted, no zero-length normals.

## Textures (1024 x 1024, ALM rack conventions)
- diff = sRGB(albedo x (1 - metal) x (0.55 + 0.45 AO)); spec RGB = F0 (0.04 paint, albedo on bare steel), spec alpha = gloss; nrm = OpenGL tangent space (+Y), n*0.5+0.5.
- One atlas (`layout.json`): body strip 640 x 725 px (0.627 px/mm), nose dome and tail cup discs, separate islands for + and - faces of the fins, ring strips, dark steel (lugs) and painted edges. Every island keeps T x B = -N_out like the body, so no mirrored tangent space.
- Paint: blue-grey enamel (sampled from the Yugoimport photo), worn edges, weld seams in the normal map, two **blue rings** near the nose (HE-fragmentation marking, MVD Russia marking table 1), black stencils `ОФАБ-250-270` (cap 26 mm) and `ТНТ` on both sides, dark nose plug. Stencils run around the body: upright when the bomb stands nose up.

## Hooking it up (nothing in ALM2 / the mod was changed)
1. Copy `game-ready/weapons/alm_bombs/` to `ALM2/payload/weapons/alm_bombs/`.
2. The store file needs this block (the builder writes it from the mesh table; `[Measured]` is baked by the game, leave it out):
```
[Models]
ResourcesFolder=weapons/alm_bombs/
ResourcesRoot=ofab_250_270.obj
ResourcesMesh=ofab_250_270
ResourcesMaterialFolder=weapons/alm_bombs/
ResourcesMaterial=ofab_250_270_mat.ini
```
3. The Bombs sheet row `alm_ofab-250-270` still says `mesh = new` / "no model": change it once the builder uses this mesh.
4. Flag: that row has Mass 227 kg; the real OFAB-250-270 is 266-268 kg (268 in the Yugoimport sheet, filler 92-94 kg TNT).

## Known limits
- Fine details not visible in the references are plausible, not measured: lug shape, small fins and inner ring (seen only in a museum photo), fuze boss.
- LOD1/LOD2 were not made; LOD0 is 2,030 triangles (base wp_fab-250 has 336, ALM racks about 4,000).
- Stencils are Cyrillic (Soviet / Russian / Syrian service); the Yugoimport export bomb carries Latin `OFAB-250-270` and `TNT`.
