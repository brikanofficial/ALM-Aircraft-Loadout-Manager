# ALM config row: spec v1 (in-block), FINAL for the other sheet threads

Status: Brikan approved the in-block sample layout on Dec 19 16:44 UTC ("yes to the ASW sample layout, just like that"). This spec is final (v1) for starting the other seven sheet threads, including the models rule (Sea Power and Euromod Main assets only) and the class-table dating rule. The ASW thread is rolling the row out to the rest of the ASW sheet now. The PLAB-100 question is answered (Dec 19 18:18 UTC, "Remove from the six": wp_plab-100 hidden, PLAB-100 only on Mi-4M/Be-12/Be-12N); it affects the ASW sheet only.

## For the other sheet threads (read first)
- The grid differs per sheet (11 to 80 columns, different game fields). The column letters in this spec and in step1.py/step2a.py/step2b.py/common.py are the ASW sheet's (grid A:BQ, ALM columns BR:CO). On your sheet put the 24 ALM columns right after the last grid column of your own pages, and find every grid column by its header name. Where your grid has no Power column (pods, racks, tanks, sonobuoys without a warhead), skip the Power formula and `explosive_kg`.
- Columns A to K (Store, Source, Used by ALM, Type, TargetType, Mass, AmmoPoints, AirLaunched, IOCDate, FOCDate, SecondaryTargetType) are the same on every sheet; check the order in your own header row.
- Fill each ALM row from the Real world row, else the game store (Brikan's cards). Do not research finer real-world specifications to fill it (research focus, Dec 15): `explosive_kg`, lengths and mesh note come from what the sheet already holds or one quick look; leave empty and say so in `fill_basis` otherwise.
- Set `replaces` on every `config` row whose weapon already exists as a game or mod store (hide rule), `carried_by` from the sheet's operator/carrier data (planned and tested carriers count), `alm_row` = `hold` where no aircraft carries it.
- Read FIELDS-builder.md for what each store type needs, and the Models and Dating sections below.
- Report to the coordinator when your sheet's rows are in; the builder reads the Google export by header name.

## What it is
One extra row at the bottom of each variant block's specification grid, for every weapon variant/sub-variant and equipment that ALM builds a config file from. Order inside a block, as Brikan asked (Dec 19, 11:01 UTC, "not as its own page"):

1. Real world row (his values)
2. game / mod store row(s) (values as the game or mod ships them)
3. ALM config row (light green, what ALM will build), same columns as the rows above

So the three can be compared column by column while editing. There is no separate "ALM config" tab (the pilot tab and the "ALM nations" tab were deleted; the nation map is now `nations.tsv` in this folder).

## Brikan's decisions (cards, Dec 19)
- Scope: "Every variant, full file". ALM builds a complete config file for every variant from its row, replacing game stores. This ends the no-duplicates rule for these items.
- Fill: "Real world, else game store, Power sqrt". Each cell takes the Real world value if there is one, else the game store's value. Power = 3 x sqrt(explosive kg). IOC/FOC and confidence come from the variant's heading row. `fill_basis` says where the row differs.
- Layout (11:01): in-block row, not a tab.
- Dating (11:33 UTC, his words: "planned and tested use is valid for weapon and equipment is valid for integrating into plane loadout. IOC planned weapon or equipment is the planned date for introduction. IOC for testing will be +1 year from test date."): a carrier counts as valid for `carried_by` when the weapon or equipment was used, planned or tested on it. A planned item takes the planned date of introduction as IOC; a tested-only item takes first test year + the class gap below as IOC (the 11:33 "test + 1" was replaced at 16:33 UTC; both replace the older "year of first test or public showing"). The sheet's IOC/FOC (heading row) already carries the date, so the config row just follows the heading row; `fill_basis` and `notes` say when the IOC rests on a plan or a test. When some carriers are only planned or tested, name them in `notes`, and in the operator row's Date basis.
Class-gap rule (Brikan, Dec 19 16:33 UTC, replaces the test + 1 part): a weapon with a first-test year and no IOC gets IOC = first test + class gap (air-to-air +5, air-to-surface +4, bombs +3, torpedoes +7, rockets, ASW rockets and charges, sonobuoys, pods +4, racks/rails/tanks +2 unconfirmed); FOC = IOC + 2; planned weapons keep their planned date (list: research/date-averages/tested-only-dates.tsv). Applied on the ASW sheet: Pelican (first test Dec 1942) IOC 1946/FOC 1948 and AUM-N-6 Puffin (first test 1948, first year of a range) IOC 1952/FOC 1954. Both stay `hold` (no carrier).

## Columns
Columns A to BQ are the existing grid. The ALM row uses them like this:

| Grid column | In the ALM row | Builder name |
|---|---|---|
| A Store | the new store id, `alm_` prefix | store_id |
| B Source | fixed text `ALM config` | (marker) |
| C Used by ALM | formula: `hold: no carrier`, `by version rule`, or `N aircraft` counted from carried_by | (info only) |
| D Type | game type, e.g. AirDepthCharge | game_type |
| F Mass | kg | mass_kg |
| I IOCDate / J FOCDate | formulas to the block's heading row (E and F) | ioc_year / foc_year |
| other grid columns | Real world value, else store value, pasted as values (not formulas) | same game field names (TargetType, Power, SinkRate, MaxDepth, ...) |
| X Power | formula `=3*SQRT(<explosive_kg cell>)` | Power |

Columns BR to CO (24 columns; names in the block's field-header row, group header "ALM config" in the group row) hold what the grid cannot:
`alm_row`, `display_name`, `nickname`, `type_label`, `description`, `template_store`, `version_of`, `replaces`, `carried_by`, `length_m`, `diameter_m`, `span_m`, `retired_year`, `nation_years`, `mesh`, `mesh_note`, `explosive_kg`, `filler`, `max_release_speed_kn`, `parachute`, `source`, `confidence`, `notes`, `fill_basis`.
Meaning of each is in FIELDS-builder.md (the builder's own list). `alm_row` values: `config` (build it) or `hold` (nothing built until an aircraft carries it). The earlier `use` value is gone because every variant is built. `confidence` is a formula to the heading row's H cell. `replaces` names the game or mod store this row's file takes over from (blank when the weapon has no game store, or the row is `hold`). Rule from Brikan, Dec 19 11:17 UTC (card "Show only the ALM store"): wherever ALM builds its own file for a weapon the game or a mod already has, that game or mod store is hidden from what a player builds, on every aircraft, in favour of the ALM store. This holds for every row with a `replaces` value, not per row. The game's premade (stock) loadouts still use the game store, because stock loadouts are not touched.
Other families will need other per-type game fields (builder FIELDS.md lists them per store type). Add them as further columns to the right of CO on that sheet and tell the builder; unknown columns are ignored and listed back.

## Models (Brikan, Dec 19 11:21 UTC: "we would have to make models for the missing weapons, and/or reuse Sea Power and Euromod main model assets")
Reuse is limited to two sources: the base game and Euromod - Main Pack. The `mesh` column says which case a row is, using exactly one of:
- `template`: the row uses the model of its `template_store` (that store must itself be a base-game or Euromod Main store).
- a store id (e.g. `wp_fab-250`): reuse that store's model. The id must exist in the base game or in Euromod Main. The builder checks this against its scan and reports an id found only in another mod.
- `new`: no usable model exists, so one has to be made. These rows are the list of models to make.
`mesh_note` says why. Start it with `stand-in:` when a reused model is not the real shape (wrong length, diameter or fins), so stand-ins can be listed and replaced later; for `new` rows it should give the dimensions to model (length_m, diameter_m, span_m) and what the real weapon looks like.
`length_m`, `diameter_m` and `span_m` are filled whenever mesh is `new` or a stand-in.
Pilot: no row is `new`. Stand-ins: alm_plab-250-120 (wp_fab-250, 1.5 m class, all in the base game), alm_plab-100 (wp_fab-100, as the game's own wp_plab-100 does). Mk 54 rows use `template` (usn_mk54_dc, base game); alm_bb-1 uses `template` (wp_dc_shell_helicopter, base game) but is on hold. A weapon without any usable model should be `new`, never an id from another mod.

## Builder requirements (relayed 11:12 UTC) and how the pilot meets them
1. The builder matches columns by header name, never by letter, so BR:CO may move. Every block that has an ALM row must carry the ALM column names in its own header row (the row with `Store` in column A), spelled exactly the same in every block and tab. A block whose header lacks `alm_row` is skipped and reported. Pilot: all 5 blocks have the 24 names (checked, including the MK 54 Mod 1 header at row 19).
2. Formula cells must export as values (a normal Google "Download as .xlsx" does). The builder reads with Python's standard library only, so nothing may depend on cell color or comments; the light green is for people only.
3. One store per row, no merged cells inside the grid rows (checked: the sheet has no merged cells), `store_id` unique across the whole workbook (duplicates are reported and neither row is built).
4. Per export the builder reports rows read, rows skipped and why, unknown columns, unmapped nation codes, and carried_by ids not in its scan.
Settled by Brikan, Dec 19 11:17 UTC: show only the ALM store. A config row with `replaces` set hides that game or mod store for players on every aircraft; premade loadouts keep the game store. So fill `replaces` on every config row whose weapon exists as a game or mod store. This supersedes the builder's earlier answer that `replaces` was information only.

## Parser rule for the builder
- Read the xlsx export of the Google sheet (every tab) or a TSV made from it.
- In each tab, a config row is a row whose column `alm_row` holds `config` or `hold`. Its header is the nearest row above it whose column A reads `Store`; take the BR to CO names from that header row (header names are exact).
- Read formulas as values (Google exports them as values). `#REF!`/`#N/A` count as empty. Empty = unknown.
- Map grid names to builder names as in the table above (Store to store_id, Type to game_type, Mass to mass_kg, IOCDate to ioc_year, FOCDate to foc_year). The other game-field columns keep their ini names.
- `nation_years` is `Nation=Year; ...` using the sheet's operator codes; map them to game nation names with `nations.tsv` (64 codes, e.g. SUN and RUS to Soviet, GBR to UK, TWN to RoC, VNM to Vietnam, RVN to South_Vietnam). Unmapped codes are reported, not guessed.
- `carried_by` is aircraft unit ids separated by `;`; `not: <id>` excludes one.
- Real world and store rows have an empty `alm_row` and are ignored.

## Pilot rows (ASW sheet, spreadsheet 1zrc0vHBPTWaDd5QZ2KYzdu0Ly5DDbuL6tOsJSLIPWqU)
| Tab (gid) | ALM row | store id | alm_row |
|---|---|---|---|
| PLAB-250-120 (158462214) | 10 (heading 4, Real world 8, game store 9) | alm_plab-250-120 | config, 9 carriers |
| PLAB-100 (2014218520) | 10 | alm_plab-100 | config, carried_by sov_mi4m (used) + sov_be12, sov_be12n (planned, airwar.ru; Dec 19 11:33 rule), replaces = wp_plab-100 (Brikan, Dec 19 18:18 UTC, card "Remove from the six": PLAB-100 only on Mi-4M (as alm_mplab-100), Be-12, Be-12N; the other six offer PLAB-250-120/PLAB-50; premade loadouts keep wp_plab-100; carrier recheck in asw-charges-reference/plab100-notes.md) |
| BB-1 (401485495) | 10 | alm_bb-1 | hold (no carrier) |
| MK 54 Depth Bomb (1012096660), Mod 0 | 10 (heading 4, Real world 8, store 9) | alm_mk54-mod0 | config, replaces usn_mk54_dc |
| MK 54 Depth Bomb, Mod 1 | 21 (heading 16, Real world 20, store row 9 of the Mod 0 block) | alm_mk54-mod1 | config, replaces usn_mk54_dc |

Checked by reading the rows back: dates and confidence follow the heading rows, Power by formula (23.43, 25.10, 34.86, 31.96, 31.8), Real world values win over the store (e.g. Mk 54 Mass 160.8, MaxDepth 125), the store fills the rest (AmmoPoints 100, release band 200 to 3000 ft).

## How a thread adds the row to a block (recipe used in the pilot)
Scripts in this folder: step1.py (columns, row insert, headers), step2a.py (fill formulas), step2b.py (paste values, overrides, ALM-only columns), common.py (column maps). They emit `update_spreadsheet` batches.
1. `appendDimension` 24 columns (the sheet has 69, A to BQ). Write the BR:CO header cells once and copy them to the other blocks with copyPaste PASTE_NORMAL.
2. `insertDimension` one row after the block's last store row (before the blank row), `inheritFromBefore` true. Do the lowest block first when a tab has several blocks.
3. In the new row write one formula `=IF(D<rw><>"",D<rw>,D<store>)` in D, copyPaste it across to BQ, then copyPaste the same range onto itself with PASTE_VALUES. A block without its own store row points at the tab's store row with `$`.
4. Overrides: A store id, B `ALM config`, C formula, I/J `=E<head>`/`=F<head>`, Power `=3*SQRT(<explosive cell>)`, then the BR:CO values, light green fill (0.85, 0.94, 0.85), dropdown config/hold on BR.
5. Read the three rows back and compare.
Caveat: inserting a row shifts every row below it. Sheets with row-anchored Glossary links (Pods and racks Fuel tanks page, and any sheet using `#sheet-...~A<row>` anchors) need those links rewritten after the insert. The ASW sheet uses tab links only, so nothing broke here.

## Open questions
- Done (Brikan Dec 19 16:44): the pilot layout is approved as is.
- `hold` items on the ASW sheet: BB-1, and probably Mark 17, Mark 29, Pelican, Puffin (no store, no carrier). Confirm when the roll-out reaches those pages.
- Done: `replaces` hides the game or mod store on every aircraft (Brikan 11:17). For alm_plab-100 it hides wp_plab-100 everywhere (Brikan, Dec 19 18:18 UTC, "Remove from the six"): the three valid carriers get PLAB-100 through alm_plab-100 (Be-12, Be-12N) and alm_mplab-100 (Mi-4M) by explicit carried_by, the other six offer PLAB-250-120 or PLAB-50, premade loadouts keep wp_plab-100. No `not:` exclusion is needed.
- The 24 ALM columns are the same for every store type; type-specific fields live in each sheet's own grid columns (game ini names), and FIELDS-builder.md lists what each type needs. No separate per-type ALM columns are planned unless the builder asks.

## Builder answers (relayed 10:47 UTC)
`replaces` was information only (superseded by Brikan's 11:17 rule: the replaced store is hidden for players on every aircraft); an alm_ store joins the game store's family as an extra version (version_of); stock loadouts keep the game store. Operator codes OK once the code to game-nation map exists (nations.tsv). Aircraft ids separated by `;` and `not: <id>` OK. One row per variant is right. alm_row values config/use/hold accepted, others skipped and listed back. Unknown columns ignored.

## ASW sheet roll-out (done Dec 19 2026, about 17:30 UTC)
Every variant block on the ASW Google sheet now has an ALM config row (18 rows: 10 `config`, 8 `hold`). Checked by reading each row back (dates and confidence follow the heading row, Real world values win over the store, Power by formula where the explosive weight is known).
| Tab | ALM rows (row number) | alm_row | replaces |
|---|---|---|---|
| PLAB-250-120 | alm_plab-250-120 (10) | config | none (no game store) |
| PLAB-100 | alm_plab-100 (10), alm_mplab-100 (26) | config, config | wp_plab-100 (row 10); row 26 empty |
| PLAB-50 | alm_plab-50 (10), alm_plab-50-65 (23) | config, hold | none |
| BB-1 | alm_bb-1 (10) | hold | none |
| MK 54 Depth Bomb | alm_mk54-mod0 (10), alm_mk54-mod1 (21), alm_type67 (44) | config x3 | usn_mk54_dc (Mod 0, Mod 1); Type 67 empty (Japan only) |
| Mark XI | alm_mk11-ww2 (10), alm_mk11-mod2 (22), alm_mk11-mod3 (35) | hold, hold, config | Mod 3: rn_dc_mk11; rnn_mk_11; rn_mk_11 |
| HAAWC | alm_haawc (11) | config | usn_haawc_p8 |
| DUK001 | alm_duk001 (10) | config | plan_ksb-2_dc |
| Mark 17, Mark 29 | alm_mk17, alm_mk29 (9) | hold, hold | none |
| Pelican, AUM-N-6 Puffin | alm_pelican, alm_aum-n-6 (9) | hold, hold | none |
Models: no row is `new`. Stand-ins: wp_fab-100 (PLAB-100, MPLAB-100, PLAB-50 x2, DUK001), wp_fab-250 (PLAB-250-120), usn_mk54_air (HAAWC without its wing kit), rn_dc_mk11 (Mk 11 Mod 2, Mod 3), usn_mk54_dc (Type 67). No row borrows a model from another mod (the game's HAAWC and KSB-2 models come from the US Naval Aviation and PLAN Pack mods, so they are not used).
Rules used in the roll-out (apply on your sheet too):
- `carried_by` empty = "by version rule": the ALM store takes the slots of the game store it replaces (nation years apply). `carried_by` lists aircraft only where no game store exists (PLAB-250-120, PLAB-50, PLAB-100, MPLAB-100).
- A variant that no in-game aircraft carries is `hold` (Mark XI WWII, Mk 11 Mod 2, Mark 17, Mark 29, Pelican, Puffin, BB-1, PLAB-50-65 shares alm_plab-50).
- A nation-only copy (Japan's Type 67) uses `nation_years` = that nation and leaves `replaces` empty, because the same game store serves other nations.
- Where the explosive weight is not known, Power stays the Real world or game store value and `fill_basis` says so.
Gotcha for the recipe: do not PASTE_VALUES in the same batch as the PASTE_FORMULA that fills the row (the values come out empty); fill formulas in one call, paste values in a second. update_values skips null cells but the array length must be exactly the range width (count the nulls).
