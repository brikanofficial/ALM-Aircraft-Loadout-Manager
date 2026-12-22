# Sheets after TASK_349c (part-contact override) - report (2026-12-05)

Status: **sheets regenerated and tested, not installed; the plugin did not change** (DLL sha256
21fba1af497acfb14f3022bd996cfce63f5911e257cfc6d4b3eca7dcc2193083 = installed 3.4.8). Manifest
ae0c00a3cce4864c756176133f50104d70493cab8d510209e07d7c9b3bcc779b (was 50d23c95...); only `iriaf_f-4e.json` differs (field `conflicts` only),
rebuild deterministic. Tests: generator 106 OK (new test_contacts override test), plugin 183 OK.

**What changed**: `overrides.json` gets a kind `part` for the part-contact step (applied by `build` when it merges build/contacts; no
contacts re-run needed): `{aircraft, kind: "part", part, stations, shown_by, store, reason, reviewed}`. A matching contact stays in
build/contacts and, where the geometry check has no row for the pair, is written to the sheet with `enforce` false and the reason in
`override`; a row the check wrote is left as it is. Entry added: iriaf_f-4e, part MAU-12_Adapter, stations W1S10 / W1S11 / W1S12 / W1S13
(AIM-9 stations L5 / R5 / L3 / R3), reason "model artifact: oversized rail pieces in the IRIAF MAU-12_Adapter mesh (user)".

**iriaf_f-4e rows**: L5 AIM-9J vs L4 BL755 TERBL755 and vs L4 Mk 82 TER, and the R4 / R5 mirror: `part` MAU-12_Adapter, enforce true
-> false with the override (4 blocks gone; the finding stays in the sheet and in build/contacts). L5 AIM-9J vs L4 GBU-10 (and R4 / R5):
back to the geometry check's own row - a zero-gap store-against-store `clearance` that blocks under the 3.4.5 touching rule, as in 3.4.7
(the GBU-10 itself touches the AIM-9J; on the USAF F-4E the same pair is an overlap). The 3.4.8 contacts step had relabelled these two
as `part` rows. They are not adapter contacts, so the override leaves them; freeing them would need a `conflict` override (user's call).
L3 / R3 AIM-9J have no MAU-12_Adapter contact (their GBU-10 rows are also store-against-store, unchanged). Maverick vs L3 / R3
(MAU-12_LAU-7) stays as decided.

---
(TASK_349b report follows.)

# Sheets after TASK_349b (rack models) - report (2026-12-05)

Status: **sheets regenerated and tested, not installed; the plugin did not change** (DLL = installed 3.4.8, sha256
21fba1af497acfb14f3022bd996cfce63f5911e257cfc6d4b3eca7dcc2193083). Manifest `LC_ALL=C sha256sum *.json | sha256sum` =
50d23c95482188e45fcda8e1d95d3953db9ee20fb086454c1b7b367e23e34d2a (was 60457e7f...; 9 sheets differ; rebuild deterministic; stations_hash
unchanged). Tests: generator 105 OK (new test_parts rack-model test, fails on the old derive), plugin 183 OK over build/stations;
blocking audit all zeros (relations 4438 -> 4430). **Install**: replace `stations/` with `ALM2/build/stations/*.json`; optionally
`dist/changelog.txt` (one new line).

**Cause (coordinator's finding, confirmed)**: usaf_f-4e `[WeaponSystem1CAS]` (Rockeye on TERBL755 at Left 4 / Right 4) does not hide
LAU-88_Left / _Right. The part rule took that as evidence (`LAU-88_Left shown when Left 4 group TERBL755`), and the contacts step then found
the L3 / L5 Sidewinders touching that LAU-88. The TER bombs are 0.14 m from the LAU-88 model; they hang on TER_Rack_Left.

**Fix (`alm2/parts.py` derive, generic, geometry only)**: a part whose name without side word and "rack" is a rack an option uses at
its spot (group / rack label / TER-MER family; station within 0.30 m of the part or stores within 5 cm) is that rack's own model: only
the options that use the rack show it, plus stores parented to it and stores that hang on it (within 5 cm). A stock loadout that merely
fails to hide it goes to `differs`. The "hang on it" exception keeps plaaf_j-16 `MER_rack_C`, which stock deliberately shows with every
heavy store on L3 / R3 (and hides the outer pylon for); without it 6 J-16 presets would no longer look like stock. The floating sweep
does not give a rack model to a store that neither uses nor touches it. Parts geometry, counts and contacts were re-run where their
inputs changed (counts / contacts signatures include the part rules: 9 aircraft each); no stale notes anywhere.

**Sheets whose blocks change** (enforced part blocks 583 -> 575, still 49 aircraft):
| aircraft | blocks removed | other changes |
|---|---|---|
| usaf_f-4e | L4 Rockeye TERBL755 vs L3 / L5 AIM-9, R4 vs R3 / R5 (4, part LAU-88) | R4 GBU-10 x1 now clears R5 AIM-9 (mirror of L4 -> L5, recomputed counts); LAU-34 / LAU-88 rules own-wing only |
| rok_f4e | L4 BL755 TERBL755 vs L3 / L5 AIM-9, R4 vs R3 / R5 (4) | R4 GBU-10 x1 clears R5 (mirror); LAU-34 / LAU-88 rules |
| iriaf_f-4d | - | R4 GBU-2 x1 clears R5 AIM-9E (mirror); LAU-34 rules own-wing only |
Kept as asked: L4 AGM-65 (LAU-88) vs L3 AIM-9 and the mirror on usaf_f-4e, rok_f4e, iriaf_f-4e.

**Rule-only changes, no block change** (what shows in custom loadouts): iriaf_f-4e (LAU-34 / LAU-88 own wing, LAU-88 not with BL755
TER), iaf_f-4e_kurnass (LAU-34 / MER / TER own wing; TER no longer with the Sidewinder), spa_f-4c (TER own wing), spa_av-8b_plus (TER
own wing, not with the tanks / Mk 83 on L2 / R2 - stock presets now reproduced 19 / 19, was 18), usn_s-3a / usn_s-3b (TER own wing).

**Still blocked on the IRIAF F-4E (not a rack model, for the user to judge)**: L5 AIM-9J vs L4 BL755 TERBL755 / Mk 82 TER / GBU-10
(and the mirror) - part MAU-12_Adapter, which IRIAF stock deliberately shows with every TER / GBU-10 loadout (Strike, StrikePrecision,
CAS) and hides otherwise; the IRIAF AIM-9J model on L5 cuts it (0.001 m; on the USAF F-4E the Sidewinder stays 4.7 cm clear). If the
user sees no clash in game, the IRIAF AIM-9J position or the adapter would need a look.

---
(3.4.8 report follows.)

# ALM plugin 3.4.8 + sheets (TASK_349) - report (2026-12-05)

Status: **built and tested, not installed.** DLL sha256 21fba1af497acfb14f3022bd996cfce63f5911e257cfc6d4b3eca7dcc2193083 (3.4.8; game
references checked: Seapower-Scripts 50 types / 139 members, 0 missing). Sheets: 433, format revision 10 unchanged, 69 differ from the
installed ones; manifest `LC_ALL=C sha256sum *.json | sha256sum` = 60457e7fc04fbee28b70d98d4d01d2ce2e3e3d3700d032bbbeace92488477e1c
(rebuild deterministic; stations_hash and station ids unchanged -> saved loadouts keep working). Tests: generator 104 OK (3 new in
tests/test_contacts.py, test_layout F-14 row, golden digest ignores `contacts_*` notes like `counts_*`), plugin 183 OK over
build/stations (new MergeTests 2, DeckListTests 3; Rev7 / RowGridTests F-14 expectations). Against the installed (old) sheets the two
F-14 row expectations fail (Rev7, RowGridTests) until the new sheets are installed - install DLL and sheets together.

**Install**: `dist/AircraftLoadoutManager.dll`, `dist/_info.ini`, `dist/changelog.txt` -> the mod folder; replace `stations/` with
`ALM2/build/stations/*.json` (433). Icons / strips unchanged. The 3.4.7 DLL must not run with these sheets (it does not know `merged`:
Left 3 / Right 3 would drop out of the F-14 row).

## A - F-4E AGM-65B x2 on the LAU-88 (Left 4 / Right 4)
- **Positions**: the game's own group `LAU-88_Left` / `LAU-88_Right` (bottom rail 0.40 m below the station, side rail 0.40 m outboard,
  rolled +-90 degrees); ALM writes the same group (stock option `1.3:usn_agm-65b|LAU-88_Left`), so the positions are identical. Not an
  ALM rail choice.
- **What touches**: the two rounds do NOT intersect each other (about 2.5 cm apart at the fins; the old check measured 1.3 cm = tight
  fit under the 5 cm margin). The LAU-88 rails reach about 9 mm into the rounds (a mount contact in the game's own data; every rack has
  some, e.g. MER 3.3 cm - not flagged). The real clip: the side round cuts through the **MAU-12_LAU-7 shoulder adapter** that the inner
  shoulder Sidewinder (Left 3 / Right 3) shows; with L3 empty the adapter is hidden and nothing clips (Left 5 / Right 5 were already
  blocked).
- **Why the check missed it**: (1) the check's airframe context is the option's first stock loadout (AntiArmor), which hides the
  adapter; (2) parts shown by OTHER stations were never tested against a store; (3) 2 cm point samples and the carrier exclusion
  cannot see thin intersections (fins, rails, adapters).
- **Fix (generator, new step `python3 -m alm2 contacts`, `alm2/contacts.py` + `geo.tri_contacts`)**: exact triangle tests (edge vs
  triangle on box-overlap pairs, about 2 s per aircraft). (1) the rounds of every count arrangement with 2+ positions against each
  other (not bays / buoys / containers); (2) every stock option against every optional sub-model with `shown_when` rules (own side or
  centre; not its own carrier, not a part it shows itself). Build merges the results (stale / missing results are not merged and get
  a note). Result on the F-4E: Left 4 AGM-65 blocks Left 3 AIM-9 and vice versa, mirrored on the right - usaf_f-4e, iriaf_f-4e,
  rok_f4e. The stock AntiArmor preset is unaffected (no Sidewinder on L3 / R3).
- **Stock geometry**: the AGM-65 pair itself does not clip, so nothing to fix in the rack. Stock never loads the Sidewinder on L3 with the
  Mavericks on L4. To allow it, the game data would need the side rail of `LAU-88_Left` / `_Right` moved clear of the MAU-12_LAU-7
  adapter (outboard / lower; not measured how far) or the adapter placed differently; stock stays as defined.

## A - the fixed check over all sheets
- **583 new enforced `part` blocks on 49 aircraft** (5 more rows left unenforced: a stock preset carries both). Most: AV-8B+ USMC 62 /
  Italian 52 (TER `Ter` / `Ter2` that L4 / L6 show vs missiles / pods on L5, and the inner mirror), F/A-18E/F family 32-44 each
  (launcher rails `aam_point*` / `agm_point` / `bru-61a_left` of a neighbouring station), Mirage 2000-5 Greece x3 17 each (belly
  pylons / Damocles), AH-64E 16 (Hellfire racks), Tornado IDS / IDS 95, Alouette II / III, Mirage 2000D RMV / 2000 family, J-11B
  family, Lynx / Wasp / Scout, MH-60R / S, SH-60B late, ROK MH-60, CF-18 / F/A-18A+ / D, CP-140 late, EP-140B, F-14B (ALQ-167 on R2
  shows TARPS: blocks R1 Phoenix / GBU-16 / Mk 84 / Rockeye), F-4J (LAU-17_LAU-7), Taifun, AH Mk1.
- **Generated arrangements removed (not stock, rounds clip each other)**: Spain F-4C BR-250 x2 on Left 4 (derived) / Right 4 (mirror),
  x4 and x5 on Centre 2 (derived). 4 in total.
- **Stock arrangements that clip (kept, note `stock_rack_clips`)**: 124 notes on 25 aircraft - Rafale B / C / M (fr_ / exp_, also _l)
  SBU-38 / 54 / 64 x3 on the AASM rack; F-4D / IRIAF F-4D M117 x2 / x4 (TER / MER); Spain F-4C BR-250 x3 / x6, LAU-3A x3; B-52D M117 x4;
  F/A-18E / F family GBU-53 x4; EP-140B AGM-65 x3; AB-47J SSQ-41 x6; Ka-29 AT-6 rack x2; Taifun FAB-500 x2.
- **Not blocked (a decision for the user)**: contacts of a store with a part that a station of ANOTHER pylon group shows - 1057
  (aircraft, station, part) cases on 152 aircraft (most on F/A-18E/F, Tornado IDS, Gazelle, AV-8B+, H-6). Often a pylon / adapter
  whose rule says it shows with any store of a far station; blocking them all would be too broad without a review. Counted in
  build/contacts/, not written to the sheets.

## B - F-14 merged squares (data-driven)
`alm2/layout.py` `MERGES` (usn_f-14a, usn_f-14b, iriaf_f-14a only): Left 2 + Left 3 -> `L2/3` "Left 2/3", Right 2 + Right 3 -> `R2/3`
"Right 2/3". Sheet: row item `merged` / `name`, `layout.merged`, members' station `row` `merged`. Top row L6 L5 L4 L2/3 C1 R2/3 R4 R5 R6
(IRIAF: L5 L4 L2/3 C1 R2/3 R4 R5) with L1 / C2 / R1 under their pylons. Plugin (generic): `Layout.RowItem.Merged / Name`,
`Layout.MergeSet`; `Editor.Pick` empties the other members when a store goes on one (also for the mirror pick); the square and close-up
show the union of the members' options, each pick goes to its own game station (Phoenix -> 2,1 / 2,2; Sparrow / Sidewinder -> 1,5 /
1,6), Empty clears all members; mirror pairs member to member. Pallet split, pallet blocks and clears unchanged (sheet rows identical to
3.4.7). No stock preset loads both members; saved loadouts load as before.

