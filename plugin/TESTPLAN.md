# ALM plugin 3.4.8 - in-game test plan (3.4.8 first, then the TASK_348 sheets, 3.4.6, 3.4.4, sheets revision 10, 3.4.3, then 3.4.2, 3.4.1, 3.4, 3.3, 3.2, 3.1, ordered by risk)


## Sheets after TASK_353 (side split on every clean wing-spanning part, one-sided part rules, 23 new aircraft; plugin 3.4.10 or the TASK_353 DLL)
0. Install `ALM2/build/stations/*.json` (456: 232 changed, 23 new; replace `stations/`) and the 23 new strips from `ALM2/build/strips`
   if strips are shipped. The installed 3.4.10 DLL reads the split; the TASK_353 DLL (~/alm353/bin) only adds a safety net and does each
   split once per aircraft. Saved loadouts unaffected (stations_hash unchanged).
1. Mod aircraft with split pylons / rails (F-104G `Rail_wingtips` / `Wing_pylons`, Mirage 2000-5F `pyl_outer_2`, J-16 `MER_rack_*`, Hunter FGA.9
   `Pylons_inner` / `Pylons_outer`, MH-60S `Short_Wing`): custom loadout with stores on ONE wing -> only that wing's pylon / rail / stub
   wing shows; both wings -> both; a stock loadout as it is -> as before (whole parts). Log: "<mesh> split into 2 halves (...)".
2. Base-game meshes: P-3C `Rootwing_pylons_inner` / `_outer`, F-4J `Outer_Wing_Pylon`, MiG-17 pylons (readable), IRIAF F-4D and
   Hellenic F-4E `MAU-12` (donor iaf_f-4e_kurnass); mod meshes: F/A-18C(N) `pyl_aa_1` / `pyl_ag` / `pyl_ag_outer`: same as 1. Parts the log reports as "stays whole" are a finding (send the log line).
3. F/A-18C(N): BRU-55 load on the right only -> no BRU-55 on the left wing (was shown by Right 3's AGM-65F).
4. MH-60S: Hellfires / rockets on the right only -> the left 30 mm M230 mount no longer appears (one-sided part rule).
5. New aircraft: Hunter FGA.9 / T.7 family (4 stations, tanks 230 inner / 100 outer), Hellenic F-4E / F-84 / RF-84 / AB-212 / HU-16B
   rows. AB-212 ASW and HU-16B ASWKiller: the mod's own loadouts name a missing `gre_mk_54` file (the game drops that weapon system).

## Sheets after TASK_349c (part-contact override: IRIAF F-4E MAU-12_Adapter; plugin stays 3.4.8)
0. Install only `ALM2/build/stations/iriaf_f-4e.json` (the only sheet that differs from the installed set) and, if wanted,
   `dist/changelog.txt`. DLL unchanged.
1. IRIAF F-4E: BL755 on TER or Mk 82 on TER at Left 4 / Right 4 together with the AIM-9J on Left 5 / Right 5: allowed (was blocked
   by "MAU-12_Adapter"). GBU-10 on Left 4 / Right 4 still greys out the Left 5 / Right 5 AIM-9J (and the Left 3 / Right 3 one), as in
   3.4.7: the GBU-10 itself touches the AIM-9J (geometry check, zero gap), not the adapter.
2. IRIAF F-4E: Mavericks on Left 4 still block the Left 3 AIM-9J (MAU-12_LAU-7, kept by the user).

## Sheets after TASK_349b (rack models; plugin stays 3.4.8)
0. Install only `ALM2/build/stations/*.json` -> `<mod>/stations/` (9 sheets differ from the installed 3.4.8 sheets) and, if wanted,
   `dist/changelog.txt` (one new line). DLL unchanged. Saved loadouts unaffected.
1. USAF F-4E: custom loadout Rockeye on TER at Left 4 / Right 4 plus Sidewinders on L3 / L5 / R3 / R5: allowed; in flight the TER
   rack shows, the LAU-88 launcher does not. Mavericks on Left 4 still grey out the Left 3 Sidewinder (and the mirror). The CAS stock
   loadout still loads as the game defines it (there the game itself also shows the LAU-88).
2. ROK F-4E: the same with BL755 on TER.
3. Custom loadout with a store on only one side: the rack / launcher of the other wing does not appear (F-4E LAU-34 / LAU-88, S-3A /
   S-3B TER, Spain F-4C TER, Spain AV-8B+ TER, IAF Kurnass MER / TER / LAU-34).
4. J-16: AKF-98 / KD-88 / YJ-91 on Left 3 / Right 3 still show the MER_rack_C pylon as in stock.

## 3.4.8 (TASK_349: aircraft list on board only, helicopter selection, F-14 merged L2/3 / R2/3, exact contact check)
0. Install the 3.4.8 DLL, `dist/_info.ini`, `dist/changelog.txt` AND `ALM2/build/stations/*.json` (433; replace `stations/`) together:
   the 3.4.7 DLL does not know the merged squares (Left 3 / Right 3 would vanish from the F-14 row), and the 3.4.8 DLL with the old
   sheets shows the TASK_348 row. Saved loadouts unaffected (station ids and stations_hash unchanged).
1. (C) Carrier with F-14s and SH-3s / SH-60s (or any two types). Open Unit Status -> Loadout: the aircraft list shows only types with
   at least one aircraft ON BOARD (hangar / deck; not readying, not launching, not airborne). Launch every F-14: as the last one leaves
   the deck (launch order taken) the F-14 entry disappears within a second; if it was selected, the type after it in the list is selected
   (the one before it when it was the last; the editor shows that type, no error). Land one F-14: the entry comes back (selection stays where it is). Launch or lose every
   aircraft of every type: the tab says no aircraft is on board (no editor, no stale type). Move an aircraft to another ship / base:
   it leaves this list and appears on the other carrier's list.
2. (D) Same carrier, F-14 selected: pick a helicopter type in the Loadout tab's list - it stays selected (no flash back to the first
   airframe); the Flight Deck panel follows it. Pick it again from the Flight Deck panel: the Loadout tab follows. Repeat with a type
   whose aircraft are all readying (it must not be offered, see 1).
