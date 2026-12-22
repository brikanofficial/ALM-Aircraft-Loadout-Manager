# TASK_354 - bay clash checks (all bays, J-35 first), missing stores from base game / Euromod Main Pack, S-61T hold

User (2026-12-05 11:17): "Go for J-35 bay fix. Bomb bay clash checks probably should happen regardless." / "The
weapons missing from the Hellenic navy should be using base game weapons, or the euromod main pack, which is the
weapon and sensor repository for most other mods that need weapons not in the base game yet." / mirror additions:
keep J-35 and Z-9F, S-61T on hold.

Start state: plugin 3.4.11 + 456 sheets installed (REPORT_353.md). TASK_352 (racks) is STOPPED by the user; its work
is parked in _mod_dev/ALM2/_wip_352_stopped - do not use or touch it. Build/test only into $HOME/alm354/...; never
~/alm2build or plugin/dist; do not install. rm not permitted (move to _mod_dev/ALM2/_to_delete/). <= 180 s per
device_bash call; full generator build in chunks. Never copy other mods' code or assets. Read FORMAT.md,
PROGRESS.md, REPORT_350/351/353.md and the bay sections of the code (generator bay layout / columns; plugin
InternalStoresWindow.cs, BayMatch.cs, Editor bay picks, Editor.SideClears).

## A. Clash checks inside internal bays (every aircraft with a bay)
Today bay stations are never blocked. The lead's check on plan_j-35 (exact triangle contacts, alm2/geo.py
tri_contacts) found 32 store pairs at DIFFERENT bay positions that pass through each other, e.g. right half:
PL-15 at B10 vs LS-6 250 at B3, LS-6 250 at B4 vs any store at B8; the left half the same with the mirror-completed
B1 / B2. The mod's intent: each bay half carries either missiles or bombs.
1. Generator: run the exact contact check between the stores of every pair of bay positions (and bay stores vs bay
   parts / racks shown by another position), write enforced conflicts like the wing ones; unenforced with
   "a stock loadout carries both" when a stock preset carries the pair; stacked-bay column rules stay.
2. Plugin: the internal stores window and the Bay squares respect these blocks: automatic allocation never puts a
   store where it clashes with a loaded one, a pick that needs a clashing position clears it as on the wings (or
   is refused when nothing can be cleared by the rules), the TASK_351 hover hatch / "clears ..." line works in the
   bay window too (Editor.SideClears must now see bay clears), mirror unchanged.
3. Report per aircraft: bay positions, new blocks, stock presets still reproduced exactly (J-35 Strike /
   StrikeLongRange / StrikePrecision / SEAD, P-3C, CP-140, S-3, A-6, Tu-142, Il-38 ...).

## B. Missing stores -> base game, then Euromod Main Pack
Some mods name store files they do not ship. Example: Euromod-Hellenic Navy (Workshop 3410241885) gre_ab212.ini and
gre_hu_16b.ini load `gre_mk_54` (Station1/2 of their ASW loadouts) but the mod has no gre_mk_54.ini. The base game
has no Mk 54 torpedo (its usn_mk54_dc is a Mk 54 DEPTH CHARGE - must not match); Euromod - Main Pack (Workshop
3629144864, the weapon / sensor repository other mods use) has usn_mk54_air (plus mod 1 / mod 2 versions).
1. Generator: when a store a mod names is not found in that mod, the base game or any loaded layer by exact name,
   look it up in the base game first, then in Euromod - Main Pack, by designation AND weapon type (torpedo vs depth
   charge, AAM vs ASM ...), air-launched form for aircraft (`_air`). Use it for the options and for ALM's copy of the
   stock presets (`substituted_from`: the missing name, `substitute_layer`). Never guess across types.
2. Plugin: options whose store is not present in the running game are not offered (if that is not already so).
3. List every missing store reference across all 456 sheets and how it was resolved (or not).

## C. S-61T mirror addition on hold
Remove the mirror-completed right stub-wing torpedo (station 1.2) from ara_s-61t via an overrides.json exclusion with
the reason "user: on hold, revisit after this batch". J-35 and Z-9F mirror additions stay.

## Output
Sheets in build/stations (manifest), FORMAT.md / PROGRESS.md updated, generator + plugin tests passing (plugin tests
also with ALM2_STATIONS = new sheets), REPORT_354.md with the lists above and what to check in game.
