# ALM Clean-up Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to
> implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The whole Python test suite runs in one device command in under 150 s, the four biggest source files are split by job
with dead code removed, and old material is archived, with byte-identical builder output and unchanged plugin behavior.

**Architecture:** Test speed comes from a parallel test runner, a scoped "frozen" chart cache that stops repeated file checks on
the synced folder, shared per-class results in two slow tests, and a temp-file fix. Python files split into modules by job;
`Solver` keeps its name and gets its methods from mixin classes; every old name stays importable from its old module. The C#
files become `partial` classes split along their own section comments. Proof: the same test results, a byte-identical chunked
build, and identical solver results for a 20-aircraft sample (the builder's `build` step only reads stored counts, so it cannot
show a solver change by itself).

**Tech Stack:** Python 3 (unittest, subprocess, ast), numpy (existing); C# .NET 8, xUnit (cloud copy); device shell
(`device_bash`: 180 s per command, 4 cores, no deletes in the synced folder).

**Spec:** `ALM2/docs/specs/2026-12-13-alm-cleanup-design.md`

Paths and commands:
- `A` = `$HOME/mnt/SeaPowerDecomp+Research/_mod_dev/ALM2` (device), `B` = `A/review/cleanup_1213`, `C` = `/home/claude/bc/plugin`
  (cloud copy of `A/plugin`).
