# Scripts, v2 (python 3, numpy, Pillow, scipy)
`python3 build.py OUTDIR` rebuilds everything: mesh (ofab_model.py), textures (ofab_tex.py), checks, renders (ofab_render.py), game-ready copy, layout.json, comparison picture.
`python3 write_docs.py OUTDIR` rewrites FORMAT_NOTES.md / REFERENCES.md from final_stats.json.
`python3 preview.py PREFIX OUT.png view,view` renders extra textured views (PREFIX = textures_lp/seapower/ofab_250_270); `geom_preview.py` does the same with grey placeholder textures (shape check before painting).
Needs ALM's objcheck.py (ALM2/alm2/objcheck.py; set env OBJCHECK, default: objcheck.py next to build.py) and optionally the base wp_fab-250 mesh .npz (env BASE_NPZ) for the size comparison.
Font for the stencils: DejaVu Sans Bold (matplotlib ships it; path set at the top of ofab_tex.py).
All dimensions are in ofab_model.py (mm, s = distance behind the nose apex; fins, rings, lugs, profiles are plain tables at the top).
Measurements and sources: research/models-to-make/ofab-250-270/RESEARCH.md. The v1 scripts (1024 atlas, old lugs, fuze-like nose boss and tail cup) are in ../scripts/ of the folder above.
