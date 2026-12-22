# ALM2 plugin 3.x - progress (newest state first)

Build and test: `./build.sh` (plugin + tests), `./build.sh plugin`, `./build.sh test`. Intermediate files go to `~/alm2build`, the DLL to `dist/AircraftLoadoutManager.dll`. To run the tests over the generated sheets too: `ALM2_STATIONS=<...>/ALM2/build/stations ./build.sh test`.
Nothing is installed into the game. Stray files `src/Core/Stub.cs.del` and `src/Game/Stub2.cs.del` are empty leftovers (deleting is not allowed from the build shell); delete them by hand.

## TASK_354 (bay clash checks in the internal stores window; options of stores the game lacks not offered) - DONE, NOT installed
Base 3.4.11 INSTALLED. No version bump (the lead integrates). Built into ~/alm354/bin (sha256 4b00cfab...2d91, 0 warnings); tests into
~/alm354/tbin. plugin/dist untouched. Changed: Core/BayMatch.cs, Core/Editor.cs, Core/Picking.cs, Core/Rules.cs, Core/CloseUp.cs,
Game/InternalStoresWindow.cs, Game/LoadoutView.cs, Game/Catalog.cs, Game/Entry.cs; tests/BayClashTests.cs (new), tests/Rev7Tests.cs.
- [x] BayMatch.Allocate / FitsMore / NextTotal: optional `clash` (two seats that may not both be loaded) and `prefer` (try these seats
      first); without them the 3.4 matcher is unchanged.
- [x] Editor: BayHasClashes (sheet has relations between bay positions), PicksClash, PlaceClashFn / PreferFn, column levels that would
      block each other cannot take a store, SetBayLines clash-aware + sticky (Targets = loaded positions, moves are no clears),
      LoadBayPreset puts the bay part where stock does, BayAdd (+ with clears, refused when no free position takes it), BayAddDry,
      BayBlockedBy, Notes line for clashing bay picks of an old saved loadout.
