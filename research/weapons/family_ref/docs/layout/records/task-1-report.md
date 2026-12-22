# Task 1 report: Layout rendering

## Implemented
famref/layout.py: Layout, V1, V2, Rendered, render_page, page_row_number, guidance_order, render_glossary, GLOSSARY_V2_COLUMNS. Pure, no I/O. Escaping reuses famref.links._escape.
Choices beyond the brief:
- guidance_order takes an optional third argument `wanted` (values the caller asks about, appended A-Z when absent from the tab).
- render_page raises ValueError for a page whose first row is not a heading, and for V2 without a link. page_row_number raises on the same, and IndexError out of range.
- Rendered.cells for gap/link rows are padded to 11 cells with None. Group rows are 5 cells (label + 4 None). Empty strings in Glossary cells become None.
- Groups with no members are omitted. A family's duplicate types are deduped. Sort ties break by row index (stable).
- V1 Glossary Family cell is link markdown if family_link returns a URL, else plain text (no family_link means plain).

## TDD
RED: `python3 -m pytest tests/test_layout.py -q -p no:cacheprovider` -> ModuleNotFoundError: No module named 'famref.layout' (collection error).
GREEN: same command -> 14 passed.
Full suite: `python3 -m pytest -q -p no:cacheprovider` -> 383 passed in 585.72s.

## Files
famref/layout.py (new), tests/test_layout.py (new). Commit "Layout V1/V2 rendering for pages and Glossaries" on branch layout.

## Self-review
Covers review focus 2 (plain-text family), 3 (single variant no gap, non-heading start raises), 5 (unknown guidance group kept). Multi-guidance repeats tested. No changes to rounds 2-5 code.

## Concerns
None.