## C - aircraft list only on board
`Deck.Editable` now lists the deck's types with `VehicleTypeOnBoard.Numbers > 0` (the game counts neither readying / launching nor
airborne aircraft there) and a sheet (`Core/DeckList.OnBoard`); before it listed types with airborne / ordered aircraft and fell back to
all types. The list is rebuilt on every refresh (5 per second), so launch, landing, loss and moves show within a second. When the
selected type leaves, the type after it in the previous list that is still on board is selected (else the nearest before it;
`DeckList.NextAfter`); an empty list says "No aircraft of a supported type on board (aircraft that are readying, launching or in
the air are not listed)."

## D - helicopter selection flashed back
Cause: `SyncFromFlightDeck` adopted the Flight Deck panel's selection on every refresh; a type that the Flight Deck list did not hold
(its list is rebuilt only on some events, and holds only types with Numbers > 0) could not be selected there, so the Loadout tab took
the Flight Deck's old selection back. Fix: `Core/DeckList.FollowSelection` follows the Flight Deck only when ITS selection changes, and
notes what the Loadout tab told it. In-game steps: TESTPLAN 3.4.8 items 1-2.

---
(TASK_348 report follows.)

# Sheets after TASK_348 (forward mounts in the top row) - report (2026-12-05)

Status: **sheets regenerated and tested, not installed; the plugin did not change** (dist DLL = installed 3.4.7, sha256
b3e1d5cc28b24a93c2237736343e86de2a99b6aace36d8cb416ec0dfb6a227c1). Generator `alm2/layout.py`: a side slot more than 0.5 m in front of
its pylon becomes its own top-row station, placed by lateral position (x tie within 0.02 m: on the pylon's outboard side - left for
L, right for R, before it for a centre station). Format revision stays 10. Tests: generator 101 OK (1 new + 2 expectations), plugin 178
OK over the new sheets (RowGridTests F-14A and Rev7 reference row updated; against the old installed sheets those two fail until the
new sheets are installed). **Install**: replace `stations/` with `ALM2/build/stations/*.json`; manifest
`LC_ALL=C sha256sum *.json | sha256sum` = 7c387378859386395176ccb945ffe0cf8ac5e4b40fc42347186ffedad1a0baf7.

**Changed sheets** (10; only `layout.row` and the stations' row fields `row` / `row_order` / `slot_of` / `slot_order` changed - ids,
names, options, conflicts, clears, presets, parts and stations_hash are identical):
| aircraft | promoted (forward of pylon) | row before -> after |
|---|---|---|
| usn_f-14a, usn_f-14b | L3 / R3 of L2 / R2 (1.21 m) | L6 L5 L4 L2[L3\|L1] C1[C2] R2[R1\|R3] R4 R5 R6 -> L6 L5 L4 L3 L2[L1] C1[C2] R2[R1] R3 R4 R5 R6 |
| iriaf_f-14a | L3 / R3 of L2 / R2 (1.21 m) | L5 L4 L2[L3\|L1] C1[C2] R2[R1\|R3] R4 R5 -> L5 L4 L3 L2[L1] C1[C2] R2[R1] R3 R4 R5 |
| usn_f-4j | L6 of L7, C1 of C2, R6 of R7 (1.28-1.30 m) | L7[L6] L4[L5\|L3] L2 L1 C2[C1] R1 R2 R4[R3\|R5] R7[R6] -> L6 L7 L4[L5\|L3] L2 L1 C1 C2 R1 R2 R4[R3\|R5] R7 R6 |
| iriaf_f-4e | C1 of C2 (1.28 m) | ... C2[C1] ... -> ... C1 C2 ... |
| ara_s-61d-4 | L2 / R2 of L1 / R1 (3.53 m) | L1[L2] Buoys R1[R2] -> L2 L1 Buoys R1 R2 |
| mm_sh-3, mm_sh-3_91 | L2 / R2 of L1 / R1 (1.28 m) | L1[L2] Buoys R1[R2] -> L2 L1 Buoys R1 R2 |
| fr_m2kd | R1 of R2 (4.29 m) | L3 L2 L1 C R2[R1] R3 R4 -> L3 L2 L1 C R1 R2 R3 R4 |
| mr_gripen_jas39e | R2 of R1 (2.54 m) | L4 L3 L2 L1 C R1[R2] R3 R4 R5 -> L4 L3 L2 L1 C R1 R2 R3 R4 R5 |
18 stations on 10 aircraft, as the coordinator's scan. F-4J L6 / R6 sit at the same x as L7 / R7 (tie: outboard side). Mirage 2000D R1
and Gripen E R2 have no left counterpart (asymmetric stations in those mods).

---
(3.4.6 report follows.)

# ALM plugin 3.4.6 - report (2026-12-05)

Status: **built and unit-tested, not installed.** dist/AircraftLoadoutManager.dll sha256
7fd13ebfa84f71c5e9aa331e7ef72ebb7b2274f4057d69f0ff80dbe4aa3d3433, version 3.4.6 (base: the installed 3.4.5 incl. the coordinator's
Conflict.DistanceM / Blocks change, kept). Plugin tests 177 OK (174 + 3 new) over build/stations and over the installed sheets (identical
files). **Install**: `dist/AircraftLoadoutManager.dll`, `dist/_info.ini`, `dist/changelog.txt` -> the mod folder. Sheets and icons
unchanged.

| # | TASK_346 | Built | Where |
|---|---|---|---|
| 1 | top row | mains 42 x 38 at a 47 px pitch, centred (Bay = 2 columns) | `Core/RowGrid.cs`, `LoadoutView.DrawRow` |
| 2 | second row | slots and rocket pods FULL SIZE with the mains' content (32 px icon, id, ×N, hatch); each group's slots in a contiguous span of free columns that includes the pylon's column, layout order; left groups left to right taking the leftmost span, right groups right to left the rightmost, centre groups centred; another pylon's column is never used (so every group keeps its own column); Buoys under a Bay = a 2-column cell in row 2 | `RowGrid.Of` |
| 3 | outlines | one closed path per group around the pylon and its spans (I / L / upside-down T, a staircase with a third row), 1 px #6A6D72; #C9CBCF + faint fill when the pylon or a slot is selected; single stations none | `RowGrid.Outline` / `PathData`, `Noesis.Path` behind the squares |
| 4 | third row | the largest span that fits goes in row 2, the rest one row down under the same rules | `RowGrid.Of` |
| 5 | height / scroll | row height = rows used x 42 + 4 (2 rows 88 px as the mock); wider than the window -> ‹ › scroll sideways, no shrinking | `DrawRow` |

Expected placements hold (F/A-18E L6{L7,L5} columns 1-2, L3{L4,L2} 3-4, R3{R2,R4} 6-7, R6{R5,R7} 8-9; F-14A C1{C2} I, L2{L3,L1} under
L4 + L2, R2 the mirror). All 433 sheets: no overlaps, every slot / pod placed once, every group connected. Mirror symmetry holds on every
sheet whose layout is symmetric (360 checked), except where a side group sits on or reaches the centre column, where no mirrored placement exists
(12, listed in the test: J-11 x6, Mirage III Spain, SH-60B Block 1 x2, MH-60R P2, MH-60S, SH-60B late).

