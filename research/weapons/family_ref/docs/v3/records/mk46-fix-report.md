# MK 46 rewrite: no long null runs

Change (famref/migrate_v3.py): `rewrite_groups` no longer writes 82-wide rectangles over the old page.
- H2:H3 lose the dropdown first (header text goes there); H4 keeps it, so `ddn_bqvwh5eyjh.11` survives.
- Rows 5..live height are deleted in chunks of at most 16 ("5:20", "5:20", "5:14" for the live page).
- Rows 2-4 are written over A-K; any live cell outside what is written that holds a value is cleared with short writes
  (`_write_cells`, never a run of 8 or more nulls). Row 1 is written only where it differs from the V3 link.
- Rows 5..N go in sparsely with `_write_sparse`.
- Formats as before (clear over the full width for rows 1..N, headings, bold, wrap, H none, dropdown after the values, fit last).
- New `api_ops` (copyCells 1 + rows, formatCells 2, others 1). `_cut` and `pack_groups` take `max_ops`; `migration_files`
  applies 60 only to a workbook that has a rewritten page, so other workbook files are unchanged.

Tests (tests/test_migrate_v3.py): five new tests (full 46x52 live grid simulates to the V3 grid with the dropdown rule,
delete chunks, null runs under 8 and stray cells past K cleared, 60 operations, packed workbook within 60); three
older rewrite tests adjusted (no more "no deleteRows", dropdown-off now H2:H3, fit is last edit). New tests failed first.
Full suite: 566 passed, 1 failed: test_rebuild_equals_committed_out_v3, which fails the same way without my change
(out/v3 holds 05.base218 and 01.rest75, a default build does not).

Rebuild (/tmp/v3-05b):
- 05.base218.json: 41 updates
- longest null run in any writeCells: 7
- max API operations per update: 39
- every other workbook file byte-identical to out/v3: yes (01.base43, 02-04, 06-10, PLAN.json); 05.base218.json and
  SUMMARY.md differ as expected. 01.rest75.json is not produced by this build (not in the scratch folder).
Not committed: out/applied/LAST_V3_REVS.tsv (was already modified before this work).
