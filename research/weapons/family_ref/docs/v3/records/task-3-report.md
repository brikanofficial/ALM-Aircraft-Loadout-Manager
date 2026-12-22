# Task 3 report: Specifications rows and option lists

## Implemented
`famref/specs.py`: SpecData, SpecRow, load_spec_data, cell_value, block_stores, option_list, spec_rows.
- Active list = precedence.active_list (1-based); null falls back to the list where ALM 3853685923 is enabled. Only enabled entries count, duplicates once at first enabled position, base last.
- ALM usage from the ALM copy enabled in the active list.
- Aliases per rulings (recursive to depth 5, loops/self-alias/missing target = unresolved).
- Empty files, "not found" rows, markers, duplicate keys (last value wins, first position) per rulings.
- option_list: all files including disabled sources and alias-resolved keys; output ordered by group (General, Sensor data, Physics, Warhead, Guidance, Flight profile, Seeker), first-seen within group.
- Rule format when non-null (brief gives none): "top_wins" or "bottom_wins"; documented in the module.

## Tests / TDD
tests/test_specs.py, 21 tests. Written first; the first run failed on import (module missing). After implementing, 7 failed; 6 were test-helper/expectation mistakes (helper omitted ALM from the load order; alias option order), 1 was the real-data test (below). All 21 pass. Full suite: 459 passed (9m42s).

## Files
famref/specs.py, tests/test_specs.py (new, committed on branch specs).

## Real data
- 113 enabled sources in the active list, 502 options over all stores, 1907 rows for all 1817 stores.
- Aliases among enabled files: 187 resolved cleanly, 43 resolved with "target copy unconfirmed", 1 unresolved (target not found in configs).
- 1 "not found" row, 5 "(no gameplay values)" rows.
- Correction to the task text: only usn_mk54_air has three enabled copies (Euromod - Main Pack, US Naval Aviation, Euromod-South Korea Navy), all marked "✓ 15 aircraft (copy unconfirmed)". usn_mk46_5_air has one enabled source (Euromod - Main Pack) and usn_mk46_mod5_air only the base file, both "✓ 67 aircraft". The real-data test asserts this.

## Self-review
- Alias B wording follows the literal ruling: "X (alias of T); target copy unconfirmed" and "X (alias of T) (alias target not found)".
- If a store has two files from one source, both get rows and count as separate copies.
- Rows for stores with zero enabled files but a disabled file show "not found".

## Concerns
- Non-null rule values are my own choice (top_wins/bottom_wins); Task 2 or later may need to align.
- Brief's three-copy claim for mk46 stores was inaccurate (see above).

## Fix note
Rule names changed to the plan's "first_enabled_wins" (lowest enabled position wins, Mod1 on top) and "last_enabled_wins" (highest position wins); base last either way. Module docstring and tests updated; concern 2 is resolved. tests/test_specs.py: 21 passed.
