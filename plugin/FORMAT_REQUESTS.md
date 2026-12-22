# Format requests from the plugin (for the main session; the generator agent has finished)

The plugin reads FORMAT v2 revision 3 as documented. Nothing blocks it. Wishes, each with what the plugin does meanwhile:

1. `buoys.types[].name` - a display name is not needed (the plugin takes it from the game's `ammunition_names`), but `types[]` has no `until`. A buoy that a `DateBased_` table replaces later stays offered after its replacement year. Meanwhile: offered from `from` (or `store_year` when `from` is 0) with no end.
2. `buoys.stations[]`: only the stock buoy stations are listed. The plugin also uses free stations of the same weapon system as carriers for extra buoy types and reads their `Station<j>` / `Station<j>Rotation` from the live ini. A list `buoys.spare_stations[] {system, station, position, rotation, parent}` would let the generator vet them (same `Station<j>Parent` as the buoy stations, not a station a stock loadout hangs a visible rack on). Meanwhile: every station of those systems that the current picks leave empty; switch `BorrowStationsForBuoys`.
3. `presets[].extras` for nation variants: the plugin assumes a nation variant's `extras` / `hide` / `other_systems` are complete for that variant (not a difference to the general loadout). Please confirm in FORMAT.md.
4. `parts[].exact = false` rules: the plugin follows the base loadout's `hide` list for such a part. A per-part `show_with_options` (option ids instead of station ids) would make more rules exact (a pylon that only some stores need).
5. `max_takeoff_weight_kg` together with `mass.empty_given = false`: no take-off weight can be computed (the game falls back to 8669 kg), so nothing is blocked and the bar shows stores only. A note kind for such sheets would help to find them.
6. A sheet-level `stations_revision` or hash of the aircraft file's station lines: a saved custom loadout whose aircraft file changed its stations loads the wrong stations silently. Meanwhile: unknown station or option ids are dropped when a saved loadout is opened.
7. (plugin 3.0.1) Part rules are trusted only from `revision` >= 4 (`Plan.PartRulesRevision`); below that the base loadout's `hide` list is used minus parts under loaded stations. Please bump FORMAT_REVISION to 4 when every optional sub-model has its complete rule, and document `mode` / `default` / `shown_when` / `hidden_when` in FORMAT.md section 5. The plugin reads exactly what `alm2/parts.py part_visible` evaluates; option `"any"` or `"*"` is accepted as "any option". Cross-check: `ALM2_STATIONS=<build/stations> ./build.sh test` prints how many stock presets the rules reproduce (2446 / 3001 on the revision-3 build of 17:12).
   -> Answered by FORMAT 2 revision 4 (2026-12-02): adopted in plugin 3.0.1 (evaluation order shown_when first, as FORMAT.md section 5).

## Plugin 3.7.1 (UI notes 2026-12-06) - requests for the generator
8. `origin` (sheet top level, string, optional): the airframe's country of origin as the game names nations in
   `ui/Default/Settings_UI_General.ini [NationFlags]` ("US", "Soviet", "UK", "France", "China", "Sweden" ...; a joint design
   "UK/France": the plugin shows the first). The aircraft selector shows that nation's flag (the game's own `ui/bottom/flag_*`). Neither the
   game's aircraft files (only the squadron's `Nation=`, the operator) nor the sheets name a country of origin; meanwhile the plugin shows
   the operator's flag (tooltip "Operator: ...").
9. Clearance-dated alias families that repeat the undated family's counts on the same station (FORMAT 3c "counts above stock" alias):
   42 station pairs in the installed build, 38 with identical offered counts, 4 with fewer (AV-8B+ L1/R1 mk-83~1993 1-2 vs mk-83 1-3).
   usmc_av-8b+ / mm_av-8b_plus (mk-82~1993, gbu-12~2001; the undated mk-82 / gbu-12 / mk-83 there have no stock option either: the same chart
   rows were published twice, undated and dated - notes "clearance (counts above stock); store from 0"), wp_su-24m / wp_su-24km
   fab-250~1983 (6 stations each), wp_yak-38 fab-100~1977, kaloija_yak-38m1 fab-100~1985, fr_m2kd_rmv gbu-12~1993, spa_mirage_iii
   br-250~1970, arg_a-4q_new mk-83~1972, wp_su-33 / yns_su-33 fab-500~2016. Wish: publish an alias only with the counts the undated family
   lacks (none left: no alias). List: ~/alm_ui/notes/doubled_entries.txt (UI agent). Since 3.7.1 the plugin merges such entries in its display.
10. Merged squares (usn_f-14a, iriaf_f-14a, usn_f-14b L2/3 and R2/3): the glove station's chart alias aim-7~1974 / ~1982 beside L3's stock
    aim-7 - valid data, shown once since 3.7.1. And 64 versions that two different families list on one station (aa-2 / aa-2-2 16,
    agm-154 / agm-158 8, gbu-10 / gbu-24 8, gbu-12 / mk-82 8, aim-120 / aim-7 8, mk-54 / haawc 5, ...; e.g. raaf_fa-18f agm-158 lists
    raaf_agm-154c, rn_lynx_has2 a-244 lists usn_mk44_air): families built from date-based stock options mix weapons. Merged in the display.
11. Stock exemptions are one-sided: usn_fa-18d W1S15 BRU-55 x W1S7 AIM-7M is enforced, its mirror W1S8 x W1S16 is exempt (stock CAS keeps
    R1's Sparrow). Plugin 3.7.1 with Mirror on clears / blocks both sides; with Mirror off it follows the sheet. Whether the exemption
    should also apply to the mirror pair is a data decision.
