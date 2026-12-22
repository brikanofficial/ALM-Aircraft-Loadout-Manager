# Round 4 code report

Status: done, with the fix round. `python3 -m famref.round4 build` applies rulings 1–30 to every round-4 results file (r4_01–r4_08). It writes out/round4 and, with `--reports`, the reports. Everything is tested and committed on branch round4. Nothing was sent.

## Base

`famref.round4.live_after_round3` builds the base:

1. It rebuilds the round-3 model from round 3's inputs, on the live state after round 2 (itself checked against out/round2).
2. It checks that the model's edit files equal out/round3 as sent, file for file.
3. It replays the sent master edits.

A build with no results and no corrections makes no edits (tested).

Base revisions: master 231; workbooks 01=26, 02=27, 03=23, 04=7, 05=11, 06=4, 07=12, 08=23, 09=5, 10=5. The master Glossary file goes on 231 + 3 master updates = 234.

| File | Updates | Edits |
| --- | ---: | ---: |
| master.base231.json (includes the block sorts of Air-to-surface missiles rows 26:46 and 51:89) | 3 | 73 |
| glossary_master.base234.json | 1 | 5 |
| 01.base26.json | 1 | 17 |
| 02.base27.json | 2 | 40 |
| 03.base23.json | 1 | 9 |
| 04.base7.json | 1 | 2 |
| 05.base11.json | 1 | 3 |
| 07.base12.json | 1 | 8 |
| 08.base23.json | 1 | 2 |
| 09.base5.json | 1 | 4 |

Workbooks 06 and 10 do not change.

- Results: 49 applied, 0 rejected, 29 dropped (each with its reason in drop.tsv).
- Corrections: 41 applied, 0 rejected.
- Reports:
  - early_ioc.tsv: empty. Ruling 23 cleared the last line.
  - own_use_candidates.tsv: 2 lines (AIM-9P-4, Derby).
  - research/queue_next.tsv: 26 lines (9 ruled notes, 2 own-use questions, 15 column D candidates).

## Machinery added in round 4 (tests first, round 4 only)

The golden rebuilds of rounds 2 and 3 are unchanged.

- **Kept FOC (rulings 10 and 13)**:
  - A designer line whose FOC is blank, or only "FOC = IOC + 2", fills the IOC of a row that had a sourced FOC and no IOC. That FOC stays.
  - The line's FOC clause becomes "FOC <year> kept from the sonobuoy research sheet (Sonobuoys tab, row N)", and the sheet stays in the sources.
  - A blank-FOC line that keeps nothing is rejected.
- **Combined-entry notes**: a designer line keeps the master note the page showed under the sources (A.244/S, Yu-12, LD-8A).
- **"Designer use not established" (ruling 21)** leaves the designer row's code as it stands. AIM-9P-4 keeps USA on the page and in G.
- **move_designer**: the old country's code leaves G where no row under the heading keeps it. This takes USA off both JSM rows; ITA stays on Kormoran 1 through its ITA row.
- **rename_heading (ruling 18)** renames the page heading, the rows under it and the Glossary Designations. The master keeps its name.
- **add_source of a row's own master note (ruling 28)** puts the note back under the page sources on its own line. It is page only; the master's Date sources do not take the note.
- **Reports**:
  - Queue texts name the round.
  - Column D candidates are also found when sources were carried after the line's sources.
  - The summary lists only this round's G code changes.

## Rulings 1–26 (detail in out/round4/SUMMARY.md)

Rewritten lines are in applied_lines.tsv, and the originals are in drop.tsv.

**Air-to-surface missiles (rulings 1–9)**