**Third row** (4 aircraft): spa_mirage_iii (R1 group: R2 R3 in row 2, R4 in row 3 - the L1 group takes the centre column first),
usn_sh-60b_late and usn_mh-60r_p2 (L3 group: L6 L5 L4 in row 2, L2 in row 3), usn_mh-60s (3 columns: L1 and R3 R5 in row 3). Tornado
IDS (5 slots per pylon) and MH-60R fit in two rows. Widest rows: Rafale B / C / M (12 columns, about 565 px) scroll at the minimum window.

---
(3.4.4 report follows.)

# ALM plugin 3.4.4 - report (2026-12-05)

Status: **built and unit-tested, not installed.** dist/AircraftLoadoutManager.dll sha256
2a536f757d28d19774413777d2d274c9026b88af236633c8f4fd22f42f2da601, version 3.4.4 (compiled against the 0.9.3-261204 game DLL; all 51
types / 147 members it references exist there). Tests: plugin 170 OK (over build/stations and over the installed revision-10 sheets),
generator 100 OK. **Install**: `dist/AircraftLoadoutManager.dll`, `dist/_info.ini`, `dist/changelog.txt` -> the mod folder;
`ALM2/build/stations/*.json` -> `stations/` (433, revision 10; manifest `LC_ALL=C sha256sum *.json | sha256sum` =
c5d3d87a9cb095149380ce181ec692988ba93be08824db19dd9c24691bd59031). Icons unchanged. Against the installed sheets 13 files differ: the 3
F-14 sheets (split + blocks) and 10 sheets whose mirror relations now sit on a fixed entry (same relations; fix_blocking iterated a set,
so the holder changed from run to run - now sorted). stations_hash unchanged everywhere: saved loadouts stay valid.

| # | TASK_344b | Built | Where |
|---|---|---|---|
| 1 | family row = label | darker plate (#1E1F22, quiet border), icon + designation + nickname + "×N", no click / hand / hover change, tag = family name, right-click nothing; nothing loads "the latest" any more (the type page icon still shows the newest available store, display only) | `LoadoutView.StoreLabel`, `CloseUp.StorePage` (FamilyRow.Latest -> Shown, display only) |
| 2 | a button per version | every version, also single-version families (GBU-24, AGM-154C); dimmed + inert outside the year / nation, loaded one outlined | `CloseUp.StorePage` / `VersionButton` |
| 3 | close-up left column | column 143 px (2 x 62 + 6 + padding); side slots in a non-wrapping horizontal panel; main + slots in a Viewbox that only shrinks (low windows, 3-5 slots: Tornado IDS, MH-60R) | `LoadoutView.CloseUpOf`, `Panel` |
| 5 | F-14 pallets per station | sheets: `parts[].split` (islands per LOD, mesh-local box centres; IRIAF mesh not readable -> donor usn_f-14a, identical); run time: after createAircraft (custom loadouts, not exactly the base stock loadout) each LOD of Phoenix_Pallets is split into its islands (welded positions, matched by box centre), original renderer off, island i active while its station carries a store; the game's part state / drag / damage / LOD untouched; any mismatch leaves the part whole (logged once) | `alm2/split.py`, `Core/PartSplit.cs`, `Plan.SplitShown`, `Game/PalletSplit.cs`, createAircraft postfix, Runner |
| 5b | pallets as colliders | a store within the 0.05 m margin of an island conflicts with EVERY option of the island's station (kind `part`, both ways); parts check + geometry check treat an island as present only with its own station | `split.add_blocks`, `parts.derive`, `check.check_aircraft` |

**Island -> station** (all three F-14 sheets, LOD0 96/96/19/19 triangles, LOD1 36/36/19/19): left forward -> W2S1 (Left 2), right
forward -> W2S2 (Right 2), left rear -> W2S3 (Left 1), right rear -> W2S4 (Right 1). Every store of a pallet station hangs on its own
island (0.001-0.019 m). Distances of the Sparrows to the islands (usn_f-14b): Centre 1 0.006-0.007 to all four, Centre 2 0.010 / 0.011
to the rear two (forward 0.87), Left 3 / Right 3 0.002 to their forward one.

**F-14 blocks before -> after** (enforced rows; plugin enforces every kind but `clearance`):
- usn_f-14a 5 -> 8: Centre 1 was blocked by Left 2 / Right 2 only, now by all four Phoenix stations; Centre 2 by Right 1 only (Left 1
  was an unenforced clearance row), now by Left 1 and Right 1; Left 3 / Right 3 unchanged (their forward station).
- usn_f-14b 18 -> 43: Centre 1 was blocked by 5 of the 21 pallet-station stores (AIM-54C / GBU-10 on Left 2, Right 2, GBU-10 on Right 1),
  now by all 21 (4 on Left 1, 5 on Left 2, 6 on Right 1 incl. TARPS, 6 on Right 2 incl. ALQ-167); Centre 2 by 1 (AIM-54C on Right 1),
  now by all 10 on Left 1 / Right 1; Left 3 / Right 3 unchanged (all stores of Left 2 / Right 2 already).
- iriaf_f-14a 4 -> 8: as the F-14A.
Stock loadouts: none mixes these (stock_dropped 0); the plugin test over every stock preset passes. Rows / side slots unchanged.

---
(Sheets revision 10 report follows.)

# ALM sheets revision 10 (TASK_344: mirror-aware grouping + blocking audit) - report (2026-12-04)

Status: **sheets rebuilt and tested, not installed. No plugin change was needed, so there is no 3.4.4**: the installed 3.4.3 DLL
(sha256 839594c45e3d87ba82de67bbc9e412c0f8b93ca762f8a9885cf07d01ca7b43fe) reads revision 10. Tests: generator 96 OK (5 new in
`tests/test_mirror.py`), plugin 165 OK (4 new in `tests/MirrorTests.cs`, 1 CP-140 test now depends on the revision) over the revision-10
`build/stations` and over the installed revision-9 sheets.
**Install**: replace the 433 files in `StreamingAssets/Aircraft Loadout Manager/stations/` with `ALM2/build/stations/*.json` (revision 10).
Nothing else changes (DLL, _info.ini, changelog, icons stay).

**Game update found during the work**: Sea Power 0.9.3 Build 261204 was installed today at 19:34 UTC (changelog.txt, `Managed/`, 89
files in `original/`). Everything was rescanned (98 layers, 545 aircraft): new usaf_e-3c (no loadable station, so no sheet); changed
raf_vulcan (AGM-45 twin racks: stations W2S1/W2S2 -> W2S3/W2S4), wp_p-42 (RGB-15/25/55/75 sonobuoys: 4 buoy stations instead of 2),
usn_fa-18a (Station5 now `usn_pod_aww-9|AWW9`: option id `1.5:usn_pod_aww-9` -> `1.5:usn_pod_aww-9|AWW9`); Workshop updates changed
rnn_ah-12a (hide lists) and usmc_kc-130t (no stations); store wp_rgb-1 mass. Golden data regenerated (only usn_fa-18a differs).
Plugin vs the new `Seapower-Scripts.dll`: all 51 types / 145 members the 3.4.3 DLL references exist with the same signatures, the 7
Harmony targets (createAircraft, createHelicopter, getObjectToLaunch, both CheckSupport, Save/LoadStateFromFile) are unchanged
(parameter names included), and the source compiles against it. `~/clm/refs/Seapower-Scripts.dll` is now the 261204 one (old copy in
`~/clm/refs_261130`). Not checked: behaviour inside the game.

**Audit (game-station level, `~/work34/audit.py`)**
| | rev 9 (installed) | rev 10 |
|---|---|---|
| clear / block relations | 3,873 | 3,866 |
| mirror asymmetries | 65 on 16 aircraft (56 with identical mirror geometry) | 8, all F/A-18E, geometry really differs (kept) |
| row asymmetries (a pair grouped differently) | 64 on 5 aircraft | 0 (2,198 paired sheet stations checked) |
| one-way relations in the data | 0 | 0 (the plugin applies every relation both ways; tested) |
| relations without an overlap behind them (< 2 cm) | 0 | 0 |
| relations between picks one stock loadout carries | 99 on 20 aircraft | 0 |

Causes of the 65 (F/A-18E 18, AV-8B+ 12 + 10, Mirage III 9, F-4 family 8, Z-18F 2, CP-140 2, Alouette III, Lynx, F/A-18F, Taifun):
56 with identical mirror geometry = grouping artefacts (first-fit grouping put a game station in different rows on the two sides; pairs
cross-wired: Mirage III L1<->R4 ...) or a relation measured / derived on one side only (data); 9 where the mirror stations really differ
(F/A-18E, 8 cm). Fixed by the mirror-aware regrouping plus 27 mirror relations added (12 aircraft: spa_mirage_iii 9, usmc_av-8b+ 4,
spa_f-4c 3, F-4D/E/J 5, CP-140 late 2, F/A-18E 2, F/A-18F, Alouette III); 8 F/A-18E relations kept one-sided (below). Stock rule: 76 relations dropped / unenforced on 21 aircraft (CF-18 10, CP-140 late
8, MiG-27 6, Tornado IDS, Mirage V, SH-101, Mk99, F-18A, A-7E tank + AIM-9, MiG-23 family, Lynx, Su-27KM, Taifun). Each sheet carries the
summary in the new top-level `blocking` field.

**Airframes whose station ids / members changed** (saved loadouts there may lose picks; `stations_hash` changed on these 15):
fr_sa_342_gazelle, mm_av-8b_plus, plan_j-35, usmc_av-8b+ (ids), plan_z-18fa, rcaf_cp-140_late, rok_mh60, usn_fa-18e, usn_mh-60r,
usn_mh-60r_p2, usn_sh-60b_late, wp_su-27km (members), raf_vulcan, wp_p-42 (ids, game update), usn_fa-18a (option id, game update).
Pairs only (no id change): be/de/fr/ger/nl NH90, nl_nh90_tth, ita_sh90, plaaf_j-11 / -11a / -11b / -11bg / -11bgh / -11bh,
spa_mirage_iii. Rows / side slots only: ara_s-61d-4, fr_m2kd_rmv, swe_a32a, swe_j32e, uae_m2k-9, uae_m2k-9_dad (the right side now
copies the left).

**Notable cases**
- F/A-18E: the 480 gal tanks 27 / 28 now sit in L3 / R3 on both sides; L2 (AIM-120, station 10) pairs with R2 (9); L4 / R4 are side
  slots of L3 / R3. Kept one-sided: 8 relations of L2's AIM-120 with L3 stores (GBU-12/32/53/75, AGM-84/88/154) - the mod puts station
  10 at x -1.985 and 9 at +1.905, 8 cm closer to the inboard pylon on the left, so the stores overlap on the left only.
- CP-140 late: GBU-16 game stations 11-14 ("Upper ... rear offset (for GBUs)", upper height) now belong to the upper bay level (revision 9:
  lower). The lower rear depth-charge station 20 sits in upper sheet station Bay 6 because stock loads it together with lower station 16
  (revision 9 had a similar mix). Changelog 3.4.2's "GBU-16 lower" is out of date for these sheets.
- AV-8B+ (USMC and Italian): station 14 moved from R5 to R6 next to 27; L5<->R5 and L6<->R6 pair.
- Mirage III (Spain): pairs were cross-wired (L1<->R4, L2<->R1 ...), now L1<->R1 ... L4<->R4; 9 mirror relations added.
- A-7E: the 300 gal tank next to the fuselage AIM-9 rail no longer blocks it (stock SEAD / StrikeLongRange load both).

---
(3.4.3 report follows.)

# ALM plugin 3.4.3 - report (2026-12-04)

Status: **built and unit-tested (161 plugin tests over the revision-9 sheets and the installed sheets; 91 generator tests), not
installed.** dist/AircraftLoadoutManager.dll sha256 839594c45e3d87ba82de67bbc9e412c0f8b93ca762f8a9885cf07d01ca7b43fe, version 3.4.3. Ship `dist/ui/loadout_icons/` (243 PNG,
the ALM 1 set from `_mod_backups/alm1_installed_20261202/installed_alm1.tar`, unedited) next to the DLL; sheets unchanged (revision 9).

## 3.4.3 - TASK_343
| # | Built | Where |
|---|---|---|
| 1 | icons: every sheet version's `icon` exists in the shipped set (4,449 / 4,449); lookup: icon -> same icon of another era -> the store type's icon -> text; loaded through the game's ResourceLoader | `IconPick.For`, `LoadoutTab.Icon` |
| 2 | row: fixed 42 x 38 mains every 46 px, slots 20 x 22, centred; icon 32 (slots 18), station number top-left, "×N" plate; empty "—", blocked "×" on hatch | `LoadoutView.Square/SquareBox` |
| 3 | close-up in the window's remaining height: left 140 px (main box + its side slots, 62 x 72, icon 40), right: types page (group rows with a 60 px label, 104 x 25 type buttons, loaded type outlined, unavailable dimmed + inert) / store page (156 x 22 family button = latest of the year, version buttons, dimmed when later), ‹ Back, Empty, ×, "Loaded: ... · mirror → R7"; single-type stations skip page 1 | `CloseUp.Items/Types/Families/Latest`, `LoadoutView.CloseUpOf` |
| 4 | names: the game's own resolver (virtual `ammunition_names` of the current language - base game + every mod's language files - and the NATO-name override), parsed Name / Nickname / Type; no entry -> the sheet label; no Type -> from the store kind | `LoadoutTab.GameNameOf`, `CloseUp.Named` |
| 5 | hover: a tag following the mouse + the status line (station, full name, weight, "right-click: reference sheet"), also on dimmed items | `ShowTag/HideTag/SetStatus` |
| 6 | right-click: `EncyclopedicDataManager.WeaponMuseumEntries` by `IniRef` -> `ObjectWeaponInformationViewModel` via `WindowHostCommands.OpenWindowCommand` (as `WeaponReportAmmoRow.OpenReference`); racks show their weapon; no entry -> "No reference sheet for <name>"; empty -> nothing | `LoadoutTab.OpenReference`, `CloseUp.RefStore/FindEntry` |
| 7 | resizable: the close-up is the star row; lists are WrapPanels in a vertical ScrollViewer | `LoadoutView` ctor / `Panel` |

