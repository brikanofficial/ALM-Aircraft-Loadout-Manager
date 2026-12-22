# REPORT_359: every bomb rack at its full count; research rules for racks per nation and pylon weight limits

State: done, with research/rack_research.json (TASK_360) applied under the lead's decisions of 2026-12-06. Nothing is installed,
`plugin/dist` is untouched and the version is not bumped.

**Outputs (device home)**
- Sheets: `~/alm359/stations` = `_mod_dev/ALM2/build/stations`.
  - 456 sheets, format revision 11.
  - Manifest (`LC_ALL=C sha256sum *.json | sha256sum`): `6c0e5fc9a16ba1765b484dd9e3abd755e75102e9ee345e66895b98cd8376a300`.
  - A rebuild of a subset gives the same bytes.
- Diff list (86 sheets): `~/alm359/CHANGES.txt`. Per-aircraft detail: `~/alm359/diff359.json`.
- DLL: `~/alm359/bin/AircraftLoadoutManager.dll`, sha256 `6d90ea95a96e555d...`, 0 warnings.
- Baselines: `~/alm359/stations_before` (the installed set, `31a03900`), `~/alm359/build_before`, `~/alm359/orig` (code tars).

## What changed

**Step 1: count expansion (new module `alm2/rackrules.py`, plus `counts`, `racks`)**
- A pylon's bomb racks are the stock bomb options of the station and its mirror that use a rack:
  - TER holds 3;
  - MER holds 6;
  - any other rack holds its group or container size.
  - Missile and rocket launchers do not count.
- Every bomb (stepper) family on such a pylon now has `cap` = what the racks hold. The cap never drops below a stock count.
- A family with no rack of its own on the pylon uses the pylon's racks.
- AV-8B+ rack positions: every bomb family gets x2 (the shoulders) and x3 (all positions). The counts step measures these on the positions' own points.
- Every generated arrangement goes through the existing checks:
  - geometry: airframe, gear, floating, self-overlap;
  - `contacts`;
  - clears, with the revision-10 stock-pair exemption.
- Fix: a base-game TER or MER is never placed next to the aircraft's own rack model of the same kind. This was found on the F-4D centreline, where M117 x5/x6 on a base-game MER would have shown two MERs.
- Unchanged against the installed set: presets, stock options and `stations_hash` (saved loadouts still load).
  - Every stock count is still offered.
  - Stock presets show the same parts.

**Step 2: research support (FORMAT.md section 3e)**
- Applied per pylon:
  - allowed racks, with the rack kind taken from the id or name (BRU-3A counts as a "multiple ejector rack", so MER);
  - capacity;
  - per-rack-station `max_store_kg`;
  - pylon `max_kg`;
  - the single-store rule (direct / rack / adapter);
  - `adapter_with_aim9`.
- Weight limits:
  - They apply to generated loads only, with a 5 % tolerance.
  - A count that a stock loadout uses is never removed.
  - If every version is over the limit, the count is not offered (`max_kg`).
  - If only some versions are over, the entry lists them in `over_max_kg`, and the plugin refuses those versions with "xN <label> is over this pylon's weight limit".
- New sheet notes:
  - `rack_cap_tolerance`: 50, a generated load that passes only because of the tolerance;
  - `stock_over_max_kg`: 68, report only (examples: Spanish EF-18 Taurus 1,230 kg against 1,179 kg; CF-18 / RAAF / USN F/A-18 stock MER loads; CP-140 GBU-24);
  - `rack_research_missing`: 4 sheets (fr_m2kd_rmv, fr_rafale_b_l / c_l / m_l). Aircraft in the research file's `_excluded` list (Tornado MW-1) get no note.
- Count-entry `clears` that name a count that is not offered are now dropped (`build.prune_dead_clears`). Four sheets had them: jasdf_f-1, swe_a32a, wp_su-24m, wp_su-24km.

## Options added and dropped (against the installed set)
- **Added:** 173 offered options on 33 aircraft.
  - usn_a-7e +32
  - spa_av-8b_plus +14
  - usn_a-6e +14
  - iriaf_f-4e +10
  - usmc_av-8b+ +10 (Rockeye and GBU-12 x2 / x3 on the TER)
  - mm_av-8b_plus +8
  - plaaf_j-16 +6, plan_j-15t +6
  - ran_a-4g +6
  - swe_a32a +6
  - usn_f-4j +4 (Mk 83 x2 / x3 inboard)
  - Su-24 family +4 each
  - spa_f-18a / m +4 each
