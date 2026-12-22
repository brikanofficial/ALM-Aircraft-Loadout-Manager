# Round 2, phase A: code report

Branch `round2`, commits `1eeb473` to `4a32a84`, plus this report. All 246 tests pass (`python3 -m pytest -q`, about 40 s). Nothing was sent to a live sheet.

Commits:

- `1eeb473` Step 1: the replay reaches the live state after the fix wave
- `2b195c4` Deferred minors, Tasks 1 and 2 (loader, alignment, codes, families)
- `07f61a0` Deferred minors, Task 3 (an IOC year counts only with a date source; "no record of receipt")
- `281c45d` Deferred minors, Tasks 4 to 8 (packing, codes file, links, books, page xlsx)
- `4317c90` Deferred minors, Tasks 6 and 9 (own-evidence check, master edit columns, tests)
- `95d64b0` `replay.sort_block` uses the sheet's collation
- `6eca810` Round 2: phase-A decisions, round-2 results, corrections.tsv, `python3 -m famref.round2`
- `4a32a84` Round 2 phase-A outputs (out/round2)

## 1. Replay up to the live state after the fix wave

- `data/as_fixwave/` holds a frozen copy of the data the fix wave was built from. A new `stage` parameter (in `data_dir`, `collect`, `build_all`, `master_codes`, `designer_row_codes`, `reversed_moves`, `corrected_model`, `wave_outputs` and the fix-wave summary) builds from that frozen data with the current rules. The fix-wave tests and `python3 -m famref.fixwave` now use it. Their output is unchanged: a rebuild into a temporary folder matched every out/fixwave file byte for byte, SUMMARY.md included.
- `replay.replay_fixwave()` gives the live state now (master rev 225). It rebuilds the fix wave's model, recomputes every out/fixwave file, then applies the fix wave's master edits: the writes, then the RB 75T block sort (`apply_master_edits`, `sort_block`).
- Tests (`tests/test_replay_fixwave.py`):
  - The recomputed files equal out/fixwave cell for cell.
  - Applying the sent out/fixwave files to the state before the fix wave gives the same pages, Glossaries and master as the model.
  - RB 75T is on row 132 (as verified live), with AJ.168, AGM-65B and RB 75 on rows 133 to 135.
  - All 41 blocks of the live master are already in `sort_block`'s (B, C) order. This proves the sort model.
- `sort_block` follows ICU-style collation: spaces, then punctuation, then symbols, then digits, then letters, with case only as a tiebreak. Plain casefolding got the live Pods block wrong ("2 × M2HB" before "2 in rocket pack").

## 2. Deferred minors

Sources: the "minor (deferred)" lines in docs/ledger-2026-12-14.md, the re-review minors (ledger line 102) and "Left for the owner" in docs/fixwave-summary.md. None of the fixes changes real output: both replays still reproduce out/applied and out/fixwave.

