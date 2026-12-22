# ALM2 phase 2 - progress (kept current; newest state first)

Resume rule: every command is resumable; run from `_mod_dev/ALM2`:
`python3 -m alm2 scan` -> `build` -> `check --budget 140` (repeat until "0 left"; it then rebuilds the sheets) -> `report --budget 140` (repeat until renders are "up to date").
TASK_354: after `contacts`, run `bays --budget 140` (until "0 left"), then `build`; `substitutes` re-resolves missing store files (scan does it too).
Calls on the device shell are limited to 180 s; the device dropped once during a long call - keep budgets at 120-140 s.
Tests: `python3 -m unittest discover -s tests -t .`
After a game or mod update (TASK_358): nothing special - stale mesh-cache entries are re-extracted on use and the step signatures carry the
geometry, so `check` / `parts` / `counts` / `contacts` / `bays` / `strips` re-measure exactly the aircraft whose models changed. `python3 -m alm2 meshes`
refreshes every cached base prefab at once and lists the changed ones. A mod update also needs `scan` (ini data).

## TASK_359 (plugin/TASK_359.md: every bomb rack at its full count; research/rack_research.json rules) - COMPLETE (agent, 2026-12-06); report plugin/REPORT_359.md
Base: sheets 31a03900 (= REPORT_352 / installed 3.5.0 set). Baselines (device home): ~/alm359/stations_before, ~/alm359/build_before, ~/alm359/orig (code tars).
NOT installed, plugin/dist untouched, no version bump.
- [x] alm2/rackrules.py (new): station_racks / capacity (stock bomb racks of a pylon + mirror: TER 3, MER 6, other its size), research loader
      (rule by sheet id / k.j / mirror, rack kind, allowed, research_cap, single, max_kg, adapter_with_aim9, weigh with 5 % tolerance, status incl. _excluded).
- [x] counts: annotate cap = max(stock, racks / research racks); a rack-less family takes the pylon's racks; research filter (rack kinds, capacity,
      max_store_kg), single modes rack / other / adapter, weight check on generated loads only (over_max_kg / not offered / tolerance + stock-over
      lists), TER-direct (base TER at the MAU-12) for adapter_with_aim9 pylons where it passes geometry (it does not on the six F-4 models),
      rack-position counts 2..3 measured on the positions (AV-8B+), no base-game TER / MER beside the aircraft's own rack model of that kind,
      signature element `racks` only for racked / researched aircraft.
- [x] racks.augment cap 3 for every bomb family of a rack pylon (research TER), racks.merge weight check; carriage.research_part_conditions;
      build: notes rack_research_missing / rack_cap_tolerance / stock_over_max_kg, prune_dead_clears; FORMAT 3e.
- [x] full pipeline: build -> counts (94 + fresh) -> build -> contacts -> build x2; manifest 6c0e5fc9a16ba1765b484dd9e3abd755e75102e9ee345e66895b98cd8376a300
      (~/alm359/stations), subset rebuild byte-identical; 86 sheets changed (~/alm359/CHANGES.txt); presets / options / stations_hash unchanged.
- [x] plugin: CountEntry.OverMaxKg (`over_max_kg`), Picking.Resolve refuses an over version ("xN <label> is over this pylon's weight limit");
      DLL ~/alm359/bin (0 warnings). Tests: generator 178 OK (test_rack_counts_359 12 new; golden regenerated: caps only; test_carriage_352 F-4J
      single now direct); plugin 247 OK with no sheets, new sheets and the installed sheets (RackCount359Tests 3 new; RackCarriageTests F-4J adapted).

## TASK_352 (plugin/TASK_352.md: racks - one station per pylon, store + count, automatic pylon / adapter / TER / MER) - COMPLETE (agent, 2026-12-05); report plugin/REPORT_352.md
Base: sheets ab0e54b3 (= installed 3.4.13 set). Baselines (device home): ~/alm352/stations_before, ~/alm352/build_before, ~/alm352/orig (code tars,
overrides.json). NOT installed, plugin/dist untouched, no version bump. The parked first attempt (_wip_352_stopped) was read for research only.
- [x] step 0: overrides.json kind `bay_conflict` (alm2/bays.apply_lifts, layout.fix_blocking never re-adds a lifted row as a mirror): the user's six
      LIFT groups (19 rows); `scan` (Euromod Main Pack Meteor, Dutch Navy layer rename) + steps for the 12 Meteor sheets -> ~/alm352/step0_stations
      (manifest 3ac4b18c..., 21 sheets changed), sent to the lead.
- [x] alm2/carriage.py + research/carriage.json: count-1 carriage per pylon (research: USAF F-4 MAU-12 direct + GBU10 adapter while the AIM-9 rails
      are loaded; USN F-4J one bomb on a TER, max 3; AV-8B family direct on the BRU-36; stock: direct / one on the stock TER / MER); counts n == 1
      by mode, `adapter` sub-entry, entry `carriage` (build), carriage element in the counts signature only where it matters (40 aircraft recomputed).
- [x] alm2/racks.py: AV-8B+ TER positions 18-29 merged into their pylons (augment before counts, merge after every step result; build/stations_merge
      keeps the unmerged sheet for the steps); presets -> pick codes; part conditions / clears / conflicts remapped; names renumbered.