**Game data not supporting everything**: of 560 stores the sheets offer, about 424 have a game name entry in the base / workshop
language files (enabled mods may add more) and about 351 a Type; the others show the sheet's label and a type from the store kind (tanks
and many pods have a Name only; mods use their own type words, e.g. "AAM", "Land Strike" - grouped Air-to-air / Air-surface).
Reference sheets exist only for stores the game's encyclopedia lists.

**F/A-18E Left 4 / Right 4 (section 8)**: physically symmetric. The 480 gal tank stations 27 / 28 (x -2.224 / +2.224) are symmetric,
but the mod's AIM-120 stations aam10 / aam9 are not (x -1.985 / +1.905). The generator puts alternative stations within 0.25 m sideways
in one row, so on the left the tank station joins L2 (0.239 m away) and on the right it joins R3 (aam9 is 0.319 m away). L4's AIM-120
overlaps the TANK on both sides: it clears / blocks the tank in L2's row on the left and in R3's row on the right. Not a generator bug
(nearest-fit grouping was tried: no change for the F/A-18E); a mirror-aware grouping would change station ids / saved loadouts.

---
(3.4.2 report follows.)

# ALM plugin 3.4.2 - report (2026-12-04)

Status: **built and unit-tested (155 plugin tests over the 433 revision-9 sheets and the installed revision-8 sheets; 91 generator
tests), not installed** (3.4.1 is installed). dist/AircraftLoadoutManager.dll sha256 0abdd17ec7f9aa7b2efb5284961c7151d69ee7521836d727a92fc7766f6b023c, version 3.4.2.
Install: `dist/AircraftLoadoutManager.dll`, `dist/_info.ini`, `dist/changelog.txt`; `ALM2/build/stations/` -> `stations/` (revision 9).
The station editor of the compact tab is unchanged (the user is choosing a new design).

## 3.4.2 - stacked (multi-level) bomb bays (TASK_34 addendum 2)
| Item | Built | Where |
|---|---|---|
| Columns | generator marks STACK COLUMNS (same x within 0.05 m, z within 0.10 m, levels >= 0.10 m apart; top first): `layout.bay.columns`, position `column`; the plugin detects them itself on older sheets (same rule, test: identical on all sheets) | `alm2/layout.stack_columns`, `SheetLayout.DetectColumns` |
| Matcher | a column is ONE place of the matcher: it takes one line; the levels that take that store fill together (totals = common count x levels: P-3C 2, 4, 6, 8), a store only one level takes goes there alone; single positions as before. "fits", + / − (next total that fits) and presets all go through it | `Editor.BayPlaces/PlaceCountsFn/SetBayLines/BayFitsMore/BayNextTotal` |
| Presets | the pop-up's bay presets are loaded through the matcher (each store type the largest total up to stock that fits), with a note when that differs from stock; the full stock loadouts in the loadout list stay verbatim | `Editor.LoadBayPreset` |
| Singles | 3.4.1 bay subsets are no longer made from groups whose own positions are stacked vertically (load whole): Il-38 / Tu-142M AT-2, M-4 lost them; 227 entries on 26 aircraft remain | `layout.stacked_group` |

**Aircraft with stack columns (17)**: P-3C (usn, rok), AP-3C, P-3A (spa, ch, ch_ach), P-3B (ara), EP-140B: 4 x 2; CP-140 early / late:
4 x 2 + 8 single; CP-107 Mk1 / Mk2 (+ early / late): 16 x 2; Ka-25: 1 x 2.
**Stock presets that break the rule** (all "half": a store both levels take on one level only; none mixed): P-3 family Recon (4 Mk 46
upper; usn / rok / spa also Recon@Japan, Recon@US), CP-140 early / late ASWHunter (Mk 46 on B8, B10), CP-107 Mk1 / Mk2 (all 6) ASWLongRange
(Mk 46 and Mk 54 DC on single levels). Listed per sheet in `layout.bay.stock_breaks`.

---
(3.4.1 report follows.)

# ALM plugin 3.4.1 - report (2026-12-04)

Status: **built and unit-tested (151 plugin tests over the 433 revision-8 sheets and the installed revision-7 sheets; 89 generator
tests), not installed** (3.4.0 is installed). dist/AircraftLoadoutManager.dll sha256 9edbfd998f643b555746debbe5f20b73f42810bfc1b5be069997a60b4b88e11f, version 3.4.1.
Install: `dist/AircraftLoadoutManager.dll`, `dist/_info.ini`, `dist/changelog.txt`; `ALM2/build/stations/` -> `stations/` (revision 8).

## 3.4.1 - TASK_34 addendum 1 (user decisions)
| # | Built | Where |
|---|---|---|
| 1 | internal-stores positions carry `kind` bay / rack; `layout.bay_label` "Bomb bay" / "Bomb rack" / "Bomb bay / rack"; the centre square reads "Rack" for rack-only aircraft (Tornado IDS / IDS 95 MW-1), the window's tab "Bomb rack n/N", pane "On the rack" | `alm2/layout.py`, `SheetLayout.BayLabel`, `InternalStoresWindow` |
| 2 | rocket pods: stations whose every option is ONE aerial rocket, chained at one lateral spot on a side (same-spot rule, >= 2 tubes), are one pod with one choice per rocket store ("SNEB pod ×5"), a side slot under the nearest main of its side; picking fills every tube (stock option ids), Empty empties them, Mirror fills the other side's pod; the part rules show the pod part as the stock preset does; tubes never count as crowded. **Only `fr_sa_342_gazelle` has such clusters** (LP = L7 L5 L6 L4 L2 under L3, RP = R4-R8 under R3); its row is now L3 L1 R1 R2 R3 (no internal stores) | `layout.pods_of/pod_choices`, `RocketPod`, `Editor.SetPod/PodLoaded/PodChoiceIndex/MirrorPod`, `LoadoutView.PodLook/PodLine` |
| 3 | presets: the generator no longer adds "(Nation)"; the plugin keeps an entry only when one of its loadouts is offered to the unit (its nation's own variant, else the nation-less one; other nations' never) and names it from those | `Editor.OfferedInternal` |
| 4 | bay singles: for every internal-stores position each missing count 1..max-1 is built from the next larger offered entry's own positions (first k of the group, in memory) or attachments (first k of a rack container); `source` `bay_subset`; + / − and "fits" step by one through the matcher. 303 entries on 29 aircraft (S-3A/B, Nimrod MR1/2, F-35C / blk4, ROK F-35A, P-2H, P-42, Il-38, Tu-142M, Be-12, Il-28T, M-4, Ka-25, Mi-14, Mi-4, A400M variants) | `layout.add_bay_subsets`, plugin unchanged (count codes -> in-memory groups / containers, 3.1 mechanism) |

