# REPORT_370 - ALM's own rack models in game (ALM 3.7.0, build ~/alm370, NOT installed)

Status: TASK_370b done (2026-12-07 03:30) - racks on their pylons, RPK-10 fuel, J-16 x6; install folder rebuilt, NOT installed (install script ~/alm370/install370.sh written, not run). Earlier: step 6 build (2026-12-07 00:40).

## Work log (resume here)
- Setup: ~/alm370/build = copy of ~/alm369/build (3.6.0 fixpoint); scripts copied to ~/alm370/scripts (paths alm370).
  Rack sources extracted (FORMAT_NOTES, export OBJ / mat.ini, textures) to ~/alm370/racks_src (126 MB).
- Plan: (1) payload containers alm_rk_* + payload/racks.json (rack id -> container); (2) scan.load adds the payload containers,
  mesh.Models resolves payload meshes; (3) counts.Solver: ALM rack containers before the base-game TER / MER stand-in, and for
  'other' racks without a stock part; draw_as dropped where the rack has its own model; (4) single-store sheets: inventory entries
  in research/rack_inventory_370.json for nations with an own rack that fits the type; (5) plugin: container names with
  attachment numbers >= 10, tests; (6) rebuild, tests, renders, install folder 3.7.0.
- DONE (1) payload: 20 containers payload/ammunition/alm_rk_*.ini + meshes/textures in payload/weapons/alm_racks/ (script
  ~/alm370/scripts/make370.py, log ~/alm370/notes/make370.log; specs parsed by rackspec.py -> notes/racks_spec.json), meshes.json
  lines, payload/racks.json (container -> rack ids, label, round, mass, fuel). cn_twin500 draws CN_TWIN500 + CN_TWIN250; rpk draws
  FR_RPK4 + AU_RPK10 (Fuel=390 kg in the ini, counted in rack_mass_kg); masses estimated where FORMAT_NOTES give none (at730 70,
  bru3a 150, clb4 100, jp_der 45, jp_fer 80, mbd2 60, mer5e 95, nafgan 60 kg). Roll sign checked (+ on the +x store) for all.
