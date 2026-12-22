# TASK 3.4 — compact Loadout tab + "Internal stores" pop-up (user approved 2026-12-03 23:06 EST: "i like, do the UI update")

Mock-ups (canvas https://claude.ai/artifact/XBpoe9E6SD7EurVDx8tpPe): #artboard-A7Mini, #artboard-F18Mini, #artboard-AV8Mini,
#artboard-P3Mini, #artboard-CP140Popup (the approved pop-up). Their markup is a picture of the target, not code to port.
Builds on 3.3.0 (VTOL launch box, notice, deck-dependent limits, CheckSupport prefixes, keyboard lock, in-memory racks) - keep all of it.

## A. Compact Loadout tab (replaces the rear-view strip UI)
1. No rear-view picture. Target width ~520 px so it fits the default Unit Status window (check the real default width in the game/sp-controls code and size to it).
2. Header line: aircraft name, then "squadron · Custom · year"; right side: [VTOL launch (auto)] (VTOL types only, 3.3 behaviour) [Mirror] [Save].
3. Caption line: "Left wing · seen from the rear · centre · Right wing".
4. ONE station row in strict left -> centre -> right order as seen from the rear (user rule: always Left, Centre, Right, never folded).
   - Main squares (~42-50 px): store short name (+ "×n"), station id (L4, C, R1...). Loaded = red border, empty = dashed, selected = white.
   - Side slots: stations that sit within ~0.7 m laterally of a bigger neighbouring pylon and clash with it (the sheet's clears) are small squares
     UNDER that pylon, left-to-right by x (F/A-18E: L7|L5 under L6, L4|L2 under L3; AV-8B+: L6|L4 under L5 ...). Hatched = blocked, tooltip says by which station.
     Fwd/aft mounts at the same lateral position (F-14 Phoenix/Sparrow) use the same rule (slot under the main). Define the grouping rule in the generator,
     test it on F/A-18E, AV-8B+, F-14A, A-7E, P-3C, A-6E, and report it.
   - Centre stations in the middle. Bomb bay = one wide square at the fuselage centre with store short + count and a fill strip (one pip per bay position);
     Sonobuoys = a small square under it ("used/pool"). Both open the pop-up (B), marked ⧉.
   - If the mains still do not fit: shrink squares to a minimum (~34 px), then let the row scroll horizontally with arrows. Never fold or reorder.
5. One-line editor under the row for the selected station: id, store dropdown (opens upward, two columns when long), version dropdown (year-gated, kg note),
   count stepper with rack label (3.1 rack-by-count rules) when more than one count is offered, station mass. Mirror + auto-clear as now.
6. Status line (auto-clear notes, "blocked by", over-weight), then the 3.3 VTOL notice line for VTOL types, then footer: fuel control (compact), weight bar
   "N / limit kg <max take-off | short take-off | vertical>", Ready, Launch.
7. Keep keyboard lock, saving, task-force points (show them compactly, e.g. in the editor line or weight-bar tooltip).

## B. Internal stores pop-up (bomb bays and sonobuoys)
1. Separate floating window "Internal stores — <aircraft>", opened from the Bay / Buoys squares; tabs only for what the aircraft has (Bomb bay n/N, Sonobuoys n/pool).
   Done / X / Esc close it. Keyboard lock while open.
2. Presets row: built from the aircraft's STOCK loadouts (the bay part / buoy part of each stock preset, named after the preset, duplicates merged) + Empty/Clear.
3. Two panes. Left "Add": category chips from the store type (Torpedo, Depth charge, Bomb, Guided, Cluster, Missile, Mine ... whatever the data supports;
   sonobuoys: Passive / Active / other by buoy role), scrolling list, each row "name · up to N | +N fit | no room | from YEAR", click adds 1 (buoys add 4).
   Right "Loaded": bay position map (cells coloured by store, tooltip = position + what it takes) or the buoy pool bar; one line per loaded type:
   version button, − n +, kg, ×. Footer: bay kg · buoys kg · take-off N / limit.
4. MIXED bay loads are allowed: each bay position is its own station. Allocate loaded units to positions with a bipartite matching (most-constrained first);
   "fits N" = how many more the matcher can place. Write the result to the real bay stations. Bay stations whose families offer counts > 1 (rotary launchers,
   stacked groups): treat as that many units at that station; report any aircraft where this is awkward.
5. Sonobuoys keep the 3.0.1 pool (sum of the stock groups, any mix), steps of 4.

## C. Generator / format
- Add what the UI needs to the sheets (station grouping: parent/slot + order; bay positions and accepted families; store categories; stock bay/buoy presets;
  buoy roles). FORMAT.md -> revision 7, tests. Strips (PNG) are no longer used by the UI: keep generating them but do not require them.
- Rebuild sheets; list which differ.

## D. Delivery
- Version 3.4.0 (no suffix). Unit tests (grouping, ordering, matcher/fits, presets from stock). ./build.sh clean. TESTPLAN 3.4 section first (A-7E, F/A-18E,
  AV-8B+ with VTOL box, F-14A, P-3C bay+buoys pop-up incl. mixed bay, CP-140 late (16 positions, 7 types), an aircraft with a rotary/multi-count bay if any).
  REPORT, changelog, PROGRESS after each step. Do NOT install.

## Addendum 1 (user decisions after 3.4.0 was installed by the coordinator, 2026-12-04) -> 3.4.1
1. Pop-up tab label by content: real bays "Bomb bay"; multi-station dispenser / rack groups like the Tornado IDS MW-1 = "Bomb rack"
   (MW-1 is a bomb rack for bomblets, like TER / MER).
2. Rocket pods: the French Helicopter Package Gazelle (fr_sa_342_gazelle) models its SNEB pods as single-rocket stations (fr_sneb =
   AerialRocket, 11 kg; 5 SNEB-only tubes clustered per side, W1S10-W1S22; the pod is a model part, e.g. FFAR_rail, shown by the stock
   CAS preset). Pods, not individual rockets: stations whose only store is an aerial rocket and that cluster at one spot form ONE
   "rocket pod" choice ("SNEB pod ×5") that fills all its tubes at once and shows / hides the pod part as the stock preset does; no
   per-rocket counting. Shown as a side slot under the nearest pylon. The Gazelle is laid out in the NORMAL row like other attack
   helicopters (L3 L1 · R1 gun pod · R2 R3 + pods), not in the pop-up. Apply the rule to any other aircraft with such tube clusters
   and list them.
3. Presets: the aircraft already has a nation: show only stock presets for the aircraft's own nation (nation-less + matching); drop
   other-nation ones and the "(Nation)" suffix.
4. Bay singles: allow single loads where the data only defines groups (S-3A Mk 46 pairs, Nimrod Mk 46 threes, F-35C GBU-53 fours ...)
   by building smaller versions of the group in memory (like the 3.1 in-memory TER), using the group's own positions; + and − step by
   one; the matcher / fits account for it.
Version 3.4.1, tests / TESTPLAN / REPORT / changelog / _info.ini, build dist, do NOT install (3.4.0 is installed by the coordinator).

## Addendum 2 (user, 2026-12-04 02:22 EST) — stacked (multi-level) bomb bays -> 3.4.2
- Problem seen in game: P-3C bay is 4 columns x 2 levels (same x and z, lower y -0.97, upper y -0.60: Bay1/2, 3/4, 5/6, 7/8). A mixed load put Mk 82s on
  one level that clip through Mk 46s on the other level.
- Rule: bay positions with the same lateral x and fore/aft z but different height form a STACK COLUMN. A column holds ONE store type; it fills in pairs
  (all levels of the column together) wherever every level accepts that store. A store that only one level of a column accepts may go on that level alone,
  the other level(s) stay empty (CP-140: Mk 83 upper only, GBU-16 lower only). Never two different stores in one column. Applies to every multi-level bay.
- Counts in the pop-up step by the column depth (P-3C: 2, 4, 6, 8). "fits N" and presets respect it. Stock presets that already break the rule: report them.
- The 3.4.1 in-memory bay singles stay only where a group's own positions are NOT stacked vertically; where they are, the group loads whole.
- Generator: mark stack columns in the sheet layout (revision 9), tests. Plugin 3.4.2, tests, TESTPLAN, changelog. Do NOT install.
