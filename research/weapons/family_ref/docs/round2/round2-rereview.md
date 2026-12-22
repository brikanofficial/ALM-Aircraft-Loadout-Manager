# Round 2 re-review (bf28c20 to e21614f)

Review only: nothing changed in the repo, nothing committed or sent, no network. I rebuilt with the command in SUMMARY (including `r2_06_juli.tsv`) into /tmp/rv/out2. All six JSON files and SUMMARY.md are byte-identical to out/round2. The full suite gives 275 passed, and `git status` is clean.

## 1. Verdict per finding

| Finding | Verdict | Evidence |
| --- | --- | --- |
| C1 (Rivista source) | ADDRESSED | AIM-9L/I sources are now `...ARC_ID=370 ; Forecast International 1996`. The basis says "1997 per an Italian forum". No "Rivista" remains in out/round2 (master.json O12 and 01.json B120 checked). |
| I1 (Marte aircraft-only) | ADDRESSED | Rulings 17 and 23 apply. Designer row and QAT row are 2023/2025, first test 2018 on the designer row, and the master N/O/P is 2018/2023/2025 with matching Q/R and G "QAT". The basis excludes the 2022 coastal-defense deliveries. |
| I2 (PHASE-B tags) | ADDRESSED | `grep PHASE-B` over out/round2/*.json gives nothing. A test covers it. |
| I3 (heading with no designer row) | ADDRESSED | Plain LAU-68 is now: row 3 `LAU-68 / USA / United States`, Low, sources "designer dates: research pending"; row 4 AUS 1969/2006. Ruling 18. |
| I4 (Litening rows 28 and 29) | ADDRESSED (ruling 19, kept) | The write is unchanged and the owner accepted it. SUMMARY now names master Pods rows 28 and 29 with their G and O/P. |
| M2 ("defence") | ADDRESSED | No "defence" outside URLs. Ruling 17 and 23's text uses "coastal-defense". |
| M3 (LAU-68D/A confidence) | ADDRESSED | 08 LAU-68 row 6 is Medium; 1985/1987. |
| M5 (silent page-only set) | ADDRESSED | `_set` now refuses a master-backed or designer row whose master rows disagree, and the test covers it. The old-country rows (Greece, Italy) stay page only, which decision 12 needs. |
| M7 (test gaps) | ADDRESSED | Golden rebuild test, written-text test, and a designer-row-after-move test. A `set master_name` line is now rejected. 275 tests pass. |
| M1 (local designations) | NOTED in SUMMARY | The 12 unwritten local designations are listed. |
| M6 (Penguin first test 1990) | NOTED in SUMMARY | The "Left as live" section lists the USA and Spain rows. No edit. |

## 2. Rulings 17 to 23 in out/round2

I applied the six JSON files again with my own row-shifting simulator. The limits and bases are fine.

| Ruling | Landed cell for cell? |
| --- | --- |
| 17 + 23 (Marte ER) | Yes. 02 Marte row 8 (Italy designer, no code, 2023/2025/2018, Medium) and row 9 (QAT, 2023/2025, High). Basis and sources are ruling 23's text. Master it_marte_mk2: 2018/2023/2025, Q/R equal to the designer row's, G "QAT". |
| 18 (pending USA row) | Yes (LAU-68 rows 3 and 4 above). The LAU-68D/A heading, now rows 5 and 6, keeps the US designer row. |
| 19 (Litening) | Yes. Unchanged from the first review. |
| 20 (LAU-68D/A Medium) | Yes. |
| 21, replaced by 22 | The JULI drop line is gone. See item 3 for the cells. |
| 22 (JULI 1996/1998 Low) | Yes. Designer row (Germany, no code) is 1996/1998, Low, with the ruling's basis and the five r2_06 URLs. Master AAM row 11 has N blank, O 1996, P 1998, the same basis and sources, no DEU, and a normal "Designer dates: boe.es; defensa.com; desarrolloydefensa.blogspot.com; forecastinternational.com." sentence. G stays "ESP". |

Limits per applyEdits update (each file is one update; master has two):

| File | Edits | Weight | Cells | Base |
| --- | ---: | ---: | ---: | --- |
| master.json | 30 writes, then 4 sorts | 30, then 20 | 76 | 225 |
| glossary_master.json | 7 | 7 | 8 | master chain |
| 01.json | 8 | 11 | 58 | 24 |
| 02.json | 27 | 42 | 162 | 24 |
| 03.json | 4 | 7 | 15 | 20 |
| 08.json | 20 | 33 | 100 | 20 |

All are under 64 weight and 5,000 cells. Workbooks 04 to 07, 09 and 10 are untouched. The master sorts are still ASM 18:24 and Pods 3:108.

## 3. The AIM-9JULI heading (workbook 01, AIM-9 sheet)

After the edits the heading has these rows (columns A to K; basis and sources abbreviated only where they are long):

- Row 86: heading `AIM-9JULI`.
- Row 87, designer row: operator blank, country Germany, no local name, IOC 1996, FOC 1998, no first test, Low, no store. Basis: "estimate (owner's choice): midpoint between a 1994 defensa.com article that still describes the AIM-9JULI as about to replace AIM-9N missiles and an August 1998 BOE spares contract showing it in service; no delivery record found; defensa.com (2016) dates the CLAEX/BGT conversion ... to the early 1990s, which conflicts with the 1994 article; FOC = IOC + 2; designer used: no". Sources: the BOE, defensa.com (two), desarrolloydefensa and forecastinternational URLs.
- Row 88, Spain, master-backed hidden-sheet row: operator blank, country Spain, local designation `AIM-9JULI`, IOC 1996, FOC 1998, Low, store `spa_aim-9juli`. Basis: "Spanish Air Force (Ejército del Aire): EF-18/F/A-18A (Ala 46), Mirage F1, F-5; " + the same estimate text, ending "...; FOC = IOC + 2; the earlier 'FOC 1992' had no source". Sources: the same five URLs.
- Row 89, Spain, coded row: operator `ESP`, Spain, local `AIM-9JULI`, no IOC, FOC or first test, Medium, store `spa_aim-9juli`. Basis: "Spanish Air Force; CLAEX with BGT upgraded about 800 AIM-9P to JULI in early 1990s; used on Mirage F1, F-5, EF-18; 1994 report says JULI would soon replace stored AIM-9N; exact delivery year not found". Sources: defensa.com (two), larazon.es, greatbustardsflight.blogspot.com.

They do not conflict on dates: row 88 carries 1996/1998 and row 89 states no year; the designer row equals row 88, which fits "first delivery to anyone". They overlap in role: both are Spain, same store, same local designation, so they duplicate each other, but one holds the dates and the other holds the code and a Medium confidence. The uncoded row 88 does not break the page rule (the designer row comes first, then operator rows) or the Glossary rule: the Glossary Operators for AIM-9 are unchanged because ESP comes from row 89 and from other rows, and blank-code rows add nothing to the union. The one weak point is that Spain's dates sit on a row with no code while the coded ESP row has none (Deferred D1).

## New Critical or Important findings

None. Changes in `round2.py`, `round2_summary.py` and `replay.py` are small, tested, and every edit traces to a ruling.

## Deferred (out of scope)

- D1. Spain's JULI dates are on the uncoded row 88, and the coded ESP row 89 has no dates and Medium confidence. Anything that reads dates by operator code will not see Spain's 1996/1998. Moving the code to row 88 or the dates to row 89 needs a `set` for an operator field, which the machinery lacks (concern 2 in the code report).
- D2. Marte ER designer row confidence stays Medium while the QAT row is High (concern 1 of fix round 1b).
- D3. Master it_marte_mk2 has no "Designer dates" sentence, because the row has no note (concern 1 of fix round 1).
- D4. Kh-31A1 and Kh-58A pending rows remain, and queue_next.tsv does not list them.
- D5. The "Forecast International 1996" source name and the `ARC_ID=370` URL still cannot be checked without the network.
