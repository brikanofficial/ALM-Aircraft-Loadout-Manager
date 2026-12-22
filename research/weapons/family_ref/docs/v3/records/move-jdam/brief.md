# Move GBU-31, GBU-32 and GBU-75 from Air-to-surface missiles (workbook 02) to Bombs (workbook 03)

Repo: /home/claude/family_ref (Python 3, pytest). Branch: create `move-jdam` from main (f7ef5b6) and work there.

## Background

famref builds edits for 10 live "ALM weapon reference" workbooks (Claude Docs Sheets). All 10 are now in layout V3: every variant block has a Specifications table with one column per config option.
- `famref/layout.py`: `render_page_v3`, `grid_v3`, `render_glossary` with V2 for the Glossary.
- `famref/migrate_v3.py`:
  - the one-off V2→V3 build;
  - helpers `_write_sparse`, `_format_page`, `_fit`, `_cut`, `api_ops`;
  - `workbook_options`.
- `famref/verify_v3.py`: compares a live .xlsx download with the expected V3 grids.
- `famref/sheetsim.py`: simulates the edits. It refuses formats or copies past the sheet's width, and non-option text in dropdown cells.
- `famref/outputs_v2.py`: has the Glossary diff machinery: `_sheet_edits`, `rendered_diff_edits`, `simulate_rendered`.
- `famref/links.py`: `load_fragments`, `family_linker`, `page_link`, `master_link_edits`. Fragments live in `data/fragments/fragments_NN.json`.
- `famref/outputs_v2.live_after_layout()` gives the books as they were sent (`CategoryBook`: tab, glossary rows, pages, groups).
- The master weapon list has a "Glossary" tab: A = Family link to its page, B = Category link to that workbook's Glossary, then C/D. It is sorted A–Z by family, then category (`famref.xlsx_out.master_rows`).

The owner asked, in sheet comments, to move these three JDAM families into the Bombs reference workbook. Only the reference sheets change. The master list's weapon tabs stay as they are, and nothing in the past builds may change: rounds 2–5, out/layout and out/v3 must rebuild byte-identically, and all existing tests stay green.

## Binding rules (the controller's rulings)

1. **The moves are data.** Add `data/v3_moves.tsv` with the header `family	from_tab	to_tab` and three rows: GBU-31, GBU-32 and GBU-75, each `Air-to-surface missiles` → `Bombs`. The moves apply only to the V3 model below, never to the rounds, layout V2 or migrate_v3 builds.
2. **The V3 model:** new module `famref/v3model.py`.
   - `v3_books(root=ROOT) -> dict[str, CategoryBook]` is `live_after_layout(root).books` with each move applied:
     - the family's GlossaryRow, its page (`pages[sheet]`) and its `groups[sheet]` move from from_tab's book to to_tab's book;
     - the sheet name stays the same, and it is an error if the target already has that name (case-insensitive);
     - glossary and pages are re-ordered the way `build_books` orders families (`(f.casefold(), f)`).
   - `v3_options(n, root=ROOT) -> list[(group, key)]` is the frozen column order of workbook n.
     - Store it in `data/v3_options/NN.json` for all 10 workbooks.
     - For each workbook, the base list is exactly the `workbook_options` list the send used (computed from the `live_after_layout` books, the data in the repo now). Check it against `out/v3-send/PLAN.json` / SUMMARY counts.
     - Then append, in `option_list` order, every key that the V3 book's stores need and the base list lacks.
     - Write the files with a CLI (`python3 -m famref.v3model freeze`) and commit them. 03 ends up with 89 entries: the 85 sent plus Seeker `PassiveRadarGuidanceFrequencies`, `Frequency`, `PeakPower` and `RangeGate`, in option_list order. The other workbooks keep exactly what was sent: 02 stays at 153 (vanished keys keep their columns, per ruling R5).
3. **Verification uses the V3 model.**
   - `verify_v3` and `docs/v3/make_expected_lengths.py` must render expected pages from `v3_books` and `v3_options`, for every page of the V3 book except pages a PLAN lists as left alone.
   - Keep a way to verify the migration as it was, for example the current behavior behind `--model migration`. Make the V3 model the default.
   - Existing tests that pin the migration behavior keep passing.
