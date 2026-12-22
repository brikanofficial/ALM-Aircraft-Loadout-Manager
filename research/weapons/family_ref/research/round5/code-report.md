# Round 5 code report

Status: done, including the rulings on the build's concerns.

`python3 -m famref.round5 build` covers:
- cleanup rulings 1–4;
- rulings 5–9 (r5_01, r5_02);
- rulings 10–12 (the build's concerns);
- out/round5;
- with `--reports`, the reports.

Everything is tested and committed on branch round5. Nothing was sent.

## Base

`famref.round5.live_after_round4`:
1. rebuilds the round-4 model from round 4's inputs, on the live state after round 3 (itself checked against out/round3);
2. checks that the model's edit files equal out/round4 as sent (commit 21cffc5), file for file;
3. replays the sent master edits, including round 4's two block sorts. Master row numbers are therefore the live ones; for example, usn_jsm is row 31.

A build with no results and no corrections makes no edits (tested).

Base revisions: master 235; workbooks 01=27, 02=29, 03=24, 04=8, 05=12, 06=4, 07=13, 08=24, 09=6, 10=5.

| File | Updates | Edits |
| --- | ---: | ---: |
| master.base235.json | 1 | 9 |
| 01.base27.json | 1 | 9 |
| 02.base29.json | 1 | 8 |
| 03.base24.json | 1 | 1 |
| 05.base12.json | 1 | 5 |
| 08.base24.json | 1 | 4 |

There is no master Glossary file, because no Glossary cell changes. Workbooks 04, 06, 07, 09 and 10 do not change.

- **Results:** 11 applied, 0 rejected, 3 dropped.
- **Corrections:** 29 applied, 0 rejected.
- **Page rows against their live master rows:** 0 mismatches.
- **Reports:**
  - early_ioc.tsv: empty.
  - own_use_candidates.tsv: 1 line (Derby).
  - research/queue_next.tsv: 7 lines.
    - The 3 notes from ruling 8.
    - The 2 round-4 notes that round 5 did not research: the DTIC report and the hprak name.
    - Derby's own-use question.
    - Type 500-3's column D candidate 航炸500-3, from round 3's line, which designer lines do not write.
  - research/round4/queue_next.tsv keeps round 4's queue as built, as research/round3/queue_next.tsv does for round 3. The round-4 report test reads it, because research/queue_next.tsv now holds round 5's queue.

## Machinery added in round 5

All of it was tested first and applies from round 5 on. The golden rebuilds of rounds 2–4 are unchanged.

- **merge:**
  - Rows that are identical in every cell count as one; the first stays (BRU-61/A).
  - A merged-away row whose code and sources stay on the kept row gets no hidden-sheet exemption: its hidden row still lands.
- **Designer lines that name a store** fill that store's own designer row, under a heading with several designer rows. Round 3 filled the first designer row again (ruling 12).
- **An FOC taken from the contents** ("later of the carrier and its contents") does not count as the row's own sourced FOC, so the kept-FOC rule leaves it out (ruling 12).
- **The master check (ruling 12):** every page row backed by a master row is compared with the live master's IOC, FOC and first test after the round's edits. A row is backed when it is the row a master row is, in that row's country.
  - SUMMARY.md lists any mismatch.
  - The build prints the count.
  - On the state after round 4 it found four rows: Type 500-3 (03, row 6), MER (United States) rows 4 and 5 (08) and TER (United States) row 4 (08). There were no others. All four are fixed, and the check is now clean.

## Rulings

**1 – SIPRI duplicate pairs** (AIM-26B SWE, AIM-4C SWE, AGM-158A AUS, Penguin Mk 2 Mod 7 ESP)
- For each pair, delete_row removes the SIPRI-only row. Then add_source puts its line on the researched row. This order is needed because the selector needs the SIPRI line in one row only.
- Dates and G do not change.
- The change is page only. The researched rows hold the old country's research for master rows that were moved to the designer country, so their master rows keep the designer's data.
- The duplicate check now finds no pairs in workbooks 01–09.

**2 – BRU-61/A:** merged with `keep=2016`.
- The three SWE rows are one hidden-sheet row (Pods and racks row 121). It was placed once for each master row it is linked to: usn_gbu-39_quad, usn_bru-61a_storm and usn_gbu-53_quad.
- SWE in those rows' G comes from that hidden-row record, so all three keep "SWE, USA".
- The kept row carries the hidden row's exact code and sources, so the hidden-row check still finds it for all three links, with no exemption.
- Tested.

**3 – US TER Snakeye row (08, row 4):** an applied designer line for usn_ter_mk82_snakeye_3.
- It takes USA, 1967/1969, Low, with row 3's basis and sources plus the VX-5 note.
- FOC 1966 is dropped.

**4 and 10 – Nigeria's A.244/S row:** 1982/1984, High, with the ruled basis.
- Its source quotes line 11986 of the local CSV: `Nigeria,Italy,1980,?,18,,A244,anti-submarine torpedo,18,?,1982; 1983; 1984,New,A244S version for Lynx ASW helicopters and probably for 1 MEKO-360 (Aradu) frigate,0.25,4.5,4.5`.
- G is "ARG, CHN, NGA".
- Ruling 10 deletes the NGA row under "A.244 (variant not stated)". That row had no store, so no G changes. The Glossary keeps NGA through the A.244/S row.

**5 – AIM-9P-4:** split_own (pending).
- r5_01's USA line fills the own row: 1994/1996, Low, with the ruled basis.
- The designer row keeps 1986/1988, Low, with no code and the ruled basis.
- G keeps USA.

**6 and 11 – Derby:** ISR 2002/2004, Medium.
- The basis's "designer used: yes (IAF from 2002)" becomes "designer use not established". The ruled IAF sentence is appended.
- The sources are r5_01's, then the old ones.
- r5_01's line is dropped, because its "designer used: not confirmed" would have taken ISR off.

**7 – A.244 and A.244/S M1:** the ruled addition goes on each basis, with svppbellum and airwar.ru in the sources.

**8 – queue:** as above.

**9 – column D:** the five names are written, and YJ-98's AKF98A is dropped.

**12 – round 3's lines applied again** with the store targeting. Each row keeps its store-specific note in its sources.
- **Type 500-3** (03, row 6): 1993/1995, Low, CHN. The note is "Sea Power/PLA store; same bomb as W0242".
- **MER (United States)** (08, rows 4 and 5): 1965/1967, Low, USA, first test 1959 kept. The notes are "later of the carrier and its contents (usn_mk-82)" and "(usn_mk-82_snakeye)".
- The stale FOCs 1992, 1957 and 1966 are gone. The page rows now match their master rows.

## Notes

- The MER rows keep first test 1959 under round 3's first-test rule. Its source, the Skyhawk Association journal PDF, is not among round 3's line sources; the master rows have lacked it since round 3.
- Before round 3, the TER Snakeye row's old basis also had "later of the carrier and its contents (usn_mk-82_snakeye)". Ruling 3 kept only the VX-5 note. If the MER treatment should apply there too, one add_source adds it.
- Concern 4 of the first round-5 report (the TER note in the master's Date sources) is accepted.