- [x] FORMAT revision 11 (sections 2, 3c, 3d new, 4a, 6); full build x2 byte-identical, manifest 9e94298b... then mm_av-8b_plus rocket-pod preset fix -> 31a03900bb25f78153a1f76fa1338b7dda9c9d5411178ccde680975e8b814725
      (~/alm352/stations); 38 sheets changed beyond the revision / carriage label, 418 revision + carriage label only.
- [x] plugin: CountEntry carriage / adapter / when / rack_positions; pick code flag "|a" (adapter) kept by Editor.NormalizeCarriage; StepCount /
      CountSteps; version buttons of bomb families load ONE store; close-up count row "− ×N +" with the carriage, cross-out / double-click / Replace and
      hover hatch through the TASK_355 controls; preset picks may be codes. DLL ~/alm352/bin (0 warnings).
- [x] tests: generator 166 OK (test_bay_lift_352 4, test_carriage_352 8 new; test_bays_354 / test_layout adapted); plugin 244 OK on the new sheets, the
      installed sheets and none (RackCarriageTests 10 new; BayClashTests, CoreTests, Rev7Tests, SideSplitTests adapted).

## TASK_358 (plugin/TASK_358.md: mesh cache detects changed game files; refresh after the 12-04 game update; rebuild) - COMPLETE (agent, 2026-12-05); report plugin/REPORT_358.md
Base: sheets e9083a66 (= installed 3.4.13 set, 456). Baselines: ~/alm358/stations_before, ~/alm358/build_before, ~/alm358/orig, ~/alm358/base2_old (12-02 base cache).
NOT installed, plugin/dist untouched, plugin source untouched, TASK_352 (_wip_352_stopped) not used, overrides.json unchanged.
- [x] alm2/mesh.py: cache entries carry `meta` {hv, src, h, path, prev}; base prefabs stamped by size + mtime of resources.assets / .resS /
      globalgamemanagers (BaseAssets.stamp; resources_index.txt and mesh_readable.json use the same stamp), stale or unstamped entries are
      extracted again on use and record the changed children; Models.hashes() = per-child geometry hashes; `python3 -m alm2 meshes` refreshes all.
- [x] alm2/meshsig.py + check / parts / counts / contacts / bays / strip signatures: geometry element (hashes that differ from
      alm2/data/mesh_baseline.json, written by tools/mesh_baseline.py from the 12-02 cache) - unchanged models keep the old signatures.
- [x] scan.step_sheet_path + build/stations_merge/: the steps measure an unarmed sheet as build merged into (ara_s-61t; before, a full-scope
      step run would have re-measured the stripped sheet and build would have marked it stale).
- [x] refresh: 230 cached base prefabs, 1 changed (aircraft/usn_fa-18/usn_fa-18: 79 children, pylons 192 -> 416 / 360 tris), 229 re-stamped;
      stale 12-02 entry in _to_delete/mesh_cache_358/. Steps re-run for the 5 base F/A-18s (+ check for 3 results stale since TASK_353/354).
- [x] full build x2 (8 chunks, ~/alm358/scripts runq/pbuild/fold, 2 workers per call): byte-identical; manifest
      ab0e54b35604103ec6f2b4c21e57d60ac89276edb5840732cdd6b3d90c8c039a. 8 sheets changed (5 F/A-18 = game update; fr_sa-319, gre_ab212,
      gre_hu_16b = carrier_part half names only).
- [x] tests: generator 154 OK (tests/test_mesh_cache_358.py 12 new); plugin 234 OK on build/stations (+ ALM356_REALMESH fixtures) and default,
      built into ~/alm358/tbin.
- Pending (not this task): Euromod - Main Pack updated 2026-12-05 14:56 (after the 09:29 scan): Meteor aliases fr_meteor / mr_gripen_meteor /
  spa_meteor -> mbda_meteor (priority 7 beats their mods); a `scan` + steps would change the Meteor on 12 sheets.

## TASK_356 (plugin/TASK_356.md: GPU read-back split of unreadable base-game parts; + user decisions S-61T unarmed, F-16C Blk 40 dropped) - COMPLETE (agent, 2026-12-05); report plugin/REPORT_356.md
Base: sheets 0d587355 (= installed 3.4.12 set, 457). Baselines: ~/alm356/stations_before, ~/alm356/build_before, ~/alm356/orig (device home).
NOT installed, plugin/dist untouched, TASK_352 (_wip_352_stopped) not used.
- [x] generator: build._side_split_into_sheet writes the split record of a base-game mesh without CPU copy and donor too (`readable` false,
      `gpu_readback` true); split.sheet_side_parts leaves such parts out, so check / contacts keep treating them whole (signatures and
      results unchanged); contacts.part_rows filter by split kind. 114 parts on 67 sheets (the 113 of REPORT_353 + gre_f-4e MAU-12_LAU-7).
- [x] plugin: Core/MeshDecode.cs (layout check, all 12 vertex formats, 16/32-bit indices, sub-meshes, bounds check), Game/GpuReadback.cs
      (GetVertexBuffer / GetIndexBuffer -> AsyncGPUReadback, else GetData, else CopyBuffer when CopySource; per source mesh, guarded),
      PalletSplit: GPU path (part whole until ready), sub-meshes kept, UV channels 0-7, per-aircraft summary line; PartSplit: gpu_readback
      flag, SplitSummary. DLL ~/alm356/bin (no version bump).
