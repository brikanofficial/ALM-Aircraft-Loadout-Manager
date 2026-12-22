# REPORT_355 - pre-emptive cross-out (double-click / Replace to replace) and fuel buttons

State: done. Built and tested only in the device home (`~/alm355/bin`, `~/alm355/obj`, `~/alm355/tbin`, `~/alm355/sbin`). Nothing
installed. `plugin/dist` not touched (still sha256 942266b1...). No version bump (the lead integrates). PalletSplit.cs,
PartSplit.cs, the TASK_356 files (MeshDecode.cs, GpuReadback.cs, GpuDecodeTests.cs) and the generator were not touched. The
TASK_352 work in `_wip_352_stopped` was not used.

- DLL: `~/alm355/bin/AircraftLoadoutManager.dll`, sha256 `2718548dc635b8343b3fa95b5194641224b5146445bd114c8bb26bb988e1262c`,
  0 warnings. It also contains TASK_356's files as they were at 19:19 UTC (their work in progress).
- Mock-up of the cross-out and the fuel marks, drawn from the same geometry: `_mod_dev/ALM2/_mock_icons/task355_crossout_fuel.png`.

## Files

| File | Change |
|---|---|
| `src/Core/Editor.cs` | `PickBlockers`, `BlockerNames`; `SideClears` keeps its public form (private overload also returns the result); fuel: `MinFuelPct`, `TakeoffKgAt`, `LimitAt`, `VtolFuelReason`, `FuelForVtol`, `FuelToMax`, `LevelOf`, `FuelWarningText`, `FuelWarning`; types `FuelLevel`, `FuelChange`; `WeighWith` takes an optional fuel % |
| `src/Core/CloseUp.cs` | `PickClicks`: the click gate (double-click by control key), the Replace flag, the "Blocked by ..." text |
| `src/Game/LoadoutView.cs` | Replace box, cross-outs on every pick control, single / double-click handling, fuel buttons, fuel readout colour, fuel status warnings |
| `src/Game/InternalStoresWindow.cs` | cross-outs on the Add list "+" rows and on the "+" of loaded lines, the same click rules, footer texts |
| `tests/BlockingFuelTests.cs` | new: 10 blocking tests, 6 fuel tests |

## A. Pre-emptive cross-out

**How the blocked state is computed (Core).**
- `Editor.PickBlockers(click)` makes a dry run of the control's own click on a copy of the editor. This is `SideClears`, the
  TASK_351 preview. The result is the loaded stations the click would clear as a side effect, without the other stations of a merged
  square the pick aims at.
- So it covers everything the click itself does:
  - enforced conflicts and count-entry clears;
  - the mirror pick's own clears, only while Mirror is ticked;
  - the internal stores window's `BayAdd` clears.
- Not empty = the control is crossed out.
- **Merged squares (F-14 "L2/3") are a decision of mine.** A Sparrow on L3 over a Phoenix on L2 replaces the square's own store, as
  on any single square. So it is NOT crossed out. The hover hatch still shows the Phoenix it removes.
- `BlockerNames` gives the names for the status line:
  - "Left 3 (AIM-9M)": the station name and the game's short store name;
  - bay positions by their short name, e.g. "B3 (LS-6 250)";
  - a rocket pod once, e.g. "rocket pod LP (...)".

**Where it is shown.**
- Pick controls drawn crossed out:
  - store page version buttons;
  - option tiles of old sheets;
  - the rocket pod choice list;
  - internal stores window: the Add list rows and the "+" of a loaded line.
- **The look:** a red crosshatch behind the content (1 px lines 6 px apart, alpha 150) and a red edge. Each text sits on a small
  plate of the tile colour, so the label stays readable. A first mock-up with the lines over bare text was hard to read.
- **Type buttons:** a type whose every available store is crossed out is crossed out too, and still opens. Its tag reads
  "... — every store is blocked by Left 3 (AIM-9M)".
- **Hover:**
  - the tag reads "Blocked by Left 3 (AIM-9M) — double-click to replace";
  - the status line reads "<name · kg> — blocked by Left 3 (AIM-9M) — double-click to replace · right-click: reference sheet",
    in the warning colour.
