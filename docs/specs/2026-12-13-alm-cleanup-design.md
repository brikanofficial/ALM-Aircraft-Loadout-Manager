# ALM clean-up: faster tests, smaller files, archived clutter (design, 2026-12-13)

Project: Aircraft Loadout Manager (ALM), a mod for the naval wargame Sea Power. Source folder on Brikan's computer:
`Documents/Modding Projects/Sea Power/SeaPowerDecomp+Research/_mod_dev/ALM2` (reached from the device shell as
`$HOME/mnt/SeaPowerDecomp+Research/_mod_dev/ALM2`). Parts: a Python builder (`alm2/`, run as `python3 -m alm2 <step>`) that
generates the per-aircraft station sheets the mod ships, Python tests (`tests/`, unittest), and a C# in-game plugin
(`plugin/src`, tests in `plugin/tests`, xUnit). Session handoff notes: `_mod_dev/Aircraft Loadout Editor/CHECKPOINT.md` and
`ALM2/PROGRESS.md`.

## Intent and why

ALM has grown to about 32,000 lines of code (builder 18,200 in 42 files, plugin 12,400 in 50 files, tools 1,000) plus about
20,000 lines of tests (Python 9,600, C# 10,700), and the source folder to about 2.3 GB. Two costs follow:

- The Python test suite can only run on Brikan's computer (the builder and its data live there), through a shell that stops
  every command after 180 s and kills anything left running in the background. The full suite no longer finishes inside one
  command, so it cannot be run as a routine check.
- Big files cost usage (tokens) every time they are read or edited. Brikan wants ALM cheap and quick to work on.

Brikan chose "all three steps" (2026-12-13): fast tests, split the biggest files and drop dead code, archive old material.
Nothing players get may change.

## Goals

1. The full Python suite finishes in one device command, in under 150 s (hard ceiling 170 s), with every test passing and
   the same number of tests as before (none skipped, removed or weakened). A plain serial
   `python3 -m unittest discover -s tests -t .` cannot get there on its own: the 50 fast test files alone take about 105 s
   run one by one (measured 2026-12-13), so the suite gets a small runner (see Step 1).
2. The four biggest source files are split into smaller files by job, and dead code is removed:
   `alm2/counts.py` (2,577 lines; its `Solver` class alone spans lines 431-2081), `alm2/build.py` (1,638),
   `plugin/src/Game/LoadoutView.cs` (1,901), `plugin/src/Core/Editor.cs` (1,726). Target: no source file over about 800 lines.
3. Old material leaves the source folder and goes to an archive folder outside `ALM2`; nothing is deleted.

## Non-goals

- No new features, no behavior changes, no research or data changes, no changes to the master list or hidden sheet.
- No version bump; nothing packaged or installed. Brikan's rule: build, package and install only when he says "build".
- No restructuring beyond the four files (other modules only change where the split forces an import change).

## Anti-goals (failure even if it "works")

- Any difference in what the builder generates (station sheets and every other build output) before vs after.
- Any difference in plugin behavior (C# tests must pass unchanged, apart from updates forced by moved code).
- Tests made fast by skipping, sampling or loosening them.
- Deleting files (Brikan's rule: move to `_to_delete/` or an archive instead).
- Losing the way back: ALM2 is not under version control, so every file must have a pre-change copy.

## Constraints

- ALM is frozen while the clean-up runs (Brikan, 2026-12-13): no other changes to ALM's code, names file, buoy research
  data or additions until it is done; the pending Lansen "Rocket rails" naming waits too. Work on the master list, the hidden
  sheet and research continues, since it does not touch ALM's files. So one baseline (tests and build) taken at the start
  stays valid to the end.
- No code outside ALM2 uses ALM: a search of `_mod_dev` found no Python importing `alm2` and no C# project referencing the
  plugin (2026-12-13).
- ALM2 is not a git repository, and the device shell cannot delete files in the folder (git would leave lock files).
  Before any change, copy the source (`alm2/`, `tools/`, `tests/`, `plugin/src/`, `plugin/tests/`, `plugin/data/`) to
  `ALM2/review/cleanup_1213/orig/`.
- Device shell: 180 s per command; background processes are stopped when the command ends. The device folder is a synced
  Documents folder reached through a mount, so many small file operations are slow.
- A full builder run (`python3 -m alm2 build`) takes about 9 minutes on the device, so it is run in chunks with parallel
  workers; earlier full builds were checked byte-identical across two runs (PROGRESS.md lines 105-146 describe the chunk
  scripts `build_chunk.py` / `pbuild.py` / `runq.py` / `fold.py` and the manifest hash). Those scripts lived in the device
  home (`~/alm35x/scripts`), which may not survive between sessions: check, and recreate them from PROGRESS.md if gone.
- The C# plugin is built and tested in the cloud workspace copy (`/home/claude/bc/plugin`; command in CHECKPOINT.md, with
  `ALM2_STATIONS` pointing at the stations unpacked from `ALM2/review/mk46_1213/stations.tgz`), then synced to the device
  with sha1 checks. Current C# baseline: 456/460 pass; the 4 known failures are the icon-count test, two changelog tests,
  and the Lansen "Rocket rails" name test (pending a naming decision by Brikan). They must stay exactly those 4.
- `tests/test_fix_372b.py` currently errors only because it deletes a temp file under `build/` (the shell forbids deletes).

## Approaches considered

- **A. All three steps** (picked by Brikan): fast tests, split the four biggest files and remove dead code, archive old
  material. Highest one-time usage, but later work reads and edits smaller files.
- **B. Tests and archive only**: cheaper now; the code stays as large as it is.
- **C. Tests only**: the suite fits in one command; nothing else improves.

## Design

### Step 1: the Python suite inside one command

Measured per test file (2026-12-13): 51 of 56 finish in seconds (the slowest about 14 s). Five took over 30 s each:
`test_golden`, `test_charts_366`, `test_rack_counts_359`, `test_ready_loaded_1212`, `test_b52g_beam_1212`.
Stack samples at 40 s showed two causes:

- `charts.load` → `charts._files` checks candidate files one by one with `os.path.isfile`; on the synced mount this is slow
  and it repeats per station (`test_rack_counts_359`).
- `counts.Solver.evaluate` → `alm_rack_extra` → `geo.tri_contacts` (numpy mesh contact checks), repeated per test
  (`test_b52g_beam_1212`).
- `test_charts_366` spends its time in the test's own `charted()` helper; `test_golden` in `golden_tools.current` (setUpClass);
  `test_ready_loaded_1212` not yet sampled.

Fixes, all behavior-preserving:

- In the builder, list each chart folder once per run and answer file checks from that listing (also speeds real builds).
- In tests, compute expensive shared results once per test class or module (setUpClass / module-level cache) instead of once
  per test; cache pure functions by their inputs where the inputs repeat.
- `test_fix_372b`: write its temp file in a temp directory outside the synced folder, so cleanup needs no delete.
- A small runner, `tools/run_tests.py`, runs the test files in parallel worker processes (the builder's own chunked build
  already uses 4 workers per call) and prints one combined result plus per-file timings. The tests themselves do not change.
- Measure each slow file before and after; record timings in PROGRESS.md.
- If the suite is still over 150 s (decided by Claude, 2026-12-13, as the builder's call), in this order: more parallel
  workers; then builder speed-ups that keep output byte-identical (caching pure results, avoiding repeated file reads), each
  confirmed by the full build comparison; no cache on disk that survives between runs (it could hide stale results); as a
  last resort accept up to 170 s.

Done when the whole suite runs in one device command in under 150 s (170 s at most) and every test passes.

### Step 2: split the four biggest files, remove dead code

- `alm2/counts.py` and `alm2/build.py` become several modules grouped by job (for example, for counts: the solver core,
  geometry and clearance checks, rack and carriage signatures, drawing and reports; for build: sheet assembly, overrides and
  limits, buoys and special stores, chart and rack notes, writing and splitting sheets). Every name other code or tests import
  today stays importable from its current module (re-export), so callers do not change.
- `LoadoutView.cs` and `Editor.cs` become `partial class` files split by area; the classes and their members stay the same.
- Dead code: remove only functions, methods and constants with no reference anywhere in `_mod_dev` (source, tests, tools,
  data-driven lookups such as names built from strings or config keys). Never count as dead what the engine or a library
  calls by name: Unity message methods (Awake, Start, Update, OnGUI and the like), Harmony patch classes and their
  Prefix/Postfix/Transpiler methods, test methods, and anything reached through reflection. List every removal in
  PROGRESS.md.
- Proof of no behavior change:
  1. All Python tests pass, same count as the Step 1 baseline.
  2. C# tests: the same 456 pass and the same 4 fail.
  3. A full chunked builder run before Step 2 and after it produces byte-identical output (compare the manifest hash and,
     on a mismatch, the files).
  4. The plugin builds with no new warnings.

### Step 3: archive old material

- Move to an archive folder next to ALM2 (inside `_mod_dev`, outside `ALM2`): old `review/` snapshots, `_task_archive/`,
  `_wip_352_stopped/`, the top-level `REPORT_*.md`, `TASK_*.md` and `FORMAT.md.orig`.
- Keep in place: anything referenced by tests, tools, `CHECKPOINT.md` or `PROGRESS.md` as current (for example
  `review/mk46_1213` and `review/sono_1213`, which hold the C# test stations and the pre-change copies of recent edits),
  `review/cleanup_1213` (this project's own backup), `build/` (builder output and cache), `models/`, `payload/`, `DESIGN.md`,
  `FORMAT.md`, `PROGRESS.md`, `workshop_description.txt`, and `_to_delete/` (Brikan's own delete-later folder).
- Before moving, search source, tests, tools and the notes for each path; write a manifest (what moved, from where, size)
  into the archive folder and summarize it in PROGRESS.md.

### Order

1. Pre-change copy of the source (ALM is frozen from here to the end). 2. Baselines: Python suite (in chunks under 180 s),
C# suite, full chunked build with its manifest. 3. Step 1, then rerun the suite in one command. 4. Step 2, one file at a time, with the Python and C# suites after
each file. 5. Full chunked build, compare with the baseline. 6. Step 3. 7. A CHECKPOINT.md entry after each step, so the
work can resume in a new session.

## Left to the builder

- The exact split boundaries and module or file names (follow the existing code's own sections and comments).
- Which caching technique fits each slow test.
- The archive folder's exact name and layout.
- The number of parallel workers in `tools/run_tests.py`.

## Calls made by Claude (for Brikan to check)

- The 150 s target and 170 s ceiling for the test run (the shell's hard limit is 180 s).
- A parallel test runner instead of a plain serial `unittest discover`, and the fallback order in Step 1.
- The dead-code rule: unused anywhere in `_mod_dev`, never counting names the game engine, Harmony, the test runners or
  reflection reach by name.
- The keep-list for the archive step (Step 3) and the pre-change copy in `review/cleanup_1213/orig/`.
