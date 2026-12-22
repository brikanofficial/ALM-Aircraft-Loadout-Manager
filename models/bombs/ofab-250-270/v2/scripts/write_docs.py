import json, sys
out = sys.argv[1]
st = json.load(open(f"{out}/final_stats.json"))
bp = st["triangles_by_part"]
notes = f"""# OFAB-250-270 (ОФАБ-250-270) - model notes, v2 (Dec 20 2026)

Original model for the ALM store `alm_ofab-250-270` (Bombs sheet, tab OFAB-250; its ALM config row has `mesh = new`).
**v2 replaces v1** (v1 stays in the folder above, untouched). Brikan's request on v1: "more detail, fix the lugs, do not include fuses" with the
ArtStation OFAB-250-270 by Ivan Tyurin as the picture reference. Built procedurally (numpy, no Blender); the scripts are in `scripts/`.
**Not yet seen in the game**: checked with ALM's `objcheck` and a software renderer only.

## What changed from v1
- **Lugs**: round-bar arches across the bomb (the two legs side by side in x, so from the side they look like a narrow stem, as in the brochure photo), bar diameter 14 mm flaring to about 24 mm at the base, legs 33 mm apart at the top and 42 mm at the base, top of the arch 213 mm from the axis (51 mm proud). Each leg stands on its own chamfered pad (40 x 46 mm at the base, 24 x 30 mm on top, about 6 mm proud). Three lugs as before: two on top 250 mm apart (z = +/-125), one opposite (z = 0).
- **No fuzes**: no nose boss or dome stub, no tail cup or plug, no arming wires. The nose ends in a plain flat pad (r 44 mm, 5 mm proud, painted as a screw plug) and the tail cone ends in a flat disc.
- **More detail**: stepped nose face (inner plateau, steel ridge ring, outer plateau with a weld bead, rolled lip), weld beads at the nose seam (s = 212) and at the cylinder/cone joint (s = 905), weld seams along the eight fin roots on the cone, eight fins with stamped ribs (raised on the + face, recessed on the - face), fins flush at the aft plane and tied by two **faceted 16-gon rings** (outer r 168, inner r 118.5, both 80 mm wide, vertices on the fin planes) = the cellular box stabilizer of the reference, 2048 x 2048 textures (v1: 1024) with weld ripple, panel grooves, wear, rust bloom and the white `20.92 / 15` lot stencil.
- Triangles {st['triangles']:,} (v1: 2,030; the base wp_fab-250 has 336, the ALM racks about 4,000).

## Files (copy `game-ready/weapons/alm_bombs/` as is)
`ofab_250_270.obj`, `.mtl`, `_mat.ini`, `_diff.png`, `_spec.png`, `_nrm.png` (same names as v1, so v2 can overwrite v1 in the payload).

## Mesh
- One object `ofab_250_270`, one material, {st['triangles']:,} triangles, {st['vertices']:,} vertices, `f v/vt/vn`, 7 decimals, vt and vn 1:1 with v. No LOD children (the shipped rack OBJs have none either).
- Game units: 1 unit = 67.2 m, so 1 mm = 0.00001488 unit (checked on the base wp_fab-250: diameter 0.269 m = 0.004004 unit). Axes x right, y up, z forward (nose +z).
- **Pivot = store axis at the suspension point (mid-lug)** (unchanged from v1). Nose apex z = +531 mm (0.007902 unit), fin aft edge z = -925 mm. For comparison the base wp_fab-250 spans z -1126..+790 mm (`renders/ofab_250_270_vs_wp_fab-250.png`).
- Size: length {st['length_mm']:.0f} mm, body diameter 325 mm, fin span {st['fin_span_mm']:.0f} mm (bbox {st['bbox_mm']['size'][0]:.0f} x {st['bbox_mm']['size'][1]:.0f} x {st['bbox_mm']['size'][2]:.0f} mm incl. lugs).
- Parts (triangles): nose face {bp['nose_face']}, body {bp['body']}, tail cone {bp['cone']}, tail disc {bp['tail_end']}, 4 big fins {bp['fin_big']}, 4 small fins {bp['fin_small']}, 8 fin ribs {bp['fin_rib']}, outer ring {bp['ring_outer']}, inner ring {bp['ring_inner']}, 3 lug arches {bp['lug_arch']}, 6 lug pads {bp['lug_pad']}.
- Silhouette from s = 68 mm back to the cone and the fin outlines are unchanged from v1 (measured on the Yugoimport brochure photo, 2.54 mm/px). The nose face is now flat and stepped as on the ArtStation model; the brochure photo shows a dark cap there, kept as the dark inner plateau.
- Winding: ALM `objcheck` -> {st['objcheck'].split('OK')[1].strip() if 'OK' in st['objcheck'] else st['objcheck']} (0 objects not OK).

## Textures (2048 x 2048, ALM rack conventions)
- diff = sRGB(albedo x (1 - metal) x (0.55 + 0.45 AO)); spec RGB = F0 (0.04 paint, albedo on bare steel), spec alpha = gloss; nrm = OpenGL tangent space (+Y), n*0.5+0.5.
- One atlas (`layout.json`): body strip 1280 x 1500 px (1.254 px/mm), nose and tail discs, separate islands for the + and - faces of the fins, two ring strips, lug bar, lug pads, dark steel and painted edges. Every island keeps T x B = -N_out like the body, so no mirrored tangent space.
- Paint: blue-grey enamel (sampled from the Yugoimport photo), worn edges, two **blue rings** near the nose (HE-fragmentation marking, MVD Russia marking table 1), black stencils `ОФАБ-250-270` and `ТНТ` on both sides, white `20.92 / 15`. **Marking choice**: the ArtStation model has one wide blue band instead of two rings; swapping is a texture-only change in the body strip (`ofab_tex.py`, section 1a).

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
- Lug and pad sizes, the inner ring (r 118.5, 80 mm wide, flush aft) and the small fins running out to the aft plane are taken from the ArtStation pictures (viewed only, measured on the wireframe views), not from hardware drawings. The fin outlines, rings' outer size and lug spacing are from the brochure and the data sheet.
- The stamped fin ribs on the - face and all weld relief are normal-map only.
- LOD1/LOD2 were not made; LOD0 is {st['triangles']:,} triangles. A lighter mesh (about 2,000 triangles: 16 segments, no rib geometry) can be made from the same script if frame rate needs it.
- Stencils are Cyrillic (Soviet / Russian / Syrian service); the Yugoimport export bomb carries Latin `OFAB-250-270` and `TNT`.
"""
open(f"{out}/FORMAT_NOTES.md", "w").write(notes)

