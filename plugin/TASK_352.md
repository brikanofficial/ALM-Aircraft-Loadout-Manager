# TASK_352 - racks: one station per pylon, store + count, automatic pylon / adapter / TER / MER

Starts after TASK_350 (sheets) and TASK_351 (hover preview) are integrated; builds on both. User decision
(2026-12-05): "one store type per rack, there should not be separate stations for individual rack weapon points.
Just a way to manage the number of a selected store of bombs when taking one or more bombs on a rack, rack
automatically switch between direct to pylon, TER, and MER as needed on compatible airframes. Single bomb mounts to
pylon or on an external or standoff adaptor that sits between the bomb and pylon to make room for rail launchers,
like on the F-4 planes."

## Model
- One sheet station per pylon. Game stations that are positions of a rack on that pylon (AV-8B+ Inner / Outer Ter
  18-29 and the like) become members of the pylon station, never squares of their own. Rail launchers on the
  pylon's shoulders (AIM-9 on LAU-7) stay their own side-slot stations.
- A bomb-type option is store + count. One store type per rack (no mixing stores or versions on one rack).
- Count -> carriage, per pylon, chosen automatically:
  1 = direct on the pylon's own rack, or on the standoff adapter when the pylon's rail stations are loaded (or the
      store would clash with them flush) and the model has an adapter position / part, or on a TER when the
      pylon cannot release a single bomb directly (see rules);
  2-3 = TER (2 = the two shoulders), 4-6 = MER, only where the airframe has that rack on that pylon (game rack
  groups, per-position rack stations, stock loadouts, or the existing in-memory racks of plugin 3.1).
- The racks / adapters shown follow the carriage (parts rules; per-side split from TASK_350 where a part spans
  both wings). Geometry / contacts checks run per carriage (a TER of 3 vs the shoulder rails, adapter vs rails).
- Stock loadouts are reproduced exactly (a stock preset that hangs a single bomb on a TER stays on a TER).

## Single-store rule per pylon (direct / adapter / TER)
Default from stock data: direct if any stock loadout of that aircraft hangs a single bomb directly on the pylon
station; otherwise 1 = one bomb on the rack the stock loadouts use there. Research overrides (sources in the
user's message 2026-12-05 and the lead's check):
- USAF F-4 (MAU-12 inboard pylon with built-in ejector rack): single bomb direct (Mk 84, GBU-10 ...). TER mounts
  without an adapter. Special Weapons Adapter (bolted into the MAU-12) carries a single store or a TER lower, clear
  of the AIM-9 rails; 3rd TFW example: left CBU-87 on the SWA (rails fitted), right one direct. Use the model's
  adapter part / position (e.g. MAU-12_Adapter on iriaf_f-4e) when the pylon's AIM-9 stations are loaded or the
  store clashes with them flush; not with the LAU-88 (user, earlier).
- USN / USMC F-4 (LAU-17/A inboard pylon + bomb adapter, no ejector of its own): free-fall bombs always on a TER
  (one bomb = TER with one); single missiles / pods on the adapter as the game defines them. MER not on inboard
  pylons.
- AV-8B family: pylon parent rack carries single stores (BRU-36A/A), ITER / DITER (BRU-42 / BRU-70) for 2-3.
List every pylon whose rule comes from research, not stock, in the report.

## UI
- Close-up: the loaded store of a rack-capable station shows a count stepper (- N +) with the carriage label
  ("pylon", "adapter", "TER", "MER"); version buttons load count 1 (or keep the current count when re-picking
  the same store family on a rack). The TASK_351 hover hatch also previews the stepper's + / - (e.g. + that turns
  a single bomb into a TER that clears the shoulder Sidewinders).
- Mirror copies store and count.
- Saved loadouts of the old per-position stations may break (user accepted).

## Output
Sheets regenerated (format change documented in FORMAT.md, revision bump if needed), plugin built and tested
(own output folder), REPORT_352.md: inventory of rack-capable aircraft, rules applied per pylon (stock / research),
stations merged, presets reproduced, open questions.

## Start state (lead, 2026-12-05)
Plugin 3.4.10 and the TASK_350 sheets are installed (see REPORT_350.md / REPORT_351.md). REPORT_350's rack inventory:
only usmc_av-8b+ and mm_av-8b_plus build TERs from per-position stations; the rest use game rack groups by count
on one station or the plugin's in-memory racks. Defaults the user was told (no objection): count 1 follows stock
where research is silent; adapter only when the pylon's rail stations are loaded or the store clashes flush; two
on a TER = shoulders; MER only where the airframe has one on that pylon. Build into $HOME/alm352/..., do not
install or write plugin/dist; the lead integrates. Generator full build ~9 min: run it in chunks (180 s per call).

## RESUMED 2026-12-05 17:07 (user: "Resume rack rework") - read this first
Current state: plugin 3.4.13 + 456 sheets installed (TASK_353-358 since this spec was written: per-side split,
mirror completion, bay clash checks + bays window, substitutes, pre-emptive cross-out / double-click / Replace box,
fuel V / > buttons, GPU readback, mesh cache self-refresh). The first TASK_352 attempt was stopped by the user; its
work in progress is parked in _mod_dev/ALM2/_wip_352_stopped (alm2/carriage.py, alm2/racks.py, research/carriage.json,
modified generator / plugin files as of 3.4.10). You MAY read it for ideas and research (carriage.json), but the
code has moved on: re-implement on the current code, never copy those files back wholesale.

### Step 0 (do first, then message the lead): bomb bay review decisions + rescan
The user reviewed _mod_dev/ALM2/review/bays (decisions.json) and chose LIFT for all six open groups:
plan_j-35 G5 (4 rows), rcaf_cp-140_late C3 (6 rows), wp_su-27km S2 (4 rows), usn_f-35c F3 (1 row), usn_p-8a P1
(2 rows), raaf_p8 P1 (2 rows). Write overrides.json entries (reason "user: lifted in the bomb bay clash review,
2026-12-05") so those rows are written unenforced, mirror sides included; everything else in the review stays as is.
Also run `scan` (Euromod - Main Pack updated 12-05 14:56: newer Meteor on 12 sheets). Rebuild, test, copy the
resulting sheets to $HOME/alm352/step0_stations/ with a short diff list, and SendMessage the lead ("main") before
you start the racks, so the lead can install that while you work.

### UI integration with TASK_355
The count stepper follows the pre-emptive model: a "+" (or "-") that would empty another loaded station is crossed out
up front and names the blocker; single click explains, double-click (or the Replace box) applies. Mirror copies
store and count.
