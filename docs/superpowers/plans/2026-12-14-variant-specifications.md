# Variant Specifications Layout (V3) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every variant block on the 368 reference pages takes the owner's MK 46 layout. Each block gets a Specifications table: an empty "Real world" row, then one row per store file read from the game and mod configuration files, with a "Used by ALM" marker. The famref tool reads live pages before every later change.

**Architecture:**
- A read-only snapshot of the game, mod and ALM files is taken from Brikan's computer and turned into committed JSON data.
- famref renders layout V3 from its model plus that data.
- A one-off migration builds the V2→V3 edits, and they are checked by simulation.
- Later refreshes and research rounds parse the live page into blocks and edit around rows they don't recognize.

**Tech Stack:** Python 3 (famref package, pytest); the Claude Docs workbook API (applyEdits, readSheets, readCells, readCellFormats); the device bridge (device_bash, device_stage_files).

**Spec:** `docs/superpowers/specs/2026-12-14-variant-specifications-design.md` (owner-approved 2026-12-14).

## Global Constraints

- **Scope.** Spreadsheet only: no ALM code, build or version change. Nothing on Brikan's computer is written except the snapshot archive in the family_ref mirror's `input/` folder. The Glossary sheets and the master list get no edits.
- **No regressions.**
  - Rounds 2–5 and the layout V2 build (`out/layout`) must keep rebuilding byte-identically, and their golden tests stay green.
  - `fixwave`, `sheetdiff` and `outputs_v2` keep their behavior.
  - `round2_outputs` and `outputs_v2.layout_outputs` must refuse a V3 live state.
- **Page top.** Row 1: A1 is the "◀ Glossary" link. Row 2 is blank. Row 3 holds the page header in A–K: `["Designation", "Designer", None, None, "IOC", "FOC", "First test", "Confidence", None, "Date basis", "Sources / notes"]`. Frozen: `lastFrozenRow` 3, `lastFrozenColumn` "A".
- **Block order.**
  1. Heading row.
  2. Blank row.
  3. Specifications label row (A = "Specifications").
  4. Option-name row (A–C = "Store", "Source", "Used by ALM", options from D).
  5. "Real world" row (A only).
  6. Store rows.
  7. Blank row.
  8. Operators header row: B–K = `["Operator", "Operator country", "Local designation", "IOC", "FOC", "First test", "Confidence", "Store(s) in game", "Date basis", "Sources / notes"]`.
  9. Operator rows (A blank).
  10. Two blank rows before the next block.

  A block without stores keeps rows 3–5 and has no store rows.
- **Heading row content** comes from the block's designer row (`PageRow.designer`):
  - A designation;
  - B the designer row's `operator_country`;
  - E/F IOC/FOC, G first test, H confidence, J date basis, K sources.

  With no designer row, B–K stay blank. A designer row without an operator code is not an operator row; it appears only in the heading.
- **Formats.**
  - Heading rows: font bold plus fill `{"kind":"rgb","hex":"#d9d9d9"}`.
  - Page header, Specifications label, option-name and Operators header rows: bold, no fill. The option-name row also wraps: `{"alignment":{"wrap":"wrap"}}`.
  - All other rows: plain, no fill.
  - The page's existing Confidence dropdown (its `dropdownId`, as `readCells` lists it) sits on H of heading and operator rows only. Every other row's H gets `cellControl {"kind":"none"}`.
- **Values.**
  - A value that is a plain number (int or float, no commas) is written as a number.
  - Any other value is written as text with a leading `'` (so "65,900", "True" and "VeryTiny" stay text).
  - An absent option is `null`.
- **Source names.** Column B is the mod's `Name=` from its `_info.ini`, with tabs and whitespace stripped. The base game is "Sea Power (base game)". A store with no file anywhere gets one row with B = "not found".
- **Marker.** "✓ N aircraft", where N is the number of installed ALM `stations/*.json` files that name the store. It goes on the in-memory copy's row. Duplicated stores get "✓ N aircraft (copy unconfirmed)" on every row until `data/specs/precedence.json` holds a rule. A store ALM doesn't use gets a blank C.
- **Option list per workbook.**
  - Included: keys from `[General]`, `[SensorData]`, `[Physics]`, `[WarheadData]` and `[Guidance]` of the workbook's store files.
  - Excluded: `DefaultCameraDistance`, any key starting `MinCameraDistance`, `CameraPivotHeight`, `DecalClass`, `FrontalArea`, `SideArea`, `BottomArea`, `Volume`.
  - Groups:
    - General;
    - Sensor data;
    - Physics;
    - Warhead;
    - Guidance, which runs to the first `#…Flight Profile…` comment line;
    - Flight profile, which runs to the `#…Seeker…` comment line;
    - Seeker, which is the rest of `[Guidance]`.
  - Keys are taken in first-seen order within each group across the workbook's files (files read in workbook page order).
