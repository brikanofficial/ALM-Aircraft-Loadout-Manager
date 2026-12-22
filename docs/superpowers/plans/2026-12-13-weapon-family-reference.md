# Weapon Family Reference Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:**
- Add an Operators column to the ALM master list.
- Build 10 category reference workbooks: a Glossary sheet plus one sheet per weapon family.
- Add a Glossary tab to the master list.
- Move group B/C rows to their designer's country, with no operator data lost.

**Architecture:**
- Brikan downloads the master list and hidden sheet as .xlsx files.
- A small Python package (`famref`) reads them, together with the SIPRI CSV, and builds everything as data:
  - families and operator evidence;
  - page rows;
  - .xlsx files for import;
  - small edit lists for the live sheets.
- Bulk content enters Sheets by `.xlsx` upload + `importFile` (topic.sheets-import), never cell by cell.
- Live edits that are small (the Operators column, links, the B/C moves) go through `applyEdits`. The script writes their payloads; the controller sends them.

**Tech Stack:**
- Python 3 with openpyxl 3.1 and pytest, in the cloud workspace.
- Claude_Docs `workbook` engine (read/update).
- `mcp__claude-artifacts__list_types` / `create_from_type` (Sheets type) / `upload_asset`.

**Spec:** `ALM2/docs/specs/2026-12-13-weapon-family-reference-design.md` (cloud copy `/mnt/user-data/outputs/2026-12-13-weapon-family-reference-design.md`).

## Global Constraints

**Scope**
- Spreadsheets only. No ALM code, data or build changes, and no version change.

**Where things live**

| What | Where |
| --- | --- |
| Master list | artifact `eeb18e27-000e-4522-adf4-f9dc3225cd93`, node `eddff026-d4b4`, link https://claude.ai/artifact/WUYZkBxSm4CqhDKePGeHtE (rev 203 at plan time) |
| Hidden sheet | artifact `0f46e167-79d9-4d3c-b9e7-f88db6f49742`, node `bdb41a9c-6ca4`, link https://claude.ai/artifact/2tR2nsocbiMr9z4btNGR6y (rev 12) |
| SIPRI CSV | `/mnt/user-data/uploads/c27b6a5c-trade-register.csv`: 11 preamble lines, then a header starting `Recipient,Supplier,Year of order` |
| Work repo (cloud) | `/home/claude/family_ref` (git) |
| Device mirror | `$HOME/mnt/SeaPowerDecomp+Research/_mod_dev/ALM2/research/weapons/family_ref/` (no deletes there; move to `_to_delete/`) |
| Upload outputs | `/mnt/user-data/outputs/family_ref/` |

**Sheets limits**
- 200 sheets per workbook, so each category gets at most 199 family sheets plus its Glossary.
- At most 64 edits and about 5,000 cells per `applyEdits`.
- One update at a time, each on the last `revision`.

**Master columns after Task 4** (all tabs but Pods and racks):

| Column | Header |
| --- | --- |
| A | Guidance |
| B | Country |
| C | Name |
| D | Native name |
| E | NATO name |
| F | Nickname |
| G | Operators |
| H | Store |
| I | Source |
| J | Aircraft store |
| K | Derived from |
| L | Also in game as |
| M | Licenses |
| N | First test |
| O | IOC |
| P | FOC |
| Q | Date sources |
| R | Date basis |
| S | Sources / notes |
| T | Game IOC / FOC |

On Pods and racks, N through T are: N First test, O In service (IOC), P FOC, Q Game IOC / FOC, R Date sources, S Date basis, T Sources / notes. Map columns by header, never by letter, in code.

**Operator codes**
- ISO 3166-1 alpha-3, sorted, joined with `", "`.
- Historical states: `SUN` (Soviet Union; `RUS` for use from 1992), `DDR`, `CSK`, `YUG`.
- Heading rows stay blank.

