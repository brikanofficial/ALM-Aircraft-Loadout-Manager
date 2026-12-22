# ALM2 phase 2 report - scan, sheets, geometry check (2026-12-02)

Everything is under `_mod_dev/ALM2/`. Nothing was installed, nothing in StreamingAssets or in the ALM 1 trees was touched.

## What exists
| Path | What |
|---|---|
| `alm2/` | Python package, `python3 -m alm2 scan | build | check | report | render` |
| `FORMAT.md` | sheet format v2 revision 3 - the plugin's contract, with two complete sheets |
| `build/stations/*.json` | 429 sheets; `build/stations_index.json` lists all 539 aircraft |
| `build/scan/` | raw scan (aircraft, stores, layers) |
| `build/check/` | geometry result per aircraft |
| `build/report/` | `aircraft_summary.csv`, `conflicts.csv`, `airframe.csv`, `left_right.csv`, `stock_notes.csv`, `renders.csv`, `renders/01..30_*.png`, `looked_at/` |
| `overrides.json` | waived findings (one entry) |
| `additions/` | empty; entry format in FORMAT.md section 9 |
| `tests/` | 54 tests, all pass (`python3 -m unittest discover -s tests -t .`) |

## Scope read
- 98 layers (base game plus the enabled mods found on disk; list in `build/scan/layers.json`). 22 enabled `[LoadOrder]` entries have no folder on disk and are skipped; ALM 1 is deliberately left out (it is enabled, and its patches are not stock).
- 539 aircraft files; 481 have hardpoint systems; **429 get a sheet** (107 base game, 322 from mods). 110 have no stock store on any hardpoint (transports, tankers, drones, civil).
- 686 ammunition files referenced, 35 of them in no enabled layer (they belonged to removed mods): 20 loadout lines on 13 aircraft name such a file, and 63 further stations are never loaded because the game stops loading a weapon system at a missing file.

## Sheets
- 3,388 stations (2,471 pylon, 482 bay, 220 buoy, 145 tank, 70 pod); 2,134 in left/right pairs; 224 rows hold several alternative game stations of one pylon; 884 hardpoint stations that no stock loadout uses are not offered.
- 8,675 options + an Empty option per station, covering 10,174 stores: 1,070 options are `DateBased_` values kept whole with their year table; 123 exist only in nation-specific sections.
- Years of the 7,605 plain options: base game date 2,475, research 2,366, mod file's own date 409, research override 64, container from its rounds 176, stock loadout date 6, none 2,109 (tanks, racks, pods, generic loads).
- Icons by type for all but 12 options.
- 87 aircraft have a buoy pool. 418 sheets carry a researched takeoff limit from `research/limits.csv`; every sheet has the game's own empty mass and internal fuel with the key names.
- 3,711 stock loadouts are stored as presets.

## Geometry check (margin 0.05 m)
Options measured against the airframe: 8,675.

| Result | Options |
|---|---|
| clear | 6,818 |
| closer than 5 cm to something that is not their carrier | 276 |
| **airframe inside the store ("hit")** | **57 on 23 aircraft** (4 waived) |
| bay / buoy station, not measured | 1,468 |
| store has no model | 36 |
| aircraft model not found | 20 (ch_f-16, ch_f-16_mlu, rok_kf16) |

Stock placements that fail the airframe check (all reported, none changed): `swe_a32a` 14 (its stores are whole-loadout meshes spanning the aircraft), F/A-18E/F/EA-18G family 20 (AIM-120D3 on the fuselage corner stations sinks about 6 cm into the nacelle), `iaf_md500` 4 (TOW inside a launcher tube modeled as fixed airframe - waived in `overrides.json`), `fr_sa_342_gazelle` 3 (rockets inside a fixed pod), `mm_ab47j` 1, `spa_mirage_iii` 2, `wp_tu-22m2` 2, `spa_ef2000` 2, F-104 family 4, AV-8B+ 2, AH-1W 2, `usn_f-14b` 1. Lowest ground clearance: `fr_alouette_ii` tanks 0.19 m below the ground plane.

