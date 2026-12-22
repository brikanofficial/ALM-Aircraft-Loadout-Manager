# Weapon config row: what ALM needs to write a weapon config file

Written by the builder, 2026-12-19, for the reference sheet threads (the ASW thread pilots the layout). A note only: no code
or build reads this yet. Field names are the game's own (Sea Power `ammunition\<store>.ini`); the lists come from a count of
the 479 base-game weapon files of the 2026-12-16 build. "Share" figures are the share of base-game files of that type with the field.

How to read the tables: **R** = required in the row; **D** = ALM can derive it when the row leaves it empty (rule given);
**T** = copied from the template store named in the row (a store of the same kind that exists in the game or a mod).
A row always needs a template store: models, effects, sounds, colliders, camera distances and every field not listed here
are copied from it. The row only has to carry what differs from the template or what a source gives.

## 0. Columns every row needs (any store type)

| Column | Meaning | Values / unit | |
|---|---|---|---|
| `alm_row` | marks the row as a config row | `config` (anything else: ALM skips the row) | R |
| `store_id` | file name ALM writes, without `.ini` | lower case, `alm_` prefix, letters digits `-` `_` (e.g. `alm_plab-50`) | R |
| `display_name` | name shown in game | text, the nation's own designation form | R |
| `nickname` | second name in the game's reference | text or empty | |
| `type_label` | type text in the game's reference | text (e.g. `Depth Bomb`, `AAM`, `ASW Torpedo`) | R |
| `description` | reference text | one or two sentences | |
| `game_type` | the game's `Type` | `Missile`, `Bomb`, `AerialRocket`, `Torpedo`, `AirDepthCharge`, `Sonobuoy`, `Container`, `Fueltank` | R |
| `template_store` | existing store to copy from | a store id that exists (base game first, else the mod and its Workshop id) | R |
| `version_of` | existing store whose stations offer this one | a store id; empty = a new family (then also `carried_by`) | R or `carried_by` |
| `carried_by` | aircraft that carried it, when not simply "wherever `version_of` is" | sheet ids or plain names, `;` between; `not: <aircraft>` to leave one out | |
| `mass_kg` | all-up mass of one store | kg | R |
| `length_m`, `diameter_m`, `span_m` | body size (span = fins or wings open) | m | R for a stand-in mesh check, else wanted |
| `ioc_year` | first service with the designer nation | year | R |
| `foc_year` | full service | year | D: `ioc_year` + 2 |
| `retired_year` | out of service | year or empty | |
| `nation_years` | first year per operator | `Nation=Year; Nation=Year`, game nation names (`US`, `Soviet`, `South_Korea` ...) | |
| `mesh` | 3D model to use | `template` (the template's own), another store id, or `new` (someone must model it) | R |
| `mesh_note` | how far the stand-in is from the real shape | text | when `mesh` is a stand-in |
| `source`, `confidence` | where the figures come from | URL or book + page; `High`, `Medium`, `Low` | R |
| `notes` | anything that does not fit | text | |

One row per variant or sub-variant that differs in any field ALM writes (mass, warhead, seeker, range, years). Two variants
that differ in none of them are one row with both names in `display_name` / `notes`.

## 1. Fields by store type

Units are the game's: ranges in nautical miles, altitudes and depths in feet, speeds in knots, mass in kg, error radius and
fuze distance in meters. A row may give metric figures in clearly named columns (`range_km`, `depth_m`, `altitude_m`,
`speed_kmh`); ALM converts. Keep one unit per column.

### All weapons with a warhead (missile, bomb, rocket, torpedo, depth charge)

| Field | Values / unit | |
|---|---|---|
| `TargetType` | `AAW`, `ASuW`, `ASW` | R |
| `SecondaryTargetType` | same list or empty | |
| `LandAttackCapability` | `All`, `Installation`, `Mobile`, `ShoreTargetsOnly`, combinations with `,`, or empty | R for air-to-ground |
| explosive mass `explosive_kg` and filler name | kg, text | R |
| `WarheadType` | 0 blast-fragmentation, 1 armor piercing, 2 HEAT, 3 illumination, 4 cluster, 5 runway cratering | R |
| `Power` | game number | D: 3 x sqrt(`explosive_kg`), the rule used for the PLAB stores; nuclear: 1000 x cube root of kt (the mod rule seen in Cold War US Air Power) |
| `ImpactSize` | `Small`, `Medium`, `Large`, `VeryLarge` | D from `explosive_kg`, else T |
| `Penetration` | `Minor`, `Moderate`, `Heavy`, `Always` | T |
| `FuzeProximityDistance` | m; empty = impact fuze | R when it has a proximity fuze |
| `WarheadReliability` | 0 to 1 | T |
| `AmmoPoints` | supply price | D: = `mass_kg` for unguided stores; T for guided |
| `IRSignature`, `RCS` | `VerySmall`, `Small`, `Medium`, `Large` | T |

### Missile (171 base files)

| Field | Values / unit | |
|---|---|---|
| `GuidanceType` | 0 none, 1 IR, 2 semi-active radar, 3 active radar, 4 anti-radiation, 5 laser, 6 TV (the template's number where the type is another) | R |
| `MidCourseCorrection` | 0 none, 1 radio command, 2 wire | R |
| `MinLaunchRange`, `MaxLaunchRange` | nmi | R |
| `MaxVelocity` | knots (give Mach and altitude if that is what the source has) | R |
| `MinLaunchAltitude`, `MaxLaunchAltitude` | ft | wanted for air-launched |
| `MinAttackAltitude`, `MaxAttackAltitude` | ft (target height band) | wanted for AAM / SAM |
| `SeaSkimmingAlt` | ft | R for sea skimmers |
| seeker: `SeekerFOV` (deg), `SeekerActiveRange`, `SeekerPassiveRange` (nmi) | | wanted, else T |
| `MaxTurnG` or `MaxTurnRate` | g, deg/s | wanted, else T |
| aspect for IR missiles | `rear` / `all-aspect` | R for IR AAMs (the sheets already split these) |
| `AirLaunched` | true / false | R |
| `Acceleration`, `AccelerationTime`, `SustainerAcceleration`, `MaxFlightTime`, `DragCoefficient`, `VelocityBleed`, loft fields, `SeekerGain`, `SeekerReliability`, `LaunchReliability`, `AntiCountermeasuresBonus`, `AntiJammerBonus`, `KillProbability`, `SelfDestructDelay`, `TerminalApproachDist` | game tuning | T. A row may add `motor_burn_s` and `counter_countermeasures` (`none`, `basic`, `good`) as hints; ALM does not invent these numbers |

### Bomb (35 base files), guided or not

| Field | Values / unit | |
|---|---|---|
| `GuidanceType` | 0 for iron bombs; 5 laser, 6 TV for guided | R |
| `CircularErrorRadius` | m | R for unguided (source figure or T) |
| `MinLaunchAltitude`, `MaxLaunchAltitude` | ft | R |
| `MinLaunchRange`, `MaxLaunchRange` | nmi (glide range for guided / retarded) | T, R for glide bombs |
| retarded or not, cluster submunition count | text | R (decides the template) |

### Aerial rocket (7 base files) and its pod

The round is `AerialRocket`; the pod is a `Container` (below). One row for the round, one for each pod.

| Field | Values / unit | |
|---|---|---|
| `MaxVelocity` | knots | R |
| `MaxLaunchRange`, `MinLaunchRange` | nmi | R |
| `CircularErrorRadius` | m (or dispersion in mils, ALM converts at 1 km) | R |
| `Acceleration`, `AxialRotation`, `MaxTurnRate` | | T |

### Torpedo (62 base files)

| Field | Values / unit | |
|---|---|---|
| `GuidanceType` / homing | `active`, `passive`, `active/passive`, `wire`, `straight-running`, `wake` | R |
| `SearchVelocity`, attack speed | knots | R |
| range at speed | nmi (or m) at knots | R |
| `MaxDepth`, `DefaultDepth` | ft; minimum water depth if a source gives one | R |
| `MinLaunchAltitude`, `MaxLaunchAltitude`, max drop speed | ft, knots | R for air-launched |
| `SeekerActiveRange`, `SeekerPassiveRange`, `SeekerFOV` | nmi, deg | wanted, else T |
| `SearchMode`, `ReattackMode` | circle / snake, yes / no | wanted, else T |
| `TargetType` | `ASW`, `ASuW` or both (secondary) | R |
| noise fields, propeller sections, sounds, `SeekerGain`, spoof times | | T |

### Depth charge / depth bomb (`AirDepthCharge`, 3 base files)

| Field | Values / unit | |
|---|---|---|
| `SinkRate` | m/s | R |
| `MaxDepth` | ft (deepest fuze setting) | R |
| `MinLaunchAltitude`, `MaxLaunchAltitude` | ft | R |
| max release speed | knots | wanted (kept in the notes; the game has no field) |
| parachute or not | yes / no | R (decides the template) |
| `FuzeProximityDistance` | m (lethal radius against a submarine if that is what the source gives) | R |
| `CircularErrorRadius` | m | T |

### Sonobuoy (16 base files)

| Field | Values / unit | |
|---|---|---|
| kind | `passive omni`, `passive directional`, `active`, `bathythermograph`, ... | R |
| `OnBoardSystems.Sonar` | the game sonar system it uses: a system id that exists, or the figures for a new one (frequency band, source level, detection range) | R |
| `SonarDepth` | ft, each selectable depth | R |
| `LifeTime` | seconds (give hours, ALM converts) | R |
| `TransmitterRange` | nmi (radio link) | wanted, else T |
| size class (A, B, F, G ...) and `mass_kg` | | R (decides which launchers and chutes take it) |
| `MinLaunchAltitude`, `MaxLaunchAltitude` | ft | wanted, else T |
| parachute fields, antenna mesh, sounds | | T |

### Pod and other `Container` (41 base files): rocket pods, gun pods, jammer and sensor pods

| Field | Values / unit | |
|---|---|---|
| `mass_kg` | empty pod, and loaded | R |
| `Ammunition` | the round's store id (its own row if new) | R for weapon pods |
| `NumberOfAttachments` | tubes / rounds | R |
| `SalvoFireAmount` | rounds per trigger pull | wanted, else T |
| tube positions | | T (from the mesh) |
| what a non-weapon pod does | jammer bands, sensor type, the game system it stands for | R: ALM can only make it work if a game system exists to point at |

### Fuel tank (`Fueltank`, 32 base files)

| Field | Values / unit | |
|---|---|---|
| `Fuel` | kg of usable fuel (give liters or US gal and the fuel type; ALM converts at 0.8 kg/l unless told) | R |
| empty tank mass | kg | R |
| jettisonable | yes / no | wanted |

### Rack (multiple ejector racks, launch rails, adapters)

Racks have their own file form (a `RackData` section with attachment positions, no warhead or guidance).

| Field | Values / unit | |
|---|---|---|
| designation and what it hangs on | text | R |
| `NumWeaps` | stations on the rack | R |
| `LoadLimit` | kg per station and for the whole rack | R |
| `LengthLimit` | m, longest store | wanted |
| rack mass | kg | R |
| lug spacing | 14 in / 30 in / 250 mm ... | R |
| station positions and angles | m, deg | from a drawing if one exists, else ALM fits them to the mesh |
| stores cleared on it, per aircraft | list | R |

## 2. How I can read the rows

I have no Google access, so a file has to be on the PC.

- Best: one **.tsv** per sheet (UTF-8, tab-separated, first line = column names) in
  `ALM2\research\weapon-config-row\`, named after the sheet (`asw.tsv`, `air-to-air.tsv` ...). An **.xlsx** export of the
  whole workbook works too if the config rows are on one tab named `ALM config`.
- One header row, column names exactly as in section 0 and in the tables above (game field names for game fields, the plain
  names for the others). Extra columns are fine; I ignore names I do not know and list them back.
- Mark a config row with `alm_row = config`. Leave research rows as they are; without the mark I skip them.
- One store per row, no merged cells, no figures in cell comments or colors. An unknown value is an empty cell, not `?` or `n/a`.
  A figure with a doubt goes in the cell with the doubt in `notes`.
- Plain numbers in number cells (no units inside the cell, `.` as decimal point). The unit is in the column name.
- Keep `store_id` stable once a store has shipped: saved loadouts name it.
- Tell me the file is there and its revision or date; I report back the rows I could not use and why before anything is built.

## 3. What was awkward in the alm_plab-250-120 and alm_plab-50 drafts

- **Explosive mass and filler** were in running text, and the game's `Power` had to be worked out by a rule I chose
  (3 x sqrt(kg)). A column for explosive mass, and Brikan's OK on the rule, would settle it for every store.
- **Game units**: the sheet had metric figures (release height 100 to 2,000 m, depth 300 m, up to 750 km/h); the game wants
  feet and nautical miles. Named unit columns avoid conversion slips.
- **Sink rate and deepest fuze setting** were given as "up to"; the row should say which single figure the store uses.
- **No game field** for maximum release speed or parachute: they decide the template but were only in the text.
- **Template and mesh** were my guess (FAB-250 mesh as a stand-in for a 1.5 m x 0.24 m charge). The row should name the
  template store and the mesh, with the real length and diameter so the stand-in can be checked.
- **Which store it is a version of and who carries it**: I put both under wp_plab-100 and left the PLAB-50 off plan_ka-28 from
  the text; `version_of` and `carried_by` (with `not:`) make that explicit.
- **Years**: one IOC per store went in; FOC was IOC + 2 by rule, and the per-nation years were not used. The row should carry
  `ioc_year`, `foc_year` when sourced, and `nation_years`.
- **Name, type label and description** for the game's reference were written by me; they belong in the row.
- **Lethal radius / fuze distance, reliability, error radius** had no source figure and came from the PLAB-100 file; the row
  can leave them empty (template) but should say so rather than leave me to assume.

## 4. Decisions since this note (2026-12-19, relayed by the coordinator)

- Brikan, ASW sheet thread cards, 10:48 UTC: scope "Every variant, full file" (ALM builds a complete config file for every
  variant from its row); fill "Real world, else game store, Power sqrt".
- The tab is "ALM config", one per sheet; `alm_row` is `config` (a full file) or `hold` (nothing can carry it yet); `use` rows
  were dropped. Extra columns: "page and variant", `replaces`, `fill_basis`. A tab "ALM nations" maps operator codes to game
  nation names (61 codes). `replaces` is information only until Brikan says, per row, to hide a game store.
- Still a pilot until Brikan has looked at it; no code reads the tab yet.
- Layout (Brikan, 11:01 UTC): no separate tab; the ALM config row is the last row of each block's specification grid
  (SPEC-in-block.md, nations.tsv in this folder). The builder reads the xlsx export by header names (column A = Store row),
  values only, standard library; reports skipped rows, unknown columns, unmapped codes and unknown aircraft ids.
- `replaces` (coordinator's report of Brikan's card answer, project chat, 11:17 UTC: "Show only the ALM store"): on every
  config row, the game or mod store named in `replaces` is hidden from what a player builds, on every aircraft, in favor of
  the ALM store; premade loadouts still use the game store. Not part of 2.0.5; nothing is built until the pilot is reviewed.
