# Round 4 review (branch round4, HEAD 21cffc5)

Verdicts: Spec compliance: Changes requested (1 Important: a first test is dropped on KD-63B). Quality: Approved with comments.

Counts: Critical 0, Important 1, Minor 4.

## Verified (PASS)
- Rebuild from r4_01..r4_08 + applied_lines.tsv is byte-identical to out/round4 (all 11 files); git status clean.
- Independent simulator (fix-wave pages, then out/round2, out/round3, out/round4 at each file's stated base, updates in order) equals the model in all eight changed workbooks (01, 02, 03, 04, 05, 07, 08, 09): 0 differing pages. Master after writes equals the model cell for cell (654 data rows, same row positions).
- Limits (edits / weight / cells): master u1 64/64/160, u2 5/5/5, u3 4 sorts/20 (total 73 edits, weight 89); glossary_master.base234 5/5/5 (234 = 231 + 3 master updates; its five cells match the workbook Glossary changes, rows C72/C162/D162/D23/D331 checked against the master Glossary order); 01 17/29/92; 02 u1 31/64/181, u2 9/15/37; 03 9/9/28; 04 2/2/11; 05 3/6/17; 07 8/17/41; 08 2/2/2; 09 4/7/13. Bases 26/27/23/7/11/12/23/5, master 231. Nothing over 64 weight or 5,000 cells.
- Master sorts: rows 26:46 and 51:89 of Air-to-surface missiles are exactly the data rows between the guidance headings (25/47 and 50/90). After the sorts both blocks are in casefolded (B, C) order with no tied keys; rows outside the blocks do not move. JSM and JSM LAND (to Norway) move to rows 31-32; Kormoran rows to 63-64.
- Designer moves: Kormoran 1/2 to Germany and JSM/JSM LAND to Norway land on pages, master column B, Glossary designer; USA is off both JSM rows and off G (usn_jsm NOR, usn_jsm_land NOR) and off the workbook Glossary (JPN, NOR); Kormoran 1 keeps ITA (own row 1982/1984 High, kept sources), G "DEU, ITA", Kormoran 2 "DEU".
- Rulings spot-checked cell for cell: 1-9, 10 (SSQ-2B 1951/1956, SSQ-41A 1971/1973, SSQ-48 1965/1967, SSQ-926 2021/2021, kept FOCs sourced), 15 (R-37, AIM-424, ATASK test-dated, no code), 16, 17 (A.244/S 1982/1984, no code, G unchanged), 18 (RR-144 heading, Glossary Designations renamed, master name stays Chaff), 19-25 (AIM-9P-4 keeps USA page and G; AIM-9S loses USA page and G; Kh-31M RUS 2015/2017 Low Kh-31AD, Algeria moved to "Kh-31 (variant not stated)"), 26-30. Basis phrases required by the rulings are present. Pages stay heading, designer row, operators A-Z (no new ordering breaks).
- No master column C or Native change; the only master first-test changes are ruling-driven (ATASK 1997 to 1998, YJ-1 1977 to 1983, Kormoran 1 1970 to 1969). No master first test cleared.
- Designer-used consistency: every changed designer row with "designer used: yes" has the code and every "no" has none; AIM-9P-4 ("designer use not established") keeps its code. AKF-98, AKF-98A, LD-8A, YJ-98 (announcement only, no text) carry no code.
- Glossary/G: after the edits the page-code vs master-G mismatch set (84 pre-existing cases) is unchanged: nothing new introduced or fixed by accident.
- Pytest: 346 passed (550 s), run read-only with -p no:cacheprovider.
- Text scan: 865 strings in out/round4 JSON checked for British spellings, workflow words ("round N", "operators line", "PHASE", "ruling", "controller", "chunk", "reviewer", "TODO"), and notes to a person. No British spellings in written text (hits were URLs and the name "Defence24"). No workflow words except those listed under Minor.

## Important
### I1. KD-63B loses its first test (2013) in the merge (workbook 02)
Base: the CHN operator row under KD-63B had IOC 2013 and first test 2013 (Medium); the designer row had none. Ruling 9 / r4_02 gives KD-63B 2013/2015 Low with no first test, and merge_pairs deletes the operator row, so the page now shows IOC 2013, FOC 2015, first test blank. The project rule is that no first test is cleared (round-3 ruling 27 keeps the existing one). merge_pairs copies sources and local designation but not the first test. The master (plaaf_kd-63b) already has no first test, so the page and master now agree, but a datum was lost. The 2013 may be an in-service date mislabeled as a test; needs a ruling either way. Page cell: workbook 02, sheet KD-63, designer row column G. No other merge loses a first test (checked every heading in all eight workbooks).

## Minor
- M1. AIM-9P-4 and AIM-9S source cells replace the earlier public URLs (SIPRI register link, secretprojects, the [conflict] CMU document, f-16.net) with "SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv)" plus the researched sources. A local file name is not a public source; several A.244/S, Derby and Kh-31M cells use the same label.
- M2. Master notes "Moved to Norway/Germany 2026-12-14 ... (owner, Dec 2026)" put "owner" and a date in a live note (same pattern as round 3's KB 44 note). The basis "FOC 2021 kept from the sonobuoy research sheet (Sonobuoys tab, row 53)" (SSQ-2B/41A/48/926) points at an internal sheet.
- M3. Aspide Mk. 1A ITA basis no longer states "designer used: yes" (the code stays on the row, consistent).
- M4. Pre-existing, not new: "Brikan's rule" is in four live cells (02 AGM-65E, 05 A.244/S and Mk 46 M5, 07 AN/SSQ-47); the A.244/S one is rewritten this round. The 08 LAU-3/A note says "earlier research notes". Both repeat live text.

## Cannot verify
Live state; how Sheets collates the two block sorts beyond the casefold order checked; network-dependent sources and the research claims themselves; the test suite's content beyond its pass result (I did not review tests/test_round4*.py line by line); the five accepted duplicate pairs (AIM-26B SWE, AIM-4C SWE, AGM-158A AUS, Penguin Mod 7 ESP, BRU-61/A SWE x3) and the two different-store pairs I left as the plan says.
