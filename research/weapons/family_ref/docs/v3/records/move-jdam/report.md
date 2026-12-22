# Report: move GBU-31, GBU-32, GBU-75 from Air-to-surface missiles (02) to Bombs (03)

Branch `move-jdam` (from main f7ef5b6). Status: DONE. Nothing was sent to any sheet.

## Built
- `data/v3_moves.tsv` (3 rows), `data/v3_options/NN.json` (frozen with `python3 -m famref.v3model freeze`; counts 01 92, 02 153, 03 89, 04 33, 05 79, 06 66, 07 24, 08 7, 09 6, 10 0; 03 = the 85 sent + Seeker PassiveRadarGuidanceFrequencies, Frequency, PeakPower, RangeGate).
- `famref/v3model.py`: `v3_books`, `v3_options`, `apply_moves`, `moved_sheets`, `freeze`.
- `verify_v3` and `docs/v3/make_expected_lengths.py` use the V3 model by default; `--model migration` keeps the old check. `docs/v3/expected-lengths.json` regenerated (02: 69 pages, 03: 67; other workbooks unchanged).
- `famref/sheetsim.py`: addSheet, deleteSheet, moveSheets, makeDropdown. `famref/edits.weight`: addSheet, deleteSheet and makeDropdown weigh 4 (as insertRows; past files hold none of these kinds, so past builds are unchanged).
- `famref/move_v3.py`: `phase1` / `phase2` CLI, output `out/move1/`.

## RED / GREEN
- v3model tests: run with the module and data files moved away: 4 failed, 4 errors; then GREEN 10 passed.
- verify tests: run against the old verify code: 3 new tests failed; GREEN 7 passed.
- sheetsim tests: 5 failed before; 5 passed after.
- move_v3: RED only as a missing module (I drafted the module before the tests; I did not get a finer RED). GREEN 18 passed, after fixing two bugs the tests found: a format comparison that counted rows below the page, and two wrong expectations in my own tests (GBU-31 has two Glossary rows, one per guidance group; 02 has 69 pages + Glossary after the move).
- Full suite: `python3 -m pytest -q -p no:cacheprovider`: 604 passed in 789 s. Rounds 2-5, out/layout and out/v3 rebuild tests are green.

## Phase 2 dry run on the real downloads (post/02.xlsx, post/03.xlsx + three faked empty sheets + fake fragments + a master Glossary built from the model)
| file | updates | edits | chars | max weight | max ops | max cells | longest null run |
|---|---|---|---|---|---|---|---|
| 02.base191 | 1 | 6 | 320 | 28 | 6 | 0 | 0 |
| 03.base120 | 9 | 350 | 56912 | 56 | 60 | 1250 | 7 |
| master.base300 | 1 | 3 | 815 | 3 | 3 | 6 | 0 |
03: 3 new pages, 64 existing pages given 4 columns (CK:CN), Glossary diff. 02: Glossary diff, then 3 deleteSheet. Simulated results equal the V3 grids on every touched page; untouched pages are unchanged. A second run on the moved state gives no edits. Phase 1: one update, 3 addSheet + 3 moveSheets (GBU-31 after GBU-24, GBU-32 after GBU-31, GBU-75 after GBU-53); the simulated sheet order equals Glossary + V3 page order.

## Decisions taken (most conservative option)
- New pages: the migration's formats minus its `cellControl none` resets (a blank sheet has no dropdown to remove), plus bold + gray on heading rows A:K. One makeDropdown per run of heading / operator rows (GBU-31: 4, GBU-32: 2, GBU-75: 2), because a makeDropdown takes one range and its id is unknown inside the same update.
- Existing pages: one writeCells per block (label row + names row, 4 columns CK:CN). The Seeker run continues the group of the column before it, so the label row writes only nulls (4). Bold on both rows, wrap on names, fit CK:CN.
- Glossary guidance order for 03 uses the Bombs tab's master order; the new guidance types ("IR homing", "Active radar") sort in after the known ones if not already there.
- The simulator cannot see dropdown / wrap flags in an .xlsx download; for existing pages they are taken from the expected page.
- Sheet-level checks: a page may keep differences from the V3 model that it already had (see concerns), but gets no new ones.

## Concerns
1. The post-send 03 download differs from the model on Type 500 A9 / A20 (live `plaaf_500-Ⅱ` / `Ⅲ` capital, model `ⅱ` / `ⅲ`), also under `--model migration`. Left alone (not in scope); phase 2 tolerates it, but verify_v3 on 03 will keep listing it.
2. `docs/v3/expected-lengths.json` now describes the moved state (02 69 pages, 03 67). `check_lengths.py` before the move is sent will report 02 / 03 differences.
3. Phase 2 needs the three new fragments in `data/fragments/fragments_03.json` before it runs (it refuses otherwise, naming the sheet). The tests fake them.
4. The master file must be a live master with a "Glossary" tab; the dry-run master was built from the model, not downloaded.
5. deleteSheet removes whole sheets: the owner's yes is needed before 02's file is sent. Send 03 first.
6. The API shapes for addSheet / moveSheets / deleteSheet / makeDropdown come from topic.sheets and topic.sheets-dropdowns; nothing was sent to test them. Weight 4 for addSheet / deleteSheet / makeDropdown is my reading of "fewer if many add a sheet or make a dropdown".
7. test_move_v3 takes about 5 minutes (it rebuilds the model and runs phase 2 on the real downloads).
