J-11 / J-11A inner-wing pylon (W1S5 / W1S6): Su-27SK fixed transition beam + BD3-USK-A-type beam holder
ALM 3.7.3 final mesh set (replaces v2 (models/pylons/j11_j11a/): one 0.70 m beam instead of two 0.24 m blocks, holder lower, Chinese stencils, steel hooks (REFERENCES.md 7.2-7.4)).
References: review/pylon_j11b/REFERENCES.md sections 1-7 (section 7 = v3 checks). Renders: review/pylon_final_373/.

obj/alm_pyl_j11_w.obj                 GAME MESH: objects alm_pyl_j11_w, alm_pyl_j11_w_lod1, alm_pyl_j11_w_lod2 (game units, x right / y up / z fwd,
                                        origin = wing contact directly above the lock = pivot; one mesh for both wings)
obj/alm_pyl_j11_w_mat.ini             Marmoset/Bumped Specular IBL; texture paths use the draft prefix assets/alm_racks/
obj/alm_pyl_j11_w_diff/_spec/_nrm.png 2048 game textures (spec: F0 color + gloss in alpha; nrm: OpenGL +Y)
combo/obj/alm_rk_j11_pyl_mbd3.*           the pylon + ALM MBD3-U6-68 in one mesh (combined container), same conventions
textures/pbr/, combo/textures/pbr/      2048 BaseColor, ORM, Normal, AO, Metallic, Roughness
data/, combo/data/                      layout.json (lock, braces, store / attachment numbers), bake, palette, final stats
source/                                 finalized .blend (textures packed), HIGH + LOW work .blend, .glb, and all scripts
                                        (scripts/lib = v3 geometry / stencils, scripts/common = shared pipeline)
MESH_INFO.txt                           triangles, container_place, attachments (single FAB-250 / FAB-500, MBD3 locks 1, 4, 6), mass

Pipeline (cloud container /home/claude/models): source/scripts/build_pylon.py -> common/bake_transfer.py bake_low.json ->
common/compose.py -> common/finalize.py scripts all; combined: common/combine_mbd3.py <pylon dir> ... cn_mer6 -> bake ->
compose -> finalize. Airframe j-11.obj = j-11a.obj (PLAAF Aircraft Pack) and the base-game FAB-250 / FAB-500 meshes were read for fit and previews only and are
not included. All geometry, textures and stencils original; nothing copied from other mods.
