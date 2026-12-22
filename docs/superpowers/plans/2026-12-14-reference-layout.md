# Reference Workbook Layout (V2) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move the 10 reference workbooks to a new layout and keep the famref build working on it:
- a "◀ Glossary" link row on every page;
- two blank rows between variants;
- the Glossary reordered (country, family, guidance), grouped by guidance type and sorted.

**Architecture:**
- **New rendering layer.** `famref/layout.py` turns the unchanged page and Glossary model into sheet rows, for layout V1 (today) or V2 (new). A generic rendered-row diff in `famref/sheetdiff.py` turns two renderings into edits.
- **Migration.** A one-off build, `famref/migrate_layout.py`, takes the live sheets from V1 to V2.
- **Later rounds.** `famref/outputs_v2.py` gives them the V2 diffs.
- **Old rounds untouched.** Rounds 2–5 stay on V1 and rebuild byte-identically.

**Tech Stack:** Python 3, openpyxl and pytest, as in the existing famref package. The live Sheets are edited through the Claude Docs workbook API (`applyEdits`).

**Spec:** `docs/superpowers/specs/2026-12-14-reference-layout-design.md`

## Global Constraints

- Spreadsheet only: no ALM code, build or version change. The master list and its Glossary tab get no edits in this plan.
- Rounds 2–5 must keep rebuilding byte-identically. The existing golden tests stay green, and nothing in `famref/round2.py` … `famref/round5.py`, `fixwave.page_diff_edits` or `fixwave.simulate` changes behavior.
- Page layout V2:
  - row 1: cell A1 = `{"markdown": "[◀ Glossary](<workbook url>#sheet-<glossary_sheet_id>)"}`;
  - row 2: the 11 column headers (`PAGE_COLUMNS`);
  - row 3: the first variant heading;
  - exactly 2 blank rows above every later heading;
  - frozen: `lastFrozenRow` 2, `lastFrozenColumn` "A".
- Glossary layout V2:
  - row 1 headers `["Designer country", "Family", "Guidance group", "Designations", "Operators"]`, frozen at row 1 and column A;
  - then one group per guidance type. Each group starts with a heading row: A = the type's label, bold, fill `D9D9D9` across A:E.
  - Then come that type's families, sorted by (Designer country, Family, Guidance group), case-insensitive A–Z.
  - The Family cell is the existing link markdown to the family's page; plain text if the family has no page.
- Guidance types of a family are its `GlossaryRow.guidance` split on `"; "`. A family with several types appears under each one, and column C keeps the full string.
- Group order: the order in which guidance values first appear, by row number, in the matching master-list tab of the live master. Values not found there go after, A–Z. A family with an empty guidance value goes in a last group labeled "No guidance listed".
- Edit limits per update: weight ≤ 64 (insertRows and deleteRows weigh 4 per row, sortRows 5, any other edit 1) and ≤ 5,000 cells. Use `famref.edits.pack_updates` and `pack_groups`.
- Base revisions for the migration (live after round 5): workbooks 01=28, 02=30, 03=25, 04=8, 05=13, 06=4, 07=13, 08=25, 09=6, 10=5. Master 236 (untouched).
- Workbook URLs, nodes and `glossary_sheet_id` come from `data/workbooks.tsv`. Page linkFragments come from `data/fragments/fragments_NN.json`.
- Use US English in every written string. No workflow words ("round N", "ruling", "PHASE") in cell text.

## Review Focus

1. **Multi-guidance families after later updates.** When one of these families' operators or designer changes in a later round, every one of its Glossary rows must change together, and a designer change must re-sort each copy inside its group. Tested in Task 4.
2. **Families with no page** (placeholders in "Other"). Their Glossary row must be plain text with no broken link, and the migration must not try to edit a page that doesn't exist. Tested in Tasks 1 and 3.
3. **Pages with one variant or one row.** They get no blank rows, and a page whose first model row is not a heading must raise a clear error instead of writing a bad layout. Tested in Task 1.
4. **A new variant heading added later.** It must arrive with its 2 blank rows above it and the heading format copied from row 3. Its blank rows go in below a data row, never below or above a heading. Tested in Tasks 2 and 4.
5. **Guidance values missing from the master tab order** (for example a value only on hidden-sheet rows). They must still get a group, after the known ones, and never be dropped. Tested in Task 1.

---

### Task 1: Layout rendering (`famref/layout.py`)

**Files:**
- Create: `famref/layout.py`
- Test: `tests/test_layout.py`