- C# tests (cloud, in `C`): `ALM2_STATIONS=/tmp/alm2st/stations ~/.dotnet/dotnet test tests/Alm.Tests.csproj -nologo -v q
  -p:BaseIntermediateOutputPath=/tmp/almout/tobj/ -p:MSBuildProjectExtensionsPath=/tmp/almout/tobj/ -p:OutputPath=/tmp/almout/tbin/`
  (if `/tmp/alm2st/stations` is gone, unpack `A/review/mk46_1213/stations.tgz` there).
- Game build (cloud, in `C`; never touches `dist/`): `ALM_OUT=/tmp/almout/game_<label> ALM_CONTROLS=/home/claude/bc/ext/Controls.dll
  ./build.sh plugin` (Core, then the plugin against `~/clm/refs`, then the game build 261116 check).

## Global Constraints

- Nothing players get changes: builder output byte-identical, plugin behavior unchanged. No version bump, no packaging, no
  install. The verification builds into `A/build` are part of the approved design.
- ALM is frozen (Brikan, 2026-12-13): no other changes to ALM's code, names file, buoy research data or additions until Task 10.
- Never delete in the device folder: move to `A/_to_delete/` or the archive. Scratch files go under the device's `/tmp`.
- Every device command finishes in under 170 s; nothing is left running when it ends.
- Python suite: under 150 s in one command (ceiling 170 s); no test skipped, removed or weakened; total test count = Task 0
  baseline + the tests this plan adds.
- Splits: code moves verbatim, only imports change. No new module imports `alm2.counts` or `alm2.build` (no cycles); every name
  importable from them before stays importable (explicit re-exports). A moved function that needs a helper staying behind either
  takes the helper along (re-exported) or stays; the file lists below may shift for that reason as long as these rules hold.
- Source files after the split: none over about 800 lines.
- C# baseline: 456/460 pass; exactly these 4 fail: the CloseUp icon-count test, the two Package changelog tests, and
  `Known_hidden_pairs_stay_hidden_and_no_station_shows_one_name_twice` (Lansen "Rocket rails"). Game build: 0 warnings.
- Suites per change: the Python tests read no C# and the C# tests read no Python, so a task runs the suite of the language it
  changed; Task 8 runs both.
- Every task ends by copying its changed files to `B/after_task<N>/` and adding a line to
  `_mod_dev/Aircraft Loadout Editor/CHECKPOINT.md`. C# work happens in `C` under git, then syncs to `A/plugin` with
  `device_commit_files` and a sha1 comparison.

## Review Focus

1. Tests that patch module attributes (`tests/test_added_options_3720c.py` sets `build.load_shared_stations`): after the split
   the patched name must still reach its caller. Test in Task 5.
2. Test modules run in parallel where one writes files another reads (anything under `A/build` or other shared paths): results
   must equal the serial baseline. Handled in Task 3.
3. `charts.frozen()` must not outlive its block: a chart file changed after the block is seen by the next `charts.load()`. Test
   in Task 2.
4. Files pickled by module path (`counts.solve_aircraft` stage files, caches under `build/cache`): moved code must not break
   loading them. Check in Task 4.
5. Names reached by name rather than by a call (Unity messages, Harmony patch members, test methods, reflection, CLI dispatch)
   must not be treated as dead code. Checks in Tasks 6 and 7.

---

### Task 0: Pre-change copy, sync check, baselines

**Files:** Create `B/orig/` (copies of `A/alm2`, `A/tools`, `A/tests`, `A/plugin/src`, `A/plugin/tests`, `A/plugin/data`) and
`B/baseline_tests.txt`.

- [ ] **Step 1:** `cp -a` the six folders into `B/orig/`; file counts must match.
- [ ] **Step 2:** sha1 of every file in `A/plugin/{src,tests,data}` against `C/{src,tests,data}`: no differences (else stage the
  device files into `C` and report which).
- [ ] **Step 3:** `git init` in `C`; commit `src tests data tools *.csproj build.sh` as "baseline before clean-up".
- [ ] **Step 4:** C# tests: `Failed: 4, Passed: 456` with the 4 names above. Game build, label `before`: 0 warnings and the 261116
  check line; keep `/tmp/almout/game_before/bin/*.dll` (if lost later, rebuild them from the baseline commit).
- [ ] **Step 5:** Python: count each module's tests without running them
  (`unittest.defaultTestLoader.loadTestsFromName("tests.<m>").countTestCases()`), then run the modules under `timeout 165`,
  several per command (the fast ones 4 at a time), `test_charts_366` one test method at a time. Expected: all OK except
  `test_fix_372b` (ERROR: `os.remove` not permitted). A method that cannot finish in 165 s is recorded as "not measurable
  before" and must pass after Task 2. `B/baseline_tests.txt`: `<module> <count> <result> <seconds>` per module, plus the C# line.
- [ ] **Step 6:** checkpoint.

### Task 1: Chunked build, solver sample, manifests; the "before" baselines

**Files:**
- Modify: `A/alm2/build.py` (`run`; new `write_buildwide`)
- Create: `A/tools/build_chunks.py`, `A/tools/build_manifest.py`, `A/tools/counts_sample.py`, `A/tests/test_build_chunks.py`

**Interfaces:**
- `build.run(only=None, verbose=True, partial=None)`: with `partial` (a path) it also writes, after its loop, JSON
  `{"aircraft": [names built], "index", "sheet_reports", "mirror_reports", "bay_reports", "part_reports", "launcher_reports",
  "families"}`; with `partial=None` it behaves as today.
- `build.write_buildwide(parts: list[dict], out_dir: str | None = None) -> None`: merges partials in scan order and writes the
  seven build-wide files (`stations_index.json`, `parts_validation.json`, `mirror_completion.json`, `families.json`,
  `bay_check.json`, `part_stores.json`, `launcher_stations.json`) into `out_dir` (default `config.BUILD`). The full `run()` calls it
  with its own accumulators: the existing write block moves into it unchanged. (`families` comes from
  `families_mod.build_families` before the loop; if `build_sheet` adds to it, each partial carries its additions.)
- `python3 tools/build_chunks.py run <tag> <i> <n> [--workers 4]`: chunk i of n of the scan's aircraft (scan order, even split),
  shared among worker processes, each calling `build.run(only=..., verbose=False, partial=/tmp/alm_chunks/<tag>/<i>_<w>.json)`.
  `fold <tag>`: refuses unless the tag's partials cover every scanned aircraft exactly once, then calls `write_buildwide`.
- `python3 tools/build_manifest.py write <label>` -> `B/manifest_<label>.json` = `{relative path: sha256}` for every file
  `build.run` writes (its `write_sheet` / `scan.dump` targets: `build/stations`, `build/stations_merge`, `build/stations_special`,
  the step sheets, the seven build-wide files), plus `"_all"` (sha256 of the sorted lines). `compare <a> <b>` prints added /
  removed / changed paths; exit 1 if any.
- `python3 tools/counts_sample.py run <label> [--workers 4]`: for each sample aircraft without a result yet, calls
  `counts.solve_aircraft` exactly as `counts.run` does (step sheet, `signature`, base racks) with `stage` under
  `/tmp/alm_cs/<label>/` and a deadline 140 s ahead; a finished aircraft's station tables (not `stats`) go to
  `B/counts_sample/<label>/<aircraft>.json`; prints how many are left (run again until 0). Never writes `A/build/counts`.
  `compare <a> <b>` as above. Sample: `tests/golden_tools.REFERENCE` + `usaf_b-52g` + the aircraft of
  `tests/test_ready_loaded_1212.py` (`mr_gripen_jas39c`, `mr_viggen_aj37`, `plaaf_h-6j`, `plaaf_j-11`, `plaaf_j-8b`, `swe_a32a`,
  `wp_su-24m`, `wp_su-27`).

- [ ] **Step 1: Failing tests** in `tests/test_build_chunks.py` (pure logic; nothing written under `A/build`):
  `test_write_buildwide_is_order_independent` (two small synthetic partials folded in either order into two temp dirs give
  byte-identical files), `test_chunks_cover_every_aircraft_once` (for n in 1..13 and 4 workers, the chunk and worker lists
  together equal the input list, in order, without repeats), `test_fold_refuses_missing_or_repeated_aircraft`.
- [ ] **Step 2:** run them; expect FAIL (names missing).
- [ ] **Step 3:** implement; run the new tests and every test module that calls `build.run`: PASS.
- [ ] **Step 4: "before" build:** time chunk 1 of tag `before` and pick n so each command stays under 150 s (a serial full build
  is about 9 minutes, so about 4 commands of 4 workers); run every chunk, `fold before`, `build_manifest.py write before`.
- [ ] **Step 5: determinism:** rebuild 2 chunks (tag `before2`, same n), `write before2`, `compare before before2`: no difference.
- [ ] **Step 6: solver sample:** `counts_sample.py run before` until 0 left; run 2 aircraft again under `before2` and compare
  their files: identical.
- [ ] **Step 7:** checkpoint (manifest `_all`).

### Task 2: `charts.frozen()`

**Files:** Modify `A/alm2/charts.py`, `A/alm2/build.py` (`run`), `A/alm2/counts.py` (`run`), `A/tools/counts_sample.py`,
`A/tests/test_charts_366.py`, `A/tests/test_rack_counts_359.py`. Create `A/tests/test_charts_frozen.py`.

**Interfaces:** `charts.frozen()`: re-entrant context manager. Inside it, `charts.load(d)` lists the folder and checks file
times and sizes only on its first call per `(d, settings)`; outside any block it checks on every call, as today.

- [ ] **Step 1: Failing tests** (temp chart folder under `/tmp`): `test_folder_listed_once_inside_frozen` (wrap `charts._files`
  with a counter: two loads in one block -> 1 call), `test_change_after_block_is_seen`, `test_nested_blocks_keep_the_freeze`.
- [ ] **Step 2:** run; expect FAIL.
- [ ] **Step 3:** implement. Confirm nothing reached from the aircraft loops of `build.run` and `counts.run` writes under
  `charts.DIR`, then wrap those loops (and `counts_sample.py`'s) in `with charts.frozen():`.
- [ ] **Step 4:** `test_charts_366.SheetTests`: build what `charted()` yields once per class (`setUpClass`, inside
  `charts.frozen()`); `test_rack_counts_359`: run its station loop inside `charts.frozen()`. Assertions unchanged.
- [ ] **Step 5:** run the four modules: PASS; record times (`test_charts_366` well under 60 s).
- [ ] **Step 6: spot check:** rebuild 2 chunks (tag `t2`), `write t2`, `compare before t2`: no difference. Checkpoint.

### Task 3: Parallel runner, shared-file safety, temp-file fix

**Files:** Create `A/tools/run_tests.py`, `A/tests/test_run_tests.py`. Modify `A/tests/test_fix_372b.py`
(`test_store_limit_rule` only) and any test found writing shared files (Step 3).

**Interfaces:** `python3 tools/run_tests.py [--workers 4] [--timeout 165] [module ...]`: runs each `tests/test_*.py` as its own
`python3 -m unittest tests.<m>` process; modules in its `SERIAL` set run first, one at a time, the rest in parallel, longest
first (times from `A/build/test_times.json`, timings only, rewritten each run; unknown modules first). Prints
`<seconds> <tests> <OK|FAILED|ERROR> <module>` per module, then `TOTAL <tests> tests, <failures> failures, <errors> errors,
<seconds> s`; exit 0 only if all OK. Helpers: `parse_result(output: str) -> tuple[int, int, int]`,
`order(modules: list[str], times: dict) -> list[str]`.

- [ ] **Step 1: Failing tests** in `tests/test_run_tests.py`: `test_parse_ok` ("Ran 12 tests ... OK" -> (12, 0, 0)),
  `test_parse_failed` ("Ran 5 tests ... FAILED (failures=1, errors=2)" -> (5, 1, 2)), `test_parse_crash` (no "Ran" line ->
  (0, 0, 1)), `test_order_longest_first_unknown_first`.
- [ ] **Step 2:** run; expect FAIL.
- [ ] **Step 3:** implement the runner. `test_fix_372b.test_store_limit_rule` writes into `tempfile.TemporaryDirectory()`
  instead of `config.BUILD` (assertions unchanged). List every test that writes files (`open(..., "w")`, `json.dump`,
  `scan.dump`, `write_sheet`, `build.run`, `shutil`): move writes outside shared folders to a temp dir, or put the module in
  `SERIAL`.
- [ ] **Step 4:** `python3 tools/run_tests.py` in one command, twice: exit 0, TOTAL = baseline + added tests, both runs under
  150 s, per-module results equal to the baseline. If over 150 s, in this order: more workers; builder speed-ups that keep output
  byte-identical (caching pure results, avoiding repeated reads), each confirmed by a full chunked build compare; never a result
  cache on disk that survives between runs; last resort, accept up to 170 s. Record what was done.
- [ ] **Step 5:** per-module times before and after into `A/PROGRESS.md`; checkpoint.

### Task 4: Split `alm2/counts.py`

**Files** (line numbers are today's): create
- `A/alm2/counts_common.py`: imports, constants (`VERSION` included) and the helpers `rack_of_group` ... `ter_drop_order`
  (1-430), plus `_ready`, `TimeUp`, `_clear_versions` if the Solver uses them.
- `A/alm2/counts_fit.py`: `class FitMixin`, methods `alm_rack_extra` ... `_single_index` (794-1205).
- `A/alm2/counts_candidates.py`: `class CandidatesMixin`, methods `_freq` ... `_mirror` (1206-1764).
- `A/alm2/counts_strict.py`: `class StrictMixin`, methods `versions_for` ... `_store_limit` (1765-1946).
- `A/alm2/counts_solver.py`: `class Solver(FitMixin, CandidatesMixin, StrictMixin)` with `__init__` ... `evaluate` (431-793)
  and `solve` (1947-2080).
- `A/alm2/counts_sig.py`: `signature` ... `base_rack_records` (2291-2440).
- `A/tests/test_counts_split.py`.
- Modify `A/alm2/counts.py`: keeps `solve_aircraft`, `load`, `run`, `draw` (and anything that must stay), re-exports every moved
  name.

**Interfaces:** `alm2.counts.Solver is alm2.counts_solver.Solver`; every top-level name of `B/orig/alm2/counts.py` resolves on
`alm2.counts`.

- [ ] **Step 1: Failing tests** in `tests/test_counts_split.py`: `test_every_original_name_still_imports` (top-level names of
  `B/orig/alm2/counts.py` via `ast`), `test_solver_keeps_every_method` (method names of the original `Solver` via `ast` exist on
  `alm2.counts.Solver`), `test_no_module_imports_counts` (no other `alm2/*.py` imports `alm2.counts`),
  `test_files_under_800_lines`.
- [ ] **Step 2:** run; expect FAIL.
- [ ] **Step 3:** before moving: list `counts.<name>` patches in `tests/` and keep each patched name looked up where the test
  patches it; list `pickle` uses in `alm2/` and confirm stage files and caches hold plain data (Review Focus 4). Then move.
- [ ] **Step 4:** run the new tests, then `python3 tools/run_tests.py`: all PASS, same totals.
- [ ] **Step 5: same solver results:** `counts_sample.py run t4` until 0 left; `compare before t4`: no difference. Spot check 2
  build chunks (tag `t4`) against `before`: no difference. Checkpoint.

### Task 5: Split `alm2/build.py`

**Files:** create
- `A/alm2/build_overrides.py`: `load_limits` ... `load_vto_limits` (370-618).
- `A/alm2/build_special.py`: `_buoys` (619-696), `special_stores`, `run_special`, `sheet_override`, `apply_unarmed`,
  `retire_sheet` (959-1172).
- `A/alm2/build_notes.py`: `_counts_missing` ... `chart_note` (1173-1399).
- `A/alm2/build_write.py`: `stations_hash` ... `load_check` (1400-1564) and `write_buildwide`.
- `A/tests/test_build_split.py`.
- Modify `A/alm2/build.py`: keeps `r3` ... `buoy_role`, `build_sheet`, `run`; re-exports every moved name.

**Interfaces:** every top-level name of `B/orig/alm2/build.py`, plus `write_buildwide`, resolves on `alm2.build`.

- [ ] **Step 1: Failing tests** in `tests/test_build_split.py`: `test_every_original_name_still_imports`,
  `test_no_module_imports_build`, `test_files_under_800_lines`, and `test_patched_shared_stations_still_reach_their_caller`
  (Review Focus 1: with `build.load_shared_stations` replaced by a stub that records its calls, the code path
  `test_added_options_3720c` uses still calls the stub).
- [ ] **Step 2:** run; expect FAIL (new modules missing).
- [ ] **Step 3:** move; a caller of a name that tests patch on `alm2.build` keeps calling it through `alm2.build`.
- [ ] **Step 4:** run the new tests, `tests.test_added_options_3720c`, then `python3 tools/run_tests.py`: all PASS.
- [ ] **Step 5:** spot check 2 build chunks (tag `t5`) against `before`: no difference. Checkpoint.

### Task 6: Python dead code

- [ ] **Step 1:** candidates from `vulture alm2 tools --min-confidence 60` (`pip install --user vulture`), or, if that fails, a
  small `tools/find_unused.py` (top-level functions, classes and constants whose name appears as a whole word nowhere else).
- [ ] **Step 2:** keep anything named elsewhere in `_mod_dev` (code, tests, tools, JSON and INI data, CLI dispatch in
  `alm2/cli.py`, `getattr` / `globals()` lookups) (Review Focus 5).
- [ ] **Step 3:** remove the rest; list each removal (file, name, lines) in `A/PROGRESS.md`.
- [ ] **Step 4:** `python3 tools/run_tests.py`: all PASS, same totals. Checkpoint.

### Task 7: C# partial split and dead code (cloud copy)

**Files** (no project file changes: `AlmCore.csproj` compiles `src/Core/*.cs`, `Alm.csproj` `src/Game/*.cs`, the tests link
`../src/Core/*.cs`):
- `C/src/Core/Editor.cs` keeps `PickResult`, `FuelChange`, fields, constructor, nested types and the mod-duplicates section (to
  line 488); new `Editor.Fuel.cs` ("VTOL launch" box, fuel buttons and warnings, footer: 489-913), `Editor.Bays.cs` (compact row,
  internal stores, bay clashes, bay slots: 914-1409), `Editor.Picking.cs` (close-up, hover preview, preemptive blocking, rocket
  pods: 1410-end).
- `C/src/Game/LoadoutView.cs` keeps fields, nested types and the sections up to the station row (to line 655); new
  `LoadoutView.Hover.cs` (names, icons, hover; preemptive blocking; hover preview: 656-912), `LoadoutView.Squares.cs` (station and
  merged squares: 913-1128), `LoadoutView.CloseUp.cs` (1129-1619), `LoadoutView.Fuel.cs` (fuel buttons, orders, takeoff limit,
  drawing: 1620-end).
- Create `C/tools/MemberList/` (console app, `System.Reflection.Metadata`): prints every method, field, property and nested type
  of the named types in a DLL.

**Interfaces:** `public sealed partial class Editor`, `internal sealed partial class LoadoutView`: same members and attributes.

- [ ] **Step 1:** `MemberList` on the `before` DLLs for `Editor` and `LoadoutView` -> `B/members_before.txt`.
- [ ] **Step 2:** split `Editor.cs` (code moved verbatim, `using` lines copied); C# tests: same 456/4; game build: 0 warnings.
- [ ] **Step 3:** split `LoadoutView.cs` the same way; game build: 0 warnings, 261116 check passes.
- [ ] **Step 4:** dead code: private and internal members of the two classes named nowhere else in `C/src` and `C/tests`; never
  Unity message names, Harmony patch members, overrides, interface members or reflection targets; list each removal.
- [ ] **Step 5:** C# tests: same 456/4; game build: 0 warnings; `MemberList` on the new DLLs equals `B/members_before.txt` minus
  the listed removals; every file under about 800 lines.
- [ ] **Step 6:** commit in `C`; copy changed and new files to `A/plugin/src` with `device_commit_files`; sha1 of every `C/src`
  file equals `A/plugin/src`. Checkpoint.

### Task 8: Full "after" build and both suites

- [ ] **Step 1:** every chunk with tag `after` (same n as `before`), `fold after`, `build_manifest.py write after`;
  `compare before after`: exit 0. On a difference: stop, rebuild the affected chunk with each task's `B/after_task<N>` files in
  turn to find the change, fix, rebuild.
- [ ] **Step 2:** `counts_sample.py run after` until 0 left; `compare before after`: no difference.
- [ ] **Step 3:** `python3 tools/run_tests.py` (under 150 s) and the C# tests (same 456/4). Checkpoint with both `_all` hashes.

### Task 9: Archive

**Files:** Create `_mod_dev/ALM2_archive/2026-12-13/` and its `MANIFEST.md`.

- [ ] **Step 1:** candidates: `A/review/*` except `mk46_1213`, `sono_1213`, `cleanup_1213`; `A/_task_archive`;
  `A/_wip_352_stopped`; the top-level `A/REPORT_*.md` and `A/TASK_*.md`; `A/FORMAT.md.orig`. Search `A/alm2`, `A/tools`,
  `A/tests`, `A/plugin`, `CHECKPOINT.md`, `PROGRESS.md`, `DESIGN.md`, `FORMAT.md` for each path; one referenced as current stays.
- [ ] **Step 2:** `mv` the rest into the archive, keeping relative paths; `MANIFEST.md` lists path, size, date; summary in
  `A/PROGRESS.md`.
- [ ] **Step 3:** `python3 tools/run_tests.py` and the C# tests: same results as Task 8. Checkpoint.

### Task 10: Wrap-up

- [ ] **Step 1:** `A/PROGRESS.md` section "Clean-up 2026-12-13": test times before and after, files split, dead code removed,
  manifest hashes, archive size.
- [ ] **Step 2:** CHECKPOINT: clean-up complete, ALM unfrozen; the Lansen "Rocket rails" naming is still open; the next build
  ships nothing new from this work.