- [x] InternalStoresWindow: "+" of the Add list and of a loaded line go through BayAdd ("clears" note), hover preview (red crosshatch on the
      map cells, footer "— clears B3, B10", the row's Bay square via LoadoutView.ShowOutsidePreview), blocked free cells (grey hatch).
- [x] B.2 Rules.Installed (= InstalledStores.Has: Utils.openIniFile, memo per IniHandler.CacheVersion): "not installed" reason in
      Picking.VersionReason / Resolve / Editor.Unavailable; CloseUp.Items and the bay Add list leave such versions / families out.
- [x] tests 206 OK on build/stations, installed sheets, none (8 new; Rev7 CP-140 mix: 4 depth charges instead of 8 - the old mix clashes).

## TASK_353 (side split rollout to every clean wing-spanning part; generator + small plugin robustness) - DONE, NOT installed
Base 3.4.10 INSTALLED (reads split.by "side" already). Only Core/PartSplit.cs, Game/PalletSplit.cs, tests/SideSplitTests.cs changed; no
version bump (the lead integrates).
- [x] SplitRules.Shown: a side-split part whose rule is not pure shown_when / default hidden shows both halves whenever it is visible
      (the generator splits only pure rules; safety net).
- [x] PalletSplit: plan built once per pending aircraft, each split part split once (Done set); parts whose objects are not built yet
      are retried until the 60 s limit.
- [x] tests: A_half_never_hides_a_part_its_rule_shows_without_a_store, Generated_side_split_parts_show_only_on_the_wing_of_the_store
      (every split part of every generated sheet; stock presets stay whole). 198 OK on build/stations and on the installed sheets.
- [x] DLL ~/alm353/bin/AircraftLoadoutManager.dll sha256 e5126478fe19a779c5f875952738bcfccf7a69835044a3ee6b43d938dbbff160 (0 warnings).

## TASK_350 (generator: mirror completion, AV-8B+ side split; plugin: PartSplit / PalletSplit side mode) - DONE, NOT installed
Base 3.4.8 + sheets ae0c00a3 INSTALLED. Do NOT install. Only Core/PartSplit.cs, Game/PalletSplit.cs, tests/SideSplitTests.cs changed by
TASK_350 (TASK_351 edits Editor / Picking / LoadoutView / CloseUp at the same time; no version bump - the lead integrates).
- [x] PartSplit: split.by "side" (halves L / R with their station sets, `halves` key so older plugins ignore it), Islands.Box /
      MatchSides, SplitIsland.Key, SplitRules.Shown per side; F-14 path unchanged.
- [x] PalletSplit: side halves = all islands of one side in one child mesh; logs "the part stays whole" on any mismatch.
- [x] build into ~/alm350/bin (0 warnings), DLL sha256 3825a4e6ccaaaf4c5c7d6d662cb10683f7983f0798119ed0fd3f3e5e2b6ff6fd (includes the
      TASK_351 files as they were at 2026-12-05 ~09:00 UTC); tests 196 OK on build/stations and on the installed sheets.

## TASK_349c (overrides for part contacts; IRIAF F-4E MAU-12_Adapter)
Base 3.4.8 + sheets 50d23c95 INSTALLED. Do NOT install. DLL unchanged.
- [x] contacts.into_sheet: overrides.json kind `part` (part, stations, shown_by, store); new rows unenforced with the reason, check rows
      untouched; entry iriaf_f-4e MAU-12_Adapter vs W1S10-13. Full rebuild: only iriaf_f-4e differs (4 TER blocks gone; GBU-10 rows
      back to the check's zero-gap clearance, still blocking). Tests 106 / 183. Manifest
      ae0c00a3cce4864c756176133f50104d70493cab8d510209e07d7c9b3bcc779b. NOT installed.

## TASK_349b (rack models: F-4E TER vs Sidewinder blocks were wrong; generator only)
Base 3.4.8 + sheets 60457e7f INSTALLED. Do NOT install. DLL unchanged.
- [x] parts.derive: rack_key / option_rack_keys; rack model shown only by its rack's users (+ parents, + stores within TOUCH);
      floating sweep rack_ok. J-16 MER_rack_C kept by the TOUCH exception (stock shows it deliberately).
- [x] build (2 halves) -> counts (9) -> contacts (9) -> build; 9 sheets differ; usaf_f-4e / rok_f4e lose 4 TER blocks each; mirror
      clears R4 GBU-10/GBU-2 -> R5 on usaf_f-4e / rok_f4e / iriaf_f-4d; audit zeros; deterministic.
- [x] tests generator 105 OK (test_rack_model_is_shown_only_by_its_rack), plugin 183 OK; FORMAT 5, changelog, TESTPLAN, REPORT.
      Manifest 50d23c95482188e45fcda8e1d95d3953db9ee20fb086454c1b7b367e23e34d2a. NOT installed.

## 3.4.8 (TASK_349.md: F-4E Maverick clipping check, F-14 merged L2/3 R2/3, Loadout tab aircraft list sync, helicopter selection)
Base: 3.4.7 DLL + forward-mount sheets INSTALLED. Do NOT install.
- [x] A F-4E: stock = ALM positions (group LAU-88_Left/Right verbatim); rounds 2.5 cm apart (no intersection); rails ~9 mm into the
      rounds (mount); the side round cuts the MAU-12_LAU-7 shoulder adapter that the inner shoulder AIM-9 (L3/R3) shows - the check only
      saw the parts of the option's own stock loadout. New alm2/contacts.py (exact tri-tri: rounds vs rounds, stock options vs parts
      shown by the same pylon group) + geo.tri_contacts; build merges (non-stock self contacts not offered, stock note, part conflicts).
      All sheets: 583 enforced part blocks on 49 aircraft (+5 unenforced, stock), 4 generated arrangements removed (spa_f-4c BR-250),
      124 stock_rack_clips notes on 25 aircraft; other-group part contacts (1057 on 152 aircraft) counted only. build checks the
      contacts signature (contacts_stale / contacts_not_computed; bay_subset entries excluded, added by layout after the merge).
- [x] B layout.MERGES (F-14) -> row item `merged` + layout.merged; plugin RowItem.Merged/Name, MergeSet, Editor.Pick empties the other
      members, LoadoutView merged square / close-up (union, vi.St picks, Empty all). MergeTests (2). 180 tests OK.
- [x] C Deck.Editable = DeckList.OnBoard (Numbers > 0: readying / launching / airborne are not counted by the game); empty -> message
- [x] D cause: SyncFromFlightDeck adopted Model.SelectedAircraftType on every refresh; a type the Flight Deck list could not select
      snapped back. FollowSelection: follow only when the Flight Deck selection changes. DeckListTests (2). 182 tests OK, 3.4.8.
- [x] C+ the selected type leaving selects the type after it in the previous list (DeckList.NextAfter), DeckListTests 3
- [x] E generator 104 OK, plugin 183 OK (build/stations; installed sheets: only the 2 F-14 row expectations fail), refcheck 0 missing;
      3.4.8 csproj / Entry / _info.ini, changelog, TESTPLAN, REPORT, FORMAT (4, 7, 8, 2, 13). DLL sha256
      21fba1af497acfb14f3022bd996cfce63f5911e257cfc6d4b3eca7dcc2193083; sheets manifest
      60457e7fc04fbee28b70d98d4d01d2ce2e3e3d3700d032bbbeace92488477e1c (69 sheets differ from installed). NOT installed.

## TASK_348 (forward mounts to the top row; generator layout only) - plan and state
Base 3.4.7 INSTALLED (coordinator: RowGrid own-half rule for mirrored pairs, lower rows may reach past the top row, grid at column 0,
RowGridTests updated, 178 tests) - keep it. Do NOT install. Station ids / names / options / blocking / checksums stay; only layout.row.
- [x] a layout.py group(): FORWARD_SLOT_M 0.5 / X_TIE_M 0.02 - promoted slots inserted among the mains by x (tie: outboard)
- [x] b regenerated (two halves): 10 sheets / 18 stations changed, only layout.row + station row fields; deterministic; manifest
      7c387378859386395176ccb945ffe0cf8ac5e4b40fc42347186ffedad1a0baf7 (old sheets in ~/work34/stations_347)
- [x] c tests: generator 101 OK (new test_forward_mounts..., F-14 expectations), plugin 178 OK (RowGridTests F-14A, Rev7 row);
      FORMAT 13 rule 4, TESTPLAN, REPORT. Plugin unchanged (DLL b3e1d5cc... = installed 3.4.7). NOT installed.

## 3.4.6 (TASK_346.md: station row in two rows, full-size side slots, one outline per multi-station pylon) - plan and state
Base 3.4.5 INSTALLED (= my 3.4.4 + the coordinator's Conflict.DistanceM / Blocks, Picking.Clears / MirrorTests / Editor.Notes,
tests/TouchTests.cs; 174 tests pass) - keep it. Do NOT install. Mock: renderVals() of F18CloseUp.dc.html (placement + outline path).
- [x] a read the 3.4.5 row code (LoadoutView.DrawRow: mains 42x38 at 46 px, slots 20x22; Bay = 2 columns; Buoys under the bay)
- [x] b Core/RowGrid.cs (columns, row-2 spans incl. the pylon column, other pylons' columns never free, largest span first, the
      rest one row down; outline polygon + path). tests/RowGridTests.cs (3): F/A-18E + F-14A as expected, no overlaps, all connected,
      third row: spa_mirage_iii, usn_mh-60r_p2, usn_mh-60s, usn_sh-60b_late; 12 sheets with a side group on / over the centre column
      skipped by the mirror check (J-11 x6, Mirage III, SH-60B Block 1 x2, MH-60R P2, MH-60S, SH-60B late).
- [x] c LoadoutView.DrawRow on RowGrid: full-size squares, DrawPod, Bay / Buoys cells, outlines (Noesis.Path, Geometry.Parse) behind
      the squares, selection outline, row height = rows used, ‹ › full height, sideways scroll
- [x] d tests 177 OK (build + installed sheets), version 3.4.6 (csproj, Entry, _info.ini), changelog, TESTPLAN, REPORT.
      DLL sha256 7fd13ebfa84f71c5e9aa331e7ef72ebb7b2274f4057d69f0ff80dbe4aa3d3433. NOT installed.

## 3.4.4 (TASK_344b.md: store page family label, a button per version, close-up side slots side by side, F-14 pallets per station) - plan and state
Base 3.4.3 (INSTALLED with sheets rev 10). Do NOT install. ("No blocking / parts-splitting yet" was lifted by the user's section 5 and
the coordinator's two follow-ups: F-14 pallets only, no other blocking change.)
- [x] a read LoadoutView close-up code (left column 140 px + WrapPanel of 62 px boxes; page 2 head Tile = PickStore(Latest))
- [x] b family row -> label (darker, no hover, no click, tag = family name, no right-click); every version a button (single-version too)
- [x] c left column: sides in a non-wrapping horizontal panel, fit at 540x340 (scale), widen column
- [x] d Core CloseUp.StorePage / StoreRow / VersionButton (FamilyRow.Latest -> Shown, display only) + 2 tests; version 3.4.4 (_info.ini, changelog, Entry, csproj); TESTPLAN; REPORT. Was: version 3.4.4 (_info.ini, changelog, Plugin version); build; TESTPLAN; REPORT
- [x] e (added by the user, TASK_344b section 5; coordinator 23:43) F-14 Phoenix pallets split per station (F-14 only): runtime
      mesh islands -> W2S1..W2S4, original renderer hidden, game part state / drag unchanged; sheets parts entry + parts_check /
      geometry check per island; tests; mapping per F-14 sheet. No other blocking change.
- [x] f (coordinator 2nd addition) pallets are colliders: a store within the margin of an island blocks EVERY option of that island's
      station (Centre 1 by all four, Centre 2 by the rear two, Left 3 / Right 3 by their forward one); stock stays allowed; report F-14
      blocks before/after. Plan: alm2/split.py (islands by welded connectivity, nearest station), parts facts per island, check.py
      context hides islands of unloaded stations, layout.pallet_blocks before fix_blocking, sheet parts[].split (LOD0/LOD1 bbox
      centres for the runtime match; IRIAF mesh not readable -> donor usn_f-14a, identical geometry), plugin PalletSplit (runtime).
      DONE so far: alm2/split.py, mesh.BaseAssets.mesh_readable, parts facts per island (+split_mesh), parts.derive island
      visibility + report.split, check.py islands hidden unless own station loaded, build._split_into_sheet (parts[].split,
      parts_check.split, add_blocks before layout.apply). check + parts re-run for the 3 F-14s; sheets: Centre 1 blocked by all four,
      Centre 2 by the rear two, L3/R3 by their forward one (all options), stock_dropped 0, rows unchanged. Plugin: Core/PartSplit.cs
      (Islands.Find/Match, SplitRules.Shown), Sheet PartRule.Split, Plan.SplitShown, Game/PalletSplit.cs (createAircraft postfix +
      Runner.Tick), version 3.4.4; builds, 167 tests OK. Still: plugin split tests, generator tests, FORMAT, docs, full test runs.
- [x] g tests: plugin tests/SplitTests.cs (3) + CloseUpTests (2 new); generator tests/test_split.py (4). layout.fix_blocking mirror
      completion now iterates sorted (holder of a mirror clear differed between runs: 10 sheets). Full rebuild: 13 sheets differ from
      the installed ones (3 F-14 + 10 holder-only, same relations), stations_hash unchanged. Audit: 3,898 relations (+32 F-14 part),
      8 geo asym (F/A-18E), 0 row / one-way / stock / shallow. Plugin 170 OK (build + installed sheets), generator 100 OK.
      dist DLL sha256 2a536f757d28d19774413777d2d274c9026b88af236633c8f4fd22f42f2da601. NOT installed.

## TASK_344 (mirror-aware grouping + blocking audit on all 433 sheets; sheets rev 10, plugin stays 3.4.3) - plan and state
3.4.3 INSTALLED by the coordinator (backup _mod_backups/ALM2_3.4.1_before_3.4.3_20261204). Do NOT install. Station ids may change.
Plan: A) build._slots mirror-aware (mirror map of game stations: |x| within 0.12 m, y/z within 0.05 m; grouping on the pair-averaged
|x|; right side copied from the left where every partner fits) + pair detection on the same map; B) re-run check / parts / counts /
strips for the aircraft whose grouping changed (--only); C) layout.group mirror-aware; D) clears: drop clears between picks a stock
loadout carries together; E) audit script ~/work34/audit.py (before/after): mirror asymmetries + cause, data one-way entries, blocks
without overlap, stock presets hit; F) revision 10, tests, rebuild, plugin only if needed.
- [x] A build._slots mirror-aware + mirror_map + pairs (MIRROR_DX 0.12 / DYZ 0.05); FORMAT_REVISION 10. Grouping changed on 12
      (~/work34/ch12.txt), pairs only on 14 more (~/work34/ch26.txt = all 26). rev-9 sheets copied to ~/work34/stations_rev9.
