# REPORT_352: racks - one station per pylon, store + count, automatic pylon / adapter / TER / MER

State: done. Nothing is installed, `plugin/dist` is untouched and the version is not bumped (the lead integrates). The parked first
attempt (`_wip_352_stopped`) was read for its research only. All code is re-implemented on the current base (3.4.13 + 456 sheets).

**Outputs (device home)**
- Step 0 sheets: `~/alm352/step0_stations` (manifest `3ac4b18c...`), diff list `~/alm352/step0_CHANGES.txt`. Already sent to the lead.
- Final sheets: `~/alm352/stations` = `_mod_dev/ALM2/build/stations`.
  - 456 sheets, format revision **11**.
  - Manifest (`LC_ALL=C sha256sum *.json | sha256sum`): `31a03900bb25f78153a1f76fa1338b7dda9c9d5411178ccde680975e8b814725`.
  - Two full builds gave the same bytes (`9e94298b...`). The only change after them is the mm_av-8b_plus rocket-pod preset fix; rebuilding that sheet gives the same bytes again.
  - Strips are unchanged.
  - `build/stations_merge/` is generator-internal. Do not install it.
- DLL: `~/alm352/bin/AircraftLoadoutManager.dll`, sha256 `fd5f7447...385f1e4d`, 0 warnings.
- Baselines: `~/alm352/stations_before` (= installed `ab0e54b3`), `~/alm352/build_before`, `~/alm352/orig`.

## Step 0 (bay review LIFT decisions + rescan)
- **Overrides:** new `overrides.json` kind `bay_conflict` (`bays.apply_lifts`); `layout.fix_blocking` never re-adds a lifted row as the mirror of the other side. There are 19 entries, written unenforced with the reason "user: lifted in the bomb bay clash review, 2026-12-05":
  - plan_j-35 G5: 4
  - rcaf_cp-140_late C3: 6
  - wp_su-27km S2: 4
  - usn_f-35c F3: 1
  - usn_p-8a P1: 2
  - raaf_p8 P1: 2
- **`scan`:**
  - The Euromod Main Pack Meteor moved to its new model on 12 sheets. check, parts, counts and contacts were re-measured. Geometry changes are report-only: rok_kf21 ok -> close, spa_ef2000 close -> hit.
  - Three RNN sheets changed only in their layer title.
- **Total:** 21 sheets changed.

