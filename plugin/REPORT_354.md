# REPORT_354: bay clash checks (A), missing stores from the base game / Euromod Main Pack (B), S-61T mirror addition on hold (C)

State: done. Nothing is installed, and nothing was written to plugin/dist (still the installed 3.4.11, sha256 a93a59d5...). The
TASK_352 work in `_wip_352_stopped` was not used or touched.

- **Sheets:** `_mod_dev/ALM2/build/stations`, **457** sheets (456 + 1 new, see B), format 2 revision 10 (unchanged).
  - Manifest (`LC_ALL=C sha256sum *.json | sha256sum`): `0d5873552bae9e784d7d0a601e6768a477a6f0cf9deb3d2dccae321a21d75b33`.
  - A second full rebuild gives byte-identical sheets. No sheet has a `*_stale` / `*_not_computed` note.
  - **29 old sheets changed + 1 new**; the other 427 are byte-identical to the installed ones (baseline copy `~/alm354/stations_before`).
- **DLL:** `~/alm354/bin/AircraftLoadoutManager.dll` (device home), sha256 `4b00cfab77e9bfb4fdf50cc61ea796e112f447c48e26d03e2c3f8231bcbe2d91`.
  Still version 3.4.11 (no bump: the lead integrates), 0 warnings. The installed 3.4.11 DLL reads the new sheets as they are (no new
  fields), but only the new DLL respects the bay blocks in the internal stores window.
- **Tests:** generator 135 OK (11 new: `tests/test_bays_354.py`); plugin xUnit 206 OK (8 new: `tests/BayClashTests.cs`) on
  `ALM2_STATIONS` = build/stations, on the installed sheets and with no sheets.

## A. Clash checks between internal-bay positions

### Generator (`alm2/bays.py`, new step `python3 -m alm2 bays`, FORMAT 4a)
- Every store a bay position can carry is placed as the game places it: every stock option (each year-table store; containers
  with their rounds) and every non-stock count entry (each version the station takes; bay subsets included). Each placed store
  is a "piece".
- Every pair of pieces of two DIFFERENT bay positions is tested exactly: `geo.tri_contacts` (any triangle crossing), plus full
  containment. Pieces are also tested against the racks / launchers / doors that another bay position's option shows.
- Results are written like the wing relations:
  - stock option × stock option → `conflicts` row, kind `overlap` (`part` for a sub-model), enforced; unenforced with
    `a stock loadout carries both` when a stock preset carries the pair;
  - generated count entries → `clears`;
  - then `layout.fix_blocking` applies the stock baseline and mirror completion as on the wings.
- Stock baseline at piece level: a pair is no relation when every touching piece pair also touches inside a stock-carried
  combination (same placement and family). Without this, B-52G M117 subsets next to the stock M117 x9 would have been blocked.
- Stacked columns: the column rule stays. Every enforced clash between two levels of one column is between different families,
  which the column rule never combines anyway.
- Build-wide summary: `build/bay_check.json`.

