# REPORT_358: the mesh cache notices game updates by itself; refresh after the 12-04 update; rebuild

State: done. Nothing installed, `plugin/dist` and the plugin source untouched, TASK_352 work not used, `overrides.json` unchanged.

- **Sheets:** `_mod_dev/ALM2/build/stations`, 456 sheets, format revision 10 (no format change).
  - Manifest (`LC_ALL=C sha256sum *.json | sha256sum`): `ab0e54b35604103ec6f2b4c21e57d60ac89276edb5840732cdd6b3d90c8c039a`.
  - Base: `e9083a66...` (the installed 3.4.13 set). A second full build gives the same bytes, sheets and build-wide files.
  - Baselines in the device home: `~/alm358/stations_before`, `~/alm358/build_before`, `~/alm358/orig` (code), `~/alm358/base2_old` (12-02 base cache), `~/alm358/stations_b1` (result).
- **Changed sheets: 8.** 5 from the game update (all base-game F/A-18s), 3 from step results that were already stale before this task.
- **Tests:** generator 154 OK (12 new). Plugin xUnit 234 OK on the new sheets, also with the real-mesh fixtures of TASK_356, and with no sheets. Built into `~/alm358/tbin`.

## 1. How the cache notices changes now

Each entry in `build/cache/mesh/*.npz` now carries a `meta` record: `src`, `h`, `path`, `prev` (`alm2/mesh.py`).

- **Base-game prefabs** are stamped with the size + mtime of `resources.assets`, `resources.assets.resS` (where the vertex data is) and `globalgamemanagers` (the Resources container).
  - An entry stamped for other files is extracted again from the game on its next use and rewritten in place. That happens after a game update, and for every entry written before TASK_358 (they have no stamp).
  - `prev` records which children changed (`added` / `removed` / `changed`).
  - Re-extracting all 230 cached prefabs takes about 75 s.
  - `resources_index.txt` and `mesh_readable.json` use the same stamp.
- **Mod `.obj` entries** were already keyed by the file's size + mtime (in the file name). They now also carry the hashes.
- **`h` = one geometry hash per child**: float32 vertices, triangles and node scale, exactly as stored. `Models.hashes(path)` reads them without loading the arrays.
- **New command `python3 -m alm2 meshes [--budget]`** refreshes every cached base prefab at once and lists the changed ones. It is resumable.

**Fixing the cache alone was not enough.** The cached step results (check, parts, counts, contacts, bays, strips) are kept while their signature holds, and the signatures hashed only ini data. A changed mesh under the same path therefore left those results, and the sheets built from them, stale.

- `alm2/meshsig.py` now adds a geometry element to all six signatures: one hash per model the step reads. Those are the aircraft prefab (all children), the prefabs that measured sub-models borrow a mesh from (as `geo.assemble` does), and the mesh each listed store hangs, plus its round (as `geo.store_mesh` does).
- So that 456 sheets of cached results stay valid, only hashes that differ from `alm2/data/mesh_baseline.json` enter the signature.
  - That file holds 803 references. It is the geometry the existing results were measured with: the 12-02 base cache and the mod meshes as cached. `tools/mesh_baseline.py` wrote it.
  - Unchanged models keep their old signatures byte for byte. A changed model, or one changed back, changes the signatures of exactly the aircraft that read it.
- Check: right after the refresh, every result on every sheet still matched except those of the 5 base F/A-18s. Three other check results were stale already (section 3b).
- Not covered: a split record's donor mesh. That is another aircraft's base prefab, which only matters for unreadable meshes. None changed.

**Side fix (`scan.step_sheet_path`, `build/stations_merge/`).** The steps read `build/stations`, but `build` merges their results into the sheet *before* `apply_unarmed` strips it (TASK_356).

- So any full-scope run of `check` / `contacts` / `counts` / `strips` would have re-measured the stripped ara_s-61t sheet, and build would then have marked it stale. Its strips, check, contacts and counts signatures already disagreed.
- `build` now keeps the sheet as it was merged in `build/stations_merge/ara_s-61t.json`, with the `final_sha1` of the final sheet, and the steps measure that one.
- The ara_s-61t sheet is unchanged.

## 2. What the 12-04 game update changed

| cache | entries | changed |
|---|---|---|
| base-game prefabs (`base2_*`) | 230 | **1**: `aircraft/usn_fa-18/usn_fa-18`. All 79 children got new hashes. 229 re-stamped (identical geometry). |

The F/A-18 model was rebuilt:
- body LOD0: 5116 -> 5844 triangles
- `usn_fa-18_inner_pylon` / `outter_pylon`: 192 -> 416 triangles (LOD0) and 360 (LOD1)
- canopy, glass, elevators and other parts moved by up to 0.0037 units (0.25 m) in mesh space
- tiny node-scale changes

The stale 12-02 entry is in `_to_delete/mesh_cache_358/`, with the old `resources_index.txt` and `mesh_readable.json`. The 106 readability answers were carried over, because the stamp files are the same.

Mod meshes: only Euromod - Main Pack's `weapons.obj` changed since the cache was filled. That was a mod update on 2026-12-05 14:56, not the game update:
- 8 Meteor children were added.
- `eu_laser` moved by 2e-6 units (0.13 mm).
- No store on any sheet hangs a changed child, so nothing changed from it.

## 3. Changed sheets (8)

Common to all eight:
- No conflict, block, clear, part rule (`mode` / `default` / `shown_when` / `hidden_when`), preset, offered flag, note or station changed.
- `parts_check` and `stations_hash` are unchanged.

### 3a. The game update: the five base-game F/A-18s