**Interfaces:**
- Consumes: `famref.pages.PageRow`, `famref.pages.page_cells(p) -> list`, `famref.pages.PAGE_COLUMNS`, `famref.books.GlossaryRow`, `famref.books.CategoryBook`, `famref.model.MasterRow`.
- Produces:
  - `Layout` (frozen dataclass: `name: str`, `top_rows: int`, `variant_gap: int`, `glossary: str`):
    - `V1 = Layout("V1", 1, 0, "family-first")`;
    - `V2 = Layout("V2", 2, 2, "grouped")`.
  - `Rendered` (frozen dataclass: `kind: str` in {"link","header","heading","data","gap","group"}, `cells: tuple`, `index: int | None`). `index` is the model row index for "heading"/"data", and the Glossary row index for Glossary data rows.
  - `render_page(rows: list[PageRow], layout: Layout, link: str | None = None) -> list[Rendered]`. V2 needs `link`, the A1 markdown target URL. The result covers sheet rows 1..N in order.
  - `page_row_number(rows: list[PageRow], index: int, layout: Layout) -> int`
  - `guidance_order(master: list[MasterRow], tab: str) -> list[str]`
  - `render_glossary(book: CategoryBook, layout: Layout, order: list[str] | None = None, family_link: Callable[[GlossaryRow], str | None] | None = None) -> list[Rendered]`
  - `GLOSSARY_V2_COLUMNS = ["Designer country", "Family", "Guidance group", "Designations", "Operators"]`

- [ ] **Step 1: Write the failing tests**

```python
from famref.layout import V1, V2, render_page, page_row_number, guidance_order, render_glossary, GLOSSARY_V2_COLUMNS
from famref.pages import PageRow, PAGE_COLUMNS
from famref.books import GlossaryRow, CategoryBook

H = lambda d: PageRow(heading=True, designation=d)
D = lambda d, op="USA": PageRow(heading=False, designation=d, operator=op, operator_country="United States")

def test_v1_page_is_header_then_rows():
    out = render_page([H("A"), D("A"), H("B"), D("B")], V1)
    assert [r.kind for r in out] == ["header", "heading", "data", "heading", "data"]

def test_v2_page_has_link_header_and_two_gap_rows_before_later_headings():
    out = render_page([H("A"), D("A"), H("B"), D("B"), H("C"), D("C")], V2, link="https://x/a#sheet-g")
    assert [r.kind for r in out] == ["link", "header", "heading", "data", "gap", "gap", "heading", "data", "gap", "gap", "heading", "data"]
    assert out[0].cells[0] == {"markdown": "[◀ Glossary](https://x/a#sheet-g)"}
    assert list(out[1].cells) == PAGE_COLUMNS

def test_v2_single_variant_page_has_no_gap():
    assert [r.kind for r in render_page([H("A"), D("A")], V2, link="u")] == ["link", "header", "heading", "data"]

def test_page_must_start_with_a_heading():
    import pytest
    with pytest.raises(ValueError):
        render_page([D("A")], V2, link="u")

def test_page_row_numbers():
    rows = [H("A"), D("A"), H("B"), D("B")]
    assert [page_row_number(rows, i, V1) for i in range(4)] == [2, 3, 4, 5]
    assert [page_row_number(rows, i, V2) for i in range(4)] == [3, 4, 7, 8]

def test_guidance_order_follows_master_tab_then_alphabetical():
    # master rows of one tab in row order: guidance "Unguided / none", "IR homing", "Laser" first seen in that order
    ...  # build three MasterRow stubs via dataclasses.replace on a minimal row
    assert guidance_order(rows, "Bombs") == ["Unguided / none", "IR homing", "Laser"]

def test_v2_glossary_groups_sorts_and_repeats_multi_guidance_families():
    book = CategoryBook("T", [GlossaryRow("AGM-65", "AGM-65", "United States", "IR homing; Laser; TV", "AGM-65A", "USA"),
                              GlossaryRow("Kh-29", "Kh-29", "Soviet Union / Russia", "Laser; TV", "Kh-29L", "SUN"),
                              GlossaryRow("AS.30", "AS.30", "France", "Laser", "AS.30L", "FRA")], {}, {})
    out = render_glossary(book, V2, order=["IR homing", "Laser", "TV"], family_link=lambda g: f"u#{g.sheet_name}")
    assert list(out[0].cells) == GLOSSARY_V2_COLUMNS
    labels = [(r.kind, r.cells[0], r.cells[1]) for r in out[1:]]
    assert labels == [("group", "IR homing", None), ("data", "United States", {"markdown": "[AGM-65](u#AGM-65)"}),
                      ("group", "Laser", None), ("data", "France", {"markdown": "[AS.30](u#AS.30)"}),
                      ("data", "Soviet Union / Russia", {"markdown": "[Kh-29](u#Kh-29)"}),
                      ("data", "United States", {"markdown": "[AGM-65](u#AGM-65)"}),
                      ("group", "TV", None), ("data", "Soviet Union / Russia", {"markdown": "[Kh-29](u#Kh-29)"}),
                      ("data", "United States", {"markdown": "[AGM-65](u#AGM-65)"})]
    assert out[2].cells[2] == "IR homing; Laser; TV"   # column C keeps the full list

def test_v2_glossary_unknown_and_empty_guidance_are_kept():
    # a value missing from `order` gets a group after the known ones; an empty value goes in "No guidance listed", last
    ...

def test_family_without_page_is_plain_text():
    # family_link returns None -> Family cell is the plain family name
    ...

def test_v1_glossary_matches_todays_columns():
    # V1: header = books.GLOSSARY_COLUMNS, rows in book.glossary order, Family first
    ...
```

