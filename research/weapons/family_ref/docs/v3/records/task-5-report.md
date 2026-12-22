# Task 5 report: V2 -> V3 migration build

Status: DONE_WITH_CONCERNS. Commit bddf4be on branch specs ("Layout V3 migration build and out/v3").

## Implemented
- famref/sheetsim.py: simulate (insertRows above/below, deleteRows, writeCells with growth and a refusal of "",
  copyCells same sheet, formatCells per ruling 7, setSheetSettings/fitColumns no-ops), v2_grid, live_grid.
- famref/migrate_v3.py: page_groups (normal path), rewrite_groups (full rewrite), page_differences (live read vs V2),
  migration_edits / migration_files / build / summary_markdown / CLI
  `build [--out] [--base NN=REV] [--leave NN SHEET] [--rewrite NN SHEET FILE]`. `--leave` is an addition: pages whose live read
  differs get no edits. Default bases are the LAST_LAYOUT_REVS values.
- Edit order per page: blocks bottom-up (insert rows below the heading in chunks of at most 16, heading B..K, one rectangle
  with label/names/Real world/stores, Operators header, clear A on old data rows, delete dropped rows), copyCells, then the top
  (insert row below 1, header row 3, freeze 3), then explicit formats. Edits are cut into groups that fit one update; pack_groups packs them.
- Ruling 1: label and option-name rows are written once (first block) and copied (same-sheet copyCells) for the other blocks.
  Cross-sheet copy not used.
- Ruling 2: explicit bold/fill per row kind, wrap on option-name rows, cellControl none on column H of every non-heading,
  non-operator row (gap rows too). Per page four formatCells groups (bold+no fill, plain+no fill, wrap, H control).
- Rewrite path: writes rows 1..max(live,V3) x columns A..max, nulls where empty, every row's bold/fill/wrap/dropdown explicit,
  dropdown id read from the live dropdowns (prefers one whose range starts with H; raises ValueError if none). The optional
  readCellFormats result is not needed (all formats explicit), so it is not read.

## Tests (tests/test_migrate_v3.py, 21 tests)
TDD: the file was written first and failed at collection (no modules); then simulator, then migrate_v3.
- simulator unit tests; synthetic pages (3/30/60 options) simulate to V3; review focus 1-5 (not found + duplicated store,
  designer row with/without code, block with no stores, '65,900 / 'True / 0.1, changed-page listing);
  rewrite of a hand-edited 52-column MK 46-shaped fixture with messy formats; real data: all 368 pages simulate to
  grid_v3; limits (weight, cells, 1000 ranges, no ""); no Glossary/master edits; leave; CLI args; rebuild == committed out/v3; summary.
- First real run failed on AGM-154: rows with no operator code that are not designer rows (see concerns); fixed by deleting
  every block row that render_page_v3 does not show as an operator row.
- Full suite: 492 passed in 448 s. Build takes about 28 s.

## Files
famref/migrate_v3.py, famref/sheetsim.py, tests/test_migrate_v3.py, out/v3/{01..10}.base<rev>.json, out/v3/SUMMARY.md.

## Numbers (updates / edits / JSON characters / copyCells)
01 base43: 91 / 944 / 533,931 / 76
02 base49: 120 / 1,374 / 1,135,545 / 86
03 base34: 71 / 865 / 410,363 / 15
04 base11: 20 / 243 / 78,291 / 2
05 base18: 34 / 386 / 194,210 / 19
06 base5: 6 / 73 / 27,727 / 0
07 base24: 80 / 915 / 220,408 / 45
08 base35: 91 / 1,104 / 231,929 / 15
09 base7: 3 / 38 / 7,349 / 0
10 base6: 5 / 62 / 13,122 / 0
Total: 521 updates, 6,004 edits, 2,852,875 characters (2.9 MB).

## Self-review
- Every inserted row's formats are set explicitly; headings and operator rows keep their dropdown and are never touched.
- Edit groups are cut mid-page when a page exceeds one update, so a large page can straddle two updates (base-revision rules still apply).
- No store is "not found" in the current data (the synthetic test covers that row); 8-10 duplicated stores per workbook are all
  "copy unconfirmed" except a few without an ALM marker.

