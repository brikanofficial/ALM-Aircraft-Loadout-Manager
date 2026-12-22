# TASK_355 - pre-emptive blocking (cross-out, double-click / Replace to replace) and fuel buttons

Plugin UI only (Core/Editor.cs, Core/Picking.cs, Core/CloseUp.cs, Game/LoadoutView.cs, Game/InternalStoresWindow.cs,
TakeoffLimit / VtolLaunch as needed, tests). Do NOT touch Game/PalletSplit.cs, Core/PartSplit.cs or the generator
(TASK_356 works there at the same time). Plugin 3.4.12 is installed. TASK_352 work parked in
_mod_dev/ALM2/_wip_352_stopped: do not use it. Build/test only into $HOME/alm355/...; never ~/alm2build or
plugin/dist; do not install. rm not permitted. Read PROGRESS.md, REPORT_351.md (hover preview, Editor.SideClears),
REPORT_354.md (bay window clears) and TASK_343 / TASK_344 (close-up, status bar, hover tag).

User (2026-12-05 13:54): "What about making it so the cross hatch highlight is preemptive instead of reactive via the
mouse hover. Example. Starting with a empty pylon with multiple station points or a nearby station, If i select
weapon A, weapon C, and E are crossed out on a nearby point that would be blocked and normally replace weapon A as
per the blocking rules. IE: trying to move away from the replace mechanic, perhaps make double click to replace
blocking weapon from a different station, or a check mark that allows for replacing."
"Fuel, replace the - and + buttons with a V̳ button function, sets fuel amount to a level that allows for VTOL launch.
>͢ button function, sets fuel to maximum amount within MTOW weight limit. Give standard status warning if fuel level
goes below 80%, yellow status warning if fuel level below 60%. red status warning if fuel level below 40%."

## A. Pre-emptive cross-out
1. Everywhere a pick control is shown (store page version buttons, option tiles on old sheets, rocket pod list,
   internal stores window "+" / store choices), a choice whose pick would clear any loaded station (Editor.SideClears
   non-empty, mirror pick included when Mirror is ticked) is drawn CROSSED OUT up front: red crosshatch over the
   button, label still readable. Its hover tag / status line names the blockers: "Blocked by Left 3 (AIM-9M) -
   double-click to replace". A type button whose every store is crossed out is crossed out too (still opens).
2. Single click on a crossed-out choice no longer replaces: it does nothing but say why in the status line.
   Double-click replaces (clears the blockers through the normal pick path, then loads).
3. A "Replace" check box beside Mirror: ticked, a single click replaces as before. Default unticked, remembered for
   the session.
4. Keep the TASK_351 hover hatch on loaded squares, now shown while hovering a crossed-out choice (what a
   double-click would clear). Empty squares that every store would clash with stay grey-hatched (unchanged).
5. Refresh the cross-outs whenever the loadout changes (pick, clear, mirror, preset, rebuild). Tests for SideClears-
   based blocked state, double-click path, Replace toggle, bay window.

## B. Fuel
1. Replace the fuel - / + buttons with two buttons:
   - "V" with a double underline (the user's V̳): sets fuel to the highest level whose take-off weight fits the
     vertical take-off limit for this deck (existing TakeoffLimit / VtolLaunch logic). Shown only for VTOL-capable
     aircraft; disabled with a tooltip where the deck has no vertical spot. If even 0 % fuel is too heavy, leave the
     fuel as it is and say so in the status line.
   - ">" with a double arrow under it (the user's >͢): sets fuel to the most the max take-off weight in force allows
     (up to 100 %). If the stores alone exceed it, set 0 % and give the red warning.
   Draw the marks with Noesis shapes / text decorations rather than relying on combining characters (the game font may
   not render U+0333 / U+0362). Keep the fuel % readout.
2. Status warnings for fuel: below 80 % a standard (normal colour) note, below 60 % yellow, below 40 % red, each
   saying the fuel % (e.g. "Fuel 55 % - reduced range").
3. Tests for both buttons (VTOL aircraft on a vertical deck, rolling deck, non-VTOL, over-weight) and the warnings.

## Output
REPORT_355.md: what changed, screens / states described, tests, what to check in game.
