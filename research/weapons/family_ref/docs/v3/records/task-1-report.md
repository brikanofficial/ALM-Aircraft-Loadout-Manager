# Task 1 report: game-data snapshot to committed JSON

Status: DONE_WITH_CONCERNS

## Implemented
`famref/specs_snapshot.py`: `load_order`, `parse_ini`, `store_files`, `alm_usage`, `write_data`, CLI
`python3 -m famref.specs_snapshot build SNAPSHOT_DIR [OUT_DIR]`. Extras: `mod_name`, `alias_target`.
- Files read as UTF-8 `errors="replace"`, `\r` stripped. Values lose `// comments`; text kept verbatim.
- `parse_ini` returns sections in file order (labelled General/Sensor data/Physics/Warhead; Guidance split at
  `#...Flight Profile...` / `#...Seeker...` comment lines into Guidance/Flight profile/Seeker; other sections keep raw
  names; sections without any key=value are dropped). Exclusions are applied in `store_files`, not `parse_ini`.
- Mod name: `Name=` under `[Language_en]` (first `Name=` otherwise), whitespace stripped. Base = "Sea Power (base game)".
- Order of entries per store: base, then mod folders sorted by folder name.
- `alm_usage.json` is `{"<copy>": {store: count}}` for both copies (749 stores each); `alm_usage(stations_dir)` takes one copy.

## TDD
RED: `python3 -m pytest -q -p no:cacheprovider tests/test_specs_snapshot.py` -> ImportError: cannot import name 'specs_snapshot'.
GREEN: same command -> 8 passed. Full suite: 437 passed in 618 s.
Tests: two load-order lists, group split, exclusions, comment stripping, three-mod store, alm count, write_data round trip,
alias-only file. Fixtures (small cut-downs of real files) under `tests/fixtures/specs/`.

## Data (data/specs)
- configs.json 3,766,331 bytes; alm_usage.json 33,025; load_order.json 16,795. All well under 10 MB.
- 1,817 store ids, 2,032 entries; 207 ids defined in more than one place (6 in three or more).
- 60 mod folders contribute ammunition (115 mod folders in snapshot).
- Load order lists: 121 and 116 entries.

## Findings that differ from the brief
1. The second load-order list is NOT in `[LoadOrder]`; it is in `[LoadOrderProfile_Main]` (line 257). `load_order`
   reads every section whose name starts with `LoadOrder`, starting a new list at each `Mod1Directory`. Task 3 should
   know which list is the active one (the first, `[LoadOrder]`, is presumably active; the profile is a saved copy).
2. 320 files carry a `#!alias ammunition/<x>.ini` line; 24 are pure alias stubs with no sections (the game reads the
   target). Entries record `"alias": "<target store id>"` (groups empty for stubs); resolution against the load order is
   left to Task 3. Five base files (usmc_quad_tow, usn_lau-117, usn_lau-118, usn_mer, usn_ter) are "REQUIRES REMOVAL"
   stubs with no groups and no alias.
3. Only one mod name has odd shape: the local ALM folder name equals its source_id fallback ("Aircraft Loadout Manager")
   because it has an `_info.ini` Name equal to its folder name; fine.

## Self-review
Diff limited to the new module, test, fixtures and data. No snapshot file modified. Edge cases: duplicate sections merge
by label; `//` only counts as a comment at start or after whitespace (so values like URLs survive).

## Concerns
- Alias handling (item 2) and which load-order list is active (item 1) are decisions for Task 3.
- Memory facts: none new.
