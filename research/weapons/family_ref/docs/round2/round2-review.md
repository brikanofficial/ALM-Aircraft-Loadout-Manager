# Round 2 review (branch `round2`, main..round2)

Reviewer: read-only. Nothing in the repo was changed, nothing committed or sent, no network. I rebuilt the outputs into /tmp, and the rebuild is byte-identical to `out/round2/*` (all six JSON files and SUMMARY.md). `python3 -m pytest -q` gives 266 passed. `git status` is clean.

How I checked the outputs, independent of the implementer's own `simulate`:
- Replayed the live state with `replay_fixwave`.
- Applied `out/round2/{01,02,03,08}.json` with my own row-shifting simulator (writeCells, insertRows, deleteRows, copyCells, in file order).
- Applied `master.json` and `glossary_master.json` with `replay.apply_master_edits`.
- Compared the results with the model, with the decisions, and with the result TSVs cell by cell.

## Verdicts

- Spec compliance: ❌. The values match the decisions almost everywhere, but there is one unsupported citation (C1), one approved decision that conflicts with the aircraft-only rule (I1), and internal tags in live text (I2).
- Quality: Changes requested. Fixing C1, I1 (once the owner rules), I2 and I3 would make it ready.

Counts: Critical 1, Important 4, Minor 7.

## Spec compliance, decision by decision

| # | Result | Check |
| --- | --- | --- |
| 1 | ✅ | No edit touches AIM-9P-3 or RB24J (01.json has no AIM-9P-3 write). The US row keeps its 1983. |
| 2 | ⚠️ | LAU-68 sheet is now `LAU-68` (AUS 1969, row 3) and `LAU-68D/A` (US designer row 1985/1987, row 5). The heading is created with `copyCells A2:K2`. Master P107 is 1987 and R107 holds the r2_03 sources and basis. Two gaps: plain `LAU-68` has no designer row (I3), and the US row's confidence stays Low while r2_03 says Medium (M3). |
| 3 | ✅ | Penguin: one USA row (the hidden-sheet row is kept, the SIPRI duplicate is deleted at 02.json `deleteRows Penguin 14:14`). Dates and basis come from decision 14. |
| 4 | ✅ | GBU-49 has one FRA row, 2007/2009, Medium, with the r2_03 sources (03.json E4). The row for 2009 is kept and the 2005 row's content is overwritten. The US designer row is 2007/2009 (E3). Master mr_gripen_gbu49 has N blank, O 2007, P 2009, new Q/R, and a "Designer dates" sentence listing the six hosts. |
| 5 | ✅ | Meteor ESP: IOC 2014 kept, FOC 2020, Medium. Basis includes "operational on Eurofighter (C.16, P2Eb) Jan 2022". Sources are the r2_03 sources (01.json F4). |
| 6 | ❌ | The cells match the decision: designer row Italy 2022/2024/2018 Medium with no code (02.json B8), master N67 2018/2022/2024, G67 "QAT", Qatar row 2022/2024 Medium. But the 2022 date is naval/ground-launched use (I1). |
| 7 | ⚠️ | AIM-9JULI: 1998/2000 Low, no DEU, master O11 plus "Designer dates: boe.es; defensa.com." AIM-9L/I: 1989/1991 Low, DEU on the page and in G12. Both have the right basis text, but `(PHASE-B decision 7)` is appended (I2). The AIM-9L/I sources include "Rivista Aeronautica 4/97", which appears nowhere in the repo (C1). |
| 8 | ⚠️ | Litening designer row Israel 1994/1996 Medium with ISR (08.json E3). The line names one store pair, but master rows 28 and 29 also get the dates and ISR in G (I4). |
| 9 | ✅ | HMP-250: KOR row (Medium, no dates, 08.json insert below row 3). G4 "KOR". Glossary E43 and master Glossary D148 "KOR". |
| 10 | ✅ | LS-6/500 PAK 2010 High was already live. 03.json K11 only extends the source text, and it matches the decision wording exactly. |
| 11 | ✅ | Phase A as built (see the table below). |
| 12 | ✅ | CLDP ITA row: 1997/1998 High, SIPRI source and basis (08.json A4). France designer row 1993/1995/1988 is kept. Master am_cldp keeps France's dates. |
| 13 | ✅ | `2 in rocket pack` designer code GBR cleared (08.json B3 null). Master G75 null, workbook Glossary E2 null, master Glossary D8 null. These are the only page, G or Glossary clears of a code outside the "designer used: no" result lines. |
| 14 | ✅ | Penguin USA row 1991/1993 Medium with the ruling's basis and sources. Norway designer row 1991/1993 Medium, first test blank, no code, same basis and sources. Master spa_agm-119b has N blank, O 1991, P 1993, Q/R matching, and the note sentence updated. No NOR in G. |
| 15 | ✅ | RB 75T High and Kh-29TE Low with the r2_04 basis and sources. IOC and FOC are unchanged. Master Q/R written (rows 132 and 129). The Kh-29TE sentence is updated; RB 75T has none. |
| 16 | ✅ | master.json has no column C write. S107 starts "Dates are the LAU-68D/A's (the only dated variant). ". G107 keeps AUS. The Glossary Designations stay `usn_lau-68`. The page heading `LAU-68D/A` stays. |

