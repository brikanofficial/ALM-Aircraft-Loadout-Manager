# REPORT_353: side split rollout (A), one-sided part rules (B), 23 new aircraft (C)

State: done. Nothing is installed, and nothing was written to plugin/dist. TASK_352 work was not used.

**Sheets:** `_mod_dev/ALM2/build/stations`, 456 sheets at format revision 10 (433 old + 23 new).
- Manifest (`LC_ALL=C sha256sum *.json | sha256sum`): `9cdad02862ede508d8e5ae32c9531bb936e36d1bfdeec2348459b998d291f801`.
- A second full rebuild gives byte-identical sheets.
- Baseline copies are in the device home: `~/alm353/stations_before` (= installed sheets, e594f663) and `~/alm353/build_before`.

**DLL (optional):** `~/alm353/bin/AircraftLoadoutManager.dll`, sha256 `e5126478fe19a779c5f875952738bcfccf7a69835044a3ee6b43d938dbbff160`.
- Still version 3.4.10, 0 warnings. The lead integrates.
- The installed 3.4.10 DLL already reads `split.by "side"`, so the new sheets also work with it.
- The rebuilt DLL only adds two robustness changes:
  - `SplitRules.Shown`: a split part whose rule is not pure shown_when never loses a half while the part is visible.
  - `PalletSplit`: the plan is built once per aircraft, and each split part is done once (~190 sheets now have split parts).

**Tests:**
- Generator: 124 OK (10 new in `tests/test_side_split_auto.py`).
- Plugin xUnit: 198 OK (2 new in `tests/SideSplitTests.cs`), on build/stations (`ALM2_STATIONS`) and on the installed sheets.