- DONE (2) alm2/almracks.py (new); scan.load adds the rack records; mesh.Models.entry falls back to payload/ for .obj paths.
- DONE (3) rackrules: drawn_kind ignores draw_as for a rack with an ALM model; research_cap counts an ALM 'other' rack at its own
  capacity; load() merges research/rack_inventory_370.json (aircraft + inventory). counts: container_arrangement (ALM kind / label /
  mass + fuel), Solver.alm_racks_for + alm_sources (after the stock options of the count, before the model's own groups and the
  base-game TER / MER; also n > 6), signature element alm_racks only for aircraft whose research / charts name an ALM-modelled rack.
  Originals in ~/alm370/orig. Test: ara_dagger centreline x2 now on alm_rk_nafgan (x3 moved from TER to the chart's MER-10).
- NEXT (4) research/rack_inventory_370.json for the single-store sheets (documented platform + nation inventory).
- DONE (4) research/rack_inventory_370.json (script ~/alm370/scripts/make_inv370.py): 33 single-store sheets, 164 pylons - Flankers
  (wp_su-27 / 27k / 27ku / 27kub / 27sm / 30m / 30mkk / 30sm / 33 / 35s, yns_su-33: MBD3-U6-68 + MBD3-U2T), MiG-23 (7 sheets: MBD3-U2T),
  MiG-27 (MBD3-U2T + MBD2-67U; USSR inventory gets SU_MBD2_67U), French Mirage 2000 (4: AUF 2), French Rafale _l (3: AT-730), Super
  Hornets (usn 5 + raaf_fa-18f: BRU-33 + BRU-55), rcaf_ef-188b (BRU-33). Rating = stock baseline (heaviest stock load) where none known.
- DONE (5) plugin: Picking.ContainerName joins attachment numbers with '-' when one is >= 10 (3.6 names unchanged); version 3.7.0
  (Alm.csproj, Entry.cs); tests/Racks370Tests.cs (names; every alm_rk entry vs its shipped ini; subset -> in-memory copy, full rack
  with its round -> the file; mass). DLL ~/alm370/bin (Release), test DLL ~/alm370/tbin; both compile clean.
- (6) first run stopped by the user (16:21); redone on the rechecked 3.6.0 baseline, see 'Step 6' below.

## Step 6 (resumed 2026-12-06 23:15 on the rechecked 3.6.0 baseline ~/alm371) - DONE, not installed
- Base: ~/alm370/build = copy of ~/alm371/build (3.6.0 rebuilt with the 81-pair clearance recheck); the old partial 370 build was
  deleted. ~/alm370/charts_snap refreshed = research/charts G1/G2/G3 + clearance_G1/G2/G3 (identical to ~/alm371/charts_snap).
  Default switches (CHART_NEW_FAMILY=game, CHART_SECONDARY=count, H6_BAY_TU16=on, CLEARANCE_UNKNOWN=offer).
- With the 370 code exactly the 110 aircraft of ~/alm370/a.list had a stale count signature (the other 346 kept theirs).
  Rebuilt them, counts (scripts/loop.sh; many.sh now gives each solver budget = time left - 75 s so it stages before its timeout),
  contacts for 11, then all 456 sheets rebuilt: fixpoint (0 stale counts / contacts / bays, no *_stale note); a second full rebuild
  changed nothing; the 346 sheets outside the 110 are byte-identical to ~/alm371/build.
- Review renders showed a defect: the generator's floating check measured rack + stores together, so an ALM rack could hang free
  while a store touched the airframe or the gear (Mirage 2000D / 2000D RMV centreline AUF 2 ~0.2 m under the belly, GBU-12s
  either side of the nose leg; Su-24KM fuselage MBD3-U6-68 ~0.3 m under the fuselage among the main gear).
  Fix (alm2/counts.py, Solver.evaluate, ALM racks only): the rack mesh alone must also come within FLOAT_M (0.10 m) of the visible
  airframe, else 'floating'. The 52 sheets with ALM-rack entries were invalidated and recomputed: only fr_m2kd / fr_m2kd_rmv
  (W1S5 GBU-12 x2) and wp_su-24km (14 entries on W1S2 / W1S3) lose entries. Old counts.py: ~/alm370/orig/counts_pre_rackfloat.py.
- Rack-mesh-to-airframe gap of every offered ALM placement (scripts/rackgap.py, notes/rackgap_all.json): 163 placements,
  75 <= 3 cm, 88 at 3-10 cm, 0 above. Median per rack: MER-5E / I-beam / Chinese MER 0.1-0.2 cm, MBD3-U6-68 0.5, BRU-3A 0.6,
  CLB 4 1.2, MBD3-U2T 2.8, BRU-33 2.9, MBD2-67U 5.6, Nafgan 6.2, RPK 6.3, AUF 2 6.7, AT-730 7.2, PM-3 8.5 cm (base-game TER / MER
  containers: median 1 cm, 90 % <= 6 cm). The 5-9 cm racks sit visibly a little low under their pylon (station point = the stock
  store's origin, not the pylon's lug plane) - see the renders.
- Tests: generator 28 modules / 254 OK (ALM2_BUILD=~/alm370/build, ALM2_CHARTS=~/alm370/charts_snap). Updated to 3.7.0 behaviour
  (originals in ~/alm370/orig/tests): test_charts_366 / test_rack_research_361 (draw_as only for racks without an ALM model; the
  fixture uses XX_* stand-ins), 361 / 363 / 359 (Dagger x2 Nafgan + x3 on the chart's MER-10, Mirage III PM-3 / RPK, F1A AUF 2 +
  CLB 4 x4, Chilean Mirage RPK x2 / x4 with the stock TER x3), 362 (MBD2-67U only in the MiG-27 TASK_370 entry; TASK_370 entries
  carry basis inventory + fit instead of a status), golden.json (only wp_mig-23mla: W1S1 / W1S2 fab-500 family cap 1 -> 2; x2 is
  still not offered, 656 kg rating). New tests/test_racks_370.py (4).
  Plugin ./build.sh test: 259 / 259 in all three setups (no sheets; ALM2_STATIONS + ALM367_PAYLOAD = ~/alm370/install/Aircraft
  Loadout Manager, ALM367_HUNTER_INI = workshop 3850089912 sin_hunter_fga74.ini; installed sheets). Racks370Tests pass with the
  payload (>= 10 racks used, subsets -> in-memory copies). Hunter FGA.74S: stations_hash 565d5e4a3babaa1c, 34 offered entries.
- Delta vs ~/alm371 (DELTA_vs_371.txt): 85 sheets, +404 offered entries, 0 removed, 142 re-drawn; stations_hash / presets / stock
  options unchanged. 52 aircraft have offered entries on 14 ALM racks (unused: BRU-55 - listed after BRU-33, which already holds
  the same counts; Chinese twin 500 - listed after CN MER-6; JP DER / FER - the F-1 model draws its own FER; Viggen m/71 - the Viggen pack has its
  own m/71 rack; B-52 HSAB - no offered load uses it (not investigated); the B-52G I-beam counts > 6 stay chart_not_drawn).
  Delta vs installed (CHANGES_vs_installed.txt): 247 sheets, 214 with option changes, +3,169, 0 removed.
- Still not drawn (ALM rack tried, geometry failed): MBD3-U6-68 428 / MBD3-U2T 72 entries 'floating' (J-11B family, Su-24A/M,
  part of Su-27K/KU/SM, Su-30M/MKK/SM, Su-33, H-6 MBD3-U2T), BRU-33 43 (Hornet C/D wing pylons, RAAF / US Super Hornet, Spanish
  F-18), AUF 2 20 + 1 hit (F1C/E, Mirage 2000C/-5 centreline), CLB 4 8 (F1C/E). Causes seen: the rack hangs at the raw station
  point, which on these stations is the stock store's centre (Su-24M W1S2: rack top 0.13 m under the fuselage), and on merged
  stations the part rules show the pylon only for a member / group the ALM pick does not carry (Hornet W1S3 pyl_ag_outer).
  A fix needs a placement rule (lift the rack to its pylon / place it by the stock rack group) and plugin support - not done.
- Renders: review/racks370/ (16 loads, behind | below, + 2 REJECTED_* examples of the defect, contact_sheet_racks370.png);
  script ~/alm370/scripts/render370.py. Three superseded renders in review/racks370/_to_delete/.
- Install folder ~/alm370/install/Aircraft Loadout Manager (212.7 MB): DLL 3.7.0 sha1 f0938026dbccd2de34fc48cd910a422de03705ea,
  456 sheets, overlays (Hunter), 23 ammunition inis (20 alm_rk_*), weapons/alm_racks meshes + textures, _info.ini [3.7.0],
  changelog 3.7.0 line + the 3.6.0 line + the installed history. Script ~/alm370/scripts/assemble370.py. NOT installed.
- Open: (1) rack height - 88 placements 3-10 cm under the pylon, and the ~600 'floating' Flanker / Su-24 / Hornet / Mirage candidates
  (needs a placement rule + plugin offset); (2) RPK-10 fuel (390 kg) is rack mass only; (3) J-16 / J-15T / SH-5: generated x2-x5
  on the ALM Chinese MER, the stock x6 keeps the game's plaaf_mer (US MER mesh) - mixed look on one pylon; MiG-21/23, F-5E, B-52D:
  the ALM rack now replaces the model's own derived rack groups (as designed in step 3); (4) 6 shipped racks unused (above);
  (5) TASK_370 inventory entries have no 'status' field (adding one changes 33 count signatures; no output change expected).

## TASK_370b (user 2026-12-06 00:49: fix rack placement, then install; RPK-10 usable fuel; J-16 / J-15T / SH-5 x6) - DONE, NOT installed
Backups before any change: ~/alm370/install_pre_fix (step-6 install folder, DLL f0938026dbcc), ~/alm370/build_pre_fix (step-6 build),
~/alm370/orig_prefix (alm2/*.py, plugin src + tests, generator tests, payload racks.json + ammunition, research, FORMAT.md, REPORT_370.md, scripts).

### 1. Rack placement - design
- Generator (alm2/counts.py, Solver): every ALM rack arrangement goes through `_alm_fit` (from alm_sources and from mirror()):
  a) mount: `alm_mount` - the station's own bomb holder = the stock bomb option of ANY member of the station (one store on the pylon's holder
     first, then the one showing the fewest extra parts, the family's own, the most used). The rack takes that option's game station (merged
     Hornet W1S3: the A/G pylon's bomb station 1.13, not the AIM-120 rail 1.3) and its parts_option; for a single store on a one-position
     group that group becomes `source_group` (+ `in_memory`), so group-based part rules hold (Hornet `pyl_ag_outer` shows).
  b) carriage parts: optional parts that option's rules would also show but that the ALM rack replaces (the model's own MER / TER /
     BRU-55 / launcher, another station's pod) go into `parts_hide`: parts that do not come within 0.10 m of the airframe the
     station has without a pick, or lie > 0.6 m from the station point; parts named "pyl..." always stay (Mirage 2000D pyl_bomb_center
     hangs from pyl_center). In the build: F-5E (3) MER_Rack_Center, B-52D MER_Left/Right_1/2, SH-5 MER_Rack_Outer_*, CF-18 / EF-18
     BRU55_*, F/A-18E/F Block III aam_point3_l, Mirage 2000D RMV damoncles. Kept as pylons: J-16 MER_rack_A/C (the model's pylon), Su-27 apu470/aam rails.
  c) lift (`alm_lift`): height-field match in the station frame (2.5 cm columns): per column under the rack, the lowest visible body
     sample above the rack's lowest point minus the rack's top; the smallest over all columns, 4 mm left; limits +0.60 / -0.10 m. When
     the pick's own pylon hangs below the station point (Mirage 2000D / 2000C centreline: the station point is the fuselage hardpoint), the
     rack goes under that pylon (down to 1.0 m). Then `_lift_refine`: if the rack mesh alone is still > 1.8 cm from the airframe
     (nearest-sample distance, as the floating check), it is raised by the rest unless that makes it hit.
  d) written as `container_place` [0, lift / 67.2, 0] (game units, station axes) and used by every check (instances -> container_place).
     The 0.10 m rack-mesh-to-airframe floating test of Solver.evaluate applies after the offset (unchanged), so do the airframe / gear /
     self-overlap / clash checks of the rack + its stores.
- Sheet fields (FORMAT.md 3g, new section): `container_place`, `parts_hide`, `rack_fuel_kg` - only where they apply (other sheets
  byte-identical); older plugins ignore them (the rack then hangs at the station point as in 3.7.0 step 6).
- Plugin: NO new Harmony patch for the offset. Picking.Resolve turns `container_place` into a one-position in-memory group of the
  plugin's own (GroupSpec, value "<container>|{G}"); Plan.Build already writes such groups under plugin keys `<loadout>_G<k>_<j>Positions /
  Rotations` in [WeaponSystem<k>] (the 3.x in-memory group path, proven in game). The game itself then places the container
  (WeaponSystemHardpoint ctor, decompiled 2026-12-04: position = station + group offset + Euler(station rotation) x group position[k],
  rotation = station + group rotation[k]; a container is loaded there by LoadWeaponContainer and its rounds ride on its attachments; a
  one-position group adds no rack drag - StoreDrag.RackArea(1) = 0). Chosen over a postfix that moves instantiated GameObjects: no
  transform / LOD / damage-model / launch-point bookkeeping, works for the ready file and in-memory copies alike, saves and decks
  rebuild it from the loadout name. The single-store fallback (InMemoryRacks=false) stays on the station point.
  `parts_hide`: CountEntry.PartsHide -> PartPick.Hide -> Plan.HideList hides them unless another station's pick shows them on its own.
- Data: payload/racks.json alm_rk_cn_mer6 `stock_counts_on_rack` = plaaf_j-16, plan_j-15t, plan_sh-5 (the stock x6 on the ALM rack too).
- Signature: almracks element version 1 -> 4 (only the 110 ALM-rack aircraft re-solved).

### 2. RPK-10 fuel - findings (Seapower-Scripts 2026-12-04, decompiled ~/spdec_1204t; same as 261130) and implementation
- One fuel pool. WeaponSystemHardpoint.LoadWeaponContainer adds a container's [General] Fuel to obp._loadoutFuel (Fueltank stores add
  AmmunitionParameters._fuelMassInKg in createAmmunitionObjectInstance); AircraftLoader.ApplyLoadoutInfluences: _defaultMaxFuel =
  internal, _maxFuel = internal + _loadoutFuel. So alm_rk_rpk's Fuel=390 was already usable fuel in game (no ini type change needed;
  in-memory copies copy [General]). Fuel tanks are ammunition Type / subType Fueltank (_fueltankAmmunitionGroups).
- Drop logic (ObjectBase): UpdateEmptyDropTanks (1 s, in flight) -> DropFueltanks when _currentFuelMass <= _defaultMaxFuel + 1
  (doctrine EmptyDropTankRule: NeverKeep, WhenTankerAvailable without a tanker; AlwaysKeep keeps); threat check (missile / opposed BFM /
  gunfire) -> DropFueltanks(combatDrop) if CombatDropsTanks() (CombatDropTankRule Always, or WhenEmpty); WillDropEmptyTanks (planning);
  player order "Drop fuel tanks" (WeaponEntry) and LoadDropTankState (save) do the same. DropFueltanks: _maxFuel = _defaultMaxFuel,
  current fuel capped there, JettisonTankParts, every Fueltank store released by an engage task. A container is never released (only its
  rounds, one by one, by their own attacks); there is no "jettison all stores" command in the game.
- Problem without help: a combat drop / the drop order / a save reload deleted the RPK's remaining fuel (tank stays on), and real drop
  tanks were judged empty only after the RPK's fuel had burnt too.
- Implementation (plugin Core/PylonTanks.cs + Game/PylonTankFuel.cs): guarded Harmony prefix + finalizer on ObjectBase.DropFueltanks,
  UpdateEmptyDropTanks, WillDropEmptyTanks, CombatDropsTanks, LoadDropTankState: while they run, obp._defaultMaxFuel (and the clean range,
  scaled) includes the fuel of the ALM rack containers the aircraft carries (WeaponSystemHardpoint._containerStoreFiles alm_rk_* /
  alm3_alm_rk_*, [General] Fuel); the finalizer restores the exact values; nested calls raise once; aircraft without such a rack untouched;
  any error switches it off for the session. config.ini PylonTankFuel=true (new; false = game logic).
  Behaviour: RPK alone never triggers a drop; with wing tanks, these drop when fuel reaches internal + RPK; any drop (empty, combat,
  player order, save) releases only the Fueltank stores and keeps the RPK and its fuel; releasing the RPK's bombs releases only the bombs;
  "jettison all" = the Drop fuel tanks order = tanks only, the RPK stays (semi-permanent pylon tank). Sheets: RPK entries rack_mass_kg 100
  (empty) + rack_fuel_kg 390; the plugin counts it as fuel (filled with the loadout's fuel %, as the game does). Not verified in game.

### 3. J-16 / J-15T / SH-5: the stock x6 now on the ALM Chinese 6-bomb rack (J-16 W1S5-8, J-15T W1S7/8, SH-5 W3S2/4; stock presets keep the
  stock option). With the placement fix the J-16 / J-15T centre stations (W1S11/12) also moved from the derived plaaf_mer to the ALM rack.

### Rebuild, checks, tests
- Counts for the 110 aircraft (4 passes while the design settled; final = alm_racks v4), contacts / bays fresh, 110 sheets built, full
  456-sheet rebuild changed nothing (fixpoint): 0 stale counts / contacts / bays, no *_stale note; 3.6.0 default switches.
- Rack gap (scripts/rackgap.py now applies container_place + parts_hide; notes/rackgap_all_370b.json, notes/rackgap_370b_summary.txt):
  before 163 placements: <=1 cm 54, 1-2 cm 6, 2-3 cm 15, 3-10 cm 88 (median 4.5 cm, max 9.5 cm);
  after 397 placements: <=1 cm 359, 1-2 cm 38, none over 2 cm (median 0.7 cm, max 1.8 cm); rack check ok on all, none touching the gear.
  Raised 324 (median 0.12 m, max 0.53 m - MBD3 / MBD3-U2T on J-11B / H-6 / Flankers, where the station point is the stock store's centre),
  lowered 60 (to -0.68 m: Mirage 2000 centrelines under pyl_bomb_center), 13 unchanged.
- Recovered (notes/recovered_370b.txt): of the 583 ALM candidates rejected as 'floating' in step 6, 568 are offered now (the other 15:
  over the pylon weight limit); 0 still floating; +631 entries offered, 0 lost vs step 6; 137 entries moved from a stand-in to the ALM rack
  (96 H-6 plaaf_mer -> MBD3, 26 J-16 / J-15T plaaf_mer -> Chinese rack, 8 Su-24M / KM APU-60-2 twin-rail groups and 4 Su-27SM / Su-30SM
  AA-12 twin groups -> MBD3, 2 SH-5 MER -> Chinese rack, 1 Spanish Mirage III TER -> PM-3).
  Per aircraft: J-11B family 30 each, Su-24M 53 / Su-24KM 48 / Su-24A 29, Su-27K 36 / KU 40 / SM 32, Su-30M / MKK 22, Su-30SM 39, Su-33 14,
  H-6J/K/N 6 each, Hornet A+ 6 / C 7 / D 2, Super Hornets 4 each, RAAF F/A-18F 8, F1C / F1E 6, Mirage 2000C/D 2-7, MiG-27 4.
- Generator tests (ALM2_BUILD=~/alm370/build, ALM2_CHARTS=~/alm370/charts_snap): 28 modules, 258 OK (test_racks_370: 4 new - racks on
  their pylons, recovered loads, stock carriage hidden, J-16 x6; the Mirage 2000D centreline expectation updated).
- Plugin ./build.sh test: 268 / 268 in all three setups (no sheets; ALM2_STATIONS + ALM367_PAYLOAD = ~/alm370/install/Aircraft Loadout
  Manager, ALM367_HUNTER_INI = workshop 3850089912 sin_hunter_fga74.ini; installed sheets). New tests/Racks370bTests.cs (9): one-position
  group + plan keys, ready file placed, parts_hide in HideList (and kept when another pick shows the part), RPK fuel as fuel, pylon-tank
  rule (filter, AsInternal, drop arithmetic), shipped sheets. Racks370Tests: in-memory entries (source_group) always copies.
  Hunter FGA.74S: stations_hash 565d5e4a3babaa1c, 34 offered entries.
- Delta vs ~/alm371 (DELTA_vs_371.txt): 85 sheets, +1035 offered entries, 0 removed, 279 re-drawn; stations_hash / presets / stock
  options unchanged; 78 aircraft on 14 ALM racks. Vs installed (CHANGES_vs_installed.txt): 247 sheets, 216 with option changes, +3800,
  0 removed (sin_hunter_fga74 differs in stations_hash from the installed 3.5.1 sheet: the overlay stations, as before).
- Renders: review/racks370b/ - the 16 step-6 loads, the former worst cases (Mirage III PM-3, Mirage 2000D wing AUF 2, Su-24KM fuselage
  MBD3), recovered J-11B MBD3, Hornet C BRU-33, Mirage 2000D centreline AUF 2, F1C CLB 4, H-6K MBD3, Su-24M MBD3, J-16 x6 (24) + 3
  close-ups (J-11B, H-6K, Mirage 2000D centreline); contact_sheet_racks370b.png. Script scripts/render370b.py (ALM_SINGLE=1: close-up).
  The step-6 renders (review/racks370/*.png, 19 files) moved to review/racks370/_to_delete/.
- Install folder ~/alm370/install/Aircraft Loadout Manager (212.7 MB): DLL 3.7.0 sha1 ce6383fe6f807dc65e2d05b2fbe8a7e2c707f1d5, 456 sheets,
  23 ammunition (20 alm_rk_*), changelog first line = 3.7.0 (2026-12-07). Install script ~/alm370/install370.sh (NOT run): checks the DLL
  sha1, backs up every replaced file (+ DLL / changelog / _info.ini always) to _mod_backups/ALM_before_370_<date>/files, moves files the
  build no longer has to that backup's _to_delete (none today), copies, prints DLL sha1 / sheet count / diff check.

### Open questions (TASK_370b)
1. J-11B family W1S5/W1S6: the model has no pylon part for bombs there - the MBD3 now sits directly against the wing underside (raised
   0.44 m from the stock store's centre). OK, or should these stations keep no ALM rack?
2. Mixed look that remains where the user has not decided (stock count on a base-game rack beside ALM-rack counts): F-111C x6 usn_mer vs
   BRU-3A/A, F-5E (USAF / ROK / CH) x5 MER vs MER-5E, Dagger x6 usn_mer vs Nafgan, B-52D x4 MER117 / x6 MER vs the I-beam, Mirage III/5 x3 TER
   vs RPK / PM-3, CF-18 x3 MER vs BRU-33. Apply `stock_counts_on_rack` to them too?
3. RPK-10 fuel: logic verified against the decompile and unit-tested, not in game. AI fuel planning (Aircraft.RangeFuelKg drop stretch)
   still treats the RPK's fuel as droppable external fuel - small range-estimate effect, not patched.
4. Carriage classification (parts_hide) is geometric + the "pyl" name rule; a 2-level pylon without "pyl" in its name would be hidden.
