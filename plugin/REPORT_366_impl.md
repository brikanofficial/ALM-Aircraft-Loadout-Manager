# REPORT_366_impl: chart-first generator (TASK_366 Implementation)

State: phase 2 done (final research normalized and merged, switches built, default rebuild and dry counts; see "Phase 2" below). The phase-1 sections describe the partial build of 07:48.
Nothing installed. `plugin/dist`, `~/alm2build`, the installed mod and the project's `build/` were not touched. No C# change. The chart
files were only read.

## Code
- **New `alm2/charts.py`**:
  - It loads every `research/charts/*.json` (`ALM2_CHARTS` can point at a snapshot) and validates the schema. A missing or unreadable
    (half-written) file gives no data. Bad rows are dropped and listed as problems. A row or heaviest load without a source is recorded
    only.
  - It resolves `same_as` (chains; a variant's own stations replace single stations; a missing target or a cycle = no data).
  - It finds a station by its id, then a game station `k.j`, then the mirror station. Bays and buoys are skipped.
  - Family match: the id, the id without the nation prefix, or the designation key.
  - Chart rack kind: a rack_research id (with `draw_as`), else TER / MER by name, else `other`.
  - `capacity()` gives C = max(the heaviest usable chart load, the existing sourced rating, the heaviest stock load).
  - `stores_limit()` gives the same limit without the rack.
  - `signature_element()` returns data only for charted aircraft.
- **`alm2/counts.py`**:
  - `annotate`: the cap is raised to the chart count.
  - `Solver.plan / base_cap / allowed_for`: the chart rack is allowed for that family on top of the research racks.
  - Candidates: a count that exists only because of the chart keeps the chart rack's kind. A national `other` rack gets no US TER / MER
    stand-in.
  - Rack choice: at the chart count the chart rack is preferred, but a stock option at that count keeps its rack.
  - `_weight` on charted stations: counts up to the chart count are exempt. Above that, n x mass must stay within the stores limit x 1.05.
    A failure is `max_kg` with source `chart`.
  - Non-stepper families (rule 5): 1..min(chart count, stock count) as subsets of the family's own stock group, where stock carries more
    than one. Otherwise the chart count is recorded.
  - Stats `charts`: capacity, chart_counts, not_drawn, recorded, unmatched.
  - Signature: + the chart element.
- **`alm2/build.py`**:
  - `chart_note`, run after contacts and the rack merge: `chart_not_drawn` and `chart_recorded`.
  - On charted stations, `stock_over_max_kg` compares against C.
- **FORMAT.md**: new section 3f, plus one line in 3e and the note kinds in section 8.
- **Tests**:
  - New `tests/test_charts_366.py` (17):
    - missing / partial group files, schema rows, same_as, ai_lead ignored, station lookup;
    - family / rack / rating rules;
    - a heavier certified load raises C;
    - the chart beats the weight rule;
    - the chart rack is allowed and drawn;
    - no US stand-in for a national rack;
    - the signature only for charted aircraft;
    - sheet checks: chart counts are offered or noted; generated loads stay within C.
  - `test_rack_counts_359`: the rule-4 weight check skips charted stations. The F-4J inboard Mk 83 x3 may now be `max_kg` (chart).
- Originals: `~/alm366/notes/*.orig`. Scripts: `~/alm366/scripts`.

## Decisions taken (please confirm)
1. C limits generated counts on every charted station, so it can also lower them. Stock counts are never removed.
2. A chart count is a floor (always offered up to it). Above it, the weight rule applies with the TASK_363 racks.
3. Rack mass: it is subtracted only where it is known (the chart's `rack_mass_kg`; the stock load without its container). A sourced rating
   counts stores only, as in TASK_359. Otherwise a stores-only "heaviest" (e.g. "6 x Mk 82 on MER, MER mass not sourced") would lose the
   game's 100 kg MER.
4. Chart rows only apply to families the station already has. No new family is added to a station.
5. Bays and buoys are never charted. The counts step solves AV-8B rack-position pylons on unmerged station ids.

## Partial build (`~/alm366/build/stations`, 456 sheets)
- Chart snapshot `~/alm366/charts_snap`, copied 07:48: 162 sheet entries, 161 built sheets (`~/alm366/affected.list`), 29 problems
  (fr_m2kd / _rmv rows with count null).
- Baseline: `~/alm365/build`, which equals the installed sheets.
- Full build, fixpoint (no stale counts or contacts, no `*_stale` notes).
- Concatenated sha256 `fd247a15...7f07`.
- **57 sheets changed: +70 offered, -4, 1 carriage change.** No uncharted sheet changed. stations_hash, presets and stock options are
  unchanged everywhere. List in `~/alm366/CHANGES.txt`, `~/alm366/diff366.json`.
  - Added:
    - ara_dagger centre Mk 82 x4-5 MER.
    - ch_mirage_v_pantera / vc / vfc centre Mk 82 x4-6 MER (these sheets are `same_as` ara_dagger in G2).
    - spa_av-8b TER x2-3: GBU-12, Mk 82, Mk 83 (12).
    - Rule-5 subsets:
      - F-4E family (gre / iriaf / rok / usaf) AGM-65 x1;
      - B-52G AGM-84 / AGM-86 x1-3 (16);
      - Vulcan AGM-45 x1;
      - MiG-21bis AA-8 x1;
      - Su-24 / M / KM B-8M1 and S-25 x1;
      - A-4E / F centre LAU-10 x1-2;
      - A-7E LAU-10 x1.
  - Removed (over C):
    - iriaf_f-4e W1S15 / 16 BL755 x6 MER: 1,584 kg against C = 1,446 kg (chart: 6 x Mk 82);
    - usn_f-4j W1S3 / 4 Mk 83 x3 TER: 1,377 kg against C = 1,119 kg (chart: 3 x M117).
  - Carriage: iriaf_f-4e BL755 x2 MER -> TER (the stock TER, as the chart).
  - Notes:
    - chart_not_drawn +51 (e.g. Su-24M FAB-250 x6 on MBD3-U6-68: the model's MBD3 group holds 3);
    - chart_recorded +38;
    - rack_cap_tolerance -24 and stock_over_max_kg -14 (C includes the heaviest stock load).
- 1,094 charted stations. C basis: chart 920, stock 148, rating 26. 470 generated counts are covered by a chart.
- 3,768 weapon rows name a family their station does not carry, so they cannot apply (stats `charts.unmatched`). For 314 of them the
  family is on another station of the sheet.

## Tests
- Generator: **228 OK** (26 modules; `ALM2_BUILD=~/alm366/build`, `ALM2_CHARTS=~/alm366/charts_snap`). Golden unchanged and passing.
- Plugin: no sheets **247 OK**; installed sheets **247 OK**. With the new sheets: **246 / 247**. Failing test:
  `RackCarriageTests.Generated_usn_f4_single_bomb_goes_on_a_ter`. It expects usn_f-4j W1S3 Mk 83 offered counts {1, 2, 3}; x3 is now
  over the chart capacity. A C# test edit or a decision is needed. I did not change C#.

## Resume (full research)
1. `cp research/charts/G*.json ~/alm366/charts_snap/`, then `export ALM2_BUILD=~/alm366/build ALM2_CHARTS=~/alm366/charts_snap`.
2. `python3 ~/alm366/scripts/affected.py`.
3. After a code change, also run `python3 ~/alm366/scripts/invalidate.py ~/alm366/affected.list`.
4. `bsub.py affected.list` -> `stale.py counts` -> `runstep.py counts 4 4 100 cyc_counts.list` (repeat) -> `bsub` -> `stale.py contacts` ->
   `runstep.py contacts` -> `bsub` -> `notes.py`.
5. `bsub.py all.list` -> `diff366.py`.
6. Tests: `T=165 gt.sh <modules>`, then the plugin tests (see the logs in `~/alm366/logs`).

## Phase 2 (lead 2026-12-06, research final) - done
Nothing installed. No C# change. The research files were edited only by the logged script below; the originals are in `~/alm366/charts_orig`.

### 1-5, 7. Chart normalization (`~/alm366/scripts/norm366.py`, re-runnable)
Structured log: `~/alm366/notes/norm366.json`. Output: research/charts/G1 / G2 / G3, 384 entries; the loader now reports 0 problems.
- **Family ids:** 776 rows changed to the sheet family ids. Examples:
  - m117 -> m-117, bl755 -> bl-755, as-30l -> as-30;
  - mk-54 -> mk-54:airdepthcharge / :torpedo, chosen by the row's kind;
  - tank -> the station's own tank family.
  - A designation does not match a store-name family unless the text is a bare designation, so f-35_tank no longer matches the gun pod. charts.matches applies the same rule.
- **Racks:** 2,050 rows got plain names (TER-9/A, TER-7, BRU-42, MER-10, MER-7, BRU-41, BRU-33, BRU-61, MBD3-U6-68, MBD3-U2T, I-beam + 2 MER-10, pylon, bay ...).
  - Ambiguous "MER/TER" is resolved by the count.
  - Eastern "twin / multiple holder" is inferred as MBD3-U2T / MBD3-U6-68 and flagged `rack_inferred`.
- **Counts:** all counts are integers. 41 null rows (105 counting same_as copies) are flagged `count_null` and recorded only; the source gives no per-station split: Mirage 2000 Durandal, F-84F HVAR, Nimrod, CP-107, NH90. No row lacks a source.
- **Rack capacity: 88 clamps**, every one listed in the log.
  - 66 Flanker FAB-500 rows on 17 sheets: 4 -> 2 per station on the MBD3-U2T (4 x 500 kg does not fit the MBD3-U6-68's 250 kg positions). This agrees with the Su-27SK total of 16 on 10 points and the Su-30MKK 1,500 kg per pylon. Sheets: J-11 / A / B / BH, J-16 / D, J-15T / DT, Su-27 / K / KU / KUB / SM, Su-30M, Su-30MKK, Su-33, yns_su-33.
  - 14 GBU-39 rows on the Gripen: 4 -> 1, because the game store is the quad on the BRU-61 (`store_is_rack`).
  - F-14A / IRIAF F-14A Mk 82 4 -> 3 on the TER-7.
  - F-111C M117 4 / 6 -> 1: 371 kg against the BRU-3A's 340 kg positions in rack_research.
- **same_as:** 105 kept (identical ids and positions within 0.15 m). The Chilean Mirage 5 / 50 sheets pointing at ara_dagger are identical to it, so they are kept.
  - 51 dropped. Rows were copied to stations with the same id, side, kind and name; 57 stations had no match and are flagged.
  - Examples of dropped links: RAN A-4G new model (0.8-1 m model offset, copied by name), RAAF Hornets (0.11 m), Mirage 2000 exports (W1S5), Rafale variants (W1S11), Hunter trainers (W1S2 / W1S3).
- **source_kind:** 1,092 secondary rows on 73 sheets, 6,695 primary.
  - Secondary covers the Heatblur F-4E, the RAZBAM / forum A-7E, the DCS / Open Flight School Hornet table, the F-111 / F-104 / Mirage 2000 forum figures, airwingmedia F-16, the B-52G bay split, the Su-24 3+3 split and the MiG-23 per-point division.
  - The heaviest loads are tagged too.
- **H-6:** 50 bay rows on 5 sheets are tagged `airframe_baseline` Tu-16.
- **Tornado** (am_tornado_ids / _95):
  - The model points are mapped onto the real fuselage bomb stations: 5 = W1S5, 6 = W1S4, 11 = W1S7, 12 = W1S6 (the stock Strike points).
  - The inner and outer points on the same real station (W1S15-22) get `mapped_to` and no rows, so they stay stock only.
  - Station 13 (centreline) has no model point.
  - The stock StrikeHeavy preset (8 fuselage bombs) still loads, and its points stay pickable as stock options.

### Switches (FORMAT 3f; environment `ALM2_<name>`)
- `CHART_SECONDARY` = count | record. Default: count, with the note `chart_secondary` on counts above stock that rest on a secondary source.
- `H6_BAY_TU16` = off | on. Default: off.
- `CHART_NEW_FAMILY` = none | aircraft_stock | game. Default: none.
- Code: `charts.switch / _gate` (row usability), bay charting only for Tu-16 rows with `H6_BAY_TU16=on`, `counts.add_chart_families` (new station families: options [], cap = the chart count; every check applies), and the Solver handles families without stock options.

### Default build (`~/alm366/build`, all switches at their defaults)
- Snapshot: `~/alm366/charts_snap` = the normalized files, 374 charted sheets. Fixpoint, all 456 sheets built.
- **140 sheets changed: +184 offered, -6, 2 carriage changes.** Uncharted sheets are unchanged. stations_hash, presets and stock options are unchanged.
- Files: `~/alm366/CHANGES.txt`, `~/alm366/notes/diff366_default.json`.
- Added:
  - 125 rule-5 rail / pod subsets (AH-64E / AH-1 / SH-60 AGM-114 x1, F-4E AGM-65 x1, B-52G AGM-84 / 86 x1-3);
  - 45 TER and 14 MER bomb counts (Dagger / Chilean Mirage centre Mk 82 x4-6, spa_av-8b TER x2-3, CF-18 GBU-12 x5).
- Removed (over C):
  - iriaf_f-4e BL755 x6;
  - plan_j-15t GB-250 x6 (stock type-3-250 MER = 1,362 kg stores);
  - usn_f-4j Mk 83 x3.
- Notes:
  - chart_not_drawn +76, chart_recorded +81, chart_secondary +46;
  - stock_over_max_kg -46 and rack_cap_tolerance -22 (C includes the heaviest stock load).

### Dry counts (one switch at a time, against the default build; `~/alm366/notes/dry_*.json`)
| Setting | Sheets | Offered options | Examples |
|---|---|---|---|
| H6_BAY_TU16=on | 3 | +6 / -0 | plaaf_h-6j / h-6k_early / h-6k_late bay FAB-1500 x5-6 (pla_h-6a / h-6d: no change; the larger Tu-16 counts don't fit the stock bay groups) |
| CHART_SECONDARY=record | 6 | +0 / -20 | AH-64E AGM-114 x1 (10), F-4E family AGM-65 x1 (8), A-7E LAU-10 x1 (2); notes: chart_secondary -46, chart_not_drawn -31, stock_over_max_kg +20 |
| CHART_NEW_FAMILY=aircraft_stock | 161 | +814 / -0 | 805 station families added on 166 sheets. Mk 82 87, Mk 46 78, Mk 83 42, B-8M1 40, GBU-12 36. Lead's list: A-6E 15 (GBU-12 / Mk 82 on the wings), F-4E 8 (W1S14 Mk 82, GBU-10), F-14A 6 (AIM-54 / AIM-7), F/A-18E 6 (AIM-120 / GBU-24); F-15C / F-16 none (no stock bombs to copy) |
| CHART_NEW_FAMILY=game | 228 (+1 not computed) | +3,198 / -0 | 2,954 station families added on 241 sheets. Mk 82 247, Mk 83 242, Mk 81 208, FAB-250 201, GBU-12 191. ch_f-16 W1S5 Mk 82 / 83 / 84, AGM-65; F-4E 34; A-6E 32; F/A-18E 29; Su-27 FAB-250 / 500. usaf_f-15c W1S12 / 13 Mk 82 families added but no arrangement passes the checks (noted). rcaf_cf-18 takes over the 180 s call limit and was not computed |
- New families: stations_hash and presets unchanged, no option removed.

### Tests
- Generator **232 OK**:
  - test_charts_366: 21 (+4 switch tests);
  - test_rack_counts_359: the CF-18 stock-over note is not required on a charted station;
  - test_rack_research_364: CF-18 GBU-12 may add x5 from the chart.
- Plugin: no sheets **247 OK**, installed **247 OK**, new sheets **246 / 247**.
- **F-4J test, why it still fails:** the final G1 chart for usn_f-4j W1S3 / W1S4 (F-4J SAC, primary) gives Mk 83 **x2** on the TER, and the heaviest load is 3 x M117A1 = 1,119 kg. There is no 3 x Mk 83 row. 3 x Mk 83 = 1,377 kg (game 459 kg each) is over C x 1.05 = 1,175 kg, so x3 is not offered. RackCarriageTests.Generated_usn_f4_single_bomb_goes_on_a_ter expects {1, 2, 3}. I did not edit the C# test.

### Open points
1. Tornado: real per-station limits are kept for generated / new options only. The stock StrikeHeavy points stay pickable. Enforcing a real-station cap there would need enforced conflicts between stock pairs, which revision 10 exempts.
2. rcaf_cf-18 under `game` needs a longer counts run than the 180 s call allows.

## Phase 3 (user answers 2026-12-06 10:17) - done; build ready for install (not installed)
- **Switches:** CHART_SECONDARY = count (default), **H6_BAY_TU16 = on (now the default)**, CHART_NEW_FAMILY = none.
- **User answers** are written by norm366.py into research/charts. Evidence file: `research/user_ai_charts_20261206.txt`. All are `user_ai` with source "user, 2026-12-06".
  - **Alouette III:** 2 torpedoes, one per side station: fr_alouette_iii W1S5 / W1S6, fr_sa-319 W1S1 / W1S2, ch_sa-319 W1S1 / W1S2 (new G2 entry). The sheets already offer both stations with no conflict, so options are unchanged.
  - **Draken** (swe_j35f; fin_j35fs follows it through same_as; there is no J 35J sheet):
    - wing W1S1 / W1S2: Rb 27, Rb 28 and Rb 24. The Rb 24 is recorded only, since it is not a wing family on the sheet.
    - forward W1S3 / W1S4: Rb 28 and Rb 24. The earlier sourced Rb 27 rows are flagged `superseded_user_ai` and recorded only.
    - The centreline tanks / rocket pods and the J 35J Balk G pylons have no sheet station; they are recorded in `user_ai_unmapped`.
    - Options are unchanged: every count is 1, and stock stays.
  - **Tornado:** the phase-2 mapping is undone.
    - TSC points W1S15-22: the original rows are back, now `secondary`, plus a user_ai row "1 x 1,000 lb-class bomb on the TSC" (RAF ground crew account, secondary).
    - Shoulder points W1S5 / W1S4 / W1S7 / W1S6: 1 solo bomb, and `limits` says "or 2 on a TSC (model points ...)". Stock is unchanged.
- **Normalizer:** MBD-2-67U -> MBD2-67U (MiG-21bis, MiG-27).
- **C# test (test only, as instructed):** RackCarriageTests.Generated_usn_f4_single_bomb_goes_on_a_ter now expects usn_f-4j W1S3 Mk 83 {1, 2}, per the F-4J SAC (NAVAIR 00-110AF4-3, Aug 1973, p.8). The original is in `~/alm366/notes/RackCarriageTests.cs.orig`. Test DLL: `~/alm366/tbin`.

### Final build `~/alm366/build` (ready for install) against the installed sheets (= ~/alm365/build)
- 375 charted sheets; all 456 built; fixpoint (no stale counts, contacts or bays).
- **143 sheets changed: +190 offered, -6, 2 carriage changes.** Uncharted sheets are unchanged. stations_hash, presets and stock options are unchanged everywhere.
- Files: `~/alm366/CHANGES.txt`, `~/alm366/notes/diff366_final.json`.
- Added by carriage: 125 rail / pod subsets ("rack"), 45 TER, 14 MER, 6 bay (H-6J / H-6K early / H-6K late FAB-1500 x5-6).
- Removed (over C):
  - iriaf_f-4e BL755 x6 MER;
  - plan_j-15t GB-250 x6 MER;
  - usn_f-4j Mk 83 x3 TER.
- Carriage: iriaf_f-4e BL755 x2 MER -> TER.
- Notes: chart_not_drawn +76, chart_recorded +81, chart_secondary +46, stock_over_max_kg -46, rack_cap_tolerance -22.

### Tests
- Generator **233 OK** (test_charts_366: 22).
- Plugin, with the updated test:
  - no sheets **247 OK**;
  - new sheets **247 OK**;
  - installed sheets **246 / 247**. The F-4J test now expects {1, 2}, and the installed (old) sheets still offer x3. This clears once the new sheets are installed.

## Phase 4 (user 2026-12-06 10:39: CHART_NEW_FAMILY = game with a clearance year) - done; build ~/alm368 (not installed)
- **Worklist:** research/charts/clearance_todo.json, 829 pairs (G1 296 / G2 319 / G3 214) with group, sheets, stations, operators, sources and default year / basis. Sent to the lead.
- **Research:** clearance_G1 / G2 / G3 (211 / 241 / 194 entries) are read with the rules in FORMAT 3f: sheet keys override airframe keys; only sourced / user_ai entries count; never and until are applied; ai_lead is recorded only.
- **Code:**
  - charts: clearance / clearance_for / clearance_gate / base_family; CHART_NEW_FAMILY default game.
  - counts:
    - add_chart_families dates new families through alias families `<family>~<year>[-<until>]`;
    - counts above stock with a research year are split into an alias "(cleared Y)";
    - staged counts: a stage pickle plus a TimeUp checkpoint inside the per-family loop and the clears / pair loops. rcaf_cf-18 finished in 2 runs, usn_f-4j in 2.
  - build:
    - prune_chart_families: a chart-added family with nothing offered is not published; the steps measure the unpruned copy in stations_merge;
    - notes chart_cleared_from / chart_never_cleared.
  - layout: chart-added families no longer regroup the compact row, so no layout changed.
  - Normalizer: Mk 50 / mine rows can no longer name the Mk 50 torpedo; 93 rows dropped.
  - FORMAT 3f updated.
- **Tests:** generator **236 OK**.
  - test_charts_366 has 25 tests, including ClearanceTests.
  - test_layout fixture: stock families now have options, because options [] marks a chart-added family.
  - golden: 7 entries regenerated (pla_q-5, usn_f-14a, usn_fa-18a, usn_a-6e, usn_p-3c, plaaf_j-10a, exp_rafale_m); the original is in ~/alm368/notes/golden.json.orig.
  - Plugin **247 OK** three ways (no sheets, ~/alm368 sheets, installed sheets).

### Build ~/alm368 against the installed sheets
- **217 sheets gain options: +2,814 offered entries, 0 removed.**
- 241 sheets changed in total; the others change in notes only.
- stations_hash, presets, stock options and layouts are unchanged.
- Fixpoint: no stale counts or contacts, no stale notes.
- Files: ~/alm368/CHANGES.txt (every entry with its year), ~/alm368/notes/added_per_aircraft.json, ~/alm368/notes/diff368.json.
- Examples (family, year offered from):
  - usn_f-14a: Mk 82 / 83 / 84 from 1991 (Bombcat); AIM-54 1975 and AIM-7 1974 on new stations.
  - iriaf_f-14a: bombs from 1985 (sheet key).
  - usn_a-6e: 32 entries, GBU-10 / 16, Mk 84 and AIM-9 from 1979 (dated SAC), Mk 82 / 83 from 1960 (aircraft_stock).
  - Su-35S: 57 entries from 2014. Su-30SM: 55 from 2012. Su-24M / KM: 53 each from 1983-88.
  - B-52G: Mk 82 / 83 from 1990, Mk 84 from 1960.
  - AV-8B+: Mk 82 1993, GBU-12 / 16 2001.
  - CF-188B: Mk 82 / AIM-7 1982, GBU-10 / Mk 84 1999, AGM-65 / Mk 83 2011.
  - exp_rafale_c: GBU-12, GBU-24 2000, AM39 / SCALP 2015.
  - tw_m2k-5di: R.550 from 1997 only (no air-to-ground; never).
  - usn_p-3c: Mk 46 from 1967 (no Mk 50).
- **Gate pairs** (airframe|family, ~/alm368/notes/gate_pairs.json):
  - 541 dated: clearance research 356, dated document 69, aircraft_stock 27, research splits above stock 9, first in-service default 80.
  - **144 suppressed by never.**
  - **81 offered on unknown defaults** (G2 70, G1 8, G3 3), mostly Mirage 2000 exports (GBU-12 / GBU-49 / MICA-IR) and the T-2.
  - 5 with until (Mirage 2000D R.550, F/A-18A AIM-9 / AIM-7). The until values are written on the alias versions; the revision-11 plugin does not read them there, so they have no effect yet.

## TASK_369 (release ALM 3.6.0, build ~/alm369) - done, not installed
Merge TASK_367 (Hunter FGA.74S overlays, ~/alm367), plugin until on generated options, CLEARANCE_UNKNOWN switch, H2 TER container,
full rebuild, tests, install folder ~/alm369/install.

- Merge: ~/alm367 patches applied by hand onto the TASK_366/368 code (alm2/overlays.py, scan/build/hash hooks, tests/test_overlays_367.py,
  overlays/sin_hunter_fga74.json, FORMAT.md section 14, research/limits.csv; plugin Core/StationOverlay.cs, Game/StationOverlays.cs, hooks,
  tests/Overlay367Tests.cs, AddedStations switch, companion field, ALM-owned ammunition). Version 3.6.0 in Alm.csproj / Entry.cs.
  Hunter sheet equals alm367 (stations_hash 565d5e4a3babaa1c, 34 offered entries). Old build.py kept in _to_delete/task369.
- Plugin until on generated options: FamilyVersion.Until (families[].versions[].until), Picking.VersionUntil, VersionReason "until Y".
  Test plugin/tests/Until369Tests.cs. 27 version rows carry until (the 5 until pairs).
- CLEARANCE_UNKNOWN = offer (default) | withhold: charts.SWITCHES, counts.add_chart_families (rec withheld), build note chart_withheld;
  in the counts signature only when != offer. Dry count withhold: 50 sheets, 211 offered entries removed (the 81 unknown pairs).
- Payload: payload/ammunition (alm_pyl_hun74s_root, alm_ter_hun74s_centre = H2 TER with usn_ter attachment points, alm_ter_shell_usn),
  payload/weapons/alm_pylons/alm_placeholder_pylon.obj, payload/meshes.json (one line per item), alm2/payload.py (writes [Models]),
  overlays read an ALM rack from the payload (payload.container). Overlay centre specs still use usn_ter_mk82_3.
- Rebuild ~/alm369/build at fixpoint (counts/contacts/bays 0 stale). Diff vs installed: 242 sheets changed, 218 with option changes,
  +2,832 offered entries (2,814 clearance-gated, 18 Hunter), 0 removed; only sin_hunter_fga74 stations_hash changes. ~/alm369/CHANGES.txt.
- Tests: generator 249 OK; plugin 256 OK (no sheets, ~/alm369 sheets + payload + Hunter ini, installed sheets).
- Install folder ~/alm369/install/Aircraft Loadout Manager: DLL sha1 02f8ef92bbf4, 456 sheets, overlays, ammunition, weapons meshes,
  _info.ini [3.6.0] with changelog line. Not installed.
- Waiting on meshes: H1 = mesh line for alm_pyl_hun74s_root; H2 = mesh line for alm_ter_hun74s_centre, then the three centre specs'
  rack -> alm_ter_hun74s_centre and the tests that name usn_ter_mk82_3; H3 (outboard adapter + LAU-7) not started.
- Disk: ~168 MB free on the VM; ~/alm366/build non-cache dirs deleted, ~/alm368/build moved to ~/alm369/build.

### TASK_369b (real Hunter meshes, still not installed)
- H1 / H2 meshes copied from models/hunter into payload/weapons/alm_racks/ (obj, mtl, _mat.ini, diff/spec/nrm png); the _mat.ini
  texture prefix assets/alm_racks/ -> weapons/alm_racks/ (script ~/alm369/scripts/meshes369.py, log ~/alm369/notes/meshes369.log).
  payload/meshes.json: the two lines set. payload.py: an ALM material is written as ResourcesMaterialFolder + ResourcesMaterial=<x>_mat.ini
  (the workshop pattern, e.g. gre_hvar_rack) and write() copies the obj, mtl, mat.ini and its textures. The placeholder pylon obj is no
  longer shipped (still in payload/weapons/alm_pylons). The OBJ LOD1/LOD2 objects are not wired (no LODLevels; LOD0 is 276 / 1132 tris).
- Overlay: centre_mk82 / centre_bl755 / centre_1000lb rack -> alm_ter_hun74s_centre (~/alm369/scripts/overlay369b.py). H1's attachment
  (0,-0.004985,0) equals the placeholder's: unchanged. Hunter sheet: only the 7 centre count entries change container / ready
  (usn_ter_mk82_3 -> alm_ter_hun74s_centre); stations_hash 565d5e4a3babaa1c unchanged; steps 0 stale.
- Tests: generator 250 OK (test_overlays_367 +1: H1 attachment / centre rack; mesh test checks the real meshes + textures);
  plugin 256 OK x3 (Overlay367Tests expect alm_ter_hun74s_centre and alm3_alm_ter_hun74s_centre_a23_* copies).
- Renders: review/hunter/hunter_fga74s_{full,stock}_{behind,below}.png (script review/hunter/render_hunter.py, alm2.render._draw + geo).
- H3 (alm_pyl_hun74s_outb): not used. The build has no generated outboard AIM-9J/P option (the outboard aim-9 family is the stock
  AIM-9 group with usn_aim-9b..x), so there is nothing to hang it on in 3.6.0.
- Install folder reassembled (DLL unchanged 02f8ef92bbf4); changelog line no longer says placeholder meshes.