- **Live state.**
  - A workbook whose revision equals `out/applied/LAST_LAYOUT_REVS.tsv` is its V2 rendering.
  - A workbook whose revision moved is read in full and compared page by page with its V2 rendering before building.
  - A page that differs is listed and left alone. The one exception is Torpedoes › MK 46, which is rewritten in full.
- **Edit limits.** Each update: weight ≤ 64 (insertRows and deleteRows weigh 4 per row, sortRows 5, any other edit 1) and ≤ 5,000 cells. Use `famref.edits.pack_groups`.
- **Sending.** Follow `docs/layout/SEND-LAYOUT.md`: canary first with a full read-back, a fixed base for each update, no blind resend, and a per-sheet length check.
- **Text.** US English. No workflow words ("round N", "ruling", "PHASE") in cell text.

## Review Focus

1. A variant with one store found in no source ("not found" row) and one store shipped by several mods: rows in store order, then source priority, with the marker on the right row or marked "(copy unconfirmed)".
2. A designer row with no operator code: its data moves into the heading and the row is deleted. A designer row with a code appears in both places.
3. A block whose rows list no store: a Specifications table holding only the label row, the option-name row and "Real world".
4. Values "65,900", "True" and "0.10": written as `'65,900`, `'True` and `0.1`, and read back as the file's text and number.
5. A workbook Brikan edited after the V2 send (Torpedoes is past revision 217): every changed page is listed, and MK 46 is rewritten from its live grid without touching any other page of 05.

---

### Task 1: Game-data snapshot to committed JSON (`famref/specs_snapshot.py`)

**Files:**
- Create: `famref/specs_snapshot.py`
- Test: `tests/test_specs_snapshot.py`, with fixtures under `tests/fixtures/specs/`
- Output (committed): `data/specs/load_order.json`, `data/specs/configs.json`, `data/specs/alm_usage.json`

**Interfaces:**
- Consumes the extracted snapshot directory that the controller stages before the task (Task 7 step 1 describes the archive). Its layout:
  - `usersettings.ini`;
  - `base/ammunition/*.ini`;
  - `mods/<id>/_info.ini` and `mods/<id>/ammunition/*.ini` for every `[LoadOrder]` id;
  - `alm/stations/*.json`.
- Produces:
  - `load_order(path) -> list[list[dict]]`: every `[LoadOrder]` list in file order, entries `{"position": int, "id": str, "enabled": bool}`. A new list starts where `Mod1Directory` repeats.
  - `parse_ini(text) -> list[tuple[str, list[tuple[str, str]]]]`: groups in file order, with key and raw value, comments stripped.
  - `store_files(snapshot_dir) -> dict[str, list[dict]]`: store id (lower-case file stem) mapped to a list of `{"source_id", "source_name", "groups"}`, covering every mod folder in the snapshot, enabled or not. The base game uses `source_id` "base". Load order is applied later, in Task 3.
  - `alm_usage(stations_dir) -> dict[str, int]`: store id mapped to the number of station files that name it in any `"store"` value.
  - `write_data(snapshot_dir, out_dir) -> None` and the CLI `python3 -m famref.specs_snapshot build SNAPSHOT_DIR`.

- [ ] **Step 1: Write the failing tests**
  - `test_two_load_order_lists_are_kept_apart`: a fixture with two lists returns two lists, each with its own `Mod1`.
  - `test_ini_groups_split_guidance_at_flight_profile_and_seeker`: a cut-down `usn_mk46_mod0_air.ini` gives the groups General, Sensor data, Physics, Warhead, Guidance, Flight profile and Seeker. `GuidanceType` is in Guidance, `MaxVelocity` in Flight profile and `SeekerFOV` in Seeker. Excluded keys are absent.
  - `test_values_keep_text_and_drop_comments`: `"0.10          // This value"` becomes `"0.10"`, and `"65,900              // Ceiling"` becomes `"65,900"`.
  - `test_store_defined_in_three_mods_has_three_entries`: the `usn_mk54_air` fixture in three mod folders gives three entries with their positions and names.
  - `test_alm_usage_counts_station_files_not_mentions`: one station file naming a store three times counts 1.