4. **The move builder:** new module `famref/move_v3.py`, CLI `python3 -m famref.move_v3 <phase1|phase2> ...`, output under `out/move1/`.
   - **phase1** `--base 03=REV`: for the target workbook, one update.
     - `addSheet` for each moved sheet;
     - `moveSheets` so each new sheet sits right after the sheet before it in the V3 book's page order. Use the Glossary for the first position if needed.

     Write `out/move1/03.phase1.base<REV>.json`. The controller sends it, reads readSheets, and adds the new sheets' linkFragments to `data/fragments/fragments_03.json` before phase 2.
   - **phase2** `--base 02=REV --base 03=REV --live 02=FILE --live 03=FILE [--master FILE --base master=REV]`. FILE is an .xlsx download or readCells JSON, read with `famref.livefile.load_live_file`. The 03 file is taken after phase 1, so it has the new empty sheets. The phase writes `out/move1/02.base<REV>.json`, `03.base<REV>.json`, optionally `master.base<REV>.json`, and `SUMMARY.md`.
     - **New pages in 03.** For each moved sheet, the V3 rendering with `v3_options("03")`:
       - written sparsely into the blank sheet, with no writeCells holding a run of 8 or more nulls;
       - the page formats as the migration gives them;
       - `setSheetSettings` lastFrozenRow 3, lastFrozenColumn "A";
       - fitColumns L..last, last in its update;
       - the Confidence dropdown on H of the heading and operator rows only. A new sheet has no dropdown: create it with `makeDropdown`, options High, Medium, Low with color none. Read the Sheets guide first: load `mcp__Claude_Docs__guide` with ToolSearch and call it with items `["topic.sheets-dropdowns"]`. Use the shape it gives, and as few dropdowns as it allows.
     - **Existing pages in 03.** Parse each live page with `pageparse.parse_v3`. For every block, append only the new option cells to the label row and the option-name row: the group label at the start of a new run (no label if the run continues the group of the column before it), the names, bold, and wrap on the names. Store rows get no writes: the new keys are absent from their files. Respect widen-before-format, and add fitColumns for the new columns only. Do not touch any other cell.
     - **Glossaries.** For 02 and 03, the V2 Glossary diff from the live Glossary to the V3 book's Glossary, with links built from the fragments (03 must have the new fragments), checked by the existing Glossary simulation.
     - **Deleted sheets in 02.** `deleteSheet` for each moved sheet. sheetsim must learn addSheet, deleteSheet and moveSheets, keeping sheet order where it matters.
     - **Master** (only with `--master`). For each moved family, writeCells A:B of its master Glossary row, found by family name in the live master Glossary, with A = `[family](<03 url><new fragment>)` and B = `[Bombs](<03 url>#sheet-<03 glossary_sheet_id>)`, the same markdown form `master_link_edits` writes. Refuse if a family's row is not found exactly once.
     - **Packing.** Per update: weight ≤ 64, at most 60 API operations (`api_ops`), and V3 cells ≤ 5000. Edits in order, fitColumns last. Simulate every workbook's updates on the live grids, and require that the result equals the V3 model's expected grids for every page the move touches, and that untouched pages stay unchanged.
5. **Tests first** (watch them fail): the model move and its ordering; frozen options and the appended keys; phase1; phase2 against the real downloads. The owner's post-send downloads are `/home/claude/live-downloads/post/02.xlsx` and `03.xlsx`. For tests, fake the phase-1 sheets: add three empty sheets to a copy of the 03 grid and fake their fragments. Also test: no long null runs; the dropdown rule; the limits; that the master rows are found; and that a second run on the moved state produces no edits.
6. Run the focused tests, then the full suite once (`python3 -m pytest -q -p no:cacheprovider`, about 12 minutes; run it in the background with a long timeout, or split it). Commit by path (no `-A`, no `.superpowers`, no `__pycache__`).

Do not send anything to any sheet. Do not dispatch subagents. Write your report to `/home/claude/family_ref/.superpowers/sdd/2026-12-15-move-jdam/report.md`: what you built, the RED and GREEN evidence, the phase-2 dry-run numbers on the real downloads (updates, edits, characters, max ops, longest null run), and your concerns. Reply with only: Status, commits, a one-line test summary, concerns, and the report path.