Sheets: all 433 rebuilt as revision 8. Against the installed revision-7 sheets every file changes (new fields `pod`, `layout.pods`,
`layout.bay_label`, `row[].pods`, `bay.positions[].kind`); content changes: Gazelle (pods, row), 29 aircraft (bay subsets), 7 aircraft
(preset names without nation), every bay aircraft (label / kind).

---
(3.4.0 report follows.)

# ALM plugin 3.4.0 - report (2026-12-04)

Status: **built and unit-tested (149 plugin tests, also over the 433 revision-7 sheets and the installed revision-6 sheets; 85
generator tests), not installed.** dist/AircraftLoadoutManager.dll sha256 733a936a9ccb114380c24378cc1331f00a9c8dde0b2cc7edf35f11f8b7da1e26,
version 3.4.0. Install: `dist/AircraftLoadoutManager.dll`, `dist/_info.ini`, `dist/changelog.txt` -> the mod folder;
`ALM2/build/stations/` -> `stations/` (revision 7). `strips/` is no longer read (may stay or go).

## 3.4 - compact Loadout tab + "Internal stores" window (TASK_34)
| Item | Built | Where |
|---|---|---|
| Size | Unit Status window (game XAML in sharedassets2.assets): default **980 x 660**, minimum **540 x 340**, content margin 6/4/6/6 + 1 px border. The tab is laid out for the minimum width (~520 px usable, our margin 6): mains 34-50 px (50 at the default width), row centred | `LoadoutView.DrawRow` |
| Header | compact aircraft / squadron / loadout ("Custom", stock, ★ saved) boxes + "· year"; right: VTOL launch (auto) + auto (VTOL types, 3.3), Mirror, Save (editor line becomes "Save as [name] Save Cancel") | `LoadoutView` ctor, `SaveLine` |
| Row | caption "Left wing · seen from the rear · centre · Right wing"; ONE row in sheet order (left tip -> right tip), never folded; side slots 22 px under their main; loaded = red border, empty = dashed, selected = white, hatched = blocked (tooltip "Blocked by L6": every store the station takes would clear a loaded station); bay = 2-wide square with load + count and one pip per position (big bays "n/N"), Buoys square under it ("Buoys n/pool ⧉") or its own square without bay; overflow: squares at 34 px, then ‹ › arrows scroll the row | `DrawRow`, `StationLook`, `DrawBay`, `DrawBuoys`, `Editor.BlockedBy` |
| Editor line | id, store list (Popup opening UPWARD, two columns above 8 entries, disabled entries with "from YEAR" / nation, tooltip kg + TF points + "clears L3"), version list (year-gated, kg note), count − n + with rack label (3.1 rules) when more than one count, station kg + TF points; Mirror and auto-clear as 3.1 | `EditLine`, `OpenList` |
| Status / footer | status (blockers, auto-clear notes, "L7 is blocked by L6", over-weight, notes), 3.3 VTOL notice, footer: fuel − n% +, weight bar "N / limit kg max take-off / short take-off / vertical" (tooltip: why this limit, empty + fuel + stores, task-force points), Ready, Launch | `Redraw`, `WeightTip` |
| Pop-up | "Internal stores — <aircraft>" (`NativeUi.Window` 540 x 388 via `HostedWindow`): tabs only for what the aircraft has ("Bomb bay n/N", "Sonobuoys n/pool"); presets = bay / buoy parts of the stock loadouts offered for the nation + year (sheet `layout.*.presets`, merged duplicates) + Empty / Clear; Add pane: category chips (sheet `families[].category`; buoys by role), rows "name · up to N / +N fit / no room / from YEAR"; Loaded pane: position map seen from above (cells coloured by store, tooltip position + what it takes, multi-count cells show the count) or the buoy pool bar; lines: version button (next allowed version that still fits), − n +, kg, ×; footer bay kg · buoys kg · take-off; Done / X / Esc | `InternalStoresWindow` |
| Mixed bay | each position its own station; `BayMatch.Allocate` = Kuhn's augmenting paths (positions taking 1 unit, most-constrained units first) or a budgeted depth-first search for positions with counts > 1 (one family per station, offered counts only); positions tried in stock-usage order (a partial load lands where stock puts it); "fits" = largest total that still allocates (totals need not be contiguous); + / − jump to the next total that fits; the result is written through the count tables (verbatim stock option when stock places exactly that) | `Core/BayMatch.cs`, `Editor.SetBayLines/BayFitsMore/BayNextTotal/BayPick` |
| Sonobuoys | 3.0.1 pool (sum of the stock groups, any mix), steps of 4, at most `MaxBuoyTypes` types ("types full") | `Editor.StepBuoys`, `LoadBuoyPreset` |
| Keyboard | while the window is open the game's typing switch is held (re-set every tick; a click on the map clears it); released / window closed when it closes, Unit Status closes or the mission ends; text boxes as before | `LoadoutTab.HoldKeys/WatchHold/ReleaseHold` |
| Older sheets | revision < 7: the plugin derives a row (every station a main in sheet order, bay stations = positions, presets from stock) | `SheetLayout.Derive` |