Phase A (CODE-BRIEF):

| Item | Result | Check |
| --- | --- | --- |
| 3a AS.11/AS.12 | ✅ | France designer row first (row 3), Greece operator row (row 4) with its own dates. Master B18:B19 France, N:P 1956/1956/1958 and 1957/1960/1962, notes appended exactly as briefed. Glossary B22:B23 and master C70:C71 "France". |
| 3b CLDP | ✅ | France designer row from `fr_tv-ct_cldp`, Italy kept (sourced). Master B31, G31 "FRA, ITA", N:P 1988/1993/1995, note names Thomson-CSF. Glossary B34, E34, D110 and C110. |
| 3c | ✅ | AIM-9L/I designer is Germany. |
| 3d | ✅ | The held R-37M lines are not passed to `build`, because r2_05 refuted them. |
| 5 | ✅ | CLI writes the six files plus SUMMARY. |

Traceability (A): I found no write that traces to no decision, result line, or phase-A item. Every page, master and Glossary write maps to a line in SUMMARY. The only extension is I4. The page-code clears are the "designer used: no" lines (PL-15E, Kh-59ME, Kh-59MK, YJ-9E, AVQ-23E, Litening-5, AIM-9JULI, Marte ER) plus decision 13.

Exact-value checks I ran:
- Every applied designer row (r2_01, r2_02, r2_05, phase_b_results) equals its TSV line in IOC, FOC, first test, confidence, date basis and sources (zero diffs). The exceptions are the intentional tag appends in I2.
- Codes follow the "designer used" text: yes gives a code (AIM-7C, PL-5E, AGM-45A, AGM-84H, AGM-88F, Brimstone-2, Kh-31M, Kh-58U, Marte-1, Litening, AIM-9L/I), and no or "no evidence" gives none.
- Glossary Operators equal the union of the page codes (excluding pending rows) for all 260 pages in the four workbooks after the edits. The master Glossary writes agree cell for cell with the workbook ones.

## B. Row and cell addresses

- Master: all writes use the live (pre-sort) rows and come in update 1. The sorts are update 2 (ASM `18:24`, Pods `3:108`, each by C then B). Block 18:24 is exactly the "Wire guided" block (heading at 17, next heading at 25). Block 3:108 runs from the heading at row 2 to the last Pods row, with no heading inside.
- Sort outcome: ASM has no moves (France sorts first, as AS.11 and AS.12 already sit at 18 and 19). Pods has CLDP 31 to 25, and the rows from 25 to 30 move down one. Every block of the resulting master is in (B, C) order under the repo's collation, and my own run of the master edits equals the model.
- Workbooks: my simulator reproduces the model's pages exactly for all 260 pages. Bottom-up order holds, so no write lands on a shifted row. Examples checked: Penguin `delete 14` then `J13` then `E6`. LAU-68 `delete 4`, `insert 2 below 3`, `copyCells` to A4, then writes at A4, A5, A3 and A2. CLDP `insert below 3`, then A4 and B3. GBU-49 `delete 5`, then E4 and E3. AIM-9 `delete 125`, then B120 and B87.
- Workbooks 04 to 07, 09 and 10: pages unchanged (compared against the replayed live state).

## C. Engine limits

