# REPORT_350: F/A-18 mirror completion and the AV-8B+ station check (sheets and split parts)

State: done, nothing installed, nothing written to plugin/dist.
- Sheets: `_mod_dev/ALM2/build/stations` (433 sheets, revision 10). Manifest (`LC_ALL=C sha256sum *.json | sha256sum`) =
  `e594f663fa0502806e85f830a1735b1944a850eecb7a0dbfa423586a80322d92`. The installed sheets (ae0c00a3) are copied to `~/alm350/stations_before` (device home).
- DLL built into `~/alm350/bin/AircraftLoadoutManager.dll` (sha256 `3825a4e6...6ff6fd`). The build includes TASK_351's files as they stood at build time. No version bump: the lead integrates.
- Tests: generator 114 OK (8 new: `tests/test_mirror_completion.py`). Plugin xUnit 196 OK (4 new: `tests/SideSplitTests.cs`), on both build/stations and the installed sheets. The new validation (every listed version can be loaded at some count, and each mirrored option matches its source) finds 0 problems over 433 sheets. A rebuild gives byte-identical sheets.

## Sheets the generator changed (8 of 433; nothing else differs from the installed set)
| sheet | change |
|---|---|
| usn_fa-18d, usn_fa-18a+ | +W1S9 "Left 5", +W1S11 "Left 3": mirror completion (composite AIM-9 rack, `AIM-9_l`). Part rules fixed. +12 enforced part conflicts (6 per side) |
| plan_j-35 | left bay positions 1.7-1.10 (LS-6 250) and 1.15/1.16 (LS-6 500), mirrored from 1.11-1.14 / 1.17/1.18 |
| plan_z-9f, plan_z-9f_(2020) | Wing1 Right 1.2 takes the torpedo of 1.1 |
| ara_s-61t | stub wing right 1.2 takes the A244S of 1.1 |
| usmc_av-8b+, mm_av-8b_plus | 7 / 6 wing-spanning parts split per side, check per half, note `station_position_unreadable` (Station3), Ter2 no longer shown by the outer tanks |

`stations_hash` changes on the 6 mirror-completed sheets: saved custom loadouts re-validate, and their picks keep their ids.

## A. F/A-18D (and the other Hornets)
**What was wrong:**
- Stations 9 and 11 (the left composite rack) are used by no stock loadout. Only AirToAir loads the composite rack, and only on the right (10/12), so the row was lopsided.
- The AIM-9 on 1.12 was carried by `BRU_55_Right` (1 mm away), not by the composite rack `pyl_aa_2_r` (3 mm away).

**What changed:**
- **Mirror completion** (generic, `alm2/mirror.py`, FORMAT 2a) now adds `1.9:usn_aim-9m|AIM-9_l` and `1.11:usn_aim-9m|AIM-9_l`.
  - Each added option is marked with `mirrored_from` and `mirror_option`.
  - Each keeps the source's AIM-9B..9X versions and its x1 count table (checked).
  - Row now: `L6 L4[L5|L3] L2 L1 C R1 R2 R4[R3|R5] R6`. Pairs W1S9<->W1S10 and W1S11<->W1S12.
- **Parts:**
  - `pyl_aa_2_l` is shown by 9/11 and `pyl_aa_2_r` by 10/12.
  - `pyl_aa_1` (the AAM pylon) is shown by all four. BRU-55 models are shown only by BRU-55 options.
  - The fix is a generic carrier rule: prefer a part over another rack's own model. It changed no other sheet.
- **Contacts:** new enforced `part` rows on both sides:
  - composite AIM-9 vs AG stores on 13/14 (they cut `pyl_aa_1`);
  - composite AIM-9 vs AIM-7 on 3/4 (cuts the adapter);
  - composite AIM-9 vs Mk 83 on BRU-55.

  The right side had only clearance rows before.
- **Stock data:** stock AirToAir hides `pyl_aa_2_r` while the AIM-9s hang on it (1 difference, `stock_leaves_store_floating`). The rule keeps the rack visible.

**Other Hornets:**
- usn_fa-18a+: identical change.
- usn_fa-18c(n), and the F/A-18E Blk III, F, F Blk III / IIIc and RAAF F/A-18F: their composite stations are unused on **both** sides, so there is nothing to mirror.
- usn_fa-18a, raaf_fa-18a(_2011), rcaf_cf-18, rcaf_ef-188b, spa_f-18a/m, usn_fa-18e: no unused off-centre station, and their rows are symmetric.
- F/A-18B search skipped (user: they meant the D).

**Mirror completion skips** (42 targets on 23 sheets, each with its reason in `build/mirror_completion.json`):
- 38 alternative/dummy stations that sit on a used station's spot:
  - F-15A/C/K 1.3/1.4;
  - F-4 family "Pave Spike Pod" 1.17;
  - Tornado 1.14;
  - Taifun / Taifun EW;
  - CP-140 / EP-140B "dummy" stations;
  - SH-60B late / MH-60R P2 "Penguin" 1.9.
- 3 pod-only stations (Mirage 2000D/H/TH targeting pods).
- 1 asymmetric container: swe_a32a `swe_lp_a_strike_3` places its second bomb on the mirror station.

