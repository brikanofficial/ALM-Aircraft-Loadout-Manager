# TASK 3.4.4: audit and fix station blocking on ALL airframes (mirror-aware grouping)

3.4.3 is INSTALLED (2026-12-04, backup _mod_backups/ALM2_3.4.1_before_3.4.3_20261204). Build 3.4.4 on top. Do NOT install.
User decision: "double check all airframe blocking, don't worry about breaking saved loadouts" -> station ids/grouping may change.

## 1. Mirror-aware grouping
- Row/side-slot grouping (3.4 rule: same lateral spot within 0.25 m / 0.12 m, or within 0.70 m of a bigger clashing main) must give
  mirrored results on the left and right when the aircraft is (near) symmetric. Use the mirror pair positions together
  (e.g. group on the average |x| of a mirror pair, or nearest-station with a mirror-consistency pass), so a small modelling
  offset (F/A-18E: L2 x -1.985 vs R2 +1.905) no longer puts a store in a different row on one side.
- Truly asymmetric layouts (single-side pods, offset centrelines, aircraft built asymmetric) keep their own geometry: report them.

## 2. Blocking audit, every sheet (base game + mods, all 433)
- Symmetry: for every mirror pair, the clear/block relations must mirror. List every asymmetry before/after, with the cause
  (geometry really differs / grouping artefact / data error) and what you changed.
- Correctness: stores whose shapes really overlap must block each other in BOTH directions; stores that don't overlap must not
  block. Report one-way blocks, and blocks with no overlap behind them.
- Stock loadouts are the baseline: no stock loadout may become blocked or invalid. Report any that would.
- Stacked bays (3.4.2), rocket pods, side slots: re-check after the grouping change.

## 3. Deliver
- Regenerate the sheets (next revision number), plugin 3.4.4 only if the plugin must change (otherwise say so).
- Tests for mirror-aware grouping and symmetric blocking; all existing tests pass.
- Report: counts (asymmetries found/fixed/kept, one-way blocks fixed, stock loadouts affected = 0), airframes whose station ids
  changed, notable cases (F/A-18E L4/R4 included), sha256, how to install. Do NOT install.
