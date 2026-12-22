# SDD ledger — plan: /home/claude/family_ref/docs/superpowers/plans/2026-12-14-variant-specifications.md
Spec: docs/superpowers/specs/2026-12-14-variant-specifications-design.md (owner-approved 2026-12-14, with the empty Real world row). Branch: specs (from main ebab0f8). Execution: subagent-driven (owner's card).

## Pre-flight scan
| Pair / task | Produces vs consumes | Finding |
| --- | --- | --- |
| T7.1 -> T1 | snapshot archive -> store_files/alm_usage/load_order | ORDER: T7 step 1 (snapshot) runs before T1 (plan says so) |
| T1 -> T3 | store_files (all mods) + load_order (both lists) -> spec_rows applies active list + rule | consistent (patched in plan: load order applied in T3) |
| T2 -> T3 | precedence.json {active_list, rule, evidence} | consistent; null rule -> "(copy unconfirmed)" |
| T3 -> T4 | SpecRow, option_list, block_stores -> render_page_v3(specs callable) | consistent |
| T4 -> T5 | grid_v3 format records {bold, fill, dropdown, wrap} -> sheetsim.simulate records | consistent (same record shape required) |
| T5 -> T7 | MK 46 rewrite path built on a fixture; real live grid read in T7.2 then rebuild --rewrite | consistent |
| T6 -> rounds | guards in round2_outputs / outputs_v2 (refuse V3) | consistent with "guards only" constraint |
| T1..T6 self | tests vs interfaces | ok |
Rulings: none needed beyond the plan text.

## Tasks
T7 step 1 (snapshot): device archive input/specs-snapshot-2026-12-14.tgz in the family_ref mirror (6,667,777 bytes) — usersettings.ini, logs/Player*.log, base/ammunition (479 .ini), mods/<id or local name>/{_info.ini, ammunition/*.ini} for 118 found load-order entries (1,553 .ini; missing: 3438479626, 3654230227, 3815584869, 3830016260, Ground Works), alm/<3853685923 | Aircraft Loadout Manager>/stations (479 each). Staged and extracted to /home/claude/specs-snapshot/.
Facts: local mods live in StreamingAssets/<name> (7 local entries, e.g. "Aircraft Loadout Manager"). usersettings.ini list 1: workshop ALM 3853685923 Mod90 True, local ALM Mod114 False; list 2: local ALM Mod57 True, workshop ALM Mod115 False.
Ruling: snapshot layout differs from the plan's `alm/stations/*.json`: ALM stations are kept per copy (alm/<id>/stations) and Task 1 writes alm_usage.json keyed by copy; Task 3 uses the copy enabled in the active list — both ALM copies exist and the two lists enable different ones — cost if wrong: none (Task 3 chooses).
Task 1: BASE (next commit).
Task 1: dispatched (agent a7ca586398d6d40d3, sonnet), BASE c9ea380.
Task 2 evidence (controller, done while T1 runs; files written after T1 commits):
  - No decompiled game sources found in SeaPowerDecomp+Research (grep for SortModsByDependencies / class FileManager in *.cs: none).
  - logs/Player.log (Dec 12): "STARTING 28/58: Aircraft Loadout Manager 3.8.2 (Aircraft Loadout Manager (Workshop 3853685923))" and "459 station sheets in D:\SteamLibrary\steamapps\workshop\content\1286220\3853685923\stations" -> the Workshop copy ran.
  - usersettings.ini list 1 (121 entries, 112 enabled) enables Workshop ALM; list 2 (116 entries, 106 enabled) enables the local ALM and 3 Workshop items not installed (3438479626, 3654230227, 3815584869); enabled sets and orders differ (Euromod 3629144864 is 7th enabled in list 1 counting from 1).
  - Both ALM copies' stations folders are identical (diff -rq: 0) -> usage counts don't depend on the list.
  - Owner's cards: active list "Not sure" -> use the Workshop-copy list (list 1) and note it in the summary; duplicates "Leave unconfirmed for now (Recommended)".
Ruling: precedence.json = {"active_list": 1, "rule": null} with the evidence above — per the owner's card answers — cost if wrong: rows for mods enabled only in list 2 are missing / list-1-only mods shown; a refresh after he confirms fixes it.
Task 1: implementer DONE_WITH_CONCERNS a008120 (8 tests; full suite 437 passed). configs 3.77 MB, 1,817 store ids, 207 defined in more than one place, 60 mods with ammunition. Concerns:
  (c1) second list is [LoadOrderProfile_Main] (a saved profile) -> active list = [LoadOrder] (index 0) — confirms precedence active_list 1.
  (c2) 320 files carry "#!alias ammunition/<x>.ini" (24 pure stubs; ALM's own alm_ssq-*/alm_hqs-*/alm_rgb-* copies are aliases); 3 base "REQUIRES REMOVAL" stubs (usmc_quad_tow, usn_mer, usn_ter) have no groups.
Ruling (alias, for Task 3): an alias file defines its store as the target store's definition with the file's own gameplay keys layered on top; target resolved in the same source order (active list, top position first, base last), recursively (depth 5; a loop = unresolved); B reads "<source> (alias of <target>)", plus "; target copy unconfirmed" when the target has several candidates and rule is null; a missing target keeps only the file's own keys and B says "(alias target not found)" — aliases are how ALM's own buoy copies work, so rows must show resolved values — cost if wrong: alias rows show target values the game doesn't use; visible in B.
Ruling (empty files): a file with no gameplay groups and no alias gets its row with blank values and B "<source> (no gameplay values)" — cost if wrong: one extra row per stub.
Task 2: complete (data/specs/precedence.json + .md, commit below; active_list 1, rule null).
Task 1: review dispatched (agent a13011b5cbe33fd31, sonnet), custom package review-c9ea380..a008120.diff
Task 1 review: spec ✅, quality Approved, 0 Critical/Important; committed JSON byte-identical to a rebuild; Guidance split regexes verified against all [Guidance] blocks (1,535 non-header comments correctly rejected). ⚠️ resolved: alias + active list -> rulings above (precedence active_list 1 = [LoadOrder]); alm/stations per copy -> ruling.
Deferred minors: (m1) mod without _info.ini/Name= falls back to folder name silently; (m2) malformed ModNDirectory lines skipped silently; (m3) duplicate 115-line fixtures; (m4) no CLI/invalid-UTF-8/CRLF tests; (m5) duplicate keys within a group kept as repeated pairs.
Ruling: duplicate keys within a group -> last value wins, position = first seen (usual INI reading) — Task 3 applies it — cost if wrong: a value differs from what the game reads for a malformed file.
Task 1: complete (commits c9ea380..a008120, review clean)
Task 3: BASE fa62130.
Task 3: dispatched (agent aa623cccf2dc2fe80, sonnet), BASE fa62130
Task 3: implementer DONE_WITH_CONCERNS 6b6bdde (21 tests; full suite 459). Real data: 187 aliases resolved, 43 with "target copy unconfirmed", 1 unresolved; 1,907 rows overall.
  (c1) only usn_mk54_air has 3 enabled copies; mk46 stores single-source ("✓ 67 aircraft") — data truth, accepted.
  (c2) rule names "top_wins"/"bottom_wins" != plan's Task 2 interface ("first_enabled_wins"/"last_enabled_wins") -> resumed implementer to rename (pre-review fix).
  (c3) alias B wording per ruling — accepted.
Controller sizing (round-5 books): options per workbook 01 137, 02 229, 03 95, 04 43, 05 106, 06 66, 07 24, 08 7, 09 6, 10 0; store rows 749; value cells ~74K; name-row cells if written per block ~69K (+ label rows).
Ruling (for Task 5): write each page's Specifications label and option-name rows once, then copyCells them to the page's other blocks (and across sheets of the workbook if the simulator can model it simply) — cuts the send by ~130K cells — cost if wrong: none (same cells; copyCells is a person's copy and paste per the API guide).
Task 3: rename fix 5c84e18 (21 tests pass). Review next.
Task 3: review dispatched (agent a42e271279a24f135, sonnet), package review-fa62130..5c84e18.diff
Task 3 review: spec ✅ (brief + rulings 1–8), quality Approved, 0 Critical/Important. Real-data checks: usn_mk54_air 3 rows "✓ 15 aircraft (copy unconfirmed)" in load order; alm_ssq-53 alias row "Aircraft Loadout Manager (alias of usn_ssq-53)" "✓ 9 aircraft"; usn_mer base stub "(no gameplay values)"; 112 enabled mods + base.
Deferred minors: (m6) alias-chain "target copy unconfirmed" not propagated from deeper targets; (m7) out-of-range active_list silently [] -> should raise; (m8) groups with all-empty dicts skip "(no gameplay values)"; (m9) store ids matched case-sensitively; (m10) test leftover `("'1" if False else 1,)`; (m11) no test for alias in a disabled source / two files from one source.
Task 3: complete (commits fa62130..5c84e18, review clean)
Task 4: BASE 5c84e18. Rulings: format record {"bold","fill","dropdown","wrap"}; link row plain; every rendered row padded to page width max(11, 3+len(options)); page_row_number_v3 of a codeless designer row = its heading's row.
Task 4: dispatched (agent af2e5ecbc9922c98c, sonnet), BASE 5c84e18
Task 4: implementer DONE 3b523b1 (11 tests; full suite 470). Concerns: blank marker rendered as "" -> resumed implementer: blank text cells must be None (API refuses "" over filled cells); added optional Rendered.also (codeless designer indexes) — V1/V2 unchanged.
Task 4: fix f564829 (29 layout tests pass). Review next.
Task 4: review dispatched (agent a3f530e72884ab27e, sonnet), package review-5c84e18..f564829.diff
Task 4 review: spec ✅ (rulings 1–8 + constraints), quality Approved, 0 Critical/Important; real MK 46 render matches the template (109-wide rows, block order, formats).
Deferred minors: (m12) a second designer row in a block would be silently folded into the heading -> raise on a second designer row.
Note for Task 5: grid_v3's dropdown flag is per row; the sender/migration applies it to column H only.
Task 4: complete (commits 5c84e18..f564829, review clean)
Task 5: BASE f564829. Rulings: copyCells for repeated label/name rows (write once per page); explicit formats for every inserted/changed row (bold true/false, fill none, wrap, cellControl none on H) so inheritance can't leave stray formats; link row and top-blank row un-bolded (grid_v3: plain); removal only of the dropdown (heading/operator rows keep their existing one); full-rewrite path sets the page's dropdownId from the live grid file; CLI --base NN=REV overrides; sheetsim models formatCells per row (any range touching a row sets that row's attribute; cellControl only via column H).
Task 5: dispatched (agent ac220ba195991ebe7, sonnet), BASE f564829
Task 5: implementer DONE_WITH_CONCERNS bddf4be (21 tests, all 368 pages simulate; full suite 492). Totals: 521 updates, 6,004 edits, 2.85 MB JSON. Composition: wide writeCells 1.82 MB (210K cells, 157K nulls), narrow writeCells 0.64 MB, formatCells 0.22 MB.
  (c1) BUG (Task 4 code): render_page_v3 drops every codeless row (`if j and p.operator`), not only codeless designer rows -> 8 real rows would be deleted (AGM-154C-1 AUS, Brimstone SWE x2, Mk-43 M3 ESP, Suicide bomb, Radio guidance pod, Chaff x2). Anti-goal violation.
  (c2) insert+delete for codeless designer rows costs 8 weight per block — accepted.
  (c3) --leave/--rewrite/--base workflow for changed workbooks — accepted for Task 7.
Fix round (pre-review, resumed ac220ba195991ebe7): (1) keep non-designer codeless rows as operator rows + tests; (2) no nulls into freshly inserted rows (Real world one cell; store rows trimmed/split at null runs >= 8; label cells single); (3) label/names rows written once per workbook and copied across sheets; sheetsim simulates whole workbooks.
Task 5: fix round 1 -> 297d12f (37 focused tests, full suite 496): 8 rows kept, only 97 codeless designer rows deleted; sparse writes; cross-sheet copyCells + simulate_book. Totals: 563 updates, 8,352 edits, 1.49 MB JSON, 15,214 nulls.
Task 5: review dispatched (agent ad2b7d168ad9b22e9, sonnet), package review-f564829..297d12f.diff (with independent replay of 09+05, no-data-loss and copy-order checks)
Task 5 review: Needs fixes. Independent replay of all 10 workbooks = V3 grids (cells + formats), cross-sheet copy order OK (610 copies), limits OK (max weight 64, max 537 cells).
  Important (I1): blocks with several designer rows — render_page_v3 folds only the first into the heading, but migrate_v3 dropped_rows deletes every codeless designer row -> 9 rows in workbook 08 lose dates/notes/sources (4-bomb rack, Bomb rack, Rocket rails (Sweden) rows 5-6; MER (China) rows 5-6; TER (China) row 5).
  Task 5: minor (deferred): (m13) SUMMARY "moved into the heading" doesn't say which cells go where.
  Minor (m14) conflicts with plan text: moved codeless designer rows lose D (local designation) on 7 rows (R-37 "K-37 / izdelie 610", BRM-90, YJ-1, BBM2, GB-1000, GB-250, GB-3) because the plan's heading has no D.
Ruling (m14, plan-text): the heading row carries the moved designer row's local designation in D, and the page header's D label becomes "Local designation" (same as the Operators table's D); I (stores) is not carried because the store rows show them — keeps the owner's data with the smallest template change — cost if wrong: one header label and 7 heading cells to undo.
Task 5: fix round 1 dispatched (resume ac220ba195991ebe7): I1 + m14 ruling + m13; covering tests tests/test_layout_v3.py, tests/test_migrate_v3.py; rebuild out/v3; full suite once.
Task 5: fix round 1 implementer DONE 6a5b8f7 (39 focused; full suite 498): I1 fixed, D local designation ruling, SUMMARY cell map; totals 563 updates, 8,343 edits, 1.49 MB.
Task 5: fix round 1 re-review dispatched (agent af5f00e0377b9916c, sonnet), package review-fix1-297d12f..6a5b8f7.diff
Task 5: fix round 1/5 (I1 + m14 ruling + m13 addressed, 0 open; commits 297d12f..6a5b8f7). Re-review (af5f00e0377b9916c): independent replay of all 10 workbooks = V3 grids, the 9 I1 rows are operator rows, 0 data loss on all 368 pages, heading D carries the local designation.
Task 5: complete (commits f564829..6a5b8f7, review clean)
Task 6: BASE 6a5b8f7. Rulings:
  R1 parse_v3(sheet, grid, designations): grid is the sheetsim grid (list of (format record, cells), row 1 first; live pages via sheetsim.live_grid) — the brief's dict[int, list] has no formats, and headings are recognized by bold+fill; `sheet` added so errors name the page — cost if wrong: a signature change.
  R2 recognition: blank rows are spacing (neither extra nor unknown); store row = between Real world and the Operators header with A a single token [A-Za-z0-9_.-]+; operator row = after the Operators header with A blank and something in B-K (codeless rows included); other non-blank rows in a block = extra, outside blocks (rows 4+) = unknown; a block missing or repeating its label/names/Real world/Operators header -> ValueError naming the sheet — cost if wrong: a note typed as one token in the store area reads as a store id.
  R3 V3 marker: layout.py gets V3 = Layout("V3", 3, 2, "grouped") (data only); outputs_v3.V3LiveState(LiveState) has layout V3; round2_outputs refuses V3 with its own message; layout_outputs already refuses non-V2 — cost if wrong: one constant.
  R4 last_written: out/applied/v3_state/NN.json = {sheet: {"rows": {"n": [...]}, "formats": {"n": {...}}}} (readCells shape + format records, values as read back, no leading apostrophe), read with live_grid; compared by key (designation + heading/operator code + column), never by row number.
  R5 refresh option list: the block's live option names in their live order, then new keys from `options` appended (each labelled with its group); vanished keys keep their columns (values null). Existing columns never move, so the never-edited Real world row stays under its keys — cost if wrong: groups not contiguous after a change until a full re-layout.
  R6 store rows keyed by (A, B): a hand-added row (B blank) gets B, C and values of the store's first source; other sources not on a row are inserted below the block's last store row (after Real world if none) with explicit plain formats and H cellControl none; a row whose file is gone gets C "not found" and keeps its values; C otherwise untouched.
  R7 writes only where the decoded live value differs; refresh of a freshly rendered page = [].
  R8 round targets come from render_page_v3 (same heading/moved-row rules); operator rows by code; codeless operator rows matched in order (count mismatch -> conflict line); new codes inserted after the block's last operator row with explicit formats and the page's dropdown (keyword `dropdown`; missing when needed -> ValueError); designation with no block -> conflict line; rounds never clear a cell or delete a row; a cell already equal to the target is no edit and no conflict.
  R9 edits ordered so every row number holds when applied (bottom-up); tests check via sheetsim.simulate + parse_v3.
Deferred: (m15) refresh never updates the "Used by ALM" marker when ALM usage changes (spec: C only gets "not found") -> raise with Brikan at the end.
Task 6: dispatched (agent adbe27889e50ce147, sonnet), BASE 6a5b8f7
Task 6: implementer DONE_WITH_CONCERNS af18992 (17 focused tests; full suite 515). Concerns: (c1) refresh takes stores from live store rows only — by design (R6); deferred (m16): a store added to a block's model rows gets no store row from a refresh; (c2) a B "not found" placeholder row is not replaced when files appear -> fix; (c3) vanished keys cleared on matched rows — accepted (R5); (c4) new columns rely on writeCells growth — accepted (seen in the V2 send); (c5) not run on the real 368 pages -> real-page test. TDD gap: parser tests had no RED run -> stub RED evidence.
Task 6: pre-review fix (resumed adbe27889e50ce147): B "not found" rows filled like blank-B rows; all 368 simulated V3 pages parse clean, refresh == [], round_edits with the page's own rows = no edits and no conflicts; RED evidence for the parser tests.
Task 6: pre-review fix 98b0913 (focused 20, full suite 518): placeholder rows filled; store-id pattern [\w.+\-]+ (4 real pages had ids with + or Unicode: Bombs/Type 500, Rockets/130-2 FFAR, 90-1 FFAR, Pods and racks/ALQ-131); all 368 simulated pages parse clean, refresh [] and round no-op; parser RED shown with a stub (9 failed).
Task 6: review dispatched (agent a47d6f327b08cd92b, sonnet), package review-6a5b8f7..98b0913.diff, rulings file task-6-rulings.md
Task 6 review: spec ✅ (brief + rulings R1-R9 + follow-ups), quality Approved, 0 Critical/Important. Scratch checks by the reviewer: moved-rows conflict found by key (one conflict, owner's cell kept); two blocks with several operator and source inserts correct.
  ⚠️ resolved: refresh_edits/round_edits return flat ordered edit lists by interface; packing into updates is the sender's job (pack_updates, order kept) — no refresh/round driver exists in this plan; the migration send packs already. Not a Task 6 gap.
Task 6: minor (deferred): (m17) no test where rows moved between the last write and the live read (round conflicts by key).
Task 6: minor (deferred): (m18) no test with several blocks and several inserts (refresh sources, round operator codes).
Task 6: minor (deferred): (m19) a row marked C "not found" keeps that marker after its file returns (values refresh, C does not) — gap in ruling R6.
Task 6: minor (deferred): (m20) a key that left every file gets null in store-row value cells — per spec (store value cells mirror the files); no change unless Brikan objects.
Task 6: minor (deferred): (m21) test cleanups: dead conditional tests/test_pageparse.py:886; no-op `new[0:0] = []` tests/test_outputs_v3.py:714.
Task 6: minor (deferred): (m22) a future refresh/round driver must pack in order; one insertRows of more than 16 rows would exceed weight 64.
Task 6: complete (commits 6a5b8f7..98b0913, review clean)
Final review: dispatched (agent a6abacf5fe19c4666, opus), package review-final-ebab0f8..98b0913.diff (generated JSON and fixtures excluded from the diff, listed in the stat); asked to triage all deferred minors.
Final review (opus): With fixes. 0 Critical; Important I1 (canary 09 does not test widening/new shapes; formats sent before pages widen), I2 (MK 46 rewrite overwrites owner edits outside Specifications unlisted), I3 (Guidance options split across columns by comment lines), I4 (post-send check cannot catch a wrong value), I5 (--base override not tied to a live check), I6 (rounds/refresh restore deleted or re-coded rows), I7 (store rows matched on full B; marker never refreshed), I8 (refresh erases a one-word note row's text). Minor M1-M11. Triage: c4, c3, M1, M2 before the send; m15, m19, m16, m22, m7, m9, m17, m18 before the first refresh/round; rest may stay deferred.
Ruling: I3 — one column per (INI section, key); a [Guidance] key sits in the group where first seen — serves the owner's "neatly next to each other for easy comparison" — cost if wrong: re-split columns before the send.
Ruling: I1/M4 — plain formats on A-K only (V2 pages have formats only there), bold over used width, headings gray A-K on every page incl. MK 46; V3 packing counts formatted and copied cells against 5,000 (the API counts cells "in blocks"; unclear for formats) — cost if wrong: more updates than needed.
Ruling: M3 — fitColumns only for L..last (option columns); A-K keep the owner's widths (K holds long notes) — cost if wrong: the owner adjusts widths by hand.
Ruling: I2 — list every overwritten MK 46 cell (owner vs specifications kinds) in SUMMARY; the controller asks the owner before the send — cost if wrong: one question card.
Ruling: I5 — --base needs --live (xlsx download or readCells JSON); differing pages left and listed automatically — cost if wrong: none (stricter).
Ruling: I7/m15/m19 — refresh rewrites tool text in B (labels) and C (markers, "not found") on matched rows; owner text left — supersedes R6's "C otherwise untouched" — cost if wrong: narrow back to C "not found" only.
Ruling: I6/I8/M7/M6/M11/m9/m22/m7 fixed as the review proposes (see fixwave-brief.md).
Canary for the send: workbook 06 (widens pages: 69 columns), not 09 — 09 never widens.
Final review fix wave: dispatched (agent a70fb17fb06cc6087, sonnet), FIX_BASE 98b0913, brief fixwave-brief.md, report fixwave-report.md
Owner answers (cards): check method = he downloads each changed workbook as .xlsx into family_ref\input\live (verify_v3 compares every cell, bold and fill); Torpedoes = last in this send, after he approves the MK 46 overwrite list (he avoids editing 05 while its updates go in).
Owner downloaded 01-08 as .xlsx (pre-send state, saved in family_ref\input on his PC); staged to /home/claude/live-downloads/pre/NN.xlsx (not in git). Real format: extra 'Dropdown options' sheet; A1 text + hyperlink; heading fill FFD9D9D9 A-K; dropdown = list validation on H. Sent to the fixer as real-data tests for the A5/A8 loader (unchanged pages must compare equal; list differing pages per workbook; MK 46 owner-cell list). 06 is at revision 5 = V2 (unchanged).
Fix wave: DONE_WITH_CONCERNS d62bbe6 (Part A) + 759c9fa (Part B); full suite 556 (543 after Part A); out/v3 568 updates, 8,777 edits, 1,549,753 chars; option columns 01 137->92, 02 229->153, 05 106->79. Real downloads 01-08: every page equals its V2 rendering except 05 > MK 46; A1 target = page_link. Extra: lines starting // are comments (26 fake keys gone); out/v3/PLAN.json for verify_v3. Concern: alias/target group placement follows the winning definition.
Controller check of MK 46 (owner's hand-built page, 226 "owner" cells by position): content-wise nothing of his research is lost — operator/heading data equal the model; his row-8 Specifications values (47) equal the base game's usn_mk46_air file exactly (the M2 block's store), not M0's usn_mk46_mod0_air (Euromod differs: Power 23/27, MaxLaunchRange 3.9/5, AntiCountermeasuresBonus 0.10/0.15, no Seeker/WarheadReliability). The rewrite moves his values to the M2 block's store row, replaces friendly labels with key names, fixes typos. Ask the owner before --rewrite. --rewrite needs MK 46's dropdown id: one readCells of MK 46 at send time.
Fix wave re-review: dispatched (agent a4be9825415541d9c, sonnet), package review-fixwave-98b0913..759c9fa.diff (generated JSON excluded); asked to rebuild out/v3 in /tmp and compare byte for byte.
Owner answer (card): MK 46 = Rebuild (approves the rewrite and its listed overwrites: friendly labels -> key names, typos fixed, his M0 row values (= usn_mk46_air) shown under M2, M0 filled from usn_mk46_mod0_air).
Fix wave re-review: all findings addressed (I1-I8, M1-M11, m-items), no new Critical/Important. Checks: scratch rebuild of out/v3 = committed byte for byte; max update 4,876 cells (v3_cells), weight <= 64, <= 1000 ranges; build on real downloads leaves only 05 > MK 46.
Final review: minor (deferred): (m23) verify_v3 skips bold/fill silently for a readCells JSON without "formats" — use .xlsx downloads (owner's choice).
Final review: minor (deferred): (m24) refresh adds a "not found" store row for a free-text token in column I.
Final review: minor (deferred): (m25) any "Specifications" text in A-C starts a Specifications span in the MK 46 overwrite listing (labels only).
Final review complete. Next: Task 7 (controller send): live revisions, SEND-V3.md, canary 06, batches, Torpedoes last with --rewrite MK 46, verify by the owner's .xlsx downloads, LAST_V3_REVS + v3_state, mirror, merge.
Task 7: SEND-V3.md + expected-lengths.json committed (5152692); senders report final revisions, the controller records LAST_V3_REVS.tsv. Canary 06 (6 updates, 19K chars) next.
Task 7: canary sender dispatched (agent aa67c7eadf4b39f3f, sonnet): 06 updates 1..6, B=5.
Task 7: canary 06 update 1 REFUSED (nothing applied, revision stays 5): cellOfDropdownHoldsNoOption at H10 (edit 5, the Operators header write). Cause: insertRows copies the neighbour's Confidence dropdown onto inserted rows; the build writes header/label/value text into H before its final pass clears H's cellControl. sheetsim does not model dropdown validation. Dropdown options are exactly High/Medium/Low.
Ruling: fix in the build — clear H cellControl on inserted rows right after each insertRows (and on the whole rewritten page before its writes), keep the final pass; sheetsim refuses a non-option value written or copied into H of a dropdown row; every format shape the build emits is checked against the Sheets guide topics; SEND-V3.md gains a nothingToChange rule — cost if wrong: one more canary attempt.
Task 7: canary fix 62ce117 (suite 562; RED first): H cellControl none right after each insertRows; rewrite clears H control first, sets dropdowns after values; sheetsim refuses non-option text in dropdown H cells; fitColumns moved last in its update (guide). out/v3: 580 updates, 9,773 edits, 1,660,937 chars. SEND-V3.md: running base + nothingToChange rule (committed).
Task 7: canary-fix re-review dispatched (agent a8bfdbf9e437ac3dc, sonnet), package review-canaryfix-5152692..62ce117.diff.
Task 7: canary-fix re-review: addressed, no new breakage; replay of 06 with per-edit dropdown scan = 0 violations; all 580 updates within limits; fits last. Retrying canary 06 from R=5.
Task 7: canary 06 retry dispatched (agent a7b208aff78d06381, sonnet), updates 1..6, R=5.
Task 7: canary 06 SENT: revision 5 -> 11 (6 updates, 0 nothingToChange; some edits reported changedNothing as expected). readSheets: frozen 3/A on all 6 pages, Glossary 1/A, sheet list unchanged, check_lengths OK. BB-1 A1:L12 formats/cells match V3 (header bold; heading row 4 bold+gray A-K with dropdown; label/names bold, names wrap; Real world plain; store row values; Operators header bold no dropdown; operator row 12 with dropdown). LAST_V3_REVS: 06 11 (not committed yet). Next: owner downloads 06 -> verify_v3.
Task 7: 06 verified by the owner's post-send download: verify_v3 6 pages, 0 mismatches (cells, bold, fill). v3_state/06.json written from the download; LAST_V3_REVS 06=11 committed (768f225).
Task 7 send plan (<= ~90K chars per sender; chunks of one workbook sequential; up to 4 workbooks in parallel): [09 1-3 R7, 10 1-5 R6, 04 1-21 R11]; 01: 1-31, 32-60, 61-92, 93-101 (R43 first); 02: 1-27, 28-59, 60-87, 88-114, 115-142 (R49); 03: 1-28, 29-59, 60-79 (R34); 07: 1-36, 37-75, 76-92 (R24); 08: 1-32, 33-65, 66-93 (R35); 05 last after the --rewrite rebuild. Next chunk's R = previous chunk's final running base.
Task 7: dispatched senders: [09,10,04] a571339a25ee3ca4a; 02 c1 (1-27, R49) acc34754883af678b; 03 c1 (1-28, R34) aafebd2910c0c6b4c; 07 c1 (1-36, R24) acad2cfaf91f20c8c.
Task 7: 02 c1 done (1-27): rev 49 -> 76, 0 nothingToChange. Dispatched 02 c2 (28-59, R76).
Task 7: 03 c1 done (1-28): rev 34 -> 62, 0 nothingToChange. Dispatched 03 c2 (29-59, R62).
Task 7: [09,10,04] done: 09 7->10, 10 6->11, 04 11->32; 0 nothingToChange; step 3 checks passed (frozen 3/A, Glossary 1/A, sheet lists unchanged, lengths OK). LAST_V3_REVS updated (uncommitted). Dispatched 01 c1 (1-31, R43).
Task 7: 07 c1 done (1-36): rev 24 -> 60, 0 nothingToChange. Dispatched 07 c2 (37-75, R60).
Task 7: 01 c1 done (1-31): rev 43 -> 74, 0 nothingToChange. Dispatched 01 c2 (32-60, R74).
Task 7: 03 c2 done (29-59): rev 62 -> 93, 0 nothingToChange. Dispatched 03 c3 (60-79, R93, with step 3).
Task 7: 02 c2 done (28-59): rev 76 -> 108, 0 nothingToChange. Dispatched 02 c3 (60-87, R108).
Task 7: 01 c2 STOPPED: update 32 applied (rev 75); update 33 REFUSED tooManyOperations (ops > 64 at editIndex 29, the 8th copyCells; API counts copyCells as several operations). Nothing of 33 landed.
Task 7: 07 c2 done (37-75): rev 60 -> 99, 0 nothingToChange. 07 c3 held until the op-count rule is known.
Ruling: API operation limit (tooManyOperations, 64 per applyEdits) — fitted on all accepted updates + the refusal: copyCells = 1 + rows copied (3 for the label/name copies), formatCells (cellControl) 2, insertRows 1 per edit, writeCells 1; split any unsent update over 60 such ops. Only 01 update 33 (66) is over; split into 2 -> out/v3/01.rest75.json (70 updates, edits identical in order, checked) — cost if wrong: another refusal, nothing lands.
Final review: minor (deferred): (m26) migrate_v3's packer should count API operations (copyCells 1 + rows, formatCells 2) so future builds need no split (docs/v3/split_rest.py does it at send time).
Task 7: 01 rest from rev 75: 01.rest75.json chunks 1-30, 31-61, 62-70. 07 c3 (76-92, R99) and 08 (1-32, R35) cleared to send (<= 60 ops).
Task 7: dispatched 01 rest c1 (01.rest75 1-30, R75) a8c570923fdf1bbb7; 07 c3 (76-92, R99, step 3) a0af8cac0ac0fd45a. 08 waits for a free lane (02 c3 and 03 c3 running).
Task 7: 03 c3 done (60-79): rev 93 -> 113; step 3 passed (frozen 3/A on all pages, Glossary 1/A, sheets unchanged, lengths OK). 03 complete. Dispatched 08 c1 (1-32, R35).
Task 7: 07 c3 done (76-92): rev 99 -> 116; step 3 passed. 07 complete. Preparing 05 (readSheets, MK 46 dropdown id, live JSON, rebuild with --rewrite).
Task 7: 02 c3 done (60-87): rev 108 -> 136. Dispatched 02 c4 (88-114, R136). 05 rebuilt in /tmp/v3-05 from live rev 218 (download = rev 218: identical bytes to the first download, all 24 sheet extents and MK 46's H column match the live read): 05.base218.json 38 updates, 567 edits, 153,887 chars; MK 46 rewritten (dropdown ddn_bqvwh5eyjh.11), 0 pages left; 226 owner cells listed (approved by the owner: Rebuild MK 46).
Task 7: 01 rest c1 done (rest 1-30): rev 75 -> 105 (sender wrote some .0 numbers as integers in update 1 — same values; one client-side malformed call never reached the server). Dispatched 01 rest c2 (31-61, R105).
Task 7: 08 c1 done (1-32): rev 35 -> 67. Dispatched 08 c2 (33-65, R67).
Task 7: 02 c4 done (88-114): rev 136 -> 163. Dispatched 02 c5 (115-142, R163, step 3).
Task 7: 01 rest c2 done (rest 31-61): rev 105 -> 136. Dispatched 01 rest c3 (62-70, R136, step 3).
Task 7: 01 rest c3 done (62-70): rev 136 -> 145; step 3 passed. 01 complete.
Task 7: 08 c2 done (33-65): rev 67 -> 100. Dispatched 08 c3 (66-93, R100, step 3).
Task 7: 02 c5 done (115-142): rev 163 -> 191; step 3 passed. 02 complete. Waiting for 08 c3, then 05 (base 218).
Task 7: 08 c3 done (66-93): rev 100 -> 128; step 3 passed. 08 complete. All 9 non-Torpedoes workbooks sent.
Task 7: dispatched 05 c1 (1-13, R218); c2 will be 14-38.
Task 7: 05 c1 STOPPED at update 1 (nothing landed; rev 218 confirmed): rowsNotARectangle — the sender mis-copied a long run of nulls in the MK 46 rewrite's 82-wide writeCells (40.8 KB update). File is correct; hand transcription of long null runs is the risk.
Ruling: change the MK 46 rewrite so no write carries long null runs: keep rows 1-4 (H4 keeps the dropdown, so the dropdown id survives), deleteRows 5..live height in chunks of <= 16, write rows 2-4 over A-K, write rows 5+ sparsely into the fresh rows, then formats and dropdowns — cost if wrong: one more refused attempt, nothing lands.
Task 7: MK 46 rewrite fix 84b5256 (new agent a2a771a555ea7dfe7; RED first): keep rows 1-4, deleteRows 5.. in chunks of 16, rows 2-4 over A-K, rows 5+ sparse, formats/dropdowns after; api_ops limit 60 for workbooks with a rewrite. Rebuilt Torpedoes: 41 updates, longest null run 7, max 39 ops; other files identical. Send-time files moved to out/v3-send (01.rest75, 05.base218, PLAN, SUMMARY); out/v3 = default build again (test_rebuild_equals_committed_out_v3 passes); expected lengths from out/v3-send/PLAN.json (unchanged).
Task 7: 05 c1 done (1-19): rev 218 -> 236 (update 1 nothingToChange: H2:H3 had no dropdown). Dispatched 05 c2 (20-41, R236, step 3).
Task 7: 05 c2 done (20-41): rev 236 -> 258; step 3 passed. ALL 10 WORKBOOKS SENT. LAST_V3_REVS committed. Next: owner downloads 01-05, 07-10 -> verify_v3 (plan out/v3-send), v3_state, mirror, finish.
Task 7: verify_v3 on the owner's post-send downloads (plan out/v3-send): 01 42/0, 02 72/0, 04 19/0, 05 23/0 (MK 46 included), 07 52/0, 08 82/0, 10 5/0 mismatches; 03 64 pages, 2 mismatches: Type 500 A9/A20 hold U+2161/U+2162 (capital Roman numerals) instead of the store ids' U+2171/U+2172 — a sender transcription error. 09 not downloaded (owner: its check can be dropped; sender checks passed).
Task 7: corrected Bombs > Type 500 A9/A20 to plaaf_500-ⅱ/ⅲ (U+2171/U+2172) — one update at base 113 -> 114, read back OK; 03 re-verified with the corrected cells: 0 mismatches. v3_state written for all 10 (09 from its rendering, the owner dropped its download check). LAST_V3_REVS 03=114. Committed. Remaining: mirror to the device, CHECKPOINT, finish (rulings + deferred minors to the owner, merge option card).
Finish: full suite 567 passed (716 s) on 072b2cb. No git remote: options are merge to main locally or keep the branch.
Owner answer (card): merge into main.
- 2026-12-15: Brikan kept the master list as a read-only archive (never updated again). Buddy store pods: the D-704 is the only one and already had its Pods and racks page. He chose to add only the D-704's [BuddyRefueling] settings (Buddy refueling group, 4 columns, last in 08); other non-standard gameplay sections stay out. Excel files are now the output; the Sheets artifacts are no longer updated.
- 2026-12-15: Pods and racks laid out by type in the Excel file (docs/reference/pods-and-racks-types.md): 13 type pages in Fuel tanks / Pods / Racks; fuel tanks copied from master rev 237 (data/fuel_tanks.json); Brikan approved one page per type and the four extra pod types. Ruling: tank designer = the master's country (not researched) — costs a wrong Designer label on imported tanks (e.g. Hungary's Hunter tanks) until someone researches them.
