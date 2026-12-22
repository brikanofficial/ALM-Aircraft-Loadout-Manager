# Round 5 review (branch round5, HEAD 41c0bf2)

Verdicts: Spec compliance: Approved. Quality: Approved with comments.

Counts: Critical 0, Important 0, Minor 3.

## Verified (PASS)
- Rebuild from r5_01, r5_02 + applied_lines.tsv is byte-identical to out/round5 (all 7 files); the build prints "page rows against their live master rows: 0 mismatches". git status clean.
- Independent simulator (fix-wave pages, out/round2, out/round3, out/round4, then out/round5 at each stated base) equals the model: 0 differing pages in 01, 02, 03, 05, 08. The master after the nine writes equals the model cell for cell (654 data rows, same row positions; no sort needed, none sent).
- Limits (edits / weight / cells): master 9/9/12; 01 9/18/25; 02 8/14/6; 03 1/1/10; 05 5/11/15; 08 4/11/30. One update each. Bases: master 235, 01=27, 02=29, 03=24, 05=12, 08=24. No master Glossary file, correctly: no workbook Glossary cell changes (G on every touched master row is unchanged except mm_a244s_air gaining NGA, which the Glossary union already holds through the A.244/S NGA row).
- Ruling 1: all four SIPRI-only rows (AIM-26B SWE, AIM-4C SWE, AGM-158A AUS, Penguin Mk 2 Mod 7 ESP) are deleted; each researched row keeps its dates and takes the SIPRI source line (add_source, page only); master G for swe_rb27, swe_rb28, raaf_agm-158a, spa_agm-119b is unchanged and the page still carries those codes.
- Ruling 2: the three identical BRU-61/A SWE rows are one row (2016/2018 Medium, both Gripen stores, the hidden-sheet link "Pods and racks row 121" and its Saab sources kept). The three USA rows and the master G of usn_gbu-39_quad, usn_bru-61a_storm, usn_gbu-53_quad ("SWE, USA") are untouched.
- Ruling 3 and 12: TER Snakeye row is USA 1967/1969 Low with the A-4E basis and sources, FOC 1966 dropped, the VX-5 note kept in the sources. MER (United States) rows 4 and 5 are 1965/1967 Low, first test 1959 kept, each with its own store note; Type 500-3 (pla_type-3-500) is CHN 1993/1995 Low with its "Sea Power/PLA store; same bomb as W0242" note moved to the sources. Stale FOCs 1992, 1957, 1966 are gone. Master IOC/FOC/first test for usn_mer_mk82_6, usn_mer_mk82_snakeye_6, usn_ter_mk82_snakeye_3, pla_type-3-500 already matched; only their source/basis cells are rewritten.
- Rulings 4 and 10: A.244/S has the NGA row 1982/1984 High (A-Z order ARG, CHN, NGA kept), basis and local-CSV record as ruled; the NGA row under "A.244 (variant not stated)" is deleted; G of mm_a244s_air "ARG, CHN, NGA".
- Ruling 5: AIM-9P-4 designer row 1986/1988 Low with no code and the ruled basis; USA own row 1994/1996 Low with the Kopp basis; master usaf_aim-9p-4 keeps G and dates (basis text only). Ruling 6 and 11: Derby stays ISR 2002/2004 Medium; "designer used: yes (IAF from 2002)" is now "designer use not established", the IAF-not-confirmed sentence is appended, r5_01's sources come first with the old ones kept. Ruling 7: both A.244 bases get the conflicting-sources sentence and the two sources. Ruling 9: column D on BRM-90A, KD-63C, CJ-20 (base value replaced), YJ-1, R-37; YJ-98 left blank.
- New master-mismatch check (famref/round3.py master_mismatches): reads page rows backed by a master row in the row's country and compares IOC/FOC/first test. I re-derived the same comparison independently (designer rows and coded rows by store and country): the only remaining differences are own-use rows by design (AIM-9P-3, AIM-9P-4, Meteor GBR) and pending/announcement rows; none of the four fixed rows still differs. Own rows have no from_row, so they are excluded, which is correct.
- No master column C, Native or country change; no master first test changed or cleared; no page first test lost (checked every heading in all five workbooks); column D never lost a value (CJ-20's text is replaced by ruling 9).
- Designer-used consistency: every new designer row has the matching code state (R-37, BRM-90A, YJ-1 "no" and no code; CJ-20, KD-63C, Type 500-3, MER, TER "yes" with code; Derby "not established" keeps ISR; AIM-9P-4 designer row has no code and no designer-used text, consistent with the split).
- Pytest: 369 passed (582 s), read-only, -p no:cacheprovider.
- Text scan: all 177 strings in out/round5 checked for British spellings, workflow words (round N, operators line, PHASE, ruling, controller, chunk, owner, reviewer, research sheet, batch, plan, ...) and notes to a person. Only hits: "defence" inside the minister.defence.gov.au URL. Clean.

## Minor
- M1. Sources cells carry non-public references: "SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv), record: Nigeria,Italy,1980,?,18,..." (A.244/S NGA) and the "(local file ...)" label on AIM-9P-4, Derby and others. The record text is as ruled 4, but a local file name cannot be opened by a reader.
- M2. MER and TER sources now end with an internal-looking line "later of the carrier and its contents (usn_mk-82)" / "(usn_mk-82_snakeye)" (a store id, from the older note convention); TER's source list also repeats the same URLs in http and https (man.fas.org, skyhawk.org).
- M3. MER's first test 1959 is kept without its source (Skyhawk Association PDF) now that the source list was replaced; noted in the code report, no ruling asked.

## Cannot verify
Live state; the research claims and the network sources themselves; the live row numbers the deleteRows edits assume were checked only against my simulated grid (row addresses match the model's replay of round 4).