**Station grouping rule** (generator `alm2/layout.py`, FORMAT.md 13): per side, biggest station first (families, options, capacity,
heaviest option); a station is a side slot of an already placed main of its side when it is at the same lateral spot (< 0.12 m sideways,
< 0.40 m in height: fore / aft mounts) or within 0.70 m sideways of a strictly bigger main AND clashes with it (an enforced conflict or a
generated arrangement's clears; a clash stock itself loads does not count); nearest main wins. Result:
F/A-18E `L9 L8 L6[L7|L5] L3[L4|L2] L1 C R1 R3[R2|R4] R6[R5|R7] R8 R9` (= mock-up), AV-8B+ `L7 L5[L6|L4] L2[L3|L1] C2 C1 R2[R1|R3] R5[R4|R6] R7`
(= mock-up), F-14A `L6 L5 L4 L2[L3|L1] C1[C2] R2[R1|R3] R4 R5 R6`, A-7E `L4 L3 L2 L1 R1 R2 R3 R4` (= mock-up: its tank / AIM-9 overlap is
stock, so L1 stays a main), P-3C `L4 L3 L2 L1 Bay(+Buoys) R1 R2 R3 R4`, A-6E `L2 L1 C R1 R2`. Fleet: rows of 1-12 squares (12: Rafale),
169 mains with 1 slot, 49 with 2, 8 with 3, 4 with 5 (Tornado IDS inner pylons). Tornado IDS (56 MW-1 stations) and Gazelle (12) put their
crowded stations into the internal-stores window (its tab still says "Bomb bay").

**Multi-count positions that are awkward** (counts offered only as a fixed number, so the bay total moves in steps): S-3A / S-3B Mk 46
(x2 per station), F-35C / blk4 / ROK F-35A GBU-53 (x4 rack only), Nimrod MR1/MR2 Mk 46 (x3) and AIM-9 (x2), P-2H Mk 44 / A-244 (x2),
P-42 UMGT-1 (x2), Il-38 AT-2 (x4), Tu-142M AT-2 (x6), Be-12 AT-1 (x2), Il-28T / M-4 torpedo racks, A400M SF teams (x9 / x8), vehicles
(x2), supply (x10), paradrop (x48), buoys inside a bay (Mi-4ME / Mi-4M / Be-12 RGB x18, Ka-25 x4 or x36). They work (+ / − jump to the
next total that fits; "fits" shows the real maximum) but a player may expect single steps.

**Sheets (revision 7)**: all 433 rebuilt; compared with the installed `StreamingAssets/Aircraft Loadout Manager/stations` (revision 6)
and with the previous build: **433 / 433 differ only by the revision-7 additions** (revision, station short / row / slot_of / row_order /
slot_order, `layout`, families[].category, buoys.types[].role); no other value changed. The strips are still generated, not required.

**Deviations / notes**: the header uses compact dropdowns (aircraft, squadron, loadout) instead of plain text, so the type /
squadron / stock loadout can still be chosen in the tab; the store and version lists are Popups with buttons (no nested dropdowns);
the version button in the pop-up cycles to the next allowed version (no list). Not verifiable outside the game: Popup placement above
the editor line, the hatch brush, the window's Esc handling (needs keyboard focus in the window), the layout at 540 px.

---
(3.3.0 report follows.)

# ALM plugin 3.3.0 - report (2026-12-03)

Status: **built and unit-tested (136 tests; also over the revision-6 sheets), not installed.** dist/AircraftLoadoutManager.dll
sha256 6bcd34bb7b7f44780d2811100f2fd78d5b8e6153aedea69e0418c8436828029b, version 3.3.0 (rework after the user's decisions). Install as 3.2.0: `dist/AircraftLoadoutManager.dll`, `dist/_info.ini`,
`dist/changelog.txt` -> the mod folder; `ALM2/build/stations/` -> `stations/` (revision 6); strips unchanged.

## 3.3 - "VTOL launch" box (TASK_33 + addendum 1 notice + addendum 2 user decisions)
| Item | Built | Where |
|---|---|---|
| Box | "VTOL launch" left of Mirror, only for game type VTOL (MV-22B is Helicopter: none); "(auto)" in auto, a small "auto" button when set by hand; a click gives the opposite of what it shows. A PREFERENCE saved with the loadout (`LoadoutDef.Vtol`, JSON `vtol`; in the content name only when set by hand, so 3.0-3.2 names are unchanged), the same on every deck; auto ticks by weight (take-off weight <= vertical limit). A stock loadout starts in auto | `Core/VtolLaunch.cs`, `Editor.VtolMode/VtolTicked`, `LoadoutView.DrawVtol` |
| Launch | vertical = ticked AND within the vertical limit (`WantsVertical`; no figure: ticked is enough) AND the deck has a vertical spot for the type (`LaunchesVertically`). Otherwise the deck's normal launch with the 3.2 limit, silently. **The box never blocks**: the two VTOL blockers are gone; only 3.2's "no launch point takes this aircraft at all" remains | `Editor.WantsVertical/LaunchesVertically/Limit` |
| Prefix | CheckSupport: on = the name wants vertical (per name, resolved at Ready / Launch and when the tab shows it; names from saves via `Deck.ResolveWants`) AND `Deck.VerticalSpots(deck, class, roles, size)` > 0 (cached per deck + type, counted with a probe name). on: rolling points refuse, non-rolling VTOL points ignore VTOL_AllowedLoadouts (size / class / role still checked); off: 3.2. So a ticked loadout on a deck without vertical spots launches normally and can never hang | `Patches.VtolCheck.Decide`, `Deck.VerticalSpots` |
| Deck | player decks that already allow VTOL somewhere (carriers included): Helicopter-only launch points get `VehicleType.VTOL` in memory (served by an elevator with a taxi route each), lift-off heading `_vtolRotation = -60` (Kiev's convention, port); spots that allow VTOL in their own file are untouched. Opened spots take only vertical VTOL launches | `Deck.EnableVerticalSpots` |
| Notice | always for VTOL types, says what will happen: "VTOL capable: N kg under the vertical take-off limit — launches from a helicopter spot · vertical take-off uses fuel: ×0.80 on launch", "Too heavy for a vertical take-off by N kg — will roll", "No vertical spot on this deck — will roll", "VTOL capable ... — VTOL launch unticked, will roll", "Vertical take-off limit not known — will roll" / "— launches from a helicopter spot (short take-off limit held)"; on a vertical-only deck "will roll" reads "the deck launches it vertically" | `Editor.VtolNotice` |
| Fuel | game's `LoadoutSummary.ReadVtolRangeMultiplier` ([Performance] VTOL_RangeMultiplier, default 0.8; Yak-38 0.92); the weight check counts the fuel before the game's VTOL fuel cut (user: keep) | `LoadoutView.FuelFactor` |

User decisions 2026-12-03 (TASK_33.md addendum 2): box = preference never blocking; carriers keep their opened spots; -60 heading on
opened spots; hand tick without a vertical figure launches vertically with the short limit held; weight before the fuel cut.

## Findings (261130 decompile + the inis in the load order)
- **Taxi paths**: `TaxiPath` is point to point (From / To / Waypoints), no vehicle type; a VTOL aircraft taxis exactly the helicopter
  routes (`TaxiToLaunchPoint` -> `Elevator.getLaunchPoint` -> `FlightDeck.FindTaxiRoute`). Base Tarawa: Elevator1 serves LP1-5,
  Elevator2 LP1-4, 6, 7; routes exist for every pair (E1->TP1->LP1-4, E1->LP5, E2->TP2->TP1->LP1-4, E2->TP2->LP6). Same check over
  every enabled deck that would get spots: all routes exist except Principe de Asturias LP6 from Elevator3 (not opened, logged).
- **BlocksLaunchPoints**: Tarawa LP7 blocks LP1-6 both ways (FlightDeck makes LaunchPoint blocks mutual), helicopter recovery points
  block LP1-5 / 6, the VTOL recovery point blocks all: unchanged, so a vertical launch waits for landings and for a rolling launch on
  LP7, and LP1-6 do not block each other (several at once). `TakeoffRequiresFreeLaunchpoints` is not set on Tarawa LP1-6.
- **Size / class / role checks**: still the game's (`FlightDeckPoint.CheckSupport` runs; only the loadout list is skipped for ticked
  loadouts). Tarawa LP1-6 have no Supports* / SupportedClasses keys: the AV-8B passes. every Juan Carlos helicopter spot and
  Canberra LP9-14 ("Sea King only") have `SupportedClasses` (helicopters only): refused, so Juan Carlos has no vertical spot for
  Harriers (a ticked loadout rolls there, "No vertical spot on this deck — will roll"); Canberra LHD LP1-7 have no class list.
- **VTOL_Rotation**: VTOLTakeOff climbs to Position + VTOL_Ascend (default 0.223 units) and then flies off along `_vtolRotation`
  (ship-relative); OffsetAtLaunchPoint also parks VTOL types on that heading. Unset it equals Rotation (Tarawa LP1-6: 0). The
  spots are at x = -0.2 (port edge), the island's sensors at x = +0.156...+0.195 (starboard): heading 0 would not cross the island
  either, but runs over the spots ahead. **User decision: -60 (to port) on every spot the plugin opens**; data spots keep theirs.
- Decks that get spots (enabled load order): base Tarawa LP1-6, Invincible / Centaur LP1-4, carriers' helicopter spots (Nimitz, Kitty
  Hawk, Forrestal, Enterprise, America, 25 de Mayo, mod Ford / Nimitz 2025 / Type 003, because their catapult points are Plane,VTOL),
  Tarawa Y2K LP1, 2, 6, Wasp LP6, 7, Canberra LHD LP1-7 (+ LP9-14, which then refuse Harriers by class), Galicia LP2, Dedalo
  LP1-5. Points no elevator serves (Nimitz 2025 LP7, 8) are not opened. None: Kiev, Garibaldi, Trieste, Kuznetsov family, Alaska (all VTOL
  points already VTOL or no helicopter-only point).

---
(3.2.0 report follows.)

# ALM plugin 3.2.0 - report (2026-12-03)

Status: **built and unit-tested (113 tests; also over all 433 revision-6 sheets), not installed.** dist/AircraftLoadoutManager.dll
sha256 96e1560bff25060015a9714829dc67928a61cf8cd1489015debc522e844e8e99, version 3.2.0 (includes the approved VTOL_AllowedLoadouts fix).
Install: `dist/AircraftLoadoutManager.dll`, `dist/_info.ini`, `dist/changelog.txt` -> the mod folder; `ALM2/build/stations/` ->
`stations/` (revision 6); strips unchanged (`ALM2/build/strips/` = installed `strips/`).

## 3.2 - deck-dependent take-off limit (TASK_32)
| Item | Built | Where |
|---|---|---|
| Sheet fields | `vertical_takeoff_weight_kg` / `_confidence` read (0 / "" in older sheets); `IsVtolType` = unit_type VTOL or a vertical figure | `Core/Sheet.cs` |
| Rule | vertical limit when > 0 and the deck launches vertically (LaunchesVertical true, LaunchesRolling false); else the short / rolling (or conventional) limit; unresolved deck = short limit; confidence of the limit in force: high / medium block, low warns | `Core/TakeoffLimit.cs`, `Editor.Launch` / `Editor.Limit` |
| Deck | `FlightDeck.LaunchesRolling` / `LaunchesVertical` asked with the custom loadout's game name (`ALM3_...`, what the game checks at launch), cached per deck / type / name, try/catch -> Unknown | `Deck.LaunchModeFor`, `LoadoutView.UpdateLaunchMode` |
| Readout | "15,500 kg  ·  Vertical take-off limit 9,415 kg" / "Short take-off limit 14,061 kg" / "Max take-off 33,724 kg", tooltip says why | `LoadoutView.Redraw`, `WeightTip` |
| Blocking | Ready / Launch use the same limit ("Over the vertical take-off limit by N kg ..."); `Order` re-asks the deck first | `Editor.Blockers`, `LoadoutView.Order` |
| Log | once per deck + type (again when it changes): `Take-off limit for <type> on <unit>: the deck launches it vertically / rolling ...; limit in force: ...`; WARN when the deck could not be resolved or when no launch point takes the loadout | `LoadoutView.LogLaunchMode` |

Game facts (261130): only `UnitType=VTOL` is VehicleType.VTOL; MV-22B (both mods) is `Helicopter` and has no sheet. A launch point
with `AllowedType` containing `Plane` is a rolling point; any rolling point that admits VTOL makes the deck launch every VTOL type
rolling (carriers, LHA Tarawa LP7, Invincible / Centaur LP5, Kiev LP7, all airbases). Vertical-only decks: Alaska CGN, RoRo
`wp_ms_roro_b`; mods Galicia, Trieste (base fit), Alaska VLS, Spruance DDH (V-19A), Garibaldi / _91.

## Custom loadout vs `VTOL_AllowedLoadouts` (investigated; fix approved and built, see the end of this section)
- `CheckSupport` (FlightDeckPoint: launch points, elevators; struct FlightDeckAircraftSupportPoint) refuses a VTOL launch when the
  point's list is non-empty and lacks the loadout NAME (exact `List.Contains`). The game passes `_loadouts[i].Name`; ours is
  `ALM3_<12 hex>`, so it never passes a restricted point. `createLaunchTask` checks no launch point: the order is accepted, ammo is
  taken, and `HandlePendingLaunchTask` waits for a point forever.
- Base game: only `wp_takr_kiev` (LP1-6 `AirToAir,Strike`). Its LP7 `Plane,VTOL` has no list, so every Yak-38 loadout - stock or
  custom - launches rolling from LP7; the lists never matter. Custom = stock.
- Enabled mods with lists: Tarawa Y2K, Wasp, Wasp early (3390330875), Canberra LHD-CV (+late, 3820759806), Garibaldi 94
  (3505420313) - each also has an unrestricted rolling point: everything rolls, custom = stock. **Garibaldi and Garibaldi 91
  (3505420313)**: VTOL only on LP1-6, all restricted (AirToAir / AirToAirLongRange / AirToAirIntercept / ...LongRange / Ferry
  (+Empty)), no rolling point -> a custom loadout is unlaunchable (stuck pending); 3.2.0 logs a warning and uses the short limit.
- Proposed fix (needs approval): a Harmony prefix on `FlightDeckPoint.CheckSupport` and `FlightDeckAircraftSupportPoint.CheckSupport`
  that, for an `ALM3_` name, checks the custom loadout's base stock loadout name (`LoadoutDef.BasePreset`, the loadout it inherits
  its loadout-wide keys from) instead - a custom loadout is then admitted exactly where its base loadout is. Plus a Ready / Launch
  blocker "this deck has no launch point for this loadout" when even that fails, so no order can hang. (Without the shim: only the
  blocker.)
- **Built (user approval 2026-12-03)**: `Core/VtolNames.cs` maps a custom loadout name to its base stock loadout's game name
  (`BasePreset` before "@": names the plugin built / asked about via `Remember`, saved ones via `Registry.Find`, misses cached).
  Harmony prefixes `PointCheckSupportPatch` (`FlightDeckPoint.CheckSupport`: LaunchPoint, Elevator, RecoveryPoint - none override
  it) and `SupportPointCheckSupportPatch` (`FlightDeck.FlightDeckAircraftSupportPoint.CheckSupport`, private struct, via
  AccessTools.Inner) swap only an `ALM3_` `vtolLoadout` with a known base; every other call is untouched; any exception leaves the
  argument as it was and is logged once. Both targets checked by reflection against the installed `Seapower-Scripts.dll`
  (parameter `vtolLoadout`, 280 IL bytes each). Blocker: `Editor.DeckRefusal`, set by `LoadoutView.UpdateLaunchMode` when a VTOL
  type gets neither a rolling nor a vertical launch point (`LaunchesRolling` / `LaunchesVertical` - already through the prefix):
  "This deck has no launch point for <type> with this loadout (launch points check it as its base loadout X): start from a stock
  loadout this deck launches." If the patch failed to apply, the same blocker stops the order (no hang). Kiev and every deck with
  an unrestricted rolling point behave as before.