**Page and Glossary layout**
- Page columns, exactly: `Designation, Operator, Operator country, Local designation, IOC, FOC, First test, Confidence, Store(s) in game, Date basis, Sources / notes`.
- Row 1 is the header, bold. The sheet is frozen at row 1 and column A.
- One heading row per designation: bold, fill `D9D9D9`.
- Under each heading, the designer's row comes first, then other operators A-Z by code.
- Confidence is a dropdown: `High, Medium, Low`.
- Glossary columns: `Family, Designer country, Guidance group, Designations, Operators`, sorted A-Z by family.
- Workbook titles: `ALM weapon reference: <master tab name>`.

**Rules**
- Fuel tanks get no pages; only the D-704 Refueling Pod (Fuel tanks row 65 at rev 203) does, in the Pods and racks workbook.
- Before replacing, clearing or deleting live cells, name them and get Brikan's yes, unless it is exactly what he asked for. His card answers count as the yes.
- Questions go on question cards. Each option says whether it changes only the spreadsheet or also ALM. US English.
- Research agents:
  - Pace requests: at least 5 s between fetches to one host.
  - Use foreign-language sources.
  - On a bot block, ask for Brikan's browser, with the full link.
  - Never get around Cloudflare or CAPTCHA.
  - Use SIPRI only through its UI or the CSV.
- Date rules:
  - IOC is the first delivery. Second best is the first test, only for weapons that never left testing. Third is the announcement.
  - FOC is always set.
  - Weapons are never tied to their airframe's dates.
- After every task:
  - Commit in the work repo.
  - Copy the repo to the device mirror.
  - Append one line to `$HOME/mnt/SeaPowerDecomp+Research/_mod_dev/Aircraft Loadout Editor/CHECKPOINT.md`.

## Review Focus

1. **The master list changes between download and a live write.** Before every live master write, compare the live Store column to the downloaded one; any mismatch stops the write. Test: `test_alignment_detects_shifted_rows` (Task 1).
2. **Sheet-name collisions after cleaning.** For example "GBU-12/B" against "GBU-12", the many "MER" rows, or two names cut to the same 31 characters: every sheet name must stay unique and valid. Test: `test_sheet_names_unique_and_valid` (Task 5).
3. **Rows with no Name**, such as `raaf_aas-38` or `bel_hmp-250`: they still get a page, named from Native, then NATO, then the store id. Test: `test_unnamed_row_page_name` (Task 2).
4. **"Soviet Union / Russia" and SIPRI country spellings.** The right code comes by year, and SIPRI's `?` markers don't break parsing. Test: `test_soviet_code_by_year`, `test_sipri_uncertain_rows_parse` (Tasks 1 and 3).
5. **Heading rows and blank rows taken as weapons**, such as "0A = Radio Command". They must never get a page or an operator code. Test: `test_heading_rows_skipped` (Task 1).

---

### Task 1: Inputs, loader and country codes

**Files:**
- Create: `famref/model.py`, `famref/load.py`, `famref/codes.py`, `famref/align.py`, `tests/test_load.py`, `tests/test_codes.py`
- Input: `input/master.xlsx`, `input/hidden.xlsx`

**Interfaces:**
- Produces:
  - `MasterRow` (frozen dataclass): `tab, row, guidance, country, name, native, nato, nickname, store, source, first_test, ioc, foc, date_sources, date_basis, notes, game_dates, heading: bool`
  - `MovedRow(MasterRow)` + `from_tab`
  - `load_master(path) -> list[MasterRow]` (all tabs except README and Licenses, headers mapped by name)
  - `load_moved(path) -> list[MovedRow]` (tab "Moved from master list")
  - `code_for(country: str, year: int | None = None) -> str`
  - `format_codes(codes) -> str`
  - `check_alignment(live_stores: dict[int, str | None], rows: list[MasterRow], tab: str) -> list[str]`

