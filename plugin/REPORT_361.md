# REPORT_361: rack research in the operators' own languages, then rebuild

State: done. Nothing installed, `plugin/dist` and `~/alm2build` untouched, the project's `build/` untouched, version not bumped. Plugin code unchanged.

**Outputs (device home)**
- Sheets: `~/alm361/build/stations` (link `~/alm361/stations`), 456 sheets, revision 11. Manifest (`LC_ALL=C sha256sum *.json | sha256sum`): `46cc621f438c3634c020e84bb618ead15c96119beee5c4f5e46082cd0172417a`. A second rebuild of the 55 research-touched aircraft gives the same bytes.
- Diff against REPORT_359's sheets (`~/alm359/stations`): `~/alm361/CHANGES.txt`, `~/alm361/diff361.json`.
- Baselines: `~/alm361/orig` (research JSON / MD, rackrules.py, counts.py, FORMAT.md, code tar); `research/rack_research.task360.json` (the TASK_360 file, for diffing).
- Research: `research/rack_research.json` (same schema + `language`, `translation`, `draw_as`, rack `kind` / `game_part` / `families`), `research/RACK_RESEARCH.md` (new TASK_361 section with every source, language and translation; all tables regenerated with draw-as / status / language columns).

## Research
- 162 pylon entries on 52 aircraft updated; `assumed` entries 141 on 48 aircraft -> 89 on 30.
- Confirmed (assumed -> sourced): 57 - Spanish 15 (Pucará, Spanish AV-8B+ BRU-42/BRU-70, Spanish EF-18 C-VER), Russian 12 (J-11 / J-11A via the Su-27SK), French + Indonesian 12 (export Rafale AT-730), French 6 (Rafale), Japanese 5 (F-1), English 7 (USMC AV-8B NAVAIR, J-8II GDJ-4).
- Rules changed: 26 entries (Spanish 10, Spanish + French 6, Japanese 5, Russian 4, French 1) on 13 aircraft; plus the per-mass rule on the three Su-24s.
- Still assumed: 89 - Chinese 34 (H-6 family, J-16, J-15T), Russian-analogy 8 (J-11B family twin 500 kg), RAAF Hornets 10, Chile 9, Argentine A-4 wing / A-4Q TER 6, Italian AV-8B+ 4, Spanish Mirage IIIEE 3, F-4C inboard TER 2, F1 twin 500 kg 2, F-5E 3, Kurnass outboard MER 2, SH-5 inner 2, Taifun 2, USAF F-4D SWA 2.
- Key findings:
  - **JASDF F-1 (ja):** FER four-store rack on the centreline, DER two-store racks on all four wing hardpoints, 500 lb bombs only (12 Mk 82); JM117 / CBU-87 one per hardpoint. These are the model's own `Mk82_Center` / `Mk82_Wing` groups, so the case is resolved.
  - **Argentina (es):** FAA A-4C centreline TER (official FAA history); FAA owned A-4 MERs; the Navy A-4Q carried four Mk 82 on a centreline multiple rack (six possible); the C-130H TC-68 "Hércules bombardero" carried an A-4 MER with six 250 kg bombs under each wing. The base-game C-130 is that aircraft (its ini says so), so its MER is restored. Dagger: centreline bomb carrier (Nafgan) confirmed; Pucará: 12 x 125 kg over three ejector pylons, six on the ventral one.
  - **Mirages (fr, es):** the French Mirage 5F RPK carries 4 x 250 kg (TASK_360 had the Israeli 2-bomb BZ). The Chilean Mirage 50C were ex-French Mirage 5F. The Mirage III centreline took one or two 400 kg bombs in tandem.
  - **Russia (ru):** MBD3-U6-68 takes six bombs up to 250 kg; FAB-500 go two to an MBD3-U2 holder. The Su-27SK (licence-built as the J-11) carried 16 FAB-500 and 38 OFAB-100 on 10 points.
  - **China (zh):** no Chinese source names a multiple rack for the H-6K, J-16, J-15T or J-11B (Sina gives 36 x 250 kg for the H-6, no rack).
  - **Hebrew / Korean / Chilean F-5:** nothing usable found.

## Code (rules the research needed; FORMAT.md 3e updated)
- `alm2/rackrules.py`:
  - `draw_as` per pylon (`drawn_kind`): a researched rack counts as the kind of the part the model draws.
  - A TER / MER kind holds at most 3 / 6.
  - `allowed()` adds `by_rack` = [capacity, max_store_kg, families].
  - New `kind_cap(spec, mass, family)`: per-rack capacity by store mass and by the rack's `families`.
- `alm2/counts.py` `Solver.candidates`: uses `kind_cap` in place of kind capacity + kind store limit.
- No other aircraft is affected: checked by comparing old and new `allowed()` on every unaffected research pylon.

## Sheets changed (16) - options +44 / -6
- Stock options, presets, `stations_hash` and revision are unchanged in every changed sheet, and every stock count is still offered.
- **Added:**
  - jasdf_f-1: centre Mk 82 x2 / x3 (FER). CBU-24 and M117 stay single.
  - usaf_c-130: Mk 82 x2-5 on the MER, both wings; x1 now on the MER (carriage pylon -> MER).
  - ara_a-4p / ara_a-4q: centre Mk 82 x4-6 MER.
  - arg_a-4p_new / arg_a-4q_new: centre Mk 82 x2-5 and Mk 83 x2-3 on the model's MER (2 new `rack_cap_tolerance` notes each).
  - ch_mirage_v_pantera / vc / vfc: Mk 82 x2 on the wing TERs and centre TER, BME-330 x2 centre.
  - fr_mirage_iii: centre Mk 82 x2.
  - ara_dagger: centre Mk 82 x2 (TER stands in for the Nafgan).
  - plaaf_j-11: FAB-500 x1 on the twin holder (L4 / R2).
  - plaaf_j-11 / j-11a: the two `stock_over_max_kg` notes are gone (MBD3-U2T is rated 500 kg).
- **Removed:** wp_su-24a / m / km FAB-500 x3 on W1S1 / W1S4 (Russian sources: two per holder).

## Tests
- Generator: **187 OK** (21 modules, `ALM2_BUILD=~/alm361/build`).
  - New: `tests/test_rack_research_361.py` (9).
  - Adapted in `test_rack_counts_359`: the `allowed()` result now has `by_rack`; Chilean Mirage x2 is back on the TER.
- Plugin: **247 OK** three ways: no sheets, `ALM2_STATIONS=~/alm361/build/stations`, and the installed sheets. Test DLL built into `~/alm361/tbin`.
- Build fixpoint: counts and contacts are not stale, and no sheet has a `*_stale` note.
- Note: one early subset build ran with an empty list and rebuilt a few sheets alphabetically before `ara_*` inside `~/alm361`. They were verified byte-identical, and the build script now refuses an empty list.

## Open questions for the lead
1. **Chile:** the model's TER now draws the French RPK / 4-bomb launcher (x2 offered). The airframes are ex-French 5F, but no Chile-specific carrier source was found. Keep?
2. **A-4Q centreline TER:** no Argentine Navy source; kept as a listed rack, as stock.
3. **J-11 FAB-500 x1:** now offered on one station of the twin holder (the direct single floats).
4. **C-130:** the sheet id stays `usaf_c-130`; the research marks the operator as the Argentine TC-68.
5. Chinese racks (H-6, J-16 / J-15T, J-11B), RAAF and Italian Harrier racks remain assumed. A Chinese defence-press or manual source would be needed.