Every geometry step was re-run for them.

**What changed in all five:**
- **Split records** of `Inner_Wing_Pylon` and `Outer_Wing_Pylon`:
  - LOD0: 192 -> 416 triangles (halves 96/96 -> 208/208).
  - LOD1: 192 -> 360 triangles (halves 96/96 -> 180/180).
  - New half centres and sizes. `readable` false and `gpu_readback` true are unchanged.
  - The records now equal the asset exactly. The real-mesh fixtures (`~/alm356/realmesh`) give 416 / 360 triangles.
- **Geometry facts** (`geometry.airframe` and the count entries' `geometry`): status and gaps, listed below.
- **Rule basis text only** on rails, racks and pylons: the "one-sided part ... the other wing's stores do not show it" note appears or disappears.
  - With the new pylons, the derivation proposes and drops other-wing entries differently.
  - The resulting rules are identical.
  - In `build/parts_validation.json` this shows as changed `wrong_wing` / `internal_or_gap` lists.

**Status changes per sheet:**

| sheet | airframe status changes | gaps changed |
|---|---|---|
| usn_fa-18a | L1 / R1 AIM-7F **hit** (14.3 / 9.3 cm into the old fuselage) -> ok; L4 / R4 AIM-9L **hit** (4.5 cm) -> ok. The strip scale also changed: px_per_m 81.82 -> 83.29 (the new model's extent). | 12 (max 1.8 cm) |
| raaf_fa-18a | L1 / R1 AIM-120B close -> ok (now 9.1 cm off the new fuselage: a stock modelling gap); L4 / R4 AIM-9M ok -> close (4.4 cm) | 13 (max 2.4 cm) |
| raaf_fa-18a_2011 | L1 / R1 AIM-120C-5 close -> ok (9.1 cm gap); L4 / R4 AIM-132 ok -> close (4.4 cm) | 18 (max 2.4 cm) |
| rcaf_cf-18 | L1 Pave Spike (2 options) close -> ok (5.1 cm); L6 / R6 AIM-9L ok -> close (5.5 cm) | 9 (max 5.2 cm) |
| rcaf_ef-188b | L6 / R6 AIM-9L ok -> close (5.5 cm) | 8 (max 5.3 cm) |

`hit` and `close` are reported only (FORMAT 7: a warning mark at most), so nothing becomes blocked or offered differently.

### 3b. Not the game update: three check results that were already stale

These are fr_sa-319, gre_ab212 and gre_hu_16b.
- Their check results predated the side split of their pylons: TASK_353 (gre_*) and TASK_354 (fr_sa-319).
- `build` does not flag stale check results, so nobody noticed.
- After re-measuring, only `geometry.airframe[].carrier_part` changed: it now names the half (`Pylons` -> `Pylons#L` / `Pylons#R`, `ASM_Pylons#L`, `Pylon_1#L` ...), as on every other split sheet.
- 2, 8 and 12 rows.

## 4. Things to know

1. **Pending mod update, not scanned.** The last `scan` ran on 12-05 09:29. Euromod - Main Pack updated at 14:56.
   - `fr_meteor`, `mr_gripen_meteor` and `spa_meteor` are now 36-byte `#!alias ammunition/mbda_meteor.ini` files. The Meteor model is in `weapons.obj` (`eu_missile_meteor`, launch mesh `eu_canister_meteor`).
   - Euromod's priority 7 beats French Air Force (21), Swedish Armed Forces (65) and Spanish Navy Mod (86), so the game now uses Euromod's Meteor.
   - A `scan` plus the steps would change the Meteor on 12 sheets: 8 Rafales, rok_kf21, mr_gripen_jas39c / e, spa_ef2000.
   - Euromod-Dutch Navy (a vessel) and DCM Buildings (`_info.ini` only) also changed. They do not affect the sheets.
   - Not done here, so the diff stays limited to the game update.
2. Integration copies the 8 changed sheets. `build/stations_merge/` is generator-internal and must **not** be installed.
3. Each build process now also opens the layers, for the geometry hashes: about 6 s extra per process. The hashes themselves are memoised and cost nothing measurable per sheet.
4. Untouched cache leftovers:
   - `base_*` / `obj_*`: the format-1 cache, unused since 12-02.
   - 4 `obj2_*` files: older versions of re-published Euromod .obj files.
   - They are harmless and can be moved to `_to_delete` if wanted.

## Files

- **Generator:**
  - `alm2/mesh.py` (stamps, hashes, `entry` / `refresh` / `hashes`)
  - `alm2/meshsig.py` (new)
  - `alm2/data/mesh_baseline.json` (new)
  - `alm2/check.py`, `parts.py`, `counts.py`, `contacts.py`, `bays.py`, `strip.py` (signature element, `step_sheet_path`)
  - `alm2/scan.py` (`step_sheet_path`), `alm2/build.py` (`build/stations_merge`), `alm2/cli.py` (`meshes`)
  - `tools/mesh_baseline.py` (new)
  - `tests/test_mesh_cache_358.py` (new: 12 tests covering stamp, re-extraction, change record, unstamped entries, refresh, index, obj edits, legacy obj hashes, signature references, unchanged-signature identity, signature changes per changed model, unarmed step sheet)
- **Docs:** `FORMAT.md` (section 10 bullet; 1b note), `PROGRESS.md`.
- **Scripts (device home):** `~/alm358/scripts` (`survey_base` / `survey_obj` / `cmp_*` surveys, `verify_sigs`, `pbuild` / `runq` / `fold`, `semdiff`); `~/alm358/semdiff.json`.