| File | Edits | Weight | Cells | Base revision |
| --- | ---: | ---: | ---: | --- |
| master.json (2 updates) | 30 + 4 | 30 + 20 | 76 | 225 |
| glossary_master.json | 7 | 7 | 8 | master chain, after master.json |
| 01.json | 7 | 10 | 50 | 24 |
| 02.json | 27 | 42 | 163 | 24 |
| 03.json | 4 | 7 | 15 | 20 |
| 08.json | 20 | 36 | 99 | 20 |

All are far under 64 weight and 5,000 cells. The bases match the brief. The files themselves carry no revision; it is only in SUMMARY.md's table, as for the fix wave.

## D. Project rules

- Designer row is first delivery to anyone: holds on every touched heading, except the known cases (M4, and the Meteor GBR designer row 2016 against Spain 2014, which decision 5 kept and the early-IOC list carries).
- Designer code only if its own forces used the store: holds.
- Aircraft-only: fails for Marte ER (I1). I found no other ship- or ground-launched date.
- Column C unchanged: ✅.
- US English: one "defence" in written text (M2). The rest are URLs or French names.
- Page row order: the only problem is I3.
- Null clears: no clear is outside the decisions and the "designer used: no" lines.

## Findings

### Critical

**C1. A source name with no support in the repo is written to live cells** (`research/round2/phase_b_results.tsv:4`; `out/round2/master.json` Air-to-air missiles O12:P12 and sources/basis; `out/round2/01.json` AIM-9 B120).
- Failure: the AIM-9L/I designer row and master row ger_aim-9l-i get the source "Rivista Aeronautica 4/97 (Italian forum citation)" and the basis "1997 per an Italian forum (Rivista Aeronautica 4/97)". Decision 7 says only "1997 per an Italian forum", with sources "Forecast International 1996; defensa.com; BOE 1998". `grep -r "Rivista"` finds the name only in phase_b_results.tsv and code-report.md. NOTES.md, r2_01.tsv and the chunks say only "an Italian forum". The name was added when the line was written.
- Fix: drop "Rivista Aeronautica 4/97" from the sources and basis, and keep "1997 per an Italian forum". If the controller's r2_01 report text really carries that citation, put it in a repo file the build reads.

### Important

