# limits research progress (agent alm2-limits, 2026-12-02)

State: COMPLETE for the 429 sheets in build/stations (re-checked at end: still 429). limits.csv has 518 rows: 428 sheet files + 90 scan-only aircraft that had no sheet yet (note column says so).

How to resume / regenerate: `cd research/_work && python3 -I build.py x` rewrites ../limits.csv from
- _work/v1.tsv (variants read on opened official pages),
- _work/variants2.py and _work/extras.py (one entry per real type/variant: figure, url, confidence, note),
- the file-to-variant rules in _work/build.py (regex list `m(...)`).
`_names.tsv` = file stem, display name (from language files), layer, unit type, has-sheet flag.

Open items: see REPORT.md (types without source; medium/low figures that should be spot-checked).