## Generator
- **`research/carriage.json` + `alm2/carriage.py`** decide how ONE store hangs on each pylon.
  - Research rules first, then the stock default:
    - direct when stock hangs a single bomb directly on that station;
    - otherwise one bomb on the bomb rack stock uses there: the station's own TER / MER group at its bottom position, else its own stock rack container, else the base-game rack.
  - A helicopter's `TERAGM114` missile launcher is not treated as a bomb rack.
  - Every count entry gets `carriage` (pylon / TER / MER / rack / bay).
  - The USAF F-4 count-1 entries get an `adapter` sub-entry (`group` GBU10, `when` = the pylon's rail stations).
- **`alm2/counts.py`:** count 1 is chosen by that mode. A carriage element enters the signature only where it changes count 1, so only 40 aircraft were recomputed.
- **`alm2/racks.py`** folds the AV-8B+ TER positions (game stations 18-29) into their pylons (FORMAT 3d):
  - `build` keeps the unmerged sheet in `build/stations_merge` for the steps.
  - **Per sheet:** 12 stations become 4 pylons: L1/R1 (inner) and L2/R2 (mid). The row is now `L3 L2 L1 C2 C1 R1 R2 R3`.
  - **Count entries:**
    - count 1 = the pylon's own single (BRU-36, no TER);
    - count 2 = the shoulders;
    - count 3 = all three positions;
    - each is an in-memory group on the pylon's own game station, at exactly the stock positions.
  - **Stock presets become pick codes** (Strike: `@mk-82|usn_mk-82|3`). Every preset gives the same part visibility as before the merge: usmc 10/15 and mm 11/14 reproduced, as before.
- **`FORMAT.md`** (revision 11): sections 2, 3c, 3d (new), 4a and 6. `PROGRESS.md` is updated.

**Sheets changed against the installed set:**
- 38 have real changes.
- 418 change only the revision number and the new `carriage` label.

The 38:
- ara_dagger, ara_pucara
- ch_f-5e, ch_mirage_vc, fr_mirage_iii
- gre_f-4e, iaf_f-4e_kurnass, iriaf_f-4d, iriaf_f-4e, rok_f4e, spa_f-4c, usaf_f-4d, usaf_f-4e, usn_f-4j
- idf_a-4h, idn_a-4e, ran_a-4au_new, usn_a-4e, usn_a-4f
- mm_av-8b_plus, usmc_av-8b+
- plaaf_h-6j, plaaf_h-6k_early, plaaf_h-6k_late, plaaf_h-6n
- plaaf_j-16, plaaf_j-8b / e / f, plan_sh-5
- rcaf_cf-18, rcaf_cp-140_late, rcaf_ep-140b
- rok_f5e, usaf_f-5e
- usaf_b-52d, usaf_c-130, usn_s-3b

Other notes:
- 131 count-1 entries changed. No offered count was lost or gained.
- Inventory: 102 sheets have rack counts above 1, on 417 stations.
- How count 1 is decided, per station:
  - stock direct: 958
  - stock, no bomb rack: 177
  - stock, one bomb on its rack: 81 (95 entries: 35 TER, 60 MER)
  - research: 36

## Pylons whose single-store rule comes from research (not stock)

| aircraft | pylons | rule |
|---|---|---|
| usaf_f-4e, usaf_f-4d, rok_f4e, iriaf_f-4e, iriaf_f-4d, gre_f-4e | L4 / R4 (1.3 / 1.4) | direct on the MAU-12 (MAU-12 shown); adapter (GBU10, MAU-12_Adapter) while the AIM-9 rails W1S10 / W1S12 (or W1S11 / W1S13) are loaded; TER as stock |
| spa_f-4c, iaf_f-4e_kurnass (1.5 / 1.7) | L4 / R4 | direct only: the model shows its adapter with every store, so there is no separate adapter position |
| usn_f-4j | L4 / R4 | one bomb on a TER (bottom station), at most 3, no MER; the stock StrikeLongRange direct Mk 83 is kept as stock has it |
| usmc_av-8b+, mm_av-8b_plus, spa_av-8b_plus, spa_av-8b | every wing pylon | direct on the BRU-36; ITER 2 = shoulders, 3 = all |

## Plugin (`src/Core/Families.cs`, `Picking.cs`, `Editor.cs`, `CloseUp.cs`, `Sheet.cs`, `src/Game/LoadoutView.cs`)
- **Sheet reading:**
  - `CountEntry` reads `carriage`, `adapter`, `when` and `rack_positions`.
  - Preset picks may be pick codes.
- **Adapter:**
  - The pick code `@family|version|1|a` marks a single on the adapter.
  - `Editor.NormalizeCarriage` sets or drops the flag whenever a rail station is loaded or emptied, before the clears are worked out. So a loaded rail never clears the bomb, and the bomb never clears the rail. The status line says "moved to the adapter".
  - The hover preview and the cross-out do not count that move as a clear.
- **Store and count:**
  - A version button of a bomb family loads ONE store. Picking the same family again keeps the count.
  - `StepCount` / `CountSteps` drive the count. Mirror copies store and count; each side picks its own carriage.
- **Close-up count row:** "Count [−] ×N [+]" plus the carriage ("on the pylon", "on the adapter", "TER", "MER"), and a "(TER)" note in the Loaded line.
  - The +/− buttons are TASK_355 pick controls: hover hatch, crossed out when a step would empty another station, a single click explains, a double-click or Replace applies.

## Tests
- **Generator: 166 OK.** New: `test_bay_lift_352` (4) and `test_carriage_352` (8). Adapted: `test_bays_354` J-35 and the `test_layout` AV-8B+ row.
- **Plugin: 244 OK**, run three ways: on the new sheets, on the installed sheets and with no sheets.
  - New: `RackCarriageTests` (10):
    - AV-8B+ merged TER pylon counts 1-3, with one game station written per pylon;
    - USAF F-4 inboard single direct, then on the adapter with AIM-9s;
    - USN F-4 single bomb on a TER;
    - one store type per rack;
    - stepper cross-out with single / double-click / Replace;
    - mirror copies store and count;
    - a sweep over all sheets: 417 steppers, 4,548 steps, preview equals click every time.
  - Adapted: BayClashTests J-35 B1, CoreTests (code picks), Rev7 row, SideSplitTests AV-8B+.

## Check in game
1. **AV-8B+:**
   - L1 Mk 82: ×1 hangs on the pylon with no TER. + gives the TER shoulders, + again all three.
   - The right wing follows while Mirror is on.
   - Stock Strike looks as before.
2. **F-4E:**
   - Inboard Mk 82 ×1 sits on the MAU-12.
   - Load a Sidewinder on L5: the bomb drops to the adapter and the status line says so. Empty the rails: it goes back.
   - With Sidewinders loaded, + to ×2 (TER) is crossed out, naming the AIM-9. A double-click clears them.
3. **F-4J:** inboard ×1 shows a TER carrying one bomb on its bottom station.
4. **Look:** the count row at 980 x 660 and at 540 x 340, and the amber "on the adapter" text.
5. **Old loadouts:** saved AV-8B+ loadouts that used the old per-position stations no longer load (accepted).

## Open questions
1. Bomb families whose stock maximum on a TER-capable pylon is 1 (F-4J Mk 83, AV-8B+ GBU-12 on the outer TER bottom) keep that cap. Should a TER pylon offer 2-3 of every bomb it carries?
2. The stock F-4E TER hangs on the MAU-12_Adapter (stock shows it). Generated TERs follow stock, although research says "TER mounts without an adapter". Hide the adapter for generated TERs?
3. Kurnass and Spanish F-4C: no adapter position in the model, so their singles are direct only. OK?
4. 81 stock-rule pylons now hang one bomb on their TER / MER: A-4, Mirage III/5, H-6, B-52D, C-130, S-3B, CP-140 and others. Confirm that this is wanted on non-US types too, e.g. the H-6 own-MER single.
