J-11 / J-11A inner-wing pylon (Su-27SK type: two transition blocks + BD3-USK-A-type beam holder) for W1S5 / W1S6
ALM model source - preview only, not in the payload. References: review/pylon_j11b/REFERENCES.md section 6.

alm_pyl_j11_w.blend                 finalized game mesh + LOD1 / LOD2 + material (textures packed)
alm_pyl_j11_w_high_low_work.blend   HIGH (bake source, part materials) + low-poly game mesh before finalize
alm_pyl_j11_w.glb                   glTF of LOD0 (PBR)
obj/                                     game OBJ (game units, x right / y up / z fwd, origin = wing contact above the
                                         lock, objects alm_pyl_j11_w, _lod1, _lod2) + _mat.ini + diff / spec / nrm 2048
textures/pbr/                            2048 BaseColor, ORM, Normal, AO, Metallic, Roughness
combo/                                   alm_rk_j11_pyl_mbd3: the pylon + ALM MBD3-U6-68 in one mesh (combined
                                         container), same layout (blend, work blend, glb, obj/, textures/pbr/, data/)
data/                                    layout.json (lock, brace, store numbers), wing_contour.json (j-11.obj wing
                                         underside at the station), bake / palette / final stats;
                                         combo/data/layout.json holds the MBD3 lock attachments
scripts/                                 build_pylon.py (geometry), decals.py (original Russian-style stencils), rackcfg.py
                                         (common/finalize.py config), combo_* (combined mesh config / decals),
                                         common/ (shared v2 helpers: combine_mbd3.py, v2wing.py on-wing renders,
                                         v2scene.py game store loader, v2sheets.py review sheets, ...)
MESH_INFO.txt                            triangles, origin, container_place and attachment numbers

Pipeline (cloud container /home/claude/models, shared scripts in common/):
  python3 scripts/build_pylon.py -> common/bake_transfer.py bake_low.json -> common/compose.py ->
  common/finalize.py scripts all;  combined: common/combine_mbd3.py <pylon dir> ... mbd3 -> bake -> compose -> finalize
The on-wing renders read the PLAAF pack's j-11.obj (= j-11a.obj) and the base game's FAB-250 / FAB-500 meshes (ALM mesh cache);
none of them are included.