- AGM-45B: 1973/1975, Low.
- CJ-20: Low; the basis calls the 2012 link an inference.
- GBU-75: 2026, dated by its first test.
- JL-1: 2024/2026, first test 2016, Medium, CHN. The CHN row merged into the designer row with its sources.
- Kormoran 1 and Kormoran 2 move to Germany:
  - Kormoran 1: DEU 1977/1979, first test 1969, local designation "Kormoran 1". The ITA row is 1982/1984, High.
  - Kormoran 2: DEU 1991/1993, first test 1986. The DEU row merged in.
  - G: am_as34 "DEU, ITA", am_as34_2 "DEU".
- YJ-1: 1983, dated by its first flight.
- YJ-98: the AKF-98A identification is called speculative.
- Kh-41: 1992, Low, no code.

**Sonobuoys (rulings 10–13)**

- SSQ-2B: 1951/1956. SSQ-41A: 1971/1973. Their USA rows merged in; CAN stays.
- SSQ-48: 1965/1967. SSQ-926: 2021/2021.
- SSQ-75, SSQ-904 and SSQ-50A are dropped.

**Air-to-air missiles and rockets (rulings 14–16)**

- psrak and hpsrak are dropped.
- R-37 (1988), AIM-424 (2026) and ATASK (1998) are dated by their first tests and carry no code.
- AIM-7E-4: 1975. AIM-92: 1987/1990.
- Derby: ISR 2002/2004, Medium. The ISR row merged in.
- PL-12A: 2016. 90-1 FFAR: 2002, marked as a loose bound.

**Torpedoes and chaff (rulings 17–18)**

- A.244/S: 1982/1984, Medium, no code. G stays "ARG, CHN".
- RR-144: 1991/1993, Low. The page heading is renamed; the master name stays Chaff.

**France, Serbia and the own-use candidates (rulings 19–25)**

- France AIM-9B: 1965/1967, Low.
- Serbia LS-6 (ER): 2026/2028, Low. The ER designer row stays pending.
- AIM-9P-4: 1986/1988, Low, keeping USA.
- AIM-9S: 1993/1995, Medium, with USA off.
- Aspide: ITA 1988/1990; China 1990/1992, Medium.
- JSM and JSM LAND move to Norway: NOR 2025/2027, High; G "NOR".
- Kh-31M: RUS 2015/2017, Low, local designation Kh-31AD. Algeria's row moves to "Kh-31 (variant not stated)".

**Alternate names (ruling 26)**

- Nine column D names are written.
- Aspide 1A is dropped.
- GB-3 and GB-250 each note that they are the same bomb.

## Fix round (rulings 27–30)

- 27: Yu-12 is now 2026/2028, using r4_06's line as researched ("FOC = IOC + 2"). Its 2027 was not sourced.
- 28: LAU-3/A and SPS-141 get back the combined-entry notes their pages lost in round 3. Two add_source lines restore them, with exactly the text the pages had before round 3 (asserted against the live pages after round 2). This is page only: the notes were still intact in the master. The change is the new 08.base23.json.
- 29: China's Aspide row adds "SIPRI Arms Transfers Database: Aspide from Italy, ordered 1986, delivered 1987–1991" to its sources.
- 30: Kormoran 1 uses r4_02's DEU line as researched. Its basis already gives the Feb 1978 timetable, so the second mention is gone.

## Concerns accepted by the coordinator

- Workbook 07 keeps its 29 different-store pairs. The duplicate check covers workbooks 01–09, and only the 5 known older pairs remain.
- Text added beyond the rulings:
  - "; FOC = IOC + 2" on the ruled bases of France AIM-9B, JL-1 and China's Aspide row.
  - "designer used: yes" on JL-1.
  - US spellings in the JSM, SSQ-2B and ATASK bases.
  - Derby's FlightGlobal source.
  - The replaced FOC clause of SSQ-2B.
- Kormoran 1's ITA row has no first test.
- China's Aspide row lost its hidden-sheet note, as in round 3.
- Serbia's LS-6 row takes the local designation LS-6-500 and keeps its old source.
- AIM-9P-4 stays an own-use candidate (a research question; ruling 21 rules out a split for now).
