# TASK_350 - F/A-18 station setup and AV-8B+ station check (sheets + split parts)

Owner: sheet generator (alm2 Python) and plugin PalletSplit.cs. Do NOT touch LoadoutView.cs, Editor.cs, Picking.cs,
CloseUp.cs (TASK_351 works there at the same time). Do not install anything into the game folder and do not write
to plugin/dist: the lead integrates. Read FORMAT.md, DESIGN.md, PROGRESS.md, plugin/TASK_344b.md (split parts) and
plugin/TASK_349.md (contacts) first. Game data and Workshop folders are read-only. rm is not permitted: move
unwanted files into _mod_dev/ALM2/_to_delete/. Never copy code or assets from other mods.

Paths (device VM): game = $HOME/mnt/common--Sea Power, Workshop = $HOME/mnt/1286220/<id>, installed sheets =
Sea Power_Data/StreamingAssets/Aircraft Loadout Manager/stations (revision 10, 433 sheets). .NET 8: ~/.dotnet/dotnet,
decompiler: DOTNET_ROLL_FORWARD=Major ~/.dotnet/tools/ilspycmd. Build the plugin into your OWN output folder
(e.g. -p:BaseIntermediateOutputPath=$HOME/alm350/obj/ -p:OutputPath=$HOME/alm350/bin/), never ~/alm2build.

## A. F/A-18D (user screenshot: row reads L4 L3 L2 L1 C R1 R2 R4 R6 with R3 / R5 under R4)
Facts found: usn_fa-18d (Workshop 3737267013 "US Naval Aviation") defines 19 hardpoint stations, symmetric. Its
composite rack (dual AIM-9 on the outer wing pylon) is Station9 / Station11 (left) and Station10 / Station12
(right); the ini also defines AIM-9_l and AIM-9_r position groups. Only the AirToAir loadout uses it, on the right
only (Station10 / 12 = usn_aim-9m|AIM-9_r), so the generator drops 9 and 11 as unused and the row is lopsided.
Stations 5 / 6 (Wing Inner AAM) are unused on both sides (fine).
1. Add MIRROR COMPLETION to the generator, for every sheet: a game station that no stock loadout uses gets the
   options of its used geometric mirror (same weapon system, x -> -x, |dy| and |dz| <= 0.02 m, game positions read
   correctly) when the mirror station has options. Use the mirrored group label when the ini defines it (AIM-9_r ->
   AIM-9_l, Right -> Left, _R -> _L, R -> L and back); else the same group. Copy year / until / nations /
   variants / family data. Mark each added option (e.g. `mirrored_from`: the source game station "k.j"). Skip
   stores whose kind is a pod, sensor, ECM, camera or targeting pod (often one-sided by design), and skip any
   station whose ini position line does not parse the way the game parses it (see B.1).
2. Parts, conflicts, layout and mirror pairs must follow: the added station gets its pair, its row square and
   side slots like its mirror, the parts that hold its stores (find what carries AIM-9s on 10 / 12 in the model:
   pyl_aa_1, pyl_aa_2_l / _r ... check the geometry; every store must hang on something - the parts check's
   `floating` must not grow), and its blocking rows (geometry / contacts) are computed like any other station.
3. Check the other legacy Hornet sheets for the same pattern (usn_fa-18a, usn_fa-18a+, usn_fa-18c(n), raaf_*,
   rcaf_*, spa_f-18*) and the rest of the 433 sheets: list every sheet mirror completion changes (aircraft,
   stations added, stores) in your report. There is no F/A-18B in the game data as far as the lead knows - confirm
   (search every layer).

## B. AV-8B+ thorough station check (usmc_av-8b+, same model in mm_av-8b_plus)
User's in-game photo of a custom loadout: left wing - outer pylon AIM-9, mid pylon TER with Mk 82 on both
shoulders and a Rockeye at the bottom, inner pylon TER with two bombs; right wing - outer pylon AIM-9, mid pylon a
missile on the Rail2 / LAU-7 rail AND an empty TER with sway braces visible, inner pylon two bombs.
Facts found: the parts Ter (both inner TERs), Ter2 (both outer TERs), Rail (outer rails), Rail2 / Rail_117_1 /
ADU299A (mid pylons) and Rail_117_2 (inner) are each ONE sub-model covering both wings, so loading one wing shows
the rack on the other wing too (the empty right TER in the photo). Station3 "Left Wing Station Mid" has a single
"/" before its comment in the ini, so the game cannot read it; the mod uses Station30 ("N3 won't work") at the
same spot instead - ALM's Left 5 (W1S25 = 25 + 30) is right to use 30.
1. Check every station of both sheets against the ini and the model: positions, members and their merges (e.g.
   W1S13 = Tank 13 + Outer Ter Left 24, W1S5 = five members), mirror pairs, names, row layout, each option's member
   position, which parts each option shows, conflicts (TER shoulders vs neighbouring pylon stores, rails vs TER
   shoulders, tanks vs TER), stock presets reproduced exactly. Fix what is wrong (generator rule or an
   overrides.json entry with a reason) and list every finding, fixed or not.
2. Extend split parts (TASK_344b, F-14 only so far) to these wing-spanning parts: split by island as now, but an
   island is owned by a SIDE: show it while any `shown_when` condition of a station on the island's side holds
   (a TER island shows while any of its TER stations on that wing carries a TER store; the rails likewise). Add the
   station set to the island in the sheet (optional field, format revision stays 10, older plugins ignore it) and
   support it in PalletSplit.cs; F-14 behaviour and tests stay as they are. Mesh readable or donor as in
   TASK_344b; if a mesh cannot be split, say so. The parts check and the contacts check treat an island as present
   only with its own side's condition. List other aircraft with wing-spanning optional parts as candidates; do not
   roll out beyond the two AV-8B+ sheets without the lead.

## Output
- Regenerated sheets in the generator's build output (not installed), manifest, FORMAT.md / PROGRESS.md updated,
  tests (Python and plugin xUnit) passing, plugin builds with PalletSplit.cs changes.
- REPORT_350.md in plugin/: findings per aircraft, what changed, sheets touched (list), anything left for the user.