The `...` bodies follow the same pattern as their neighbors: build the stub, then assert the exact list named in the comment.

- [ ] **Step 2: Run them to verify they fail**

Run: `python3 -m pytest tests/test_layout.py -q`
Expected: FAIL (ImportError: famref.layout)

- [ ] **Step 3: Implement `famref/layout.py`**
  - Family link markdown: `{"markdown": f"[{escaped family}]({url})"}`, using the same escaping as `famref.links._escape`.
  - A family appears in a group if that exact type is among its `"; "`-split types.
  - Sort key: `(designer.casefold(), family.casefold(), guidance.casefold())`.
  - V1 rendering stays exactly as today: header plus `book.glossary` order, with cells `[family link or name, designer, guidance, designations, operators]`.

- [ ] **Step 4: Run them to verify they pass**

Run: `python3 -m pytest tests/test_layout.py -q`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add famref/layout.py tests/test_layout.py
git commit -m "Layout V1/V2 rendering for pages and Glossaries"
```

### Task 2: Rendered-row diff and simulator (`famref/sheetdiff.py`)

**Files:**
- Create: `famref/sheetdiff.py`
- Test: `tests/test_sheetdiff.py`

**Interfaces:**
- Consumes: `Rendered` and `render_page` from Task 1, `famref.edits.weight`.
- Produces:
  - `rendered_diff_edits(sheet: str, old: list[Rendered], new: list[Rendered], heading_source: str) -> list[dict]`. Edits are bottom-up, in the kinds writeCells, insertRows, deleteRows and copyCells. `heading_source` is the one-row range whose format new heading and group rows copy: `"A3:K3"` for V2 pages, the first group row's `"A2:E2"` for V2 Glossaries.
  - `simulate_rendered(old: list[Rendered], edits: list[dict], sheet: str) -> list[tuple[str, tuple]]`. It returns (format kind, cells) per sheet row. Inserted rows inherit the format of the row they are inserted beside, and copyCells copies format and cells.
  - `grid(rendered: list[Rendered]) -> list[tuple[str, tuple]]`. It maps each rendered row to (format kind, cells), with format kinds {"link": "header", "header": "header", "heading": "heading", "group": "heading", "data": "data", "gap": "data"}. Gap rows are inserted below data rows, so they carry the data format. Every "simulates to" test compares `simulate_rendered(...) == grid(new_rendering)`.

Rules the tests pin:
- Rows whose kind and position match are rewritten only over their changed cells.
- Rows are inserted only below a "data" row, or below the "header" row when the page or Glossary has no data rows above the spot.
- An inserted "heading" or "group" row gets a copyCells of `heading_source` before its write.
- An inserted "gap" row gets no write: it stays blank.
- "link" and "header" rows are never inserted or deleted by this function.

- [ ] **Step 1: Write the failing tests**

```python
def test_cell_change_writes_one_cell_at_the_v2_row():
    # page [H(A), D(A) ioc None], change D(A).ioc to 1990 -> one writeCells at E4 (row 4 = first data row in V2)
    ...
def test_new_variant_block_inserts_gaps_heading_and_rows_and_copies_heading_format():
    # old [H(A), D(A)], new [H(A), D(A), H(B), D(B)] in V2 -> insertRows below row 4 count 4,
    # copyCells A3:K3 -> A7, writeCells A7 (heading) and A8 (data); simulate_rendered(old_render, edits, sheet) == grid(new_render)
    ...
