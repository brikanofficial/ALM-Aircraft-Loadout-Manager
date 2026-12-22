# ALM plugin 3.0.2-test - in-game test of in-memory containers (TASK_31 item 12)

Build: `dist/AircraftLoadoutManager.dll` = 3.0.1 + the test options below; nothing else changed. The plugin reports version
3.0.2 to Keel (Anchor Chain parses the version with System.Version, so "-test" would stop it loading); the log line says
`Aircraft Loadout Manager 3.0.2-test`. Switch: `TestInMemoryRacks` in `config.ini` (LocalLow/.../Aircraft Loadout Manager),
default true when the line is missing. To go back: set it false, or install 3.0.1 again.

## What the build adds
On the **A-6E** (no TER of its own: the rack is the base-game `usn_ter` mesh) and the **A-7E** (has its own TER sub-model,
which stays hidden under this rack) every wing pylon that stock loads with Mk 82 gets two extra options:
`Mk 82 ×2 · TER (test)` and `Rockeye ×2 · TER (test)` (no base TER container exists for Rockeye).
Each one is a container that has no file: a copy of base `usn_ter_mk82_3.ini` (same mesh, mass 50 kg, drag figures, salvo
1000) holding 2 rounds at the centre position and the OUTBOARD shoulder (inboard shoulder empty), named
`alm3_ter2l_<store>` (left stations) / `alm3_ter2r_<store>` (right). Left/right linking picks the mirrored rack.
A-6E: W1S1, W1S2, W1S4, W1S5. A-7E: W1S3-W1S8 (W1S3/W1S6 are the inner pylons where stock has only single bombs).

## Set-up
Mission (1985) with a PLAYER carrier or airbase holding A-6E and A-7E and Mk 82 + Rockeye in its magazine; one AI carrier
or airbase with A-6E/A-7E if possible. Log: BepInEx `LogOutput.log`, source `LoadoutManager`.

## Checks (report each: OK / what happened, screenshot of 3-5)
1. Start: `Aircraft Loadout Manager 3.0.2-test: ...` and, when the Loadout tab first shows an A-6E/A-7E,
   `Sheet usn_a-6e: 8 test options with in-memory TER racks` (A-7E: 12). No error lines.
2. Loadout tab, A-6E: Left 1 / Right 1 dropdown lists `Mk 82 ×2 · TER (test)  (510 kg)` and `Rockeye ×2 · TER (test)  (494 kg)`.
   Pick Mk 82 ×2 on Left 1 (Right 1 follows), and Rockeye ×2 on Left 2 / Right 2. Weight per pair 1,020 / 988 kg; the
   take-off weight bar moves by that amount.
3. Ready: a pending task appears; the log shows `In-memory rack alm3_ter2l_usn_mk-82 registered (...)` (and r, and the
   Rockeye ones) - once per rack. Deck magazine: Mk 82 drops by 4, Rockeye by 4 (2 per station). No
   `Cannot find ammunition` / `missing ini file` lines.
4. Launch, external camera: on each pylon a TER (the base-game rack) with exactly 2 bombs - centre and OUTBOARD shoulder,
   inboard shoulder empty; nothing floating; the A-6E's MER part is NOT shown on those pylons; on the A-7E its own TER part
   is not shown (only one rack visible). Compare with the A-7E stock `TER_L` loadout (2 Mk 82 on its own TER) for size
   and position - report how the base TER mesh sits on each pylon (gap, overlap with the pylon or flap).
5. Weapons panel of the airborne aircraft: 4 Mk 82 + 4 Rockeye listed under the right names (not `alm3_...`).
6. Release: drop the Mk 82 on a target (salvo/all): both bombs of each rack release, the racks stay on the pylons; then
   the Rockeye. Ammunition counts go to 0; no errors.
7. Same on the A-7E: Mk 82 ×2 on Left 4 / Right 4 and Rockeye ×2 on Left 2 / Right 2 (inner pylons, close to Left 3 -
   report any rack clash with a store on Left 3/Right 3: these test options have no geometry check).
8. Save / reload: with one test-rack aircraft pending on deck and one airborne with 1 of 2 bombs dropped per rack, save,
   quit to desktop, load. Expect: pending task keeps the loadout and launches with racks + 2 bombs; the airborne aircraft
   still shows the racks with the remaining bombs (1 per rack) and can drop them; log shows the `registered` lines again
   (the game's ini cache is new after loading), no `Cannot find ammunition`.
9. AI decks: AI A-6E/A-7E launch only stock loadouts (no `ALM3_` names, no `alm3_ter2` racks); no `LoadoutManager` line
   about an AI unit.
10. Fallback: set `TestInMemoryRacks=false`, restart, load the save from 8: the test options are gone from the dropdowns;
    the saved custom loadout cannot be rebuilt (log: `... Unknown station or option ...` / `not known any more`), the
    aircraft load WITHOUT stores but the game and the deck keep working. Set it back to true afterwards.
11. Stock containers still work: A-4 with `usn_ter_mk82_snakeye_3|MER` (stock loadout from Flight Deck) looks and drops
    as before.

## Mechanism (for the reviewer)
Game 261130: every container read goes through `Utils.openIniFile("/ammunition", "/<name>.ini")` -> `IniHandler.open`,
which maps "ammunition/<name>.ini" through `IniHandler._pathMapping` to a path, turns that into a cache key and returns
the cached ini without touching the disk when `IniHandler._cache` has the key (hardpoint loader, `GetAmmoLoadInfo` for the
loadout count, `StoreDrag`, buddy refuelling). The plugin uses the game's public in-memory constructor
`new IniHandler(key)` + `AddSection` and adds one `_pathMapping` entry for its own name. No Harmony patch, no file.
The game's `invalidateCache()` (mod menu, object reload) removes it like any cached ini, so the plugin re-checks with the
game's own `openIniFile` right before every use (building the loadout, and in the createAircraft prefix before the
aircraft's hardpoints load). If it cannot be made readable, that station loads the single store instead with the log line
`In-memory rack ...: registration failed - the station loads one usn_mk-82 instead` - a missing container would make the
game stop loading the rest of that weapon system.