3. (B) F-14A / F-14B / IRIAF F-14A: top row L6 L5 L4 L2/3 C1 R2/3 R4 R5 R6 (IRIAF: L5 L4 L2/3 C1 R2/3 R4 R5); L1 under L2/3, C2 under C1,
   R1 under R2/3 (I outlines). The L2/3 square's close-up lists the Phoenix (game station Left 2) AND the Sparrow / Sidewinder of
   Left 3 together; title "Left 2/3". Load a Phoenix: the square shows it; load a Sparrow on the same square: the Phoenix goes, the
   Sparrow shows (and vice versa); Empty clears both. Mirror on: L2/3 Phoenix -> R2/3 Phoenix; L2/3 Sparrow -> R2/3 Sparrow.
   Pallet split and pallet blocks unchanged (the sheets' pallet rows and clears are identical to 3.4.7): a Phoenix on L2/3 shows
   its pallet, a Sparrow there does not; Centre 1 / Centre 2 are blocked by the pallet stations as in 3.4.4 (the shoulder Sparrow's
   old block by the Left 2 pallet is now the square's own one-store rule). F-14B only: 4 new rows for the TARPS pod (step 5). Launch with a Sparrow on L2/3 and a Phoenix on R2/3: the game shows each on its own
   hardpoint. Load F-14 loadouts saved with 3.4.7 (a Phoenix on Left 2, and one with a Sparrow on Left 3): both load and the
   square shows that store (3.4.7 already cleared Left 3 when Left 2 was loaded and no stock preset loads both, so no saved loadout
   has two stores on one square). Stock presets load unchanged.
4. (A) USAF F-4E / IRIAF F-4E / ROK F-4E: Left 4 AGM-65 x2 (LAU-88, stock): Left 3 Sidewinder is greyed ("blocked by Left 4"),
   and vice versa; same on the right (Right 4 / Right 3). Stock AntiArmor preset still loads (no Sidewinder on L3 / R3 there).
   (TASK_349b sheets) USAF F-4E Rockeye / ROK F-4E BL755 on the Left 4 / Right 4 TER: the Sidewinders on L3 / L5 (R3 / R5) stay
   free, and the LAU-88 is NOT shown with the TER (only the TER rack). IRIAF F-4E: see "Sheets after TASK_349c" (BL755 / Mk 82 on
   TER free with the L5 / R5 AIM-9J; GBU-10 still blocks it - store against store).
5. (A, other aircraft, spot checks) AV-8B+ (USMC / Italian): a missile or LAU-10 on Left 5 blocks stores on Left 4 / Left 6 (the TER
   rack they show cuts through it) and vice versa; F/A-18E: a store on L7 blocks L6's launcher-rail options where the rail cuts it;
   AH-64E: Hellfire racks L1 / L2 and L3 / L4; Mirage 2000-5 (Greece): L1 / L2 with the belly pylons / Damocles; F-14B: the ALQ-167
   on Right 2 (shows the TARPS fairing) blocks Phoenix / GBU-16 / Mk 84 / Rockeye on Right 1. Stock presets of
   every aircraft still load unchanged.
6. Spain F-4C: BR-250 x2 on Left 4 / Right 4 and x4 / x5 on Centre 2 are no longer offered (their bombs clip each other); the other
   counts are.

## Sheets after TASK_348 (forward mounts in the top row; plugin stays 3.4.7)
0. Install only `ALM2/build/stations/*.json` -> `<mod>/stations/` (10 sheets differ). Saved loadouts unaffected (ids / checksums same).
1. F-14A / F-14B / IRIAF F-14A: top row L6 L5 L4 L3 L2 C1 R2 R3 R4 R5 R6; second row L1 under L2, C2 under C1, R1 under R2 (three I
   outlines); L3 / R3 (the forward Sparrows) are plain top-row squares without outline; blocking as before (Left 3 cleared by Left 2).
2. F-4J: L6 L7 L4[L5|L3] L2 L1 C1 C2 R1 R2 R4[R3|R5] R7 R6; IRIAF F-4E: ... C1 C2 ...; S-61D-4 / SH-3 / SH-3 '91: L2 L1 Buoys R1 R2;
   Mirage 2000D: ... C R1 R2 R3 R4; Gripen E: ... C R1 R2 R3 R4 R5. Mirror still pairs L3 <-> R3 etc.

## 3.4.6 (TASK_346: station row in two rows, full-size side slots, one outline per multi-station pylon)
0. Install the 3.4.6 DLL, `dist/_info.ini`, `dist/changelog.txt`. Sheets unchanged (the installed revision-10 sheets = build/stations).
1. F/A-18E: top row L9 L8 L6 L3 L1 C R1 R3 R6 R8 R9, 42 x 38 every 47 px, centred. Second row, full size: L7 L5 under L8 / L6,
   L4 L2 under L3 / L1, R2 R4 under R1 / R3, R5 R7 under R6 / R8. Outlines: L6 + L7 L5 an L with its foot to the left, L3 + L4 L2
   an L with its foot to the right, mirrored on the right; no two squares overlap. Every second-row square shows the store icon (32 px), its station id top-left and "×4" for GBU-53.
2. F-14A: C2 under C1 (I outline); L3 under L4 and L1 under L2 in one L outline round L2; R1 / R3 the mirror. Click L1: the L2 outline
   turns light grey with a faint fill; the other outlines stay dark.
3. Gazelle: the SNEB pod squares (full size, "LP" / "RP" top-left) sit in the second row under L3 / R3 (I outlines).
4. P-3C / CP-140 / S-3A: Bay square (two columns) in the top row; Buoys square under it in the second row; single stations have no
   outline.
5. Third row: Mirage III (Spain) R1 group (R4 in row 3 under R1), SH-60B late / MH-60R P2 (L2 in row 3 under L3), MH-60S (L1 / R3 R5):
   the outline runs down to the third row, nothing overlaps; the close-up below keeps its minimum height.
6. Unit Status at 540 x 340: a row wider than the window does not shrink - ‹ › scroll it sideways (Rafale B / C / M: 12 columns,
   about 565 px); at 980 px it is centred without arrows.

## 3.4.4 (TASK_344b: family label, a button per version, close-up side slots, F-14 Phoenix pallets per station)
0. Install the 3.4.4 DLL, `dist/_info.ini`, `dist/changelog.txt` and `ALM2/build/stations/*.json` (433, revision 10; the F-14 sheets
   carry the pallet split and the new blocks). Icons unchanged.
1. Store page (AV-8B+ L1 Guided Bomb, mission 1985): the left plate "GBU-12 Paveway II" is darker, does nothing on click (no hand
   cursor, no highlight on hover), hover tag = the family name only, right-click does nothing. To its right one button per version:
   GBU-12, GBU-12/B, GBU-12D (dimmed and inert before 1987); the loaded one outlined red; a click loads exactly that version.
2. One-version families get a button too: F/A-18E L6 Land Strike / Guided Bomb -> AGM-154C, GBU-24 each with one button.
3. Close-up left column (AV-8B+ L2 group: L2 main, L3 and L1 slots; F/A-18E L6 group): the side slots sit SIDE BY SIDE under the main
   box, nothing cut off. Shrink Unit Status to 540 x 340: the boxes scale down, still all visible; Tornado IDS / MH-60R groups with
   4-5 slots scale to the column width.
4. F-14A / F-14B / IRIAF F-14A, custom loadout, Mirror OFF:
   a. Phoenix on Left 1 and Right 1 only (rear): the two rear pallets show, the forward pallets are gone. Log: "usn_f-14a:
      usn_f-14a_phoenix_pallets split into 4 islands (W2S1, ...)" (IRIAF: "... from usn_f-14a_phoenix_pallets").
   b. One Phoenix on Left 2 (left forward): only the LEFT FORWARD pallet shows (if the right one shows instead, the mesh frame is
      mirrored - report it). Zoom out past the LOD distance: still only that pallet.
   c. Stock loadouts (Default, AirToAirIntercept, Ferry ...) look exactly as before (all pallets, or none); a custom copy of a stock
      loadout without changes too.
   d. Blocks: Sparrow on Centre 1, then any store on Left 1 / Left 2 / Right 1 / Right 2 (F-14B: also Rockeye, Mk 84, GBU-16,
      TARPS on Right 1, ALQ-167 on Right 2) clears Centre 1; Centre 2 is cleared only by the rear stations (Left 1 / Right 1); Left 3
      only by Left 2, Right 3 only by Right 2. With the pallet store first, the Sparrow square is hatched ("Blocked by ...").
   e. Launch a custom F-14 with two rear Phoenix: in flight and after firing, the pallets stay as loaded (no flicker, no missing
      parts); drag / weight as the game computes them.

## Sheets revision 10 (TASK_344: mirror-aware grouping, blocking audit; plugin stays 3.4.3; game 0.9.3 Build 261204)
0. Install only `ALM2/build/stations/*.json` -> `<mod>/stations/` (433 files, revision 10). Saved loadouts of the 15 changed airframes
   (REPORT.md) may come back with fewer picks.
1. F/A-18E: L3 and R3 both offer the 480 gal tank; L2 / L4 are side slots of L3, R2 / R4 of R3. Load a tank on L3 and on R3: L4 and R4
   behave the same (both blocked or both free). Load AIM-120 on L2, then a GBU-32 on L3: L2 is cleared (the left AIM-120 station sits
   8 cm closer to the pylon); the same on the right side keeps both (the one known one-sided case).
2. Mirror on Mirage III (Spain) and AV-8B+: a pick on L1..L4 / L5, L6 mirrors to R1..R4 / R5, R6 (revision 9 mirrored L1 to R4).
3. Stock loadouts load unchanged and nothing in them is hatched / cleared: A-7E SEAD (300 gal tank + fuselage AIM-9), CF-18, MiG-23MLA,
   MiG-27, Tornado IDS AntiShipHeavy, Mirage V Pantera Strike. Then pick the same store again on one of those stations: nothing else clears.
4. CP-140 late: Internal stores, GBU-16 goes on the UPPER level (Bay 6/8/10/12), Mk 83 too; a lower position stays empty.
5. New game data: Vulcan offers the AGM-45 twin racks; P-42 buoy pool has the RGB-15/25/55/75 sonobuoys; F/A-18A centre AWW-9 pod loads
   (stock StrikePrecision) and its custom copy launches.

## 3.4.3 (TASK_343: close-up, icons, game names, hover, right-click reference, resizable)
0. Install the 3.4.3 DLL AND `dist/ui/loadout_icons/` (243 PNG) -> `<mod>/ui/loadout_icons/`, with the revision-9 sheets.
1. Row (F/A-18E): 11 squares 42 x 38 centred at any window width; loaded squares show the store ICON (32 px), the station number
   top-left, "×4" plate for GBU-53; side slots 18 px icon only; empty "—", blocked "×" on hatch. No icon file -> the store's type icon,
   else its name.
2. Click L6: the close-up opens under the row and fills the rest of the window: "Close-up · L6 group", L6 box (62 x 72, icon 40, game
   name, id) with L7 | L5 below. Right: "L6 · Left 6 — weapon type", Empty, ×; rows Air-to-air / Air-surface / Bombs / Other with
   type buttons (IR AAM, AAM, ARM, ASM, Land Attack / Land Strike, Guided Bomb, Fuel tank ...): the loaded type outlined red, types
   with nothing in the mission year dimmed and inert (hover: "... — from 2022").
3. Click a type: "‹ Back" + "L6 · <type>"; one row per family (AIM-120 AMRAAM, GBU-31 JDAM ...) with the version buttons; the family
   button loads the LATEST version of the year, a version button that version, dimmed versions do nothing; after a pick page 1 again.
   Back changes nothing. L7 (AIM-120 only): straight to the stores, no Back. Bottom line "Loaded: AIM-120C7 AMRAAM · 161 kg · mirror -> R7".
4. Names everywhere are the game's (incl. the US Naval Aviation mod's AIM-120 / GBU / JSOW names); stores the game does not name show
   the sheet label (e.g. some tanks / pods) and get a type from the store kind (Fuel tank, Pod).
5. Hover any square, box, type, family or version (also dimmed ones): a tag follows the mouse ("GBU-53 SDB_II ×4", "Blocked by L7, L5",
   "Guided Bomb: GBU-53 SDB_II — from 2022") and the status line shows station, full name, weight, "right-click: reference sheet".
6. Right-click a loaded square / box / family / version: the game's weapon reference window for exactly that version (a TER of Mk 82:
   the Mk 82). No sheet: status "No reference sheet for <name>". Empty station: nothing. The loadout never changes.
