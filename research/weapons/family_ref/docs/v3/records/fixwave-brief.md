# Final-review fix wave: branch `specs` (BASE 98b0913)

The whole-branch review found no Critical issues, eight Important ones and eleven Minor ones. The controller ruled on each one below.

Work in two parts, in this order:
- **Part A** makes the send to the owner's live sheets safe. The send comes right after this wave, so Part A must be finished.
- **Part B** fixes the refresh and research-round tools. They will not be used until a later request, but they ship on this branch.

Commit after each part, or more often. Run focused tests while working, the full suite once after Part A and once at the end (`python3 -m pytest -q -p no:cacheprovider`, about 7 minutes, 600000 ms timeout). Rebuild the generated files when an item says so.

Global rules:
- Every global constraint in the plan still binds you: /home/claude/family_ref/docs/superpowers/plans/2026-12-14-variant-specifications.md.
- Rounds 2–5 and the layout V2 build (`out/layout`) must rebuild byte-identically.
- `famref/edits.py`'s `cells()` and `pack_groups` must not change behavior for V1/V2 or rounds. Put any V3-only counting in `famref/migrate_v3.py`.

---

## Part A: send safety

### A1. Widen before formatting; MK 46 first in workbook 05 (review I1)

Today `_format_page` is sent before the label write and the copyCells that widen the page (migrate_v3.py:180–189). On 217 sheets the formatCells ranges reach past the widest write so far. The real API may refuse that, and sheetsim cannot see it.

- In every page's groups, send the label and option-name writes and copies before any formatCells or other edit that names columns past the page's current width.
- Make sheetsim refuse a formatCells, copyCells (source or target) or fitColumns range that reaches past the sheet's current column count. Grids already wider stay valid. The current build must then pass, proving the order.
- In workbook 05's file, put the groups of the rewritten page (`--rewrite`) before every other page's groups. If its shapes are refused, nothing else in 05 has been sent.

### A2. Format only where formats matter, and count formatted cells (review I1, M4)

V2 pages carry formats only in A–K. The V3 send formats whole rows to the last option column: 02's largest update formats 24,455 cells, and the API's roughly 5,000-cell update limit may count them.

The ruling:
- "Plain" (bold false, fill none) is sent on A–K only, as V2's formats were. Inserted rows can only inherit formats that exist in A–K.
- Bold is sent only across a row's used width: the label and option-name rows over A..last, the page header and Operators header over A–K.
- Headings are bold and gray over A–K on every page, including the rewritten MK 46. This makes MK 46 match the other pages (review M4).
- The rewritten page alone clears bold and fill over its full live width first. Its old template may have formats out there.
- The Confidence cellControl stays on column H only.
- In migrate_v3's packing (`_cut`), count writeCells cells, formatCells range areas and copyCells source areas together against MAX_CELLS (5,000) per update. Keep the weight limit (64). `famref.edits.cells` stays unchanged.
- The final grids (sheetsim per-row format records) must stay equal to `grid_v3(render_page_v3(...))`.

### A3. Fit only the option columns (review M3)

The spec says "the tool fits them". Ruling: after its formats, each converted page gets one `fitColumns` for L..last only, when last is past K. Columns A–K keep the owner's widths: K holds long notes, and fitting it would make it very wide. sheetsim treats fitColumns as no grid effect, and it is subject to the A1 width check.

### A4. MK 46 rewrite: list every cell it overwrites (review I2)

`rewrite_groups` (migrate_v3.py:216–245) replaces the whole page. The approved design allows replacing only the typed Specifications values and the label typos.

- Add `overwritten_cells(sheet, rows, link, options, specs, live) -> list[tuple[str, object, object, str]]`. It returns (A1 cell, live value, new value, kind) for every live cell whose value the rewrite changes or clears. Compare the way `page_differences` compares.
- `kind` is "specifications" for cells in the live page's Specifications store, label and option-name rows (the approved replacements), and "owner" for every other cell. That includes the heading, operator rows, notes and any Real world values.
- Write the full list into SUMMARY.md under the rewritten page, "owner" cells first, so the owner can approve them before the send.
- The build prints the count of "owner" cells to stdout.
- Test: tests/test_migrate_v3.py:178's fixture (a hand-typed 1965 in G4) must be listed as an "owner" cell. A note placed far below the page must be listed too.

### A5. Tie the live check to the rebuild (review I5)

- `--base NN=REV` now requires `--live NN=FILE`.
- FILE is either an .xlsx download of the workbook or a JSON object {sheet name: readCells result ({"rows": {...}, "dropdowns": [...]})}.
- The build compares every page of that workbook with its V2 rendering (`page_differences`). Every page that differs is left alone and listed in SUMMARY.md with its differences. The exception is a page given by `--rewrite NN SHEET`, which takes its live grid (and dropdown id, when the file has one) from FILE. The `FILE` argument of `--rewrite` goes away; `--live` supplies it.
- A page missing from FILE is an error.
- `--leave` stays as an extra manual override.
- The .xlsx loader:
  - returns the readCells shape: values as the API reads them, text without a leading apostrophe, numbers as numbers;
  - turns a hyperlink cell into the text the comparison needs, so an unchanged V2 page compares equal.
- Test with .xlsx files written by openpyxl from V2 renderings, including the A1 link. The controller will check it against a real download of an unchanged workbook before using it on 05.

### A6. Option columns: one column per key within [Guidance] (review I3)

`option_list` (specs.py:169–185) keys columns by (group, key). Mod authors place the "Flight Profile"/"Seeker" comment lines differently, so 138 keys get two or three columns, and in 214 blocks one option's values sit in different columns. That defeats the owner's goal of options "listed neatly next to each other … for easy comparison".