- **Hatch:** the TASK_351 hatch on the loaded squares is shown while hovering a crossed-out choice (what a double-click would clear).
  Grey-hatched empty squares are unchanged.
- **Bay window wording:** the Add list note says "blocked" ("clears" while Replace is ticked). The footer on hover reads
  "+1 PL-15 — blocked by B3 (LS-6 250), B10 (LS-6 250) — double-click to replace".
- **When the cross-outs refresh:** they are computed whenever the close-up is rebuilt. Its key now holds the picks, Mirror, year,
  nation and the Replace box, and presets reset it. The bay window's state key also holds the Replace box.
- **Cost:** the slowest close-up on 2,814 stations of all sheets takes 4 to 10 ms on .NET (test `Generated_close_up_cross_outs_stay_cheap`).

**Clicks (`PickClicks`, one instance for the session).**
- Not crossed out: a single click picks as before.
- Crossed out, single click:
  - nothing changes;
  - the status line (the footer in the bay window) says "Blocked by ... — double-click to replace (or tick Replace).";
  - the hatch stays visible.
- Crossed out, double-click: a second click on the same control within 0.5 s runs the normal click, which clears the blockers through
  the pick path, then loads.
  - Controls are rebuilt between clicks, so a control is known by a key (`store|station|family|version`, `opt|...`, `list|...`,
    `bayadd|family|version`), not by its object.
  - A third click starts a new double-click.
- **"Replace" box** beside Mirror:
  - default unticked;
  - remembered for the session: it is static, shared by every deck's tab and the bay window, and not saved to disk;
  - ticked, a single click on a crossed-out choice replaces as before. The cross-outs stay drawn and the texts say "click to replace".

## B. Fuel

**The buttons.** The fuel − / + are replaced by two buttons. Both marks are drawn as `Noesis.Path` shapes, not combining characters.

- **"V" with a double underline:** the highest whole fuel % (5 to 100) whose take-off weight fits the sheet's vertical take-off limit.
  - Shown only for VTOL types, the same rule as the VTOL launch box.
  - Dimmed, with the reason in its tooltip (a click repeats the reason in the status line), when:
    - no vertical take-off limit is known;
    - there is no empty mass;
    - the deck has no vertical spot and does not launch the aircraft vertically.
  - I dimmed it instead of disabling it because Noesis may not show tooltips on disabled controls.
  - If even 5 % is too heavy, the fuel stays as it is and a red message gives the excess.
  - A VTOL launch box the player had unticked goes back to auto, so the launch really is vertical. The message says so.
- **">" with an arrow under it:** the most fuel (up to 100 %) the take-off limit in force allows at that weight (`LimitAt`):
  - max take-off weight for other aircraft;
  - for VTOL types the short take-off limit, because a load too heavy for a vertical take-off rolls with the box in auto;
  - the vertical limit on a deck that launches vertically.
  - If the stores alone exceed it: minimum fuel and a red message, e.g. "The stores alone exceed the max take-off weight (11,500 kg):
    fuel set to the minimum 5 %, still 275 kg over, remove stores."
- **Deviation from the spec:** "0 %" is 5 %, the existing floor. Saved loadouts are read back at 5..100 % and the old stepper never
  went lower, so 0 % would not survive a save / load and would launch an aircraft without fuel.
- **Readout:** the fuel % readout is kept. The mouse wheel over it still steps 5 %, kept so that fuel can still be set by hand; drop
  it if unwanted.

**Warnings (status line).**

| Fuel | Status line | Colour |
|---|---|---|
| below 80 % | "Fuel 75 % — reduced range" | normal colour |
| below 60 % | "Fuel 55 % — reduced range" | yellow |
| below 40 % | "Fuel 35 % — low fuel, short range" | red |

- The readout itself takes the same colour all the time.
- In the status line the warning comes after Ready blockers, the last message and a blocked selected station, and before the notes.
  The first note is appended.
- A fuel button's own message shows in its colour. A red one also shows ahead of the blockers, because it names the excess itself.

## Tests (`tests/BlockingFuelTests.cs`, 16 new)