7. Resize Unit Status from 540 x 340 to 980 x 660: the row stays centred; type / version buttons wrap; the list scrolls when taller.
8. Unchanged: mirror, auto-clear / blocked rules, year gating, presets, VTOL box, pods, Bay / Buoys window with stacked columns.

## 3.4.2 (TASK_34 addendum 2: stacked multi-level bays; sheets revision 9)
0. Install the 3.4.2 DLL with the REVISION-9 sheets. Start line `Aircraft Loadout Manager 3.4.2: ...`.
1. P-3C (`usn_p-3c`) internal stores, Bomb bay: Empty, add Mk 46: the Add list says "up to 8", each + adds 2 (2, 4, 6, 8), − removes 2;
   the map fills an upper AND a lower cell of the same column together (hover: "stacked with B1 ..."). Add Mk 82 next to 4 Mk 46: the Mk 82s
   take whole columns, never the level above / below a Mk 46. In flight: no Mk 82 inside a Mk 46 (the clipping seen in 3.4.0/3.4.1).
2. P-3C preset "Recon" (stock: 4 Mk 46 on the upper level only): loads as two full columns, the footer says "Loaded with the columns
   filled together ...". Full stock Recon from the loadout list is unchanged (stock data).
3. CP-140 late: Mk 83 goes on an upper level alone (lower stays empty), GBU-16 on a lower level alone; Mk 46 / Mk 82 / DC in pairs;
   the 8 single DC positions (B1-B4, B13-B16) still take 1 at a time.
4. Il-38 (`wp_il-38`): AT-2 adds 4 at a time (its group is stacked in two levels); S-3A Mk 46 still 1 by 1 (side by side).

