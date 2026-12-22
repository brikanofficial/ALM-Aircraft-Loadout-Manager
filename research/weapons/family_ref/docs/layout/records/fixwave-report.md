# Layout V2 final-review fix wave

Commits: 945276f (all fixes), plus a follow-up commit removing unused test imports.

## Per item
- I1: `layout.guidance_order(master, tab)` now uses the block rule (heading rows start blocks and their labels are skipped; values owned by their first block; order by block, then count desc, then casefold A-Z). `wanted` and its test removed. New tests: heading labels excluded, minority-first value after majority, block order beats counts, plus the single-block case. TDD: the 4 new/changed tests failed against the old rule, passed after. Rebuild: only out/layout/03.base25.json (Glossary starts "Unguided / none", then "Satellite/inertial (GNSS + INS)") and SUMMARY.md changed.
- I2: `round2_outputs` raises ValueError first thing if `fw.layout is V2` (message names `famref.outputs_v2.layout_outputs`). Test with a `LayoutLiveState` fw in tests/test_outputs_v2.py. Rounds 2-5 untouched (full suite incl. goldens green). (Test written with the guard in the same step, not watched failing.)
- M2: `load_workbooks`, `load_fragments`, `page_link`, `family_linker` now in famref/links.py; migrate_layout and outputs_v2 import from there; no private imports remain.
- M3: SUMMARY.md states the base rule (update k uses base + k - 1) and an "expected final revision" per workbook: 43, 49, 34, 11, 18, 5, 24, 35, 7, 6. Matches the list you gave. Test added.
- m1: plain-text family test asserts the family names.
- m6: page property generator never produces a heading-only block (data counts 1..3, add_heading inserts heading + data, mutations that leave a heading-only block are rejected); guard removed. New test: heading-only target raises ValueError naming the sheet. Note: only some heading-only shapes raise (e.g. [H] -> [H, H]); a trailing heading-only block after a data row is placeable and does not raise, so the test uses the shape that does.
- m8: `_Differ.__init__` raises if heading_source does not start in column A. Test; failed before the fix.
- m9: `_apply` raises ValueError naming the sheet for out-of-range formatCells and copyCells rows (source and target). Test; failed before (IndexError).
- m17: `_sheet_edits` takes a render callable, so `render_page`/`render_glossary` run inside the guard; ValueError becomes a `"<tab> / <sheet>: ..."` problem line. Two tests (page not starting with a heading; Glossary render failure via monkeypatch).
- m12: `build()` deletes only `*.json` and `SUMMARY.md`. Test keeps notes.txt and keep.md.
- m13: tests use `links.family_linker`/`page_link`/`load_*`. Parity test over all 10 workbooks (Glossary Family link cells in migration writeCells == `glossary_link_edits` link cells; also count equals glossary rows). Test that every page's A1 link is `[◀ Glossary](<url>#sheet-<id>)` (one A1 writeCells per page). Synthetic ghost-family test also asserts no edit for that sheet.
- m14: unused imports removed (`cells`, `PAGE_COLUMNS`, `csv` in migrate_layout; `Iterable` in layout.py; unused ones in the touched test files). pyflakes is clean on the four modules and links.py.
- m15: `glossary_groups` raises ValueError naming the workbook tab if the V2 rendering has fewer rows than `len(book.glossary) + 1`. Unreachable with real data; tested by monkeypatching render_glossary. Check sits before the header assert.
- Plan follow-ups F1-F4 appended to docs/superpowers/plans/2026-12-14-reference-layout.md.

## out/layout changes
03.base25.json and SUMMARY.md only (SUMMARY: wording, final revisions, 03 group order).

## Suite
Full suite after the main commit: 429 passed in 10:54. The last commit only removes unused test imports; the three affected focused files were re-run and pass.
