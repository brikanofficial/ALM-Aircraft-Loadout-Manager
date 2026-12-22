# Round 3 code brief

Read research/round3/PLAN.md first: its rulings 1–7 are binding.

## Goal

`python3 -m famref.round3 build [results...] [--corrections PATH] [--out DIR]` writes out/round3/*.json and SUMMARY.md: the edits that take the live sheets from their state after round 2 to round 3.
- The live state after round 2 is out/round2 as sent (commit 93816c9). Base revisions: master 228; workbooks 01=25, 02=25, 03=21, 08=21; 04=7, 05=11, 06=4, 07=12, 09=5, 10=5.
- Each output file names its base revision.
- With no results and no corrections, the build must produce no edits.

## Inputs

- Result lines: research/round3/results/r3_*.tsv. The controller adds them as they arrive, with drop.tsv and decisions.tsv as in round 2.
- Corrections: research/round3/corrections.tsv.

## Machinery

Reuse round 2's (set, move_row, merge, drop, designer_used, the Designer dates sentence, the written-text checks) and add the following.

1. Ruling 1, designer's-own rows: a correction `split_own <heading> <designer code>`.
   - It moves the designer row's current dates, confidence, basis, sources and code into a new operator row for that code, placed in code order among the operators.
   - It leaves the designer row with no code. A `set` on the designer row then gives it the first-delivery-anywhere dates.
   - Master rows the designer row backs follow the designer row.
   - G and the Glossary keep the code, which now comes from the own row.
   - A round-3 `operators` result line for the designer's own code fills or updates that own row. It never updates the designer row.
   - Test first.
2. Ruling 4, alternate names: a `check` result line with `local_designation` writes page column D (Local designation) on the designer row only. The master Native column is never written.
3. Ruling 6, door guns (2 × M2HB, 4 × M2HB): on their designer rows and the master rows those back, the pending text becomes "guns are out of scope (owner, Dec 2026); no date researched". This covers the master notes' "Designer dates: research pending." sentence too, which becomes "Designer dates: not researched (guns are out of scope)."
4. Reports, written as research/round3/*.tsv:
   - the early-IOC list after round 3;
   - own_use_candidates.tsv: designer rows that carry the designer's code but whose basis says the first delivery went to another country, or that have an earlier-dated operator row. These are candidates for a later split_own.

## Corrections to write now

- AIM-9P-3 (workbook 01, AIM-9): `split_own` USA. The designer row becomes IOC 1977, FOC 1979, with confidence and sources from Sweden's Rb 24J row. Its basis: "first delivery to anyone: Sweden (Rb 24J) 1977, an export model at first; US forces adopted the AIM-9P in 1983 (see the USA row)". The USA own row keeps today's 1983/1985 data.
- Meteor (workbook 01, Meteor): look at what the designer row's 2016 is. Then `split_own` GBR. The designer row becomes IOC 2014, FOC 2020, with Spain's sources and the basis "first delivery to anyone: Spain (Ejército del Aire) 2014; deliveries 2014–2020". The GBR own row keeps today's data until r3_01 gives the RAF's own dates.
- GBU-49 (workbook 03): the designer row already shows 2007 (France). `split_own` USA is needed only if the US code is on the designer row now: then the own row gets "research pending" until r3_01.

## Rules

- Test first. Keep the full suite green, and add a golden test once out/round3 exists.
- Use US English. No internal tags in written text.
- Commit on branch round3. Do not send anything live.
- Append your report to research/round3/code-report.md.
