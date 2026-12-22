# Aircraft Loadout Manager 2 — design (DRAFT for user approval, 2026-12-01)

User decisions (binding): rebuild from the beginning — loadout data, sheet generator tools, plugin (C#), installed mod output, and a new UI that is more compact and readable. Baseline: STOCK LOADOUTS ONLY. Carried over: dates + IOC definition (audit_20261130/dates/IOC_DEFINITION.md, service_years data), icons + type-based icon fallback (tools/icons). NOT carried over (archived, not installed): generated racks/rails, pods and new weapon stores, research.json and its overrides, aircraft patches, plugin warning rules. Process: design approved first, then build.

## Principles
1. Stock is the truth. A station offers exactly the stores the aircraft's own stock loadouts (base game or the installed mod that owns the aircraft) put on that station, in the stock arrangement and position group. Nothing is invented.
2. No generated geometry, no generated containers, no files that share a name with a base-game or other mod's file, no patches to aircraft inis. AI aircraft and stock loadouts are never affected.
3. The plugin only acts on player-controlled decks.
4. Every offered combination passes a geometry check (store vs airframe, store vs store on neighboring stations); failures become conflict rules, not silent placements.
5. Availability by year follows the IOC definition; base-game dates win.
6. Additions beyond stock come later, one aircraft at a time, each entry with a source and status (service / tested / proposed), passing the geometry check, reviewed by the user.

## Parts
- `alm2/` Python package, one command line: `scan` (layers, enabled mods, aircraft, stock loadouts) -> `build` (one sheet per aircraft) -> `check` (geometry + data validation) -> `report` -> `install`. Deterministic, no hand-edited outputs, unit tests on parsers and on a fixed set of reference aircraft.
- Sheet format v2 (one small ini or json per aircraft): stations in airframe order with left/right pairing, options per station (store, count, stock position group, mass, year, until, icon), conflicts table, limits (max takeoff weight, asymmetry) only where the aircraft file provides them.
- `additions/<aircraft>.json`: empty at start. Each entry: station, store, count, source URL, status, reviewer note.
- Geometry check (new, replaces check.py): mesh-vs-mesh for airframe and for neighboring stations with a clearance margin, ground/gear clearance, left/right agreement; outputs conflicts + a render of each worst case; override list for known false alarms.
- Plugin 3.0 (new code base): modules Catalog (reads sheets), Deck (player decks only; adds one "Custom" entry), Builder (builds the game's Loadout object from picks), Presets, UI. No Harmony patches outside the flight-deck screens and loadout construction.

## New UI (compact, readable)
- One row per station pair: left and right shown on the same row with a link toggle (change one side, the other follows unless unlinked); centerline rows single.
- Each row: station name, icon, store name, count; click opens a short searchable list filtered by mission year, grayed entries show the reason (year, conflict with neighbor, weight).
- One summary bar: total weight vs limit, fuel %, warnings count; presets as a strip of buttons; Ready / Launch.
- A mock-up is produced for approval before the plugin is written.

## Phases
0. Archive the current mod (installed folder, tools, data, plugin source) and uninstall its outputs; keep plugin 2.8.1 available to roll back.
1. UI mock-up + this design approved.
2. `alm2` scan/build/check; stock sheets for all aircraft; geometry report.
3. Plugin 3.0 with the new UI.
4. Install, in-game test list.
5. Additions, aircraft by aircraft.

## Open questions for the user
a. Aircraft covered: every aircraft in the base game and enabled mods (about 470), or base game first?
b. Pods/new weapon stores and the guidance/laser warnings are shelved, to return through phase 5 — confirm.
c. Left/right linking on by default?
d. Keep weight and asymmetry limits in the window?

## APPROVED 2026-12-01 23:25 (user: "continue") — answers taken from the recommendations
a. All aircraft in the base game and ENABLED mods. b. Pods, new weapon stores, ALQ-167 and warning rules are shelved. c. Left/right linked by default. d. Keep weight limit; drop asymmetry.
Change to phase 0: the current mod (ALM 1, plugin 2.8.1) STAYS INSTALLED and untouched until ALM2 is ready to swap in at phase 4. Archive of it: _mod_backups/alm1_archive_20261201/.
ALM2 is developed entirely under _mod_dev/ALM2/ and builds into _mod_dev/ALM2/build/ (not into StreamingAssets) until the swap.

## UI direction (user, 2026-12-01 23:31): "render in the same style and format as the game"; user pointed to https://github.com/SEARATS/sp-controls
- sp-controls ("Controls & Settings", Workshop 3839698527, Anchor Chain mod also supported by Keel; NOT installed here yet) builds mod UI from the game's NATIVE Noesis controls: Window/HostedWindow, UnitStatusPage (custom Unit Status tab, can sit after Flight Deck), Table/TextColumn/ContentColumn, Choice/ChoicePicker/SearchablePicker dropdowns, Button(primary), CapacityMeters (Flight Deck bars), Card, Columns, Scroll, WithTooltip. Its catalogue.md documents the game's layout numbers.
- No LICENSE file in the repo (checked 2026-12-01) => treat as unlicensed: do NOT copy its source into ALM. Allowed: reference the installed Controls.dll as a declared dependency, or re-implement the same approach ourselves with native Noesis controls (controls inherit the game's implicit styles). Decision pending with user.
- Style facts taken from it: text #D0D2D6 at 12 px; card background rgb(36,38,41) with border rgb(59,62,67); toggle face #A79D89, hover #C4B79E, selected #E4AD72, face border #272625; primary button text rgb(213,168,118); warning red #BF4939; Choice min height 30; Flight Deck capacity grid: auto labels, 10 px gaps, centered values.
- Plugin 3.0 UI plan: a "Loadout" tab in Unit Status beside Flight Deck (or a hosted native window), station table with left/right dropdowns and link toggle, capacity meters, READY / LAUNCH. Mock-up v2: https://claude.ai/artifact/XBpoe9E6SD7EurVDx8tpPe

## UI decision (user, 2026-12-02 00:02): "use the source."
- Embed the sp-controls SOURCE (src/UI, optionally src/Settings) in plugin 3.0, as its README intends ("the source package compiles into each consuming mod"). Clone: https://github.com/SEARATS/sp-controls (commit of 2026-11-27). Keep its files unmodified in their own folder with a NOTICE naming the author (AGM-114 / SEARATS) and the repo URL.
- The Workshop item 3839698527 shows as REMOVED by Steam when viewed logged-out, so a DLL dependency is not reliable; requirement listed there: R.A.T.S. Keel (user has it).
- Licence: none published. Fine for the user's own use; BEFORE publishing ALM2 publicly, get the author's permission or a licence (remind the user).
- Real look, from the item's screenshots saved in ALM2/ui_ref/ (shot1..6): window bg ~#2B2D31, title strip ~#1F2023 with red underline on the title, tabs = plain 17 px text with a 2 px red top line on the selected one, inputs/dropdowns flat #222326 32 px high with a gray arrow box, table header gray #3A3D41 with centered labels, red #C4483B for bars/sliders/checks, gray flat buttons #3A3C40 with muted text (primary = tan text), Roboto-like font. Mock-up v3 follows this.

## Dependency rules (user, 2026-12-02 00:05)
- Plugin 3.0 REQUIRES R.A.T.S. Keel (Workshop 3835527459) and may be written as a Keel/Anchor Chain plugin.
- It must NOT rely on being subscribed to Controls & Settings (3839698527): embed sp-controls src/UI source in the plugin DLL. Leave out src/Settings (it leans on the shared mod); keep a plain config file for ALM settings.
- No other new subscriptions required.

## Sonobuoys (user, 2026-12-02 00:31): PARTIAL buoy loads — any count 0..capacity per group
- UI: own "Sonobuoys" section; one row per stock buoy group (role from group: passive/active/VLAD), type dropdown (types stock loadouts put in that group, DateBased resolved by mission year), count stepper 0..capacity (capacity = positions in the stock group), loaded bar, weight. Mock-up artboard "Loadout tab — P-3C with sonobuoys".
- Plugin: a partial count needs a position group with exactly N positions. Build it in memory for the player's custom loadout only (first N entries of the stock group's Positions/Rotations under a plugin-owned group key), never written to disk and never visible to stock/AI loadouts. Verify against decompiled hardpoint loading how counts derive from position groups before relying on it.
- Sheet format: buoy station needs capacity and the full stock positions list (or a reference to the stock group key).

## Sonobuoys revised (user, 2026-12-02 00:33): chutes are ONE POOL, not per-group limits
- Capacity = total positions of all stock buoy groups on the aircraft (P-3C example 48+24+12 = 84). The player adds any number of buoy-type rows (type + count); the only limit is sum of counts <= pool. No passive/active/VLAD group limit.
- Types offered: every buoy type any stock loadout of that aircraft carries in any buoy group (DateBased resolved by year).
- Plugin: pool the stock groups' positions/rotations into one ordered list and deal them out to the chosen types in order, as in-memory position groups for the player's custom loadout only; one hardpoint station per type is needed, so the number of distinct types is limited by the buoy stations the aircraft has unless the hardpoint loader accepts more — verify in the decompile.
- Sheet format: per aircraft `buoy_pool` = ordered positions+rotations with their source group, buoy stations list, buoy types list.

## UI APPROVED (user, 2026-12-02 00:36): mock-up v3 both frames — Loadout as a TAB in Unit Status beside Flight Deck; F-14A frame (paired rows, Link tick box, dropdown with reasons, capacity bars, Ready/Launch) and P-3C frame (bay row, pooled sonobuoy slots with steppers, "Add buoy type", Buoy chutes bar). Mock-up: https://claude.ai/artifact/XBpoe9E6SD7EurVDx8tpPe ; style reference shots in ALM2/ui_ref/.

## Weight limits (user, 2026-12-02 00:47): "we will supply limits from research"
- Max takeoff weight per aircraft comes from research, each with a source: `ALM2/research/limits.csv` (aircraft file, real type/variant, mtow_kg, source URL, confidence; agent "alm2-limits"). The generator merges it into the sheet's max takeoff weight field; 0 = unknown = bar shows weight with no limit.
- Takeoff weight shown = aircraft empty/base mass + internal fuel at the chosen % + stores (use the game's own mass and fuel figures from the aircraft file for the base; research supplies only the limit). Over the limit = warning, not a block, unless the user later asks for a block.

## Over-weight rule (user, 2026-12-02 01:01): BLOCK
- If takeoff weight exceeds the sheet's max takeoff weight (when > 0), Ready and Launch are refused (buttons disabled + status line naming the excess in kg) and the loadout cannot be saved as a preset in that state... saving IS allowed, launching is not. Fuel % counts: lowering fuel can bring the aircraft under the limit. No limit in the sheet (0) = no block.

## PROPOSAL (2026-12-02 15:35, awaiting user): zones + replace-instead-of-block
User: F-14 station selection and blocking are tedious (navigating between center and side mounts to free a fuselage mount); AIM-54 + AIM-7 mixes on the fuselage are possible but awkward.
- Zone = stations that share physical space (connected by enforced conflicts or alternative mounts of one slot), e.g. F-14A fuselage: Sparrow L/R fwd (W1S5/6), Sparrow center fwd/rear (W1S7/8), Phoenix fwd/rear pallets (W2S1-4).
- A zone is ONE control: a list of complete configurations = stock configurations (tagged "stock") + every symmetric conflict-free combination of the zone's options, sorted by store count; weight per entry. A top-down diagram of the zone's mounts (loaded / free / blocked) beside it; clicking a mount edits it alone and AUTO-CLEARS overlapping mounts (named in the status line) instead of graying.
- Stations outside zones stay as L | Link | R rows. Mock-up: artboard "F-14A — fuselage as one zone" (F14.dc.html).
- Addendum 15:45 (user: "no way to change the weapon per hardpoint — AIM-54A with AIM-54C, AIM-7E-2 to save task-force points, or older because of the date"): split LAYOUT from VARIANT. The zone list / station row picks the weapon FAMILY per mount; a "Variant per mount" block gives each loaded mount or pair a variant choice (pairs linked). Default = newest variant available in the mission year (what DateBased resolves to); older variants always allowed; newer than the mission year disabled with "from <year>". Task-force points per round shown from the game's own table (LocalLow cache/taskforce_pointvalues.json AmmoPrices.PerRound; e.g. AIM-7M 0.686 vs AIM-7E-2 0.005).
- Variant list must be WIDER than the aircraft's own DateBased table (base F-14A DateBased_Phoenix has only AIM-54A; DateBased_Sparrow lacks AIM-7E-2): family = stores that share a DateBased table on ANY aircraft, plus same-mount same-weapon-base name — needs a generator `families` table and a user decision on whether this beyond-stock substitution is allowed.
- Addendum 15:50 (user idea): station UI as a miniature REAR CROSS-SECTION of the aircraft across the top of the tab, every mount drawn at its real lateral/vertical position (from the aircraft ini Station coordinates; fwd/aft mounts at the same spot get separate squares), leader lines to a row of SQUARES = one per mount; a square shows the loaded variant short name and opens that mount's dropdown (families x variants, year-gated, TF points; picks that overlap a loaded mount show "clears ..." and auto-clear it); "Mirror left and right" check applies picks to the mirrored mount. Mock-up artboard "F-14A — rear cross-section with mount squares" (Section.dc.html). Needs from the generator: per-mount rear-view position (x,y) + an airframe rear outline (could be rendered from the model mesh as a silhouette) per aircraft.
- Addendum 21:10 COMPACT STRIP (user found the inset version not compact): ~1280x200 px = cropped rear view (from the game mesh, gear up, parts by rules) + ONE row of squares. Rules: one column per pylon/tank station left->right; same lateral spot + different fore/aft -> split square (fwd top / aft bottom); multi-store option shows "store xN" with the rack (MER/TER/LAU-118) under it; all BAY stations -> one Bay square (load summary, dashed amber outline on the fuselage), click opens the bay block (type + count rows); all BUOY stations -> one Buoys square (used/pool, n types), click opens the pool block. Generic renderer: ALM2/tools/strip.py (aircraft + picks); examples F-14A, A-6E, A-7E, P-3C in build/report/xsection/.
- Addendum 21:20 PROPOSAL per-station COUNT system (awaiting user): one store type per station (game limit), count chosen with a stepper. Generator precomputes per station x store a `counts` table {rack family, positions of the full rack, count -> position subset + source}: stock group of that size used on this station or (side-matched / mirrored) elsewhere on the aircraft = verbatim; missing counts derived from the nearest stock group by adding/removing positions in stock-frequency order, every subset geometry-checked (airframe, gear, neighbors) with alternatives tried (<= C(6,N)); cap = largest stock count on that station or its mirror (default; user decision). Count 1 uses a stock single (no rack) when the station has one. Plugin writes an in-memory position group with the chosen subset (same mechanism as partial buoys), mirror station gets the mirrored subset; part rules must key on RACK FAMILY (MER/TER/...) not exact group name. Illustration: build/report/xsection/count_demo_a6e.png.
- Addendum 21:25 (user): DYNAMIC RACK BY COUNT — 1 bomb = no rack (bomb on the pylon); 2-3 = TER; 4-6 = MER. TER = the aircraft's own TER sub-model when it has one (A-7E), else the BASE GAME TER (mesh usn_ter as used by base containers usn_ter_mk82_3 / _snakeye_3 / _mk83_3 / usn_ter_gbu12; attachment positions from those files). Aircraft's own MER part hidden when count <= 3. 2 on a TER leaves the inboard shoulder empty (same rule stock uses for MER2L/R). Render: build/report/xsection/count_render_a6e.png (tools/count_render.py). Open: counts/stores without a base container (TER x2, Rockeye on TER, ...) need an in-memory container (same mesh, other attachments/ammo) — verify in game that an in-memory ammunition ini is accepted.
