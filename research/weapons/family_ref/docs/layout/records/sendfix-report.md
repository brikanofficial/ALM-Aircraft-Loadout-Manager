# Send fix: formatCells fillColor shape

Status: DONE. Branch layout.

## Changes
- famref/migrate_layout.py: GROUP_FORMAT = {"font": {"bold": True}, "fillColor": {"kind": "rgb", "hex": "#d9d9d9"}}. Ranges and everything else unchanged.
- famref/sheetdiff.py `_apply`: accepts only the object form {"kind":"rgb","hex":"#d9d9d9"} (hex case-insensitive, exact key set). The bare string forms were DROPPED on purpose: the live API rejects them, so a simulator that accepts them would hide this very defect. Strings and any other fill raise ValueError "cannot simulate formatCells" as before.
- Tests: tests/test_migrate_layout.py pins the exact emitted object; tests/test_sheetdiff.py has a new test (object form lower/upper hex simulates to heading; string, other hex, kind=theme, missing kind all raise) and two existing tests updated from the old string to the object.

## TDD evidence
After editing tests only, before the fix: `4 failed, 29 passed` (test_simulator_extras, test_out_of_range_format_and_copy_rows_raise_value_error_naming_the_sheet, test_simulator_heading_fill_is_the_color_object_only, test_glossary_becomes_the_v2_rendering; the last failing at tests/test_migrate_layout.py:82 on the format assertion). After the fix: 1 failed, 32 passed, the one failure being test_rebuild_equals_committed_out_layout (expected until rebuild). After rebuild, full suite green.

## Rebuild
`python3 -m famref.migrate_layout build`. Equality check (old from `git show HEAD:out/layout/NN...`, old string fill replaced by the object, compared to new): all 10 files equal, exactly 1 replacement in each (True x10). 09.base6.json now has one "#d9d9d9" object and no "D9D9D9". SUMMARY.md unchanged (not in git status, identical to pre-build copy).

## Expected read-back
docs/layout/expected-readback.json: no "fill"/"format" occurrences, not modified. Confirmed no change needed.

## Full suite
`python3 -m pytest -q -p no:cacheprovider`: 430 passed in 644.85s. Rounds 2-5 goldens green.

## Concerns
- The docs plan (docs/superpowers/plans/2026-12-14-reference-layout.md line 246) still shows the old string; left alone per "change nothing else".
- Commit used `git add -f` for out/layout.
