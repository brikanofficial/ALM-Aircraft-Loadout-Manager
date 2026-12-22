# SDD ledger — plan: /home/claude/alm_cleanup/plan.md

Plan = copy of device `ALM2/docs/superpowers/plans/2026-12-13-alm-cleanup.md`; spec = `/home/claude/alm_cleanup/spec.md` (copy of
`ALM2/docs/specs/2026-12-13-alm-cleanup-design.md`). Execution: Subagent-driven (Brikan, 2026-12-13).
Coordination repo `/home/claude/alm_cleanup`, branch `alm-cleanup`; `mirror/` = device source snapshots (`SNAPSHOT.md`).
Base mirror commit (pre-change device source): ff9619c. Device-side resume notes: `_mod_dev/Aircraft Loadout Editor/CHECKPOINT.md`.

## Setup rulings
Ruling: no git worktree — ALM2 on the device has no git and the shell cannot delete there; isolation = `B/orig` + `B/after_task<N>`
copies + mirror commits — cost if wrong: none beyond the plan's own backups.
Ruling: review packages come from the cloud mirror; each task's "commit" is the SNAPSHOT.md procedure — cost if wrong: a reviewer
misses a device file outside the tarred set (alm2, tools, tests, plugin/src|tests|data, PROGRESS.md, review/cleanup_1213 evidence).
Ruling: implementers and reviewers on sonnet (mid tier); final whole-branch review on opus — user asked for economical usage.

## Pre-flight scan
| Tasks | Shared file / interface | Finding | Ruling |
|---|---|---|---|
| T1-T2 | `build.run`, `tools/counts_sample.py` | T2 wraps loops T1 changed; compatible | T2 keeps T1's partial dump inside the frozen block |
| T1-T5 | `write_buildwide` (T1 adds to build.py, T5 moves it) | T5 name test reads B/orig (pre-T1), adds write_buildwide explicitly: consistent | T1 puts write_buildwide just before `run`, so T5's line ranges hold |
| T1-T4 | `counts.solve_aircraft`, `signature`, `base_rack_records` used by counts_sample | stay importable via re-exports | none |
| T2-T4 | `counts.run` (end of file) | T4 line numbers (< 2449) unaffected by T2 | none |
| T2-T3 | `test_charts_366`, `test_rack_counts_359` | sequential; T3's SERIAL list sees T2's edits | none |
| T1/T2/T4/T5-T8 | chunk count n, tags, manifests | spot checks and the after build need T1's n | T1 records n in its report and CHECKPOINT |
| T0-T3 | `B/baseline_tests.txt` | T3 Step 4 "equal to the baseline" vs outcomes T2/T3 fix on purpose | Ruling A |
| T4/T5-T6 | top-level names of counts.py / build.py | T4/T5 tests require every original name; T6 may delete dead ones | Ruling B |
| T0-T7 | `/tmp/almout/game_before` DLLs | plan says rebuild from C's baseline commit if lost | none |
| T3-T4/5/6/8/9 | `tools/run_tests.py` | consumed as specified | none |
| T0 | self | consistent | none |
| T1 | self | tests need a pure chunk-split and a pure cover check, unnamed in Interfaces | implementer names them in build_chunks.py |
| T2 | self | consistent | none |
| T3 | self | Step 4 vs baseline | Ruling A |
| T4 | self | `test_no_module_imports_counts` as worded fails on existing importers (build.py imports counts) | Ruling C |
| T5 | self | same for `test_no_module_imports_build` | Ruling C |
| T6 | self | removal vs T4/T5 name tests | Ruling B |
| T7, T8, T9, T10 | self | consistent | none |
| rubric | all | no assert-nothing tests; moved code and re-exports are not logic duplication | none |