## B. AV-8B+ (usmc_av-8b+, mm_av-8b_plus)
**Fixed:**
1. **Wing-spanning parts are now split per side.** `Ter`, `Ter2`, `Rail`, `Rail2`, `Rail_117_1`, `Rail_117_2` and `ADU299A` (mm: `ADU299A` is never shown, so it is not split) are split by island, and each side half is owned by its wing.
   - Sheet: `parts[].split` `{by: "side", lods[].halves[{side, stations, centre, size, triangles, pieces}]}`.
   - The key is `halves`, so 3.4.8 ignores it and the part stays whole there.
   - Plugin: `Islands.MatchSides` (each island's side from the x of its box centre; same number of pieces per side; centre check) and `SplitRules.Shown` per side. PalletSplit puts each half into one child mesh.
   - Check and contacts use each half only with its own side's condition. `parts_check.split_sides`: every store is carried by its own half, and nothing touches the other side's half.
   - The photo case (left TER shoulders, right mid AIM-9) is tested: `Ter2` shows on L only and `Rail2` on R only. The F-14 path is unchanged.
2. **Station3** (`/Left Wing Station Mid`) cannot be read by the game, which places it at 0,0,0. It is now noted (`station_position_unreadable`) and never mirror-completed. Using station 30 for Left 5 is right.
3. **`Ter2` was shown by the outer 230 gal tanks** (W1S13/W1S14). The only evidence was Ferry, which hides no TER at all, and the tank hangs 1.1 cm from the fixed pylon. Added an `overrides.json` entry of the new kind `part_rule`, with a reason, for both sheets.

**Checked, no change needed:**
- Positions: all stations are as in the ini except Station3.
- Mirror pairs and names are symmetric. Row: `L7 L5[L6|L4] L2[L3|L1] C2 C1 R2[R1|R3] R5[R4|R6] R7`.
- Every option sits on a member of its own row.
- All 144 (usmc) / 132 (mm) enforced relations have their mirror twin.
- Conflicts are enforced for: TER shoulders vs mid/inner pylon stores; Rail2 / Rail_117 missiles vs TER shoulders (`part`); tanks vs TER shoulders and bottom.
- Stock presets: usmc 10/15 and mm 11/14 reproduced exactly. Every difference is a stock inconsistency:
  - Ferry shows both TERs with the tanks;
  - CAS shows the outer rail with nothing on it;
  - AirToAirInterceptLongRange shows `Rail_117_2` with nothing on it;
  - CAS / SEAD hide `Center` with the gun pod.
- Stock quirks: usmc AntiArmor sets Station5 twice (the game takes AGM-65D, not the Litening). StrikePrecisionHeavy carries the Litening on the centreline ECM station.

**Minor, not changed:**
- Left 5 is drawn at station 25, the TER bottom, which is its first member.
- C2 (the gun pod, 7 mm left of centre) comes before C1 in the row.

**The photo combination:** L5 Rockeye (1.30) with Mk 82 on L6/L4 (1.24 / 1.26) is an **enforced** `part` conflict in the installed sheets too (the Rockeye cuts `Ter2`). If the photo was taken with those sheets, the plugin's pick path let it through (lead / TASK_351).

**Left for TASK_352 (rack stations, listed only):**
- W1S13 = tank 13 + shoulder 24.
- W1S25 = TER bottom 25 + pylon 30.
- W1S26 / W1S18 / W1S20 are single shoulder stations shown as side slots.
- W1S5 includes TER bottom 19; mirrored on the right.
- Shoulder vs shoulder / bottom relations are clearance only (stock Strike carries them together).

## Rack inventory (433 sheets)
- **(a) Game rack groups on one station** (a multi-position group): TER 34, MER 26, other (BRU-33 twins, AASM triples, launchers, bays) 200 aircraft. Rack containers with rounds: 50 aircraft (A-4, Mirage 5/III, Viggen, H-6 ...).
- **(b) Per-position rack stations:** only usmc_av-8b+ and mm_av-8b_plus (12 TER position stations each, 18-29). iriaf_f-4e and plan_sh-5 say TER / MER in their comments but carry whole racks by group.
- **(c) In-memory racks** (offered count entries): 128 aircraft, 2,315 entries.

  | rack | how built | aircraft |
  |---|---|---|
  | TER | base container | 25 |
  | TER | derived | 35 |
  | TER | mirror | 31 |
  | MER | derived | 37 |
  | MER | mirror | 15 |
  | other | derived | 75 |
  | other | mirror | 22 |
  | other | bay subset | 26 |

## Open questions for the user / lead
1. Do you want the mirror completions beyond the Hornets?
   - J-35: left-bay bombs. Bay stations are never geometry-checked, so AAMs and bombs in one bay half can be loaded together, as already on the right.
   - Z-9F, Z-9F 2020 and S-61T: a second torpedo.
2. Confirm the `part_rule` override (AV-8B+ `Ter2` vs the outer tanks). The agent reviewed it from geometry facts.
3. Wing-spanning candidates for a side split: 237 sheets / 882 parts by rule (`build/report/wing_spanning_candidates.json`; not yet checked against mesh islands). The F/A-18D `pyl_aa_1` / `pyl_ag_outer` / `pyl_ag` are the obvious next ones. Not rolled out.
4. A fresh scan finds 23 new aircraft from two newly enabled mods (Hawker Hunter pack, Euromod-Hellenic Navy). They are not in these sheets: only the `unparsed_stations` field was patched into the scan.
5. In game:
   - AV-8B+: left TER only shows no rack on the right; right mid AIM-9 shows only the right LAU-7; stock Strike looks as before.
   - Log: if the game's OBJ meshes are not CPU-readable, the plugin logs "the part stays whole".
   - F/A-18D: L5 / L3 AIM-9 shows the left composite rack, and the Mirror tick fills both sides.
6. A full `build` now takes about 9 minutes on the device. It runs in chunks (`~/alm350/scripts/build_chunk.py`).