## Concerns
1. DATA LOSS in the reviewed V3 rendering: 8 live rows have no operator code and are not designer rows, yet carry data
   (country, dates, notes). render_page_v3 drops them, so the migration deletes them (the simulator test requires it). They are
   listed per workbook in SUMMARY.md: AGM-154 row 5 (Australia, FOC 2019), Brimstone row 2 (Sweden), Suicide bomb row 1,
   MK 43 row 2 (Spain), Brimstone launcher row 2 (Sweden), Radio guidance pod row 1, Chaff (Generic) rows 1 and 2.
   The controller should decide before sending (give them codes, or change the rendering).
2. Weight: inserting 6+S rows and then deleting a codeless row costs 8 extra weight per block; reusing that row would save
   updates. Kept as the brief states.
3. The default build converts all 368 pages; the changed-workbook step (read live, `page_differences`, then `--leave`
   and `--rewrite 05 "<MK 46 sheet>" FILE`) is the sender's job. Bases for Torpedoes may need `--base 05=REV`.

## Fix round
1. layout.py: operator rows are every non-heading row except a designer row without a code (`if j and not (p.designer and not p.operator)`).
   Test added in tests/test_layout_v3.py. The 8 rows are no longer deleted; the migration deletes only the 97 codeless designer rows
   (test `test_only_codeless_designer_rows_are_deleted`); SUMMARY.md lists them under "moved into the heading".
2. Fresh rows get only their values: the Real world row is one cell, each store row runs from A to its last value, split where 8 or more
   nulls would be written (`_write_sparse`; rows with the same pieces share a writeCells). Nulls remain only for the A clear on operator
   rows, the page header row and the rewrite path. Test `test_fresh_rows_get_no_runs_of_nulls`.
3. Label and option-name rows are written once per workbook, on its first converted page, after that page's edits are final (rows 6 and 7),
   then copied with copyCells (`sheet` = source page, `toSheet` = target) to every other block of every page, after each page's own edits.
   sheetsim.simulate_book simulates a whole workbook; the 368-page test runs through it. Test `test_labels_are_copied_across_sheets`.

New totals: 563 updates, 8,352 edits, 1,485,383 characters of JSON (1.5 MB; was 2.85 MB), 15,214 null cells written.
Per workbook (updates / edits): 01 98/1353, 02 139/2260, 03 76/1332, 04 21/308, 05 37/547, 06 6/94, 07 87/1064, 08 91/1278, 09 3/43, 10 5/73.
The update count rose (521 to 563) because sparse rows make more, smaller writeCells edits.
Tests: test_migrate_v3.py and test_layout_v3.py 37 passed; full suite 496 passed (446 s).

## Fix round 2 (review finding I1 and two rulings)
- layout.py: only a block's first designer row, and only when it has no operator code, moves into the heading (`also`); every other
  non-heading row is an operator row (A None). `migrate_v3.dropped_rows` follows `also`. Heading column D carries that row's local
  designation; `V3_HEADER[3] = "Local designation"`. Its stores (I) are not carried.
- SUMMARY.md says which cells go where (country B, local designation D, dates E-G, confidence H, basis J, sources K, stores to the store rows).
- Covering tests: test_layout_v3 `test_only_the_first_designer_row_moves_into_the_heading`; test_migrate_v3
  `test_only_each_blocks_first_codeless_designer_row_is_deleted` and `test_no_data_is_lost_in_the_final_grids` (every B-K cell of every
  V2 non-heading row is in an operator row of the simulated final grid, or for the moved row in the heading cells B, D, E-G, H, J, K).
- Commands: `python3 -m famref.migrate_v3 build`; `python3 -m pytest -q -p no:cacheprovider tests/test_layout_v3.py tests/test_migrate_v3.py`
  -> 39 passed; full suite `python3 -m pytest -q -p no:cacheprovider tests` -> 498 passed in 418 s.
- New totals: 563 updates, 8,343 edits, 1,490,605 characters of JSON (1.5 MB), 14,810 null cells written.
