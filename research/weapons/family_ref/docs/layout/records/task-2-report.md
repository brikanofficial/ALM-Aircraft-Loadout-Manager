# Task 2 report: rendered-row diff and simulator

Commit 2b108cc "Generic rendered-row diff and simulator for layout V2". Files: famref/sheetdiff.py (new), tests/test_sheetdiff.py (new). Nothing else touched (fixwave only imported for CHUNK).

## Implemented
- grid, simulate_rendered, rendered_diff_edits(sheet, old, new, heading_source).
- Diff compares json keys of (kind, cells) (dict cells are unhashable); original values emitted.
- Replace opcodes: leading rows of the same class (heading/group, data/gap, link, header) are rewritten in place over their changed span; remaining old rows deleted (chunks of 15, bottom first); the run is inserted.
- Placement: below a data row directly; below the header row only when every inserted row is heading/group and no data row is above. Otherwise re-anchoring: overwrite the first m rows below (same format each) with the first m rows of run+below, until the last overwritten row is a data-format row, then insert the next len(run) rows below it. Covers new first block, new first group, new first family under the first group, data row right after a heading, and heading-only blocks followed by gap rows.
- Insert chunks of 15; heading/group rows get copyCells from heading_source (if that row is not a heading in the working state, the first heading row is used); gap rows are never written; contiguous non-gap rows share one writeCells.
- A working copy of the grid is kept while emitting, and the result is checked against grid(new) before return (ValueError naming the sheet on mismatch).
- Simulator also handles insertRows above/below, setSheetSettings and fitColumns (no-op), formatCells (bold + fill D9D9D9 or #D9D9D9, in e["format"] or on the edit, ranges in "ranges" or "range"), writeCells past the end (rows get format data), null clears, copyCells (multi-row/column), deleteRows. Other kinds or another sheet raise ValueError.

## Tests
RED: `python3 -m pytest -q -p no:cacheprovider tests/test_sheetdiff.py` -> collection error (ImportError, famref.sheetdiff missing).
GREEN: same command -> 15 passed (0.35s). Full suite: 398 passed in 605s.
Seeded property tests (300 page cases, 200 Glossary cases) check simulate == grid(new) and weight <= 64 for every edit.

## Self-review / concerns
- Anchor on a gap row: the overwrite path accepts an existing gap row as the last overwritten row (it has data format), e.g. adding a data row right after a heading that is followed by gap rows. The brief says "data row"; this is the same format, but flag it.
- ValueError (no placement) is raised for a page whose block is heading-only with no data row to anchor on (e.g. old page [H] gaining a data row). In a 3000-case random run about 7.5% raised, all heading-only situations in the test's allowed class. Real pages have data rows, so Task 3/4 should not hit it, but Task 4 should expect it.
- formatCells edit shape (ranges/range, format nested or flat) is guessed from the plan text; Task 3 must match one of those spellings.
- heading_source must point at a heading row; a deleted source row is handled by falling back to another heading row.