| # | Minor (source) | Outcome |
| --- | --- | --- |
| 1 | Unused HEADING_RE in load.py (T1) | Fixed: removed. |
| 2 | Header spellings only as in file (T1) | Fixed: headers match without case or extra spaces; test. |
| 3 | `code_for("?")` raises TypeError (T1) | Fixed: a year that is not a number counts as unknown (SUN); test. |
| 4 | Weak `test_pods_headers` (T1) | Fixed: every Pods field is checked against its header column. |
| 5 | Blank From tab becomes the string "None" (T1) | Fixed: a blank From tab raises; test (no real row has one). |
| 6 | Live value not stripped in align.py (T1) | Fixed; test. |
| 7 | A header given twice: the later one silently wins (T1) | Fixed: raises; test. |
| 8 | Generic label "(None)/(Generic)" (T2) | Already resolved: family_of gives "(Unknown)" or "(Generic)" (existing test). |
| 9 | scan and _flags use different row sets (T2) | Fixed: `family_table` resolves designers from the paged rows, as `_flags` does; test. |
| 10 | A single-licensee family resolves silently (T2) | Not applicable: the data cannot tell a licensee from a designer. designers.tsv and the B/C review handle this; AS.11, AS.12 and CLDP were such cases and decisions a and b fix them. |
| 11 | Store-id fallback uppercases (T2) | Not a bug: the uppercased id only feeds the series patterns, which set their own casing. A pin test is added. |
| 12 | load_local drops operator_country (T2) | Not applicable: pages take the operator country from the master row. |
| 13 | No tests for PREFIX_HINTS / LOCAL_NAME_RES reasons (T2) | Fixed: test. |
| 14 | bc_moves.tsv note column mostly empty, needs tab-aware parsing (T2) | Already resolved: load_moves uses csv.DictReader. |
| 15 | Designer "Generic" carries no code (T2) | Already resolved: real_country and _pending skip it. |
| 16 | bc_proposals.tsv still says move=yes for AAM 5 and Pods 69 (T2) | Fixed: set to move=no, with Brikan's reasons. No code reads the file. |
| 17 | An IOC year counts without a source check (T3) | Fixed: an IOC year counts only with a Date sources entry. Hidden-sheet rows can still count by a stated use. No real row is affected; test. |
| 18 | _NO_FIELDING is too narrow (T3) | Fixed narrowly: it also catches "no record of (its) receipt/delivery". No real row is affected; test. A broader "never fielded" would also match rows like Il-102 and Marte that are about something else. |
| 19 | build() has no direct test (T3) | Fixed: a test runs it on a temporary copy of the inputs. |
| 20 | KAB-500/1500 share one SIPRI regex (T3) | Already resolved by fix 4 (group heading). |
| 21 | Mk-46 and Hellfire SIPRI strings include surface launch (T3) | Already resolved by fix 2 (`surface_only`). |
| 22 | Modules import private helpers from families (T3) | Fixed: public names (read_tsv, real_country, write_tsv), and the same for designation_of, row_confidence, designer_codes, LIVE_PLAIN/LIVE_PODS, spaced and sipri_lines. |
| 23 | Magic 484 in a test (T4) | Fixed: the count is taken from operators_final.tsv. |
| 24 | Circular shape test (T4) | Fixed: the operator edits are checked against Task 4's live read-back (edits_operators_check.json) and against literal cells. |
| 25 | pack_updates lets an oversize single edit through (T4) | Fixed: it raises (via `pack_groups`); test. |
| 26 | load_codes silently overwrites duplicate keys (T4) | Fixed: raises; test. |
| 27 | No build_books collision test (T5) | Fixed: test. |
| 28 | Local import in xlsx_out (T5) | Fixed: imports moved to the top. |
| 29 | OUT_DIR hard-coded (T5) | Fixed: `FAMREF_OUT_DIR` overrides it; test. |
| 30 | Null writeCells clears, to verify live (T6) | Already resolved: verified live in the fix-wave send. |
| 31 | LIVE_LAST_ROW hard-coded (T6) | Not applicable: only the Task-6 link CLI uses it, those edits are sent, and round 2 writes no Glossary links. |
| 32 | `_is_own` evidence with an unknown from_row is dropped silently (T6) | Fixed: `verify.check_own_codes` proves every master row's own code lands on its page row. A family on two books (KD-88) is why build_pages skips the other book's rows. Real data is clean, and round 2 runs the check. |
| 33 | Pending designer rows have Confidence Low (T6) | Not changed, by design: Low marks the placeholder. Changing it would rewrite more than 20 live cells without an owner decision. |
| 34 | Dropdown covers heading rows (T6) | Fixed in xlsx_out: data rows only. Only future imports change. |
| 35 | No tests for D-704, AS-11A, own rows without operators (T6) | Fixed: test. |
| 36 | _escape now escapes parentheses (T7) | Not applicable: the link edits are sent and render the same; round 2 writes no links. |
| 37 | master_cli output path hard-coded (T7) | Fixed: paths are parameters (default books.OUT_DIR). |
| 38 | No split or CLI tests (T7) | Fixed: tests for the master link split, the leftover Glossary rows and master_cli. |
| 39 | A designer row with blank dates gets no "pending" note (T8) | Fixed: a designer row with no IOC leaves the move pending. No real move is affected; test. |
| 40 | Pack boundary between writes is not per move (T8) | Fixed: `bc_edit_groups` and `pack_groups`; main_bc packs per move. |
| 41 | No tests for block ranges or Pods columns (T8) | Fixed: tests. |
| 42 | Conditional Glossary assert in a test (T9) | Fixed: the assert is unconditional. |
| 43 | No Pods designer-date test (T9) | Fixed: N:P and R:T are written, Q is untouched. |
| 44 | Hard-coded G/N/R letters in _master_edits (T9) | Fixed: columns come from LIVE_PLAIN/LIVE_PODS. |
| 45 | Designer code not validated against the designer (T9) | Already resolved by fix 5 (`_designer_fill`). |
| 46 | insertRows weighed 4 × count (T9) | Not applicable: that is the limit's rule (deleteRows too, since 4b4d9e9). |
| 47 | GBU-49 ends with two FRA rows (fix-wave re-review) | Not phase A: PHASE-B.md decision 4. The new `merge` and `set` actions can do it. |
| 48 | Early-IOC list is 15 lines (re-review) | Informational. Now 14 lines (11 designer rows): AS.11 and AS.12 left the list, CLDP joined (concern 3). |
| 49 | Verify copyCells heading format and null clears live (re-review) | Already resolved: verified live (ledger line 104). |
| 50 | Final review minors 7 to 9 | Already resolved by fixes 7 to 9. |
| 51 | Left for the owner: designer rows with an earlier operator row | AS.11 and AS.12 are resolved by decision a; the others are Phase B items. |
| 52 | Left for the owner: AIM-9L/I | Decision c. |
| 53 | Left for the owner: fr_tv-ct_cldp | Decision b. |
| 54 | Left for the owner: MBDA Marte ER | Not phase A (PHASE-B.md decision 6). |

## 3. Owner decisions (data, built by `famref.round2`)

### a. AS.11 and AS.12 go to France

- **Data:** designers.tsv has AS.11 and AS.12 → France. data/designer_moves.tsv has gre_as11 → fr_as11 and gre_as12 → fr_as12, with designer Nord Aviation.
- **Pages:** the French hidden-sheet row is the designer row (first under the heading, `designer=True`). Greece keeps its own row as an operator row, unchanged: 1969/1971 and 1975/1977 with their sources.
- **Master rows 18 and 19:**
  - B: France.
  - N/O/P: 1956/1956/1958 and 1957/1960/1962, the French rows' values.
  - Q/R: the French rows' sources and basis, without the internal "hidden sheet, from … row N;" provenance.
  - Notes: " Moved to France 2026-12-14 (designer: Nord Aviation); Greece's dates are on its operator row." is appended.
  - G stays "FRA, GRC".
- **Glossary 02:** B22:B23 become France; master Glossary C70:C71 become France.
- **Sort:** block ASM 18:24 is re-sorted (C, then B). No row moves.

### b. CLDP goes to France

- **Data:** designers.tsv has CLDP → France. family_overrides.tsv and designation_aliases.tsv put fr_tv-ct_cldp on the CLDP heading, and it is removed from hidden_no_page.tsv. data/designer_moves.tsv has am_cldp → fr_tv-ct_cldp, with designer Thomson-CSF.
- **Page:** France is the designer row (1993/1995, first test 1988, Low). Italy's row stays as an operator row because its values are sourced. The build stops if they are not.
- **Master row Pods 31:**
  - B: France.
  - G: "FRA, ITA".
  - N:P: 1988/1993/1995.
  - R:T: the French row's sources and basis, and a note naming Thomson-CSF.
- **Glossary:** workbook 08 B34 becomes France and E34 "FRA, ITA"; master Glossary C110 and D110 change the same way.
- **Sort:** block Pods 3:108 is re-sorted. CLDP moves from row 31 to row 25, and the rows between move down one (25 to 30 become 26 to 31).

### c. AIM-9L/I designer is Germany

- designation_designers.tsv has AIM-9L/I → Germany.
- The German master row (ger_aim-9l-i: no IOC, FOC 1989) is now the designer row. The pending USA row is gone.
- A round-2 designer result for it fills both the page row and the master row (see 4).

