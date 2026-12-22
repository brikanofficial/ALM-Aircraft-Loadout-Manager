# REPORT_367: Singapore Hunter FGA.74S extra hardpoints (prototype, nothing installed)

## Progress note (resume here)
- 2026-12-06: **done**. Research, design, prototype, tests and this report are finished. Nothing was installed. The project's `plugin/src`, `plugin/dist`, `build/` and the installed mod were not touched; no Hunter pack file was copied or changed.
- Work folder: `~/alm367` (device VM).
  - `plugin/`: branch copy of `plugin/src` + `tests`.
  - `build.sh`: builds into `~/alm367/out`.
  - `scripts/`: `make367.py` (payload), `objmeasure.py` (reads the pack's model to measure only), `clear367.py` (clearances).
  - `payload/`: the would-be mod-folder files.
  - `dec/`: decompiled game types (Seapower-Scripts.dll of 2026-12-04).
  - `diff367_src.patch`, `diff367_tests.patch`: the code changes against the project.

## 1. What the FGA.74S added (research)

**Three stations**, bringing the Hunter from 4 to 7 hardpoints. Fitted by Lockheed Aircraft Services Singapore (LASS), late 1970s. Hawker design work began in 1976, and LASS flight testing ran from 1977. The aircraft were redesignated FGA.74S / F.74S, FR.74S and T.75S.

| added station | where | carried | sources (opened) |
|---|---|---|---|
| 2 x dedicated missile pylons, "wired only for AIM-9" | wing roots, under the wing **ahead of the main gear**, inboard of the 230 gal tank pylons (photos of 527: the inner AIM-9 sits between the tank and the main wheel) | 1 x AIM-9 on a LAU-7 each. Early F.74S: **AIM-9G**; late: **AIM-9P** (LAU-7 "with adapters") | Wikipedia "Hawker Hunter", RSAF section (cites Atkins, *Air Forces Monthly* 67, Nov 1994); YK Goh profiles in *Asian Air Arms Newsletter* 33 (Sep/Oct 2022) p. 20-21 ("Dedicated missile pylon", "LAU-7 missile launcher (for AIM-9G)", "... with adapters (for AIM-9P)"); Scribd "Hunter Loadouts" compilation ("an additional pair of underwing pylons inboard of the drop tanks for Sidewinders"); Goebel, gvgoebel.neocities.org avhunt_2 ("a new inboard pylon") |
| 1 x centreline station | under the forward fuselage, behind the gun pack, ahead of the main gear | "**Modified TER on centreline**" (YK Goh). "US 'triple ejector rack' (TER) under the Hunter fuselage for bombs up to 1000 lb" (Scribd text). Stores cleared: Mk 82, BL755, 1000 lb bombs | DSO "DTC50 Aviation Engineering" book (dso.org.sg PDF): "adding a centreline station and capability to be armed with 4 AIM-9 ... on its wing pylons"; its photo caption says "centreline MERS carriers" (a TER per the other sources: noted conflict). Also YK Goh, Scribd, Wikipedia ("an additional hardpoint under the forward fuselage") |

**Same programme, on the existing pylons (not new stations):**
- 4 x AIM-9 in total: the outboard pylons too. Stock already offers AIM-9 outboard.
- 4 x AGM-65: Wikipedia / AFM. Stock offers it outboard only.
- TERs on the outboard pylons for twin carriage of rocket launchers (LAU-10 Zuni), 500 lb bombs and BL755 (Scribd text).
- Heaviest cleared load: 6 x BL755 + 2 x AIM-9 + 230 gal tanks at a 27,400 lb (12,428 kg) take-off weight. That is 4 BL755 outboard plus 2 on the centreline TER.

**Dates and other evidence:**
- Thunder & Lightnings, survivor 527: "mid 70's".
- Dunsfold Airfield History Society, David Lockspeiser obituary: he joined LASS in 1977 for the Hunter upgrades.
- The DSO book's section 3.2 groups the Hunter / A-4 AAM upgrade under "early 1980s".
- The prototype uses **1979** (open question 1).

**Other notes:**
- YK Goh: on museum aircraft 527 the centreline brackets and outboard adapters are non-original replicas. Use the profiles in the book "Tip of the Spear" (not available here).
- Leads only, not used: War Thunder forum suggestion threads (AIM-9B/G/P, AGM-65B, "8 x Mk 82", centreline SNEB pods).
- Searches in Chinese / Malay found nothing beyond the English sources.

## 2. How Sea Power defines stations (decompiled, current DLL)

**How the hardpoint loader reads stations.** `WeaponSystemHardpoint` ctor reads, from the aircraft ini cached by `IniHandler`:
- `[WeaponSystem<k>] NumberOfStations` and `Station<j>` (position).
- `Station<j>Rotation`, `Station<j>Parent` (optional sub-model), `Station<j>Carriage`.
- The loadout section's `Station<j>=store|group` (`<group>Positions/Rotations/Offset` in the base section).

A station needs **no model part**: the store (or container) is placed at the point relative to the system's mount object. A missing loadout line leaves the station empty. A missing ammunition file `return`s out of that weapon system.

**Containers.** `Type=Container` with `[Models] ResourcesFolder/ResourcesRoot/ResourcesMesh` and `[Ammunition]` attachments. `ResourceLoader` loads `.obj` meshes from any mod layer (`FileManager.GetFile`). A pylon can therefore be an ALM-owned container store.

**How an ini is parsed.** `IniHandler.open`:
- Merges `#!extend` files (override) -> file -> `#!copy` -> `#!prepend` -> `#!alias` (first value wins).
- Then calls the private `ExpandTemplates(dict)` once on the fresh dictionary.
- Then caches by `_fileName` (path relative to StreamingAssets; a Workshop item gives `../../.../workshop/content/1286220/<id>/aircraft/x.ini`).
- `IniPreloader` parses every ini in parallel at the loading screen through the same path.

**Native overlay the game supports.** Any `*.ini` in an enabled layer with `#!extend aircraft/sin_hunter_fga74.ini` is merged into the aircraft file. ALM's folder is such a layer.

## 3. Design: adding stations at runtime

**Chosen: an ALM station overlay applied at parse time** (`overlays/<aircraft>.json` + Harmony postfix on `IniHandler.ExpandTemplates`).

**What the overlay holds:**
- The ini keys to add (`NumberOfStations=7`, `Station5..7`).
- `expect`: the stock keys the positions were measured against (`Type=Hardpoint`, `NumberOfStations=4`, `Station1..4` values, compared numerically).
- `absent`: `Station5..7` must not exist (another mod's stations).
- `stations`: the sheet rows that depend on it.
- `year`: the first mission year the stations exist.

**Applying it:**
- All-or-nothing and idempotent.
- On a mismatch nothing changes, a warning is logged and the added rows are hidden.
- The postfix runs inside the parse, on the dictionary it is given. That makes it thread-safe for the preloader: the registry is loaded before the patch exists and never changes.
- Every reader sees the stations (preload, encyclopedia, deck, AI, ALM), and a cache rebuild re-applies them.

**Fallback.** `StationOverlays.Ensure(aircraft)` applies the overlay to an already-cached dictionary on the main thread. This covers a file parsed before the plugin started, or a game update renaming `ExpandTemplates`. It is called from `Catalog.Get`, `Builder.Ini` and the `createAircraft` / `createHelicopter` prefixes.

**The sheet.** The sheet carries `added_stations {overlay_hash, stations, year}` (proposed revision 12). The plugin drops those rows when the overlay is missing, off (`config.ini AddedStations=false`), skipped, or has another hash. Station families get `from_year`: before 1979 every pick there is greyed "station fitted from 1979".

**Pylons are ALM container stores:**
- `ammunition/alm_pyl_hun74s_root.ini` = pylon + LAU-7 mesh + 1 AIM-9 attachment.
- The existing in-memory container code makes one per AIM-9 version (`alm3_alm_pyl_hun74s_root_a1_<version>`).
- A pylon shows only when the station is loaded. No pack sub-model is needed (the game can only hide parts of the aircraft's own model, never add them).
- The centreline uses TER containers (base-game `usn_ter_mk82_3` and in-memory subsets for now).

**Rejected alternatives:**
- **Native `#!extend` file in ALM's folder.** No code needed, but it overrides unconditionally: a pack update that moves a pylon or adds its own Station5 would be silently overwritten. It also cannot be checked or switched off.
- **Separate weapon system 6.** It isolates a missing-file stop, but needs `NumberOfWeaponSystems` changed plus an empty section for every stock loadout. Appending to system 1 keeps stock loadouts as they are.

## 4. The prototype (`~/alm367`)

**Code:**
- `plugin/src/Core/StationOverlay.cs`: parse, hash, file match, `SameValue`, `Apply`.
- `plugin/src/Game/StationOverlays.cs`: registry, `OnParsed`, `Ensure`, `Active`, `OverlayParsePatch`.
- Hooks in:
  - `Entry` (`Load` before patching; config `AddedStations`).
  - `Catalog` (drop rows).
  - `Builder.Ini` and `Patches` (`Ensure`).
  - `Sheet` (`added_stations`, `DropStations`).
  - `Families` / `Picking` (`from_year`).

**Payload (`payload/`, made by `scripts/make367.py` from the project's revision-11 sheet, read-only):**

`overlays/sin_hunter_fga74.json` (hash `b7cb4ac7f3d4459a`). Station positions:

| station | game units | metres |
|---|---|---|
| Station5 (left root) | -0.026488,-0.005208,0.009673 | -1.78, -0.35, +0.65 |
| Station6 (right root) | mirror of Station5 | +1.78, -0.35, +0.65 |
| Station7 (centre) | 0,-0.010417,0.012351 | 0, -0.70, +0.83 |

The positions were measured on the pack's model and against the YK Goh profiles.

`stations/sin_hunter_fga74.json`:
- 7 rows: L3 L2 **L1 C R1** R2 R3. Stock rows renamed, ids unchanged.
- `stations_hash` 8f09f180a23def7a -> dceaedc93c772871.
- Root pylons: AIM-9G / AIM-9P, 60 kg pylon + LAU-7.
- Centre: Mk 82 x1-3 on the TER, BL755 x1-2 on the TER shoulders, 1000 lb x1 on the TER bottom.

ALM's own files:
- `ammunition/alm_pyl_hun74s_root.ini`.
- `weapons/alm_pylons/alm_placeholder_pylon.obj`: a double-sided box pylon and rail. Material: base-game `usn_ter_mat` (referenced, not copied).

**Tests (no in-game test: nothing may be installed).**
- `tests/Overlay367Tests.cs` (8 tests). They cover:
  - the overlay applied to the **pack's real file**, parsed with the game's line rules (once, idempotent, stock loadouts untouched);
  - a refusal when a pylon moves or a foreign Station5 exists;
  - file matching (Workshop / backslash / other-drive paths);
  - C# and Python computing the same hash;
  - rows dropped without the overlay;
  - picks resolving to `alm3_alm_pyl_hun74s_root_a1_usn_aim-9g` (148 kg), `usn_ter_mk82_3`, `alm3_usn_ter_mk82_3_a23_raf_bl755`, and the 1979 gate;
  - a custom loadout's sections (`Station5/6/7` + stock Default picks).
- I checked that the tests really run: with a modified copy of the pack file, 2 of them fail as expected.
- Results:
  - Plugin build OK.
  - **255/255 pass** with the project's 456 sheets.
  - **255/255 pass** again with the Hunter sheet swapped in (`~/alm367/tmp/stations_all`), so every generic sheet test (mirror rows, store pages, previews, row grid, presets) accepts the extended sheet.
- Clearances (`scripts/clear367.py`, cylinders):
  - AIM-9 fin tips are 0.05 m from the 230 gal tank and 0.09 m from the main wheel; ground clearance 0.66 m.
  - Centreline lowest points: Mk 82 0.27 m, 1000 lb 0.19 m, BL755 0.47 m above the ground. BL755 pair gap 0.18 m.

## 5. Pylon meshes needed (for `/home/claude/models/common`; placeholder used meanwhile)

1. **Hunter F.74S dedicated wing-root missile pylon with LAU-7/A** (one mesh, mirrored or symmetric).
   - Short swept pylon about 1.0 m long, about 0.20 m deep, about 0.07 m thick.
   - LAU-7 rail below it (about 2-2.8 m, to be checked).
   - Origin at the wing-underside attach point; AIM-9 axis 0.335 m below.
   - Early (plain LAU-7) and late (LAU-7 with adapters for AIM-9P) look different. One mesh is enough unless the photos show otherwise.
   - Reference: the YK Goh profiles / "Tip of the Spear". Do not use museum 527's replicas.
2. **Hunter F.74S centreline bracket + "modified TER"** as one mesh.
   - The TER's three attachment points stay where `usn_ter` has them, so ALM's in-memory subsets work.
   - Origin at the fuselage underside. The centre's base container then becomes ALM's own `alm_ter_hun74s_centre.ini` instead of `usn_ter_mk82_3`.
3. Optional: the **outboard-pylon AIM-9 adapter + LAU-7** of the late F.74S, for the stock outboard AIM-9 option.
4. Not needed: the outboard twin carriage uses the US TER, which the game has (`usn_ter`).

## 6. Risks
- **Saved custom loadouts.** The hash changes, so existing ALM loadouts for sin_hunter_fga74 are dropped as stale. Proposal: a `compatible_hashes` list, since the overlay only appends stations.
  - If the overlay is later off, a custom loadout using the added stations fails `Plan` ("Unknown station") and the aircraft loads empty, with a warning.
  - Stock loadouts and save files of stock aircraft are unaffected.
- **AI loadouts.** Unchanged. Stock loadouts never name stations 5-7, so they stay empty for the AI.
- **Other mods on the same aircraft.**
  - A Hunter pack update that moves pylons, or any mod adding Station5+, makes the overlay skip itself (logged, rows hidden).
  - A mod that only changes other keys is fine.
  - Mods that iterate `NumberOfStations` see 7.
  - If another mod's `#!extend` already sets exactly these keys, the overlay reports "already applied".
- **Game updates.**
  - If `ExpandTemplates` is renamed, the patch fails (logged) and the main-thread fallback still applies.
  - The fallback mutates a cached dictionary. That is only a concern if the preloader were still running at that moment (low).
- **Geometry.**
  - The positions are estimates from profiles and photos; the fins sit 5-9 cm from the tank and the wheel.
  - No generator mesh check yet (geometry blocks say "unchecked").
- **Year.** 1979 may be off by 1-3 years.
- **Regeneration.** A normal `python3 -m alm2 build` rewrites `build/stations/sin_hunter_fga74.json` without the added stations, until the generator learns overlays.

## 7. Needed to finish
1. **Generator support for overlays.** `alm2` scan applies `overlays/*.json` (or a research file such as `additions/stations/<aircraft>.json`) the way the plugin does. The stations then go through the normal pipeline:
   - names, pairs, `stations_hash`, the mesh geometry check with the real pylon meshes;
   - count tables and charts;
   - `added_stations` / `from_year` written by the generator (FORMAT revision 12 section).
   - Then the payload files are build outputs instead of `make367.py`.
2. The real pylon meshes (section 5), and container inis pointing at them.
3. Outboard pylons from the same programme, on existing stations:
   - TER twin carriage (Mk 82 x2, BL755 x2, LAU-10 x2);
   - AGM-65 inboard (4 total);
   - chart entries for sin_hunter_fga74, which currently uses `same_as raf_hunter_fga9`.
4. Take-off limit: 12,428 kg (27,400 lb, the LASS clearance) in `research/limits.csv`. The sheet has 0 = no limit.
5. Merge the code into `plugin/src`; package `overlays/`, `ammunition/`, `weapons/alm_pylons/` with the mod; in-game test (first log line "Station overlay sin_hunter_fga74 applied (parse)").

## 8. Open questions
1. Station year: 1979 (prototype), 1977 (first test flights) or 1980-82 (DSO "early 1980s")?
2. Root pylons: G and P only (sourced), or AIM-9B as well (Singapore had it on the outboard pylons)?
3. Should the T.75S (sin_hunter_t75) get the same overlay? The designation changed with the upgrade, but no source shows its pylons.
4. Centreline: the TER per YK Goh and the LASS text, against "MERS" in the DSO caption. Keep the TER?
5. Accept the 1000 lb bomb on the TER bottom station (0.19 m ground clearance by estimate)?

## Sources opened
- https://en.wikipedia.org/wiki/Hawker_Hunter: RSAF section and specifications. Ref 28 = Atkins, "Singapore or Bust", *Air Forces Monthly* 67, Nov 1994 (the magazine itself was not available).
- https://www.dso.org.sg/assets/docs/publications/dtc50_commemorative_book_aviation_engineering.pdf: LASS section, caption, section 3.2.
- *Asian Air Arms Newsletter* 33, p. 20-21 (YK Goh profiles and note), https://6def4b95-1dbc-4ffc-87ff-eba961d63618.filesusr.com/ugd/af73d3_21a78383d5e34715b329dd7a6850e18c.pdf. The pages were rendered and read as images.
- https://www.scribd.com/document/326559824/Hunter-Loadouts: a user compilation quoting an unnamed Hawker / LASS account (secondary).
- https://dunsfoldairfield.org/1419-2: David Lockspeiser, LASS from 1977.
- https://www.thunder-and-lightnings.co.uk/hunter/survivor.php?id=778: 527, mid-70s upgrade, 4 Sidewinders.
- https://gvgoebel.neocities.org/av/avhunt_2: Lockheed centreline pylon, new inboard Sidewinder pylon.
- Photo images of 527 (viewed for positions):
  - https://img.onespotter.com/v/ZBzzqZ/dYdjvp/9019OxQoRzbwvLEo431.jpg (Andrei Shmatko, 2016)
  - https://forum-en-cdn.warthunder.com/original/3X/e/7/e7daf43660c56808b5323fe14f554c3391d77c00.jpeg (front view)
  - YK Goh warns that 527's centreline brackets and outboard adapters are replicas; the positions are still usable.
- Leads only: https://forum.warthunder.com/t/hawker-hunter-f-74s-rsafs-special-modification/122011 (and the FR.74S thread quoted there).

## Phase 2 (user answers 2026-12-06 11:41) - progress note
- Answers: year 1979; root pylons = every AIM-9 the RSAF had, each from its RSAF year; T.75S unchanged; centreline TER kept; 1000 lb on the TER bottom allowed. Asked: generator support for overlays, outboard / inboard programme options, 12,428 kg limit, install-ready build in ~/alm367 (not installed); H1-H3 meshes come later (placeholders until then).
- RSAF AIM-9 research: SIPRI Yearbooks 1980 and 1981 (registers, opened PDFs): 200 AIM-9J (ordered 1976, delivered 1979, for the F-5E/F) and 200 AIM-9P (ordered 1978, delivered 1979: 40, 1980: 160). AIM-9G only from the YK Goh profile (early F.74S). No source for AIM-9B in Singapore service.
- Generator copied to ~/alm367/gen (alm2, research, tests, overrides, additions); build copy -> ~/alm367/build (ALM2_BUILD).
- Generator: ~/alm367/gen/alm2/overlays.py (+ hooks in scan.py, build.py); source overlay ~/alm367/gen/overlays/sin_hunter_fga74.json; chart rows (cleared_from 1979) in ~/alm367/gen/research/charts/G2_european_other.json; limit row in research/limits.csv; tests tests/test_overlays_367.py. Hunter sheet builds with the overlay; generator tests 245 run, only the 7 golden failures that the project already has (checked read-only).
- Findings: AGM-65 on the inboard pylon fails the main-gear check on the pack model (not offered; recorded in the chart limits). raf_bl755 is outside the chart new-family nation gate -> BL755 outboard via the overlay. LAU-10 pairs need a helper station (TER shell) because a pod container cannot hang on a rack container.
- Next: full build, plugin tests for the new sheet, install-ready folder ~/alm367/install.

## Phase 2 result (2026-12-06): install-ready build, not installed
**Progress note: done.** Install-ready folder: `~/alm367/install/Aircraft Loadout Manager/`. It is the installed mod plus the changes below; copy it over the installed folder to install. Nothing was installed, and the project's `plugin/src`, `build/` and `alm2/` were not changed.

### What changed against the installed mod
- `AircraftLoadoutManager.dll` 3.6.0 (sha1 cffbe7581f34).
- `stations/sin_hunter_fga74.json`, built by the generator: stations_hash 565d5e4a3babaa1c, overlay bc22f6931998e3a5, MTOW 12,428 kg. The other 455 sheets are byte-identical to the installed ones.
- `overlays/sin_hunter_fga74.json`.
- `ammunition/alm_pyl_hun74s_root.ini` (wing-root pylon with LAU-7, placeholder mesh).
- `ammunition/alm_ter_shell_usn.ini` (an empty US TER that references the base-game mesh; nothing copied).
- `weapons/alm_pylons/alm_placeholder_pylon.obj`.
- `_info.ini` and `changelog.txt` (3.6.0).

### Hunter FGA.74S sheet (from 1979)
**Rows:** L3 (W1S1), L2 (W1S2), **L1 (W1S5)**, **C (W1S7)**, **R1 (W1S6)**, R2 (W1S3), R3 (W1S4).

**Wing-root AIM-9 pylons (W1S5 / W1S6).** These offer every AIM-9 the RSAF had, each from its RSAF year. All three come out at 1979:
- AIM-9G: YK Goh profile, early F.74S; no delivery year found, so the station year.
- AIM-9J: SIPRI Yearbook 1980 register, 200 ordered 1976, delivered 1979.
- AIM-9P: SIPRI Yearbook 1981 register, 200 ordered 1978, delivered 1979: 40 and 1980: 160. Also the YK Goh profile, late F.74S.
- AIM-9B: not offered. No source for Singapore service was found; the SIPRI registers I read (1975-1981) list only AIM-9J and AIM-9P.
- AIM-9G uses the pylon file itself. The other versions use in-memory copies.

**Centreline TER (W1S7).** Mk 82 x1-3, BL755 x1-2, 1000 lb x1 on the bottom position (allowed by the user).

**Outboard pylons (W1S1 / W1S4):**
- **Mk 82 x2 on a TER** (plus x1 on the pylon, by the chart rule): from the loading chart (research/charts G2, sin_hunter_fga74 rows, `cleared_from` 1979). The generator checked their geometry.
- **BL755 x1 (pylon) / x2 (TER):** from the overlay. The chart's new-family rule only takes stores with the aircraft's own prefixes, and `raf_bl755` is not one.
- **LAU-10 x2:** from the overlay. The pods hang at the TER shoulders as an in-memory group, and the empty TER sits on overlay helper stations 8 and 9 (count-entry field `companion`). This is needed because a pod is itself a container, and the game cannot hang a container on a rack container.

**Four of each in total:**
- AIM-9: 2 root + 2 outboard (stock) = 4.
- AGM-65: **only the stock outboard pair.** An AGM-65 on the inboard pylon fails the generator's main-gear check on the pack model at every position tried (the inboard pylon sits over the main-gear pivot). It is recorded in the chart `limits` text and not offered.

**Take-off limit:** 12,428 kg (27,400 lb, the heaviest LASS clearance), confidence medium. Source: the Scribd compilation quoting the LASS account.

### Generator (`~/alm367/gen`, diffs in `~/alm367/diff367_gen.patch`, `diff367_research.patch`, `diff367_format.patch`)
- **New `alm2/overlays.py`.** It loads the source `overlays/<aircraft>.json`, makes the same hash and Apply decision as the plugin, builds the scan record, adds rows and option specs to the finished sheet (`into_sheet`), renumbers names and pairs, and writes the `build/overlays` copy.
- **Hooks:**
  - `scan.scan_aircraft` records `ac["overlay"]`. The weapon-system records stay stock, so the cached check / parts / counts / contacts / bays / strips results stay valid.
  - `build.stations_hash` covers the overlay stations.
  - `build.build_sheet` adds the overlay before the layout and writes the stock sheet to `stations_merge` for the steps.
  - `build.run` writes `build/overlays/<aircraft>.json`.
- **Data:**
  - `overlays/sin_hunter_fga74.json` (source, with sources per option).
  - `research/charts/G2_european_other.json` (sin_hunter_fga74 rows for the LASS clearances, `cleared_from` 1979).
  - `research/limits.csv` (one row).
  - FORMAT.md section 14 (proposed revision 12).
- **Tests:** `tests/test_overlays_367.py` (9 tests). The full suite runs 245 tests. The only failures are 7 `test_golden` cases (pla_q-5, usn_f-14a, usn_fa-18a, usn_a-6e, usn_p-3c, plaaf_j-10a, exp_rafale_m), and the project fails the same 7 with its own code and build (checked read-only).
- **Finding (not TASK_367):** a full `alm2 build` with the current project code and charts marks counts stale on about 350 sheets, plus contacts on many. Their cached step results predate the latest chart and code changes, so the count tables would be dropped. The install folder therefore keeps the installed sheets for every aircraft except the Hunter. The counts / contacts steps need to run before the next full release.

### Plugin (`~/alm367/plugin`, diffs in `~/alm367/diff367_src.patch`, `diff367_tests.patch`)
- Version 3.6.0.
- Station families get `version_years` (gate "in service here from N").
- Count entries get `companion` (`Plan` writes the second station and checks it is free).
- `added_stations.families` are dropped with the added rows when the overlay is not active.
- Tests: 255/255, run three ways: without sheets, with the install payload (`ALM367_PAYLOAD`), and with the full install sheet set (`ALM2_STATIONS`). The new `Overlay367Tests` read the generator's own sheet and overlay, and the pack's real aircraft file.

### Pylon meshes (H1-H3 from the rack modelling agent; placeholders until then)
- **H1:** swap `[Models]` in `ammunition/alm_pyl_hun74s_root.ini`, and the attachment if the launcher's AIM-9 point moves.
- **H2:** a new ALM container `alm_ter_hun74s_centre.ini` with the usn_ter attachment points. The overlay centre specs then name it as `rack`. The generator needs its attachments: either the scan reads ALM's own payload containers, or the spec gives them inline (to do with H2).
- **H3:** the stock outboard AIM-9 option is a stock group. Showing H3 needs an ALM container (adapter + LAU-7 + AIM-9) as an overlay count entry on W1S1 / W1S4. Decide when H3 arrives whether it replaces the stock group placement.

### Risks and open points
- Overlay options are not geometry-checked by the generator yet. Rough clearances are fine: root AIM-9 fins are 5 cm from the tank and 9 cm from the wheel; the outboard pod / BL755 pairs clear the tank by 0.29 m and the ground by more than 0.6 m.
- Saved custom loadouts for this aircraft become stale (new stations_hash).
- AGM-65 x4 is not met (main-gear clash); where the real inboard pair hung is not documented.
- The LAU-10 TER shell is the US TER at the pylon point. A pylon / TER mesh for this pairing may come later.

### Merge (TASK_369, ALM 3.6.0)
Merged into the project with the TASK_366/368 generator; built in ~/alm369, sheet identical to ~/alm367. The H2 centreline TER container
alm_ter_hun74s_centre (usn_ter attachment points, placeholder mesh) is in payload/ammunition; meshes are set per item in payload/meshes.json.
TASK_369b: the real H1 (alm_pyl_hun74s_root) and H2 (alm_ter_hun74s_centre) meshes are in payload/weapons/alm_racks; the centreline items
now use alm_ter_hun74s_centre. H3 (outboard AIM-9 adapter) waits: no generated outboard AIM-9J/P option exists yet.

