# Variant specifications layout (layout V3): design

Date: 2026-12-14. Owner: Brikan. Scope: the 10 "ALM weapon reference" workbooks and the famref tool. Spreadsheet only: no ALM code, build or version change, and no game, mod or ALM file is ever written.

## The request

Brikan built a block layout by hand on Torpedoes › MK 46 (rows 3–11, revision 217) and asked:

- "I would like this to be the setup for variants and sub-variants, the specifications are to be filled in using the weapons configuration file with every editable option value listed, missiles are going to be slightly different configuration sheet with some options exposed/hidden compared to torpedoes."
- "in the case of multiple stores, i would like all them to have their specifications listed neatly next to each other in the sheet for easy comparison. In a way that allows for easily adding and removing rows without needing extra work."

Card answers:

- Spec source, when one store is defined in more than one place: "B with a marker that Shows which one is currently being loaded by ALM". This means one row per file that defines the store, with a marker.
- What the marker means: "The mod/store that ALM uses to build aircraft loadouts, which according to you mod order does not matter because weapon is loaded in/from memory."
- Approach, after mockups of A and C: "A: inside each variant (Recommended)".

## Intent

The goal is to see, variant by variant, what each in-game store really does. The page puts the base game's, Euromod's, ALM's and other mods' versions side by side and shows which one the game loads. This supports choosing or fixing stores for ALM. The pages become the main data-entry surface; the master list may retire later.

## Goals

1. Every variant and sub-variant block on every page uses the MK 46 block layout below.
2. Each block's Specifications table has one row per (store, source file). The values are read from the files and never typed.
3. A "Used by ALM" marker is set on the store files that ALM's aircraft loadouts actually use.
4. Each workbook has its own option list, taken from its own stores' files. Missiles, torpedoes, bombs and the other categories differ.
5. Brikan can insert or delete rows by hand anywhere on a page, and later tool runs work around them.
6. The tool refreshes the Specifications values from the files on request, for example after a mod update.

## Non-goals

