OFAB-250-270 model (store alm_ofab-250-270), Dec 20 2026

v2 (folder v2\) replaces v1 (the files in this folder, left untouched).
The file names are the same, so v2 can overwrite v1 in the payload.

USE:   v2\game-ready\weapons\alm_bombs\   (6 files)  ->  ALM2\payload\weapons\alm_bombs\
       The same six files are in v2\ofab-250-270-v2-game-ready.zip. Checksums: v2\MD5SUMS.txt
READ:  v2\FORMAT_NOTES.md   what changed, the [Models] block for the store file, checks, limits
       v2\REFERENCES.md     sources
LOOK:  v2\renders\ofab_250_270_contact_sheet.png first
BUILD: v2\scripts\   python3 build.py OUTDIR, then python3 write_docs.py OUTDIR (numpy, Pillow, scipy, matplotlib)

The full bundle (zip with export\, textures_lp\ and every render, 27.3 MB, md5 c0f494f882d29dd465283748229a77a5)
is only in the project files, models/ofab-250-270/v2/ofab-250-270-v2.zip. It is over the size limit of the file copy used here.

v2 changes (Brikan: "more detail, fix the lugs, do not include fuses"):
 - lugs are round-bar arches across the bomb, each leg on a chamfered pad
 - no fuzes: no nose boss, no tail cup or plug, no arming wires
 - more detail: stepped nose face, weld beads, ribbed fins, double faceted tail ring, 2048 textures, 4,316 triangles (v1: 2,030)

Not yet seen in the game (checked with ALM objcheck and a software renderer only).
Nothing in ALM2\payload, the builder or the sheets was changed.
