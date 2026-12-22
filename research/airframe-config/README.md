# Reference sheets into ALM's aircraft sheets (airframe-config)

Made 2026-12-15 (thread "Research aircraft configurations and loadouts") on Brikan's ask: "make the 2.05 build,
use the reference sheets to configure/update airframe configurations sheets". The builder thread owns the build;
this folder is the data the build needs. Nothing in ALM2 source, build or the install was changed.

## Inputs (all read-only)
- The 8 weapon reference workbooks, downloaded by Brikan from the Claude Sheets at 21:41-21:43 UTC into
  `research\weapons\reference` (654 blocks, 825 store rows, 2,969 operator rows).
- `build\stations\*.json` (516 aircraft sheets), `build\scan\stores.json`, `alm2\data\service_years.json`.
- Every `<aircraft>_squadrons.ini` of the base game and the Workshop mods (Nation= and ServiceDate= lines).

## Files
| File | What it is |
| --- | --- |
| SUMMARY.md | Counts and the list of held big changes. |
| service_years.proposed.json | Drop-in for `alm2\data\service_years.json`: the current file plus the patch below (same keys kept). |
| service_years_patch.json | The changes alone: `set` (247 top-level years), `_overrides_ini` (13 High-confidence years that beat a mod file's date), `rack_years` (61, not applied), `big_changes_held` (29, not applied). |
| store_years.tsv | One row per store ALM offers: ALM's year and source now, the sheet's year, the action and why. |
| nation_years.json / .tsv | aircraft -> store -> game nation -> the first year that nation had the store, only where later than the store's own year (2,146 rows, 441 aircraft, 297 stores). Needs code in the builder. |
| nation_missing.tsv | 590 (store, nation) pairs where a nation's aircraft carries a store but the sheet has no operator row for that nation. Review list, nothing applied. |
| not_on_sheets.tsv | 50 stores ALM offers that no reference sheet covers (MICA, SCALP-EG, AASM, ASMP-A, the M2000 tanks, usn_aim-120a/c, cargo and paratroop stores...). |
| aircraft_summary.tsv | Per aircraft: nations, stores, years filled, later-nation rows, missing-nation rows, stores not on the sheets. |
| reference.json, reference_*.tsv | The extract of the workbooks (blocks, stores, operator rows). |
| aircraft_nations.json | aircraft -> game nations and service years, from the squadrons files. |
| extract_reference.py, aircraft_nations.py, compare.py | The scripts (Python 3 + openpyxl; run in Claude's Linux shell, the PC's Python has no openpyxl). |

## Rules used
- Store year from the sheets = the earliest operator row that names the store, else the block's IOC.
- Base-game dates are kept (dates.py D1). 54 base-game stores differ from the sheets; they are only noted in store_years.tsv.
- No year in ALM (source none) -> FILL from the sheet (188 stores, 103 of them tanks and pods).
- ALM's older researched year differs -> UPDATE to the sheet's year (the sheets are the only source since Dec 15).
- A mod file's own date differs -> OVERRIDE only when the sheet row is High confidence, else "review".
- Any UPDATE or OVERRIDE of 5 years or more is HELD (29 stores) until Brikan says so.
- Racks and rails (61) are listed apart: their year follows the rack fallback rule, it is not a plain store year.
- Containers that take their round's year are left alone and listed as "review" when the sheet's pod year differs.
- Per nation: effective year = max(store year, that nation's operator-row IOC). Game nation names are mapped to the
  sheets' codes (Soviet = SUN, South_Vietnam = RVN, Czech = CSK, Germany = DEU; Erusea skipped).

## How to apply (builder)
1. Store years: copy service_years.proposed.json over `alm2\data\service_years.json`, run `alm2py -m alm2 build`,
   then the tests. Expect many sheets to change (188 stores gain a year). A stock loadout can become unavailable
   in early scenario years where a store now has a year; check the unusable-loadout warnings.
2. Per-nation years need a small change: an option's year becomes max(store year, the player nation's year from
   nation_years.json). On single-nation aircraft it can go straight into the option's `year`.
3. Held and review items wait for Brikan (card posted in the thread).

## Reading nation_missing.tsv
- Rockets (30): that sheet lists real users only, so a missing nation never used the rocket. These are the
  drop-or-swap candidates of build queue item 2.
- Bombs (7), Sonobuoys (0): game-carrier nations were written as operator rows, so few are missing.
- Pods and racks (201), air-to-surface (186), air-to-air (121): mostly nations nobody researched yet for that block.

## Run 2, 2026-12-15 22:01 UTC: Brikan's card "Apply only the 9 High-confidence"
- The 9 High-confidence big changes are now in the patch (list in SUMMARY.md): am_cldp 1990 -> 1997, fr_meteor 2016 -> 2021,
  fr_mu_90_air 1999 -> 2007, it_marte_mk2 2017 -> 2007, mm_marte 1990 -> 2007, mr_gripen_gbu39 2006 -> 2016,
  spa_aim-120b 1994 -> 2000, spa_meteor 2016 -> 2022, usn_agm-65f 1986 -> 1991. The 20 Medium and Low ones stay held
  (`big_changes_held`); compare.py now holds a big change only when the sheet row is not High.
- compare.py always measures against ALM as it is on disk. At run 2, `alm2\data\service_years.json` already equaled run 1's
  proposal (file time 21:55:17 UTC, same 12,214 bytes) and `build\stations` had been rebuilt (21:55:52), so run 2 reports
  run 1's 260 changes as "same" and its patch holds only the 9 new ones (4 `set`, 5 `_overrides_ini`).
- `service_years.proposed.json` is now: the file on disk plus those 9. Copying it over `alm2\data\service_years.json` gives
  run 1 + run 2 together.
- Run 1's own files (what the 247 + 13 were and why) are kept in `run1\`: SUMMARY.md, store_years.tsv,
  service_years_patch.json, service_years.proposed.json, nation_years.json.

## Rerun
New downloads in `research\weapons\reference` -> `python3 extract_reference.py`, then
`python3 compare.py <path to ALM2>`. `python3 aircraft_nations.py` only after mods change.

## Checkpoint
- Done: extract, comparison, patch files, this handoff, Brikan's card answered (9 High applied in run 2, 20 held). Builder told through the coordinator.
- Next: per-nation code in the builder; the 20 held changes and the 69 review rows need a second look;
  the 50 stores not on the sheets and the 590 missing-nation pairs are research jobs for the sheet threads.
- The original thread goal (research real airframe configurations per aircraft, organized like the weapon
  reference sheets) has not started; no layout was chosen.

## Dec 19 2026: eligible versions per aircraft (after the game and mod update)

Brikan (Dec 19, 07:30 UTC): "game and mods have been updated, need new plane configurations and update existing one with all
the weapons eligible, using the reference sheets, that are available in game."

My reading: for every aircraft sheet, work out from the reference sheets which weapon versions the aircraft's nations had that
have a store in game and that the sheet does not offer yet. Nothing in ALM2 source, build or install was changed; this folder
only. Stock loadouts are not touched (Brikan, Dec 18).

Inputs
- Reference sheets: the 8 workbooks as they stand in the Google main copies of Dec 19, in `sheets_2026-12-19\` (the package
  .xlsx of research/google-sheets-copy). `python3 extract_reference.py <that folder>` -> reference.json: 766 blocks, 784 stores,
  2,783 operator rows.
- ALM: build\scan and build\stations of Dec 19 03:41 UTC (526 sheets). Nations and service years per aircraft: aircraft_nations.py
  (fresh run, 649 aircraft).
- Dec 15 outputs are kept in `run_1215\` (run 1 in `run1\`).

What the update changed
- 11 aircraft sheets are new since Dec 15: ara_s-61t, hn_p-3b, ins_sea_king_mk42, ins_sea_king_mk42a, ins_sea_king_mk42b,
  usaf_b36, usaf_f105d, usaf_f105f, usaf_f105g, usaf_f86f, usaf_fj3m (new_aircraft.tsv).
- NOT in ALM's scan yet: US Naval Aviation (workshop 3737267013) was updated at 04:14 UTC, after the scan. Its aircraft folder
  has new usmc_ch-53d, usmc_ch-53e, usmc_ch-53k (4 weapon sections each) and systems\sensors.ini changed. Needs a rescan.
- The reference sheets name the same 784 stores as on Dec 15 (112 more variant blocks, none with a new game store).

Run: `python3 eligible.py "<ALM2 folder>"` (reads only). Rules are in its docstring:
A1 page = family (versions of a weapon family the station already carries); A2 nation has an operator row on the variant;
A3 own nation's copy, else the designer nation's copy, never another nation's local copy; A4 US: same service, or the sheet names
the service; A5 not in scan or mass outside x0.6-1.6 goes to review; A6 the store the nation's operator row names wins;
P1 nation left out when the version came after it retired the aircraft; P2/P3 review when the version is 25+ years later than
the aircraft with no retirement year, or 10+ years older and already replaced. D1 nothing is dropped, only listed.

Results (ELIGIBLE.md has the counts)
- reference_versions.proposed.json: the firm additions for the builder, aircraft -> station family -> versions with a first
  year per game nation. 268 versions on 148 aircraft, 53 stores (AAM 140, ASM 61, torpedoes 40, bombs 27).
- eligible_add.tsv (same, one row each), eligible_add_review.tsv (457 rows: other US service 233, older than the aircraft 226,
  not in scan 44, size 36, late with no retirement year 29), eligible_period_skipped.tsv (175 nation rows, P1).
- eligible_drop_review.tsv: 1,003 offered versions on 173 aircraft where no nation of the aircraft has an operator row
  (715 on the per-nation-researched sheets, 152 bombs/charges, 136 "variant not stated"). Stock stores are never listed.
- eligible_no_store.tsv: 32 eligible variants with no store in game (AIM-9X Block I/II, AIM-7C, R-73M, AGM-88F, AGM-158B/C...).
- eligible_variant_unknown.tsv: 46 (page, nation) pairs where the sheet lists the nation but not the variant.
- eligible_versions.json: everything per aircraft and family (stock, offered, add, add_review, drop_review, service_from).

How the builder could apply it (its call)
- A data file like alm2\data\alm_versions.json: extra versions per aircraft and station family, each with per-nation years
  (option year = max(store year, nation year); a nation not listed does not get it). 114 of the 268 are "home copies" with
  another file prefix than the station's stock stores, which families.py's same-origin rule would not offer by itself.
- Rescan first (CH-53s), then rerun eligible.py so the list matches the new scan.

Limits
- Eligibility is per nation, not per airframe: the sheets say which nation had a version, not which aircraft carried it.
  Example the sheets produce: AIM-9L/I on rok_f35a (KOR 2012). Per-airframe research is the thread's first goal, not started.
- Only versions of families a station already carries. No new weapon types on a mount. Buoys, tanks, pods, racks, rocket
  pods are left out.
- Sheet questions met on the way: SWE is on the AIM-9J block (usaf_aim-9j, 1977) and on AIM-9P-3 as RB24J; operator lists
  have gaps (AUS, ESP have no AIM-9M row); AUS AIM-120A row (2001) is really AIM-120B; about 50 ALM stores are on no sheet.
- compare.py (store years, per-nation years) was not rerun today; its import of common.py is untested.

Checkpoint Dec 19 07:55 UTC: eligible.py final run done and checked (0 firm rows outside the scan, 0 duplicates, period
checks on). Next: builder handoff through the coordinator; Brikan's cards on the US service rule and the 1,003 no-row versions.

### Dec 19 08:15 UTC: Brikan's card "Any US service"

Brikan chose "Any US service": the USA counts as one nation (his Nov 30 rule), so rule A4 is off (`US_ANY_SERVICE = True` in
eligible.py). Rerun: reference_versions.proposed.json now holds 391 versions on 176 aircraft, 59 stores (AAM 237, ASM 87,
torpedoes 40, bombs 27). 123 rows are new against the 268 (mostly usaf_aim-9e/9j/9p on Navy and Marine planes and usaf_agm-65
on usn_s-3b); the other 110 of the 233 cross-service rows fail the service-period checks (P1 left out, P2/P3 in review).
Review is now 336 rows (older than the aircraft 227, not in scan 44, size 36, late 29). The counts above this section are
the state before the card. The 268-row list is kept as run_1215\eligible_add_before_any_us.tsv.
The CH-53s (usmc_ch-53d/e/k) have no Station lines, so ALM makes no sheet for them and no rescan is needed (builder, Dec 19).
Still open: Brikan's card on the 1,003 offered versions with no operator row.

### Dec 19 08:18 UTC: Brikan's card "Remove only AIM-9C, 9G and 9H"

Of the 1,003 offered versions with no operator row, only the three US-Navy-only Sidewinders are removed now:
reference_removals.proposed.json (aircraft -> station family -> versions to stop offering) and eligible_remove.tsv, 230 option
rows on 76 aircraft (usn_aim-9c 80, usn_aim-9h 78, usn_aim-9g 72). Checked against build\stations: none is a stock store,
none of the aircraft is flown by the USA, every family keeps at least 2 versions. US planes keep them.
The other 773 rows of eligible_drop_review.tsv wait until the sheet threads have checked the operator lists; then rerun
eligible.py and ask Brikan again.

### Dec 19 08:50 UTC: rerun with the sheet threads' new operator rows

The Air-to-air, Air-to-surface and Torpedoes threads checked the no-row versions and wrote 64 operator rows to the Google main
sheets (27 + 36 + 1). Instead of a fresh .xlsx read, the rows are in reference_patch_2026-12-19.json and were added to
reference.json with `python3 apply_patch.py reference_patch_2026-12-19.json` (64 added, 0 unmatched; idempotent). A later
extract_reference.py run from fresh .xlsx files replaces this.
Rerun result: reference_versions.proposed.json = 412 versions on 182 aircraft, 63 stores (25 new, 4 moved to review);
review 350 rows; offered versions with no operator row 1,003 -> 852 (151 cleared). reference_removals.proposed.json unchanged
(230 rows, AIM-9C/9G/9H). Left after that: 622 rows = 375 on the researched sheets (the threads ruled most of them out:
air-to-air-missiles/eligible-check-dec19, asm-eligible-gaps, torpedo-reference/eligible-drop-dec19), 152 bombs, 95 variant
not stated. Files before the patch: run_1215\before_patch_*.

### Dec 19 08:59 UTC: Brikan's card "Remove the 312 ruled out"

reference_removals_ruled_out.proposed.json: 312 offered non-stock versions on 126 aircraft that the sheet threads ruled out
for every nation flying the plane (per-row verdicts in eligible_drop_review_checked.tsv, cloud copy and here). Applies with
reference_removals.proposed.json (230 rows). Not removed: 63 unclear rows, 152 bomb/charge rows and 95 "variant not stated"
rows (nobody has checked those). The .pending.json file is superseded.
Correction to the section above: 23 of the 312 rows (17 aircraft-families on 15 aircraft, e.g. fr_super-530f on export Mirage 2000s,
fr_am-39 on iaf_m2kh/spa_f1c, usn_agm-45 on idn_a-4e) would leave the station family with no version at all, so the weapon
type would vanish from the mount. Those are held in reference_removals_empties_family.held.json for a swap-or-drop decision;
reference_removals_ruled_out.proposed.json holds the other 289 rows on 117 aircraft. Check run against build\stations: no stock
store in either file; every family keeps at least one version.

## APPLY FOR 2.0.5 (Dec 19 09:15 UTC; Brikan: "make build 2.0.5 using all the new research, and mod updates")

Apply these, all in this folder. Stock loadouts stay untouched (no stock store is in any removal file).
1. reference_versions.proposed.json: ADD 412 versions on 182 aircraft (aircraft -> station family id -> versions; "nations" =
   game nation name -> first year, a nation not listed does not get the version).
2. reference_removals.proposed.json: REMOVE 230 option rows on 76 aircraft (AIM-9C/9G/9H off planes no US nation flies).
3. reference_removals_ruled_out.proposed.json: REMOVE 289 option rows on 117 aircraft (ruled out by the sheet threads).
4. reference_removals_empties_family.proposed.json: REMOVE 23 option rows on 15 aircraft; here the whole ALM-added family
   leaves the station (Brikan's card "Drop them", 09:11 UTC).
5. nation_years.json (refreshed today): per-nation later years, option year for a nation = max(store year, nation year);
   2,175 (aircraft, nation, store) rows on 446 aircraft. Needs the builder's per-nation year code.
6. Store years: nothing new. compare.py against today's sheets gives 0 years to set and 0 mod-file dates to override;
   alm2\data\service_years.json already holds them. 20 changes of 5+ years at Medium/Low stay held (SUMMARY.md), 69 small
   differences against mod-file dates are below High and stay as they are, 61 rack/rail years are listed apart as before.
Do NOT apply: eligible_add_review.tsv, eligible_drop_review*.tsv, *.pending.json, *.held.json, run1\, run_1215\, rerun_check\.

Basis: the package .xlsx of the Google main sheets (sheets_2026-12-19\) plus the 64 operator rows added today
(reference_patch_2026-12-19.json). Google modified times checked 09:10 UTC: Sonobuoys, Bombs, Rockets, Pods and racks
unchanged since the package; Air-to-air, Air-to-surface, Torpedoes changed by the 64 rows; the ASW sheet was edited at
07:46 UTC and was not re-read (11 stores). After the builder's rescan of 09:10 UTC, eligible.py gives the same add and
removal lists (run in rerun_check\ so the files here did not move). Do not rerun eligible.py here after the versions are
applied to build\stations: it compares against the sheets on disk and would then list nothing to add.