## What changed in the generator
- **`alm2/split.py`:** the hand list is gone.
  - `part_sides` / `side_class` classify every optional part by its islands in the aircraft frame: clean, one_sided, placed_both or no_geometry.
  - `split_sides(names=None)` measures every clean part per half.
  - `side_mesh_record` finds the mesh the way the geometry code does (the aircraft's prefab, else MeshFolder + RootMesh). It requires that LOD0's mesh-local halves match the aircraft-frame halves. It refuses mirroring node scales and base-game meshes with an unknown readability flag. It can take a donor from any aircraft.
- **`alm2/parts.py`** (facts version 3):
  - Facts carry `part_sides` and per-half distances for every clean part.
  - `derive` drops other-wing entries of one-sided parts (B) and reports them as `wrong_wing`.
- **`alm2/build.py` `_side_split_into_sheet`:** decides per part, using the 5 conditions in FORMAT 5 ("Which parts are split per side").
- **`check.py` / `contacts.py`:** split the parts that the sheet splits. Their signatures change only for those sheets. An option added by mirror completion is checked with its source's side swapped.
- **Docs:** FORMAT.md section 5 (two new paragraphs), section 1 and section 8 (`split_not_applied` reasons).
- **Machine-readable lists:** `build/report/side_split_353.json`.

## A. Side split
Of the lead's 762 clean candidates (229 aircraft), **649 are split (166 aircraft)** and 113 are not.
- The 113 are all base-game meshes that the game keeps without a CPU copy and for which no readable identical copy exists.
- No candidate failed the other checks:
  - rule mode;
  - own stores carried by their own half;
  - nothing touches the other half;
  - LOD / frame agreement.
- The new sheets add 47 split parts.
- With the AV-8B+ (unchanged), **709 parts on 191 sheets** are split.

| kind (by name) | mod OBJ | readable | donor | not splittable | total |
|---|---|---|---|---|---|
| pylon | 318 | 32 | 4 | 95 | 449 |
| rack | 43 | 0 | 0 | 1 | 44 |
| rail / launcher | 206 | 7 | 0 | 9 | 222 |
| adapter | 0 | 7 | 13 | 3 | 23 |
| other (stub wings, outriggers, ECM, cover caps ...) | 19 | 0 | 0 | 5 | 24 |
| **total (old sheets)** | **586** | **46** | **17** | **113** | **762** |

Examples:
- am_f104g `Rail_wingtips` / `Wing_pylons` (L W1S1 / W1S7, R W1S2 / W1S8).
- usn_fa-18c(n) `pyl_aa_1`, `pyl_ag`, `pyl_ag_outer`.
- usn_fa-18d `pyl_aa_1`: L half W1S3 + W1S9 + W1S11 (the mirror-completed composite rack), R half W1S4 + W1S10 + W1S12.
- P-3 `Rootwing_pylons_inner/outer`.
- Tornado IDS `TSC_front/rear`.
- Mirage 2000-5F `pyl_outer_2`, `pyl_inneer`, `pyl_aam_center`.
- usn_mh-60s `Short_Wing`.
- iriaf_f-4d `MAU-12_LAU-7`, by donor from iaf_f-4e_kurnass.

Validation:
- For every split part, every store that hangs on the part hangs on its own half, and nothing touches the other half (`parts_check.split_sides`).
- Stock presets are unchanged: `presets_reproduced` / `differences` are identical on every sheet without a B change. Plugin test: every stock preset that the editor reproduces, on every split sheet, gives an empty `SplitShown`.
- Plugin test: one store on any half's station shows only that wing's half (a centreline station shows both).
- Geometry check: no airframe status changed on the 168 re-checked sheets, and `floating` did not change anywhere. `carrier_part` now names the half (`Rail_wingtips#L`), as on the AV-8B+.
- Contacts: no conflict row was added, removed or changed in enforcement; only sampled `depth_m` values moved, by up to 13 mm, on 5 sheets (Tornado IDS x2, Spain F-4C, Su-30M / MKK).

## B. One-sided parts with other-wing rules
Rule (in `parts.derive`, generic): take a part whose islands all lie on one side, placed parts included. If its show set names stations of both wings, the other wing's entries are dropped, unless that store hangs on the part (within 5 cm, carried by it in the floating sweep, or parented to it).

Result:
- Exactly the lead's 59 one-sided candidates on 26 sheets are affected.
- 122 entries were dropped. None was kept by geometry: no other-wing store touches any of these parts.
- The full list is in section B below.
- The task's example is fixed: usn_fa-18c(n) `BRU_55_Left` is no longer shown by Right 3's (W1S4) AGM-65F.

Effects:
- Stock-preset validation changes only on spa_f-18a / spa_f-18m: SEAD stock shows `LAU-118_inner_right` with a HARM only on the left (now `stock_shows_unused`; the stock loadout itself still plays as the game defines it).
- Counts recomputed on the B sheets (count entries' `parts` lists).
- spa_mirage_iii has 6 more count clears.
- `blocking.mirror_added` changed: spa_mirage_iii 9 -> 3, usaf_f-4d 1 -> 0.
- The plugin MirrorTests (symmetric blocking) pass.

Notes:
- Some mods name parts the other way round from their geometry: rcaf_ef-188b `AAM_Rail_Outer_Left` and usn_fa-18a `AAM_TwinRail_Outer_Left` sit at +x (the right side, as ALM sees stations). The rule goes by geometry, not names.
- Check usn_mh-60s `30mm_M230`: the left gun mount is no longer shown by right-side Hellfire / rocket loads.

## C. New aircraft (23)
Scan: 107 layers (was 98), 568 aircraft (+23), 8 new stores.
- No existing aircraft or store record changed.
- One layer moved in the load order (workshop:3841898039, data identical).
- A build on the new scan, before A/B, left all 433 old sheets byte-identical.

Pipeline for the 23: build, check, parts, counts, contacts, strips (23 pictures), then build. Mirror completion, layout and icons ran as for every sheet. None of the 23 has a stale or missing step, and every listed version is offered at some count.

| aircraft | layer | stations (row) | options | presets reproduced | notes |
|---|---|---|---|---|---|
| raf_hunter_fga9, chi_hunter_fga71, ind_hunter_f56, irq_hunter_fga59, jor_hunter_fga73, kuw_hunter_fga57, sin_hunter_fga74, sui_hunter_f58, rn_hunter_ga11 | Hawker Hunter pack | 4 (L2 L1 R1 R2) | 10-22 | all | inner 230 gal / outer 100 gal tanks, SNEB, 1000 lb; `Pylons_inner` / `Pylons_outer` split per side |
| raf_hunter_t7, chi_hunter_t72, ind_hunter_t66, irq_hunter_t69, jor_hunter_t66b, kuw_hunter_t67, rn_hunter_t8, sin_hunter_t75, sui_hunter_t68 | Hawker Hunter pack | 4 (L2 L1 R1 R2) | 10 | all | trainers; pylons split per side |
| gre_f-4e | Euromod-Hellenic Navy | 14 (L6 L4 L2 L1 C1 C2 R1 R2 R4 R6) | 22 | 7/8 | `MAU-12`, `MAU-12_Adapter` split by donor (iaf_f-4e_kurnass); `MAU-12_LAU-7` not readable; AIM-7E fuselage wells "close" (as on other F-4Es); 15 enforced conflicts |
| gre_f-84, gre_rf-84 | Euromod-Hellenic Navy | 8 / 4 | 20 / 4 | 10/11, 3/4 | Ferry shows the pylons with nothing on them (stock) |
| gre_ab212 | Euromod-Hellenic Navy | 2 (L1 R1), helicopter | 6 | 5/6 | **mod bug:** ASW loadout names `ammunition/gre_mk_54.ini`, which no enabled layer has - the game stops loading that weapon system (notes `missing_ammunition`, `station_not_loaded`) |
| gre_hu_16b | Euromod-Hellenic Navy | 7 (L3 L2 L1 Buoys R1 R2 R3) | 9 | 6/8 | same missing `gre_mk_54` in ASWKiller (4 stations not loaded there); buoy pool |

All 23 have `max_takeoff_weight_kg` 0 because research/limits.csv has no rows for them: no take-off limit is enforced until it gets them.

## Sheets changed
- 232 of the 433 old sheets changed, and the 23 new ones were added.
  - 145: split only.
  - 18: split + B.
  - 3: split + a not-splittable note.
  - 56: only a `split_not_applied` note (base mesh not readable).
  - 7: B + note.
  - 1: B only.
  - 2: AV-8B+ (only the order of `parts_check.split_sides` changed).
- `stations_hash` is unchanged everywhere: saved loadouts keep their ids.

## Check in game
1. **Mod aircraft with split pylons** (e.g. F-104G, Mirage 2000-5F, J-16, Hunter FGA.9):
   - load one wing in a custom loadout: only that wing's pylon or rail shows;
   - load both wings: both show;
   - a stock loadout looks as before.
2. **Base-game split meshes** (readable: e.g. usn_p-3c `Rootwing_pylons_*` / `IRM_rails`, usn_f-4j `Outer_Wing_Pylon`, MiG-17 pylons; donor: iriaf_f-4d, gre_f-4e MAU-12): same check. Look in the log for `split into 2 halves` versus `stays whole`. The OBJ path is untested in game; if mod OBJ meshes are not CPU-readable, the log says `is not readable ... stays whole` once per mesh.
3. **usn_fa-18c(n):** a BRU-55 load on the right only shows no left BRU-55.
4. **usn_mh-60s:** right-side Hellfires no longer show the left 30 mm mount.
5. **New aircraft:** check the Hunter and Hellenic aircraft rows. AB-212 / HU-16B ASW loadouts have a store file missing in the mod itself.

## Lists
### A3. Not splittable (base-game mesh not CPU-readable, no readable identical copy) - 113 parts, left whole with note `split_not_applied`

ara_a-4p: `Inner_Pylons`; ara_a-4q: `Inner_Pylons`; ara_dagger: `Inner_Pylons`, `Outer_Pylons`; ara_p-95: `Pylons_Inner`, `Pylons_Outer`; ch_canberra: `Pylons`; ch_f-5e: `Inner_Pylons`, `Outer_Pylons`; ch_mirage_v_pantera: `Inner_Pylons`, `Outer_Pylons`; ch_mirage_vc: `Inner_Pylons`, `Outer_Pylons`; ch_mirage_vfc: `Inner_Pylons`, `Outer_Pylons`; fab_c-95: `Pylons_Inner`, `Pylons_Outer`; fr_alouette_ii: `Pylons`, `Pylons_AS12`; fr_alouette_iii: `Pylons`, `Pylons_AS11`, `Pylons_AS12`, `Pylons_Torpedoes`; fr_f1a: `Inner_Pylons`, `Outer_Pylons`; fr_f1c: `Inner_Missile_Pylons`, `Inner_Pylons`, `Outer_Pylons`; fr_f1e: `Inner_Missile_Pylons`, `Inner_Pylons`, `Outer_Pylons`; fr_h700: `Pylons`; fr_mirage_iii: `Inner_Pylons`, `Outer_Pylons`; fr_super_etendard: `Inner_Pylons`, `Outer_Pylons`; iriaf_ah-1j: `Pylons`, `Rails`; jasdf_f-1: `Outer_Pylons`; jasdf_f-4ej: `MAU-12_LAU-7`; jasdf_t-2: `Outer_Pylons`; jmsdf_ps-1: `Pylons`, `Torpedo_pods`; pla_q-5: `Inner_Pylons`, `Outer_Pylons`; pla_q-5a: `Fuselage_Pylons`, `Outer_Pylons`; plan_sh-5: `Pylons`; raaf_fa-18a: `Inner_Wing_Pylon`, `Outer_Wing_Pylon`; raaf_fa-18a_2011: `Inner_Wing_Pylon`, `Outer_Wing_Pylon`; raaf_n22: `Pylons_Inner`, `Pylons_Outer`; raaf_searchmaster_b: `Pylons_Inner`, `Pylons_Outer`; raaf_searchmaster_l: `Pylons_Inner`, `Pylons_Outer`; raf_gr1: `IRM_Rails`; raf_gr3: `IRM_Rails`; raf_scout_ah1: `Pylons`, `Pylons_AS12`; ran_a-4g: `Inner_Pylons`, `Outer_Pylons`; rcaf_cf-18: `Inner_Wing_Pylon`, `Outer_Wing_Pylon`; rcaf_ef-188b: `Inner_Wing_Pylon`, `Outer_Wing_Pylon`; rn_canberra: `Pylons`; rn_frs1: `IRM_Rails`; rn_lynx_has2: `Outer_Rack`; rn_nimrod_mr2: `Pylons`; rn_wasp_has1: `Pylons`, `Pylons_AS12`; rn_wessex_has3: `Torpedo_pylons`; rn_wessex_hu5: `AS11_Inner_Pylons`, `AS11_Outer_Pylons`, `GunsPlatforms`, `Rocketpods_Pylons`; rok_f4e: `MAU-12_LAU-7`; rok_f5e: `Inner_Pylons`, `Outer_Pylons`; spa_ah-1g: `Pylons`; spa_av-8a: `IRM_Rails`; spa_f1c: `Inner_Pylons`, `Outer_Pylons`; spa_f1e: `Inner_Missile_Pylons`, `Inner_Pylons`, `Outer_Pylons`; spa_mirage_iii: `Inner_Pylons`, `Outer_Pylons`; usaf_b-52d: `Pylons`; usaf_c-130: `Pylons`; usaf_f-4e: `MAU-12_LAU-7`; usaf_f-5a: `IRM_Rails`, `Inner_Pylons`, `Outer_Pylons`; usaf_f-5e: `Inner_Pylons`, `Outer_Pylons`; usmc_ah-1t: `Pylons`, `Rails`; usmc_av-8a: `IRM_Rails`; usn_fa-18a: `Inner_Wing_Pylon`, `Outer_Wing_Pylon`; wp_ka-29: `Pylons`; wp_mi-14: `Pylons`; wp_mig-28: `Inner_Pylons`, `Outer_Pylons`; wp_su-15: `P-62-I_Rails`, `PD-62_Inner_Pylons`; wp_su-24a: `AKU58`; wp_su-24km: `AKU58`; wp_su-24m: `AKU58`

### A4. Split with a donor mesh - 19 parts

gre_f-4e `MAU-12` <- iaf_f-4e_kurnass; gre_f-4e `MAU-12_Adapter` <- iaf_f-4e_kurnass; iriaf_f-4d `MAU-12` <- iaf_f-4e_kurnass; iriaf_f-4d `MAU-12_Adapter` <- iaf_f-4e_kurnass; iriaf_f-4d `MAU-12_LAU-7` <- iaf_f-4e_kurnass; pla_f-5 `Fueltanks_Pylons` <- wp_lim-6; pla_f-5 `Outer_Pylons` <- wp_lim-6; pla_j-5 `Fueltanks_Pylons` <- wp_lim-6; pla_j-5 `Outer_Pylons` <- wp_lim-6; rok_f4e `MAU-12` <- iaf_f-4e_kurnass; rok_f4e `MAU-12_Adapter` <- iaf_f-4e_kurnass; spa_f-4c `MAU-12` <- iaf_f-4e_kurnass; spa_f-4c `MAU-12_Adapter` <- iaf_f-4e_kurnass; spa_f-4c `MAU-12_LAU-7` <- iaf_f-4e_kurnass; usaf_f-4d `MAU-12` <- iaf_f-4e_kurnass; usaf_f-4d `MAU-12_Adapter` <- iaf_f-4e_kurnass; usaf_f-4d `MAU-12_LAU-7` <- iaf_f-4e_kurnass; usaf_f-4e `MAU-12` <- iaf_f-4e_kurnass; usaf_f-4e `MAU-12_Adapter` <- iaf_f-4e_kurnass

### A5. Placed / parented parts with both halves (not split, list only) - 5

spa_mirage_iii `Inner_Pylons_RP62` (L 1, R 1, C 0); usmc_ah-1w `Pylons` (L 1, R 1, C 0); usmc_ah-1w_late `Pylons` (L 1, R 1, C 0); wp_mig-25rb `Bombs_pylon_centerline_back` (L 2, R 2, C 5); wp_mig-25rb `Bombs_pylon_centerline_front` (L 2, R 2, C 5)

### A6. Parts without geometry (no mesh found; not split, list only) - 56 on 27 sheets

ch_f-16: `aam_in`, `aam_inner`, `ag`; ch_f-16_mlu: `aam`, `aam_inner`; fr_m2k-5f: `pyl_aam`; gre_m2k-5_bg: `pyl_aam`, `pyl_bomb`; gre_m2k-5_mk2: `pyl_aam`, `pyl_bomb`; gre_m2k-5_mk2_late: `pyl_aam`, `pyl_bomb`; iaf_m2ki: `pyl_aam`; iaf_m2kti: `pyl_aam`; plaaf_j-11b: `ECM`; plaaf_j-11bg: `ECM`; plaaf_j-11bgh: `ECM`; plaaf_j-11bh: `ECM`, `bomb_down`; qeaf_m2k-5dda: `pyl_aam`, `pyl_bomb`; qeaf_m2k-5dda_late: `pyl_aam`, `pyl_bomb`; qeaf_m2k-5eda: `pyl_aam`, `pyl_bomb`; qeaf_m2k-5eda_late: `pyl_aam`, `pyl_bomb`; rok_kf16: `aam`; tw_m2k-5di: `pyl_aam`; tw_m2k-5ei: `pyl_aam`; uae_m2k-9: `pyl_aam`, `pyl_bomb`, `pyl_bomb_abdomen_av`; uae_m2k-9_dad: `pyl_aam`, `pyl_bomb`, `pyl_bomb_abdomen_av`; ukr_m2k-5f: `pyl_aam`; usn_fa-18a+: `pod`, `pod_glass`; usn_fa-18e_blk3: `f18_fuletank_Hanging`; usn_fa-18f_blk3: `f18_fuletank_Hanging`; usn_fa-18f_blk3c: `f18_fuletank_Hanging`; wp_su-27km: `apu27_1`, `apu27_2`, `apu27_3`, `apu27_4`, `apu470_1`, `apu73_1`, `apu73_2`, `su47_pylon_fuselage`, `su47_pylon_inboard_L`, `su47_pylon_inboard_R`, `su47_pylon_outboard_L`, `su47_pylon_outboard_R`, `su47_pylon_wing_L`, `su47_pylon_wing_R`

### B. One-sided parts: other-wing `shown_when` entries dropped - 59 parts on 26 sheets

| sheet | part | mesh side | dropped (station=option) |
|---|---|---|---|
| ara_a-4q | `Inner_Left_LAU7` | left | W1S4=1.4:rn_mk13_1000lb\|Mk83, W1S4=1.4:usn_tank_300_a-6\|FT |
| ara_a-4q | `Inner_Right_LAU7` | right | W1S2=1.2:rn_mk13_1000lb\|Mk83, W1S2=1.2:usn_tank_300_a-6\|FT |
| fr_ec_725 | `Door3L` | left | W1S2=1.2:fr_am-39 |
| fr_ec_725 | `Door3LWindow` | left | W1S2=1.2:fr_am-39 |
| fr_ec_725 | `Door3R` | right | W1S1=1.1:fr_am-39 |
| fr_ec_725 | `Door3RWindow` | right | W1S1=1.1:fr_am-39 |
| fr_ec_725 | `HardPointL` | left | W1S2=1.2:fr_am-39 |
| fr_ec_725 | `HardPointR` | right | W1S1=1.1:fr_am-39 |
| fr_m2kd | `damoncles` | right | W1S9=1.9:usn_gbu-12 |
| fr_mq-9a | `agm-114_pyl_l` | left | W1S2=1.2:uav_agm-114k\|AGM-114 |
| fr_mq-9a | `agm-114_pyl_r` | right | W1S1=1.1:uav_agm-114k\|AGM-114 |
| gre_m2k-5_bg | `damoncles` | right | W1S7=1.7:usn_gbu-12, W1S9=1.9:usn_gbu-12 |
| gre_m2k-5_mk2 | `damoncles` | right | W1S7=1.7:usn_gbu-12, W1S9=1.9:usn_gbu-12 |
| gre_m2k-5_mk2_late | `damoncles` | right | W1S7=1.7:usn_gbu-12, W1S9=1.9:usn_gbu-12 |
| iaf_m2kti | `damoncles` | right | W1S7=1.7:usn_gbu-12, W1S9=1.9:usn_gbu-12 |
| jmsdf_ps-1 | `Torpedo_door_l_l` | left | W2S2=2.2:usn_mk46_air, W2S4=2.4:usn_mk46_air |
| jmsdf_ps-1 | `Torpedo_door_l_r` | left | W2S2=2.2:usn_mk46_air, W2S4=2.4:usn_mk46_air |
| jmsdf_ps-1 | `Torpedo_door_r_l` | right | W2S1=2.1:usn_mk46_air, W2S3=2.3:usn_mk46_air |
| jmsdf_ps-1 | `Torpedo_door_r_r` | right | W2S1=2.1:usn_mk46_air, W2S3=2.3:usn_mk46_air |
| plaaf_j-16 | `Outer_wng_pylon_L1` | left | W1S6=1.6:plaaf_kh-29te\|KH-29O, W1S6=1.6:plaaf_pl-12a, W1S6=1.6:plaaf_pl-15\|PL-15, W1S6=1.6:plaaf_pl-17\|PL-17, W1S6=1.6:plaaf_yj-91a\|YJ-91O, W1S6=1.6:plan_yj-83kh\|YJ-83 |
| plaaf_j-16 | `Outer_wng_pylon_R1` | right | W1S5=1.5:plaaf_kh-29te\|KH-29O, W1S5=1.5:plaaf_pl-12a, W1S5=1.5:plaaf_pl-15\|PL-15, W1S5=1.5:plaaf_pl-17\|PL-17, W1S5=1.5:plaaf_yj-91a\|YJ-91O, W1S5=1.5:plan_yj-83kh\|YJ-83 |
| ran_a-4g | `Outer_Left_LAU118` | left | W1S5=1.5:usn_lau-10a\|LAU10 |
| ran_a-4g | `Outer_Right_LAU118` | right | W1S1=1.1:usn_lau-10a\|LAU10 |
| rcaf_ef-188b | `AAM_Rail_Outer_Left` | right | W1S2=1.2:usn_alq-99\|JammingPod_Wing |
| rcaf_ef-188b | `AAM_Rail_Outer_Right` | left | W1S1=1.1:usn_alq-99\|JammingPod_Wing |
| spa_f-18a | `BRU-33_outer_left` | left | W1S4=1.4:DateBased_500\|BRU-33, W1S4=1.4:DateBased_Racimo\|BRU-33Racimo |
| spa_f-18a | `BRU-33_outer_right` | right | W1S3=1.3:DateBased_500\|BRU-33, W1S3=1.3:DateBased_Racimo\|BRU-33Racimo |
| spa_f-18a | `LAU-118_inner_left` | left | W1S6=1.6:usn_agm-88a\|HARMinner |
| spa_f-18a | `LAU-118_inner_right` | right | W1S5=1.5:usn_agm-88a\|HARMinner |
| spa_f-18a | `LAU-118_outer_left` | left | W1S4=1.4:spa_agm-65f\|AGM65outer, W1S4=1.4:usn_agm-88a\|HARMouter, W1S4=1.4:usn_gbu-16\|GBU-16 |
| spa_f-18a | `LAU-118_outer_right` | right | W1S3=1.3:spa_agm-65f\|AGM65LAU118, W1S3=1.3:spa_agm-65f\|AGM65outer, W1S3=1.3:usn_gbu-16\|GBU-16 |
| spa_f-18m | `BRU-33_outer_left` | left | W1S4=1.4:DateBased_500\|BRU-33, W1S4=1.4:DateBased_Racimo\|BRU-33Racimo |
| spa_f-18m | `BRU-33_outer_right` | right | W1S3=1.3:DateBased_500\|BRU-33, W1S3=1.3:DateBased_Racimo\|BRU-33Racimo |
| spa_f-18m | `LAU-118_inner_left` | left | W1S6=1.6:usn_agm-88a\|HARMinner |
| spa_f-18m | `LAU-118_inner_right` | right | W1S5=1.5:usn_agm-88a\|HARMinner |
| spa_f-18m | `LAU-118_outer_left` | left | W1S4=1.4:usn_agm-88a\|HARMouter, W1S4=1.4:usn_gbu-16\|GBU-16 |
| spa_f-18m | `LAU-118_outer_right` | right | W1S3=1.3:spa_agm-65f\|AGM65LAU118, W1S3=1.3:usn_gbu-16\|GBU-16 |
| spa_mirage_iii | `AAM_Rail_Outer_Left` | left | W1S5=1.5:DateBased_Sidewinder\|AIM9R, W1S5=1.5:fr_r550 |
| spa_mirage_iii | `AAM_Rail_Outer_Right` | right | W1S1=1.1:DateBased_Sidewinder\|AIM9L, W1S1=1.1:fr_r550 |
| spa_mirage_iii | `RP18R_L` | left | W1S4=1.4:fr_tank_1170_f1\|DropTank, W1S4=1.4:usn_ter_mk82_3\|TER |
| spa_mirage_iii | `RP18R_R` | right | W1S2=1.2:fr_tank_1170_f1\|DropTank, W1S2=1.2:usn_ter_mk82_3\|TER |
| spa_mirage_iii | `RPK10_L` | left | W1S4=1.4:fr_tank_1170_f1\|DropTank, W1S4=1.4:usn_ter_mk82_3\|TER |
| spa_mirage_iii | `RPK10_R` | right | W1S2=1.2:fr_tank_1170_f1\|DropTank, W1S2=1.2:usn_ter_mk82_3\|TER |
| uae_m2k-9 | `damoncles` | right | W1S7=1.7:usn_gbu-12, W1S9=1.9:usn_gbu-12 |
| uae_m2k-9_dad | `damoncles` | right | W1S7=1.7:usn_gbu-12, W1S9=1.9:usn_gbu-12 |
| usaf_b-52d | `MER_Left_1` | left | W2S3=2.3:usaf_m117\|MER117, W2S3=2.3:usn_mk-82\|MER, W2S4=2.4:usaf_m117\|MER117, W2S4=2.4:usn_mk-82\|MER |
| usaf_b-52d | `MER_Left_2` | left | W2S3=2.3:usaf_m117\|MER117, W2S3=2.3:usn_mk-82\|MER, W2S4=2.4:usaf_m117\|MER117, W2S4=2.4:usn_mk-82\|MER |
| usaf_b-52d | `MER_Right_1` | right | W2S1=2.1:usaf_m117\|MER117, W2S1=2.1:usn_mk-82\|MER, W2S2=2.2:usaf_m117\|MER117, W2S2=2.2:usn_mk-82\|MER |
| usaf_b-52d | `MER_Right_2` | right | W2S1=2.1:usaf_m117\|MER117, W2S1=2.1:usn_mk-82\|MER, W2S2=2.2:usaf_m117\|MER117, W2S2=2.2:usn_mk-82\|MER |
| usaf_f-4d | `LAU-34_Left` | left | W1S4=1.4:usn_agm-78\|AGM78 |
| usaf_f-4d | `LAU-34_Right` | right | W1S3=1.3:usn_agm-78\|AGM78 |
| usn_fa-18a | `AAM_TwinRail_Outer_Left` | right | W1S3=1.3:DateBased_Sidewinder\|AIM9Twin |
| usn_fa-18a | `AAM_TwinRail_Outer_Right` | left | W1S4=1.4:DateBased_Sidewinder\|AIM9Twin |
| usn_fa-18c(n) | `BRU_55_Left` | left | W1S4=1.14:usn_agm-65f |
| usn_fa-18e_blk3 | `aam_point3_l` | left | W1S15=1.34:usn_gbu-24, W1S3=1.3:usn_gbu-24\|GBU24A, W1S5=1.17:usn_gbu-24 |
| usn_fa-18f_blk3 | `aam_point3_l` | left | W1S15=1.34:usn_gbu-24, W1S3=1.3:usn_gbu-24\|GBU24A, W1S5=1.17:usn_gbu-24 |
| usn_fa-18f_blk3c | `aam_point3_l` | left | W1S15=1.34:usn_gbu-24, W1S3=1.3:usn_gbu-24\|GBU24A, W1S5=1.17:usn_gbu-24 |
| usn_hh-60h | `H60_sponson` | right | W1S2=1.2:usa_agm-114b_zz\|TERAGM114, W1S2=1.2:usa_agm-114k_hh\|TERAGM114, W1S4=1.4:usa_agm-114k_hh\|TERAGM114 |
| usn_mh-60s | `30mm_M230` | left | W1S10=1.10:usa_agm-114k_hh, W1S11=1.11:usa_agm-114k_hh, W1S2=1.2:usn_lau-3a_apache, W1S2=1.8:usa_agm-114k_hh, W1S3=1.3:usn_lau-3a_apache, W1S9=1.9:usa_agm-114k_hh |