refs = """# References used for the OFAB-250-270 model (Dec 20 2026, v2)
Full research table with all figures and sources: `research/models-to-make/ofab-250-270/RESEARCH.md` (project files), copies of the pictures in its `refs/`.

| what | source | used for |
|---|---|---|
| length 1,456 mm, diameter 325, fin span 410, mass 268 kg, CG 545 mm, lugs 250 mm, fuzes | Yugoimport data sheet https://www.yugoimport.com/sites/default/files/documents/2022-10/OFAB%20250-270.pdf ; arconconsult.net; globalsecurity.org; airwar.ru; pl.wikipedia | all dimensions |
| silhouette, lip / cone profile, big and small fins, outer ring, paint colour | Yugoimport brochure photo (new production, grey), measured at 2.54 mm/px | profile table in `layout.json`, silhouette check (within 2 px) |
| two rings (inner + outer), fins "+" and "x", black museum paint | Wikimedia Commons File:Ofab-250-70.jpg (viewed only, nothing copied) | tail layout |
| eight fins, two rings | Libya ammunition identification guide pp. 31-32; CAT-UXO; CIT | tail layout |
| grey enamel, two blue rings = HE-fragmentation, stencil rules | MVD Russia 2023 textbook "Маркировка и укупорка авиабомб", table 1 (lib.sibli.ru/elib/0082904.pdf) | paint and markings |
| lug design (round-bar arch on two chamfered pads), stepped nose face, weld beads, stamped fin ribs, faceted double ring, white lot stencil | ArtStation "OFAB-250-270" by Ivan Tyurin (https://www.artstation.com/artwork/zO4EkQ), images 1, 2, 4-9 incl. wireframes | v2 detail level and lug shape; viewed only, nothing copied; its fuzes and arming wires are not modeled |
| Soviet lug system (main bugel at the centre of gravity, extra one 250 mm behind, neck and heel pad) | armedman.ru (WWII FAB article, same family) | lug arrangement |
| mesh / material / texture conventions, 1 unit = 67.2 m, objcheck winding rule | ALM2 `FORMAT.md`, `alm2/objcheck.py`, `models/racks/bru33.zip` (FORMAT_NOTES.md, compose.py), base wp_fab-250 mesh | file format |

The ArtStation images are third-party work, used for viewing while modeling only; they are not part of the delivered package.
"""
open(f"{out}/REFERENCES.md", "w").write(refs)
