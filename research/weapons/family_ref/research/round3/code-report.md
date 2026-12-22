# Round 3 code report

Status: done. famref.round3, the machinery the brief asks for, rulings 1–26 and the reports are built, tested and committed on branch round3. Nothing was sent.

## Base

`famref.round3.live_after_round2` rebuilds the round-2 model from round 2's own inputs. It checks that the model's edit files equal out/round2 file for file; out/round2 was sent unchanged, commit 93816c9. It then replays the sent master edits (writes, then the two block sorts) on the master after the fix wave, so master row numbers are the live ones. A build with no results and no corrections makes no edits (tested).

Base revisions: master 228; workbooks 01=25, 02=25, 03=21, 08=21, 04=7, 05=11, 06=4, 07=12, 09=5, 10=5. Each output file names the revision it is sent on (`master.base228.json`). The master Glossary file goes on the revision the master updates end on: 228 + 2 = 230.

## Machinery (all tested first)

- **split_own (ruling 1)**:
  - The designer row's code, and unless `value=pending` its dates, confidence, basis and sources, go to a new own row. The own row is placed in code order among the operators.
  - The designer row keeps its values with no code; the master rows it backs follow it when a `set` moves its dates. G and the Glossary keep the code.
  - With `value=pending` the own row is "own-use dates: research pending". This text is distinct from the designer pending text, so the machinery never mistakes the own row for a pending designer row.
  - split_own and move_designer lines run before the results, so own-use lines find their rows.
- **Own-use result lines**:
  - An operators line for the designer's own code fills or updates the own row, never the designer row. While the designer row still carries the code, the line is refused.
  - On a heading that split_own split, a designer line leaves the designer row without a code.