**I1. Marte ER IOC 2022 is naval/ground-launched use, which the aircraft-only rule excludes** (`research/round2/corrections.tsv:31`, `phase_b_results.tsv:2`; 02.json Marte B8 and E9; master.json N67:P67).
- Failure: r2_03's own basis says the 2022 deliveries were the "naval/ground Marte ER (QENF coastal defence)", and the aircraft (NH90) batch reached the Qatar Emiri Air Force "by April 2024". Under "count only aircraft use", the Qatar IOC and the designer's first delivery would be 2024 (FOC later). Decision 6 gives 2022/2024, so the code follows the decision. The conflict is between the decision and the project rule.
- Fix: ask Brikan (question card, saying that this changes the sheets and the master list's dates). If he agrees, set IOC 2024 on the designer row, the QAT row and master O67, and re-derive FOC.

**I2. Internal workflow tags are written into live text** (`phase_b_results.tsv:2-4`, so 01.json AIM-9 B87 and B120, 02.json Marte B8, master.json O11, O12 and N67/R67 basis cells).
- Failure: "(PHASE-B decision 6)" and "(PHASE-B decision 7)" end the Date basis of six live cells (three page cells, three master cells). Readers of the sheets cannot interpret them.
- Fix: remove the tags from the three lines in phase_b_results.tsv and rebuild. Use the `decision` column, which already carries the number, and add a test that no cell in out/round2 contains "PHASE-B".

**I3. `move_row` leaves a heading with no designer row** (`famref/round2.py:789-822`; 08.json LAU-68 A3).
- Failure: after decision 2, the plain `LAU-68` heading has only the AUS row (row 3), directly under the heading. Every other heading has a designer row or a "research pending" placeholder. A heading created or emptied by `move_row` never gets either. The AUS 1969 row is also the only dated row there.
- Fix: in `_move_row`, add a pending designer row (`pages._pending`) when the source heading loses its designer row and the target is new. Or, by owner decision, say the AUS row is the designer-position row. Add a test.

**I4. Litening dates and ISR are written to two master rows that r2_05 does not name** (`famref/round2.py:433-446`, `_sweep_pending`; master.json Pods rows 28 and 29: G28 "ISR, SWE", G29 "ESP, ISR", O/P 1994/1996, R/S text).
- Failure: the r2_05 line names `usaf_aaq-28_litening, usn_aaq-28_litening` only. The implementer's rule fills every pending moved row under the heading. That rule is how round 1 behaved, and decision 8 does not mention it. G on a Swedish Gripen pod row and a Spanish Litening row now lists Israel.
- Fix: confirm with the owner (explain that this changes G and dates on master rows 28 and 29 only), or restrict the sweep to dates and leave G alone.

### Minor

- **M1. Local designations in designer lines are dropped without a note.** Lines such as AIM-7C "AAM-N-6 Sparrow III", AGM-45A "ASM-N-10 Shrike", AGM-84H "SLAM-ER", Kh-31M "Kh-31AD / Kh-31M", Kh-58U and Marte-1 "Marte Mk 1" never reach column D (`research._designer_fill` has no local field, as in round 1). Add them to SUMMARY's "not applied" notes, or write column D.
- **M2. "defence" in written text** (`corrections.tsv:31`, 02.json Marte E9 basis: "QENF coastal defence"). Change to "defense".
- **M3. LAU-68D/A page confidence stays Low** where r2_03's line says Medium. Decision 2 is silent. Confirm.
- **M4. AIM-9JULI page has a Spain row older than the designer row.** The hidden-sheet row `spa_aim-9juli` (workbook 01, AIM-9 sheet, row 88) has FOC 1992 and IOC blank ("conversions early 1990s"), while the new designer row is 1998/2000. The decision calls it an upper bound, and the basis says so. Consider a short note, or leave it as decided.
- **M5. Fragile correction order.** `_set` (`round2.py:692`) finds the master rows a page row backs by matching country plus the current (IOC, FOC, first test). If a `set foc` runs before `set ioc` and the page and master dates have already diverged, the master is silently skipped and SUMMARY just says "(page only)". Raise instead when the page row has `from_row` or `_backed` finds nothing for a designer row.
- **M6. Penguin first test.** The kept USA row (and the Spain row 8) still shows first test 1990, the Techeval/Opeval figure decision 14 says is not a first test. Implementer concern 1; the owner has not ruled.
- **M7. Test gaps.** There is no test that pins `out/round2` against a rebuild (I did it by hand: identical), none for text hygiene (I2, M2), and none that a new heading gets a designer row (I3). `test_round2_phase_b.py::test_move_a_designer_row_to_a_new_heading_and_rename_its_master_row` still tests the `master_name` path, which no corrections line uses any more.

### Code review (E)

- Replay: `replay_fixwave` reproduces the fix wave cell for cell, and the sort model (spaces, then punctuation, symbols, digits, letters, case last) holds for all blocks of the live master. Corrections (`set`, `move_row`, `merge`), `designer_used`, the drop list and the "Designer dates" sentence each run on the real inputs, and `build` has `problems == []`. Nothing found beyond I3 and M5.
- `round2_kind` (`round2.py:296`) uses the first "designer used: yes|no" in the basis. "no evidence" and "not documented" fall to export, as intended.
- Tests: 266 pass. They would catch a wrong sort block range, a lost "designer used: no" code removal, a wrong merge keep, and a missing Designer dates sentence. They would not catch I1, I2, I3 or the C1 source text, because those are input data or text.
- Deferred minors (54 items in code-report section 2): not audited one by one. The full suite passes and both replays (out/applied and out/fixwave) still reproduce, so none of them changed earlier output.

## Cannot verify

- The live state: revisions (master 225, 01=24, 02=24, 03=20, 08=20) and that the replayed pages and master equal the live sheets. I used the repo's replay and the brief's numbers; there is no network.
- The real Sheets sort result for Pods 3:108. It follows from the collation model, which matches the 41 live blocks the repo tested.
- The master Glossary row numbers (C70, C110, D8, D148, D176, D196). They come from the repo's `master_rows` order; I could not read the live Glossary.
- That "Rivista Aeronautica 4/97" or the Forecast International `ARC_ID=370` URL are real, or that the URL is the 1996 report. The URL is reused from the master row's old sources (bc_proposals.tsv).
- Any URL or quotation in the r2 result lines (no network). I checked that each line's text is copied into the sheet unchanged, not that it is true.
- Whether the engine treats `copyCells` as weight 1 (it was used in the fix wave, and it is sent the same way here).