- [x] user decision 1 (14:00): overrides.json kind `unarmed` (build.apply_unarmed, FORMAT 1b): ara_s-61t - 4 pylon stations Empty only,
      sonobuoy chute + pool dropped, preset Empty only, note `unarmed`; mirror completion skips every target of an unarmed aircraft; the
      S-61T mirror_exclude entry removed (superseded).
- [x] user decision 2 (14:00): overrides.json kind `exclude` (build.run, FORMAT 1b): usaf_f-16c_blk40 - no sheet; the old one moved to
      build/excluded/; stations_index lists it with `excluded`. The INSTALLED copy must be moved out of the game folder at integration.
- [x] full build in 6 chunks (~/alm356/scripts pbuild/fold) -> 456 sheets; a subset rebuild is byte-identical. 68 sheets changed
      (67 split-record additions only, ara_s-61t), usaf_f-16c_blk40 removed.
- [x] tests: generator 142 OK (tests/test_gpu_unarmed_356.py new; test_side_split_auto / test_bays_354 adapted); plugin 234 OK
      (tests/GpuDecodeTests.cs new, 12 tests incl. optional real-layout fixtures ALM356_REALMESH=~/alm356/realmesh: all 145 LOD uses of the
      85 unreadable meshes decode from the asset's own vertex / index bytes and match their sheet halves) on build/stations and the installed sheets.
- Finding: build/cache/mesh/base2_*.npz has no resources.assets stamp; the 2026-12-04 game update changed the F/A-18 pylons
  (usn_fa-18_inner/outter_pylon: 192 -> 416 / 360 triangles), so the 5 base-F/A-18 sheets' geometry facts are stale (see REPORT_356).

## TASK_354 (plugin/TASK_354.md: bay clash checks, missing stores -> base game / Euromod Main Pack, S-61T hold) - COMPLETE (agent, 2026-12-05); report plugin/REPORT_354.md
Base: sheets 9cdad028 (= installed 3.4.11). Baselines: ~/alm354/stations_before, ~/alm354/build_before, ~/alm354/alm2_orig, ~/alm354/plugin_orig (device home).
NOT installed, plugin/dist untouched, TASK_352 (_wip_352_stopped) not used.
- [x] A alm2/bays.py + `python3 -m alm2 bays` (build/bays/, resumable): pieces of every bay arrangement (stock options, non-stock count
      entries incl. bay subsets), exact tri contacts + containment between pieces of different bay positions, pieces vs parts other bay
      positions show; build merges before layout.apply (add_bay_subsets first): conflict rows (stock options), entry clears; stock baseline
      at piece level (subsets of stock-carried loads are no relation); fix_blocking as for wings. build/bay_check.json. 58 sheets measured,
      22 with relations: 549 rows (322 enforced) + 209 clears. J-35: 32 enforced rows (= the lead's 32 pairs).
- [x] B alm2/substitute.py + `python3 -m alm2 substitutes` (also end of `scan`): build/scan/substitutes.json; build uses substitutes for plain
      values (option fields substituted_from / substitute_layer, note ammunition_substituted); families count them. 36 missing files,
      6 resolved (gre_mk_54 -> usn_mk54_air Main Pack; rn_as11 -> fr_as11; usa_lau-3a -> usn_lau-3a; br_mk_11 -> rn_dc_mk11;
      ods_aim-9m -> usn_aim-9m; usn_agm-88 -> usn_agm-88a, unreached). New sheet usaf_f-16c_blk40 (457 sheets).
- [x] C overrides.json kind mirror_exclude (mirror.complete): ara_s-61t 1.2 on hold -> sheet back to the pre-TASK_350 one (hash 1bc7d8a9...).
- [x] pipeline: substitutes -> build/check/parts/counts/contacts/strips/build for the 8 B/C sheets -> bays (54 sheets) -> full build x2
      (~/alm354/scripts runq/pbuild/fold, 12 chunks, 4 workers): byte-identical. Manifest
      0d5873552bae9e784d7d0a601e6768a477a6f0cf9deb3d2dccae321a21d75b33. 29 old sheets changed + 1 new.
- [x] tests: generator 135 OK (tests/test_bays_354.py 11 new; golden digest ignores bays_* notes like contacts_*), plugin 206 OK
      (tests/BayClashTests.cs 8 new, Rev7 CP-140 mix adapted) on build/stations, the installed sheets and none.
      DLL ~/alm354/bin/AircraftLoadoutManager.dll (3.4.11, 0 warnings). FORMAT.md 1, 2, 2a, 3, 4, 4a (new), 8, 10b (new), 13.
- Order of steps now: scan (+substitutes) -> build -> check -> parts -> counts -> build -> contacts -> bays -> strips -> build.

## TASK_353 (plugin/TASK_353.md: side split rollout, one-sided part rules, 23 new aircraft) - COMPLETE (agent, 2026-12-05); report plugin/REPORT_353.md
Base: sheets e594f663 (= installed 3.4.10). Baselines: ~/alm353/stations_before, ~/alm353/build_before (device home). NOT installed, plugin/dist untouched.
- [x] C scan: 107 layers, 568 aircraft (+23: Hawker Hunter pack x18, Euromod-Hellenic Navy x5), +8 stores, no old record changed; a build on
      the new scan left all 433 old sheets byte-identical. 23 sheets via build -> check -> parts -> counts -> contacts -> strips -> build.
- [x] A alm2/split.py automatic side split (hand list removed): part_sides / side_class, split_sides(names=None) for every clean part,
      side_mesh_record (geometry's mesh lookup, LOD0 frame check, donors from any aircraft); parts facts VERSION 3 (part_sides + halves);
      build._side_split_into_sheet decides per part (FORMAT 5 "Which parts are split per side"); check / contacts split the sheet's parts
      (signatures change only for those sheets). 709 parts on 191 sheets split; 114 left whole (base mesh not readable, no donor).
- [x] B parts.derive: one-sided parts lose the other wing's shown_when entries unless the store hangs on the part (report `wrong_wing`):
      59 parts / 26 sheets / 122 entries.
- [x] pipeline: facts (all 351) -> build -> check (191) -> counts (B + new) -> contacts (199 + 15) -> strips (23) -> full build; second
      full build byte-identical. Manifest 9cdad02862ede508d8e5ae32c9531bb936e36d1bfdeec2348459b998d291f801. 232 old sheets changed.
- [x] tests: generator 124 OK (tests/test_side_split_auto.py 10 new), plugin 198 OK (SideSplitTests 2 new; build/stations and installed
      sheets). Plugin built to ~/alm353/bin (sha256 e5126478...ff160, still 3.4.10). FORMAT.md 1, 5, 8.
- Scripts (device home ~/alm353/scripts): pbuild.py / runq.py (parallel build chunks, 4 workers per call) + fold.py (build-wide files),
  pfacts.py (parallel parts facts), pstep.py (check / counts / contacts / strips without the trailing build), analyze / stats / summary.

## TASK_350 (plugin/TASK_350.md: mirror completion, AV-8B+ station check + side split) - COMPLETE (agent, 2026-12-05); report plugin/REPORT_350.md
Base: sheets ae0c00a3 (= installed). Baseline copies: ~/alm350/stations_before, ~/alm350/build_before (device home). NOT installed.
- [x] scan: `unparsed_stations` per aircraft (ini.game_vec3_ok = IniHandler Vector3 parse); build/scan/aircraft.json PATCHED with the field
      only (a fresh scan into ~/alm350/scanbuild also finds 23 new aircraft of two newly enabled mods - Hawker Hunter pack, Euromod-Hellenic
      Navy - not added: lead's decision). Only usmc_av-8b+ / mm_av-8b_plus have one (Station3 '/Left Wing Station Mid').
- [x] alm2/mirror.py + build: mirror completion (FORMAT 2a); option fields mirrored_from / mirror_option; check context, part evidence,
      fix_blocking / contacts mirror-of-stock; build/mirror_completion.json. 6 sheets / 13 stations added, 42 targets skipped with reasons.
- [x] parts: carrier choice prefers a non-foreign-rack part (F/A-18D BRU_55_Right); overrides.json kind part_rule (AV-8B+ Ter2 vs tanks).
- [x] split.py side split (AV-8B+ Ter / Ter2 / Rail / Rail2 / Rail_117_1 / Rail_117_2 / ADU299A): facts per half, check / contacts per
      half, parts[].split by side, parts_check.split_sides; plugin PartSplit / PalletSplit side mode.
- [x] pipeline for the 8 changed aircraft (check, parts, counts, contacts, strips --only) + full rebuild in 6 chunks (~90 s each:
      ~/alm350/scripts/build_chunk.py . <i> 6) -> exactly 8 sheets differ from the installed ones; rebuild deterministic; validation
      (every listed version offered at a count, mirrored = source) 0 problems; ~/alm350/scripts/finish.py folds the reports into
      stations_index / parts_validation / mirror_completion. Manifest e594f663fa0502806e85f830a1735b1944a850eecb7a0dbfa423586a80322d92.
- [x] tests: generator 114 OK (tests/test_mirror_completion.py 8 new), plugin 196 OK (tests/SideSplitTests.cs 4 new; build/stations and
      installed sheets). FORMAT.md 1, 2a (new), 3, 5, 8, 10.
- Note: a full `build` takes ~9 min on the device now (was ~160 s): run it in chunks; `check` / `parts` / `counts` / `contacts` with --only.

## 3.4 generator task (plugin/TASK_34.md section C, format 2 revision 7) - COMPLETE (agent, 2026-12-04)
- [x] alm2/layout.py: station grouping (rule in the module docstring and FORMAT.md 13), short labels, family categories, buoy roles
      (ammunition [OnBoardSystems] Sonar -> systems/sensors.ini IsActiveOnly; base-game file when a mod's full sensors.ini lacks it),
      bay positions (accepts + map rows), stock bay / buoy presets. Called by build (no extra step). Tests tests/test_layout.py.
      `build` takes ~160 s on the device: run it as two `--only` halves when near the 180 s call limit.

## 3.2 generator task (plugin/TASK_32.md, format 2 revision 6) - COMPLETE (agent, 2026-12-03)
- [x] g1 `build.load_vto_limits()` (research/vto_limits.csv; blank vto_kg = no row), sheet fields `vertical_takeoff_weight_kg`
      (0 = none) / `_source` / `_confidence` right after `max_takeoff_weight_confidence`; FORMAT_REVISION 6; test
      tests/test_layers_scan_build.py BuildTests.test_take_off_limits.
- [x] g2 FORMAT.md revision 6: section 1 rows + new section 1a (deck rule + 261130 facts + deck survey), section 11
      regenerated (tools/format_examples.py, heading revision 6, old intro kept). Tests 72 pass. `python3 -m alm2 build`:
      433 sheets, 10 vertical limits read. Diff vs installed (ignoring `revision` 5->6 and the 3 new fields at 0/""):
      vertical limit > 0: mm_av-8b_plus, spa_av-8b, spa_av-8b_plus, usmc_av-8b+, rn_frs1, usn_v-19a, wp_yak-38,
      kaloija_yak-38m1; mtow changed: wp_yak-38 + kaloija_yak-38m1 11300 -> 12000, ms_p1154 0 -> 14048 (low).
      usmc_mv-22b / jgsdf_mv-22b have NO sheet (UnitType=Helicopter, no stock store on a hardpoint). Scripts used:
      ~/work32/decks.py (deck survey -> ~/work32/decks.json), ~/work32/diff.py (device home, not in the folder).
- Generator part DONE. Plugin part: see plugin/PROGRESS.md "3.2.0".

## 3.1 generator task (TASK_31.md, format 2 revision 5) - COMPLETE (generator agent, 2026-12-03); report REPORT_31_gen.md
Order of commands now: `scan` -> `build` -> `check --budget 140` (until 0 left) -> `parts --budget 140` (until 0 left)
-> `counts --budget 150` (until 0 left, ~4 calls) -> `build` -> `strips --budget 150` (until 0 left, 1-2 calls) -> `build`.
Code changes that alter results: bump `counts.VERSION` (now 6) / `strip.VERSION` (now 4) so the resumable steps recompute.
- [x] s1 scan: also records every DateBased_ table entry (also tables no loadout uses) and the base-game rack
      containers (usn_ter_* / usn_mer_*, scan.base_rack_names) in stores.json. Mod set changed since the last scan:
      +5 aircraft (pol_mi4me, sov_mi4a/m/ps, sov_mig19s), 4 RNN helicopters changed -> 433 sheets.
- [x] s2 `alm2/families.py`: designation (first token letters-number) + DateBased tables (never joining two
      designations; br-250/brp-250 joined) -> 465 families, 66 with versions; 31 table links rejected (build/families.json).
      Per station only versions of the stock stores' file prefixes (or the aircraft's own tables).
- [x] s3 `alm2/counts.py` annotate (build): option fields family / family_count / rack / rack_label, station `families`,
      sheet `families`; part rules get rack / member / group conditions (parts.add_rack_conditions, cond_holds rev 5,
      `parts_option`); validation unchanged (3231 / 3728, checked with the additions off).
- [x] s4 `python3 -m alm2 counts`: 10,500 entries, 2,565 generated, 8 not offered (plaaf_j-11/j-11a FAB-100 x4/x5 floating).
      `counts --draw AC:ST:FAM` pictures in build/report/counts/.
- [x] s5 `alm2/strip.py` + `strips`: 430 PNGs + mappings (3 aircraft without model), `strips --composite` mock-ups and
      contact sheets in build/report/strips/ looked at.
- [x] s6 FORMAT.md revision 5 (sections 1, 2, 3, 3b, 3c, 5, 8, 10, 11 regenerated by tools/format_examples.py, 12);
      old copy build/report/FORMAT_rev4.md. Tests 71 pass (test_counts, test_families, test_strip new; golden regenerated).

## Parts task (TASK_parts.md, format 2 revision 4) - COMPLETE (generator agent 2, 2026-12-02); report REPORT_parts.md
- [x] p0 inherited state (agent 1, cut off ~17:12 UTC, undocumented): new `alm2/parts.py` (facts = `python3 -m alm2 parts`, resumable, build/parts/<ac>.json for 327 aircraft; rules = parts.derive() called by build), `geo.assemble(keep_optional=True)`, cli `parts` command, build.py writes `parts` rules {name, mode, default, shown_when, hidden_when, basis, exact, default_hidden, show_with} + `parts_check` and build/parts_validation.json. Old build._parts() left unused. Its last build: 3469/3932 presets reproduced, 9 floating. Tests: 45 pass, 9 golden fail only on parts/notes (expected; regenerate golden when rules are final).
- [x] p1 game rules checked (261130): parts are only ever HIDDEN (SetActive false), never shown by any key. Hide lists read: `[WeaponSystems] <Loadout>_SubModelsToHide` (no nation), `[WeaponSystem<k><Loadout>(_<Nation>)] SubModelsToHide` for hardpoints (GetLoadoutSuffix), the system's own section via BaseSystem.LoadBaseParameters (no stock file uses that), Empty: `WeaponSystem<k>Empty` else `WeaponSystem<k>` for every k, `Cargo_<Loadout>` (unused). No SubModelsToShow-like key; stores/containers never toggle aircraft parts. `Station<j>Parent=<part>` parents the stores to that part (hidden part => invisible stores; 8 stations: raaf_f-111c/_aup). Optional-part drag: AircraftParameters -> StoreDrag.LoadoutParts reads the hide keys of the loadout from the ini. Game's own editor (AircraftEditor.RackParts) learns rack parts per station + position group, NearRadius 0.0045 u = 0.30 m.
- [x] p2 scan fix: `#!alias` chains are followed (alias of an alias; aliases inside extend/prepend files), as IniHandler.open's alias queue. Only change: spa_sh-3dv1 (helicopter, alias -> spa_sh-3d -> usn_sh-3h) now has its weapon systems. Rescanned.
- [x] p3 parts.derive() rewritten (agent-1 version kept in ~/work only): evaluation order shown_when > hidden_when > preset(base) > default; carriers (a store hangs on the part and on no fixed airframe, or Station<j>Parent) always shown_when; geometric users with majority stock evidence; candidates scored against stock (shown_when / one-store predictor / hidden_when / preset-by-loadout-key / fixed = first loadout); chain closure (rack on pylon via stock co-visibility); floating sweep forces the touching part stock shows most with the store; every stock difference gets a reason code. Build then: 86.7 % presets reproduced, 1051 differences, 9 floating (final numbers: REPORT_parts.md section 3: 86.6 %, 1,053 reason-coded differences, 7 floating).
- [x] p4 renders with rule visibility (`python3 -m alm2 render <ac> ST=OPT ... --rules`; ST=empty allowed), looked at, files build/report/looked_at/parts/: P-3C inner+outer wing loaded (Rootwing pylons shown, stores attached), A-7E TER/LAU-118 (racks shown) vs single bombs (no racks, bombs on fixed pylons), F-14A tunnel Phoenix (pallets shown) vs tunnel Sparrow (pallets hidden, as stock AirToAir), F/A-18A outer loaded / inner empty (only Outer_Wing_Pylon), mods exp_rafale_m (MICA on MicaRail; shared L+R 3xbomb rack also appears under the MICA when the other wing carries AASM) and uae_m2k-9 (tank on inner pylon, GBU-12 / MICA on their fuselage pylons). Shared L+R parts overlap stores of the other side in asymmetric picks (26k option pairs on 169 aircraft, cosmetic, not made conflicts).
- [x] p5 format revision 4 in code (alm2/__init__ FORMAT_REVISION=4): parts rules {name, mode, default, shown_when, hidden_when, basis, exact, differs, default_hidden, show_with}, parts_check.differences, sheet `stations_hash`, buoys.types[].until, buoys.stations[].parent, buoys.spare_stations, notes empty_mass_not_given / parts_geometry_stale; old build._parts removed; scan: nation sections only for hardpoint systems (as the game; no data change). Build: 430 sheets.
- [x] p6 tests: tests/test_parts.py (6 tests: pylon/rack by group, shared L+R part + stock-floating store forced, Station Parent, cosmetic vs loadout-key part, shown_when precedence, condition matching); golden digest now holds mode/default/conditions + stations_hash, regenerated (only parts/notes/hash changed). Stock-only fallback (no model / part mesh missing, 70 rules) uses a minimal station/group/option cover + mirror station. 60 tests pass.
- [x] p7 FORMAT.md revision 4: section 5 rewritten (game facts, rule fields, evaluation order, derivation, `differs` reasons, P-3C + A-7E examples, known limits), section 1 (`stations_hash`, `parts_check`), 3a (`until`, `parent`, `spare_stations`), 6 (nation variants confirmed), 8 (new note kinds), 10 (alias chains), new 10a = answers to plugin/FORMAT_REQUESTS.md 1-6, section 11 examples regenerated (revision 4). Old copy: ~/work/FORMAT_rev3.md (device home, not in the folder).
- [x] p8 REPORT_parts.md written. Resume / rerun: `python3 -m alm2 scan` -> `build` -> (`check --budget 140` until 0 left) -> `parts --budget 140` until 0 left (rebuilds the sheets) ; parts facts are only measured for aircraft with optional parts; a sheet whose facts are stale gets note `parts_geometry_stale`.

## State - phase 2 COMPLETE (2026-12-02)
- [x] step 1: package alm2/, tests/ (54 pass, 11 golden aircraft in tests/golden.json; regenerate with `python3 -m tests.golden_tools` after a deliberate change)
- [x] step 2: FORMAT.md (format 2, revision 3) with two example sheets; additions/ empty
- [x] step 3: check + overrides.json (1 waiver)
- [x] step 4: full run over 429 sheets (check VERSION 7), report + 30 renders, renders reviewed, REPORT_phase2.md
- After a game / mod update: scan -> build -> check (until "0 left") -> report. After editing overrides.json or research/limits.csv: check (fast, re-stamps) / build.
- Before finishing any later session: read plugin/FORMAT_REQUESTS.md if it exists; bump FORMAT_REVISION in alm2/__init__.py on any format change.
- Part rules: `python3 -m alm2 parts` measures (resumable), `build` derives; validation in build/parts_validation.json; look with `python3 -m alm2 render <ac> ST=OPT --rules`.

## Decisions taken while building
- ALM 1 ("Aircraft Loadout Manager", enabled as Mod70) is excluded from the layer list (config.EXCLUDED_LAYERS): its patches and generated stores are not stock.
- 22 enabled [LoadOrder] entries have no folder on disk (removed mods) and are skipped; listed in build/scan/layers.json.
- The game has no max takeoff weight key in aircraft files (checked in the 261130 decompile): the sheet field stays 0.
- Sheet station = one game station, or several alternative stations of one pylon (never co-loaded in stock, <= 0.25/0.6/1.2 m apart).
- Airframe rule: optional sub-model with most contact = the store's rack (exempt); otherwise a 75 degree carrier sector (90 for recessed carriage); see FORMAT.md.
- Icons: names of the existing loadout icon set (alm2/data/icons.txt), chosen by store type and era as in ALM 1's fallback.
- Years: alm2/data/service_years.json is the carried-over research file; base-game dates win (D1).
- Format revision 2 (main session, 2026-12-02): DateBased_ values are ONE option with a `variants` year table; station kind/role/capacity; fixed_systems.
- Format revision 3: `buoys` pool (all group positions, game units), `mass` (EmptyMass / MaxFuel with key names), takeoff limit merged from research/limits.csv.
- Prefab node scale is kept unless the ini gives a scale key (mesh.Mesh.ls); mesh cache files are base2_* / obj2_*. TASK_358: each entry carries a source stamp and per-child geometry hashes
  (base_* / obj_* files are the unused format-1 cache; 4 obj2_* files are older versions of re-published mod .obj files).

## Task 3 (2026-12-13): parallel test runner `python3 tools/run_tests.py`
- Runner: `tools/run_tests.py [--workers 4] [--timeout 165] [module ...]` (tests: tests/test_run_tests.py, 6). Full suite twice: 565 tests (559 + 6), 128 s and 104 s wall, per-test results equal to baseline_tests_v2 except `test_store_limit_rule` now passes (48 stale-count failures remain until the next build). SERIAL is empty: no test writes where another reads (only `build/test_times.json`, written by the runner).
- Per-module seconds, before = baseline v2 (modules run alone, 4 at a time, xargs -P4), after = runner run 2 (4 workers): test_ready_loaded_1212 92 -> 104; test_golden 60 -> 71; test_b52g_beam_1212 59 -> 68; test_layers_scan_build 25 -> 13; test_side_split_auto 17 -> 7; test_special_stores_3719 16 -> 10; test_special_stores_3720 16 -> 12; test_icons_3715 12 -> 25; test_racks_370 11 -> 5; test_contacts 9 -> 5; test_overlays_367 9 -> 6; test_bays_354 8 -> 6; test_sweep 7 -> 7; test_bay_layout_3713 5 -> 5; test_mirror_completion 5 -> 2; test_objcheck_376 4 -> 4; test_rack_counts_359 4 -> 4; test_charts_366 3 -> 6; test_geo 3 -> 3; all others under 3 s before and after.

## Clean-up 2026-12-13: dead code (Task 6)
Method: `vulture alm2 tools --min-confidence 60` (31 hits) checked against a whole-word index of every *.py/*.cs/*.json/*.ini/*.txt/*.csproj under _mod_dev (generated and archived folders skipped); also getattr / globals() / __dict__ / cli dispatch checked (none reaches these names). Removed only names that appear nowhere but their own definition (and a re-export line). 11 names, 45 definition lines in all (line counts below are the definition lines; blank separator lines went with them).
- alm2/carriage.py `_rule` (2 lines): no caller anywhere.
- alm2/carriage.py `sheet_rules` (8): no caller (its "build/carriage.json" output is not written by anything).
- alm2/carriage.py `signature_blob` (2): no caller.
- alm2/config.py `PAIR_TOL_M` (1): never read.
- alm2/contacts.py `carrier_depth` (20): no caller.
- alm2/contacts.py `FINE_M` (1): read only by `carrier_depth`.
- alm2/mirror.py `SKIP_KINDS` (1): never read (`SKIP_TYPES` is the live one).
- alm2/mirror.py `mirror_pairs` (3): no caller.
- alm2/scan.py `HIDE_KEYS` (1): never read.
- alm2/build_write.py `opt_id_station` (5): no caller; re-export removed from alm2/build.py (in REMOVED_DEAD of tests/test_build_split.py).
- alm2/build_special.py `SHEET_KINDS` (1): never read; re-export removed from alm2/build.py (in REMOVED_DEAD of tests/test_build_split.py).
Kept although vulture flagged them (named elsewhere): `cleared_year`, `parse_text`, `sections` (Ini method), `gpu_split_parts`, `NOT_OUTPUT` (tests); `Mesh.bounds` (called as `.bounds()` by Aircraft Loadout Editor/tools/racks); `IGNORED_SA` (same name in Aircraft Loadout Editor/tools/sp_layers.py, doubt -> keep); `CARRIER_SINK_M` (named in the contacts.py module docstring, doubt -> keep); `TEXT` (tools/xsection.py colour tuple unpack, and tests); `projected` (attribute, not a target); local variables and parameters (`dirty`, `nvt`, `stock_rows`, `layer_of`, `base_layer_cache`, `args`) are not targets.
Verified: run_tests TOTAL 578, same 48 stale-count failures as baseline v2; chunks 5 and 6 rebuilt as t6, `compare before t6`: 0 added, 0 removed, 0 changed.

## Clean-up Task 9: archive (2026-12-13)

Moved 40 review folders, `_task_archive`, `_wip_352_stopped`, `REPORT_31_gen.md`, `REPORT_parts.md`, `TASK_parts.md` and `FORMAT.md.orig` (46 items, 690.8 MB; ALM2 went from 2.23 GB to 1.55 GB) to `_mod_dev/ALM2_archive/2026-12-13/` with the same relative paths. Nothing deleted; `mv` inside the same folder, so each can be moved back. List with old locations, sizes and dates: `ALM2_archive/2026-12-13/MANIFEST.md` (copy: `review/cleanup_1213/archive_manifest.md`).
Kept (referenced as current): review/mk46_1213, sono_1213, cleanup_1213, scan203, scan204, b52g_beam, outdated_review_1213, outdated_swap_20261212, ready_loaded_1212, basecopy_20261212, hidden_removed_1212; TASK_31.md, REPORT_phase2.md.

## Clean-up 2026-12-13
Goal: faster tests, the four biggest source files split by job, dead code removed, old material archived; nothing players get changed. No version bump, no packaging. Details per task: `review/cleanup_1213/` (reports, `after_task<N>/` copies).

**Test times**
- Before: `test_charts_366` 151 s and `test_rack_counts_359` 38 s; the whole suite could not run in one command.
- After: the whole suite runs in one command, 97-128 s (runs of 97, 104, 105 and 128 s), with `python3 tools/run_tests.py`. 578 tests.

**Files split** (code moved verbatim; every old name stays importable from the old module)
- `alm2/counts.py` 2577 -> 394 lines + `counts_common` 404, `counts_fit` 424, `counts_candidates` 571, `counts_strict` 191, `counts_solver` 505, `counts_sig` 158. `Solver` keeps its name and gets its methods from mixin classes.
- `alm2/build.py` 1638 (the saved original; 1667 after Task 1 added `write_buildwide`) -> 714 lines + `build_overrides` 255, `build_special` 307, `build_notes` 236, `build_write` 194.
- `plugin/src/Core/Editor.cs` 1726 -> 490 lines + `Editor.Fuel` 432, `Editor.Bays` 503, `Editor.Picking` 322 (partial class).
- `plugin/src/Game/LoadoutView.cs` 1901 -> 657 lines + `LoadoutView.Hover` 273, `LoadoutView.Squares` 232, `LoadoutView.CloseUp` 507, `LoadoutView.Fuel` 296 (partial class).
- New split tests: `tests/test_counts_split.py`, `tests/test_build_split.py`. `tests/LoadoutTabTests.cs` now reads all LoadoutView partials (forced by the move; no assertion changed).

**Dead code removed:** see the section "Clean-up 2026-12-13: dead code (Task 6)" above (11 Python names). No C# members were removed (294 checked, none dead).

**New tools**
- `tools/run_tests.py [--workers 4] [--timeout 165] [module ...]`: runs the whole Python suite in parallel, prints per-module results and failing test ids.
- `tools/build_chunks.py run <tag> <i> <n> [--workers 4]`, then `fold <tag>`: the builder in n chunks (n = 6), one chunk per device command.
- `tools/build_manifest.py write <label> [--force]` / `compare <a> <b>`: sha256 manifest of everything the builder writes (`write` refuses an existing label without `--force`). Note: a manifest cannot tell "rewritten by this build" from "never written by any build"; that is why the 627 files above are split 580 + 47.
- `tools/counts_sample.py run <label> [--only --budget --common]` / `compare <a> <b>`: solver results for a 20-aircraft sample.
- `plugin/tools/MemberList`: lists the members of the C# files (used to show the split moved nothing).

**Final fix wave (2026-12-13, after the whole-branch review)**
- `tools/run_tests.py`: skipped and expected-failure tests are counted (per module line `skipped=<n>` and in `TOTAL ... <s> skipped ...`); `--fail-on-skip` (off by default) exits 1 on any skip; a timed-out module keeps both stdout and stderr in its log and is ERROR by a flag, not by searching the log for "TIMEOUT".
- `tools/build_manifest.py write` refuses an existing label unless `--force`.
- `tests/test_counts_split.py` and `tests/test_build_split.py` hold the original names as literal sorted lists (no longer read `review/`); `tests/test_build_chunks.py` cleans its temp dirs.
- `tools/regen_counts.py`: copy of the device-VM script `~/alm393/scripts/regen.py` (counts step with `os.remove` turned into a move to `_to_delete/`, since the synced folder forbids deletes). Use it for the counts step of the next build; it is not part of the test suite.
- Full suite after the wave: 590 tests (578 + 12 new), exactly the same 48 failing tests as `baseline_tests_v2.txt` (`FAILED_STALE_COUNTS`), **1 skipped**: `test_added_options_3720c.GeneratedSheets.test_the_sheets_carry_the_table`, reason "usn_fa-18a: rule D not applied in build/stations yet" (stale sheets; expected to run after the next counts + build). Reported only, not changed.

**Proof**
- Builder output manifest `_all` before = after = 6ccc8a04b7110d8f4a6aab2f0e084b142b899d2f5e8d769971ff0b5e97ce649e 627 files: 580 rewritten by the after build, plus 47 older leftovers in stations_merge, stations_special and excluded that no build of the clean-up wrote (byte-identical, ignored by the builder).
- Solver sample identical on 20 aircraft (21 sample files, 0 differences).
- C# tests 456 pass / 4 fail, the same 4 as the baseline. Game build: 0 warnings.

**Archive:** 46 items, 690.8 MB, moved (not deleted) to `_mod_dev/ALM2_archive/2026-12-13/` with the same relative paths; list in its `MANIFEST.md`. ALM2 went from 2.23 GB to 1.55 GB. See "Clean-up Task 9: archive" above.

**Known state**
- Stored counts are stale for 233 of 479 aircraft (`review/cleanup_1213/stale_counts.txt`), because the verification build refreshed `build/`. 48 data tests fail until the next build runs counts.
- `review/cleanup_1213/baseline_tests_v2.txt` is the reference for per-test results.