---
(3.1.0 report follows.)

# ALM plugin 3.1.0 - report (2026-12-03)

Status: **built and unit-tested (98 tests, all 433 rev-5 sheets), not installed.** Install together: `dist/AircraftLoadoutManager.dll`,
`ALM2/build/stations/` -> `<mod>/stations/`, `ALM2/build/strips/` -> `<mod>/strips/` (the `strip.image` path is relative to the folder
that holds `stations/`). Keel loads version 3.1.0 (numeric: Anchor Chain parses it with System.Version).

## 3.1 per TASK_31 item
| # | Built | Where |
|---|---|---|
| 1 | Strip across the top: the generator's rear-view PNG as a native `Image` (game ResourceLoader TextureSource, premultiplied) + a native `Canvas` with a dot per mount, a leader line to its square, all redrawn from live state (red loaded, grey empty, amber bay/buoys) | `LoadoutView.DrawStrip`, `LoadoutTab.StripImage` |
| 2 | Columns from the sheet (`strip.columns`): split columns = one square with fwd/aft halves (each its own target); **3+ stacked mounts = one summary square ("3 mounts / 2 loaded") that opens a chooser** of the stacked mounts; Bay square (summary, dashed amber outline on the picture), Buoys square (used/pool, n types). Too many columns for the width (F/A-18E 19): **squares wrap into two rows** (every other column), never overlapping | `StripLayout` |
| 3 | Square text: short store label + " xN", rack label under it, station short name; empty "—" with dashed border; "blocked" with the reason in the tooltip | `DrawSquare` |
| 4 | Clicking a square opens the station block: one button per family (tooltip: weight + task-force points per round + "clears L3"), version dropdown (newer than the mission year disabled "— from <year>", older always allowed, default newest available), count stepper over the offered counts, weight / TF points / rack / "rack in memory", Empty. A pick that overlaps another station's pick **clears it** (status "Cleared Centre (overlap)"); enforced conflicts no longer grey. TF points per round from the game's `PointValueAmmoPricer.GetPerRoundValue` (in memory, backed by LocalLow cache) | `StationBlock`, `Picking.Clears`, `Editor.Pick` |
| 5 | "Mirror left and right" (one switch, default on): picks, versions, counts go to the pair with that side's own arrangement (the sheet's mirrored count entries); a pair that cannot take it is left alone with a message | `Picking.MirrorPick` |
| 6 | Bay and Buoys squares open the 3.0.1 bay block / pooled buoy block below the strip; one block at a time. Bottom: weight bar + limit (blocks high/medium), fuel stepper, buoy chutes, task-force points total, status, Ready, Launch. Kept: player decks only, keyboard lock, presets with stations_hash, save/reload | `LoadoutView` |
| 7 | Strip ~193 px at 1250 px (picture scaled with the window, squares 48 px high, second row +54 px); the block area scrolls, strip and bottom bar stay | `FillPanel` rows |
| 8-9 | Count tables used as written: `ready` value when the version has one; otherwise `mount` container -> in-memory container (3.0.2 mechanism, generalised: `alm3_<container>_a<attachments>_<round>`, copy of the base container with the chosen attachments and the version as round); `mount` group -> the stock group with the version (`version|group`) or an in-memory position group (`<loadout>_G<k>_<j>Positions/Rotations/Offset` in `[WeaponSystem<k>]`, like the buoy groups) or the station point. `offered` false counts are not offered. Kill switch `InMemoryRacks` (default true): off or failed registration -> that station loads the single store (+ its one-position group) with a log line | `Picking.Resolve`, `Plan.Build`, `MemoryContainers` |
| 10 | Part rules with `rack` / `member` conditions; a count pick stands in for its `parts_option` / rack / game station / group (in memory: source group). The plugin's evaluation reproduces every sheet's `parts_check` count (433/433) | `PartCond.Holds`, `PartPick` |
| 11 | Versions = the station family's `versions` (generator: same prefix or the aircraft's own DateBased tables), year-gated | `Picking` |

Pick model: a station holds a stock option id (presets, stock picks: written verbatim, stock hide list when unchanged) or a code
`@family|version|count` (written from the count table). Codes are part of the content-derived loadout name and of saved loadouts.

**Deviations from the approved mock-ups**
- The station dropdown opens as a block directly under the strip, not as a floating dropdown under the square: native popups holding
  dropdowns (nested popups) cannot be verified outside the game; the block uses only controls proven in 3.0.x.
- Families are a row of buttons (one per family) instead of a list inside a dropdown; versions are a native dropdown.
- Split squares with 3+ mounts use a summary square + chooser (generator's weak spot: 16 px slices); 19-column aircraft wrap to two rows.
- Task-force points show as a total in the status row (no bar).

**Only the game can confirm**: the strip picture loads through ResourceLoader from the mod folder and lines/dots align with it at
the window's width; Canvas/Rectangle/Line rendering and clicks on squares; in-memory containers for counts other than TER x2 (MER
containers, other bases); in-memory position groups for bombs (proven for buoys); version substitution beyond the aircraft's own
tables (store written without a DateBased key); price figures from PointValueAmmoPricer; layout at 1290 x 600.

---
# ALM plugin 3.0.1 - report (2026-12-02) (earlier versions)

## 3.0.2-test (in-memory containers, TASK_31 item 12)
See TEST_302.md ("Mechanism") and PROGRESS.md. 3.0.1 + `Core/TestRacks.cs` + `Game/MemoryContainers.cs` + one call in
`Builder.Inject` + `Catalog` adding the test options + switch `TestInMemoryRacks`. Result of the in-game test decides
whether 3.1 makes TER x2 / Rockeye-on-TER / other counts without a base container this way; if not, those counts are not
offered.


## 3.0.1 (user's in-game feedback on 3.0.0, TASK_301.md)
| # | What was wrong | What changed |
|---|---|---|
| 1 | Table dropdowns cut to half an arrow box: `ListView` cells (ContentColumn) narrower than the native ComboBox's style minimum | Tables are plain grids (`GridTable`); every cell control gets `MinWidth 0`, stretches to its column, 2 px margins |
| 2 | One row per bay station | One block per group of bay stations of a weapon system with identical store sets: type + count (stations, 0..capacity) + share bar, "Add store type"; stores dealt in STOCK order (stations most stock loadouts use first; left/right in pairs, inside out on ties) - P-3C 4 torpedoes land exactly where stock Recon puts them; a multi-store group counts per station ("6 (3 stn)") |
| 3 | Pool = distinct chute points (48 on the P-3C), stock loads scaled down | Pool = sheet `buoys.pool` = sum of the stock groups (P-3C 84, NH90 20, Nimrod 150); chute points may be shared; `BuoyPoolLimit` removed; stock loadouts open with their own counts; "up to N types" capped at the types offered |
| 4 | No tab on ships: the tab required a type with a sheet AND aircraft on board; a ship's helicopter that is readied (Numbers drops), airborne or launched by an automation mod took the tab away. Sheets were not the cause (all base-game ship helicopters with stock stores have one) | Tab for every player deck with a type that has a sheet; Aircraft list = on board + ordered + airborne with `_homeBase` = this unit, else all types with a sheet; one log line per deck without a tab |
| 5 | Rows ~68 px, Position column | 34 px rows (Choice 30 + 2 + 2), 22 px header, short labels with the file comment in the tooltip, weight column 64 px; tables in one scroll area, meters/buttons pinned |
| 6 | Game hotkeys fired while typing (Space, Backspace) | The game's own switch `InputHandler.typingActive/typingElement` (below) |
| 7 | Custom loadouts copied/approximated stock hide lists: pylons/racks missing | Part rules (FORMAT 2 revision 4) evaluated per loadout; revision-3 sheets: base list minus parts under loaded stations (below) |

**Keyboard (6), verified in 261130:** `InputHandler.OnUpdate` returns before every hotkey while `typingActive` is set; the game's text boxes set it on GotKeyboardFocus and clear it on LostKeyboardFocus; a click outside the UI clears it. ALM: a GotKeyboardFocus/LostKeyboardFocus handler on the tab's root sets it for any TextBox/PasswordBox inside the tab and clears it when focus leaves (only if `typingElement` is still ours). A 0.2 s watchdog (unscaled time, also while paused) releases it when the box is not focused/visible, the tab is not shown, Unit Status is closed, `typingElement` changed, the mission screen goes, or the tab hits an error. No patch.

**Parts (7), verified in 261130:** the game only hides sub-models: `[WeaponSystems] <loadout>_SubModelsToHide` (SetActive false), `SubModelsToHide` of each hardpoint system's loadout section `[WeaponSystem<k><loadout>]` / `_<nation>` (also re-hidden after damage-model swaps), of the base `[WeaponSystem<k>]` (all loadouts) and of `[Cargo_<loadout>]` (no base aircraft has one). Stores, containers and launchers never hide or show airframe parts. The plugin writes the whole list once, in its own section of the lowest hardpoint system. Evaluation (`Plan.HideList`): unchanged stock picks -> stock list; revision >= 4 (`Plan.PartRulesRevision`) -> shown_when holds = shown, else hidden_when holds = hidden, else `preset` = as the base loadout, else `default`; a part without a rule keeps the base loadout's choice; revision < 4 -> base list minus parts whose rule ties them to a now-loaded station. FORMAT.md was still revision 3 when this was written: the code follows TASK_301 and `alm2/parts.py part_visible` (field names `mode`, `default`, `shown_when`/`hidden_when` `{station, option ("" = any), group ("*" = any, "" = none)}`). A test prints how many stock presets the rules reproduce on the current sheets (2446 of 3001 on the in-progress revision-3 build; rerun with `ALM2_STATIONS` after the revision-4 rebuild).

