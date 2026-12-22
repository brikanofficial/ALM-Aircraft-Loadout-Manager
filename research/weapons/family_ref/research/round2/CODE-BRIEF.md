# Round 2 — code brief (owner: Brikan; decisions by question cards, Dec 14 02:13–)

Branch `round2` in /home/claude/family_ref (from main af5c57f). Live state = everything sent so far: out/applied/* (Task 9 batches) then out/fixwave/* (fix wave). Master list is at revision 225 (out/applied/LAST_MASTER_REV); workbook revisions after the fix wave: 01=24, 02=24, 03=20, 05=11, 08=20, others unchanged since Task 9 (04=7, 06=4, 07=12, 09=5, 10=5). Read docs/ledger-2026-12-14.md and docs/fixwave-summary.md for history.

## Phase A (now)
1. Replay: extend famref.replay so the model equals the live state AFTER the fix wave (test: replaying reproduces out/fixwave/*.json cell for cell, as it already does for out/applied).
2. Every deferred minor in docs/ledger-2026-12-14.md ("minor (deferred)" lines) and in docs/fixwave-summary.md: fix each, test-first where it is behavior; list each with its outcome in your report (fixed / already resolved / not applicable, with one line why).
3. Owner decisions to build (live edits produced as files, NOT sent):
   a. AS.11 and AS.12 → France. Master rows (stores gre_as11, gre_as12, Air-to-surface missiles): B → France; N/O/P, date sources/basis ← France's first-delivery values from the France rows on their pages (they came from the hidden sheet's French copies: AS.11 1956, AS.12 1960; use the page values and sources); notes: append " Moved to France 2026-12-14 (designer: Nord Aviation); Greece's dates are on its operator row." Pages: France becomes the designer row (first under the heading), Greece an operator row with Greece's own dates (the master's previous values). Re-sort the touched master guidance block (C then B). Glossary/G: union rules as now (designer code only if its forces used it — France did).
   b. CLDP → France. Master row am_cldp (Pods and racks): B → France; dates ← the hidden-sheet French copy fr_tv-ct_cldp (France, 1993, its sources); notes appended as in (a) naming Thomson-CSF. Page: France designer row (from fr_tv-ct_cldp); Italy stays as an operator row only if Italy's current values are sourced; remove fr_tv-ct_cldp from data/hidden_no_page.tsv. Re-sort the block.
   c. AIM-9L/I designer → Germany (data/designation_designers.tsv), like AIM-9JULI. Its designer row becomes Germany (pending until round-2 research).
   d. Held R-37 lines: the RUS 2014 and DZA findings belong to the R-37M heading (master row R-37M): prepare them as result lines under R-37M (the re-check research may confirm/refute; keep them separate in data so the controller can include or drop them).
4. Correction machinery for round-2 results: besides `designer_dates` and `operators`, support explicit corrections in a TSV (research/round2/corrections.tsv, header: action, workbook, sheet, heading, operator_code, field, value, source, note) with actions:
   - `set` (set one field — ioc/foc/first_test/confidence/date_basis/sources/local_designation — of an existing page row identified by heading + operator_code; if that row is master-backed, the master row's matching cell changes too),
   - `move_row` (move an operator row to another heading on the same sheet; value = target heading; create the heading if absent, with heading format copied like the fix wave does),
   - `merge` (two rows with the same heading + operator_code: keep the one named in value "keep=<ioc year>", delete the other),
   - `designer_dates` behavior unchanged (designer row = first delivery to anyone; designer gets a G/Glossary code only if result says "designer used: yes").
   Glossaries keep the page-union rule. Tests for each action.
5. CLI: `python3 -m famref.round2 build <results files…>` writes out/round2/master.json, out/round2/glossary_master.json, out/round2/<NN>.json, out/round2/SUMMARY.md (per change: sheet/rows/cells; counts), from the replayed live model + phase-A decisions + results + corrections.tsv. With no results it must still produce the phase-A edits (a–c).
Run it now with no results and commit the phase-A output. Do NOT send anything live.

## Phase B (later, controller will resume you)
The controller will add research/round2/results/*.tsv and corrections.tsv, then ask you to rebuild.

Rules: tests first; full suite before each commit; `git -c user.name=Claude -c user.email=claude@local commit`; never add .superpowers/; no spreadsheet/artifact tools; no subagents.
Report: research/round2/code-report.md. Reply with status, commits, test summary, out/round2 update counts, concerns (under 15 lines).