- [ ] **Step 1: Get the files.** Ask Brikan on a question card to download both artifacts as .xlsx (the page's download menu) into the device mirror's `input/` folder. Give both full links. Stage them to the cloud and copy them into the repo's `input/`.
- [ ] **Step 2: Write failing tests.**
  - `test_counts_at_rev203`: the Air-to-air missiles data rows number 97 with 4 headings, and Air-to-surface has 125 with 9 headings. If Brikan edited after rev 203, update these numbers from `readSheets` and say so in the commit.
  - `test_heading_rows_skipped`: a row whose A matches `^\d+[AB]? = ` and has an empty B..H is `heading=True`.
  - `test_moved_rows`: `load_moved` returns 120 rows, and row 104's store is `plaaf_aspide-1a`.
  - `test_pods_headers`: Pods and racks maps "In service (IOC)" to `ioc`.
  - `test_soviet_code_by_year`:
    - `code_for("Soviet Union / Russia", 1985) == "SUN"`
    - `code_for("Soviet Union / Russia", 1993) == "RUS"`
    - `code_for("Soviet Union / Russia", None) == "SUN"`
    - `code_for("United Kingdom") == "GBR"`
  - `format_codes({"USA", "ESP", "SWE", "ESP"}) == "ESP, SWE, USA"`.
  - `code_for("Atlantis")` raises `KeyError`.
  - `test_alignment_detects_shifted_rows`: one live store moved down a row gives a problem naming that row.
- [ ] **Step 3: Run `pytest -q`**: they fail.
- [ ] **Step 4: Implement.**
  - `COUNTRY_CODES` holds every column-B country in the master list plus the SIPRI spellings that Task 3 needs, with an alias dict for SIPRI names.
  - Years are ints. "?" and text in date cells are kept as str.
- [ ] **Step 5: Run `pytest -q`**: they pass.
- [ ] **Step 6: Commit, mirror, checkpoint.**

### Task 2: Families, designers and the group B/C list

**Files:**
- Create: `famref/families.py`, `data/family_overrides.tsv`, `data/local_designations.tsv`, `data/designers.tsv`, `tests/test_families.py`
- Output: `out/families.tsv`, `out/bc_candidates.tsv`

**Interfaces:**
- Consumes: `MasterRow`, `load_master`.
- Produces:
  - `family_of(row: MasterRow, local: dict[str, str], overrides: dict[str, str]) -> str`
  - `page_name_source(row) -> str` (Name, else Native, else NATO, else store)
  - `designer_of(family: str, rows: list[MasterRow], designers: dict[str, str]) -> str`
  - `book_of(row: MasterRow) -> str | None` (the workbook tab for the row's page; `None` = no page)
  - `bc_candidates(rows) -> list[tuple[tab, row, name, country, family, designer]]`
  - The TSVs. Columns:

    | File | Columns |
    | --- | --- |
    | `local_designations.tsv` | `local_name`, `base_designation`, `operator_country` |
    | `designers.tsv` | `family`, `country` |
    | `family_overrides.tsv` | `name`, `family` |

- [ ] **Step 1: Write failing tests.** `test_family_examples` asserts:

  | Input | Family |
  | --- | --- |
  | AIM-9P-4 | AIM-9 |
  | AIM-120C-5 | AIM-120 |
  | MK 82 Snakeye | MK 82 |
  | MK 82 AIR | MK 82 |
  | FAB-500 M-62 | FAB-500 |
  | AN/SSQ-53H | SSQ-53 |
  | GBU-12/B | GBU-12 |
  | GBU-12D | GBU-12 |
  | R-27ET | R-27 |
  | Kh-22PSI | Kh-22 |
  | AGM-88B Block IIIA | AGM-88 |
  | PL-12A | PL-12 |
  | R-77-1 | R-77 |
  | AM-39 B2M1 | AM-39 |
  | HQS-13G-1 | HQS-13 |
  | SSQ-963A | SSQ-963 |
  | MER | MER |
  | RB24J, with local map `RB24J -> AIM-9J` | AIM-9 |
  | KAN/SSQ-53D, with local map `-> AN/SSQ-53D` | SSQ-53 |

  Plus:
  - `test_unnamed_row_page_name`: a row with no name and store `raaf_aas-38` gives `raaf_aas-38`.
  - `test_fuel_tanks_excluded_but_d704`: `book_of(row) -> str | None` returns `None` for every Fuel tanks row except the one named "D-704 Refueling Pod", which returns "Pods and racks". Every other row returns its own tab. Fuel tanks still get a family, for their Operators codes.
  - `test_designer_ambiguous_raises`: a family with rows in two countries, with no designers.tsv entry and no local-map entry, raises `ValueError` naming the family.
- [ ] **Step 2: Run them**: they fail.
- [ ] **Step 3: Implement.**
  - Regex base designation, then overrides, then the local map.
  - Run the scan over the real file and write `out/families.tsv` and `out/bc_candidates.tsv`. Candidates are rows whose country differs from the family's other rows, plus names known as local designations (RB 24 family, PL-2A/B, KAN/ and licensed buoys, AIM-9L/I, AIM-9JULI).
  - A research agent (paced; foreign-language sources) proposes the designer and base designation for each candidate, with a source.
- [ ] **Step 4: Card to Brikan.** Show the B/C list as a message: row, name, current country → designer, and the base designation for local names. Then ask on a card: approve, or change some. State plainly that this changes only the spreadsheet, and that his yes approves the Task 8 moves. Write the answers into `local_designations.tsv` and `designers.tsv`.
- [ ] **Step 5: Run `pytest -q`**: it passes. `designer_of` resolves every family with no error. Each category except Fuel tanks has at most 199 families (printed per category).
- [ ] **Step 6: Commit, mirror, checkpoint.**

### Task 3: Operator evidence

**Files:**
- Create: `famref/operators.py`, `data/sipri_aliases.tsv`, `tests/test_operators.py`
- Output: `out/evidence.tsv`, `out/operators_final.tsv`

**Interfaces:**
- Consumes: Tasks 1 and 2.
- Produces:
  - `Evidence` (dataclass): `family, designation | None, code, kind ("designer"|"moved"|"sipri"|"note"), confidence ("High"|"Medium"|"Low"), ioc, foc, first_test, local_name, stores, date_basis, sources, from_row`
  - `sipri_records(csv_path, aliases: dict[str, str]) -> list[Evidence]`
  - `moved_evidence(moved, local, designers) -> list[Evidence]`
  - `designer_evidence(rows, designers) -> list[Evidence]` (covers every non-heading row, fuel tanks included)
  - `row_codes(evidence, tab, row) -> str` (the master Operators cell)
  - `sipri_aliases.tsv` columns: `family`, `regex on Weapon designation`

- [ ] **Step 1: Write failing tests.**
  - `test_sipri_uncertain_rows_parse`: the line `Afghanistan,Soviet Union,1956,?,8,?,An-2,...` parses, giving recipient `AFG`.
  - `test_sipri_variant_match`: designation "AIM-9L Sidewinder" attaches to designation AIM-9L. "R-27" alone attaches to family R-27 with `designation=None`, and so never sets a master cell.
  - `test_moved_no_record_not_counted`: the hidden row for `rnn_mk_11`, whose notes say "no Dutch record of Mk XI receipt found", gives no `NLD`.
  - `test_moved_photo_counts_low`: `rnzaf_crv7`, with "in RNZAF use by 1985 at the latest (photo…)", gives `NZL` at confidence Low.
  - `test_designer_needs_ioc`: a designer row with blank IOC gives no designer code.
  - `test_row_codes_format`: for a row with evidence USA, SWE and ESP, `row_codes` returns `"ESP, SWE, USA"`.
- [ ] **Step 2: Run them**: they fail.
- [ ] **Step 3: Implement.**
  - Confidence: SIPRI delivery is High. Moved/designer rows take their notes' `confidence (high|medium|low)`, or Medium if there is none.
  - `note` evidence holds country names in a row's notes. It is a candidate only: it never counts until reviewed.
- [ ] **Step 4: Review the note candidates.** Write `out/evidence.tsv`. One review agent (mid-tier model) keeps only the note candidates that name a source, per the design's rule 2. Its kept lines join `out/operators_final.tsv` as tab, row, codes.
- [ ] **Step 5: Run `pytest -q`**: it passes. Print the count of master rows with codes against blank ones.
- [ ] **Step 6: Commit, mirror, checkpoint.**

### Task 4: Master Operators column (live)

**Files:**
- Create: `famref/edits.py`, `tests/test_edits.py`
- Output: `out/edits_operators.json`

**Interfaces:**
- Consumes: `operators_final.tsv`, `check_alignment`.
- Produces: `operator_column_edits(rows, codes) -> list[dict]`, the applyEdits edit dicts:
  - one `insertColumns {sheet, besideColumn:"F", side:"right", count:1}` per category tab (11 tabs);
  - then `writeCells` of `G1 = "Operators"` and the codes column per tab.

- [ ] **Step 1: Write a failing test.** `test_operator_edits_shape`:
  - 11 inserts come first;
  - every writeCells targets column G;
  - heading rows are `None`;
  - the total edit count is at most 64.
- [ ] **Step 2: Implement it, and run it until it passes.**
- [ ] **Step 3: Check alignment.** Live `readCells` of each tab's Store column (still G). Run `check_alignment`: any problem stops the task and is reported.
- [ ] **Step 4: Send the edits.** One or two `applyEdits` on the live revision. Format G1 like F1. Add to README A16: "Operators (column G): countries with sourced real-world use, ISO three-letter codes (SUN = Soviet Union, DDR, CSK, YUG); sources and confidence are on each weapon's page in the ALM weapon reference workbooks."
- [ ] **Step 5: Verify.**
  - `readCells G1:H1` on every tab gives `["Operators","Store"]`.
  - Reading G2:G15 on two tabs matches `operators_final.tsv`.
- [ ] **Step 6: Commit, mirror, checkpoint.** Record the new master revision.

### Task 5: Glossary workbooks (live, review gate)

**Files:**
- Create: `famref/books.py`, `famref/xlsx_out.py`, `tests/test_books.py`, `data/workbooks.tsv` (tab, slug, url, node)
- Output: `/mnt/user-data/outputs/family_ref/<n>-glossary.xlsx`

**Interfaces:**
- Produces:
  - `GlossaryRow(family, sheet_name, designer, guidance, designations, operators)`
  - `CategoryBook(tab, glossary: list[GlossaryRow], pages: dict[str, list[PageRow]])`
  - `build_books(rows, evidence, local, designers, overrides) -> dict[str, CategoryBook]`
  - `sheet_name(family: str, taken: set[str]) -> str`
  - `write_glossary_xlsx(book, path)`

- [ ] **Step 1: Write failing tests.**
  - `test_sheet_names_unique_and_valid`:
    - names are at most 31 characters;
    - none of `: \ / ? * [ ]` appear;
    - names are unique case-insensitively, including after cutting to 31 characters;
    - "Glossary" is never used as a page name.
  - `test_glossary_sorted_and_columns`: the header row equals the Glossary columns, and the rows are sorted A-Z by family.
- [ ] **Step 2: Implement it, and run it until it passes.**
- [ ] **Step 3: Create the workbooks.**
  - `list_types`, then create 10 Sheets artifacts with `create_from_type`, using the titles from Global Constraints.
  - Upload each glossary .xlsx with `upload_asset`.
  - `importFile` with `opId` `famref-glossary-<tab>`. This fills the blank Sheet1, renamed "Glossary".
  - Record slug, url and node in `data/workbooks.tsv`.
- [ ] **Step 4: Card to Brikan.** List the 10 links, and ask him to check the family groupings. He can comment in the sheets or answer on the card. Apply his changes to `family_overrides.tsv`, rebuild, and rewrite the changed Glossary rows with `writeCells`.
- [ ] **Step 5: Verify.** For each workbook, `readSheets` shows one sheet, "Glossary", whose filledRange row count is the family count + 1.
- [ ] **Step 6: Commit, mirror, checkpoint.**

### Task 6: Family pages and Glossary links (live)

**Files:**
- Create: `famref/pages.py`, `famref/links.py`, `famref/verify.py`, `tests/test_pages.py`, `tests/test_verify.py`
- Output: `/mnt/user-data/outputs/family_ref/<n>-pages.xlsx`

**Interfaces:**
- Produces:
  - `PageRow(heading: bool, designation, operator, operator_country, local_designation, ioc, foc, first_test, confidence, stores, date_basis, sources, from_row: tuple[str, int] | None)`
  - `build_pages(book_families, evidence) -> dict[str, list[PageRow]]`
  - `write_pages_xlsx(book, path)`
  - `glossary_link_edits(book, fragments: dict[str, str], url: str) -> list[dict]` (writeCells on Glossary A2:A…, cells `{"markdown":"[<family>](<url><fragment>)"}`)
  - `check_books(rows, books) -> list[str]`

- [ ] **Step 1: Write failing tests.**
  - `test_page_order`:
    - one heading per designation, in natural order;
    - under it, the designer row first, then operators A-Z by code;
    - Sweden's RB24J sits under the "AIM-9J" heading with `local_designation="RB24J"`;
    - a SIPRI record with no designation goes under the heading "<family> (variant not stated)".
  - `test_research_pending`: a moved row whose designer has no master row gives a designer row with blank dates and sources "designer dates: research pending".
  - `test_check_books`:
    - each non-fuel master row, plus the D-704, has exactly one `from_row` across all pages; a duplicate or a missing row gives a problem;
    - more than 199 pages in a book gives a problem;
    - a designer row whose IOC/FOC differs from its master row gives a problem.
- [ ] **Step 2: Implement it, and run it until it passes.** `check_books` on the real data returns `[]`.
- [ ] **Step 3: Import the pages.** Write each pages .xlsx; the formats are in Global Constraints, with the Confidence dropdown as an openpyxl DataValidation. Upload and `importFile` with `opId` `famref-pages-<tab>`. The pages append after the Glossary.
- [ ] **Step 4: Write the links.** `readSheets` gives the `linkFragment` per sheet. Send `glossary_link_edits` in one `applyEdits` per workbook.
- [ ] **Step 5: Verify.**
  - Sheet count = families + 1.
  - Three random pages per workbook, read back, match the model's rows.
  - Glossary A2 reads as a markdown link.
- [ ] **Step 6: Commit, mirror, checkpoint.**

### Task 7: Master Glossary tab (live)

**Files:**
- Modify: `famref/xlsx_out.py`, `famref/links.py`
- Test: `tests/test_master_glossary.py`

**Interfaces:**
- Produces:
  - `write_master_glossary_xlsx(books, path)`: one sheet, "Glossary", with columns `Family, Category, Designer country, Operators`, sorted A-Z by family, then category.
  - `master_link_edits(books, workbooks, fragments) -> list[dict]`

- [ ] **Step 1: Write a failing test.** `test_master_glossary_rows`:
  - the row count equals the families across all books;
  - "RB 04C" appears once per category it lives in.
- [ ] **Step 2: Implement it, and run it until it passes.**
- [ ] **Step 3: Import it into the master list.** Upload and `importFile` with `opId` `famref-master-glossary`. Then `moveSheets {"sheets":["Glossary"],"afterSheet":"README"}`. If the import renamed the sheet because the name was taken, use the name it returned. Then send the link edits: Family links to its page; Category links to the workbook's Glossary.
- [ ] **Step 4: Verify.** The tab order is README, Glossary, Air-to-air missiles, and so on. A2 and B2 are links. The row count is right.
- [ ] **Step 5: Commit, mirror, checkpoint.**

### Task 8: Group B/C moves on the master list (live)

**Files:**
- Modify: `famref/edits.py`
- Test: `tests/test_bc_edits.py`
- Output: `out/edits_bc.json`

**Interfaces:**
- Consumes: the approved `local_designations.tsv` / `designers.tsv`, and the books.
- Produces: `bc_edits(rows, local, designers) -> list[dict]`. For each moved row:
  - `B ← designer country`;
  - if the designer has a master row for the same base designation: `N/O/P ←` that row's First test/IOC/FOC, and Date sources/Date basis copied;
  - else those cells are cleared;
  - the notes cell gets this appended: ` Moved 2026-12-<dd>: <old country>'s research (dates, sources) is on the <family> page of ALM weapon reference: <tab>.` with `designer dates: research pending` when the dates were cleared.
  - Then, per tab, a re-sort of each touched guidance block: by C, then by B, the same method as rev 196.

- [ ] **Step 1: Write failing tests.** `test_bc_edits`:
  - an RB24J row becomes `United States` with AIM-9J's dates;
  - a row with no designer master row gets cleared dates and the "research pending" note;
  - no edit touches column H (Store);
  - each tab's edit count is at most 64.
- [ ] **Step 2: Implement it, and run it until it passes.**
- [ ] **Step 3: Check alignment** (as in Task 4, now on column H). Send the edits: Task 2's card answer is the yes.
- [ ] **Step 4: Verify.** Read back the moved rows' B, N:P and S (Pods: T).
- [ ] **Step 5: Add an About-style line** to the master README A17 describing the move.
- [ ] **Step 6: Commit, mirror, checkpoint.**

### Task 9: Research pass

**Files:**
- Create: `research/queue.tsv` (target kind: `designer_dates` | `operators`, family, designation, tab, row), `research/results/*.tsv` (same columns + found values, sources, confidence)
- Modify: `famref/edits.py` (`research_edits(results, books) -> (master_edits, page_edits_by_book)`)
- Test: `tests/test_research_edits.py`

- [ ] **Step 1: Write a failing test.** `test_research_edits`:
  - a designer-dates result fills master N/O/P and the page's designer row together, with equal values;
  - an operator result adds one page row under the right heading (an insertRows + writeCells pair) and the code to master G;
  - an operator result is never written without a source.
- [ ] **Step 2: Implement it, and run it until it passes.**
- [ ] **Step 3: Build the queue** from the pending rows and the blank G cells.
- [ ] **Step 4: Dispatch research agents** one category at a time, each with at most 25 queue lines, following the research rules in Global Constraints. Each agent writes its results file.
- [ ] **Step 5: Apply each category's results.**
  - Run the alignment check first.
  - Master edits, then page edits.
  - Then re-run `check_books` on the rebuilt model.
  - Update the Glossary Operators cells, in both the workbook and the master list.
- [ ] **Step 6: Commit, mirror, and checkpoint** after each category.

### Task 10: Final verification

- [ ] **Step 1:** Run `pytest -q`: all pass. `check_books` returns `[]`.
- [ ] **Step 2: Live checks.**
  - Each workbook's `readSheets` sheet count is 200 or less, and equals families + 1.
  - The master tab order is README, then Glossary.
  - Master G1 is "Operators" on all 11 tabs.
  - Count the codes in master G (read in pages of 300 rows) against the model.
- [ ] **Step 3: Spot-check links.** 5 random Glossary links per workbook resolve to existing `linkFragment`s.
- [ ] **Step 4: Finish up.**
  - Final CHECKPOINT line.
  - Mirror the repo.
  - Report to Brikan in one short message, with the links and what is still research-pending.