### J-35 (plan_j-35, 10 positions B1-B10)
- **32 enforced rows**, exactly the lead's 32 pairs:
  - right half: B10 PL-15 vs B3 / B4 LS-6 250, B7 LS-6 500, B8 LS-6 250 / 500 / 4xGJ; B4 LS-6 250 vs B8 PL-10 / PL-15 / LS-6 500 /
    4xGJ (not B8's own LS-6 250 on 1.14, which stock Strike carries with it); B3 / B10 LS-6 250 vs B7 PL-15 / LD-8 / LS-6 500;
  - left half: the mirror, with the mirror-completed B1 / B2.
- No stock loadout carries any of them. All stock presets load unchanged and without a clash.
- The internal stores window's presets (Default / AirToAir, AirToAirIntercept, Strike, StrikeLongRange, StrikePrecision, SEAD)
  now land exactly where stock puts them. Before, the 3.4 matcher moved the bombs of Strike (5 positions) and StrikeLongRange (3).
- Example of a "+" with clears: on Strike, "+ PL-15" can only go on B7, which clears the LS-6 250 on B3 and B10. The hover
  preview names exactly those two.

### Aircraft with bay relations (22 of the 58 sheets with two or more bay positions)

| aircraft | positions | rows | enforced | stock (unenforced) | entry clears | stock presets / window presets |
|---|---|---|---|---|---|---|
| plan_j-35 | 10 | 32 | 32 | 0 | 0 | 7 / 6 |
| rcaf_cp-140_late | 16 | 135 | 122 | 13 | 0 | 14 / 8 |
| rcaf_cp-140_early | 16 | 48 | 42 | 6 | 0 | 13 / 5 |
| wp_su-27km | 6 | 43 | 34 | 9 | 0 | 14 / 8 |
| usn_f-35c / _blk4 | 6 | 28 / 28 | 17 / 18 | 11 / 10 | 24 / 30 | 11 / 7, 13 / 6 |
| rok_f35a | 6 | 18 | 10 | 8 | 7 | 9 / 7 |
| wp_ka-25 | 2 | 13 | 12 | 1 | 27 | 7 / 6 |
| rcaf_cp-107 mk1 / mk2 (6 sheets) | 32 | 30 | 4 | 26 | 0 | 9 / 7 |
| usaf_b-52g | 3 | 5 | 3 (1 `part`) | 2 | 121 | 2 / 2 |
| usn_p-8a, raaf_p8 | 5 | 4 | 2 | 2 | 0 | 5 / 2, 4 / 2 |
| plan_y-8fq, plan_y-9fq | 10 | 2 | 2 | 0 | 0 | 4 / 3 |
| mm_br1150, wp_ka-29, wp_su-47k | 9 / 3 / 6 | 3 / 1 / 3 | 0 | all | 0 | - |

- Totals: 549 rows (322 enforced) and 209 entry clears.
- What the blocks are:
  - CP-140: the mod's depth-charge stations pass through the Mk 46 / bomb columns.
  - B-52G: Mk 84 (fore / aft 2x2 racks) vs the middle M117 3x3 rack.
  - F-35C: AIM-120 / AIM-424 / JSM / GBU-31 vs the upper GBU-53 positions B1 / B2.
- The 36 bay sheets with no relation are unchanged: P-3 family, EP-140B, A400M, S-2 / S-3, Nimrod, P-2H, V-19A, F-35A / B, B-52D,
  PS-1, P-42.
- Bay sheets with only one bay position (Tu-142, Il-38, H-6, Tu-16 ...) need no check.
- Stock presets, checked by tests on every sheet with relations:
  - every stock preset loads without a clash;
  - every internal-stores preset lands on the same game stations with the same stores and counts as stock, except presets that
    break the column rule (CP-107 ASWLongRange, CP-140 ASWHunter), which load as before;
  - `parts_check` (presets reproduced) is unchanged on all 22 sheets. The 22 sheets changed only in `conflicts` / `blocking` / clears.

### Plugin (only on sheets with bay relations; elsewhere the 3.4 matcher is unchanged)
- `BayMatch.Allocate` takes optional `clash` / `prefer` arguments, so automatic allocation never puts two blocking stores together.
- A column whose levels would block each other cannot take that store.
- Loaded stores stay where they are when they can, and stock presets land where stock puts them.
- `Editor.BayAdd` is the "+" of the Add list and of a loaded line:
  - it goes where it fits, or re-deals without losing a store;
  - otherwise it goes on the free position whose clashing stores are fewest, and clears them ("Cleared B3, B10 (overlap).");
  - it is refused only when no free position takes it.
- `Editor.SideClears` now sees bay clears: moved stores are not counted as clears.
- Internal stores window:
  - hover over "+" → red crosshatch on the map cells it would empty, the footer reads "+1 PL-15 — clears B3, B10", and the row's
    Bay square is hatched too;
  - a free cell that every store would clash with is drawn grey-hatched, with "blocked by ..." in its tooltip;
  - the Add list says "clears" instead of "no room" when a clear makes room.
- `Editor.Notes` names clashing bay picks of an old saved loadout.
- Mirror behaviour is unchanged (bay stations have no mirror pick).
- **Existing test changed:** `Rev7.Generated_cp140_mixed_bay_writes_every_position`. Its mix (4 Mk 46 + 8 depth charges + 2 Mk 82)
  now clashes. With the new sheets it uses 4 depth charges and checks that 8 are refused; with older sheets it is unchanged.

## B. Missing stores → base game, then Euromod - Main Pack

### Generator
- New module `alm2/substitute.py`, step `python3 -m alm2 substitutes` (`scan` also runs it). Output: `build/scan/substitutes.json`.
- A plain value whose file no layer has is replaced in ALM's options and ALM's copy of the stock preset. The base game is searched
  first, then the Main Pack, by designation and weapon type:
  - type comes from a name marker, the same loadout section, the station's other loadouts, or the loadout name;
  - when candidates of several types exist, every reference must agree on one type;
  - ship / ASROC forms are excluded and `_air` forms preferred.
- Option fields `substituted_from` / `substitute_layer`, note `ammunition_substituted`. The rest of the weapon system now loads in
  ALM's copy.
- `DateBased_` entries are not substituted (the game resolves the key itself).
- `stores.json` needed no new records: every substitute was already carried by some aircraft.

### Every missing store reference

| missing file | aircraft | references | result |
|---|---|---|---|
| `br_mk_11` | rok_mk99, rok_mk99_a | 4 | rn_dc_mk11 (base game, airdepthcharge) - used on rok_mk99, rok_mk99_a |
| `f16_agm-154c` | rok_kf16 | 2 | not resolved: no AGM-154 weapon in the base game or Euromod - Main Pack |
| `f16_agm-158b-2` | rok_kf16 | 2 | not resolved: no AGM-158 weapon in the base game or Euromod - Main Pack |
| `f16_agm-158c-3` | rok_kf16 | 2 | not resolved: no AGM-158 weapon in the base game or Euromod - Main Pack |
| `f16_anaaq-33` | rok_kf16 | 15 | not resolved: no ANAAQ-33 weapon in the base game or Euromod - Main Pack |
| `f16_gbu-31` | rok_kf16 | 6 | not resolved: no GBU-31 weapon in the base game or Euromod - Main Pack |
| `f16_gbu-32` | rok_kf16 | 6 | not resolved: no GBU-32 weapon in the base game or Euromod - Main Pack |
| `f16_gbu-39_quad` | rok_kf16 | 2 | not resolved: no GBU-39 weapon in the base game or Euromod - Main Pack |
| `f16_gbu-53_quad` | rok_kf16 | 2 | not resolved: no GBU-53 weapon in the base game or Euromod - Main Pack |
| `fr_shehab_pod` | uae_m2k-9, uae_m2k-9_dad | 4 | not resolved: no designation in the name (not a weapon name: tanks, pods, sensors are never substituted) |
| `fr_sonoflash` | fr_nh90 | 4 | not resolved: no designation in the name (not a weapon name: tanks, pods, sensors are never substituted) |
| `gre_mk_54` | gre_ab212, gre_hu_16b | 4 | usn_mk54_air (Euromod - Main Pack, torpedo) - used on gre_ab212, gre_hu_16b |
| `idaf_python5` | ch_f-16_mlu | 22 | not resolved: no PYTHON-5 weapon in the base game or Euromod - Main Pack |
| `ods_aim-9m` | usaf_f-16c_blk40 | 10 | usn_aim-9m (base game, missile/aam) - used on usaf_f-16c_blk40 |
| `ods_alq-131` | usaf_f-16c_blk40 | 5 | not resolved: no ALQ-131 weapon in the base game or Euromod - Main Pack |
| `ods_lau117_agm65d` | usaf_f-16c_blk40 | 2 | not resolved: no LAU-117 weapon in the base game or Euromod - Main Pack |
| `ods_lau34_agm45` | usaf_f-16c_blk40 | 2 | not resolved: no LAU-34 weapon in the base game or Euromod - Main Pack |
| `ods_lau7_aim9m` | usaf_f-16c_blk40 | 2 | not resolved: no LAU-7 weapon in the base game or Euromod - Main Pack |
| `ods_tank_300_f-16` | usaf_f-16c_blk40 | 2 | not resolved: no TANK-300 weapon in the base game or Euromod - Main Pack |
| `ods_tank_370_f-16` | usaf_f-16c_blk40 | 8 | not resolved: no TANK-370 weapon in the base game or Euromod - Main Pack |
| `ods_ter_mk82_3` | usaf_f-16c_blk40 | 4 | not resolved: no designation in the name (not a weapon name: tanks, pods, sensors are never substituted) |
| `pla_1400l_ft_icm` | plaaf_j-8e | 1 | not resolved: no designation in the name (not a weapon name: tanks, pods, sensors are never substituted) |
| `pla_800l_ft_icm` | plaaf_j-8e | 2 | not resolved: no designation in the name (not a weapon name: tanks, pods, sensors are never substituted) |
| `plaaf_yj-91` | plaaf_j-16d | 2 | not resolved: no YJ-91 weapon in the base game or Euromod - Main Pack |
| `rn_as11` | fr_sa-319 | 2 | fr_as11 (base game, missile/asm) - used on fr_sa-319 |
| `us_gbu-31v3` | rok_kf16 | 2 | not resolved: no GBU-31 weapon in the base game or Euromod - Main Pack |
| `usa_lau-3a` | raac_ah_mk_1 | 4 | usn_lau-3a (base game, rocketpod) - used on raac_ah_mk_1 |
| `usaf_aim-120d` | ch_f-16, rok_f15k, rok_kf16 | 68 | not resolved: no AIM-120 weapon in the base game or Euromod - Main Pack |
| `usaf_alq-184` | ch_f-16, ch_f-16_mlu, rok_kf16 | 4 | not resolved: no ALQ-184 weapon in the base game or Euromod - Main Pack |
| `usaf_anasq-213` | rok_kf16 | 4 | not resolved: no ANASQ-213 weapon in the base game or Euromod - Main Pack |
| `usaf_gbu-54_double` | rok_kf16 | 2 | not resolved: no GBU-54 weapon in the base game or Euromod - Main Pack |
| `usaf_litening` | ch_f-16, ch_f-16_mlu | 14 | not resolved: no designation in the name (not a weapon name: tanks, pods, sensors are never substituted) |
| `usaf_tank_300_f16` | ch_f-16, ch_f-16_mlu, rok_kf16 | 43 | not resolved: no TANK-300 weapon in the base game or Euromod - Main Pack |
| `usaf_tank_370_f16` | ch_f-16, ch_f-16_mlu, rok_kf16 | 54 | not resolved: no TANK-370 weapon in the base game or Euromod - Main Pack |
| `usaf_tank_600_f16` | ch_f-16, ch_f-16_mlu, rok_kf16 | 12 | not resolved: no TANK-600 weapon in the base game or Euromod - Main Pack |
| `usn_agm-88` | rok_kf16 | 6 | usn_agm-88a (base game, missile/asm) - not reached on rok_kf16 (after an unresolved missing file in the same weapon system) |

### Sheets changed by B
- gre_ab212: ASW now loads Mk 54 on 1.1 / 1.2; presets reproduced 5/6 → 6/6.
- gre_hu_16b: ASWKiller loads stations 1-4 + buoys; 6/8 → 7/8.
- fr_sa-319: +2 stations with AS.11 for CAS.
- raac_ah_mk_1: 5/7 → 7/7.
- rok_mk99 / rok_mk99_a: ASWBomb loads Mk 11 depth charges; 6/9 → 7/9.
- **usaf_f-16c_blk40 (Euromod-South Korea Navy) gets its first sheet:** AIM-9M wingtips + Mk 84 (StrikeHeavy). Its other ODS stores
  stay missing.
  - Its 3D model (`f-16c_blk40.obj`) is also in no layer, so it probably cannot spawn in game. The sheet is harmless but useless
    until that mod's dependency is installed.
  - Left in on purpose (the generic rule). Exclude it if you prefer.

### Plugin (B.2)
- New hook `Rules.Installed`, set to `InstalledStores.Has`, which uses the game's own `Utils.openIniFile("/ammunition", ...)`,
  cached per ini-cache version.
- A version or option whose file the running game lacks gets "not installed" and is refused.
- The close-up's version list and the internal stores window's Add list leave such versions out.

## C. S-61T mirror addition on hold
- New `overrides.json` kind `mirror_exclude`, entry `ara_s-61t` target `1.2`, reason "user: on hold, revisit after this batch".
- `mirror.complete` skips it and lists the reason in `build/mirror_completion.json`.
- The S-61T sheet is back to its pre-TASK_350 stations (`stations_hash` 1bc7d8a99bbf1abf). Saved loadouts from before TASK_350
  match again; any saved with the right stub-wing torpedo lose that pick.
- The J-35 and Z-9F mirror additions stay.

## Sheets changed (29 + 1 new)
- **A, bay relations (22):** mm_br1150, plan_j-35, plan_y-8fq, plan_y-9fq, raaf_p8, rcaf_cp-107_mk1(_early/_late),
  rcaf_cp-107_mk2(_early/_late), rcaf_cp-140_early, rcaf_cp-140_late, rok_f35a, usaf_b-52g, usn_f-35c, usn_f-35c_blk4, usn_p-8a,
  wp_ka-25, wp_ka-29, wp_su-27km, wp_su-47k.
- **B (6):** fr_sa-319, gre_ab212, gre_hu_16b, raac_ah_mk_1, rok_mk99, rok_mk99_a. **New:** usaf_f-16c_blk40.
- **C (1):** ara_s-61t.
- `stations_hash` changes only on the B and C sheets (except raac_ah_mk_1, whose substitute option already existed).

## Check in game (with the new DLL and sheets)
1. **J-35, internal stores window:**
   - Strike preset: bombs on B3 / B4 / B10 / B8, missiles on B5 / B9 / B6, exactly as the stock loadout.
   - Hover "+" on PL-15: B3 and B10 are red-hatched, and the footer says "clears B3, B10". Click: PL-15 on B7, both LS-6 gone.
   - B1 / B2 (left-half bomb positions) show grey-hatched (blocked) while the left half carries missiles (B5 / B6 / B9).
   - "+ LS-6 250" on an AirToAir load goes on B3 and clears the two PL-15 of that half (B7, B10) only.
2. **CP-140 (late):** 4 Mk 46 + 2 Mk 82 leave room for only 4 depth charges. The Add list says "clears" for more.
3. **F-35C:** AIM-120 on B1 / B2 vs GBU-31 / JSM on B5 / B6 are blocked; stock presets load as before.
   - Note the stock asymmetry: Strike carries the left lower AIM-120 (B3) with the GBU-31 (B5) but leaves the right one (B4) empty.
     So B4 + B6 GBU-31 is blocked, while B3 + B5 stays allowed (stock-carried).
4. **B-52G:** Mk 84 fore / aft and M117 in the middle are blocked against each other. M117 x9 on all three positions (StrikeHeavy)
   still loads.
5. **Hellenic Navy:**
   - AB-212 ASW and HU-16B ASWKiller custom/stock copies carry Mk 54 torpedoes (Main Pack `usn_mk54_air`), never the Mk 54 depth
     charge.
   - The game's own stock ASW loadouts still stop at the missing file: only ALM's copy is fixed.
6. **Log:** "Store X is not in the running game" lines if a sheet names a store you do not have. Those versions must be absent from
   the close-up and the Add list.
7. **S-61T:** no right stub-wing torpedo station any more.

## Notes
- The `as-11` weapon family (pre-existing) joins the Nord AS.11 (`fr_as11`) and the Soviet "AS-11" Kh-58 (`wp_as-11`) by designation.
  Station versions are still prefix-limited, so the fr_sa-319 only offers `fr_as11`.
- The internal stores window code is built and compiles but is untested in game, including the hatch on 24×12 cells and the footer
  text at 540 px.
- Scripts are in the device home `~/alm354/scripts`:
  - `runq.py` / `pbuild.py` / `fold.py`: parallel full build in chunks, which also folds `build/bay_check.json`;
  - `pstep.py`: check / counts / contacts / bays / strips without the trailing build;
  - `trybays.py` / `trybuild.py`: build into `~/alm354/try`.