### d. Held R-37 findings

- research/round2/held_r37m.tsv has two operators lines under R-37M (stores `su_aa-13, su_aa-13_folding_fin`):
  - RUS 2014, without the original R-37's 1988 first test.
  - DZA, local designation RVV-BD, Low.
- They are applied only when the file is passed to `build`. RUS is already on R-37M, so its line adds nothing. DZA adds a row and the code DZA to G and the Glossary.

## 4. Correction and result machinery (`famref/round2.py`)

### How the model is built

- The build starts from the current data and rules.
- It re-applies every accepted result: the sent batches and the fix wave's.
- It then applies, in order: the decisions, the results files, then research/round2/corrections.tsv.
- G is recomputed (`master_codes`) and the Glossary is the page union.
- The edits are a diff from `replay_fixwave()`.
- Invariant test: on the fix wave's frozen data, the build gives no edits and its master equals the live master.

### Results

- **"designer used":** a designer_dates line gives the designer an Operators code only if it says "designer used: yes". Otherwise it is applied as designer_export: the row's code is blank and no G code is added.
- **Pending moved rows and operators lines:** these go through the round-1 code (plan_research), unchanged.
- **Other designer lines:** a line with no stores (placed by family and exact heading), a designer master row (AIM-9L/I), or a row that is already filled (a re-check) updates the designer row and every master row that row backs (same country and same dates). It also updates the line's own stores, which must be the designer's. The master notes' pending sentence is replaced. G takes the code for every master row the line wrote. For those stores, the last line wins over earlier designer lines.
- **check lines:** listed as "not applied" for the controller.

### Corrections

- File: research/round2/corrections.tsv. Columns: action, workbook (NN or tab), sheet, heading, operator_code, field, value, source, note. The header is committed with no lines.
- **Finding a row:** a row matches by heading plus operator_code. A row with a blank code (an export designer row) also matches by its country. Pending rows never match.
- **`set`:** sets one of ioc, foc, first_test, confidence, date_basis, sources or local_designation.
  - If the row backs master rows (same country and dates), the matching master cell changes too: O, P, N, R/S, Q/R.
  - Confidence and local_designation change the page only.
  - A set on a master row's own page row also updates the check rows that check_books compares against.
- **`move_row`:** moves an operator row (not a designer row) to another heading on the same sheet.
  - The row goes after the designer rows, in code order.
  - A missing heading is created in sorted place; on the sheet, the page diff copies row 2's heading format (copyCells).
  - A heading left with no rows is removed.
- **`merge`:** `keep=<IOC year>` keeps one of two or more rows and deletes the others. It refuses to delete a master row's own row. A deleted hidden-sheet row is exempted from the hidden-row check.
- **Rejections:** a line needs a source. A line that cannot be applied is rejected with its reason, changes nothing, and the build goes on.
- Every action has tests.

### Checks before anything is written

- check_books (against the check rows)
- check_hidden_rows
- check_own_codes
- a simulation of every page edit

### Glossary edits

Workbook Glossary B (Designer country) and E; master Glossary C and D.

## 5. CLI and outputs

`python3 -m famref.round2 build [results.tsv ...] [--corrections PATH] [--out DIR]` writes out/round2/master.json, glossary_master.json, NN.json and SUMMARY.md. SUMMARY.md has:

- a file table with the revision to send each file on
- each step's changes (decisions with the data diff, results applied and not applied, corrections)
- the block sorts with the expected row moves
- all live changes with live and new row numbers
- counts

Phase-A output (committed, built with no results and an empty corrections file):

| File | Updates | Edits | Send on |
| --- | ---: | ---: | --- |
| `master.json` | 2 (8 writes, then 4 sortRows) | 12 | master rev 225 |
| `glossary_master.json` | 1 | 3 | master, after master.json |
| `01.json` | 1 (AIM-9: delete row 125, rewrite row 120) | 2 | rev 24 |
| `02.json` | 1 (AS.11, AS.12: France row up, Greece row down; Glossary B22:B23) | 9 | rev 24 |
| `08.json` | 1 (CLDP: France row inserted on top; Glossary B34, E34) | 5 | rev 20 |

Workbooks 03 to 07, 09 and 10 do not change.

Dry run against the controller's research/round2/results/r2_01 to r2_05 (into /tmp, not committed): no problems. 21 lines applied. 10 not applied: the 8 check lines, and 2 r2_04 lines (Penguin, Kh-29TE) that have no operator_code.

## 6. Concerns

1. **PHASE-B.md (committed by the controller at 02:29) needs four things phase A does not have:**
   - Decision 2: moving the US designer row of LAU-68, plus a master Name (C) change to "LAU-68D/A". `move_row` moves operator rows only, and `set` has no master Name field.
   - Decision 4: refreshing the "Designer dates: …" sentence in the master notes when a `set` changes designer dates.
   - Decision 6: a designer master row (Marte ER, IOC 1987 in rev 203) that becomes "designer used: no". Its own ITA evidence would stay in G, and check_own_codes would flag the blank code.
   - A way to drop result lines: Kh-31A1, Kh-58A and r2_02's Litening. The later r2_05 Litening line already wins by file order.
2. **The r2_01 chunk line for AIM-9L/I still names the United States.** Since decision c, a USA result is rejected; it has to be DEU (Germany).
3. **CLDP is now on the early-IOC list:** Italy's 1992 (from secondary refs; SIPRI says 1997) is earlier than France's designer row (1993, as the owner decided).
4. **lgt_rocket_pack (Pods 75, UK designer, G "GBR")** says "apparently never fielded by the RAF". Under the Dec 14 designer rule GBR may not belong in G. Not changed.
5. **`move_row` and `merge` change pages and the Glossary, never master G.** G still comes from evidence.

# Phase B

The Phase-B build is on branch `round2`. Nothing was sent. The base revisions to send on are master 225 and workbooks 01=24, 02=24, 03=20 and 08=20. Workbooks 04, 05, 06, 07, 09 and 10 do not change.

Build command:

```
python3 -m famref.round2 build research/round2/results/r2_01.tsv research/round2/results/r2_02.tsv \
    research/round2/results/r2_03.tsv research/round2/results/r2_04.tsv research/round2/results/r2_05.tsv \
    research/round2/phase_b_results.tsv
```

The build reads corrections.tsv, drop.tsv and decisions.tsv by default. held_r37m.tsv is not passed, because r2_05 refuted the R-37 lines.

## What was built (all tested first: tests/test_round2_phase_b.py, tests/test_round2_build.py)

**(a) Moving a designer row and renaming its master row**

- `move_row` can now carry a designer row, to a heading that has no designer row of its own. The row goes first under that heading.
- A new `set` field, `master_name`, writes the master Name (C) of the master row the page row backs. The workbook Glossary Designations (D) follow it.
- A Name or country change re-sorts that row's guidance block (C, then B).

**(b) The "Designer dates" sentence follows the dates**

- When a `set` changes a designer row's dates or sources, the master note's last sentence ("Designer dates: <hosts>.") is rewritten to match, on every master row the designer row backs.
- A designer result line that updates a filled row does the same.

**(c) "designer used: no" takes out the designer's own code**

- The designer code comes out of the G of every master row the line wrote or the row backs. It stays only if another sourced, non-designer row with that code exists under the same heading.
- The Glossary keeps its page-union rule, so a code another row on the page carries stays there.
- A new `set` field, `designer_used`, accepts the value `no` only and does the same from corrections.tsv.
- check_own_codes exempts these rows.
- SUMMARY lists every code taken out: G of it_marte_mk2 loses ITA (decision 6) and G of lgt_rocket_pack loses GBR (decision 13). In the Glossary only "2 in rocket pack" loses a code (GBR); every other family keeps its code through other rows.

**(d) research/round2/drop.tsv**

- Columns: file, designation, operator_code, mode, reason.
- `drop` skips a line: here Kh-31A1, Kh-58A and r2_02's Litening.
- `compare` changes nothing and reports how the line differs from the live designer row: here the three r2_04 re-checks.

**Also built**

- A designer line fills every pending moved row under its heading, not only the stores it names. r2_05's Litening line names one store; spa_litening and mr_gripen_litening get 1994/1996 and ISR too.
- `merge` takes `keep=<IOC>;<text in the kept row's sources>`, for two USA rows that both had 1991.
- A `set sources` on a hidden-sheet row, and a row merged away, are exempt from the hidden-row check: usn_agm-119_air, uav_gbu-49 and spa_meteor were set, fr_gbu-49 was merged away.
- research/round2/decisions.tsv holds the decision titles and tags the r2_05 lines (decision 8 Litening, decision 9 HMP-250). Corrections are tagged by `note` ("decision N").
- G is recomputed after every line, so SUMMARY's "Phase B, by decision" lists each line with the exact page rows, master cells and Glossary cells it changed, plus the live diff and the block-sort moves.

## Inputs written

