# Task 4 report: Layout V3 rendering

## Implemented (famref/layout.py, additions only)
- V3_HEADER, OPERATOR_HEADER, render_page_v3, grid_v3, page_row_number_v3.
- Rendered gained an optional field `also` (default ()), holding model indexes folded into a heading (codeless designer rows). V1/V2 output unchanged.
- Rulings 1-8 followed. Every row padded to max(11, 3+len(options)). Store-row marker is passed through verbatim (blank = "").
- Store rows are only requested from `specs` when block_stores(block) is non-empty.

## Tests (tests/test_layout_v3.py, 11 tests)
Written first; the first run failed at import (names missing). After implementing, one test failed (marker None vs "") and was resolved by passing the marker verbatim. Final: 11 passed; full suite 470 passed (9:23). V2 golden tests green.

## Files
famref/layout.py, tests/test_layout_v3.py. Commit "Layout V3 rendering".

## Self-review / concerns
- Blank marker is "" (not None) in store rows; a later live-vs-model grid comparison must treat "" and None alike or normalize.
- Group label text is the option list's group string as given.
- A heading with a mid-block `designer` row preceding a non-designer row is fine; a heading-row (heading=True) is never itself treated as designer.

## Fix note
Store rows now map every blank text cell ("" or None) to None (marker, source, store, values), since the sheet API refuses "" and reads empty cells as null. Added test_blank_store_text_cells_render_none and changed the earlier marker assertion to None. Other rendered cells already used None (heading and operator cells go through _blank_to_none / page_cells). The earlier concern about "" vs None is resolved. tests/test_layout_v3.py and test_layout.py pass (29).