Ruling A: "results equal to the baseline" = each module's Task 0 result, except `test_fix_372b` (ERROR -> OK by Task 3), test_charts_366
methods recorded "not measurable before" (-> OK after Task 2), and modules this plan adds — they are the intended fixes — cost if
wrong: none (any other change still fails the check).
Ruling B: Task 6 may remove a dead top-level name of counts.py / build.py only by also adding it to a `REMOVED_DEAD` set (with its
PROGRESS.md entry) in tests/test_counts_split.py / test_build_split.py; those tests then require every original name except that set —
the spec allows dead-code removal and the name tests must neither block nor silently weaken it — cost if wrong: a wrongly removed
name still fails as an ImportError in the suite or the build compare.
Ruling C: the no-import tests check only the NEW modules (`counts_*.py`, `build_*.py`); existing importers stay as they are — the Global
Constraint says "no new module", and the spec forbids restructuring other modules — cost if wrong: none; a real cycle still fails as
an ImportError.

## Tasks
Task 0: dispatched (BASE eb4a949, implementer sonnet, agent abfc94f5ff1739a37)
Task 0: review ✅ approved (reviewer sonnet). ⚠️ sha1 sync: resolved, the report gives the same sorted-list hash 9534f03e on both sides
for 96 files (= reviewer's device count 50+45+1). ⚠️ before DLLs: present in /tmp/almout/game_before/bin (Core 245248 B, plugin 231424 B).
Deferred minor (T0): report text says 55 modules / 50 run; the file is right (56 modules, 549 tests). Result tokens vary (OK,
OK(earlier-today-run), OK(per-method), FAILED_(...)): later tasks compare on the OK/FAILED prefix.
Baseline facts: Python 56 modules / 549 tests, all OK except test_fix_372b (ERROR, os.remove); test_charts_366 per-method 151 s total
(two methods 79 s and 71 s). C# 456/4 expected; game build 0 warnings, 261116 line "13 missing game member(s), 4 missing patch
target(s); 0 unguarded use(s)". C repo /home/claude/bc/plugin baseline commit c64c57a.
Task 0: complete (commits eb4a949..f74de55, review clean)
Ruling D: counts_sample may use a deadline below 140 s so each device command stays under 170 s (solve_aircraft checks the deadline
only between station-families, so one family can overrun it) — results do not depend on the deadline (exact resume) — cost if wrong:
more commands.
Task 1: dispatched (BASE f74de55, implementer sonnet, agent acfea8de8607db76d)
Task 1: implementer DONE_WITH_CONCERNS (mirror a602f0c). n = 6 chunks x 4 workers (~105-120 s each); manifest before = before2
_all 30342aacc1f77256df8e4e6365592bdd5cd10c36399516b6356e3488c2b466af; solver sample 20 done / 0 skipped; before2 re-run identical.
Concerns: (1) run() writes an 8th build-wide file, added_options.json; (2) old A/build ("pre") differed from "before" in 283 files
(stale), chunked-vs-serial shown on 30 aircraft; (3) added tools/__init__.py and counts_sample options --only/--budget/--common.
Ruling E: build-wide set = all files the full run() writes (8, incl. added_options.json); the plan's list of seven was incomplete and
its own rule says the manifest covers every file build.run writes — cost if wrong: none.
Concern (3) goes to the reviewer as scope; concern (2) is an observation (A/build had not been rebuilt since recent data changes).
Task 1: review ❌ (reviewer sonnet): Important — tools/build_manifest.py omits build/overlays/*.json written by build.run via
overlays.install_copy (alm2/overlays.py ~393), and build/excluded/ (retire moves); manifest blind spot for later byte-identity checks.
Task 1: ⚠️ sample files hold {aircraft, error, stations}, no stats — verified by controller.
Ruling F: fold == serial run shown on 30 aircraft + order-independence test is enough — the refactor proof compares chunked before vs
chunked after (same n, same fold) — cost if wrong: A/build's build-wide files could differ from a serial build until the next real build.
Task 1: minor (deferred): no test of run(partial=...), of fold refusing disagreeing family tables, or of cmd_fold itself.
Task 1: minor (deferred): counts_sample counts an aircraft whose solve raised (error result) as finished and still exits 0.
Task 1: minor (deferred): /tmp/alm_chunks/<tag> partials are never cleared; reusing a tag with another n makes fold refuse.
Task 1: minor (deferred): contiguous worker slices give uneven load.
Task 1: fix round 1/5 (1 addressed, 0 open — manifest covers build/overlays + build/excluded, WRITERS list + pure coverage test,
before regenerated (v1 kept), before3 = chunks 3+4 identical; commits a602f0c..e01a3c7)
Task 1: minor (deferred): the manifest-coverage test scans only build.py/overlays.py source text; a folder written elsewhere or via a
variable path would not be caught.
Task 1: minor (deferred): NOT_OUTPUT["cache"] is not matched by the test's regex (config.CACHE lives in config.py); harmless.
Facts for later tasks: n = 6 chunks x 4 workers (one chunk per device command, ~105-150 s); manifest "before" _all
6ccc8a04b7110d8f4a6aab2f0e084b142b899d2f5e8d769971ff0b5e97ce649e (627 files); determinism shown for chunks 1-4 (before2, before3).
Tools: build_chunks.py run <tag> <i> <n> [--workers 4] / fold <tag>; build_manifest.py write <label> / compare <a> <b>;
counts_sample.py run <label> [--only --budget --common] / compare <a> <b>.
Task 1: complete (commits f74de55..e01a3c7, review clean after 1 fix round)
Task 2: dispatched (BASE e01a3c7, implementer sonnet, agent a081bec62b29330d6)
Task 2: implementer NEEDS_CONTEXT — Task 1's verification build refreshed A/build from current inputs (vs pre-Task-1: 286 files
differ, 239 stations sheets). 2 data tests now fail with or without frozen(): test_charts_366 SheetTests.test_chart_counts_offered_or_noted
(ara_dagger W1S5 mk-82, no offered counts) and test_rack_counts_359 GeneratedRackTests.test_research_examples (ch_mirage_vc W1S3 mk-82):
the stored build/counts results look stale vs current inputs (signature mismatch -> counts not applied). frozen() works (6/6);
366 + 359 now 8 s together (were 151 s + 38 s). Uncommitted device edits so far: charts.py, build.py, counts.py, counts_sample.py,
test_charts_366.py, test_rack_counts_359.py, new test_charts_frozen.py.
Ruling G: keep the refreshed A/build and re-baseline the Python suite on it (B/baseline_tests_v2.txt), each failure tied to the
stale-counts list (B/stale_counts.txt) or treated as a regression; no restore (there is no full copy of the pre-Task-1 A/build) and
no counts recompute (part of Brikan's "build") — the clean-up's own proof (chunked before vs after, solver sample) is unaffected —
cost if wrong: "every test passing" waits for the next build's counts step; Brikan is told and offered a recompute now.
Task 2: implementer DONE_WITH_CONCERNS (mirror ae7f66e). Stale counts confirmed: 233 of 479 aircraft (B/stale_counts.txt).
Baseline v2 (B/baseline_tests_v2.txt): 559 tests, 49 fail = 48 FAILED_STALE_COUNTS + test_store_limit_rule (os.remove). 366: 151 s -> 3 s,
359: 38 s -> 4 s (both now fail on stale sheets). Spot check t2 (chunks 5+6) = before (_all 6ccc8a04...). Concerns: 3 failing tests
also load a non-stale aircraft first (classified from traces); accidental `fold t2` refused, wrote nothing.
Ruling A (amended by G): later suite checks compare against baseline_tests_v2.txt (per-test results), not v1.
Controller: CHECKPOINT warning appended (next build must run counts before packaging); Brikan told, offered an earlier recompute.
Task 2: review ✅ approved (reviewer sonnet). ⚠️ t2 = before: verified by controller (manifest_t2 equals manifest_before, all 628 keys).
⚠️ "same as without frozen()" only shown for 366/359: accepted — frozen() leaves load() untouched outside blocks, t2 build compare equal,
every v2 failure names a stale aircraft; the green proof of 366/359 waits for the next build's counts. ⚠️ counts_sample wrap not run:
exercised by Task 4's sample run (t4).
Task 2: minor (deferred): tests use cm.__enter__ + addClassCleanup; cls.enterClassContext() would be cleaner on Python >= 3.11.
Task 2: minor (deferred): test_rack_counts_359 setUpClass sits mid-class between test methods.
Task 2: minor (deferred): charts._frozen is module-global, not thread-safe (fine: workers are processes) — docstring note would help.
Task 2: complete (commits e01a3c7..ae7f66e, review clean)
Ruling H: under Ruling G the runner cannot exit 0 until the next build's counts step; Task 3's check is "per-test results equal
baseline_tests_v2 except test_store_limit_rule now OK", so run_tests.py must also print each module's failing test ids (FAIL:/ERROR:
lines) and keep full per-module logs under the device's /tmp — cost if wrong: a little extra runner code.
Task 3: dispatched (BASE ae7f66e, implementer sonnet, agent a4f1c735494a1b6e0)
Task 3: implementer DONE_WITH_CONCERNS (mirror a34f053). Suite twice: TOTAL 565 (559 + 6), 128 s and 104 s; 48 failing ids = v2 stale ids;
test_store_limit_rule passes; SERIAL empty (all writers use temp dirs). Moved a leftover build/_t372b_rr.json to _to_delete/.
Concerns (observations): logs under tempfile.gettempdir() (VM-local), wall time bounded by test_ready_loaded_1212 (86-104 s), times vary ~2x.
Task 3: review ✅ approved (reviewer sonnet). ⚠️ special_stores tests' writes: verified by controller — fixture.configure(tmp) rebinds
config.BUILD to tmp/build (fixture.py:124-136; 3719:130, 3720 via T.EndToEnd). ⚠️ device runs (128/104 s, per-test = v2): accepted on
the report's evidence; every later task re-runs the suite against v2.
Task 3: minor (deferred): no test of run_module's timeout path.
Task 3: minor (deferred): timeout detection is the string "TIMEOUT" in output (a flag would be cleaner).
Task 3: minor (deferred): parse_result takes the first "Ran N tests" line; failing_ids matches any FAIL:/ERROR: line, printed output too.
Task 3: minor (deferred): ex.map prints in submission order, so a command cut at 170 s may lose finished results (as_completed is safer).
Task 3: complete (commits ae7f66e..a34f053, review clean)
Suite reference from here: `python3 tools/run_tests.py` -> TOTAL 565 + new tests; failing ids must equal the 48 stale ids of v2.
Task 4: dispatched (BASE a34f053, implementer sonnet, agent a1b37928cc26eadbb)
Task 4: implementer DONE (mirror dc6f191). run_tests TOTAL 571 (565 + 6), the 48 stale failures = v2; counts_sample t4 = before (21 files);
build chunks 1+2 (t4) = before. Layout: counts 394, counts_common 404, counts_fit 424, counts_candidates 571, counts_strict 191,
counts_solver 505, counts_sig 158 (alm_rack_ids and carriage_info in counts_sig: Solver uses them). Named risks: none found.
Controller move check (independent): only "class Solver:" removed; 45 added lines (imports, docstrings, class headers, re-exports);
original Solver had 53 methods, no duplicate names, no class-body statements.
Task 4: review ✅ approved (reviewer sonnet; AST check: 53 methods across disjoint classes, MRO Solver>Fit>Candidates>Strict, no cycles,
no undefined globals). ⚠️ proof files: verified by controller — manifest_t4 == manifest_before (628 keys); counts_sample/t4 == before
(21 files byte-identical). Suite total 571 / 48 stale failures accepted on the report (Task 5 re-runs it).
Task 4: minor (deferred): test_counts_split checks method presence, not that each is defined once across the mixins (none duplicated now).
Task 4: minor (deferred): _top_names also requires imported modules (np, hashlib, scan) on counts; Task 6 must list removed imports in REMOVED_DEAD.
Task 4: minor (deferred): long generated import lines; redundant parentheses at counts_strict.py:6.
Task 4: complete (commits a34f053..dc6f191, review clean)
Task 5: dispatched (BASE dc6f191, implementer sonnet, agent ad990296a1d889c31)
Task 5: implementer DONE_WITH_CONCERNS -> resumed for a clean suite run -> DONE (mirror 0d00b4f). Re-run: TOTAL 578, failing ids == the 48
stale ids of v2 (the first run's 49th was test_build_chunks' manifest-coverage test, before the implementer widened it to scan
alm2/build*.py — an update forced by moved code). t5 chunks 3+4 = before. Layout: build 714, build_overrides 255, build_special 308,
build_notes 236, build_write 201. load_shared_stations callers: build_sheet (stays) and addopts.apply (looks it up on alm2.build).
Controller move check (independent): 0 lines removed, 41 added (imports, docstrings, re-exports); 40 top-level defs, none missing or doubled.
Task 5: review ✅ approved (reviewer sonnet; AST: no undefined globals, no cycles; shared dicts one object; both load_shared_stations callers
resolve through alm2.build at call time; widened manifest test keeps its power). ⚠️ t5: verified by controller (manifest_t5 == before, 628 keys).
Task 5: minor (deferred): build.py keeps now-unused imports so original names stay importable (Task 6 must not strip them blindly).
Task 5: minor (deferred): build_special.py:4-5 import order (numpy before os).
Task 5: minor (deferred): the build_sheet half of the patch-reach test is structural (globals identity), not behavioral.
Task 5: complete (commits dc6f191..0d00b4f, review clean after one evidence re-run)
Ruling I: Task 6 removes only dead functions, classes, methods and constants (the spec's list); module imports are not targets, so the
re-export surface of counts.py / build.py stays stable — cost if wrong: a few unused import lines remain.
Task 6: dispatched (BASE 0d00b4f, implementer sonnet, agent a745f8655f8e0e30c)
Task 6: implementer DONE (mirror b9ce29f). Removed 11 dead names / 45 lines (carriage _rule, sheet_rules, signature_blob; config PAIR_TOL_M;
contacts carrier_depth, FINE_M; mirror SKIP_KINDS, mirror_pairs; scan HIDE_KEYS; build_write opt_id_station; build_special SHEET_KINDS);
REMOVED_DEAD (build) = {SHEET_KINDS, opt_id_station}, re-exports dropped. Kept when in doubt: Mesh.bounds, IGNORED_SA, CARRIER_SINK_M.
run_tests 578, failing ids == 48 stale; t6 chunks 5+6 compare clean (controller check below).
Task 6: review ✅ approved (reviewer sonnet; mirror + device whole-word greps: the 11 names appear only in REMOVED_DEAD; no orphans).
Task 6: minor (deferred): contacts.py:8-9 docstring still describes carrier-depth measurement (carrier_depth removed); CARRIER_SINK_M
(contacts.py:26) now only named by that docstring — trim both, or leave for a later pass.
Task 6: complete (commits 0d00b4f..b9ce29f, review clean)
Task 7: dispatched (BASE b9ce29f, implementer sonnet, agent a7321391e241a9985; C repo base c64c57a)
Task 7: implementer DONE_WITH_CONCERNS (mirror 7e83669; C repo fb8ab66). C# 456/4 same names; game build 0 warnings, 261116 line unchanged;
MemberList before == after (Editor 529 lines, LoadoutView 589); device sha1 of src all match; no dead members removed (294 checked).
Concerns (observations): tests/LoadoutTabTests.cs Game("LoadoutView.cs") now joins the partials (3 source-text tests; assertions
unchanged = update forced by moved code); MemberList normalizes signatures/closure numbers; an unused task7 tarball (mirror uses task7b).
Controller move check: Editor 1 line removed / 22 added; LoadoutView 1 removed / 61 added (usings, namespace, headers, braces).
Task 7: review ✅ approved (reviewer sonnet; headers/namespaces right, members_before == members_after (1118 lines, diff run by reviewer),
MemberList outside both plugin projects, LoadoutTabTests change forced by moved code, no assertion touched).
⚠️ sha1 sync: verified by controller — all 58 files of C src/ + tests/LoadoutTabTests.cs equal the device mirror byte for byte.
Task 7: minor (deferred): Editor.cs:488-489 and LoadoutView.cs:655-656 end with a blank line before the closing brace.
Task 7: minor (deferred): the 7 LoadoutView usings are copied into every partial (some unused there; no warnings).
Task 7: minor (deferred): LoadoutTabTests Game() helper is a long one-liner.
Task 7: complete (mirror b9ce29f..7e83669; C repo c64c57a..fb8ab66; review clean)
Task 8: dispatched (BASE 7e83669, implementer sonnet, agent a568ffd42c496d210)
Task 8: implementer DONE (mirror 71cc505). Controller-verified: manifest_after == manifest_before (628 keys, _all 6ccc8a04...);
counts_sample/after == before (21 files byte-identical). Python TOTAL 578 in 97 s, failing ids == 48 stale ids of v2; C# 456/4 same names.
Task 8: review ✅ approved (reviewer sonnet; CHECKPOINT line confirmed on the device). ⚠️ per-id equality rests on the report (raw log
not in evidence): accepted — consistent with the checkpoint and with every earlier run.
Task 8: minor (deferred): 97 s vs 98 s wording differs between report and checkpoint (cosmetic).
Task 8: complete (commits 7e83669..71cc505, review clean)
Task 9: dispatched (BASE 71cc505, implementer sonnet, agent a234e551a2ff941b3)
Task 9: implementer DONE_WITH_CONCERNS (mirror 77b4a2c). Moved 46 items / 690.8 MB to _mod_dev/ALM2_archive/2026-12-13/ (same relative
paths; same-device rename): 40 review folders, _task_archive, _wip_352_stopped, REPORT_31_gen.md, REPORT_parts.md, TASK_parts.md,
FORMAT.md.orig. ALM2 2.23 GB -> 1.55 GB. Suite 578 / 105 s / 48 stale ids; C# 456/4.
Concerns: kept beyond the spec list when in doubt (review/scan203 = only on-device release_scripts, scan204, six unbuilt 12-13 Dec edit
folders, TASK_31.md and REPORT_phase2.md cited by FORMAT.md/docstrings); text-only mentions of moved paths remain (comments, docstrings,
18 overrides.json provenance strings, FORMAT.md) — ALM frozen, left as is.
Task 9: review ✅ approved (reviewer sonnet; all 46 moves and every keep verified on the device; no code/test/tool reads a moved path).
⚠️ test results on the report; ⚠️ CHECKPOINT justification of keeps not re-read: accepted (keeps judged sound from contents and dates).
Task 9: minor (deferred): review/scan204 (187 MB, bf..bf8) can move to the archive once the 2.0.4 build ships.
Task 9: minor (deferred): text-only citations of moved paths remain (alm2/addopts.py:4 fix3720, build_special.py:150 fix3719,
store_names_alm.ini:8/282 fix378/fix379, overrides.json provenance, FORMAT.md 3368/3433); note in MANIFEST that the archive keeps the
same relative paths.
Task 9: complete (commits 71cc505..77b4a2c, review clean)
Task 10: dispatched (BASE 77b4a2c, implementer sonnet)
Task 10: implementer DONE (mirror da70f8e). PROGRESS.md "Clean-up 2026-12-13" section + CHECKPOINT entry; line counts re-measured
(build_special 307, build_write 194 after Task 6).
Task 10: review ✅ approved (reviewer sonnet; every number checked against the ledger, mirror and device; CHECKPOINT entry complete).
Task 10: minor (deferred): PROGRESS.md "files split" lines show the post-split stub sizes as if they were the originals (counts.py 394,
Editor.cs 490, LoadoutView.cs 657; originals 2577, 1726, 1901) — reword as "2577 -> 394".
Task 10: complete (commits 77b4a2c..da70f8e, review clean)
All tasks complete; final whole-branch review next.
Ruling J: final whole-branch review on opus (the session model), not the costlier Mythos-tier model — Brikan asked for economical usage
and every task's no-change proof is mechanical (byte-identical manifests, solver sample, unchanged suites) — cost if wrong: a subtle
issue a stronger model would catch goes unnoticed.
Final review: dispatched (package review-final-eb4a949..da70f8e.md, 1854 lines; reviewer opus)
Final review (opus): With fixes. Behavior preservation independently re-verified (AST-identical moves, freshly rewritten builder output
= before, identical solver sample, C# 456/4). Findings:
 I-1 Important: tools/run_tests.py hides skipped tests (parse_result/show/TOTAL drop "skipped=N"); "none skipped" cannot be shown.
 M-1 timeout path keeps only e.stdout (unittest writes to stderr) -> logs lose output; add the deferred timeout test.
 M-2 manifest cannot tell rewritten-identically from never-written (47 pre-clean-up leftovers); `write` silently overwrites a label.
 M-3 PROGRESS.md wording: split sizes (2577->394, 1726->490, 1901->657); "(627 files)" = 580 rewritten + 47 pre-clean-up leftovers.
 M-4 test_counts_split/test_build_split read review/cleanup_1213/orig on every run -> freeze the original name/method lists into the tests.
 M-5 build_notes.py imports alm2.counts (plan wording vs Ruling C; no cycle) — plan-level, no change.
 M-6 partstores.py 998, layout.py 870, parts.py 863 lines — outside the four files (non-goal), no change.
 M-7 tests/test_build_chunks.py:33 mkdtemp dirs never removed -> TemporaryDirectory.
 Readiness: next build's counts recompute needs the os.remove->move wrapper that exists only in the VM home (~/alm393/scripts/regen.py).
Ruling K: one fix wave = I-1, M-1 (+ timeout test), M-2 (refuse to overwrite a label without --force), M-3, M-4, M-7, plus copying the
regen.py wrapper verbatim into ALM2/tools with a CHECKPOINT pointer; M-5/M-6 recorded only (plan-level / non-goal); the other deferred
minors wait for Brikan as triaged — cost if wrong: a few small edits to tests/tools beyond the strict findings list.
Final fix wave: dispatched (BASE da70f8e, fixer sonnet, agent a0a7a3af613d7c185)
Final fix wave: fixer DONE_WITH_CONCERNS (mirror 89fbe07). TOTAL 590 (578 + 12), 48 failing ids == v2 stale ids, 1 skipped:
test_added_options_3720c GeneratedSheets.test_the_sheets_carry_the_table ("usn_fa-18a: rule D not applied in build/stations yet").
Concerns: build.py original is 1638 lines (1667 after Task 1) — PROGRESS says both; RED for RunModule tests was a TypeError (missing
args); fixed parse_result counting "expected failures=N" as failures. M-4 frozen lists identical to the old AST output (86/53/94).
tools/regen_counts.py copied verbatim; CHECKPOINT names it.
Ruling L: the one skip is stale-data state like Ruling G, not the clean-up — the pre-clean-up snapshot sheet (mk46_1213) carried the
rule-D note; build/added_options.json now says usn_fa-18a has "2 row(s) wait for their measurement" (build/addopts result from Dec 12,
signature over a sheet that recent research changed); usn_fa-18a is also on the stale-counts list — cost if wrong: a Task 1 regression
in rule D would hide behind the skip until the next build's addopts step shows it. Controller appended a CHECKPOINT line: the next
build must also run addopts (then build).
Final fix wave: re-review (sonnet) — all 7 items ADDRESSED, no new breakage; CHECKPOINT pointer to tools/regen_counts.py verified by
controller (CHECKPOINT.md line 2064). Final: TOTAL 590, 48 stale failures, 1 stale-data skip (Ruling L).
Final review: complete (fix wave da70f8e..89fbe07, review clean)
Finish: fresh runs on the final state — Python TOTAL 590, 48 failing ids == the 48 v2 stale ids (multiset of names checked), 1 skipped
(Ruling L), 118 s; C# 456/4, same four names.
Ruling M: no merge/PR menu — by the approved design the result is already in place in ALM2 on Brikan's computer (no git there; way back =
review/cleanup_1213/orig + after_task* copies + the archive); the cloud repos (/home/claude/alm_cleanup, /home/claude/bc/plugin) are review
scaffolding and stay as they are — cost if wrong: none, nothing to integrate.
