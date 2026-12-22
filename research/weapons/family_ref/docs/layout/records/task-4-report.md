# Task 4 report: V2 outputs (famref/outputs_v2.py)

Implemented
- `LayoutLiveState(LiveState)` with `layout = V2`; `live_after_layout(root, r5=None)`.
- `layout_outputs(live, books_after, master_after, root) -> Outputs`: pages diffed with `rendered_diff_edits(render_page(old,V2,link), render_page(new,V2,link), "A3:K3")`; Glossaries with heading source "A2:E2" (old order `guidance_order(live.live, tab)`, new `guidance_order(master_after, tab)`); each sheet re-simulated; ValueError or mismatch becomes a "<tab> / <sheet>: ..." line in `problems` and that sheet adds no edits; packed with `pack_updates`; master side via `master_edits` / `master_glossary_cell_edits` unchanged; files named like round 2 (`master.json`, `glossary_master.json`, `NN.json`).
- Row helpers `v2_row_number` (wraps `page_row_number`) and `glossary_row_numbers` (V2 Glossary positions). No `i + 2` anywhere.
- migrate_layout.py: added public `page_link` and `family_linker` and used them in `_groups`; output unchanged (out/layout identical; test_migrate_layout green).

Tests (tests/test_outputs_v2.py, 8): empty change, ioc change on V2 row, new heading (2 gaps + A3:K3 copy), multi-guidance family designer/operators change, master side equals round-2 functions, unplaceable sheet to problems, helpers, V2 marker.
- RED: `python3 -m pytest -q -p no:cacheprovider tests/test_outputs_v2.py` -> 8 errors, ModuleNotFoundError famref.outputs_v2.
- GREEN: same command -> 8 passed. Full suite: 415 passed in 622s.

Files: famref/outputs_v2.py (new), famref/migrate_layout.py (helpers), tests/test_outputs_v2.py (new).

Self-review
- Round 2-5 files and round3.py untouched.
- Extra test-only parameter `r5` on `live_after_layout` lets the session fixture be reused.
- `layout_outputs` raises ValueError (as round 2) if the page set of a book changed.

Concerns
- Files are returned even when `problems` is non-empty; callers must not write then (round 2 convention).
- Multi-guidance test checks the V2 rendering and diff simulation, not specific edit shapes.