- [x] B pipeline for the 26 done (check / parts / counts / strips --only, no stale notes).
- [x] C layout.group mirror-aware (pair-averaged |x| and size, left + centre first, paired right stations copy the decision).
- [x] D layout.fix_blocking (called first in layout.apply, gpos from build): stock-co-loaded clears dropped / conflicts unenforced,
      mirror completion where both mirror stations are within 2 cm of a mirror image, else listed as geometry kept; sheet field
      `blocking` {stock_dropped, mirror_added, geometry_kept, kept}. tests/test_mirror.py (5).
- [x] E audit ~/work34/audit.py: rev 9 baseline: 3,873 relations, 65 game-level mirror asymmetries (56 same geometry) on 16
      aircraft, 64 row-level asymmetries on 5 aircraft, 0 data one-way, 99 stock-preset hits on 20 aircraft, 0 shallow.
- [x] F full rebuild, audit after, FORMAT rev 10, docs, plugin tests, plugin only if needed (not needed) - see F1..F5
- [x] F1 rebuild on the Dec-3 scan done: audit after = 3,866 relations, 8 game-level asymmetries (F/A-18E aam10 vs aam9, 8 cm),
      0 row asym, 0 one-way, 0 stock hits, 0 shallow; blocking totals stock_dropped 76 / mirror_added 27 / geometry_kept 8.
      Tests: generator 95/96 (golden usn_fa-18a), plugin 160/161 (Generated_cp140_single_level_stores_go_alone).
- [x] F2 FOUND: the game updated TODAY 19:34 UTC to 0.9.3 Build 261204 (changelog.txt, Managed/, 89 files in original/: E-3C new,
      Vulcan AGM-45 twin racks, P-42 RGB sonobuoys, F/A-18A Station5=usn_pod_aww-9|AWW9, 28 ammunition inis). The golden failure is
      this game change, not my code. Plan: rescan, re-run check/parts/counts/strips (resumable, signatures), rebuild, regenerate golden,
      check the plugin against the new Managed DLLs.
- [x] F3 rescan (98 layers, 545 aircraft, +usaf_e-3c [no loadable station -> no sheet], changed: raf_vulcan, usn_fa-18a, wp_p-42,
      rnn_ah-12a + usmc_kc-130t [Workshop updates]; stores +wp_rgb-15/25/55/75, wp_rgb-1 mass). check/parts/counts/strips re-run (--only),
      full build 433 sheets rev 10. Audit unchanged (3,866 / 8 / 0 / 0 / 0 / 0). golden regenerated (only usn_fa-18a: AWW9 group).
      CP-140 late: GBU-16 stations 11-14 are 'Upper ... rear offset (for GBUs)', y -0.605 -> now upper level (correct); test made
      revision-aware. New plugin tests tests/MirrorTests.cs (4): rows mirror pairs, F/A-18E tanks + AIM-120 slots, blocking found
      from both sides, stock presets never blocked (also re-picked through the family list). They fail on rev-9 data (188 hits)
      and pass on rev 10. Generator 96 OK; plugin 165 OK on build/stations and on the installed rev-9 sheets.
- [x] F4 plugin vs game 261204: ~/work34/refcheck (System.Reflection.Metadata): the 3.4.3 DLL's 51 types / 145 member refs all exist
      in the new Seapower-Scripts.dll; ObjectsManager / FlightDeck / FlightDeckPoint / support point identical (7 Harmony targets,
      parameter names incl.); compiles against it (~/clm/refs updated, old in ~/clm/refs_261130). No plugin change -> no 3.4.4.
- [x] F5 docs: FORMAT.md revision 10 (sections 1, 2, 3c, 4, 13), REPORT.md (sheets rev 10 section), TESTPLAN.md. Station-id changes:
      ~/work34/idchg.py (stations_hash changed on 15). F/A-18E 8 relations kept one-sided (geometry 8 cm).
- [ ] (open, for the coordinator) install build/stations (rev 10) only; changelog 3.4.2's 'GBU-16 lower' is outdated.

## 3.4.3 (TASK_343.md: station editor close-up, loadout icons, game names, hover, right-click reference, resizable) - plan and state
Base 3.4.2 (NOT installed by me; do NOT touch StreamingAssets). Mock-ups: cloud /mnt/user-data/outputs/artifacts/f4750ecf/project/
F18CloseUp / F18CloseUpType / F18SideSlots .dc.html (row 502 px: mains 42x38 pitch 46, slots 20x22; close-up left 140 px, boxes 62x72
with 40 px icon; type buttons 104x25 with 18 px icon; family buttons 156x22; version tiles; hover tag follows the mouse).
- [x] s1 icons: dist/ui/loadout_icons (243 PNG, tar --strip-components=1 from _mod_backups/alm1_installed_20261202/installed_alm1.tar)
- [x] s2 decompile: WeaponReportViewModel.ResolveAmmoDisplayName = LocalizationLoader.OpenVirtualLocalizationFile("language_"+lang,
      "ammunition_names","ammunition_names") [AmmunitionNames] ref=Name,Nickname,Type,Description + ApplyNatoWeaponName; the virtual file
      merges every root layout dir incl. mods (language_xx/ammunition_names.ini|json, _ext.ini, folder) - mods DO resolve (e.g. US Naval
      Aviation 3737267013: usn_aim-120c7=AIM-120C7,AMRAAM,AAM; types differ: AAM, Land Strike); tanks often have Name only (no Type).
      Reference: EncyclopedicDataManager.Instance.WeaponMuseumEntries (MuseumWeaponEntry.IniRef), loaded in the game session's load
      actions; WindowHostCommands.OpenWindowCommand.Execute(new ObjectWeaponInformationViewModel(el, entry), el).