def test_removing_a_variant_block_deletes_its_gaps_too():
    ...
def test_glossary_designer_change_moves_row_within_group():
    # V2 Glossary render before and after a designer change: simulate(old, edits) == new
    ...
def test_every_case_simulates_to_the_new_rendering():
    # property-style: for 20 random edits of a sample page (add/remove headings and rows, change cells),
    # simulate_rendered(render(old), rendered_diff_edits(...), sheet) == grid(render(new))
    ...
```

- [ ] **Step 2: Run them to verify they fail**

Run: `python3 -m pytest tests/test_sheetdiff.py -q` (expect ImportError).

- [ ] **Step 3: Implement**

Use `difflib.SequenceMatcher` over `(kind, cells)` tuples, as `fixwave.page_diff_edits` does. Emit edits bottom-up so earlier row numbers stay valid. Split inserts and deletes into chunks of at most 15 rows, as `fixwave.CHUNK` does, so one edit never weighs over 60.

- [ ] **Step 4: Run them to verify they pass**

Run: `python3 -m pytest tests/test_sheetdiff.py -q` (expect PASS).

- [ ] **Step 5: Commit**

`git commit -m "Generic rendered-row diff and simulator for layout V2"`

### Task 3: One-off migration build (`famref/migrate_layout.py`)

**Files:**
- Create: `famref/migrate_layout.py`
- Test: `tests/test_migrate_layout.py`
- Output (committed): `out/layout/NN.base<rev>.json` and `out/layout/SUMMARY.md`

**Interfaces:**
- Consumes:
  - from Task 1: `render_page`, `render_glossary`, `guidance_order`, `V1`, `V2`;
  - from Task 2: `simulate_rendered`;
  - the live state after round 5: `famref.round5.live_after_round4` plus the round-5 build, the same way `tests/test_round5_build.py` rebuilds it. Put this in `live_after_round5(root) -> LiveState` in `famref/round5.py` if it is not there yet; it adds code, changes no behavior, and must keep round 5's golden test green;
  - `famref.edits.pack_groups`.
- Produces:
  - `migration_edits(live: LiveState, root: Path) -> dict[str, list[dict]]`, keyed by workbook number;
  - `migration_files(live, root) -> dict[str, list[list[dict]]]`, file name to packed updates;
  - CLI `python3 -m famref.migrate_layout build [--out DIR]`.

Per page sheet, in this order inside one group (so packing never splits a page's top rows):
1. `insertRows {besideRow: 1, side: "above", count: 1}`
2. `writeCells {topLeft: "A1", rows: [[{"markdown": "[◀ Glossary](<url>#sheet-<glossary_sheet_id>)"}]]}`
3. `setSheetSettings {settings: {lastFrozenRow: 2, lastFrozenColumn: "A"}}`

Then, one group per gap, bottom-up: `insertRows {besideRow: <sheet row of the last data row of the previous block, after the link row>, side: "below", count: 2}`.

Per Glossary sheet, in one group:
1. `writeCells` of the whole V2 rendering from A1. Clear any V1 row beyond the V2 length with nulls; in practice V2 is always longer.
2. `formatCells` with `{font: {bold: true}, fillColor: {kind: "rgb", hex: "#d9d9d9"}}` over the group rows, A:E of each. (The sheet API takes a color object with lowercase hex; the bare string `"#D9D9D9"` was refused at send time.)
3. `fitColumns {columns: "A:B"}`.

Split the write into blocks under the cell limit if needed.

- [ ] **Step 1: Write the failing tests**

```python
def test_every_page_simulates_to_its_v2_rendering(live_after_round5):
    # for every workbook and page: simulate_rendered(render_page(rows, V1), page_edits, sheet) == grid(render_page(rows, V2, link))
    ...
def test_glossary_becomes_the_v2_rendering(live_after_round5):
    ...
def test_updates_respect_limits_and_bases(live_after_round5):
    # each update weight <= 64 and cells <= 5000; file names carry bases 01=28,02=30,03=25,04=8,05=13,06=4,07=13,08=25,09=6,10=5
    ...
def test_no_master_edits_and_no_page_for_placeholder_families(live_after_round5):
    ...
def test_rebuild_equals_committed_out_layout():
    ...