## 3.4.1 (TASK_34 addendum 1: rack label, rocket pods, own-nation presets, bay singles; sheets revision 8)
0. Install the 3.4.1 DLL with the REVISION-8 sheets (`ALM2/build/stations`). Start line `Aircraft Loadout Manager 3.4.1: ...`.
1. Gazelle (`fr_sa_342_gazelle`, French Helicopter Package): row L3 L1 R1 R2 R3 (R1 = gun pod), no Bay square. Small squares "LP"
   under L3 and "RP" under R3. Click LP: editor line "LP [SNEB pod ×5 ▾]" (+ Empty), no version / count; picking it fills the 5 left tubes
   (L7 L5 L6 L4 L2) and, Mirror on, the 5 right ones; squares read "SNEB", weight +110 kg. The pod part (FFAR_rail) appears on the
   model exactly as with the stock CAS loadout; Empty removes the rockets and the pod. Fire: 5 SNEB per side as in stock CAS.
2. Tornado IDS (`am_tornado_ids`): the centre square reads "Rack"; the window's tab "Bomb rack n/N", pane "On the rack". Real bays
   (P-3C, S-3A ...) still read "Bay" / "Bomb bay".
3. Presets (P-3C with a US squadron, then a Japanese one): only presets of that nation show (nation-less + the nation's own variants),
   never "(Japan)" / "(US)" suffixes or the other nation's variants.
4. Bay singles: S-3A Mk 46 - Add gives 1, + / − step by one (1-4; 3 = one station with 2 + one with 1); F-35C GBU-53 1-4 per bay
   station; Nimrod Mk 46 1-3 per station. Ready and launch a single-torpedo S-3A: the torpedo sits at the stock group's first position
   (built in memory) and drops normally. Log: no "in-memory" errors.

## 3.4 (new: compact Loadout tab + "Internal stores" window, TASK_34; sheets revision 7)
0. Install the 3.4.0 DLL with the REVISION-7 sheets (`ALM2/build/stations` -> `stations/`; the strips are no longer needed). Start:
   `Aircraft Loadout Manager 3.4.0: 433 station sheets ...` and the same patches as 3.3. With revision-6 sheets the tab still works
   (every station a main square, no side slots) - note it if you test that way.
1. Fit (Unit Status default 980 x 660; minimum 540 x 340). Open the Loadout tab of a carrier, then drag the window to its minimum
   width: header, caption, row, editor line, status and footer all visible without a horizontal scroll bar for A-7E, F/A-18E, F-14A,
   P-3C; at the default width the squares grow to 50 px and the row is centred. Note any clipped text (aircraft / squadron /
   loadout boxes are narrow at the minimum width).
2. A-7E (`usn_a-7e`, Nimitz): header "A-7E Corsair II", squadron, "Custom"/stock loadout, "· <year>", Mirror, Save. Caption "Left wing
   · seen from the rear · centre · Right wing". Row L4 L3 L2 L1 | R1 R2 R3 R4, no side slots. Click L4: white border, editor line
   "L4 [Mk 82 ▾] [version ▾] − 3 + TER  723 kg · n pts". The store list opens UPWARD; versions newer than the mission year are greyed
   "from <year>". Count − / + walks 1-2-3 with "no rack / TER" (3.1 rules, rack in memory where needed). Mirror on: R4 follows.
   Load a 300 gal tank on L2 with an AIM-9 on L1: both stay (stock loads them together, no auto-clear, a "tight fit" note).
3. F/A-18E (`usn_fa-18e`): 11 main squares L9 L8 L6 L3 L1 C R1 R3 R6 R8 R9; small squares under L6 (L7 | L5), L3 (L4 | L2), R3 (R2 | R4),
   R6 (R5 | R7). Put GBU-31 on L6: L7 / L5 are cleared if loaded ("Cleared L7 ..." in the status line) and turn HATCHED; hover says
   "Blocked by L6"; selecting L7 shows "L7 is blocked by L6: a store here clears it". Picking AIM-120 on L7 clears L6 (auto-clear as
   3.1). Squares 34-50 px; with 11 squares no scrolling at the minimum width.
4. AV-8B+ (`usmc_av-8b+`, Tarawa): VTOL box "VTOL launch (auto)" + Mirror + Save on the right; row L7 L5[L6|L4] L2[L3|L1] C2 C1
   R2[R1|R3] R5[R4|R6] R7. The 3.3 VTOL notice line sits between the status line and the footer; weight bar reads
   "9,331 / 9,415 kg vertical" (stock AirToAir) or "... / 14,061 kg short take-off". Repeat 3.3 steps 1-5 with the new layout.
5. F-14A (`usn_f-14a`): row L6 L5 L4 L2 C1 R2 R4 R5 R6 with L3 | L1 under L2 (Sparrow fwd / Phoenix aft at the same lateral spot),
   C2 under C1, R1 | R3 under R2. Phoenix versions AIM-54A / C year-gated as 3.1.
6. P-3C (`usn_p-3c`): row L4 L3 L2 L1 [Bay] R1 R2 R3 R4, the wide Bay square shows the load + count and 8 pips; the Buoys square
   under it "Buoys n/84 ⧉". Click Bay: window "Internal stores — P-3C Orion" with tabs "Bomb bay n/8" and "Sonobuoys n/84"; the
   game's hotkeys stay off while it is open (Space does not pause), Esc / X / Done close it and hotkeys work again.
   Presets row = the bay parts of the stock loadouts (e.g. "Default / ASW", "Strike / AntiShipHeavy", ...) + Empty.
   MIXED bay: Empty, then add 4 Mk 46 and 4 Mk 82 (category chips Torpedo / Bomb): the map shows 4 + 4 coloured cells, both lines
   "−  4  +", the footer "Bay 1,884 kg · sonobuoys ... · take-off N / 63,394 kg". Close, Ready: the aircraft carries both
   (log / Flight Deck loadout name ALM3_...); in flight both drop as their own weapons.
   Sonobuoys tab: chips Passive / Active / VLAD (SSQ-62 active, SSQ-53 passive, SSQ-77 VLAD); each click adds 4, − removes 4, the pool
   bar shows the mix; at 84 the list says "no room"; a 5th type says "types full" when the aircraft cannot carry more types.
7. CP-140 late (`rcaf_cp-140_late`, workshop): Bomb bay 16 positions, 7 types (Mk 54 DC, Mk 83, Mk 82, GBU-12, BL755, GBU-16, Mk 46).
   Load 4 Mk 46 + 8 DC + 2 Mk 82: accepted (DC go to the 8 small positions first, torpedoes to B7-B10); "+N fit" / "no room" update
   (torpedoes "no room" at 4: only 4 positions take them). Hover cells: "B7: Mk 46 ... · takes Mk 82, GBU-12, Mk 46, BL755, GBU-16, Mk 54
   DC". Ready and drop each type in flight.
8. Multi-count position: S-3A (`usn_s-3a`): Mk 46 go in pairs (the + on the Add list adds 2; "−" removes 2); Mk 82 / DC 1-2 per
   station. Also B-52G (3 positions, up to 9 M117 each) and F-35C (GBU-53 only x4 per bay). Note anything awkward.
9. Keyboard / saving: Save -> the editor line becomes "Save as [name] Save Cancel"; typing does not trigger hotkeys; the saved loadout
   appears in the loadout box as "★ name". Task-force points: editor line (station) and the weight bar tooltip (total).
10. Scrolling: no aircraft in the current sheets needs it (widest row: Rafale, 12 squares). If a row is too wide the squares shrink to
   34 px and ‹ › arrows scroll the row; the order never changes.

## 3.3 (new: "VTOL launch" box = a preference of the loadout, vertical launch from helicopter spots, notice line, TASK_33 + addenda)
0. Start: `Aircraft Loadout Manager 3.3.0: 433 station sheets ..., 7 patches applied, 0 failed` (same patches as 3.2; the
   CheckSupport prefix now also decides vertical launches). Install the 3.3.0 DLL with the revision-6 sheets (`ALM2/build/stations`).
   Log lines of this feature start `VTOL launch:`.
What 3.3 does (in memory, player decks only, no ini file): a player deck that already allows VTOL at some launch point also allows
VTOL on its Helicopter-only launch points (base Tarawa LP1-6, Invincible / Centaur LP1-4, carriers' helicopter spots ...) with a
lift-off heading of -60 (to port; spots that allow VTOL in their own file keep theirs). A custom loadout launches VERTICALLY when its
box is ticked AND it is within the vertical take-off limit AND the deck has a vertical spot for the aircraft; then the rolling point
refuses it and vertical points ignore VTOL_AllowedLoadouts. In every other case it launches as the deck normally does (rolling, short
take-off limit) - the box NEVER blocks Ready / Launch. Opened spots never take stock / AI / normal launches.
1. Box and notice (AV-8B+ `usmc_av-8b+` on base Tarawa `usn_lha_tarawa`): header shows "VTOL launch (auto)" left of "Mirror left
   and right". Under the weight bar a line ALWAYS shown for VTOL types that says what will happen, e.g. the Empty loadout at 100 %
   fuel (8,435 kg): "VTOL capable: 980 kg under the vertical take-off limit — launches from a helicopter spot · vertical take-off uses
   fuel: ×0.80 on launch" (AV-8B+ file: no VTOL_RangeMultiplier, game default 0.8). Not shown for F-14 / helicopters.
2. Three light AV-8B+ launch together from the helicopter spots: stock AirToAir in the tab (9,331 kg, "VTOL capable: 84 kg under ...
   — launches from a helicopter spot"; the tab's first loadout, Default, is 10,879 kg): box ticked "(auto)", readout "N kg  ·
   Vertical take-off limit 9,415 kg". Count 3 on the Flight Deck tab, Launch: log `VTOL launch: LHA-1 ...: helicopter launch points
   LaunchPoint1, ..., LaunchPoint6 also take VTOL aircraft whose custom loadout has VTOL launch on (in memory; lift-off heading -60)`;
   the aircraft taxi to LP1-6 (port side), turn to -60 on the spot, hover and leave 60 degrees to port (not over the spots ahead);
   two or three are on spots / in the air at the same time instead of one by one from LP7. Fuel drops to 80 % at lift-off.
3. Heavy -> rolls, no block: stock Strike (12,055 kg): box unticked "(auto)", readout "Short take-off limit 14,061 kg", notice "Too
   heavy for a vertical take-off by 2,640 kg — will roll". Launch: LP7, rolling (STO), exactly as 3.2.
4. Hand tick over the limit -> rolls, no block: on Strike click the box: ticked, no "(auto)", small "auto" button; Ready / Launch
   stay ENABLED, readout stays "Short take-off limit 14,061 kg", notice "Too heavy for a vertical take-off by 2,640 kg — will roll";
   it launches rolling from LP7. Remove stores / lower fuel below 9,415 kg: notice "VTOL capable ... — launches from a helicopter
   spot", readout "Vertical take-off limit", launches from LP1-6. "auto": "(auto)" back, button gone.
5. Hand untick of a light loadout: AirToAir, click the box: unticked, "auto" button, notice "VTOL capable: 84 kg under ... — VTOL
   launch unticked, will roll", rolls from LP7. Save it ("Save as loadout"), pick another loadout and the saved one again: box comes
   back unticked with "auto" (mode saved with the loadout). A stock loadout from the list always starts in auto.
6. AI / stock Harriers still roll: a STOCK AV-8B+ loadout from the game's Flight Deck tab rolls from LP7 (never LP1-6). An AI Tarawa
   launches as before (no `VTOL launch:` line for it). Helicopters (CH-46, AH-1) still use LP1-6 normally, also during vertical launches.
7. Yak-38 (`wp_yak-38`) on Kiev (LP1-6 Helicopter,VTOL with VTOL_AllowedLoadouts AirToAir,Strike and VTOL_Rotation -60 in the data,
   LP7 rolling): light custom loadout -> auto ticked, "Vertical take-off limit 11,300 kg", notice ends "×0.92 on launch". Launch:
   vertical from LP1-6 (also when started from a stock loadout other than AirToAir / Strike), 60 degrees to port. Untick: rolls from
   LP7 as in 3.2. No `helicopter launch points` line for Kiev (nothing opened, headings unchanged).
8. Garibaldi (workshop 3505420313, `mm_lha_garibaldi`, `mm_av-8b_plus`; 6 VTOL points with lists, no rolling point): a light custom
   loadout started from Strike (3.2: blocked) is auto ticked and launches vertically. Unticked / too heavy: as 3.2 (AirToAir base ->
   vertical with the vertical limit; Strike base -> the 3.2 "no launch point" blocker, the only deck blocker left).
9. GR.3 (`raf_gr3`; also GR.1, AV-8A, P.1154, F-35B: no vertical figure): notice "Vertical take-off limit not known — will roll", box
   unticked in auto. Tick it by hand on Invincible (`rn_cvs_invincible`): "Vertical take-off limit not known — launches from a
   helicopter spot (short take-off limit held)", readout "Short take-off limit 11,431 kg", launches vertically from LP1-4 (heading
   -60). Over 11,431 kg: the usual short-limit blocker.
10. No vertical spot -> rolls, no block: a light ticked loadout (saved, then picked again) of the Spanish AV-8B+ (`spa_av-8b_plus`)
   on a deck whose helicopter spots refuse Harriers (mod Juan Carlos `ae_lhd_juan_carlos`, every helicopter spot has SupportedClasses;
   or Principe de Asturias): box still ticked (it belongs to the loadout), notice "No vertical spot on this deck — will roll", Ready / Launch enabled, it rolls from the ski-jump spot.
11. Save / reload: ready a light ticked AV-8B+ on the Tarawa (pending), save, reload, launch: still LP1-6 (mode + weight read back
   from custom_loadouts.json: log `VTOL launch: ALM3_... read back ... -> vertical where the deck has a vertical spot`). Also hand-ticked.
12. MV-22B: Helicopter type, no sheet, nothing changes. F-14 and helicopters: no box, no notice line.

## 3.2 (new: deck-dependent take-off limit and custom loadouts on decks with VTOL_AllowedLoadouts, TASK_32)
0. Start: `Aircraft Loadout Manager 3.2.0: 433 station sheets ..., 7 patches applied, 0 failed` (3.1 had 5; new:
   `PointCheckSupportPatch`, `SupportPointCheckSupportPatch`).
Set-up: install the 3.2.0 DLL with the revision-6 sheets (`ALM2/build/stations`; revision-5 sheets still load, but then every
VTOL type shows only its short take-off limit). Log source `LoadoutManager`; every line below starts `Take-off limit for <type> on <unit>:`.
What the game decides (261130 decompile): a deck with any launch point `AllowedType=Plane,VTOL` launches EVERY VTOL type rolling,
whatever the loadout (carriers, LHA Tarawa, Invincible, Kiev, airbases); only decks without such a point launch vertically
(base game: Alaska CGN, the RoRo `wp_ms_roro_b`; mods: Galicia LPD, Trieste LHD base fit, Alaska VLS).
1. AV-8B+ (`usmc_av-8b+`) on an LHA (base `usn_lha_tarawa`, or the mod Tarawa Y2K / Wasp): weight readout
   "N kg  ·  Short take-off limit 14,061 kg"; tooltip "Short take-off limit in force: this deck launches the aircraft with a rolling
   take-off. From a deck without a rolling launch point the vertical take-off limit applies: 9,415 kg."; log "... the deck launches it
   rolling (short take-off); limit in force: Short take-off limit 14,061 kg (medium confidence)". Launch: it rolls (STO).
2. The same AV-8B+ on a small deck without a rolling point (mission editor: Alaska CGN, RoRo, or the mod Galicia / Trieste):
   "Vertical take-off limit 9,415 kg"; log "... the deck launches it vertically ...". Load it to between 9,415 and 14,061 kg: Ready
   and Launch are disabled, status "Over the vertical take-off limit by N kg: reduce fuel or stores."; lower the fuel until it fits:
   enabled again, and it takes off vertically. The same loadout on the LHA (step 1) is allowed.
3. Yak-38 (`wp_yak-38`) on Kiev - **unaffected by the 3.2 fix**: expect **Short take-off limit 12,000 kg** (Kiev LP7 is
   `Plane,VTOL` with no loadout list, so the game rolls every Yak-38 loadout from LP7, stock AirToAir / Strike too - check that a
   stock Strike launch and a custom loadout both make a rolling take-off, as in 3.1). On the RoRo `wp_ms_roro_b`: "Vertical take-off limit 11,300 kg". Yak-38M1 (mod) the same with 12,000 / 11,300 (low:
   over the vertical figure only warns "Over the listed vertical take-off limit ... not enforced").
4. V-19A on Alaska CGN: "Vertical take-off limit 8,391 kg".
5. F-35B (`usmc_f-35b`, mod) on the Wasp and, if possible, on a vertical-only deck: always "Short take-off limit 27,200 kg"
   (no published vertical figure); same for AV-8A / Harrier GR.1 / GR.3 / P.1154 ("Short take-off limit ...").
6. MV-22B (`usmc_mv-22b` / `jgsdf_mv-22b`): these are `UnitType=Helicopter` and have NO sheet (no stock store on a hardpoint), so they
   are not in the Loadout tab's aircraft list; nothing changes for them. Confirm only.
7. Non-VTOL aircraft (F-14A): "N kg  ·  Max take-off 33,724 kg", status texts unchanged ("Over max take-off weight by ...").
8. No line "the deck could not be resolved" in the log during 1-7 (if one appears, the short take-off limit was used: report it).
9. Custom loadouts on decks with `VTOL_AllowedLoadouts` (3.2 fix): Garibaldi and Garibaldi 91 (workshop 3505420313;
   `mm_lha_garibaldi` / `_91`: every VTOL point lists AirToAir / AirToAirLongRange / AirToAirIntercept / AirToAirInterceptLongRange /
   Ferry (+Empty), no rolling point) with an AV-8B+ (`mm_av-8b_plus`) on board:
   a. Start from the stock AirToAir loadout, change a station: readout "Vertical take-off limit 9,415 kg", Ready / Launch enabled.
      Launch: the aircraft takes off VERTICALLY from a deck spot. Log: `VTOL_AllowedLoadouts: custom loadout ALM3_... is checked as
      its base loadout AirToAir.` and `Take-off limit for mm_av-8b_plus on ...: the deck launches it vertically ...`.
   b. Start from a stock loadout the deck does not list (e.g. Strike), change a station: Ready / Launch DISABLED, status "This deck
      has no launch point for ... with this loadout (launch points check it as its base loadout Strike): start from a stock loadout
      this deck launches."; log WARN `... no launch point of the deck takes this loadout ...: Ready / Launch blocked`. No order hangs.
   c. Stock AirToAir from the game's own Flight Deck tab still launches vertically; stock Strike still cannot (game behaviour).
   d. Save with a custom AirToAir-based loadout readied, reload, launch: it still launches vertically (the base name is read back
      from custom_loadouts.json).
10. Decks with lists AND an unrestricted rolling point (mod Tarawa Y2K, Wasp, Canberra LHD-CV, Garibaldi 94): custom loadouts roll
   exactly as before (Short take-off limit).

---
(3.1 plan follows.)

Set-up (3.1): install DLL + `stations/` + `strips/` (all three from the same build). Mission 1985 with a player carrier (F-14A, A-6E,
A-7E, S-3A), a player airbase (P-3C), an F/A-18E somewhere if possible, one AI carrier. Log source `LoadoutManager`.

## 3.1
1. Start: `Aircraft Loadout Manager 3.1.0: 433 station sheets ...`, 5 patches, 0 failed. No `Strip picture ... is not installed` lines.
2. Strip, F-14A: rear-view picture across the top, a dot on every mount, a line from each dot to its square; fuselage split squares
   (Sparrow / Phoenix) show 3 mounts as ONE summary square ("3 mounts") - click it: the block lists the stacked mounts; pick one.
   Resize the Unit Status window: picture, dots and squares scale together (dots stay on the airframe). Note misalignments.
3. Colours: loaded = red dot/line/square with "AIM-54C x1"-style text and the rack under it, empty = grey dashed "—"; Bay / Buoys
   squares amber with summary; the bay outline dashed amber on the P-3C fuselage.
4. Station block (A-6E Left 2): family buttons (Mk 82, Mk 83, AGM-..., tank); pick Mk 82 -> version dropdown (Mk 82 / Snakeye;
   a version newer than 1985 is greyed "— from <year>"), count stepper 1..6. Counts: 1 = bomb on the pylon, 2-3 = base-game TER (the
   aircraft's MER hidden), 4-5 = MER with that many bombs, 6 = stock MER6. Launch each and LOOK: rack, bomb count, positions, no
   floating store, the right parts (MER shown only for 4-6). Log: `In-memory rack alm3_usn_ter_mk82_3_a13_usn_mk-82 registered`.
5. A-7E: Mk 82 x2 / x3 use the A-7E's own TER (no `In-memory rack` line), Rockeye x2 on its TER.
6. Mirror left and right (on): a count picked on the left goes to the right with the right's arrangement (TER outboard shoulder on
   each side). Off: sides independent. A pair that cannot take it: status "... loaded on Left 2 only."
7. Clears: on an aircraft whose wing/fuselage mounts overlap (F-14A Sparrow fwd vs Phoenix pallet, A-6E x4/x5 next to a tank),
   pick the overlapping store: the other square empties and the status line says "Cleared <station> (overlap)". Nothing is greyed.
8. Weight and task-force points: the weight bar changes with count and version; "Task-force points N" changes (Mk 82 vs Snakeye,
   AIM-7M vs AIM-7E-2 on the F-14A). Compare a stock loadout's figure with the campaign screens if you can.
9. Versions beyond the aircraft's own table: F-14A Phoenix AIM-54C (1986+) and Sparrow AIM-7E-2: launch, stores correct and usable.
10. F/A-18E (19 columns): squares in two rows, readable, none overlapping, lines reach every square.
11. Save / reload with a pending task and an airborne aircraft carrying an in-memory TER x2 and an in-memory MER x5: both come back
    with racks and remaining bombs; `registered` lines appear again after loading; no `Cannot find ammunition`.
12. `InMemoryRacks=false`: TER x2 launches as ONE bomb on the pylon with the log line `... InMemoryRacks=false - the station loads ...`.
13. Fit: at 1290 x 600 the strip, an open station block and the bottom bar show without scrolling for the F-14A / A-6E / P-3C;
    larger blocks scroll, strip and bottom bar stay.
14. Regression (3.0.x checks below that still apply): keyboard lock (11a), helicopter decks (3a), bays (28a), buoys (25-28c),
    weight block (30-32), presets / stations_hash (10, 28c), AI decks (20), save/reload (21-24).

---
(3.0.x plan follows: superseded where 3.1 changed the station table - Link tick box, greyed conflicts, per-row dropdowns.)

# ALM plugin 3.0.1 - in-game test plan (ordered by risk)

Nothing here has been run for 3.0.1: built and unit-tested outside the game only. 3.0.0 was installed and seen by the user (tab, tables, dropdowns, steppers, meters render in game style and work); new or changed checks are marked **[3.0.1]**. Install 3.0.1 only together with the revision-4 sheets (part rules).
Set-up for all tests: Keel on; ALM 1 off (same plugin GUID); a test mod folder holding `AircraftLoadoutManager.dll` (from `plugin/dist`) and `stations/` (copy of `ALM2/build/stations`). Log: BepInEx `LogOutput.log`, source name `LoadoutManager`. User files: `%USERPROFILE%\AppData\LocalLow\Triassic Games\Sea Power\Aircraft Loadout Manager\` (`config.ini`, `presets.json`, `custom_loadouts.json`).
Suggested mission: player carrier with F-14A and S-3A, a player airbase with P-3C, one AI carrier, date 1985.

## A. Does it start, does it stay out of the way
1. Start the game. Log line `Aircraft Loadout Manager 3.0.1: 429 station sheets ..., 5 patches applied, 0 failed`. Any `Patch ... failed` line names the part that is off - stop and report it.
2. Load a mission WITHOUT opening Unit Status, play two minutes, launch a stock loadout from Flight Deck. Expect: no `LoadoutManager` error lines, behaviour as without the mod.
3. Select the AI carrier (if the game lets you view it) and an escort without a flight deck: no Loadout tab. Select a player ship with a flight deck: tab "Loadout" directly after "Flight Deck".
3a. **[3.0.1]** Helicopter decks: a player frigate/destroyer with an SH-60B / SH-2F / Lynx / Ka-27 on board has the Loadout tab. Ready the helicopter (pending), launch it, let it fly: the tab stays (Aircraft list keeps the type; Ready disabled with "No aircraft of this squadron on board" while none is on deck). A ship that still shows no tab writes one log line `No Loadout tab for <ship>: <reason>` - report that line.
4. Open and close Unit Status ten times, switch between units with and without decks, end the mission and start another: the tab appears once, never twice; no error lines; no leftover tab on a unit without a deck.

## B. The tab itself (native controls - highest UI risk)
5. **[3.0.1]** Density and clipping: every dropdown in the station, bay and buoy tables shows its WHOLE arrow box at the default width (~1290 px) and when the window is made narrow; rows are about 34 px with no blank band between them; station labels are short ("L2 / R2", tooltip = full name and the aircraft file's comment); the steppers' + and - are whole. P-3C: header, 4 pylon pairs, bay block and 3 buoy rows fit in about 600 px, otherwise the tables scroll and the meters + Ready/Launch stay pinned at the bottom.
5b. Layout against `ALM2/ui_ref` and the mock-up: selectors row, station table with Left | Link | Right, bars with Ready/Launch at their right, status line. Note anything clipped, black-on-dark text, or a table that does not scroll with the mouse wheel when the window is small (the tables sit inside one outer scroll area).
6. Open a station dropdown in 1985 on the F-14A: stores stock never carries there are absent; a later store shows "— from 19xx" and is GREYED and not selectable. If it is not greyed, picking it must be refused with the reason on the status line (that fallback is built in) - report which of the two happens.
7. Link ticked: change Left, Right follows; change Right, Left follows. Untick, set different stores: status line "... carry different stores" and Ready stays enabled. Tick again: Right takes Left's store.
8. A store with an enforced conflict (e.g. P-3C `Left 3` Harpoon against `Left 1` Mk 54 depth charge, sheet `conflicts`): pick one, the other shows "— conflicts with ..." and cannot be picked. A pair that stock itself loads (`enforce: false`) only gives a "tight fit" note.
9. Loadout selector: lists Custom, the stock loadouts valid for the year and the squadron's nation, then saved ones (star). Picking a stock loadout fills the rows; editing a row switches the selector to "Custom"; setting it back by hand switches it to the stock name again.
10. Type a name, "Save as loadout": appears with a star, survives a game restart, same name overwrites. Empty name gives "Custom n".
11. Change Aircraft / Squadron on the Loadout tab, look at Flight Deck: same aircraft and squadron selected there, and the other way round.

11a. **[3.0.1] Keyboard.** Click into the "Save" name box and type a name containing spaces and use Backspace: the game does NOT pause/unpause and the UI does NOT hide; the text is edited. Then, each separately: click on the map / 3D view, select another tab, close Unit Status, select another unit, end the mission - after each, Space pauses the game and Backspace hides the UI again (the lock never sticks). Also: type in the box, then click a dropdown of the tab: hotkeys work again. Log: no `Typing lock` errors.

## C. Ready / Launch (highest gameplay risk)
12. F-14A, mixed custom load, Ready: a pending task appears on Flight Deck with the star name, the ready-up time equals the base stock loadout's, deck ammunition drops as for a stock loadout of the same stores. Launch it: the aircraft carries exactly the picked stores on the picked stations (external view), pylons/racks shown or hidden correctly, weapons usable.
12a. **[3.0.1] Parts (needs revision-4 sheets).** External view after launch: P-3C with Mk 54 / Rockeye on the inner wing stations (Left 1 / Right 1) - inner pylons SHOWN, no floating store; P-3C with those stations empty - pylons as the rules say; A-7 with a multiple-rack (TER/MER) load - rack shown; A-7 with single bombs - rack hidden, pylon shown; F/A-18 wing pylon empty vs loaded; one mod aircraft. Compare an unchanged stock loadout launched from the tab with the same from Flight Deck: identical parts. With revision-3 sheets the base loadout's list is used, minus parts under a loaded station.
13. The count: set 2 on Flight Deck, press Launch on Loadout: two aircraft. (The mock-up has no count field; the tab uses Flight Deck's.)
14. Same loadout readied twice: only ONE new entry in the Flight Deck loadout list (names are content-derived). A different load adds one more.
15. Unchanged stock loadout launched from the Loadout tab against the same stock loadout launched from Flight Deck: identical aircraft (stores, hidden parts, sensors, gun).
16. Custom loadout started from a stock loadout with special keys (a tanker/buddy store, an EA-6B-type jammer loadout, a loadout that swaps the gun): sensors, gun and supply system as in that stock loadout.
17. `DateBased_` station (S-3A torpedo) in 1975 and 1985 missions: the store that the year gives, same as stock.
18. Fuel 60 %: after take-off the aircraft's fuel is 60 % of full (internal + tanks). Check it is applied once (not again after landing/relaunch of another aircraft, not on reload - test D21).
19. VTOL (AV-8, Yak-38) from a ship whose pads list `VTOL_AllowedLoadouts`: a custom loadout is not in that list, so only rolling launch points accept it. Expect a normal rolling take-off; on a ship with pads only the task may wait forever - report what happens (no patch was written for this).
20. AI: play 20 minutes with AI carriers launching. No AI aircraft ever carries an `ALM3_...` loadout (check a few with the debug info / encyclopedia), no `LoadoutManager` lines mentioning an AI deck. Player auto-behaviours (CAP automation, SAR, airstrike planner): do they ever pick a starred custom loadout on their own? Report if so.

## D. Save / reload
21. Ready a custom loadout (pending, not launched), launch another one (airborne, fuel 60 %), save, quit to desktop, load: pending task still there with the same loadout and launches with the right stores; the airborne aircraft still has its stores and its fuel is what it was when saved (not cut again).
22. Same save with `custom_loadouts.json` renamed away: game loads, log warns `... is not known any more` / `empty placeholder`, aircraft are unarmed, nothing crashes; other pending stock tasks keep their loadouts (indexes preserved).
23. Save with a custom loadout, disable the mod, load: game must load (unknown loadout name) - report what the aircraft/task do.
24. Mission restart and next mission of a campaign: no entries from the previous mission in the Flight Deck list; picks on the Loadout tab start from the first stock loadout again.

## E. Sonobuoys (P-3C, S-3A, SH-60, NH90/Merlin)
25. **[3.0.1]** P-3C: section "Sonobuoys" with three rows, "84 chutes shared by all types" (sum of the stock groups 56 + 18 + 10; several buoys may share a chute point as in stock). A stock loadout opens with its own counts; "free" = 84 - used. Count steppers stop at the pool total; all 84 may be one type. "up to N types" is at most the number of buoy types offered (4 on the P-3C).
26. Launch 10 x SSQ-53 + 5 x SSQ-62: the aircraft reports exactly 10 and 5; buoys drop normally from sensible places; the remaining chutes are empty.
27. "Add buoy type" beyond the three stock buoy stations: allowed while the weapon system has free stations (status shows "up to N types"). Launch with 4 types: all four present with the right counts, and no buoy model visible outside the aircraft (borrowed stations are wing/bay stations; the buoys are placed at their chute points, but the station's carriage/parent is the borrowed one). If anything looks wrong set `BorrowStationsForBuoys=false`.
28. **[3.0.1]** Helicopter with one placeholder point (NH90: 20 positions on 1 point): pool shows 20; Nimrod 150. (`BuoyPoolLimit` is gone; an old config.ini line is ignored.)
28b. **[3.0.1, rev 4]** S-3A (or any aircraft whose buoy type has `until`): in a mission after that year the type shows "— until 19xx" and cannot be loaded. P-3C with 5+ buoy types not possible (4 types); on an aircraft with fewer buoy stations than types, the extra type goes to a spare station (log shows no error) and drops normally.
28c. **[3.0.1, rev 4] stations_hash.** Save a loadout, edit that aircraft's `stations_hash` in its sheet (any other 16 hex digits), restart: the saved loadout is not in the Loadout list and the log has one `was made for other stations` line; a save holding a launched aircraft with that loadout loads it without stores with the same kind of line. Restore the sheet: the loadout is back. A sheet note `parts_geometry_stale` gives one `note parts_geometry_stale` log line.
28a. **[3.0.1] Bays.** P-3C: one "Bay" block (type dropdown, count stepper 0..8, share bar, "Add store type"), no per-station bay rows. 4 x Mk 46: the torpedoes go to the stations stock's Recon loadout uses (2 left, 2 right); add a second type (Mk 82) with 4: fills the other four; the count cannot pass 8 in total. A stock loadout selected from the Loadout list keeps its exact stations until the bay is edited. An aircraft whose bay stations take different store sets shows one line block per set ("Bay A", "Bay B").
29. `HideWeaponsInsideSystem`: in this build the hardpoint key is read into `_alwaysDisplayWeaponsOnSystem` (default true): `True` = stores always drawn, `False` = hidden while the bay is closed. Check on a bay aircraft (S-3A, P-3C bay) that custom-loaded bay stores show/hide exactly like stock ones.

## F. Weight
30. Aircraft with a high/medium-confidence limit: overload it - bar value turns red, status "Over max take-off weight by N kg", Ready and Launch disabled, "Save as loadout" still works. Reduce fuel with the stepper until it clears.
31. Aircraft with a low-confidence limit: over the limit gives the note "... not enforced", buttons stay enabled. With `BlockOnLowConfidenceLimit=true` it blocks.
32. Aircraft with limit 0: bar shows the weight only, never blocks.

## G. Bad data
33. Corrupt one sheet (truncate the json): that aircraft disappears from the Loadout tab's Aircraft list, log names the file, every other aircraft works, stock loadouts of that aircraft work on Flight Deck.
34. Remove the `stations` folder: no Loadout tab anywhere, no errors in a loop.
35. Corrupt `presets.json`: tab works with no saved loadouts; the bad file is kept as `presets.json.bad`.