The ruling:
- A column is one (INI section, key). The three Guidance groups are one INI section, [Guidance].
- Each [Guidance] key gets one column, placed in the group (Guidance / Flight profile / Seeker) where it is first seen, in workbook page order. Group order and first-seen order are otherwise unchanged.
- A key found in two different INI sections, such as [General] and [WarheadData], keeps one column per section.
- Rebuild out/v3, and update the tests that count option columns.
- Test: two files that place SeekerFOV under different comment lines give one SeekerFOV column. The value of every store sits in it.

### A7. Config comments and empty values (review M1, M2)

- specs_snapshot.py:26: strip `//` comments wherever they start (`//.*$`). First check that no value in the snapshot contains "://". If one does, keep those values whole and say so in your report.
- specs.py:59: `cell_value("")` returns None, not a lone apostrophe.
- Rebuild data/specs from /home/claude/specs-snapshot with `python3 -m famref.specs_snapshot build /home/claude/specs-snapshot`, then rebuild out/v3.

### A8. A verifier for after the send (review I4)

Add `famref/verify_v3.py` with the CLI `python3 -m famref.verify_v3 NN FILE`. FILE is an .xlsx download or a readCells JSON, as in A5. Use the A5 loader.

- For every page the send converted, compare every cell (A1 decoded as in A5, values decoded) and each row's bold and fill against the expected V3 grid (the same grid the simulation checks).
- The rewritten page is compared with its rewrite rendering.
- Pages left alone are listed as skipped.
- Print mismatches as `<sheet>!<cell>: expected …, found …` and exit non-zero if there are any.
- Test: one wrong digit in an .xlsx made from a simulated workbook is reported. An exact copy reports none.

### A9. SUMMARY row numbers (review M10)

SUMMARY.md names live sheet rows (V2 rows today), not model indexes. It also lists the folded designer row of the rewritten page.

---

## Part B: refresh and research rounds (outputs_v3.py, pageparse.py)

### B1. Never restore what the owner deleted or re-coded (review I6)

- `refresh_edits` and `round_edits` both take `last_written` (keyword).
- In a round, an operator code with no live row that is present in last_written for that block is a conflict line ("deleted or re-coded since the last write"), not an insert.
- Before inserting a code, also look among the block's `extra` rows for a row whose B is that code. If there is one, it is a conflict line, not an insert.
- In a refresh, insert a (store, source) row only when the pair is in neither the live page nor last_written. A pair that last_written has and the live page lacks is reported as a note line, not re-inserted.
- `refresh_edits` returns (edits, notes) like round_edits. Update callers and tests.

### B2. Match store rows by store and bare source; keep tool text current (review I7, deferred m15, m19)

outputs_v3.py:183–185 matches the whole B text. That text includes " (alias of X)", "; target copy unconfirmed" and the mod's display name.

- Match on (store id compared case-insensitively, bare source name). The bare name is B with every suffix that `specs._source_label` can add removed; derive the list from that code.
- On a matched row:
  - rewrite B to the current label when the live B is a tool label for that source;
  - rewrite C to the current marker (or blank) when the live C is tool text: blank, "✓ … aircraft…" in any of its forms, or "not found".
  - Leave other C text alone.
- When a row's file is gone, C becomes "not found" and its values are kept. When the file returns, the marker comes back.
- Test: 07 › SSQ-101 with precedence rule first_enabled_wins gives no "not found" and no duplicate row.

### B3. A store with no file anywhere writes no value cells (review I8)

Such a row gets B = "not found" only when B is blank. Its D onward is never written.

Test: ("TODO", None, None, "check the warhead weight", "ask Brikan") keeps its text.

### B4. New stores from "Store(s) in game" (review M7, deferred m16)

A refresh also adds store rows for store ids listed in the block's operator rows' column I (comma-separated) that have no store row and are not in last_written. They go below the last store row.

### B5. Parser (review M6, M11, deferred m9)

- A Specifications label, option-name, Real world or Operators header row outside any block raises ValueError naming the sheet. Example: a renamed first heading.
- The Operators table is the contiguous run after its header, up to the first fully blank row. Non-blank rows after that blank (gap-row notes) go to `extra`.
- Store ids are compared case-insensitively.

### B6. Inserts within the weight limit (review M9, deferred m22)

Split any insertRows of more than 16 rows into several of at most 16.

Also: refresh formats rewritten label and option-name rows (bold, and wrap on names), and new store rows plain with H cellControl none (review M5).

### B7. Load order (review M8, deferred m7)

- specs.py:76: an out-of-range `active_list` raises ValueError.
- specs_snapshot.py:44/57: pick load-order lists by section name (`[LoadOrder]`, `[LoadOrderProfile_Main]`), not by position. data/specs/load_order.json must stay the same.

### B8. Tests (deferred m17, m18, m21)

- A round where rows moved between the last write and the live read: two note rows inserted above block A, the owner's changed cell kept, one conflict.
- Two blocks with several new operator codes and several new sources each.
- Remove the dead conditional at tests/test_pageparse.py:886 and the no-op `new[0:0] = []` at tests/test_outputs_v3.py:714.

---

## Report

Append to /home/claude/family_ref/.superpowers/sdd/2026-12-14-variant-specifications/fixwave-report.md:
- per item, what you changed, the commit, and the covering tests;
- the full-suite outputs;
- the new out/v3 totals (updates, edits, characters) and the per-workbook option counts before and after A6;
- the count of "owner" cells A4 lists for MK 46 in the current build;
- anything you could not do, with the reason.

Reply with only: Status, commits, one-line test summary, concerns, and the report path.
