# TASK 3.4.8: F-4E Maverick clipping, F-14 merged forward stations, Loadout tab sync bugs

INSTALLED now: DLL 3.4.7 (my RowGrid changes on your 3.4.6) + your forward-mount sheets (manifest 7c387378...).
Build plugin 3.4.8 (+ sheets if needed), test; do NOT install (I will). User screenshots (cloud): /mnt/user-data/uploads/
91f9d7c0-image.png, d339a4ae-image.png, fed116b3-image.png (F-4E from below / side / front).

A. F-4E: "AGM-65 touching each other and pylons". usaf_f-4e and iriaf_f-4e: Left 4 / Right 4 option usn_agm-65b x2 on
   LAU-88_Left / LAU-88_Right (stock). The checker reported nothing (no airframe close/hit, no conflict). Find out:
   - which rack positions the game's stock loadout uses for the 2 rounds, and which positions ALM uses when it rebuilds the
     pick (custom loadouts); whether the rounds intersect each other or the launcher/pylon in either case;
   - why the check missed it (store-vs-store inside one option, store-vs-rack/pylon part) and fix the check;
   - if ALM picks the wrong rails, fix it to match stock; if the game's own rack geometry clips, report it (stock stays as the
     game defines) and say what a fix would need.
   Then run the fixed in-option check on all sheets and report other options whose own rounds touch each other or their
   carrier (non-stock ones get blocked/removed under the 3.4.5 touching rule).
B. F-14 (usn_f-14a, usn_f-14b, iriaf_f-14a): combine Left 2 + Left 3 into ONE station square, and Right 2 + Right 3;
   "the missiles keep their specific hardpoints". The square offers the union of both stations' options; each option still
   goes on its own game station (Sparrow on W1S5 / W1S6, Phoenix and bombs on W2S1 / W2S2); loading one empties the other.
   Top row becomes L6 L5 L4 L2/3 C1 R2/3 R4 R5 R6 with L1 under L2/3, C2 under C1, R1 under R2/3. Label "L2/3" /
   "Left 2/3"; mirror L2/3 <-> R2/3; blocking, pallet split and pallet blocks unchanged (they apply to the real stations);
   saved loadouts keep working (picks stay per game station). Make it data-driven (a sheet layout field listing merged
   station sets, generated for these three sheets only) with generic plugin support.
C. Bug: the Loadout tab's aircraft dropdown is not synced with the flight deck: it lists aircraft that have launched and
   are no longer on board the ship/airbase. List only aircraft currently on board (deck/hangar, not airborne/launching),
   refresh when aircraft launch, land, are lost or move; if the selected one leaves, select the next one on board (or show
   that none are on board).
D. Bug: selecting a helicopter in that dropdown flashes back to the first airframe in the list. Find the cause (list rebuilt
   on refresh resetting the selection? helicopters held in another collection?) and fix it so the selection stays.
Tests for A (check), B (merge: options union, hardpoint mapping, mutual clear, mirror) and the list filter where testable;
TESTPLAN 3.4.8 steps for C and D in game. Version 3.4.8, changelog line. Report sha256 / manifest and install steps.