- [x] s3 Core: src/Core/CloseUp.cs (GameName.Parse, CloseUp.GroupOf/Rank/Designation/FallbackType/Named/Items/Types/Families/
      Latest/SkipTypes/RefStore/FindEntry, IconPick.For), Editor.DefaultCount + PickStore. tests/CloseUpTests.cs (6): 161 pass.
- [x] s4 Game: LoadoutTab.GameNameOf (game resolver + NATO names), IconExists/Icon (ui/loadout_icons via ResourceLoader), OpenReference;
      LoadoutView: fixed centred row (42x38 / 46 px, slots 20x22) with icons, ids, count plates; close-up panel in the star row (left
      140 px cluster boxes 62x72, header Back / title / Empty / x, ScrollViewer of WrapPanel rows: types page 60 px group labels +
      104x25 tiles; store page 156x22 family + version tiles; Loaded line); hover tag on a Canvas layer + status (SetStatus keeps the
      base text); right-click everywhere -> reference sheet or "No reference sheet for ..."; old dropdown lists removed (pod line kept).
      Pop-up family names from the game. Old 3.4.2 view copy: ~/work34/LoadoutView_342.cs. `./build.sh plugin` 0/0.
- [x] s5a F/A-18E check (report only, no generator change): the 480 gal tank stations 27 (-2.224) / 28 (2.224) are symmetric; the
      mod's AIM-120 stations aam10 (-1.985) / aam9 (1.905) are NOT (8 cm). The generator joins alternatives within 0.25 m sideways into
      one row: on the left the tank joins L2 (aam10, 0.239 m away; nearer in 3D than L3), on the right aam9 is 0.319 m away so the tank
      joins R3. L4's AIM-120 overlaps the TANK (enforced conflict) - so it clears / blocks the tank in L2's row on the left and the same
      tank in R3's row on the right: physically symmetric, the row the tank sits in differs. Nearest-fit grouping tested (no F/A-18E
      change; 7 other aircraft would change) - not adopted.
- [x] s5 version 3.4.3 (Entry, csproj, _info.ini), TESTPLAN 3.4.3, REPORT 3.4.3, changelog. `./build.sh` 0/0, 161 tests (rev 9 + installed).
- [x] DONE 3.4.3: dist sha256 839594c45e3d87ba82de67bbc9e412c0f8b93ca762f8a9885cf07d01ca7b43fe; dist/ui/loadout_icons 243 PNG. NOT installed.

## 3.4.2 (TASK_34 addendum 2: stacked multi-level bays load per column; FORMAT rev 9) - plan and state
3.4.1 is INSTALLED by the coordinator (do not touch StreamingAssets). Station editor UI NOT to be changed (user choosing a design).
Plan: generator layout.py stack_columns (same x 0.05 m / z 0.10 m, levels >= 0.10 m apart; top first), position `column`, bay.columns,
bay.stock_breaks (mixed / half), add_bay_subsets skips vertically stacked groups; FORMAT rev 9; tests; rebuild. Plugin: Layout parses
columns (fallback detection for older sheets), Editor matcher over virtual positions (column = one seat, all accepting levels
together, one store per column), SetBayLines expands, LoadBayPreset goes through the matcher (adjusted when stock breaks the rule),
tests; version 3.4.2; TESTPLAN / REPORT / changelog / _info.ini.
- [x] g9 generator code + tests (19 layout tests)
- [x] g9 rebuild (two halves): 433 sheets rev 9; 17 aircraft with columns; stock breaks: P-3 Recon, CP-140 ASWHunter, CP-107 ASWLongRange (half).
- [x] p9 plugin: Layout (StackColumn, BayPosition.Column, DetectColumns), Editor (BayPlaces, PlaceCountsFn, SetBayLines / fits / next
      over places, LoadBayPreset through the matcher returns PickResult), window (preset note, stacked tooltip). Rev7Tests +4: 155 pass
      (rev 9 and installed rev 8).
- [x] d9 FORMAT rev 9, TESTPLAN 3.4.2, REPORT 3.4.2, changelog / _info.ini / version 3.4.2. `./build.sh` 0/0, 155 tests.
- [x] DONE 3.4.2: dist sha256 0abdd17ec7f9aa7b2efb5284961c7151d69ee7521836d727a92fc7766f6b023c. NOT installed.

## 3.4.1 (TASK_34 addendum 1: rack label, rocket pods, own-nation presets, bay singles; FORMAT rev 8) - plan and state
3.4.0 was INSTALLED by the coordinator (do not touch StreamingAssets). Plan: generator layout.py (pods: rocket-only single-store
stations chained at one spot on a side -> one pod, side slot under the nearest main; bay positions kind bay/rack + layout bay_label;
presets without nation suffix; bay subsets: missing counts 1..max-1 of bay/rack positions built from the next larger entry's own
positions / attachments, in memory, source "bay_subset"), FORMAT rev 8, tests, rebuild; plugin: Layout (pods, bay kind/label),
Editor (SetPod, PodLoaded, OfferedInternal nation filter + names), LoadoutView (pod squares + editor line), pop-up label, tests,
version 3.4.1, docs.
- [x] a1 generator: layout.py (rocket_only / pods_of / pod_choices, tubes excluded from crowded, pod under nearest main of its side;
      bay position kind + bay_label, Bay square "Rack" for rack-only; preset names without nation; add_bay_subsets before the layout),
      FORMAT_REVISION 8, FORMAT.md rev 8 (1, 2, 3c, 13), tests/test_layout.py (17), 89 generator tests pass. Rebuilt (two halves):
      433 sheets rev 8; only fr_sa_342_gazelle has pods; 303 bay_subset entries on 29 aircraft; 7 sheets' preset names changed.
- [x] a2 plugin: Layout.cs (RowItem.Pods, RocketPod/PodChoice, BayPosition.Kind, BayLabel, InternalPreset.Names, Complete puts
      orphan pods under a main), Sheet.cs (Station.Pod), Editor (OfferedInternal own-nation filter + names, PodLoaded, PodChoiceIndex,
      SetPod with mirror, MirrorPod), LoadoutView (pod squares + PodLine, Rack word), window (tab label, preset names localized).
      Tests: Rev7Tests +3 (Gazelle pods, P-3C own-nation presets, S-3A/F-35C singles incl. Plan.Build ok); 151 pass (rev 8 and rev 7).
- [x] a3 TASK_34.md addendum 1, TESTPLAN 3.4.1 (first), REPORT 3.4.1 (first), changelog + _info.ini 3.4.1, version 3.4.1.
- [x] DONE 3.4.1: `./build.sh` 0/0, 151 tests; dist sha256 9edbfd998f643b555746debbe5f20b73f42810bfc1b5be069997a60b4b88e11f. NOT installed.