Store against store, neighboring stations: **3,165 conflict rows on 121 aircraft**; 2,706 are enforced (1,751 overlaps, 955 closer than the margin) on 93 aircraft; 459 are pairs that stock itself loads together and stay informative. Top examples (renders 01-30):
1. `usn_fa-18e` AGM-158C and the 610 gal tank on the same inner pylon, 0.38 m
2. `wp_mig-25rb` FAB-500 inside the 5,280 l belly tank, 0.38 m
3. `wp_su-27kub` `wp_as-27` against `wp_aa-10d`, 0.36 m
4. F-4 family: centerline 600 gal tank against the centerline MER, 0.35 m
5. `plaaf_h-6n`, `spa_mirage_iii`, CF-18 tank against CRV7 rack, AV-8B tank against LAU-10, Su-33 FAB-500 against `su_ss-n-22_air`, SH-60B tank against torpedo

Left/right: 220 stores offered on one side only (stock is asymmetric there), 13 pairs whose two sides measure differently.

## Renders I looked at
True conflicts (correct): F-14A forward Sparrow against forward Phoenix (same well); F/A-18E AGM-158C against tank; MiG-25RB bomb inside the belly tank; F-4E tank against MER.
Clean pairs (correct, visibly apart): A-6E two wing tanks; MiG-23MLA rocket pod and R-60; F/A-18A wing tank and fuselage Sparrow.
Airframe hits: `bw_ec_665_had-e` Mistral inside its launcher sub-model - this was a false alarm of the first rule and led to the "optional sub-model with most contact is the carrier" rule; `iaf_md500` TOW in a fixed tube - false alarm of the same kind, waived; `usn_fa-18f` AIM-120D3 - real, shallow.
Files: `build/report/renders/01, 02, 04`, `build/report/looked_at/*`.

## Corrections found on the way (worth keeping)
- A prefab node's own scale survives in the game unless the ini has a scale key: `usn_mk54_dc` and the TOW dummies are modeled in meters with a node scale of 1/67.2. Ignoring it made them 90 m long.
- `[Submodels]` lists sub-models by value, whatever the key is called (many mods use `Name=Name`).
- `HideWeaponsInsideSystem=True` reads as "always show" in the hardpoint code (`_alwaysDisplayWeaponsOnSystem = readValue("HideWeaponsInsideSystem", true)`); the sheet marks a bay from the key's presence or `OpenSystemAnimation`, as the game's own carriage rule does. Worth one in-game look in phase 4.

## Stock data the format cannot express per station
- **Loadout-wide keys** (kept verbatim in `presets[].extras`, not attached to options): `SalvoFireAmount` 241 presets, `SupplySystem_*` 213 (buddy tankers), `TransportCapacity` 132, `Fuel` 42, `EnableSensorSystems` 26, `AdditionalMass` 8, `AIRoleOverride` 5, `LockWingSweep` 3, plus ReadyUp/CoolDown times; `<Loadout>_SensorsToRemove` on 185 presets; 98 presets change a non-hardpoint weapon system (gun swapped or removed).
- **Sub-model visibility**: 2,270 hideable parts; the per-station rule reproduces stock exactly for 911, not for 1,359 (stock is inconsistent between loadouts). A stock preset should use its own `hide` list.
- 15 `store|Group` lines whose group has no positions (the game places nothing), 42 loadout sections not in `AvailableLoadouts`, 1 undefined `DateBased_` key.
- Stores whose mesh is a whole loadout (`swe_lp_*`) or both tip tanks in one mesh (`am_f104_tank`) cannot be mirrored or checked per side.

## Open questions for the plugin author
1. Custom loadout and loadout-wide keys: which preset's `extras` apply? Suggestion: start every custom loadout from a chosen stock preset and inherit its extras, sensors and other-system sections.
2. Conflicts that stock itself loads (`enforce: false`): allow silently, or show a mark?
3. Parts rule where `exact` is false: accept the majority rule, or always copy the base preset's `hide` list and only add the parts of stations the player fills?
4. Buoy pool: capacity is the sum of group positions (P-3C 84) but only 48 distinct points exist; and the number of buoy types is limited by the buoy stations unless the loader accepts in-memory stations - to be verified in the decompile by the plugin side.
5. A `DateBased_` option before its first entry year, or after a closing `None`: hide the option or show it as Empty? The sheet gives `year` / `until` for hiding.
6. Nation-only options (`nations`): filter by the unit's nation?
7. Station names: generated (`Left 3`) or the file's comment (`stock_name`) when present?
8. Margin: 0.05 m gives 955 clearance-only rows; if that grays out too much, rerun with a smaller `--margin`.
9. `plugin/FORMAT_REQUESTS.md` did not exist when this run ended.

## Not done
- `additions/` merge step (phase 5), `install` command (phase 4).
- Review of the 276 "close" and the remaining 53 "hit" rows by a person; only one waiver is entered.
