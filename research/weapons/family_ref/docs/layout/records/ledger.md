# SDD ledger — plan: /home/claude/family_ref/docs/superpowers/plans/2026-12-14-reference-layout.md
Spec: docs/superpowers/specs/2026-12-14-reference-layout-design.md (owner's card answers, Dec 14). Branch: layout (from main 148a946; plan commit 2ecdedd).

## Pre-flight scan
| Pair / task | Produces vs consumes | Finding |
| --- | --- | --- |
| T1 -> T2 | Rendered, render_page (T1) used by rendered_diff_edits/grid (T2) | consistent |
| T1 -> T3 | render_page(V1/V2, link), render_glossary(order, family_link), guidance_order | consistent; link = full URL incl. #sheet-<glossary_sheet_id> (links.py builds the same) |
| T2 -> T3 | simulate_rendered + grid used by T3 tests | CONFLICT: T3's migration edits use insertRows side "above" beside row 1, setSheetSettings, formatCells (bold+fill) and fitColumns; T2's simulator spec lists only writeCells/insertRows/deleteRows/copyCells |
| T3 -> T4 | live_after_round5 (T3, in round5.py) -> live_after_layout (T4) | consistent |
| T1 self | tests vs code | ok (some test bodies are described by comment; implementer writes them with the exact lists named) |
| T2 self | tests vs code | ok after ruling R1 |
| T3 self | per-page groups + Glossary group; bases listed | ok; V2 Glossary always longer than V1 |
| T4 self | outputs via rendered diffs; master side reuses round2 functions | ok |
| T5 | controller task | n/a until final review |

Ruling R1: simulate_rendered (T2) must also handle insertRows side "above" (new row inherits the format of the row it is beside), setSheetSettings and fitColumns (no grid effect), and formatCells with font bold + fillColor D9D9D9 (rows in its ranges become format "heading") — T3's tests need them — cost if wrong: T3 adds them itself (small).

## Tasks
Task 1: dispatched (agent a86d3a3de8ed7e0c4, sonnet), BASE 2ecdedd
Task 1: implementer DONE ae6a29c (14 new tests; full suite 383 passed; added optional guidance_order(..., wanted=()) arg). Review dispatched (agent a4609c7e73afad305, sonnet), package review-2ecdedd..ae6a29c.diff
Task 1 review: spec ✅, quality Approved, 0 Critical/Important. ⚠️ resolved by controller:
  - formats (bold/D9D9D9 fill, frozen settings, heading copy) are Tasks 2/3 by plan design — not a Task 1 gap;
  - V1 Glossary parity with links.glossary_link_edits: confirmed by reading links.py:30-32 vs layout.py render_glossary V1 (same cells; `or None` == _blank) when family_link = url + fragment — no gap.
Deferred minors (final fix wave): (m1) tests/test_layout.py tautology `r.cells[1] == r.cells[1]` -> assert plain names; (m2) top_rows>=2 proxy / free-string glossary field; (m3) guidance_order `wanted` arg unused by plan — Ruling: remove in final wave unless Task 3/4 calls it — cost if wrong: trivial; (m4) private links._escape import; (m5) "No guidance listed" label collision (negligible).
Task 1: complete (commits 2ecdedd..ae6a29c, review clean)
Task 2: BASE ae6a29c. Dispatch notes: R1 simulator extras; cells may hold dicts (link markdown) -> unhashable for SequenceMatcher, compare via JSON key; re-anchor runs below data rows the way fixwave.page_diff_edits does (fixwave.py:100-165, read-only); property tests for pages AND Glossaries incl. new first block / new first group / new first family in group 1.
Task 2: dispatched (agent a60fd55307a93c0bf, sonnet), BASE ae6a29c
Task 2: implementer DONE_WITH_CONCERNS 2b108cc (15 tests; full suite 398 passed). Concerns handled:
  - (c1) re-anchor may overwrite/anchor on a gap row — Ruling: accepted; gap rows carry data format (inserted below data rows) and dispatch ruling 2 allowed gap<->data overwrites — cost if wrong: a gap row's format differs live; read-back would show it.
  - (c2) heading-only block -> ValueError — checked live data (build_round5): 368 pages, 0 heading-only blocks, 0 pages not starting with a heading — Ruling: keep the loud ValueError — cost if wrong: a later round stops with an error naming the sheet (no silent scramble).
  - (c3) formatCells shape — Ruling: Task 3 emits {"kind":"formatCells","sheet":S,"ranges":[...],"format":{"font":{"bold":true},"fillColor":"#D9D9D9"}} (API shape per earlier sessions; plan line 246); simulator accepts it — cost if wrong: Task 5's first update is rejected atomically, fix shape and resend.
  - (c4) diff self-checks against grid(new) and raises — defensive, accepted.
Task 2: review dispatched (agent a25eb1cfc8349db49, sonnet), package review-ae6a29c..2b108cc.diff
Task 2 review: spec ✅ (all 4 rulings), quality Approved, 0 Critical/Important; simulate_rendered semantics match fixwave.simulate for shared kinds (reviewer read both). ⚠️ resolved: copyCells heading-format into inserted rows = same as rounds 2–5 (read-back verified) -> Task 5 read-back confirms; formatCells shape per c3 ruling -> Task 5's first update validates; c2 ValueError -> carry to Task 4 dispatch.
Deferred minors (final fix wave): (m6) page property test's `except ValueError` guard too loose (skips ~7.5% synthetic cases with heading-only blocks) -> tighten to the failing spot; (m7) generator lacks page designer-change op / per-op counters; (m8) sheetdiff toTopLeft hard-codes column A -> validate c1==0; (m9) IndexError vs ValueError past last row; (m10) CHUNK import coupling; (m11) link/header test pins only ValueError.
Task 2: complete (commits ae6a29c..2b108cc, review clean)
Task 3: BASE 2b108cc. Rulings for dispatch:
  - R2: Glossary group also gets setSheetSettings {lastFrozenRow: 1, lastFrozenColumn: "A"} — Global Constraints require the Glossary frozen at row 1/col A but Task 3's step list omits it — cost if wrong: one harmless extra edit.
  - R3: edit shapes: formatCells {"kind","sheet","ranges":[...],"format":{"font":{"bold":true},"fillColor":"#D9D9D9"}}; fitColumns {"kind","sheet","columns":"A:B"} (plan text) — Task 5's first update validates; rejection is per-update.
  - R4: call guidance_order(master, tab) two-arg (unknowns handled by render_glossary; `wanted` slated for removal m3).
  - R5: output files mirror the existing round output format so the existing send procedure applies unchanged.
Task 3: dispatched (agent aa57473e987299150, sonnet), BASE 2b108cc
Task 3: implementer DONE_WITH_CONCERNS 8145a9e (out/layout force-added; 10 files, 75 updates, 1402 edits; full suite 407 passed). Concerns are observations (no live placeholder families -> plain-text path synthetic-tested; SUMMARY counts include header; rebuild test uses shared fixture) -> proceed to review.
Task 3: review dispatched (agent a7d28876e20ef9708, sonnet), custom package review-2b108cc..8145a9e.diff (JSON outputs excluded except 10.base5 pretty-printed)
Task 3 review: spec ✅ (brief + rulings R2–R6), quality Approved, 0 Critical/Important; output format = earlier rounds (multi-update files existed in rounds 3/4); all 368 pages simulate V1->V2 in tests.
  ⚠️ resolved: (a) multi-update files must be sent in order, base = revision returned by the previous update -> goes into SEND-LAYOUT.md (Task 5); (b) live == V1 rendering: round-5 sends were read back; the API's base-revision check rejects any update if a workbook changed since -> Task 5 sender also reads revisions first.
  Controller check (m13 risk): all Glossary Family links in out/layout equal links.glossary_link_edits' proven links for all 10 workbooks (42/72/64/19/23/6/52/82/3/5), and every page link = url#sheet-<glossary_sheet_id> (same form as links.py:18 master links) — ALL OK.
Deferred minors (final fix wave): (m12) migrate_layout.build() unlinks out.glob("*") -> limit to *.json + SUMMARY.md; (m13) tests re-implement family_link closure -> call production fn + parity test vs glossary_link_edits + assert no page edit for "Ghost"; (m14) unused imports cells/PAGE_COLUMNS; (m15) assert V2 Glossary length >= V1; (m16) `--out` last arg IndexError.
Task 3: complete (commits 2b108cc..8145a9e, review clean)
Task 4: BASE 8145a9e.
Task 4 rulings: R7 live_after_layout returns a LiveState subclass in outputs_v2 (layout=V2), round3.py untouched; R8 old Glossary order from live.live, new from master_after; R9 heading sources A3:K3 / A2:E2; R10 diff ValueError or sim mismatch -> problems line (tab + sheet), sheet gets no edits (round2 convention: nothing written if problems); R11 report row numbers via page_row_number V2; R12 master side reuses round2 functions.
Task 4: dispatched (agent a556ed21f9b18a471, sonnet), BASE 8145a9e
Task 4: implementer DONE_WITH_CONCERNS(minor) 1ea7a6c (8 tests; full suite 415 passed; out/layout unchanged). Concerns are observations. Review dispatched (agent a2a6d221e0d4bfe04, sonnet), package review-8145a9e..1ea7a6c.diff
Task 4 review: spec ✅ (brief + R7–R12 + helper reuse), quality Approved, 0 Critical/Important; Outputs build matches round 2. ⚠️ resolved: controller ran tests/test_migrate_layout.py at 1ea7a6c -> 9 passed (incl. golden rebuild of out/layout), tree clean.
Deferred minors (final fix wave): (m17) outputs_v2 render_page ValueError raised outside the guarded try -> wrap so problems line names tab/sheet; (m18) v2_row_number is a pure alias, glossary_row_numbers unused in module -> call page_row_number directly or comment as next-round interface; (m19) dense sanity assertion test_outputs_v2.py:251 -> comment.
Task 4: complete (commits 8145a9e..1ea7a6c, review clean)
Ruling: final whole-branch review on opus (session tier) rather than fable — user asked for economical token use and no request named the costlier model — cost if wrong: a subtle issue slips past review; mitigated by simulator-backed tests over all 368 pages and Task 5 read-backs.
Final review: dispatched (agent ac39d1c86cb9fce86, opus), package review-final-148a946..1ea7a6c.diff (148a946..1ea7a6c)
Task 5 prep (controller): draft /home/claude/review/SEND-LAYOUT.md; generator /home/claude/review/make_layout_expected.py -> expected-readback.json (sample page per workbook with first gap in rows 5–7; biggest pages 01 AIM-9 gap row 34, 02 AGM-65 row 6, 07 SSQ-53 row 7). Regenerate after the fix wave; copy both into docs/layout/ at send time.
Ruling: three sender agents (01–02, 03–05, 06–10) instead of the plan's two — 01–05 alone is ~148K chars of JSON to copy exactly (02 alone 52K) — cost if wrong: one extra agent spin-up.
R6 (Task 3 dispatch, ledgered late): live_after_round5 mirrors live_after_round4, adds code only, round-5 goldens stay green.
Final review (opus): With fixes; 0 Critical. Independent replay of all 10 out/layout files (two appliers) = V2 grids, 0 problems; bases match; revisions +1 per applyEdits; insertRows "above", setSheetSettings, formatCells, fitColumns and writes past a sheet's end have NEVER been sent before.
  I1 Bombs Glossary starts with "Satellite/inertial (GNSS + INS)" before "Unguided / none" (first-appearance rule; LS-6 rows sort first inside master block "0 = None").
  Ruling: group order = master block (MasterRow.heading rows start blocks; heading rows' labels skipped) where a value first appears; inside a block, most rows first, then A–Z — implements the owner's "Sea Power order" (0 = None first) faithfully; controller check with the live master: only 03 Bombs changes (Unguided / none first), 01,02,04–10 unchanged — cost if wrong: Bombs group order differs from the owner's wish; one Glossary rewrite later.
  I2 nothing stops a later round from sending V1 row positions to V2 sheets (round3.main -> round2_outputs). Ruling: guard in round2_outputs raising when getattr(model.fw, "layout", None) is V2 (rounds 2–5 have no attribute -> byte-identical); round-6 follow-ups recorded in the plan (F1 V2 outputs wrapper with check_books/check_hidden_rows/check_own_codes + base naming; F2 V2 row numbers in summaries/reports/chunks: round2_summary.py:49–55,105, round3.py:959,986,1074, round2.py:1010, research.py:234; F3 gap-row content guard before any later send / model spec rows; F4 gap-pair drift M1) — cost if wrong: round 6 needs this setup first (loud failure, not silent).
  I3 send procedure — Ruling: controller rewrites SEND-LAYOUT.md: canary 09 first + full read-back; expected base for update k = base + k - 1; after an error/timeout read the revision, never resend blindly; final revisions 01 43, 02 49, 03 34, 04 11, 05 18, 06 5, 07 24, 08 35, 09 7, 10 6; full Glossary read-back vs V2 rendering; contingency for past-end write rejection — cost if wrong: slower send.
  M1 gap rows can drift between variants in later rounds (sheetdiff matches identical blank gap rows arbitrarily; re-anchoring may overwrite a gap row) — owner-visible caveat: tell Brikan the gap rows are placeholders until famref models spec rows (F3).
  M2 move _workbooks/_fragments/page_link/family_linker to links.py (fix wave). M3 SUMMARY wording on bases + final revisions (fix wave).
  Deferred-minor triage: fix m1, m3, m6, m8, m9+m17, m12, m13, m14, m15; drop m2, m4, m5, m7, m10, m11, m16, m18 (part of F1/F2), m19.
Fix wave: BASE 1ea7a6c.
Fix wave: dispatched (agent ae4051f84c23c6590, sonnet) with the complete list: I1 block rule, I2 V1 guard, M2 links.py helpers, M3 SUMMARY wording + final revs, m1, m6, m8, m9+m17, m12, m13 (+parity test), m14, m15, plan follow-ups F1–F4.
Task 5 prep: SEND-LAYOUT.md rewritten per I3 (/home/claude/review); generator extended (glossary_last_rows, expected_final_revision, 09 full pages + Glossary). Ruling: four sender runs — canary 09 alone (controller reviews), then 01+02, 03+04+05+06, 07+08+10 — supersedes the earlier three-sender ruling — cost if wrong: one extra agent spin-up.
fix wave: complete list done 945276f+f0fa2a1 (429 passed; out/layout: only 03 + SUMMARY changed). Re-review dispatched (agent a48fca4fccb618ea2, sonnet)
Re-review of fix wave: all 13 findings ADDRESSED, no new Critical/Important. Residual minors parked (no second wave): (p1) ghost-family "no page edit" assertion is trivially true (glossary_groups emits only Glossary edits); (p2) tests/test_layout.py starts with a blank line; (p3) I2 guard test not watched failing first. Ruling: park p1–p3 — cosmetic/test-strength only; the I2 guard is a one-line check exercised by its test — cost if wrong: none on live data.
Final review: complete (fix wave 1ea7a6c..f0fa2a1).
Task 5 (send): starting. expected-readback.json regenerated on f0fa2a1 (03 Glossary now starts "Unguided / none").
Task 5: canary sender for 09 dispatched (agent a3e81b1ee821c9ae0, sonnet); SEND docs committed fbcf9ae; full suite on f0fa2a1 running -> /tmp/fullsuite_f0fa2a1.log
Task 5 canary (09): update 1 REJECTED atomically ("shape"/formatNotReadable at edits[10].format.fillColor: a bare "#D9D9D9" string; the API wants a color object, hex lowercase). 09 still rev 6, unchanged. The worker restarted mid-turn; the full-suite run on f0fa2a1 was cut off (log incomplete).
Controller reads (09, rev 6): page "Chaff (Generic)" A1:K2 bold, A2:K2 fill {"kind":"rgb","hex":"#d9d9d9"} (V1 heading row), H2:H3 Confidence dropdown (so gap rows inserted below data rows inherit the dropdown in H); Glossary A1:E1 bold, widths A224 B160 C224 D480 E240.
Ruling: R13 formatCells fill = {"kind":"rgb","hex":"#d9d9d9"} — the exact fill the live page heading rows already use, so Glossary group rows match the page headings — cost if wrong: group-row shade differs from the plan's intent (none: same color).
Ruling: leave the inherited Confidence dropdown in gap rows (gap rows = data format by design; stripping it would break the diff engine's gap==data format equivalence in later rounds) — tell Brikan — cost if wrong: a dropdown control shows in column H of blank rows.
Send-fix: BASE fbcf9ae.
Send-fix: dispatched (agent a71ca8d4a60bedbeb, sonnet), BASE fbcf9ae
Send-fix: implementer DONE 5211a34 (430 passed; equality check across 10 files). Controller removed 61 force-added __pycache__ files + the .superpowers report from the commit (amend) -> ef9fac8; controller equality check re-run.
Send-fix: scoped re-review dispatched (agent abe4ea055bc1b9ae3, haiku), package review-sendfix-fbcf9ae..ef9fac8.diff
Send-fix re-review: ADDRESSED, no new breakage (out-of-scope: simulator now rejects hex without '#', a narrowing no emitter uses). Send-fix complete (fbcf9ae..ef9fac8). Canary resend of 09 next.
Task 5: canary resend dispatched (agent a099a90849de6d133, sonnet) at head ef9fac8
Task 5 canary 09: SENT rev 6 -> 7 (1 update; 4 setSheetSettings reported changedNothing: inserting above a frozen row already extended the freeze to row 2; final frozen state correct). Full read-back matches expected (link markdown comes back with unescaped parentheses; IOC as 1991.0 — cosmetic). Glossary col A plain text; row 2 bold + #d9d9d9; row 3 plain; fitColumns set A141 B192. Pages: rows 1–3 bold, fill on heading only, data rows plain, H dropdown on model rows. Controller re-read 09 Glossary A1:E6 at rev 7: V2 layout confirmed. Recorded 09=7 (commit f48d26e).
Task 5: sender for 01+02 next.
Task 5: sender 01+02 dispatched (agent aaaa8fa3f07ab3ba6, sonnet)
Task 5: 01 -> 43, 02 -> 49 SENT and verified by sender (db28012); sender noted changedNothing on several edits — controller checks every page's filled length via readSheets.
Controller check 01 (rev 43): all 43 sheets' filledRange end rows equal the V2 rendering lengths; frozen 2/A on pages, 1/A on Glossary. Added per-sheet length check (docs/layout/check_lengths.py + expected-lengths.json) to SEND-LAYOUT.md step 3.7; next sender also checks 02 read-only.
Task 5: sender 03–06 (+ read-only 02 length check) dispatched (agent ad6d346f55841b7fb, sonnet)
Task 5: 02 length check OK (rev 49); 03 -> 34, 04 -> 11, 05 -> 18, 06 -> 5 SENT and verified incl. per-sheet lengths (7328872). Next: 07, 08, 10.
Task 5: sender 07+08+10 dispatched (agent adb77680e5878c051, sonnet)
Controller check 03 Glossary formats (rev 34): rows 2,49,51,55,68 bold + #d9d9d9 exactly (= formatCells ranges), header bold, data plain; A/B widths fitted.
Task 5: 07 -> 24, 08 -> 35, 10 -> 6 SENT and verified incl. per-sheet lengths (2060698). ALL 10 SENT: 01 43, 02 49, 03 34, 04 11, 05 18, 06 5, 07 24, 08 35, 09 7, 10 6 (= expected). Every read-back matched docs/layout/expected-readback.json; every sheet length matched; no errors, no resends. Master untouched (236).
Full suite at 29baaf7: 430 passed (10:54).
Task 5: complete. Merge layout -> main per plan Task 5 step 3 (approved plan).