- [ ] **Step 2: Run the tests and watch them fail.** `python3 -m pytest -q -p no:cacheprovider tests/test_specs_snapshot.py` should fail with ImportError.
- [ ] **Step 3: Implement.** Read the files as UTF-8 with `errors="replace"`, and strip `\r`.
- [ ] **Step 4: Run the tests and build the data.**
  - Run the tests: PASS.
  - Run `python3 -m famref.specs_snapshot build <snapshot dir>`, then run the full suite.
- [ ] **Step 5: Commit** the code, the tests and `data/specs/*.json`, with the message "Specifications data from the game, mod and ALM snapshot".

### Task 2: Load-order evidence (controller-led; writes `data/specs/precedence.json` and `.md`)

**Interfaces:**
- Produces `precedence.json`: `{"active_list": 1|2|null, "rule": "first_enabled_wins"|"last_enabled_wins"|null, "evidence": str}`.

Steps:
- [ ] **Step 1: Search the decompiled game code.** Search Brikan's decompiled code (`SeaPowerDecomp+Research`) for the reader of `[LoadOrder]` / `ModNDirectory` and for the ammunition file loader. Record the file and the lines that show which list is read and which copy of a duplicated file wins.
- [ ] **Step 2: If the code is inconclusive, ask Brikan on a question card.** Ask him to read the Mk 54 air torpedo's speed and warhead in the in-game encyclopedia:
  - Euromod-South Korea Navy's copy has MaxVelocity 55; the other two have 45.
  - US Naval Aviation's copy has Power 20; the other two have 27.

  The two numbers identify the copy in memory. Combined with the copies' load-order positions, they give the rule.
- [ ] **Step 3: Write the result.** Write `precedence.json` and `precedence.md`, with the evidence quoted. Commit both: "Load-order evidence for duplicated store files".
- [ ] **If it stays unknown,** `rule` stays null. Every later task must then produce "(copy unconfirmed)" markers, and nothing blocks.

### Task 3: Options and Specifications rows (`famref/specs.py`)

**Files:**
- Create: `famref/specs.py`
- Test: `tests/test_specs.py`

**Interfaces:**
- Consumes the Task 1 JSON and the Task 2 JSON.
- Produces:
  - `SpecData` (configs, usage, precedence, load order) with `load_spec_data(root) -> SpecData`.
  - `SpecRow(store: str, source: str, marker: str, values: tuple)`.
  - `option_list(store_ids_in_order: list[str], data) -> list[tuple[str, str]]`, a list of (group label, key).
  - `block_stores(rows: list[PageRow]) -> list[str]`: the stores of the block's rows split on ",", stripped and deduplicated, in first-seen order.
  - `spec_rows(stores, options, data) -> list[SpecRow]`.
  - `cell_value(raw: str | None)`.

Rules:
- Only mods enabled in the active `[LoadOrder]` list count. That is `precedence.active_list`; when it is null, the list in which ALM (3853685923) is enabled counts, per the design's evidence. A mod listed twice counts once, at its first enabled position.
- Sources are ordered by load-order priority under `data.precedence.rule`, or by position from the top when the rule is null. The base game comes last.

- [ ] **Step 1: Write the failing tests.** Cover Review Focus 1 and 4, plus these:
  - `test_disabled_and_inactive_list_mods_are_left_out`.
  - `test_option_list_is_first_seen_by_group_and_skips_excluded`.
  - `test_marker_unique_file`: "✓ 2 aircraft".
  - `test_marker_duplicate_unconfirmed`: every row reads "✓ 5 aircraft (copy unconfirmed)".
  - `test_marker_duplicate_with_rule`: only the winner's row is marked.
  - `test_unused_store_has_blank_marker`.
  - `test_cell_value_number_or_quoted_text`: `"45.0"` → `45.0`, `"85"` → `85`, `"65,900"` → `"'65,900"`, `"True"` → `"'True"`, `None` → `None`.
- [ ] **Step 2: Run them and see them fail.** Then implement.
- [ ] **Step 3: Run them and see them pass.** Then commit: "Specifications rows and option lists".

### Task 4: Layout V3 rendering (`famref/layout.py`)

**Files:**
- Modify: `famref/layout.py`, which adds code only, so V1 and V2 output is unchanged.
- Test: `tests/test_layout_v3.py`