- **Blocking:**
  - conflict blocker and names;
  - mirror only while ticked;
  - a merged square's own store is replaced, not blocked;
  - single click explains / double-click replaces;
  - the click gate (keys, 0.5 s, third click, reset);
  - Replace ticked;
  - bay "+" on a synthetic 3-position bay: crossed out, blocked by B2, single click nothing, double-click clears B2 and loads B1;
  - generated sheets: the blockers equal what the click actually clears outside its own squares;
  - generated F-14B: a Sparrow over a Phoenix on L2/3 is not blocked;
  - generated: cross-out cost.
- **Fuel:**
  - V on a deck with a vertical spot, with an unticked box going back to auto, on a vertical deck, with stores;
  - V inactive: rolling deck, no vertical figure, non-VTOL;
  - V too heavy even at 5 %;
  - ">" for non-VTOL, VTOL on a rolling deck, short limit, vertical deck;
  - ">" with the stores alone over the limit (5 %, red);
  - warning levels and texts.

**Results: 222 / 222 pass** (206 existing + 16 new) with no sheets, with the installed sheets (457) and with `ALM2/build/stations`.
- Generated runs:
  - 7,137 store-page picks, 623 crossed out, 0 mismatches;
  - TASK_351's check: 14,274 picks, 0 mismatches.
- **Caveat:** these runs used a snapshot of the plugin folder (`~/alm355/snap`) without TASK_356's in-progress
  `tests/GpuDecodeTests.cs`. That file does not compile right now (`Json.A` called without its key argument), so `./build.sh test`
  in the shared folder fails until TASK_356 fixes it. The source files I changed are identical in the snapshot and in the folder.

## To check in game

1. **F/A-18E (or any jet with a blocking pair):** load an AIM-120 on Left 4, open the Left 2 close-up.
   - The stores that would clear Left 4 are crossed out, labels readable.
   - Hover one: the tag reads "Blocked by Left 4 (AIM-120C) — double-click to replace" and the Left 4 square shows the red hatch.
   - Single click: nothing changes and the status line says why.
   - Double-click: Left 4 is emptied and the store loads.
2. **Mirror:** with Mirror ticked, stores whose mirrored copy blocks something on the other wing are crossed out. Untick Mirror: the
   cross-outs update at once.
3. **Replace:** tick it and a single click replaces. The box state carries to another deck's tab and to the bay window, and resets
   only when the game restarts.
4. **Type page:** a type whose every store is blocked is crossed out and still opens.
5. **F-14:** with a Phoenix on L2, a Sparrow on L2/3 is not crossed out. With Mirror on, a store whose mirrored copy blocks a station
   outside the R2/3 square is crossed out.
6. **Gazelle rocket pod list:** crossed-out choices keep the list open on a single click and load on a double-click.
7. **J-35 internal stores, Strike preset:**
   - "PL-15" in the Add list is crossed out and noted "blocked";
   - hover: B3 / B10 are hatched and the footer names them;
   - single click: footer message only;
   - double-click: PL-15 on B7, both LS-6 cleared.
8. **Fuel, AV-8B / Harrier (VTOL) on an LHA:**
   - "V" sets the fuel to the vertical limit and VTOL launch ticks;
   - ">" fills to the short take-off limit;
   - on a deck without a helicopter spot "V" is dimmed with the reason in its tooltip.
   - Non-VTOL jet: "V" is hidden and ">" fills to the max take-off weight.
   - Heavy stores: ">" sets 5 % with a red message.
9. **Warnings:** at 75 %, 55 % and 35 % fuel the status line and readout are normal, yellow and red.
10. **Look:**
    - the V-double-underline and >-arrow marks are legible on the 22 px buttons;
    - the cross-out reads at 980 x 660 and at 540 x 340;
    - check the header at 540 px with a VTOL type: VTOL launch, auto, Mirror, Replace and Save share the right side, and the combos
      shrink.

## Notes for the lead
- TESTPLAN.md / PROGRESS.md were not edited (other agents work in this folder). The checklist above can go into TESTPLAN.
- The TASK_351 merged-square hover preview is unchanged. It still shows what a click clears inside the square.