- **Check lines with a local designation (ruling 4)** write column D of the designer row only. The master's Native column is never written.
- **out_of_scope (ruling 6)**: the basis's "n/a" placeholder (or a pending source, or the master note's "Designer dates: research pending.") becomes the owner's note.
- **move_designer (ruling 25)**: the master row goes to the designer country, with its designer row and the page's Glossary designer, plus a "Moved to …" note. The block is re-sorted only when the order changes; KB 44 and STABO needed no re-sort.
- **delete_row; move_row in round 3**: the row's master Operators (G) link goes with it.
  - The code leaves the G of the master rows the row was linked to (its own master store, the heading's designer master row), unless the heading keeps a row with that code.
  - On a move, it joins the target heading's designer master row, and a Store(s) cell naming the old master row names the new one.
- **Smaller additions**:
  - `designer` and `own` row selectors.
  - drop.tsv takes an optional `ioc` column, for two lines with the same code under one heading.
  - A sources set keeps a master note shown under the sources.
  - Round 2's behavior is unchanged (its golden test passes).
- **Reports**:
  - research/round3/early_ioc.tsv;
  - research/round3/own_use_candidates.tsv: designer rows carrying the designer's code whose basis names another country next to a plain "first delivery", or that have an earlier operator row;
  - research/queue_next.tsv for the next round.

## Answers

- **Meteor's 2016** is not an RAF date. It was Sweden's Gripen C/D service entry, July 2016: the basis said "first service entry anywhere = Sweden Gripen C/D". FOC 2018 was IOC + 2, and first test 2012 came from the eu_meteor row. After the split, the designer row is 2014/2020 (Spain) and keeps first test 2012. r3_01 gave the GBR own row 2018/2019 High.
- **GBU-49 needed a split**: the designer row (2007, the French Navy's first delivery) carried USA. The USA own row was split off as research pending, and r3_01 filled it: 2018/2020 Medium.

## Rulings applied

Every line of r3_01–r3_06 was applied, dropped with a reason, or rewritten in research/round3/applied_lines.tsv. The per-ruling detail is in out/round3/SUMMARY.md.

| Ruling | Done |
| --- | --- |
| 1, 2, 13, 14 | split_own on AIM-9P-3, Meteor, GBU-49. AIM-9P-3 designer row 1977/1979 High with Sweden's sources; the USA own row keeps 1983/1985 with r3_01's finding and two sources. Meteor 2014/2020. Own rows: GBU-49 2018/2020 Medium, Meteor GBR 2018/2019 High. |
| 6 | Door guns: the note replaces "n/a" on both designer rows and master rows 24 and 74. |
| 8 | Canada's AIM-26B row deleted; CAN leaves swe_rb27's G and the AIM-26 Glossary. The designer row takes r3_01's basis and sources (1962/1964 Medium). |
| 9 | France's row moved to AIM-9B: 1966/1968 Low with r3_01's values; FRA leaves usaf_aim-9e's G and joins usn_aim-9b's. AIM-9E designer row 1967/1969 Medium. |
| 10 | AIM-9J designer row 1972/1974 Medium. Iran 1973/1975 Low with r3_01's basis and its three web sources. |
| 11 | Aspide designer row 1988/1990 Medium (designer used: yes); China 1987 Low with r3_01's basis and the ruled ending, plus its four web sources. |
| 12 | AGM-65F designer row 1991/1993 High. Spain's row moved to AGM-65G at 1990 Low with the ruled basis (no ESP row existed there); ESP leaves usn_agm-65f's G and joins usaf_agm-65g's. |
| 15–17 | Plain LAU-68 1969/1971 Low. Kh-31A1's nine rows go to "Kh-31 (variant not stated)" and the Kh-31A1 heading goes. CSK goes to Kh-58 and the Kh-58A heading goes. |
| 18 | Penguin designer row and spa_agm-119b: first test 1990, the basis addition, the FFI source (English page). |
| 19 | Column D: AAM-N-6, ASM-N-10, Kh-31AD, Marte Mk 1. AN/AVQ-23E dropped. |
| 20, 21 | RB 04C, RB 04D, RB 24 dropped and added to undated_skipped.tsv. SPS-141 Low, "in service by 1969 (approximate: end of the 1960s): …". |
| 22–24 | KB 44 held, then applied by 25. LS-6 500kg (ER): first test 2005 with its Sina source and a basis addition; IOC stays blank. BRPS-500 is queued. |
| 25 | KB 44 and STABO moved to Germany. KB 44 1984/1986 Medium, G "DEU". STABO 1987/1989 Medium, plus an ITA row 1989/1991 Low; G "DEU, ITA". |
| 26 and the rest | All other r3_03–r3_06 lines as researched. OFAB-100-120's basis now says 1989 is only the end of the Afghan war. |

Text fixes in rewritten lines (written text is US English, with no notes to the controller):
- "(see final message)" removed (AIM-26B);
- "labelled", "organisation" → "labeled", "organization" (France);
- "modelling" → "modeling" (BRP-250); "defence" → "defense" (LS-6/250);
- Iran's "no USA own-use line needed …" removed;
- KB 44's "row country Italy looks wrong" removed;
- AGM-65F's "US own use later than Spain's first delivery:" removed;
- Aspide's "designer used later than the first delivery to anyone (China 1987)" replaced with ruling 11's reason.

## Command run and its output

```
python3 -m famref.round3 build research/round3/results/r3_01.tsv research/round3/results/r3_02.tsv \
    research/round3/results/r3_03.tsv research/round3/results/r3_04.tsv research/round3/results/r3_05.tsv \
    research/round3/results/r3_06.tsv research/round3/applied_lines.tsv --reports
master.base228.json: 2 updates, 111 edits
glossary_master.base230.json: 1 updates, 10 edits
01.base25.json: 1 updates, 18 edits
02.base25.json: 2 updates, 15 edits
03.base21.json: 1 updates, 36 edits
08.base21.json: 1 updates, 27 edits
results: 62 applied, 0 not applied, 27 dropped or compared; corrections: 57 applied, 0 rejected
research/round3/early_ioc.tsv: 1 lines
research/round3/own_use_candidates.tsv: 6 lines
research/queue_next.tsv: 27 lines
```

Full suite: 310 passed. That includes the round-3 golden test (a rebuild equals out/round3), the written-text test, and all round-2 tests.

## Outputs (out/round3)

| File | Send on | Updates | Edits | Weight | Cells | Rows deleted / inserted |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `master.base228.json` | master 228 | 2 | 111 | 111 | 254 | 0 / 0 (no re-sort) |
| `glossary_master.base230.json` | master 230 | 1 | 10 | 10 | 11 | 0 / 0 |
| `01.base25.json` | 01 rev 25 | 1 | 18 | 33 | 81 | 2 / 3 |
| `02.base25.json` | 02 rev 25 | 2 | 15 | 117 | 145 | 15 / 12 |
| `03.base21.json` | 03 rev 21 | 1 | 36 | 42 | 264 | 0 / 2 |
| `08.base21.json` | 08 rev 21 | 1 | 27 | 27 | 212 | 0 / 0 |

Workbooks 04, 05, 06, 07, 09 and 10 do not change. Totals: 64 master rows and 10 Glossary rows change.

Early-IOC list after round 3, one line: Aspide Mk. 1A, designer ITA 1988 against China 1987. Ruling 11 keeps it.

own_use_candidates.tsv, six lines:
- AIM-9P-4 (Egypt first);
- AIM-9S (Turkey and Israel);
- Aspide Mk. 1A (the earlier CHN row);
- JSM and JSM LAND (Norway first);
- Kh-31M (Algeria first).

## Concerns

1. **Applied lines with no first test clear the old one** (round 2's rule: the designer row and its master rows take the line). 13 master rows lose a first test, with their designer rows:
   - usaf_aim-9j 1968, usn_agm-65f 1989;
   - plaaf_ls-6_250 and plaaf_ls-6_500 2006; pla_type-2 and plaaf_500-ⅱ 1967;
   - am_kb44 and am_stabo 1978; wp_rbk-250 1970;
   - fr_type155_sneb 1954, usn_pod_m260 1980, usn_mer_mk82_6 and usn_mer_mk82_snakeye_6 1959.

   Keeping them blindly would be wrong for RBK-250: its 1970 is later than its new IOC 1960. Say which, if any, should stay.
2. **G follows moved rows** for rulings 9 and 12; it was not spelled out there. FRA moves from usaf_aim-9e's G to usn_aim-9b's, and ESP from usn_agm-65f's G to usaf_agm-65g's. This changes what ALM offers in game. Rows with no master link move alone: Kh-31A1's nine rows, and CSK (wp_as-11 does not gain CSK).
3. **Sources the rulings did not name**:
   - Iran's AIM-9J row and China's Aspide row: r3_01's web sources added, the existing ones kept.
   - France's AIM-9B row: sources replaced with r3_01's line (the old SIPRI label said "AIM-9E").
   - Spain's AGM-65G row: sources kept. Its new basis cites Spanish Hornet sources the cell does not list.
4. **The shared MER designer row went from 1965/1970 to 1965/1967**: both MER lines write it. Master usn_mer_rockey, which it backs, follows.
5. **Door guns had no pending text.** Both bases held an "n/a" placeholder plus round 1's notes; the note replaced "n/a" and the notes stay.
6. **Passed as researched, but they mention the workflow**: LAU-3/A ("round 1 finding"); 1000 lb MC Mk 13, BR-250 and LS-6/500 ("no … operators line").
7. **queue_next.tsv is now round 3's**: 5 notes plus 22 column D candidates from applied designer lines. Round 2's queue is kept as research/round2/queue_next.tsv.
8. **KB 44 keeps its old DEU evidence row (no dates) beside the DEU designer row.**

# Fix round (rulings 27–31)

The controller's rulings on the concerns above, recorded in PLAN.md. The controller numbered 27; 28–31 are numbered here so SUMMARY can group the lines. Tests came first. Nothing was sent.

| Ruling | Done |
| --- | --- |
| 27: first tests | A designer line with a blank first test now leaves the existing first test on the designer row and on the master rows it wrote, unless that test is later than the new IOC. Then it goes, and the rows' basis gets "; earlier first test Y dropped: later than the <IOC> upper bound" ("IOC" when the basis gives no upper bound). 12 rows keep theirs: usaf_aim-9j 1968, usn_agm-65f 1989, plaaf_ls-6_250 and plaaf_ls-6_500 2006, pla_type-2 and plaaf_500-ⅱ 1967, am_kb44 and am_stabo 1978, fr_type155_sneb 1954, usn_pod_m260 1980, usn_mer_mk82_6 and usn_mer_mk82_snakeye_6 1959. RBK-250's 1970 is dropped with the ruled sentence. Own rows are not covered: the Meteor GBR row's copied 2012 still goes. |
| 27: round 2 as sent | Round 2 cleared no first test, so nothing is restored. I checked master N on every row, and every page row by heading, code, country and store, against the state after the fix wave. The blocks a looser match flagged are identical before and after round 2: MER, AIM-9L SWE, AGM-158A AUS, MU90 ITA. |
| 28: sources | France's AIM-9B row keeps "SIPRI Arms Transfers Database: AIM-9E Sidewinder from United States (SIPRI labels it AIM-9E)" after r3_01's sources. Spain's AGM-65G row gets the Spanish Hornet source (aviation-report.com, Ala 15). r3_01's other Spain source (revistanaval.com) is about the Spanish Navy, not Hornets, so it is not added. |
| 29: workflow notes | LAU-3/A: "found in earlier research notes", source "(earlier research notes)". "so no separate <country> row" replaces "so no <code> operators line" on 1000 lb MC Mk 13, BR-250, LS-6/500, and HMP-250. HMP-250 is a fourth such note my first report missed. The text test now also bans "operators line" and "round N"; a wider scan of out/round3 finds no workflow words. |
| 30: KB 44 | `merge … DEU keep=1984`: one DEU row, the designer row, which takes the old evidence row's source (kudos.dfo.no). In round 3 a merge also gives that source to the master rows the kept designer row backs, so am_kb44's Date sources still mirror the page row. |
| 31: own-use candidates | research/queue_next.tsv gets one own_use line each for AIM-9P-4, AIM-9S, Aspide Mk. 1A, JSM, JSM LAND and Kh-31M, with the reasons. None is split. |

## Command run and its output

```
python3 -m famref.round3 build research/round3/results/r3_01.tsv research/round3/results/r3_02.tsv \
    research/round3/results/r3_03.tsv research/round3/results/r3_04.tsv research/round3/results/r3_05.tsv \
    research/round3/results/r3_06.tsv research/round3/applied_lines.tsv --reports
master.base228.json: 2 updates, 109 edits
glossary_master.base230.json: 1 updates, 10 edits
01.base25.json: 1 updates, 18 edits
02.base25.json: 2 updates, 15 edits
03.base21.json: 1 updates, 37 edits
08.base21.json: 1 updates, 27 edits
results: 62 applied, 0 not applied, 32 dropped or compared; corrections: 60 applied, 0 rejected
research/round3/early_ioc.tsv: 1 lines
research/round3/own_use_candidates.tsv: 6 lines
research/queue_next.tsv: 32 lines
```

Full suite: 313 passed, including the round-3 golden test and the widened text test.

## Outputs now (base revisions unchanged: master 228; 01=25, 02=25, 03=21, 08=21)

| File | Updates | Edits | Cells | Rows deleted / inserted | Change |
| --- | ---: | ---: | ---: | --- | --- |
| `master.base228.json` | 2 | 109 | 242 | 0 / 0 | −2 edits: the 12 kept first tests are no longer written |
| `glossary_master.base230.json` | 1 | 10 | 11 | 0 / 0 | none |
| `01.base25.json` | 1 | 18 | 78 | 2 / 3 | cells only |
| `02.base25.json` | 2 | 15 | 144 | 15 / 12 | cells only |
| `03.base21.json` | 1 | 37 | 264 | 1 / 2 | +1: KB 44's evidence row deleted |
| `08.base21.json` | 1 | 27 | 212 | 0 / 0 | cells only |

Counts: 64 master rows and 10 Glossary rows change. 32 lines are dropped (4 more, rewritten for ruling 29). There are 60 corrections (3 more: rulings 28 and 30).

The early-IOC list is unchanged: one line, Aspide Mk. 1A (ITA 1988 against China 1987).

## Concerns

1. **Own rows were left out of ruling 27.** The Meteor GBR own row's first test (2012, copied from the designer row by split_own) still goes when r3_01's GBR line, with none, updates the row. 2012 is the missile's first test, not the RAF's.
2. **Two SIPRI mentions on France's row.** It now cites the SIPRI database record (marked) and r3_01's "SIPRI Arms Transfers register (local file …)".

# Ruling 32 (review finding I1)

An operator row whose code equals the designer row's code, under the same heading, merges into the designer row when two conditions hold. Its stores must be blank or the same as the designer row's, and its IOC blank or no earlier. This is the `merge_pairs` correction, one line per round-3 workbook (01, 02, 03, 08). It runs after all other corrections, so a build with no inputs still makes no edits.
- The designer row keeps its dates, confidence and basis.
- It adds the operator row's sources it lacks, without the hidden-sheet provenance.
- It takes the operator row's local designation if it has none (Type 100-2 and the other Chinese bombs now carry 航炸… in column D).
- The master rows the designer row backs take the merged sources.
- The operator row is deleted; a hidden-sheet row is recorded as merged.
- Codes and G do not change.

| Workbook | Merged | Left (with the reason) |
| --- | ---: | --- |
| 01 | 0 | none |
| 02 | 0 | AGM-114K USA ×2: different stores (usa_agm-114k and uav_agm-114k; the designer row usa_agm-114k_hh) |
| 03 | 12: 1000 lb MC Mk 13, BR-250, BR-500, BRPS-250, M117, M118, SAMP Type 21 and 25, Type 100-2, Type 250-3, Type 500-2, Type 500-3 | GBU-12D USA: different stores (uav_gbu-12d; the designer row usn_gbu-12d) |
| 08 | 14: ALQ-164, ALQ-167, HF-14, HF-20 ×2, KKR recon pod, LAU-3/A, M260, Matra Type 155, RKL-700A, SPS-141, TER ×3 | none |

No pair was left for an earlier IOC. Outside the round-3 workbooks, MU90 FRA (05) and 28 sonobuoy pairs (07, US and Soviet hidden-sheet stores against the ALM stores) all have different stores. They would be left too, and are not touched.

A new test: no heading in the round-3 workbooks has two rows with the same code and the same or blank stores. Five pairs of operator rows that repeat each other are named as exceptions, because ruling 32 covers only pairs with the designer row:
- AIM-26B SWE (01), AIM-4C SWE (01);
- AGM-158A AUS (02), Penguin Mk 2 Mod 7 ESP (02);
- BRU-61/A SWE, three rows (08).

Each is a SIPRI row beside a researched or hidden-sheet row with the same store; they existed before round 3.

## Command run and its output

```
python3 -m famref.round3 build research/round3/results/r3_01.tsv research/round3/results/r3_02.tsv \
    research/round3/results/r3_03.tsv research/round3/results/r3_04.tsv research/round3/results/r3_05.tsv \
    research/round3/results/r3_06.tsv research/round3/applied_lines.tsv --reports
master.base228.json: 2 updates, 109 edits
glossary_master.base230.json: 1 updates, 10 edits
01.base25.json: 1 updates, 18 edits
02.base25.json: 2 updates, 15 edits
03.base21.json: 2 updates, 49 edits
08.base21.json: 2 updates, 41 edits
results: 62 applied, 0 not applied, 32 dropped or compared; corrections: 64 applied, 0 rejected
research/round3/early_ioc.tsv: 1 lines
research/round3/own_use_candidates.tsv: 6 lines
research/queue_next.tsv: 24 lines
```

Full suite: 315 passed.

## Outputs now (base revisions unchanged: master 228; 01=25, 02=25, 03=21, 08=21)

| File | Updates | Edits | Weight | Cells | Rows deleted / inserted |
| --- | ---: | ---: | ---: | ---: | --- |
| `master.base228.json` | 2 | 109 | 109 | 242 | 0 / 0 |
| `glossary_master.base230.json` | 1 | 10 | 10 | 11 | 0 / 0 |
| `01.base25.json` | 1 | 18 | 33 | 78 | 2 / 3 |
| `02.base25.json` | 2 | 15 | 117 | 144 | 15 / 12 |
| `03.base21.json` | 2 | 49 | 94 | 264 | 13 / 2 |
| `08.base21.json` | 2 | 41 | 83 | 212 | 14 / 0 |

Workbooks 03 and 08 now take two updates each (the deletes add weight). The master file's counts are unchanged, but its Date sources writes now carry the merged sources. queue_next.tsv drops from 32 to 24 items: the designer rows took the operator rows' local designations, so 8 column D candidates are gone. The early-IOC list is unchanged (Aspide Mk. 1A).

## Concerns

1. **The five repeated operator rows above need a ruling** if they should merge too: which row stays, the researched one or the SIPRI one?
2. **The master rows the merged designer rows back now list the operator rows' sources** in Date sources (as ruling 30 did for KB 44). Most of those are SIPRI or hidden-sheet sources that support the operator's use, not the designer's dates.