**FORMAT 2 revision 4 adopted (same 3.0.1, sheets of the generator's rev-4 build, 430):**
- Part rules evaluated in FORMAT.md order: shown_when holds -> visible; else hidden_when holds -> hidden; else `preset` mode with a base stock loadout -> as that loadout; else `default` (`PartRule.HiddenFor`; agent 1 had hidden_when first). Without a base loadout a `preset` part takes its default. Revision < 4 keeps the fallback above. Check: on all 430 rev-4 sheets the plugin's evaluation reproduces exactly as many stock presets as each sheet's `parts_check.presets_reproduced` (0 disagreements); unit tests use FORMAT.md's P-3C and A-7E examples and the real sheets.
- `stations_hash`: stored with every custom loadout (`LoadoutDef.StationsHash`, not part of the name). A saved loadout (presets.json) whose hash differs from the sheet's is not offered (one log line, the file keeps it); a registry entry (aircraft from a save, pending task) with a different hash is dropped with a log line (aircraft loads without stores / placeholder keeps the list index). Loadouts without a hash (3.0.0) are kept.
- `buoys.types[].until`: a buoy type is greyed and blocked after that year ("until 1979").
- `buoys.stations[].parent`, `buoys.spare_stations`: extra buoy types use the sheet's spare stations (same parent as the buoy stations first, then the generator's order), never a spare whose game station or sheet row carries a store; borrowed stations never count as loaded for part rules. Old sheets still read free stations from the ini.
- Notes `empty_mass_not_given` / `parts_geometry_stale`: one log line per aircraft when its sheet is first read; no UI.

---
(3.0.0 report follows; superseded where the text above says so)


Status: 3.0.0 is installed and was seen in game by the user (feedback = TASK_301). **3.0.1 is built and unit-tested, not installed** (the main session installs it with the revision-4 sheets).

## What exists
| Path | What |
|---|---|
| `Alm.csproj`, `build.sh` | netstandard2.1 project, version 3.0.0; `./build.sh` builds to `dist/AircraftLoadoutManager.dll` (0 errors, 0 warnings) and runs the tests |
| `src/Core/` | game-independent logic: sheet reader (`Sheet`, `Json`), year/nation rules and weight (`Rules`), the loadout being edited with link logic (`Editor`), pool dealing (`BuoyPool`), a custom loadout and its content-derived name (`LoadoutDef`), the ini plan (`Plan`) |
| `src/Game/` | `Entry` (+ `Config`), `Catalog`, `Deck`, `Builder`, `Presets` (+ `Registry`), `Patches`, `Runner`, `LoadoutTab` (UI) |
| `third_party/sp-controls-ui/` | sp-controls `src/UI` at commit 1273795dc1b5 (2026-11-27), unmodified, with `NOTICE`. All 15 files compile; none excluded. `src/Settings` not embedded. **No licence is published: get the author's permission before any public release.** |
| `tests/` | 3.0.1: 85 xunit tests (bay dealing, pool = sum of groups, part rules rev 4 / rev 3 fallback, generated-sheet checks with `ALM2_STATIONS`). 3.0.0: 63 xunit tests, all pass: sheet parsing (incl. broken sheets and all 429 generated sheets with every stock preset turned into a plan), DateBased resolution, link logic, conflicts, nation/year filters, weight sum and block condition, pool dealing and position re-basing, plan contents, name stability |
| `TESTPLAN.md` | 35 in-game checks ordered by risk |
| `FORMAT_REQUESTS.md` | six wishes; none blocks the plugin |

Loader: `[ACPlugin]` + `IAnchorChainMod` exactly as ALM 1 (what Keel starts), same GUID so 3.0 replaces 2.8.1. To try it: a mod folder with the DLL and a `stations/` folder (copy of `ALM2/build/stations`).

## How it works
- **Catalog**: `<mod>/stations/<aircraft>.json`, read on first use. Unknown format, bad JSON, no stations, wrong aircraft name -> that aircraft is simply not offered (log line), everything else works. Missing fields take defaults.
- **Deck**: every entry point checks `IsPlayerObject` (and the player's task force). Custom loadouts are added only when the player presses Ready/Launch, only to that deck's aircraft type. There is no "sync" that walks decks.
- **Builder**: writes, in the aircraft's cached ini in memory only, sections `[WeaponSystem<k>ALM3_<hash>]` and, where needed, plugin-named keys in stock sections (`ALM3_<hash>_B<n>Positions/Rotations` in `[WeaponSystem<k>]` for buoy groups, `ALM3_<hash>_SensorsToRemove` in `[WeaponSystems]`). No stock key or section is changed or removed. `DateBased_` values are written as stock writes them, so the game resolves them; the plugin's own resolution (for names, weights, greying) follows `Utils.ResolveDateBasedAmmo` (greatest year <= mission year, first on a tie, `None` = empty, nothing yet = unavailable). The `Loadout` object is built with the game's own `ReadAmmoFrom...` methods like `Utils.BuildLoadouts`.
- **Names**: a custom loadout's name is a hash of its content. Same picks = same name in every mission and save; the definitions live in `custom_loadouts.json` (LocalLow). Names are lower-case hex because `BuildLoadouts` adds an Empty/Ferry loadout to an aircraft when any section name contains those words.
- **Patches (5, all Deck/Builder)**: `ObjectsManager.createAircraft` / `createHelicopter` prefix (a custom name gets its sections before hardpoints load - needed for aircraft restored from a save), `FlightDeck.getObjectToLaunch` postfix (fuel below 100 %), `FlightDeck.SaveStateToFile` postfix and `LoadStateFromFile` prefix (the game saves a pending launch's loadout by list index, so a player deck's custom loadouts are written into the deck's own save section and put back in order before the game reads it). No UI patch: the tab goes through `UnitStatusPage`.
- **UI**: Aircraft / Squadron / Loadout selectors and "Save as loadout"; station table (paired Left | Link | Right, single rows for centre and bays); Sonobuoys table (type dropdown, count stepper, share bar, "Add buoy type"); capacity meters (take-off weight vs limit, fuel, buoy chutes) with a fuel stepper, Ready and Launch; status line. Ready/Launch call `FlightDeck.createLaunchTask` (the method the game's own buttons end in).

## Verified in the decompile (261130)
- Position groups are read from the base section `[WeaponSystem<k>]`, one store per position; a station takes one store type. So a partial buoy load needs its own group with exactly N positions, and one station per type.
- A group is placed relative to the station it is written on (`station + Euler(rotation) * p`), and `Station<j>Parent` only makes the store follow a sub-model. Any station can therefore carry any chute points once they are re-based (tested numerically).
- Without a loadout section, a non-hardpoint system uses its base section; a hardpoint system without one is read as a launcher by the ammo counter - so every hardpoint system gets a section.
- `HideWeaponsInsideSystem` is read into `_alwaysDisplayWeaponsOnSystem` (default true): `True` means the stores are always shown, `False` hides them while the bay is closed. The generator's reading ("always show") is right for this build.
- `_maxFuel` of an aircraft includes the fuel of its stores, so "fuel %" is a share of internal + tank fuel, in the weight sum and when applied.
- The game has no take-off weight limit of its own; the nation variant of a loadout is chosen by section name (`GetLoadoutSuffix`), squadron nation = `[Squadron] Nation`.

## Buoy limits (3.0.0 text; 3.0.1: the pool is the sum of the stock groups, see the table above)
- **Types**: one per hardpoint station. The plugin uses the stock buoy stations first and then any station of the same weapon system that the current picks leave empty (P-3C: 3 buoy stations + up to 8 more of WeaponSystem2). Switch `BorrowStationsForBuoys`. Borrowing is unproven in game (TESTPLAN 27).
- **Count**: instruction was "distinct chute points, never two buoys on one point" (P-3C 48). Applied literally this breaks 46 of the 87 buoy aircraft: many files put every buoy on 1-4 placeholder points (NH90 20 buoys on 1 point, Nimrod 150 on 2, Merlin 40 on 1). **Deviation, needs a decision:** default `BuoyPoolLimit=auto` = distinct points when the file models chutes (8 or more distinct points: P-3C 48, P-8 43, Tu-142M 44, Il-38 136), stock positions otherwise. `points` forces the literal rule, `positions` the stock totals. Where stock loads more than the pool (P-3C stock 74-84 on 48 points) a stock loadout's buoy rows are scaled down in proportion when opened in the tab.

## Decisions taken (coordinator's working answers, as implemented)
1. Loadout-wide keys (`extras`, sensors to remove, other-system sections) come from the stock loadout editing started from; "Custom" from nothing uses the first stock loadout valid for nation and year.
2. Enforced conflicts grey the option with the reason; informative ones give a note.
3. Unchanged stock picks use the stock hide list; changed picks use the part rules (3.0.1: complete rules from sheet revision 4; older sheets: the base loadout's list minus parts under loaded stations).
4. Nation-only options are greyed for other nations ("Japan only"); switch `EnforceNations`.
5. Station column = short generated name ("L2 / R2"); the aircraft file's comment is in its tooltip (3.0.1: no Position column).
6. Over the limit blocks Ready/Launch when the limit's confidence is high or medium; low or missing confidence only warns; switch `BlockOnLowConfidenceLimit`. Saving stays allowed. Take-off weight = empty mass + (internal fuel + fuel in stores) x fuel % + stores + buoys + the base loadout's `AdditionalMass`/`Fuel`. No empty mass in the sheet = stores weight only, no block.

## Assumptions only the game can confirm
- Keel starts the DLL; the 5 patches apply (signatures were read from the decompile, Harmony resolves them at run time).
- `UnitStatusPage` finds the Unit Status view and shows the tab after Flight Deck in this build.
- Native `ComboBoxItem.IsEnabled = false` greys an item and makes it unselectable (fallback built in: reason in the label, pick refused with a status line).
- Controls bound through `ContentColumn` (dropdowns, tick box, steppers) work inside a `ListView` row, and the mouse wheel scrolls the outer area.
- Sections added to the cached ini are what the aircraft loader reads (ALM 1 relied on the same thing).
- Custom loadouts on a player deck are not picked by the game's own automation; AI never sees them.
- Fuel is cut once the aircraft is airborne (as ALM 1 did), so the take-off run itself is flown with full fuel.
- VTOL pads with `VTOL_AllowedLoadouts` reject custom names (rolling launch only); no patch was written.
- A save holding a custom loadout loads with the mod removed.

## Mock-up: what differs
- No aircraft-count field in the mock-up: Ready/Launch use the count set on the Flight Deck tab (shown in the buttons' tooltips).
- Added: a name box beside "Save as loadout" and a fuel stepper (the mock-up shows fuel only as a bar; the weight rule needs it adjustable).
- Dropdown items are single-line text: weight in brackets or the reason after a dash, not a right-aligned second column.
- (3.0.1: bays are one block per bay group with a count, as in the mock-up.)
- The Link control is the native tick box (red when ticked comes from the game's style); column widths are fixed.
- Saved loadouts cannot be deleted or renamed from the tab (edit `presets.json`).
