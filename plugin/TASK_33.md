# TASK 3.3 — "VTOL launch" box: vertical launch from helicopter spots + vertical weight limit

User request 2026-12-03: a check box next to Mirror, "VTOL launch", which forces a vertical launch AND enforces the vertical take-off limit. Reason: vertical launches use the helicopter launch points, so 2-3 VTOL aircraft get airborne at once instead of one by one from the single rolling spot.
User decision: the box AUTO-TICKS while the take-off weight is within the vertical limit; the player can untick/tick it (then it stays as set; an "auto" button returns it to auto). Mock-up: canvas https://claude.ai/artifact/XBpoe9E6SD7EurVDx8tpPe#artboard-AV8Mini

## Game facts (build 261130b, decompile $HOME/spdec_261130)
- FlightDeck.LaunchesRolling(vehicle, loadoutName): true if ANY launch point with AllowedType containing Plane (IsRollingLaunch) accepts the VTOL type and CheckSupport(loadout) passes. LaunchesVertical only when no rolling point accepts. Weight is never checked. So on Tarawa/Invincible/Kiev/carriers every VTOL rolls, one at a time.
- Base Tarawa (usn_lha_tarawa): LaunchPoint1-6 AllowedType=Helicopter only; LaunchPoint7 Plane,VTOL (rolling). So no vertical spot exists there today.
- LaunchPoint: _allowedTypes, _allowedVTOLLoadouts (VTOL_AllowedLoadouts), _vtolRotation (VTOL_Rotation, defaults to the point's rotation), _hasSkijump. Elevators read VTOL_AllowedLoadouts too.
- VTOLTakeOff multiplies the fuel by aircraft.Ap._vtolRangeMultiplier on a vertical take-off (the game's own fuel penalty).
- For reference only (do NOT copy code or files; disabled in the user's load order): workshop 3606134711 "Custom Loadout Editor" solved this with a per-loadout VTOL box, a Tarawa ini patch adding VTOL to LaunchPoint1-6 (VTOL_Rotation=-30), a CheckSupport patch so the rolling point refuses VTOL-flagged loadouts, and its own max VTOL weight + fuel cost. Re-implement our own way.

## Behaviour
1. Box shown only for aircraft whose game type is VTOL (VehicleType.VTOL; MV-22B is Helicopter, no box). Next to Mirror; label "VTOL launch", suffix "(auto)" while in auto; small "auto" button when overridden. Saved with the custom loadout (mode auto/on/off) and restored.
2. Ticked (auto-fit or manual): weight limit = vertical_takeoff_weight_kg; readout "Vertical take-off limit …". Unticked: short take-off limit (3.2 rule for the deck still applies when unticked). No vertical figure (GR.1/3, AV-8A, P.1154, F-35B): auto never ticks; manual tick allowed, no vertical block, note "no vertical take-off limit known".
3. Launch: our CheckSupport prefix (3.2) gains: for an ALM3_ loadout with VTOL launch ON -> rolling points (IsRollingLaunch) refuse it; non-rolling points that allow VTOL accept it regardless of VTOL_AllowedLoadouts. OFF -> as 3.2. Resolve auto at Ready/Launch time from the current weight and remember it per loadout name.
4. Deck support, in memory only (no ini files): on PLAYER flight decks that already allow VTOL at some launch point, also allow VTOL on their Helicopter-only launch points (add VehicleType.VTOL to _allowedTypes). Stock loadouts are unaffected because a rolling point still exists. Check taxi paths / BlocksLaunchPoints / size checks still work; check whether VTOL_Rotation needs a value for island clearance (report what you find; default = point rotation).
5. Ready/Launch blocker: VTOL launch ON but no point on the deck takes it vertically -> block with a note. Over the vertical limit while ON (high/medium confidence) -> block "Over the vertical take-off limit by N kg: reduce fuel or stores, or untick VTOL launch."
6. Show the game's VTOL fuel penalty when ticked if the aircraft has a _vtolRangeMultiplier != 1 (find its ini key via ReadVtolRangeMultiplier), e.g. "vertical take-off uses fuel: ×0.85 on launch".
7. Version 3.3.0 (no suffix). Unit tests. Build dist/AircraftLoadoutManager.dll. Do NOT install. TESTPLAN.md 3.3 section first: Tarawa with 3 light AV-8B+ (auto ticked) launching together from helicopter spots; a heavy one auto-unticked rolling from LP7; manual tick over the limit blocked; AI/stock Harriers still roll; Yak-38 on Kiev; Garibaldi; GR.3 manual tick without a limit. changelog, REPORT.md, PROGRESS.md.

## Addendum (user decision 2026-12-03, via coordinator): VTOL capability notice
Keep the full TASK_33 version AND add a notice. For VTOL-type aircraft, ALWAYS show a short notice (whatever the box state) saying
whether the current loadout can take off vertically, e.g. "VTOL capable: 614 kg under the vertical take-off limit" or "Too heavy for a
vertical take-off by 614 kg"; for types with no vertical figure: "Vertical take-off limit not known". Put it where the weight
readout / notes are (a tooltip on the weight bar is not enough; a visible line or suffix). Add it to the 3.3 TESTPLAN steps and unit
tests. Everything else in TASK_33 stays as written.

## Addendum 2 (user decisions 2026-12-03 on the 3.3.0 report, via coordinator; version stays 3.3.0)
1/3. VTOL launch is a PREFERENCE, never a blocker ("hidden override so the airframe can launch regardless if VTOL launch is selected";
   loadouts are saved and reused on other decks). The box state belongs to the saved loadout (not per deck); auto ticks by weight
   (take-off weight <= vertical limit). At launch: ticked AND the deck has a vertical spot for it AND within the vertical limit ->
   vertical; otherwise silently fall back to the game's normal launch (rolling) with the short take-off limit in force. Remove the two
   VTOL blockers ("no vertical spot", "over the vertical limit, or untick"); only the existing "no launch point takes this aircraft at
   all" blocker remains. The notice line says what will happen, e.g. "VTOL capable: N kg under the vertical limit — launches from a
   helicopter spot", "Too heavy for a vertical take-off by N kg — will roll", "No vertical spot on this deck — will roll". Hand-ticked
   types without a vertical figure: launch vertically with the short take-off limit held (as built).
2. All VTOL decks, carriers included: keep as built.
4. On the helicopter spots the plugin opens in memory, set the VTOL lift-off heading (_vtolRotation) to -60 (Kiev's convention, port).
   Do not change spots that already allowed VTOL in the data.
5. Weight counted before the game's VTOL fuel cut: keep.
Still do not install.