- **Generated but not offered:** 275.
  - floating 158 (mostly base-game MERs on A-4 wing pylons and JASDF F-1 TER / MER);
  - self-overlap 52;
  - research weight 34;
  - contacts 17;
  - gear 8;
  - hit 6.
- **Previously offered, now gone:** 59, by research rule 4 (rack not documented for that operator):
  - CF-18 generated MER counts: 9;
  - C-130 MER: 8;
  - CP-140 / EP-140B TER: 6 / 4;
  - Mirage 5 (Swiss) TER x2: 4 each;
  - Dagger: 5;
  - Mirage III: 3, plus 2 on the Spanish one;
  - Argentine A-4 MER x4 / x5: 2 each;
  - F1 SAMP T21 x2 / x3: the 345 kg bomb is over the 250 kg CLB4 / AUF2 station limit.
- **Previously offered, now not offered:** 19.
  - B-52D M117 x3 (MER only, hits);
  - F-4D / IRIAF F-4D / F-4C centreline x3 (MER only, hits);
  - J-11 / J-11A FAB-100 x3, and J-11 FAB-500 x1 (the direct single floats and the MBD3 is rated 250 kg), so FAB-500 on that pylon starts at stock x2;
  - JASDF F-1 centre x2 / x3 (its own racks are `other` groups; research says TER / MER);
  - Argentine A-4 x2 / x3 (the base-game TER floats).

## Research applied
- 96 aircraft and 308 pylons:
  - single store: 264 direct, 44 on a rack;
  - 128 `max_kg` caps.
- USN F-4J inboard: one store is now direct (NATOPS chart), x2-3 on the TER.
- `adapter_with_aim9`:
  - true on USAF F-4E / F-4D (4 pylons): the x1 adapter alternative stays;
  - false on ROK / Greek / IRIAF / Kurnass / Spanish F-4 and USN F-4J (14 pylons): no adapter, so one store stays direct when AIM-9s are loaded.
- "Assumed" entries are used as given: 152 pylon entries on 53 aircraft.
  - H-6 family 6 each; J-11 / J-11A / J-16 6 each; jasdf_f-1 5; raaf_fa-18a ×2 5; J-15T / SH-5 4; AV-8B family 4 each; spa_f-18a / m 4; Mirage 5 ×3 3; Pucará 3; J-10A / C 3.
  - The rest have 1-2 each.
  - Full list: `~/alm359/diff359.json` and the RACK_RESEARCH notes.

## Not done or limited (decisions for the lead)
1. **F-4E TER directly on the MAU-12** cannot be shown. The base-game TER placed at the station point hangs 0.13 m below the MAU-12 and fails the floating check, and the model's own TER sits on the adapter. On all six models the TER therefore stays as the model shows it, with or without AIM-9s. The code path is in place: the `{rack: TER}` part conditions are dropped on those pylons, and every entry and preset shows the same parts as before.
2. **Kurnass "max 2 on the TER while an AIM-9 is loaded"** was not applied. The stock Default / Strike / SEAD presets carry 3 on the TER together with both Sidewinders, and the Kurnass has no generated TER x3.
3. **Rule 4 against how the model draws the rack:**
   - JASDF F-1 draws its racks as `other` groups;
   - Mirage 5 draws TERs where research says RPK / CL4;
   - so the model's own racks generate nothing beyond stock there.

## Tests
- Generator: **178 OK**.
  - New: `tests/test_rack_counts_359.py` (12).
  - `golden.json` regenerated; only caps changed.
  - `test_carriage_352`: the F-4J single is now direct.
- Plugin: **247 OK**, run three ways: with no sheets, with the new sheets (`ALM2_STATIONS=~/alm359/stations`) and with the installed sheets.
  - New: `RackCount359Tests` (3).
  - Adapted: the RackCarriageTests F-4J test.

## Check in game
1. **A-7E / A-6E:** step through Mk 82 / Mk 83 / Rockeye 1 → 6. Check the TER, then the MER, and that nothing floats.
2. **AV-8B+:** Rockeye and GBU-12 x2 / x3 on the TER, with the model's TER shown.
3. **F-4J inboard:** Mk 83 x1 sits directly on the adapter; x2 / x3 go on the TER.
4. **USAF F-4E:** x1 moves to the adapter when AIM-9s are loaded. Greek / ROK / IRIAF F-4E: x1 stays direct.
5. **Weight limit:** a heavy version at a capped count is refused, and the status line names the weight limit.
6. **Removed counts:** CF-18 MER x4 / x5, Mirage 5 TER x2 and C-130 MER are gone; their stock loadouts still load.