- No real-world research in this project. Each Specifications table gets an empty "Real world" row, reserved for later research; the tool never fills or overwrites it (owner's review comment: "add an extra row, for real world values, leave empty, to be used for later research.").
- No change to the Glossary sheets or the master list.
- Nothing writes to any configuration file.

## Anti-goals

These would make the work a failure even if it technically works:

- Any tool run that deletes or overwrites text Brikan typed outside the Specifications value cells.
- Rows that land in the wrong block, which the V2 gap-drift problem allowed.
- Values that differ from the files.

## Page layout V3

These rules apply to every page.

- **Row 1:** A1 is the "◀ Glossary" link, unchanged.
- **Row 2:** blank.
- **Row 3:** the page header, A–K: `Designation | Designer | (blank) | (blank) | IOC | FOC | First test | Confidence | (blank) | Date basis | Sources / notes`. The header is bold.
- **Frozen:** rows 1–3 and column A.

Each variant block is made of these rows, in this order:

1. **Heading row.** A is the designation; B is the designer country; E/F are IOC/FOC; G is the first test; H is the confidence; J is the date basis; K is the sources. The row is bold with fill `{"kind":"rgb","hex":"#d9d9d9"}`, as page headings are today.
2. A blank row.
3. **Specifications label row.** A = "Specifications". Each option section's label sits over the first column of that section, in the same order as the options. The row is bold.
4. **Option-name row.** A = "Store", B = "Source", C = "Used by ALM", then one column per option from D onward. The row is bold.
5. **"Real world" row.** A = "Real world"; every other cell is left empty for later research. It is always the first row under the option names, so the store rows below it stay together.
6. **One value row per (store, source file).** A is the store ID; B is the source (the mod's name from its `_info.ini`, or "Sea Power (base game)"); C is the "Used by ALM" marker (below); then the option values follow. These rows are plain, with no dropdown.
7. A blank row.
8. **Operators header row.** B–K: `Operator | Operator country | Local designation | IOC | FOC | First test | Confidence | Store(s) in game | Date basis | Sources / notes`. The row is bold.
9. **Operator rows.** Column A is blank, and B–K are as today's operator rows.
10. Two blank rows before the next block. There are none after the last block.

A variant with no in-game store still gets a Specifications table, with the label row, the option-name row and the "Real world" row but no store rows.

The Confidence dropdown stays on heading and operator rows only, never on Specifications rows.

### Heading row content (owner to confirm)

The heading row carries today's designer row: the first delivery to anyone. That row's designer country, IOC/FOC, first test, confidence, date basis and sources move up into the heading.

The operator table lists only rows with an operator code. A designer row without a code, where the designer's own forces never used the weapon, therefore appears only in the heading. A designer who also operated the weapon appears both in the heading and as an operator row, as on the MK 46 template.

## Specifications data

### Which stores

A variant's stores are the union of the "Store(s) in game" values on its rows, plus any store ID that Brikan typed by hand into column A of its value rows.

### Which files

All of these folders are connected to the device bridge today and were checked on 2026-12-14. They are read only:

- the base game folder, `common--Sea Power/Sea Power_Data/StreamingAssets/original/ammunition/`;
- for each enabled entry in the `[LoadOrder]` section of `Triassic Games--Sea Power/usersettings.ini` (`ModNDirectory=<id>,<True|False>,<dir>`), that mod's `ammunition/` folder. That is the Steam Workshop folder `1286220/<id>/` or the local `Mods/<dir>/`.

Every `<store>.ini` found at the top level of those `ammunition/` folders (file name matched case-insensitively) makes one row. "Store(s) in game" values are comma-separated store IDs. A store that no enabled source defines gets one row with B = "not found". Disabled entries (False) are skipped. A mod that is listed twice counts once, at its first enabled position.

ALM's rows come from its installed copy, workshop item 3853685923, which is what the game loads. They do not come from the development repository.

### Used by ALM marker

ALM builds loadouts from its installed `stations/*.json` files, which name stores by ID. The marker comes from those files in the installed copy, workshop item 3853685923.

- A store ID that ALM's stations use gets "✓ N aircraft" in C, where N is the number of station files that name it. A store that ALM doesn't use gets a blank C.
- When only one file defines a used store, that file's row gets the ✓.
- When several files define a used store (88 store IDs today; for example `usn_mk54_air` ships in Euromod - Main Pack, US Naval Aviation and Euromod-South Korea Navy), the game keeps only one copy in memory, and that is the copy ALM reads.
  - The ✓ goes on that copy's row.
  - Which copy it is must be established from evidence before the marker is written: the game's loader, its log, or an in-game check. The evidence is recorded.
  - Until then, the used store's rows show "✓ N aircraft (copy unconfirmed)".
- `usersettings.ini` holds two `[LoadOrder]` lists, on lines 134–257 and 258–374. ALM is enabled in the first list and disabled in the second, and the game log shows ALM running. The active list is identified with that evidence before any load-order rule is used.

### Option list per workbook

The option list is every key found in the gameplay sections `[General]`, `[SensorData]`, `[Physics]`, `[WarheadData]` and `[Guidance]` of the files the workbook uses.

Added 2026-12-15 (Brikan): `[BuddyRefueling]`, the D-704 buddy store's refueling settings, is also listed, as a Buddy refueling group after all the others, so the existing columns keep their positions. Other sections that change how stores behave (`[OnBoardSystems]`, `[SensorSystems]`, `[WeaponSystems]`, `[ECM]`, `[NoisemakerData]` and the like) stay out by his choice.

These keys are left out:

- camera and display keys: `DefaultCameraDistance`, `MinCameraDistance*`, `CameraPivotHeight`, `DecalClass`;
- the area and volume keys: `FrontalArea`, `SideArea`, `BottomArea`, `Volume`;
- every key in other sections (models, sub-models, particles, sounds, colliders).

The rest of the list works like this:

- **Names:** exact key names, in first-seen order within each section across the workbook's files.
- **Groups:** one group per section. The `[Guidance]` section is split at its own comment markers into Guidance, Flight profile and Seeker groups, as the MK 46 template does.
- **Values:** copied as written, with trailing comments and whitespace removed. Numbers are written as numbers and anything else as text, so "VeryTiny", "True" and "65,900" stay text.
- **Missing keys:** a blank cell where a file lacks a key. For example, Euromod uses `LaunchReliability`, while the base game uses `SeekerReliability` and `WarheadReliability`.

The column positions of the options are therefore the same on every page of a workbook.

## Hand edits and the sheet-first tool

The live pages are the source of truth for anything Brikan types, because the pages are becoming the main data-entry surface. A research round applies its results to the values it reads from the live page. Where a live value differs from what the tool last wrote there (Brikan changed it), the round lists the cell as a conflict for him and does not overwrite it.

Before every change, the tool reads the live page and parses it into blocks by labels, never by assumed row numbers.

- A heading row is a row whose A holds a designation of this page and whose row is formatted as a heading.
- A Specifications table is introduced by A = "Specifications".
- An Operators table is introduced by B = "Operator".

Rows that the tool does not recognize stay where they are. That covers extra blank rows and Brikan's own notes, and the tool never deletes them.

Research rounds find heading and operator rows by designation and operator code. They then insert or update rows within that block's table.

A Specifications refresh:

- rewrites the value cells (D onward) of every store row from its file, and never touches the "Real world" row;
- adds rows for sources that newly define a store;
- marks a row "not found" in C when its file no longer exists.

The refresh never deletes a row that Brikan added. It never touches heading rows, operator rows, or text outside the value cells.

Before any send, the tool compares the parsed page with what it expects. If a page cannot be parsed, it stops with the page named and does not guess.

Refreshes and research rounds run when Brikan asks. Each one builds a summary of its changes for review before anything is sent.

Specifications label rows and option-name rows are repeated in every block, as on the template, and the tool keeps them in step when a workbook's option list changes. Columns are shared by the three tables, so column widths are shared too; the tool fits them. Pages that need more than their current columns are widened by the send. The canary confirms that the sheet API can do that.

## Migration

A one-off send converts all 368 pages from V2 to V3 and fills the Specifications tables.

- Pages that read back exactly as their V2 rendering are converted. Any other page is listed and left alone, with one exception: Torpedoes › MK 46.
- Today's designer rows without an operator code move into their heading rows.

- Torpedoes › MK 46 is rebuilt to the standard too. Brikan's typed values are replaced by the files' values, and the label typos are replaced by the exact key names.
- The send follows the layout V2 procedure:
  - a small canary workbook goes first, with a full read-back;
  - each update is sent with the base revision computed in advance, and nothing is resent blindly;
  - every page's length, frozen settings and sample cells are checked afterward;
  - the base-revision check stops the send if Brikan edited a workbook since its build.
- Configuration files are copied read-only from Brikan's computer through the device bridge as one archive at build time. The computer must be on with the Claude desktop app open.

## Approaches considered

- **A, read the sheet first (chosen).** The tool parses live pages, and the specifications sit inside each variant block. It is the biggest change to the tool, but it is the only option that keeps the in-page layout and makes hand edits safe. It also retires follow-ups F3 and F4 of the V2 plan.
- **B, the tool owns the layout.** The same format would be rendered from the model, with the assumption that the sheet equals the rendering. It would be quicker to build, but hand-added rows would break later rounds. Rejected by goal 5.
- **C, a separate Specifications sheet per workbook.** It keeps today's pages and is sortable, but the specifications are not next to their variant. The owner chose A after seeing mockups of both.

## Left to the builder

- The parser's exact recognition rules, as long as unknown rows are kept and failures are loud.
- How the archive of configuration files is built and staged.
- Edit packing and update sizes.
- Whether the migration and later refreshes share one diff engine.
- How the precedence check is done, as long as its result is recorded with its evidence.
