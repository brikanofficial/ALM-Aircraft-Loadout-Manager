# Task 6 report: sheet-first reader and V3 round outputs

## Built
- `famref/pageparse.py`: `parse_v3(sheet, grid, designations) -> ParsedPage` (blocks with heading, spec_label, names, real_world, stores, op_header, operators, extra; `unknown` rows outside blocks). Heading = bold + filled row from row 4 with A in designations. Blank rows are spacing. Missing, repeated or misordered label/names/Real world/Operators-header rows raise ValueError naming the sheet.
- `famref/outputs_v3.py`: `V3LiveState` (layout V3), `refresh_edits`, `round_edits`, `read_last_written` / `write_last_written`, `decode_cell`.
- `famref/layout.py`: `V3 = Layout("V3", 3, 2, "grouped")` (data only). `famref/round2.py`: guard refusing a V3 live state (message names outputs_v3). `layout_outputs` already refused non-V2.
- Refresh: live columns keep their order, new option keys are appended with group labels at run starts; store rows keyed by (A, B); blank-B row gets the first source's B, C and values; gone source gives C "not found" and keeps values; new sources inserted below the last store row with explicit formats; only differing cells written; Real world, heading, operator, extra and unknown rows never edited. Edits go bottom-up.
- Round: targets from `render_page_v3(new_rows, ...)` with no options; heading and operator rows matched by designation and code (blank-code rows in order, count mismatch gives a conflict line); None targets never clear; new codes inserted after the last operator row with explicit formats and the `dropdown` id (ValueError if missing); conflict line = sheet!A1, live, last written, wanted.

## Tests
RED (before outputs_v3 existed): `python3 -m pytest -q -p no:cacheprovider tests/test_outputs_v3.py` -> `9 failed` (all ModuleNotFoundError: famref.outputs_v3). pageparse tests were written after the parser (parser written first, then tests run and fixed: 2 test-arithmetic errors).
GREEN: `python3 -m pytest -q -p no:cacheprovider tests/test_pageparse.py tests/test_outputs_v3.py` -> 17 passed.
Full suite: 515 passed in 539.97s.
Tests cover the six brief tests (unparseable one parametrized over 4 labels), idempotent refresh, source/option/not-found refresh, round insert + heading update + idempotent second pass, blank-code rows and missing block, last-written round trip.

## Files
famref/pageparse.py, famref/outputs_v3.py (new); famref/layout.py, famref/round2.py (one added line group each); tests/test_pageparse.py, tests/test_outputs_v3.py.

## Self-review / concerns
- refresh_edits derives stores from the live store rows only (signature has no model rows): a store newly added to a block in the model is not added by refresh.
- A stale live row with B "not found" whose store now has files is treated as a gone source (C stays "not found") and the real sources are inserted as new rows; it is not replaced.
- Refresh clears live values in columns whose key left every file (decision 5, null values) on matched rows.
- New option columns may lie beyond the sheet's current width; relies on writeCells growing the sheet (as sheetsim does).
- No test against the real 368 pages (would need live reads); the full suite is unaffected.

## Fix report (coordinator's three changes)
1. Placeholder row: in `refresh_edits`, a store row with B = "not found" is treated like a blank-B row when its store now has files (gets B, C and values of the first source; the other sources are inserted below). While the store has no file anywhere the row is left alone. New test `test_not_found_placeholder_becomes_a_real_source_row` (simulate + parse_v3). RED with the old code (stashed): `AssertionError ... ('s1','not found') != ('s2', base)`; GREEN after: `tests/test_outputs_v3.py` 10 passed.
2. Real-data test `test_every_migrated_page_parses_refreshes_and_rounds_to_nothing` (module-scoped fixture; V2 grids plus `migration_edits` through `simulate_book`, as test_no_data_is_lost_in_the_final_grids does; 368 pages; checks parse with empty unknown/extra, refresh == [], round_edits with own rows and last_written = same grid gives no edits and no conflicts). First run failed on 4 pages: Bombs / Type 500 (2 rows), Rockets / 130-2 FFAR, Rockets / 90-1 FFAR, Pods and racks / ALQ-131. Cause: store ids such as `plaaf_500-ⅱ` and `usaf_alq-131v2+` did not match the store-id pattern, so the rows went to `extra`. Fix in code: pattern is now `[\w.+\-]+`. Added parser test `test_store_ids_with_plus_and_unicode_letters_are_store_rows`. After the fix the real-data test passes (1 passed).
3. Parser TDD evidence: with `parse_v3` stubbed to raise NotImplementedError, `python3 -m pytest -q -p no:cacheprovider tests/test_pageparse.py` gave `9 failed` (all `NotImplementedError: stub`). Restored: `tests/test_pageparse.py tests/test_outputs_v3.py` -> 20 passed. No stub committed.
Full suite: 518 passed in 498.92s. Commit: see git log (message "Refresh: not-found placeholder becomes a source row; store ids with + and Unicode; real-page test").
Remaining concern: the real-page test uses the migration's simulated grids, not live reads.