## 3.4.0 (TASK_34: compact Loadout tab + "Internal stores" pop-up, FORMAT 2 rev 7) - plan and state
Mock-ups readable with the claude-artifacts tools (list_files/read_file on slug f4750ecf-48f6-4c00-83bf-9185cd42f385:
project/A7Mini, F18Mini, AV8Mini, P3Mini, CP140Popup .dc.html). A-7E mock-up keeps L1 (AAM) a MAIN (stock loads tank + AIM-9 together).
Plan: g) generator alm2/layout.py -> sheet `layout` block + station fields short/row/slot_of/row_order/slot_order, families[].category,
buoys.types[].role, layout.bay (positions + accepted families + units), layout.bay_presets / buoy_presets from stock; FORMAT rev 7 +
tests; rebuild; diff vs installed. p1) Core: Sheet reads rev 7 (fallback for older), BayMatch.cs (bipartite matcher, fits),
InternalPresets; tests. p2) Game: LoadoutView compact tab (no strip): header, caption, one row (mains + side slots, bay/buoys squares),
editor line, status, VTOL notice, footer. p3) InternalStoresWindow pop-up (tabs, presets, Add/Loaded panes). p4) docs: TESTPLAN 3.4,
REPORT 3.4, changelog, _info.ini, version 3.4.0.
- [x] g  generator: alm2/layout.py (grouping rule, short names, categories, buoy roles via sensors.ini IsActiveOnly with base-game
      fallback, bay positions + map rows by fore-aft, stock bay/buoy presets merged), build.py calls layout_mod.apply (+ sonar lookup),
      FORMAT_REVISION 7, FORMAT.md rev 7 (sections 1, 2, 3a, 3b, 11 note, new 13), tests/test_layout.py (13), 85 generator tests pass.
      Rebuilt (two `build --only` halves, ~2 min each; ~/work34/half1.txt/half2.txt). Diff vs rev-6 build AND vs installed
      StreamingAssets sheets: 433/433 differ only by the rev-7 additions (script ~/work34/diff.py, device home). Unit Status window
      (sharedassets2.assets XAML): Width 980 Height 660, MinWidth 540 MinHeight 340, content Grid margin 6,4,6,6 + 1 px border.
- [x] p1 Core: Layout.cs (RowItem, BayPosition/BayAccept, InternalPreset, SheetLayout.Parse for rev 7 + Derive for older sheets +
      PresetsFrom = the generator's internal_presets), BayMatch.cs (Allocate: Kuhn for unit positions, budgeted DFS for multi-count
      positions; FitsMore searches down from the bound; NextTotal), Sheet.cs (station Short/Row/SlotOf/Role/RowOrder/SlotOrder,
      BuoyType.Role, Layout), Families.cs (SheetFamily.Category + CategoryOfType fallback), Editor.cs (DefaultPick, BlockedBy,
      BayOrder, BayPick, BayCountsFn, BayLines, SetBayLines, BayFitsMore, BayNextTotal, BayUnits/BayCapacity/BayKg, OfferedInternal,
      LoadBayPreset, LoadBuoyPreset, StepBuoys). tests/Rev7Tests.cs (12): 148 tests pass with ALM2_STATIONS=build/stations (rev 7).
- [x] p2 compact tab: src/Game/LoadoutView.cs rewritten (old 3.3 copy in ~/work34/LoadoutView_33.cs, device home): header (compact
      aircraft / squadron / loadout combos + year; VTOL box + auto, Mirror, Save -> save line), caption, row Canvas in a hidden-bar
      ScrollViewer with ‹ › arrows on overflow (mains 34-50 px, bay 2 units wide, slots 22 px under their main), one-line editor (store /
      version lists as Popups opening upward, two columns when > 8, count stepper + rack label, station kg + TF pts), status, VTOL notice,
      footer (fuel, weight bar with "N / limit kg <kind>" + tooltip incl. TF points, Ready, Launch). Version 3.4.0 (csproj, Entry, _info, changelog).
- [x] p3 pop-up: src/Game/InternalStoresWindow.cs (NativeUi.Window 540x388 via HostedWindow, tabs, presets, Add pane with chips + fits
      notes, Loaded pane with bay map / buoy bar + lines, footer, Done/X/Esc); LoadoutTab.HoldKeys/ReleaseHold/WatchHold (keyboard hold
      while open, closes when Unit Status closes), Reset closes windows. `./build.sh plugin` 0/0.
- [x] p4 TESTPLAN 3.4 (steps 0-10, first), REPORT 3.4 section first, dist/changelog.txt + _info.ini 3.4.0; generator presets named
      "Name (Nation)" for nation variants (generator + C#), sheets rebuilt again (two halves). `./build.sh` 0/0, 149 tests pass (also with
      ALM2_STATIONS = build/stations rev 7 and = installed rev 6); 85 generator tests pass.
- [x] DONE 3.4.0: dist sha256 733a936a9ccb114380c24378cc1331f00a9c8dde0b2cc7edf35f11f8b7da1e26. NOT installed.
      Install: dist/AircraftLoadoutManager.dll, dist/_info.ini, dist/changelog.txt, ../build/stations/ -> stations/ (rev 7).

