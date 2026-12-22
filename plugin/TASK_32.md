# TASK 3.2 — deck-dependent take-off weight limit for VTOL-capable aircraft

User decision 2026-12-03: VTOL-capable airframes get TWO limits (vertical, short/rolling); which one blocks "depends on the deck".

## Data (done)
- research/limits.csv `mtow_kg` = short/rolling (or conventional) max take-off weight, as before.
- research/vto_limits.csv (NEW): aircraft_file, vto_kg, source_url, confidence, note. Blank vto_kg = no vertical figure (Harrier GR.1/3, AV-8A/C/S, P.1154, F-35B STOVL); then the short take-off limit applies everywhere.

## Generator (alm2)
1. Read research/vto_limits.csv next to load_limits(); add sheet fields `vertical_takeoff_weight_kg` (0 when none), `vertical_takeoff_weight_source`, `vertical_takeoff_weight_confidence`. FORMAT.md -> revision 6 (document the fields and the rule below). Tests.
2. Rebuild all sheets (python3 -m alm2 build). Only VTOL sheets plus usmc/jgsdf MV-22B, Yak-38, Yak-38M1, P.1154 (changed mtow) should differ from the installed copies; report the list.

## Plugin
Game API (build 0.9.3-261130b, decompile: device $HOME/spdec_261130):
- FlightDeck.LaunchesRolling(VehicleTypeOnBoard vehicle, string vtolLoadout) / FlightDeck.LaunchesVertical(vehicle, vtolLoadout).
- Launch points: _allowedTypes, _hasSkijump, _allowedVTOLLoadouts (CheckSupport refuses a VTOL launch when the list is non-empty and does not contain the loadout NAME).
- VehicleType.VTOL; VTOLTakeOff / STOLTakeOff / PlaneTakeOff.
Rule: limit = vertical_takeoff_weight_kg when it is > 0 AND the host deck launches this aircraft vertically (LaunchesVertical true and LaunchesRolling false for the loadout being edited); otherwise max_takeoff_weight_kg. Same confidence rule as now (high/medium block, low warns).
- Weight readout names the limit in force: "Vertical take-off limit 9,415 kg" or "Short take-off limit 14,061 kg" (plain "Max take-off" for non-VTOL types). If the deck can't be resolved, use the short take-off limit and say so in the log.
- Apply the same choice where launch is blocked.
- INVESTIGATE AND REPORT ONLY (no fix without approval): does our Custom loadout name pass `_allowedVTOLLoadouts`? If decks restrict vertical launches by loadout name, a Custom loadout could be forced to roll or be unlaunchable. Find which base-game decks/ships set allowed VTOL loadouts, what happens to a Custom loadout there, and propose a fix.
- Version 3.2.0 (no -test suffix; Keel parses System.Version). Build dist/AircraftLoadoutManager.dll. Do NOT install. Unit tests for the rule. TESTPLAN.md: add a 3.2 section first (in-game steps: Harrier/AV-8B from LHA vs from a small deck; MV-22B; Yak-38 on Kiev; F-35B falls back to short limit).
- Keep PROGRESS.md updated after each step so another agent can resume.