- research/round2/corrections.tsv: 35 lines (decisions 2, 3, 4, 5, 6 Qatar, 10, 12, 13).
- research/round2/phase_b_results.tsv: three result lines, each carrying a `decision` column:
  - Marte ER: Italy, 2018/2022/2024, designer used: no (decision 6).
  - AIM-9JULI: 1998/2000, Low, designer used: no, sources the BOE 1998 and defensa.com URLs already on the row (decision 7).
  - AIM-9L/I: 1989/1991, Low, designer used: yes, sources Forecast International (the master row's own URL) (decision 7). Fix round 1 corrected this line: see that section.
- r2_01 has no AIM-9L/I or AIM-9JULI line, so there was nothing to rewrite. The new lines are in this file instead.
- PHASE-B.md now has decisions 12 and 13.

## Outcome per decision (SUMMARY.md lists every cell)

| # | Outcome |
| --- | --- |
| 1 | No change. |
| 2 | LAU-68 page: headings `LAU-68` (AUS 1969) and `LAU-68D/A` (US designer row, 1985/1987, r2_03 sources and basis). The heading `usn_lau-68` is gone. Master Pods row 107: P 1988 → 1987, R/S from r2_03. The master Name change was dropped by decision 16. |
| 3 | Penguin Mk 2 Mod 7: the two USA rows are merged (the hidden-sheet row with local designation AGM-119B is kept). Its dates, basis and sources follow decision 14. |
| 4 | GBU-49: one France row, 2007/2009 (from the 2009 row, the 2005 row merged away). The US designer row becomes 2007/2009. Master Bombs row 76 (mr_gripen_gbu49): N blank, O/P 2007/2009, Q/R from r2_03, and its note ends "Designer dates: raytheon.mediaroom.com; …; fr.wikipedia.org." |
| 5 | Meteor Spain: FOC 2022 → 2020, with the basis (operational on Eurofighter Jan 2022) and r2_03's sources. |
| 6 | Marte ER: the Italy designer row becomes 2018/2022/2024 with no code. Master ASM row 67: N/O/P 2018/2022/2024, Q/R from r2_03, G "ITA, QAT" → "QAT". The existing Qatar row (SIPRI 2023) becomes 2022/2024, Medium, with r2_03's sources plus the SIPRI line. QAT was already in G. |
| 7 | AIM-9JULI: the pending row is filled 1998/2000 Low with no code. Master AAM row 11 gets the dates and its "Designer dates" sentence; no DEU. AIM-9L/I: the German designer row becomes DEU 1989/1991. Master AAM row 12 gets O/P 1989/1991 and G "DEU, EGY, KOR, PHL, UKR". |
| 8 | Litening ISR 1994/1996. Master Pods rows 27, 28 and 29 (all three moved rows) get the dates, the sentence and ISR in G. Glossary 08 Litening gains ISR. |
| 9 | HMP-250: new KOR row. Master Pods row 4: G blank → KOR. Glossary gains KOR. |
| 10 | Already live (SIPRI LS-6-500, PAK 2010 High, PAK in G). Only the row's source text is extended to the decision's wording. |
| 11 | Phase A, as built (step 1 in SUMMARY). |
| 12 | CLDP Italy row: 1997/1998, High, SIPRI source and basis (page only: the master row is France's now). CLDP leaves the early-IOC list. |
| 13 | lgt_rocket_pack: the designer row's code GBR becomes blank (the UK stays the designer). Master Pods G75 is written null (blank). Glossary 08 E2 becomes blank, and so does the master Glossary D. |

r2_04 re-checks (compared, not applied). IOC and FOC equal the live rows in all three:

- Penguin Mod 7: the line adds first test 1990, has confidence High where the live row has Low, and a different basis and sources.
- RB 75T: High where the live row has Medium; different basis and sources.
- Kh-29TE: Low where the live row has Medium; different basis and sources.

The early-IOC list drops from 14 lines to 7. CLDP, GBU-49, Penguin and LAU-68 are off it.

## Outputs (out/round2)

| File | Updates | Edits | Send on |
| --- | ---: | ---: | --- |
| `master.json` | 2 (28 writes, then 4 sortRows: ASM 18:24, Pods 3:108) | 32 | master rev 225 |
| `glossary_master.json` | 1 | 7 | master, after master.json |
| `01.json` | 1 | 7 | rev 24 |
| `02.json` | 1 | 24 | rev 24 |
| `03.json` | 1 | 4 | rev 20 |
| `08.json` | 1 | 21 | rev 20 |

- Results: 20 applied. 8 not applied (all of them r2_03 check lines). 3 dropped and 3 compared.
- Corrections: 35 applied, 0 rejected.
- Tests: 263 passed.

## Concerns (Phase B)

1. **Penguin, decision 3:** the kept USA row's old basis cited SIPRI deliveries of 64 Mod 7 missiles in 1991–1993. The merge deleted SIPRI's USA 1991 row, as approved. The page now shows 1994 only.
2. **LAU-68, decision 2:** usn_lau-68 (now LAU-68D/A) keeps AUS in G although Australia's row is now under plain LAU-68. G was left alone because the page's set of operator codes did not change (as you ruled). Only decision 13 changed a page's code set (GBR), and the designer-used rule handled it.
3. **LAU-68D/A FOC:** it goes from 1988 to 1987, following r2_03's 1985/1987, on both the page and master P107.
4. **Decision 6:** no second Qatar row was added. The existing SIPRI Qatar row took the 2022/2024 dates.

## Phase B update: decisions 14 to 16

The coordinator's rulings are recorded as decisions 14 to 16 in PHASE-B.md and decisions.tsv, and as corrections.tsv lines (45 lines now):

- Decision 3's four `set` lines are replaced by decision 14's. Its merge stays.
- Decision 2's `master_name` line is removed (decision 16).

Code: a new `set` field, `master_date_basis`, writes the master Date basis only and leaves the page row's basis alone. The "Designer dates" sentence now names a source that is not a URL by its title, the text before a parenthesis or comma: "SIPRI Arms Transfers Database" instead of 40 cut characters. This form is used for every round-2 sentence. Both changes were tested first.

| # | Outcome |
| --- | --- |
| 14 | Penguin Mk 2 Mod 7, the merged USA row: 1991/1993 Medium were already its own values; it takes the ruling's basis, and sources "SIPRI Arms Transfers Database (USA from Norway, Penguin-2 Mod-7, AGM-119B)" plus the globalsecurity and designation-systems links. The designer row (Norway, no code): 1994/1996 Low → 1991/1993 Medium, first test blank, with the same basis and sources. Master ASM row 30 (spa_agm-119b): N blank, O 1991, P 1993, Q/R matching, note ending "Designer dates: SIPRI Arms Transfers Database; globalsecurity.org; designation-systems.net." No NOR in G. |
| 15 | RB 75T: confidence Medium → High, with r2_04's basis and sources (master ASM row 132 Q/R too; the note has no Designer dates sentence). Kh-29TE: confidence Medium → Low, with r2_04's basis and sources (master ASM row 129 Q/R; its sentence now lists bigenc.ru, ru.wikipedia.org and nvo.ng.ru). IOC and FOC are unchanged for both. |
| 16 | Master Pods C107 keeps its value (blank), and the Glossary Designations stay `usn_lau-68`. The master Date basis S107 starts "Dates are the LAU-68D/A's (the only dated variant). " followed by r2_03's basis. The page row keeps r2_03's basis. AUS stays in G. The LAU-68D/A heading stays. Only CLDP moves in the Pods block sort now. |

The early-IOC list is 7 lines; Penguin is off it.

### Outputs now (out/round2; send on master 225, 01=24, 02=24, 03=20, 08=20; 04–07, 09 and 10 unchanged)

| File | Updates | Edits |
| --- | ---: | ---: |
| `master.json` | 2 (30 writes, then the ASM 18:24 and Pods 3:108 sorts) | 34 |
| `glossary_master.json` | 1 | 7 |
| `01.json` | 1 | 7 |
| `02.json` | 1 | 27 |
| `03.json` | 1 | 4 |
| `08.json` | 1 | 20 |

- Results: 20 applied, 8 not applied (the r2_03 check lines), 3 dropped, 3 compared. The compare lines in SUMMARY now say that decisions 14 and 15 act on them.
- Corrections: 45 applied, 0 rejected.
- Tests: 266 passed.

### Concerns

1. **Penguin's merged USA row keeps first test 1990,** from the hidden sheet (globalsecurity). By decision 14's reasoning this is the same Techeval/Opeval figure that is not a first test. The ruling did not cover this row's first test, so it is unchanged; one `set first_test` line would blank it.
2. **The ruling's IOC 1991, FOC 1993 and Medium were already the merged USA row's own values.** The confidence line is listed in SUMMARY with "(no sheet change)".

# Fix round 1

The review (/home/claude/review/round2-review.md) found C1, I1–I4 and M1–M7. Each is addressed below. Rulings 17–21 are in PHASE-B.md and decisions.tsv. Behavior changes were tested first. Nothing was sent.

## Findings addressed

| Finding | What was done | Covering test |
| --- | --- | --- |
| C1 | "Rivista Aeronautica 4/97" is removed from the AIM-9L/I line's sources and basis; the basis keeps "1997 per an Italian forum". The source "Forecast International, AIM-9 Sidewinder report (1996)" became "Forecast International 1996", the name PHASE-B.md holds; the line had added a report title no input holds. | test_round2_build: test_decisions_6_7_17_codes_and_dates |
| I1 → ruling 17 | Marte ER is counted by aircraft use only. The Qatar row and the Italy designer row (no code) become 2024/2026 with ruling 17's basis; the designer first test is 2018. The Qatar row takes r2_03's sources and confidence (the SIPRI suffix I had added is gone). Master it_marte_mk2: N/O/P 2018/2024/2026, Q/R matching, G "QAT". | test_decisions_6_7_17_codes_and_dates |
| I2 | Every "(PHASE-B decision N)" tag is stripped from phase_b_results.tsv; the `decision` column keeps the number. | test_round2_outputs: test_written_text_has_no_workflow_tags_or_british_spellings |
| I3 → ruling 18 | When `move_row` leaves a heading, or makes a new one, without a designer row, the heading gets its designer country's "research pending" row (`pages._pending`) directly under it. A heading left with no rows, or only that placeholder, is removed. Group headings get none. Plain LAU-68 now shows the USA pending row above AUS. | test_round2_phase_b: test_move_rows_leave_every_heading_with_a_designer_row; test_round2: test_move_row_to_a_new_heading_and_merge; test_round2_build: test_decisions_2_and_16_lau68 |
| I4 → ruling 19 | Kept as built. SUMMARY now names master Pods rows 28 and 29 under decision 8, with their G and O/P before and after. | test_summary_lists_each_decision |
| M1 | SUMMARY lists the 12 local designations in applied designer lines, which are not written (a designer row's column D is not written this round). | test_summary_lists_each_decision |
| M2 | "defence" becomes "defense". The only written occurrence was r2_03's Qatar basis, which ruling 17's text replaces ("coastal-defense"). The ones left are inside URLs. | the text test |
| M3 → ruling 20 | The LAU-68D/A row's confidence becomes Medium, from r2_03 (one correction line). | test_decisions_2_and_16_lau68 |
| M4 → ruling 21 | The AIM-9JULI line is dropped (drop.tsv). No edit touches the JULI designer row, master row 11 (spa_aim-9juli) or its G cell. AIM-9L/I stays as built. | test_round2_build: test_ruling_21_no_edit_touches_the_aim9juli_rows |
| M5 | `_set` (and `designer_used`) now refuses a page row that is a master row's (from_row) or a designer row when master rows of its country exist under the heading and none has its dates. Before, such a set changed the page and silently skipped the master. Old-country rows (Greece on AS.11, Italy on CLDP) have no such master row, so they stay page only, which decision 12 needs. | test_round2_phase_b: test_set_refuses_a_row_whose_master_row_disagrees |
| M6 | No change. SUMMARY's new "Left as live" section says so (Penguin first test 1990), along with AIM-9JULI (ruling 21). | test_summary_lists_each_decision |
| M7 | A golden test rebuilds out/round2 with the command SUMMARY records and compares every file byte for byte. A text test covers written cells: "PHASE-B", "defence" and "programme" outside URLs and quoted titles, with a self-test that the check catches them. The unused `master_name` path is removed: a `set master_name` line is now rejected, and the master edits refuse any Name (C) change. Its test now covers `move_row` alone. | test_round2_outputs (3 tests); test_master_name_is_not_a_set_field_any_more; test_move_rows_leave_every_heading_with_a_designer_row |

## Command run and its output

```
python3 -m famref.round2 build research/round2/results/r2_01.tsv research/round2/results/r2_02.tsv \
    research/round2/results/r2_03.tsv research/round2/results/r2_04.tsv research/round2/results/r2_05.tsv \
    research/round2/phase_b_results.tsv
master.json: 2 updates, 33 edits
glossary_master.json: 1 updates, 7 edits
01.json: 1 updates, 6 edits
02.json: 1 updates, 27 edits
03.json: 1 updates, 4 edits
08.json: 1 updates, 20 edits
results: 19 applied, 8 not applied; corrections: 46 applied, 0 rejected
```

Full suite: 272 passed.

## Outputs (send on master 225, workbooks 01=24, 02=24, 03=20, 08=20; 04, 05, 06, 07, 09 and 10 do not change)

| File | Updates | Edits |
| --- | ---: | ---: |
| `master.json` | 2 (29 writes, then the ASM 18:24 and Pods 3:108 sorts) | 33 |
| `glossary_master.json` | 1 | 7 |
| `01.json` | 1 | 6 |
| `02.json` | 1 | 27 |
| `03.json` | 1 | 4 |
| `08.json` | 1 | 20 |

Corrections: 46 applied, 0 rejected (ruling 20 added one line; ruling 17 rewrote the five Qatar lines). Results: 19 applied, 8 not applied (the r2_03 check lines), 4 dropped (AIM-9JULI added), 3 compared.

## Concerns

1. **No "Designer dates" sentence on it_marte_mk2.** Ruling 17 asks for an updated sentence, but the row has no notes at all: it is the designer's own row, not a moved row. I added none. Its Date sources and Date basis match the designer row.
2. **Marte ER designer row basis.** It is ruling 17's text verbatim, without "designer used: no". The line still counts as an export (no ITA code), because it does not say "designer used: yes".
3. **The new LAU-68 pending row is not in research/queue_round2.tsv** (the queue from the fix wave). The next research round should ask for the plain LAU-68's US first delivery.

# Fix round 1b

Two more rulings are now in PHASE-B.md, decisions.tsv and corrections.tsv (54 lines). Behavior changes were tested first. Nothing was sent.

| Ruling | What was done | Covering test |
| --- | --- | --- |
| 22: AIM-9JULI 1996/1998 Low, an estimate (replaces 21) | r2_06_juli.tsv is copied to research/round2/results/ as the research record. The JULI drop line is gone, and so is decision 7's JULI line in phase_b_results.tsv, which r2_06 supersedes (with the drop gone it would have applied too). r2_06's designer line fills the pending row as an export, and with it master row 11. Corrections then set the final values. Designer row: IOC 1996, FOC 1998, the estimate basis, no code. Master AAM row 11: O 1996, P 1998, R the basis, and the note's "research pending" becomes "Designer dates: boe.es; defensa.com; desarrolloydefensa.blogspot.com; forecastinternational.com."; G stays "ESP". Spain's own row: 1996/1998, Low, local designation AIM-9JULI, the Spanish basis, and r2_06's Spain sources (page only, because the master row is Germany's now). | test_round2_build: test_ruling_22_aim9juli_estimate |
| 22: picking one of two rows | The JULI heading has two Spain rows. operator_code now takes a row selector: `ESP\|master` is the row that is a master row's own, and `ESP\|sources~<text>` is the row whose sources contain the text. A plain code that matches two rows is still refused. | test_round2_phase_b: test_a_row_selector_picks_one_of_two_rows_with_a_code |
| 23: Marte ER from SIPRI's NH-90 NFH record (amends 17) | The local SIPRI CSV has 55 Marte-ER for NH-90 NFH (ordered 2018, delivered 2023–2025) and 40 for coastal defense (ordered 2016, delivered 2022–2023). Qatar row: 2023/2025, High, the ruling's basis, sources "SIPRI Arms Transfers Database (Qatar from Italy, Marte-ER for NH-90 NFH)" plus r2_03's. Italy designer row: 2023/2025, first test 2018, the same basis and sources, no code. Master it_marte_mk2: N/O/P 2018/2023/2025, Q/R matching, G "QAT". | test_ruling_23_marte_er_from_the_nh90_record |
| research/queue_next.tsv | Started for the next round, written from the round-2 model by `round2.next_queue`, with rows as they stand after round 2. It holds 1 designer_dates line (plain LAU-68, USA, research pending, page row 3), 12 local_designation lines (review M1's column D candidates, with values), and 2 check lines (Penguin Mk 2 Mod 7 first test 1990 on the Spain row 8 and the USA row 13, review M6). | test_queue_next_is_the_model_s |

r2_06's Spain line is an operators line with no stores, so it is listed under "not applied". Its values reach the page through ruling 22's corrections, as ruled. That build message is now explicit.

## Command run and its output

```
python3 -m famref.round2 build research/round2/results/r2_01.tsv research/round2/results/r2_02.tsv \
    research/round2/results/r2_03.tsv research/round2/results/r2_04.tsv research/round2/results/r2_05.tsv \
    research/round2/results/r2_06_juli.tsv research/round2/phase_b_results.tsv
master.json: 2 updates, 34 edits
glossary_master.json: 1 updates, 7 edits
01.json: 1 updates, 8 edits
02.json: 1 updates, 27 edits
03.json: 1 updates, 4 edits
08.json: 1 updates, 20 edits
results: 20 applied, 9 not applied; corrections: 54 applied, 0 rejected
```

Full suite: 275 passed.

## Outputs (send on master 225, workbooks 01=24, 02=24, 03=20, 08=20; 04, 05, 06, 07, 09 and 10 do not change)

| File | Updates | Edits |
| --- | ---: | ---: |
| `master.json` | 2 (30 writes, then the ASM 18:24 and Pods 3:108 sorts) | 34 |
| `glossary_master.json` | 1 | 7 |
| `01.json` | 1 | 8 |
| `02.json` | 1 | 27 |
| `03.json` | 1 | 4 |
| `08.json` | 1 | 20 |

- Results: 20 applied. 9 not applied: the 8 r2_03 check lines and r2_06's Spain line.
- 3 lines dropped and 3 compared.
- Corrections: 54 applied, 0 rejected.

## Concerns

1. **Marte ER designer row confidence** stays Medium. Ruling 23 sets High on the Qatar row only, but the designer row's date rests on the same SIPRI record.
2. **Spain's own JULI row (row 88)** now has IOC 1996 but still no operator code. Its code comes from evidence, and in rev 203 the row had no IOC; `set` has no operator field. The other Spain row (row 89) carries ESP, so the Glossary is unchanged.
3. **Spain row basis:** I read "the same estimate text" as the designer basis without its closing "designer used: no".
4. **Kh-31A1 and Kh-58A** (held SIPRI labels) stay research pending; queue_next.tsv does not list them, because that was not asked.

# Fix round 2c

Two rulings and two queue lines are now in PHASE-B.md, decisions.tsv and corrections.tsv (61 lines). Behavior changes were tested first. Nothing was sent.

| Ruling | What was done | Covering test |
| --- | --- | --- |
| 24: AIM-9B, AIM-9L and AIM-9M notes from the 1987 DoD milestone data base (owner's card) | The page is kept as research/round2/sources/dod-1987-milestones-aim9.jpg. Six corrections lines go on the USA designer rows (`USA\|master`) of the three headings. The rows are master-backed, so page J/K and master R/Q change together. No dates change. AIM-9L: "full production 1977" becomes the ruling's text. AIM-9B and AIM-9M: the ruling's text is appended (AIM-9M's final period is dropped first). Each Date sources gets the line "1987 DoD milestone data base". New `set` field `add_source`: it appends a source the row lacks (a trailing [tag] is ignored when comparing) in the cell's own separator, then works as a sources set. These cells are newline lists, which a TSV value cannot hold. | test_ruling_24_aim9_milestones; test_add_source_appends_a_source_in_the_cells_own_separator |
| 25: AIM-9JULI's two Spain rows merged (re-review item 3) | One line, `merge 01 AIM-9 AIM-9JULI ESP keep=1996`, after ruling 22's sets. `merge` was extended. A kept row with no code takes the merged code and an operator country (its own, else the code's); a designer row never takes one. The kept row also takes the deleted rows' sources it lacks, with no duplicates. Row 88 now: ESP, Spain, AIM-9JULI, 1996/1998, Low, its own basis, 7 sources. Row 89's two defensa.com links were already there; larazon.es and greatbustardsflight were added. Row 89 is deleted. The AIM-9 Glossary keeps ESP, and G of spa_aim-9juli stays ESP. | test_merge_carries_the_code_and_the_sources_to_the_kept_row; test_merge_never_puts_a_code_on_a_designer_row; test_ruling_22_aim9juli_estimate |
| queue_next.tsv: Kh-31A1 and Kh-58A | `next_queue` adds a designer_dates line for each designer line drop.tsv holds (mode drop) whose designer row is still research pending. The question gives the hold reason and the held line's dates: Kh-31A1 (Kh-31 row 5, 2000/2002 Low) and Kh-58A (Kh-58 row 7, 1987/1989 Medium). The file has 3 designer_dates lines, 12 local_designation lines and 2 check lines. | test_queue_next_is_the_model_s |

Merge message: a deleted row with no IOC now reads "no IOC", not "None". A deleted row with no sources no longer raises an error.

## Command run and its output

```
python3 -m famref.round2 build research/round2/results/r2_01.tsv research/round2/results/r2_02.tsv \
    research/round2/results/r2_03.tsv research/round2/results/r2_04.tsv research/round2/results/r2_05.tsv \
    research/round2/results/r2_06_juli.tsv research/round2/phase_b_results.tsv
master.json: 2 updates, 39 edits
glossary_master.json: 1 updates, 7 edits
01.json: 1 updates, 12 edits
02.json: 1 updates, 27 edits
03.json: 1 updates, 4 edits
08.json: 1 updates, 20 edits
results: 20 applied, 9 not applied; corrections: 61 applied, 0 rejected
```

Full suite: 279 passed. That includes the golden test, which rebuilds and compares out/round2, and the written-text test.

## Outputs (send on master 225, workbooks 01=24, 02=24, 03=20, 08=20; 04, 05, 06, 07, 09 and 10 do not change)

| File | Updates | Edits | Change from fix round 1b |
| --- | ---: | ---: | --- |
| `master.json` | 2 (35 writes, then the ASM 18:24 and Pods 3:108 sorts) | 39 | +5 writes: Q and R of AAM rows 36, 42, 43, 51 and 53 |
| `glossary_master.json` | 1 | 7 | none |
| `01.json` | 1 | 12 | +4: J:K of AIM-9 rows 3, 91 and 127, and delete row 89 (row 88's write now carries ESP and the merged sources) |
| `02.json` | 1 | 27 | none (byte-identical) |
| `03.json` | 1 | 4 | none (byte-identical) |
| `08.json` | 1 | 20 | none |

- Results: 20 applied, 9 not applied. 3 lines dropped and 3 compared.
- Corrections: 61 applied, 0 rejected.
- SUMMARY: 27 page row lines removed, 27 added and 16 rewritten; 21 master rows with changed cells.

## Concerns

1. **Two master rows change that the ruling does not name.** Live, AAM row 51 (swe_rb24, the RB24) and row 53 (swe_rb24l, mr_viggen_rb74, mr_gripen_rb74, the RB 74) hold exactly the AIM-9B's and AIM-9L's dates, Date basis and Date sources. `set` writes every master row the page row backs, so both get the new text and stay identical to rows 36 and 42. Limiting the change to rows 36, 42 and 43 would need new code.
2. **Repeated or crossing text.** AIM-9L's basis now gives the April 1976 contract and April 1978 full production twice: in the new text, and again in the existing 1987 DoD sentence that follows. AIM-9M's basis gives FSD both "from February 1976" (the ruling) and "Nov 1977" (the existing text). The owner's page lists both FSD dates, from different sources.
3. **AIM-9M's final period** is gone. The ruling's "; ..." text follows "production began 1982".
4. **A possible duplicate source.** Each of the three Date sources already cites apps.dtic.mil/.../a194386.pdf. It is probably the same document: the AIM-9B basis calls it "Aerospace Weapon System Acquisition Milestones: A Data Base (1987)". The name line was added beside it, as ruled. I did not check this online.
5. **`merge` now carries sources on every merge.** The earlier Penguin (line 8) and GBU-49 (line 17) merges now read "it takes the deleted rows' sources" in SUMMARY, with step lines to match. Later set lines replace those sources, so 02.json and 03.json are byte-identical.
6. **Still open from the re-review:** D2 (Marte ER designer row confidence Medium), D3 (no Designer dates sentence on it_marte_mk2) and D5 (sources not checked online). D1 and D4 are done.

# Fix round 2d

Ruling 26 replaces ruling 24's text. Nothing was sent.

- **corrections.tsv (58 lines):** ruling 24's six lines (three bases, three `add_source`) are gone. In their place are three `set date_basis` lines with the ruled text, on the USA designer rows (`USA|master`) of AIM-9B, AIM-9L and AIM-9M. The page J cells change, and so do master R on AAM rows 36, 42 and 43 and on rows 51 (RB24) and 53 (RB 74), which mirror them.
- **Unchanged:** Date sources (page K, master Q) and all dates keep their live values. The page image stays at research/round2/sources/dod-1987-milestones-aim9.jpg. The `add_source` field stays in the code with its test, but no line uses it now.
- **Kept from the page rows:** nothing. Live, each USA designer row's basis was identical to its master row's, so the whole basis was replaced; the test checks this.
- **decisions.tsv and PHASE-B.md:** 24 is marked replaced by 26, and 26 is added with the three texts. SUMMARY lists decision 24 with no lines.
- **Fix round 2c concerns:** 2 to 4 are settled by the ruling, and 1 is accepted (the mirrored rows follow).

Build (same command as fix round 2c): master.json 2 updates, 39 edits; glossary_master.json 1, 7; 01.json 1, 12; 02.json 1, 27; 03.json 1, 4; 08.json 1, 20. Results: 20 applied, 9 not applied. Corrections: 58 applied, 0 rejected. Compared with e21614f (before ruling 24), master differs only in R36, R42, R43, R51 and R53. 01.json differs only in J3, J91 and J127 and in ruling 25's row 88 write and row 89 delete. Send on master 225, 01=24, 02=24, 03=20, 08=20. Full suite: 279 passed (test_ruling_26_aim9_basis replaces the ruling-24 test).