## 3.3.0 rework (TASK_33 addendum 2: VTOL launch = preference, never a blocker; -60 heading on opened spots) - plan and state
Plan: Core: VtolLaunch memory back to per NAME = "wants vertical" (ticked AND within the vertical limit; no figure: ticked), no deck;
Editor: VtolTicked by weight only, WantsVertical, LaunchesVertically (= wants AND DeckVerticalSpots != 0), Limit vertical only when
LaunchesVertically, VtolNotice says what will happen (+ fuel factor), the two VTOL blockers removed (only 3.2's DeckRefusal stays).
Game: Deck.VerticalSpots(deck, class, roles, size) cached per deck + class, computed with a probe flag; CheckSupport prefix: on =
wants(name) AND the deck has a vertical spot for that class, else 3.2 (silent fall-back, never a hang); EnableVerticalSpots sets
_vtolRotation = -60 on the spots it opens; ResolveWants(name) for saves. Tests, TESTPLAN 3.3, REPORT, changelog.
- [x] r1 Core: VtolLaunch (Ticked by weight only, WithinVertical, Wants, per-name WantsVertical/Remember), Editor (WantsVertical,
      LaunchesVertically, Limit, VtolNotice with outcome + fuel, VTOL blockers removed). Tests rewritten: class VtolLaunchBox 23.
- [x] r2 Game: Deck.VerticalSpots(deck, class, roles, size) cached + probe flag, EnableVerticalSpots sets _vtolRotation -60 on opened
      spots (and drops the spot cache), ResolveWants; Patches.VtolCheck.Decide gets className/roles/size (prefix parameters),
      on = wants AND deck spots; LoadoutView: no VTOL DeckRefusal, notice from Editor, tooltip, log.
- [x] r3 TESTPLAN 3.3 rewritten (steps 0-12), REPORT 3.3 table + decisions, changelog 3.3.0 line, TASK_33.md addendum 2.
- [x] DONE 3.3.0 (rework): `./build.sh` 0/0, 136 tests pass (also with ALM2_STATIONS = build/stations). dist sha256
      6bcd34bb7b7f44780d2811100f2fd78d5b8e6153aedea69e0418c8436828029b. NOT installed. (Supersedes the 3.3.0 DONE line below, bbc39285...)

## 3.3.0 (TASK_33: "VTOL launch" box + vertical weight limit + VTOL capability notice) - plan and state
Plan: Core/VtolLaunch.cs (pure: VtolMode auto/on/off, Fits/Ticked, the always-visible notice "VTOL capable: N kg under the vertical
take-off limit" / "Too heavy for a vertical take-off by N kg" / "Vertical take-off limit not known", per-loadout-name ON memory with a
resolver for saved names, CheckSupport decision table PointKind x on -> Run / IgnoreList / Refuse); LoadoutDef.Vtol (JSON "vtol";
part of the content name only when manual on/off, so every existing name stays the same); Editor: VtolType (game type VTOL),
VtolMode, VtolTicked, Limit = vertical when ticked else the 3.2 deck rule, blocker "..., or untick VTOL launch.", VtolNotice,
VtolFuelFactor. Game: Deck.EnableVerticalSpots (player decks that already allow VTOL somewhere: Helicopter-only launch points get
VehicleType.VTOL in memory, only where every serving elevator has a taxi route; such added spots admit ONLY custom loadouts with VTOL
launch on), Deck.VerticalSpots (launch points + elevator path, through the prefix) -> blocker when ON and none; CheckSupport prefix:
ON -> rolling points refuse, non-rolling points ignore VTOL_AllowedLoadouts; OFF -> 3.2; added spots refuse everything not ON;
Deck.ResolveVtol for names from saves (registry def -> mode / weight). UI: "VTOL launch" box next to Mirror (+ "(auto)", "auto"
button), notice line under the meters (+ fuel factor from LoadoutSummary.ReadVtolRangeMultiplier when ticked). Version 3.3.0.
Decompile facts (261130): LaunchTask picks VTOLTakeOff on a launch point without Plane; VTOLTakeOff hovers at Position + VTOL_Ascend
(default 0.223 units) and leaves on heading _vtolRotation (OffsetAtLaunchPoint parks VTOL types on it too); TaxiPaths are point to
point, no vehicle type; [Performance] VTOL_RangeMultiplier default 0.8, values > 0.99 become 0.8.
- [x] s1 TESTPLAN.md 3.3 section (first, steps 0-12)
- [x] s2 Core: VtolLaunch.cs (modes, Fits/Ticked, Notice, FuelText, Decide, per-name memory), LoadoutDef.Vtol (JSON "vtol", in the name only when manual), Editor (VtolType/VtolMode/VtolTicked/VtolNotice/ToggleVtol/AutoVtol, Limit via TakeoffLimit.For(sheet, mode, ticked), blocker "..., or untick VTOL launch.", note for a manual tick without a vertical figure), TakeoffLimit.ByBox
- [x] s3 Game: Deck (EnableVerticalSpots with elevator + taxi-route check, KindOf, VerticalSpots, ResolveVtol, Restore enables spots), Patches (PointCheckSupportPatch now a bool prefix -> VtolCheck.Decide), LoadoutView (box + "auto" button left of Mirror, notice line under the meters with spots + fuel factor, UpdateLaunchMode keyed on ticked, Order remembers the box per name), version 3.3.0 (Alm.csproj, Entry). `./build.sh plugin` 0/0.
- [x] s3b auto also needs a vertical launch point on the deck (Editor.DeckVerticalSpots; otherwise an auto-ticked light loadout on a
      deck whose only VTOL points roll would be blocked) and the per-name memory is per deck + name (VtolLaunch.Remember/IsOn(deck, name)),
      so the same custom loadout on two decks cannot hang on the one without vertical spots; Deck.ResolveVtol(name, deck) for saves
      decides like the tab (mode, weight, the deck's vertical spots).
- [x] s4 tests: class VtolLaunchBox (21 new: auto/notice, notice texts, manual tick blocks + auto, manual untick keeps the 3.2 deck
      rule, no vertical figure, only VTOL types, mode in JSON/name only when manual, decision table x8, deck simulations Tarawa / Kiev /
      Garibaldi / rolling-only, per deck+name memory, auto needs a vertical spot, fuel text, mode text, generated AV-8B+). `./build.sh`
      0/0, 134 tests pass (ALM2_STATIONS = build/stations rev 6). Generated AV-8B+ at 100 % fuel: empty loadout 8,435 kg (980 under),
      stock AirToAir 9,331 kg (auto ticked, 84 under), CAS 9,516 (101 over), Strike 12,055.
- [x] s5 dist/_info.ini ([3.3.0]) + dist/changelog.txt (3.3.0 line), REPORT.md 3.3 section first (findings: taxi paths, blocks, size /
      class checks, VTOL_Rotation; points beyond the letter of TASK_33), TESTPLAN 3.3 steps 0-12 incl. the notice.
- [x] DONE 3.3.0: `./build.sh` 0 errors / 0 warnings, 134 tests pass. dist sha256 bbc39285edcf90f25aa188f20f86868078fbd161f3c899367027c8040863272f. NOT installed.
      Install: dist/AircraftLoadoutManager.dll, dist/_info.ini, dist/changelog.txt, ../build/stations/ -> stations/ (rev 6, as 3.2).

## 3.2.0 (TASK_32: deck-dependent take-off limit, FORMAT 2 rev 6) - plan and state
Generator side done (../PROGRESS.md "3.2 generator task"; sheets in ../build/stations are revision 6).
Plan: Core/Sheet.cs reads vertical_takeoff_weight_kg/_confidence + unit_type; Core/TakeoffLimit.cs (pure: LaunchMode
Vertical/Rolling/Unknown -> limit kg, confidence, label "Vertical take-off limit" / "Short take-off limit" /
"Max take-off"); Editor gets a LaunchMode (default Unknown) and uses the chosen limit for Weights/Blockers/Warnings;
Game: Deck.LaunchModeFor(deck, vehicle, loadoutName) via FlightDeck.LaunchesRolling/LaunchesVertical (try/catch -> Unknown +
log once); LoadoutView sets the mode per (deck, type, custom loadout name) before computing weights and before Ready/Launch.
Version 3.2.0. Tests in tests/CoreTests.cs. TESTPLAN.md 3.2 section first. Custom vs VTOL_AllowedLoadouts: report only.
- [x] p1 Core: Sheet.VerticalTakeoffKg / VtoConfidence / IsVtolType; new Core/TakeoffLimit.cs (LaunchMode, FromDeck, For,
      Label/Text, Blocks); Editor.Launch (default Unknown), Editor.Limit, Weigh/Blockers/Notes use the limit in force
      ("Over the vertical / short take-off limit by ..."; non-VTOL text unchanged "Over max take-off weight by ...").
- [x] p2 Game: Deck.LaunchModeFor(deck, type, loadoutName, out noPoint, out why) via FlightDeck.LaunchesRolling /
      LaunchesVertical (try/catch -> Unknown); LoadoutView.UpdateLaunchMode (asked with the custom loadout's ALM3_ name,
      cached per deck|type|name; called in Redraw and in Order before Blockers), log once per deck+type (Info; Warn for
      Unknown / no launch point), readout "15,500 kg  ·  Vertical take-off limit 9,415 kg" + tooltip why. Version 3.2.0
      (Alm.csproj, Entry.Version/Build). `./build.sh plugin` 0/0.
- [x] p3 tests: class TakeoffLimits in tests/CoreTests.cs (9 new: parse, FromDeck truth table, rule + labels, deck decides the
      blocker, confidence of the limit in force, generated sheets); fixture Fx.Jumpjet. `./build.sh` 0/0, 107 tests pass (also with
      ALM2_STATIONS = build/stations rev 6 and = installed rev-5 sheets). TESTPLAN.md "3.2" first, REPORT.md 3.2 section first
      (incl. the VTOL_AllowedLoadouts investigation + proposed fix, not implemented).
- [x] (superseded by the fix below) first 3.2.0 build sha256 da99388c...; NOT installed.
- 3.2.0 FIX (user approved, still version 3.2.0), plan: Core/VtolNames.cs (custom name -> base stock loadout name: names the
  plugin made (Remember) + saved defs (Registry.Find)); Harmony prefixes on FlightDeckPoint.CheckSupport and the private struct
  FlightDeck.FlightDeckAircraftSupportPoint.CheckSupport swap an ALM3_ vtolLoadout for its base name (try/catch, log once,
  otherwise untouched); Editor.DeckRefusal blocker set by LoadoutView when a VTOL type gets neither a rolling nor a vertical
  launch point (Deck.LaunchModeFor noPoint); tests; dist/_info.ini + dist/changelog.txt (copies of the installed ones, 3.2.0).
  - [x] f1 code: Core/VtolNames.cs; Patches.cs VtolCheck + PointCheckSupportPatch + SupportPointCheckSupportPatch (targets checked
        by reflection against the installed Seapower-Scripts.dll); Deck.Ensure remembers the def; LoadoutView.UpdateLaunchMode
        remembers it before asking the deck and sets Editor.DeckRefusal (Blockers) when a VTOL type gets no launch point.
  - [x] f2 tests: class VtolLoadoutNames (6 new) -> 113 pass (ALM2_STATIONS = build/stations); ./build.sh 0/0.
  - [x] f3 TESTPLAN 3.2 (steps 0, 3, 9a-d, 10), REPORT.md, dist/_info.ini + dist/changelog.txt (3.2.0 line).
- [x] DONE 3.2.0 with the fix: dist sha256 96e1560bff25060015a9714829dc67928a61cf8cd1489015debc522e844e8e99. NOT installed. Install: dist/AircraftLoadoutManager.dll,
      dist/_info.ini, dist/changelog.txt, ../build/stations/ -> stations/ (strips unchanged).

## 3.1.0 (TASK_31 items 1-11, FORMAT 2 rev 5) - plan and state
Plan (agent 2, 2026-12-03): Core: Sheet rev-5 parse (families, counts, strip, rack/member conditions) -> Picking.cs (pick = stock option id OR code "@family|version|count"; resolver gives value / in-memory group / in-memory container spec / mass / part pick) -> Plan uses the resolver -> Editor: family/version/count edits, global Mirror, auto-clears -> StripLayout.cs (scaling, 2-row wrap, split slots, 3+ slot summary). Game: MemoryContainers generalised (ContainerSpec, switch InMemoryRacks), TestRacks + TestInMemoryRacks removed, LoadoutTab: strip (Image + Canvas dots/lines/squares) + one block below (station editor / bay / buoys), bottom bar with TF points. Tests per item.
- [x] Core (2026-12-03): Families.cs (rev-5 data + parse: sheet/station families, count entries, strip), Sheet.cs (option family/rack fields, variant round/rounds, PartCond rack/member, PartPick), Picking.cs (pick codes, resolver -> value / in-memory GroupSpec / ContainerSpec / mass / part pick / why; default version, year + nation gating, mirror pick, clears), Plan.cs (resolver; in-memory groups as plugin keys "<name>_G<k>_<j>"; plan.Containers), Editor.cs (Pick with Mirror + auto-clears, SetFamily/SetVersion/SetCount, conflicts no longer grey, TaskForcePoints), StripLayout.cs (scale, 2-row wrap below 84 px squares, split halves, 3+ slot summary), BuoyPool.FreeExtras via resolver. Game: MemoryContainers generalised to ContainerSpec + InMemoryRacks switch; TestRacks + TestInMemoryRacks removed; version 3.1.0. Next: LoadoutTab (strip UI), tests.
- [x] UI (Game/LoadoutView.cs, new; LoadoutTab.cs keeps Tick/typing/names + PerRound (PointValueAmmoPricer) + StripImage (ResourceLoader TextureSource)): header with "Mirror left and right"; strip = native Image + Canvas (dashed amber bay outline, leader Lines + Ellipse dots red/grey/amber, squares as Grid+Rectangle(+dashes)+3 text lines; split halves; 3+ slot summary -> chooser); ONE block below (station editor: family buttons with weight/TF/clears tooltip, version dropdown with "from <year>" disabled, count stepper over offered counts, weight / TF / rack / "rack in memory"; bay block; buoy block); footer meters + task-force points + status. Rebuilt only when a signature changes. Fallback strip for sheets without strip data.
- [x] Tests: 98 pass (Rev5 class: parse, version gating/default, count -> ready / in-memory group keys / in-memory container spec, back to stock, mirror with right-side arrangement, clears both ways, TF points, saved codes, rack/member conditions, strip one row/split/summary, 19-column wrap without overlap, every offered count x version of all rev-5 sheets resolves, A-6E TER x2 container + MER hidden / x5 MER subset, A-7E own TER no container). 3.0 tests adapted (Mirror switch instead of per-pair link, overlaps clear instead of grey).
- [x] DONE 3.1.0: ./build.sh 0/0, 98 tests (also with ALM2_STATIONS = build/stations, 433 rev-5 sheets: 18,456 count x version picks resolve, 394 need an in-memory container, 2,152 an in-memory group; parts_check agreement 433/433). REPORT.md (3.1 section first), TESTPLAN.md (3.1 section first). dist sha256 13031a855d659815d1a8c946eb07168a056d733f1b22c33931c4455d07ab7ebb. NOT installed. Install: DLL + build/stations -> stations/ + build/strips -> strips/. Stray: src/Core/TestRacks.cs is comment-only (delete when deletion is allowed), *.del stubs.

## 3.0.2-test (TASK_31 item 12) - in-memory containers
- [x] Decompile 261130: containers are read only through Utils.openIniFile("/ammunition", "/<name>.ini") -> IniHandler.open (pathMapping -> cache key -> _cache hit, disk untouched); loadout ammo count = container's inner ammo x NumberOfAttachments (GetAmmoLoadInfo); weight = container Mass + rounds; salvo from the container; saves store rounds by inner ammo name (LoadedAmmunitions) and the aircraft by loadout name; a missing container aborts the rest of that hardpoint system ("Cannot find ammunition ... return") and the loadout count ("break").
- [x] Mechanism: new IniHandler(key) + AddSection (copy of usn_ter_mk82_3, 2 attachments: centre + outboard shoulder) + IniHandler._pathMapping["ammunition/<name>.ini"]; verified with the game's openIniFile before every use (Builder.Inject -> MemoryContainers.Prepare, also in the createAircraft prefix); failure -> single store + log line. Names alm3_ter2l_/alm3_ter2r_<store>. No patch.
- [x] Options (Core/TestRacks.cs, switch TestInMemoryRacks, default true): A-6E 8, A-7E 12 (wing pylons stock loads with Mk 82) - "Mk 82 ×2 · TER (test)", "Rockeye ×2 · TER (test)"; mirror via label; weight 50 + 2 x round.
- [x] Version: Keel/Anchor Chain parses ACPlugin version with System.Version -> plugin version "3.0.2", InformationalVersion/log "3.0.2-test".
- [x] Build 0/0, 89 tests (4 new: names, attachments, options/plan/weight/mirror/parts, generated A-6E/A-7E). TEST_302.md written. NOT installed.

## 3.0.1 (TASK_301.md) - plugin agent 2, 2026-12-02
- [x] 0. Reviewed the cut-off agent's edits (Editor/Plan/Sheet/Catalog/Deck/Entry/LoadoutTab/CoreTests) against the installed 3.0.0 DLL (decompiled to ~/alm300dec): sound and kept - GridTable rows instead of ListView, bay blocks (BayGroup + Editor.Bay), pool = sheet pool (auto/points removed from Config), part conditions parsed, typing lock through InputHandler.typingActive, Version 3.0.1. Build 0/0, 72 tests pass (also with ALM2_STATIONS = installed and = build/stations). Missing: the item fixes listed below.
- [x] 1+5. Table cells: InCell sets MinWidth 0 / Width auto / 2 px margin / height 30 (the game style's minimum width made 3.0.0 cells cut the arrow box); rows 34 px, header 22, foot rows 30, weight column 64, label column 78 (short "L2 / R2", stock comment in the tooltip), centre rows span Left..Right; one ScrollViewer for the three tables, meters and buttons pinned below (FillPanel).
- [x] 2. Bays: one block per group of bay stations of one weapon system with identical option sets (BayGroup, kept from agent 1); dealing order changed to STOCK order: stations most stock loadouts use first, L/R in pairs, inside out on ties, centre before a pair it is not used less than (P-3C 4 torpedoes -> exactly stock Recon's W1S5/S7/S6/S8). Tests updated + generated P-3C test.
- [x] 3. Buoy pool = sheet `buoys.pool` = sum of the stock groups' positions (P-3C 84, NH90 20, Nimrod 150); shared chute points allowed; BuoyPoolLimit auto/points gone (agent 1); a stock preset opens with its own counts, free = pool - used. "Up to N types" = buoy stations + free stations of the buoy weapon systems (borrowing, switch kept), now capped at the number of buoy types the sheet offers (P-3C showed "up to 11" for 4 types).
- [x] 4. Helicopter decks: sheets are not the cause (all 25 base-game ship helicopters with stock stores have sheets, all parse; the 3.0.0 install has them). Ship/airbase use the same FlightDeckTab/FlightDeckViewModel path (decompile). Cause in code: 3.0.0 offered the tab only while a type with a sheet had aircraft ON BOARD (`Numbers > 0`); a frigate's helicopter that is readied (pending task subtracts Numbers), airborne or launched by an automation mod removed the tab. Now: tab when the player deck has any type with a sheet (`Deck.HasEditable`); Aircraft list = on board + ordered on this deck + airborne with `_homeBase` = this unit, else every type with a sheet. A deck without a tab logs why once (`Deck.WhyNot`). Types on base-game ships without a sheet (generator: no stock store on a hardpoint, or names that are not aircraft): fr_as-350, rn_wessex_has1, wp_ka-25ts, rn_scout_ah1 (mod-referenced), usn_a-4b/c (missing files).
- [x] 6. Keyboard: the game's own switch, verified in the 261130 decompile - `InputHandler.OnUpdate` returns before any hotkey (`updateKeyStates`, key actions: pause, hide UI ...) while `typingActive` is true; the game's text boxes (TextInputCaptureBehavior, SliderEntry, TorpedoSpread, InputBoxView) set it on GotKeyboardFocus and clear it on LostKeyboardFocus; a click outside the UI clears it and the element's focus. ALM sets `typingActive`/`typingElement` from a GotKeyboardFocus handler on the tab's Root for ANY TextBox/PasswordBox inside the tab (bubbling), clears on LostKeyboardFocus unless focus moved to another of our text inputs, and only when the game's typingElement is still ours. Watchdog every 0.2 s (unscaled time, runs while paused): released when the box is not visible/focused, Unit Status closed, the tab hidden, typingElement changed, mission screen gone (Reset) or any error in the tab. No Harmony patch.
- [x] 7. Part rules: FORMAT.md is still revision 3 (generator busy; build/stations already carry `mode`/`default`/`shown_when`/`hidden_when` but say revision 3), so coded to TASK_301 + alm2/parts.py `part_visible` behind `Plan.PartRulesRevision = 4`: rev >= 4 -> rule evaluation (hidden_when > shown_when > preset > default; parts without a rule keep the base loadout's choice); rev < 4 -> base loadout's list minus parts a rule ties to a now-loaded station (never a hidden pylon under a store); unchanged stock picks (and buoys loaded as stock) -> stock list. Pooled buoys mark all stock buoy stations loaded (all buoy conditions in the sheets are "any"). Decompile: parts are only ever hidden ([WeaponSystems] <lo>_SubModelsToHide, [WeaponSystem<k><lo>(_<nation>)] SubModelsToHide -> kept hidden through damage, base [WeaponSystem<k>], [Cargo_<lo>]); stores/containers/launchers never toggle airframe parts -> one list in the lowest hardpoint system's custom section (unchanged). Tests: rev-4 evaluation, rev-3 fallback, revision gate; generated-sheet cross-check prints agreement (current in-progress sheets: 2446/3001 stock presets reproduced exactly - rerun after the rev-4 rebuild).
- [x] FINAL: dist DLL sha256 608d6d475ea191a4de9f30686a96be463f035c496c2d02b0f5ddf555bca22d04, 85 tests pass with ALM2_STATIONS = build/stations (rev 4, 430) and = installed sheets; not installed.
- [x] Rev 4 adopted (coordinator, same 3.0.1): evaluation order shown_when > hidden_when > preset(base) > default, preset without base = default; stations_hash stored with loadouts, stale saved loadouts not offered / stale registry entries dropped, each with a log line; buoy `until`; spare_stations + parent for extra buoy types (BuoyPool.OrderedSpares / FreeExtras, also used by MaxBuoyTypes); notes empty_mass_not_given / parts_geometry_stale logged once. Tests 85 (FORMAT P-3C/A-7E examples, order, hash, until, spares, generated sheets = parts_check.presets_reproduced on all 430). Rev-3 fallback kept.
- [x] Done (superseded by the line above for the DLL hash): `./build.sh` 0 errors / 0 warnings, 76 tests pass (also with ALM2_STATIONS = build/stations and = installed sheets); REPORT.md (3.0.1 table), TESTPLAN.md ([3.0.1] marks: 3a, 5, 11a, 12a, 25, 28, 28a), FORMAT_REQUESTS.md item 7. dist DLL sha256 1bacf838bf357ffe8c2dbf3d4c989fbfd81187d4b2479008d026bd15dd9b7783. NOT installed.

## State 2026-12-02 (3.0.0)
- [x] 1. Project `Alm.csproj` (netstandard2.1, C# 12, Krafs.Publicizer, refs `~/clm/refs`), version 3.0.0, `[ACPlugin]` + `IAnchorChainMod` (what Keel loads; same GUID as ALM 1 so that it replaces it). sp-controls `src/UI` embedded unmodified in `third_party/sp-controls-ui/` at commit 1273795 with NOTICE. All 15 files compile as they are; no file is excluded. Needed in the project (not in their files): `LangVersion 12`, `Nullable enable`, `ImplicitUsings enable` (minus `System.Net.Http`), and `IncludeCompilerGeneratedMembers="false"` on the publicizer (publicised event backing fields clash with the events `UnitStatusPage` / `NativeWindows` subscribe to).
- [x] 2. Modules: `src/Core` (no game types: `Json`, `Sheet`, `Rules`, `Editor`, `BuoyPool`, `LoadoutDef`, `Plan`), `src/Game` (`Entry`+`Config`, `Catalog`, `Deck`, `Builder`, `Presets`+`Registry`, `Patches`, `Runner`).
- [x] 3. UI: `src/Game/LoadoutTab.cs` - "Loadout" tab after Flight Deck through `UnitStatusPage`; only embedded helpers.
- [x] 4. Robustness: 5 Harmony patches, all Deck/Builder, each body in try/catch; bad or missing sheet = aircraft not offered; save/reload handled; mission state dropped when the mission screen goes away.
- [x] 5. Build: 0 errors, 0 warnings. Tests: 63 pass (`tests/`), including all 429 generated sheets (parse, every stock preset -> plan). `TESTPLAN.md`, `REPORT.md` written.
- [x] Coordinator changes taken in: weight limit from research + BLOCK (high/medium confidence; low warns; switch `BlockOnLowConfidenceLimit`), FORMAT revision 3 (`buoys`, `mass`), answers to the generator's open questions (see REPORT.md "Decisions").

## Not done / open
- Never run in the game: everything in TESTPLAN.md.
- Buoy pool limit deviates from the instruction "distinct points" for aircraft whose file does not model chutes (REPORT.md, "Buoy limits").