```

- [ ] **Step 2: Run them to verify they fail**

Run: `python3 -m pytest tests/test_migrate_layout.py -q`

- [ ] **Step 3: Implement**

Implement `migrate_layout.py` and the summary. SUMMARY.md lists, per workbook:
- pages changed;
- gap pairs inserted;
- Glossary rows before and after;
- groups in order;
- the multi-guidance families and their groups;
- updates and their base revisions.

- [ ] **Step 4: Build and test**

Run `python3 -m famref.migrate_layout build`, then `python3 -m pytest -q -p no:cacheprovider`. Expected: everything passes, including the old golden tests.

- [ ] **Step 5: Commit**

`git commit -m "Layout V2 migration build and out/layout"`

### Task 4: V2 outputs for later rounds (`famref/outputs_v2.py`)

**Files:**
- Create: `famref/outputs_v2.py`
- Test: `tests/test_outputs_v2.py`

**Interfaces:**
- Consumes: Tasks 1–3, `famref.round2.master_edits` and `master_glossary_cell_edits` (master side unchanged), and the `Outputs` structure of `famref.round2`.
- Produces:
  - `live_after_layout(root) -> LiveState`: the round-5 live state, marked `layout = V2`.
  - `layout_outputs(live: LiveState, books_after: dict, master_after: list, root: Path) -> Outputs`:
    - page edits from `rendered_diff_edits(render_page(old, V2), render_page(new, V2), "A3:K3")`;
    - Glossary edits from the V2 Glossary renderings with `heading_source` = the first group row;
    - each sheet is simulated, and a mismatch goes into `problems`;
    - everything is packed with `pack_updates`.
  - `page_row_number` used for every row number the next round's reports and chunk files print.

- [ ] **Step 1: Write the failing tests**

```python
def test_empty_change_makes_no_edits(): ...
def test_one_ioc_change_lands_on_the_v2_row():
    # a later page row behind two gap rows: topLeft row == page_row_number(rows, i, V2)
    ...
def test_new_heading_arrives_with_two_gaps_and_row3_format(): ...
def test_multi_guidance_family_rows_all_update_and_resort_on_designer_change(): ...
def test_master_side_matches_round2_functions(): ...
```

- [ ] **Steps 2–4: Run them failing, implement, run them passing**

Run: `python3 -m pytest tests/test_outputs_v2.py -q`, then the full suite.

- [ ] **Step 5: Commit**

`git commit -m "V2 outputs for later research rounds"`

### Task 5: Send the migration and verify (controller task; no code)

**Files:**
- Create: `docs/layout/SEND-LAYOUT.md`, the send instructions in the round-5 style.

Send instructions per workbook:
1. Read every workbook's revision and stop if any differs from its base.
2. Send the updates in file order. Each update's base is that workbook's latest revision.
3. Verify by reading back:
   - each workbook's Glossary A1:E10;
   - for every workbook, one page: rows 1–8, plus `readSheets` showing `lastFrozenRow` 2;
   - the first variant gap on the biggest page of each of 01, 02 and 07;
   - that the A1 link of a sample page opens the Glossary sheet (its fragment equals `glossary_sheet_id`).
4. Write the new revisions to `out/applied/LAST_LAYOUT_REVS.tsv` and commit only that file.

- [ ] **Step 1:** Write SEND-LAYOUT.md. Have a sender agent send workbooks 01–05, then a second one send 06–10, one at a time.
- [ ] **Step 2:** Compare the read-backs with `out/layout/SUMMARY.md` and list any mismatch.
- [ ] **Step 3:** Mirror the repo to the device, append a CHECKPOINT line, and merge the branch to main after the final review.

## Follow-ups for the next research round

- **F1. V2 outputs wrapper for round 6.** `outputs_v2.layout_outputs` diffs the rendered sheets but does not run round 2's model checks. The round 6 wrapper must run `check_books`, `check_hidden_rows` and `check_own_codes` (as `round2_outputs` does) and name the files by base revision (`round3.base_name`).
- **F2. V2 row numbers in summaries, reports and research chunk files.** These still print `i + 2`, which is a V1 row. Use `layout.page_row_number` instead at: `round2_summary.py:49-55` and `105`, `round3.py:959`, `986` and `1074`, `round2.py:1010`, `research.py:234`.
- **F3. Gap rows before any later round's send.** Read the live gap rows first and stop if any holds content, or model per-variant specification rows. The owner intends to put specifications in those rows.
- **F4. Gap pairs can drift between variants.** When blocks are added or removed, `sheetdiff` matches identical blank gap rows arbitrarily, so a pair may end up with a different variant than before. Handle this together with F3.
