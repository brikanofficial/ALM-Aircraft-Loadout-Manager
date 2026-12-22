J-11B family inner-wing pylon (W1S5 / W1S6) - ALM model source (preview only, not in the payload)

alm_pyl_j11b_w.blend                 finalized game mesh + LOD1/LOD2 + material (textures packed)
alm_pyl_j11b_w_high_low_work.blend   HIGH (bake source, part materials) + low-poly game mesh before finalize
alm_pyl_j11b_w.glb                   glTF of LOD0 (PBR)
obj/                                 game OBJ (game units, x right / y up / z fwd, origin = top attach point,
                                     objects alm_pyl_j11b_w, _lod1, _lod2) + _mat.ini (Marmoset/Bumped Specular IBL)
                                     + diff / spec / nrm 2048 PNG
textures/pbr/                        2048 BaseColor, ORM, Normal, AO, Metallic, Roughness
data/                                layout.json (lock / store / brace numbers), wing_contour.json (J-11B wing
                                     underside along the chord at the station, measured on the game mesh),
                                     bake / palette / final stats
scripts/                             build_pylon.py (geometry), decals.py (stencils / height details), rackcfg.py
                                     (common/finalize.py config), render_wing.py + scene.py (on-wing previews; they
                                     read the PLAAF pack's J-11B.obj, which is not included), slice.py / airframe.py
MESH_INFO.txt                        triangles, origin, container_place and attachment numbers

Pipeline (cloud container /home/claude/models, shared scripts in common/):
  python3 scripts/build_pylon.py -> common/bake_transfer.py bake_low.json -> common/compose.py textures_lp/raw
  textures_lp 777 alm_pyl_j11b_w palette.json -> common/finalize.py scripts all -> common/contact_sheet.py scripts