**Interfaces:**
- Produces:
  - `V3_HEADER` and `OPERATOR_HEADER`, the lists from the Global Constraints;
  - `render_page_v3(rows, link, options, specs) -> list[Rendered]`, where `specs: Callable[[list[PageRow]], list[SpecRow]]`. Kinds: `link`, `top-blank`, `header`, `heading`, `blank`, `spec-label`, `spec-names`, `real-world`, `store`, `op-header`, `data`, `gap`;
  - `grid_v3(rendered) -> list[tuple[dict, tuple]]`, mapping each row to its format record `{"bold", "fill", "dropdown", "wrap"}` and its cells, by the Global Constraints' format rules;
  - `page_row_number_v3(rendered, index) -> int`, the 1-based row of model row `index`.
- The spec label row puts each group label in the column of its group's first key. Store rows put A store, B source, C marker, then the values in option order. Operator rows put `None` in A.

- [ ] **Step 1: Write the failing tests.** Cover Review Focus 2 and 3, plus these:
  - `test_page_top_rows_and_header`;
  - `test_two_blocks_have_two_gap_rows_between`;
  - `test_heading_takes_designer_row_and_codeless_designer_row_is_dropped`;
  - `test_store_rows_follow_real_world_row`;
  - `test_formats_by_row_kind`;
  - `test_operator_rows_have_blank_a`.
- [ ] **Steps 2–4: Watch them fail, implement, and watch them pass.** Then commit: "Layout V3 rendering".

### Task 5: V2→V3 migration build (`famref/migrate_v3.py`)

**Files:**
- Create: `famref/migrate_v3.py` and `famref/sheetsim.py`, a row simulator with format records.
- Test: `tests/test_migrate_v3.py`
- Output (committed): `out/v3/NN.base<rev>.json` and `out/v3/SUMMARY.md`.

**Interfaces:**
- `sheetsim.simulate(grid, edits, sheet) -> list[tuple[dict, tuple]]`. It models these edits:
  - writeCells, which grows the sheet;
  - insertRows above and below, where new rows copy the format record of the row beside them;
  - deleteRows and copyCells;
  - formatCells with font bold, fill, alignment wrap and cellControl dropdown or none;
  - setSheetSettings and fitColumns, which have no grid effect.
- `v2_grid(rows, link) -> list[tuple[dict, tuple]]`: today's live V2 formats.
  - The link and header rows are bold.
  - Heading rows are bold, with fill and the dropdown.
  - Data and gap rows have the dropdown.

  These are the formats the canary read back.
- `migration_edits(live, data, root, rewrite: dict[tuple[str, str], dict]) -> dict[str, list[dict]]`. `rewrite` maps (workbook, sheet) to a live readCells grid for pages rewritten in full (MK 46).
- `migration_files(...) -> dict[str, list[list[dict]]]` and the CLI `python3 -m famref.migrate_v3 build [--rewrite FILE ...]`.

Per page, in one group each where possible:
1. Rows are inserted bottom-up per block.
2. Heading cells are written.
3. Specifications rows and the Operators header are written.
4. A is cleared on operator rows.
5. Codeless designer rows are deleted.
6. Formats are set per the Global Constraints.
7. The top rows change: a blank row 2, the header written in row 3, and a freeze of 3.

The full-rewrite path writes the V3 grid over rows 1..max(live, V3) and columns A..max(live, V3). It writes nulls where V3 is empty and sets every row's formats explicitly.

- [ ] **Step 1: Write the failing tests.**
  - `test_every_unchanged_page_simulates_to_v3`: for all 368 pages, `simulate(v2_grid(rows, link), page_edits, sheet) == grid_v3(render_page_v3(...))`.
  - `test_rewrite_path_turns_a_hand_edited_grid_into_v3`: uses a fixture shaped like MK 46 at revision 217.
  - `test_updates_respect_limits`.
  - `test_no_glossary_or_master_edits`.
  - `test_rebuild_equals_committed_out_v3`.
  - `test_review_focus_1_to_5`.
- [ ] **Steps 2–4: Watch them fail, implement, and build.**
  - Run `python3 -m famref.migrate_v3 build`, then the full suite: everything passes, including the old goldens.
  - `SUMMARY.md` lists, per workbook, the pages, blocks, store rows, "not found" stores, duplicated stores with their marker state, updates and bases, and the expected final revisions.
