# TASK_353 - side split rollout, one-sided part rules, new aircraft (rescan)

User (2026-12-05 04:19): "Go ahead" with (3) rolling the per-side split out and (4) adding the 23 new aircraft.
TASK_352 (racks) was STOPPED by the user; its work in progress is parked in _mod_dev/ALM2/_wip_352_stopped and the
source was restored to the 3.4.10 state. Do not resume, use or touch TASK_352 work. Plugin 3.4.10 is installed.

Read FORMAT.md, PROGRESS.md, plugin/TASK_344b.md, plugin/TASK_350.md and plugin/REPORT_350.md (side split:
`parts[].split.by = "side"`, PalletSplit.cs `Islands.MatchSides`, checks per half). Build the plugin only into your
own folder ($HOME/alm353/...), never ~/alm2build or plugin/dist; do not install into the game. rm is not permitted in
the mounted folders (move to _mod_dev/ALM2/_to_delete/). Each device_bash call: fresh shell, <= 180 s; run the full
generator build in chunks (REPORT_350 mentions ~/alm350/scripts/build_chunk.py). Never copy other mods' code/assets.

## A. Side split for every clean wing-spanning part
The lead classified the 882 candidate parts of build/report/wing_spanning_candidates.json by mesh islands:
build/report/span_classes.json ({aircraft: {part: {tris, L, R, C, placed}}}). 762 parts on 229 aircraft have left and
right islands only (C = 0, not placed / parented): split them by side exactly as usmc_av-8b+ (each half owned by the
part's shown_when stations of its own wing), automatically in the generator, not by a hand list. Validate per part:
every store is carried by its own half, nothing touches the other half, stock presets unchanged (the plugin splits
only custom loadouts that differ from their stock base), the contacts / geometry checks per half. Mesh readable or
a donor as in TASK_344b; where neither, leave the part whole and list it. Report counts by part kind (pylon, rack,
rail / launcher, adapter, other) and readable / donor / not splittable. The 5 placed parts with both halves and the
56 parts without geometry: list only.

## B. One-sided parts with wrong-wing rules
59 candidate parts are already one-sided meshes (L xor R, incl. 41 placed ones), but their shown_when also names
stations of the other wing (example: usn_fa-18c(n) BRU_55_Left is shown by Right 3, so a right-wing BRU-55 load
shows an empty left rack). Drop the other wing's entries unless the geometry shows that station's store hangs on
the part. List every change.

## C. New aircraft
A fresh scan finds 23 aircraft from two newly enabled mods (Hawker Hunter pack, Euromod-Hellenic Navy) that have no
sheets. Run the full scan and build their sheets with the normal pipeline (mirror completion, parts, contacts,
counts, layout, icons), validate, and list them (aircraft, layer, stations, anything odd). Check that the rescan
leaves the other sheets unchanged apart from A and B.

## Output
Regenerated sheets in build/stations (manifest), FORMAT.md / PROGRESS.md updated, generator and plugin tests
passing (plugin tests against the new sheets too, ALM2_STATIONS), REPORT_353.md with the lists above and anything
the user should check in game.
