# OFAB-250-270 - model notes, v3 (Dec 20 2026, wider lug pads 17:12 UTC)

**v3 replaces v2.** Brikan's requests: fuzes without safety wires and pins; round tail rings; length 1,446 mm without fuze + 68 = 1,514 mm; welds on the fin assembly; lug pads per his photos of Basalt mock-ups (one pad per leg, none between the legs, one large weld around each pad from its top to the skin), then "extend the pads out from the center a little bit. and make a little wider length wise of the bomb."
Not yet seen in the game (ALM objcheck and a software renderer only).

## What changed from v2
- **Lug pads**: one pad under each leg (27 x 34 mm top, 6 mm proud, shifted 4 mm outward so it reaches further away from the lug centre), nothing between the legs. The whole outer edge of each pad is one large convex weld (8.5 mm wide) from the pad top down to the skin. The arch is unchanged.
- **Fuzes**, nose and tail, AVU-ETM / AVU-ET look: diameter 60 mm, 68 mm exposed. Left out: safety wires, pins and pull rings, the red side cap, bracket, rope, lanyards.
- **Round tail rings**: 48 segments. Outer r 168, inner r 118.5, 80 mm wide.
- **Weld beads as geometry** on the fin assembly: 56 beads (fin roots on the cone, every fin at the inner ring, big fins through the outer ring, small fin tips at the outer ring).
- **Length**: body 1,446 mm + 68 mm nose fuze = 1,514 mm. Nose fuze tip z = +599 mm, fin aft edge z = -915 mm, pivot unchanged at mid-lug.
- Triangles 8,256 (v2 4,316), vertices 7,566, bbox 410 x 427 x 1514 mm. objcheck OK (faces  8256  vn-agree 100.0%  closed  62 (vol<0   0, flat  0)  zero-vn   0).
- File names are the same as v1 and v2.

Everything below is the v2 text and still applies where v3 did not change it (triangle counts, lengths, lug pads, "no fuzes" and "faceted rings" lines are superseded by the list above).

---
# OFAB-250-270 (ОФАБ-250-270) - model notes, v2 (Dec 20 2026)

Original model for the ALM store `alm_ofab-250-270` (Bombs sheet, tab OFAB-250; its ALM config row has `mesh = new`).
**v2 replaces v1** (v1 stays in the folder above, untouched). Brikan's request on v1: "more detail, fix the lugs, do not include fuses" with the
ArtStation OFAB-250-270 by Ivan Tyurin as the picture reference. Built procedurally (numpy, no Blender); the scripts are in `scripts/`.
**Not yet seen in the game**: checked with ALM's `objcheck` and a software renderer only.

## What changed from v1
- **Lugs**: round-bar arches across the bomb (the two legs side by side in x, so from the side they look like a narrow stem, as in the brochure photo), bar diameter 14 mm flaring to about 24 mm at the base, legs 33 mm apart at the top and 42 mm at the base, top of the arch 213 mm from the axis (51 mm proud). Each leg stands on its own chamfered pad (40 x 46 mm at the base, 24 x 30 mm on top, about 6 mm proud). Three lugs as before: two on top 250 mm apart (z = +/-125), one opposite (z = 0).
- **No fuzes**: no nose boss or dome stub, no tail cup or plug, no arming wires. The nose ends in a plain flat pad (r 44 mm, 5 mm proud, painted as a screw plug) and the tail cone ends in a flat disc.
- **More detail**: stepped nose face (inner plateau, steel ridge ring, outer plateau with a weld bead, rolled lip), weld beads at the nose seam (s = 212) and at the cylinder/cone joint (s = 905), weld seams along the eight fin roots on the cone, eight fins with stamped ribs (raised on the + face, recessed on the - face), fins flush at the aft plane and tied by two **faceted 16-gon rings** (outer r 168, inner r 118.5, both 80 mm wide, vertices on the fin planes) = the cellular box stabilizer of the reference, 2048 x 2048 textures (v1: 1024) with weld ripple, panel grooves, wear, rust bloom and the white `20.92 / 15` lot stencil.
- Triangles 8,256 (v1: 2,030; the base wp_fab-250 has 336, the ALM racks about 4,000).

## Files (copy `game-ready/weapons/alm_bombs/` as is)
`ofab_250_270.obj`, `.mtl`, `_mat.ini`, `_diff.png`, `_spec.png`, `_nrm.png` (same names as v1, so v2 can overwrite v1 in the payload).

## Mesh
- One object `ofab_250_270`, one material, 8,256 triangles, 7,566 vertices, `f v/vt/vn`, 7 decimals, vt and vn 1:1 with v. No LOD children (the shipped rack OBJs have none either).
- Game units: 1 unit = 67.2 m, so 1 mm = 0.00001488 unit (checked on the base wp_fab-250: diameter 0.269 m = 0.004004 unit). Axes x right, y up, z forward (nose +z).
- **Pivot = store axis at the suspension point (mid-lug)** (unchanged from v1). Nose apex z = +531 mm (0.007902 unit), fin aft edge z = -925 mm. For comparison the base wp_fab-250 spans z -1126..+790 mm (`renders/ofab_250_270_vs_wp_fab-250.png`).
- Size: length 1514 mm, body diameter 325 mm, fin span 410 mm (bbox 410 x 427 x 1514 mm incl. lugs).
- Parts (triangles): nose face 832, body 1280, tail cone 320, tail disc 64, 4 big fins 88, 4 small fins 88, 8 fin ribs 432, outer ring 384, inner ring 384, 3 lug arches 960, 6 lug pads 96.
- Silhouette from s = 68 mm back to the cone and the fin outlines are unchanged from v1 (measured on the Yugoimport brochure photo, 2.54 mm/px). The nose face is now flat and stepped as on the ArtStation model; the brochure photo shows a dark cap there, kept as the dark inner plateau.
- Winding: ALM `objcheck` -> faces  8256  vn-agree 100.0%  closed  62 (vol<0   0, flat  0)  zero-vn   0 (0 objects not OK).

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
- LOD1/LOD2 were not made; LOD0 is 8,256 triangles. A lighter mesh (about 2,000 triangles: 16 segments, no rib geometry) can be made from the same script if frame rate needs it.
- Stencils are Cyrillic (Soviet / Russian / Syrian service); the Yugoimport export bomb carries Latin `OFAB-250-270` and `TNT`.