- [ ] **Step 5: Commit:** "Layout V3 migration build and out/v3".

### Task 6: Sheet-first reader and later-round outputs (`famref/pageparse.py`, `famref/outputs_v3.py`)

**Files:**
- Create: `famref/pageparse.py` and `famref/outputs_v3.py`.
- Modify: `famref/round2.py` and `famref/outputs_v2.py`. The change is guards only: raise `ValueError` for a V3 live state.
- Test: `tests/test_pageparse.py` and `tests/test_outputs_v3.py`.

**Interfaces:**
- `parse_v3(grid: dict[int, list], designations: set[str]) -> ParsedPage`. A `ParsedPage` holds blocks plus `unknown: list[int]`. Each block holds:
  - `heading`;
  - `spec_label`, `names`, `real_world` and `stores: list[int]`;
  - `op_header`, `operators: list[int]` and `extra: list[int]`.

  Blocks are recognized by labels: a heading is an A value in `designations` on a bold, filled row; `A == "Specifications"`; `B == "Operator"`. A page that cannot be parsed raises `ValueError` naming the sheet.
- `refresh_edits(sheet, parsed, grid, options, data) -> list[dict]`:
  - It rewrites D onward of store rows from the files, including hand-added store ids.
  - It inserts rows for new sources below the block's last store row.
  - It sets C to "not found" for missing files.
  - It rewrites the option-name and label rows when the option list changed.
  - It never edits the Real world row, unknown rows, heading rows or operator rows.
- `round_edits(sheet, parsed, grid, new_rows, last_written) -> tuple[list[dict], list[str]]`:
  - It updates or inserts operator and heading cells located by designation and operator code.
  - A cell whose live value differs from `last_written` is returned as a conflict line and not edited.
- `last_written` is the grid the tool sent last, kept in `out/applied/v3_state/NN.json`. Task 7 writes it after the send.

- [ ] **Step 1: Write the failing tests.**
  - `test_unknown_rows_are_kept_and_reported`.
  - `test_hand_added_store_row_is_filled_on_refresh`.
  - `test_refresh_never_touches_real_world_or_operators`.
  - `test_round_lists_conflict_instead_of_overwriting`.
  - `test_unparseable_page_raises_naming_sheet`.
  - `test_round2_and_v2_outputs_refuse_v3_state`.
- [ ] **Steps 2–4: Watch them fail, implement, and watch them pass.** Then commit: "Sheet-first reader, Specifications refresh and V3 round outputs".

### Task 7: Snapshot, live check, send and verify (controller task; no famref code)

**Files:**
- Create: `docs/v3/SEND-V3.md`, which copies the layout V2 send procedure and adds the format reads.
- Update: `out/applied/LAST_V3_REVS.tsv` and `out/applied/v3_state/NN.json`.

- [ ] **Step 1: Snapshot (before Task 1).** On the device, write `input/specs-snapshot-2026-12-14.tgz` in the family_ref mirror with the Task 1 layout:
  - the base game's `ammunition/*.ini`;
  - every `[LoadOrder]` mod's `_info.ini` and `ammunition/*.ini`;
  - `usersettings.ini`;
  - the installed ALM's `stations/*.json`.

  Stage the archive with `device_stage_files`, extract it under `/home/claude/specs-snapshot/`, and record the archive's file count and size.
- [ ] **Step 2: Live check (after Task 5).**
  - Run readSheets on all 10 workbooks.
  - For each workbook whose revision differs from `LAST_LAYOUT_REVS.tsv`, read every page and compare it with its V2 rendering.
  - Save MK 46's live grid to `input/live/05-MK46.json` and rebuild with `--rewrite`.
  - List every other changed page for Brikan. Those pages are left out of the send.
- [ ] **Step 3: Send.**
  - The canary is 09: one sender, a full read-back including `readCellFormats` of rows 1–12 of one page and of the Glossary. Stop and review.
  - Then the rest, in batches of at most about 90,000 characters of edits per sender. Each sender confirms its bases first. The Torpedoes workbook goes last, so its live revision can be re-checked just before it.
- [ ] **Step 4: Verify and record.**
  - Every sheet's length must equal its V3 rendering.
  - Spot-read A1:K20 of the largest page in each workbook and one Specifications table's formats.
  - Write `LAST_V3_REVS.tsv` and `v3_state/`.
- [ ] **Step 5: Finish.** Mirror the repo to the device, append a CHECKPOINT line, and merge the branch to main after the final review.
