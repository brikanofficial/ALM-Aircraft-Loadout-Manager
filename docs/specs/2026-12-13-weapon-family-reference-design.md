# Weapon family reference and Operators column: design

Date: Dec 13, 2026. Owner: Brikan. Spreadsheets only: Aircraft Loadout Manager (ALM) code, data and builds are not touched. ALM does not read the master list (checked: only code comments mention it).

## Intent

The master list ("ALM master weapon and equipment list", artifact eeb18e27-000e-4522-adf4-f9dc3225cd93) is being consolidated to one row per weapon, filed under the country that designed it. Copies made by other countries already went to the hidden sheet (artifact 0f46e167-79d9-4d3c-b9e7-f88db6f49742, tab "Moved from master list"). Foreign-designed rows and countries' own designations (groups B and C, about 35 rows) are next.

Each operator country's research must stay available: its own delivery dates, local designations (Sweden's RB24J for the AIM-9J) and sources. Brikan wants:

1. A new master-list column listing every country verified to have operated the weapon, as three-letter codes.
2. A page per weapon family (AIM-9 with its variants and sub-variants), reached from a Glossary, laid out like the master list but built for a quick IOC/FOC lookup per operator.

## Goals

- **Operators column** on every master-list category tab, between Nickname (F) and Store (G).
- **One reference workbook per master-list category tab**, each opening on a Glossary sheet, with one sheet per weapon family.
- **A Glossary tab in the master list** linking every family to its page, so the master list stays the one link Brikan needs.
- **Groups B and C moved** to the designer's country, with no operator data lost.

## Non-goals

- Fuel tanks get no pages (Brikan, Dec 13). One exception: the D-704 Refueling Pod, which several airframes share. It sits on the Fuel tanks tab (row 65) and gets a page in the Pods and racks workbook. Fuel tanks still get operator codes.
- No ship, ground or gun weapons: they left the master list earlier.
- No ALM changes and no build.

## Anti-goals: a failure even if it works

- Any operator's researched dates, designation or sources lost in a move.
- An operator code that rests only on a game or mod assignment. A mod giving a weapon to a country's aircraft is not evidence of real-world use.
- A family page whose designer row silently disagrees with the master list.

## Constraints

- **Sheets limits (topic.sheets):**
  - A Sheets artifact is one workbook; it cannot hold tabs of workbooks.
  - At most 200 sheets per workbook.
  - At most 64 edits and about 5,000 cells per update.
  - There are no cross-workbook formulas, so values are copied, not linked.
- **Editing rules:**
  - Before replacing, clearing or deleting master-list cells, name the cells and wait for Brikan's yes, unless that change is exactly what was asked.
  - Questions go on question cards. Each option says plainly whether it changes only the spreadsheet or also ALM.
  - US English throughout.
- **Research rules:**
  - Use foreign-language sources (Russian, Chinese, Japanese and others).
  - Research agents pace their requests.
  - When a site blocks bots, ask to use Brikan's browser and give the full link; never get around Cloudflare or CAPTCHA.
  - Use SIPRI only through its normal forms, or the trade-register CSV Brikan already gave (cloud copy: /mnt/user-data/uploads/c27b6a5c-trade-register.csv).
- **Date rules (unchanged):**
  - IOC = first delivery. The test date is second best, only for weapons that never left testing. The announcement date is third.
  - FOC must always be set.
  - Weapons are not tied to the airframe's dates.

## Approaches considered

| Approach | Outcome |
| --- | --- |
| Glossary plus one tab per category, in one artifact | Brikan's first pick; not possible, because a Sheets artifact is a single workbook |
| One workbook holding all ~400 weapon pages | Over the 200-sheet limit |
| **One workbook per master-list category tab, plus a Glossary tab in the master list** | **Chosen by Brikan.** The largest workbook, air-to-surface, has about 80 pages |
| Four grouped workbooks | Rejected by Brikan; the "pods, tanks and other" group would sit near 200 sheets |
| One sheet per category, with each weapon as a block | Dropped: no page per weapon |

## What gets built

### 1. Master list: Operators column

- Insert a column after F on these tabs: Air-to-air missiles, Air-to-surface missiles, Bombs, Rockets, Torpedoes, "ASW missiles, rockets, charges", Sonobuoys, Pods and racks, Fuel tanks, Countermeasures, Other. Header: "Operators". The Store column and everything after it shift one column right.
- **Codes.** ISO 3166-1 alpha-3, alphabetical, separated by ", " (example: `ESP, SWE, USA`). Historical states use their ISO 3166-3 codes:
  - SUN: Soviet Union. Use RUS for use after 1991.
  - DDR: East Germany.
  - CSK: Czechoslovakia.
  - YUG: Yugoslavia.
- **What counts as verified (Brikan: "any sourced use"):**
  - Counts: a delivery, service entry, documented carriage or firing, photo or press report, with a source.
  - The source and its confidence go on the family page, not in this column.
  - A blank cell means not yet researched.
- Heading rows (the gray guidance-group rows) stay blank.
- The README gets one line describing the column.
- The hidden sheet's "Moved from master list" tab keeps its layout. Any future move maps master columns by header, not by letter.

### 2. Ten category reference workbooks

- One Sheets artifact per tab: Air-to-air missiles, Air-to-surface missiles, Bombs, Rockets, Torpedoes, "ASW missiles, rockets, charges", Sonobuoys, Pods and racks (including the D-704), Countermeasures, Other. Title: "ALM weapon reference: <tab name>".
- **First sheet, "Glossary":** one row per family, sorted A-Z by family. Columns:
  1. Family, linked to its sheet
  2. Designer country
  3. Guidance group, as the master list's column A
  4. Designations on the page
  5. Operators (codes)
- **Family:** the base designation the master list shows, with variant suffixes stripped. Examples:
  - AIM-9B…AIM-9X → AIM-9
  - MK 82, MK 82 AIR and MK 82 Snakeye → MK 82
  - FAB-500 M-54 and M-62 → FAB-500
  - AN/SSQ-53…53H → SSQ-53
  - MER → MER

  A weapon with one row still gets a page (Brikan: every weapon).
- **One sheet per family, named for the family.** The layout:
  - Row 1 is the header, frozen, with column A frozen too.
  - One gray, bold heading row per designation, for example "AIM-9P-4". These are the same heading style as the master list's guidance groups.
  - Under each heading: the designer's row first, then the other operators A-Z by code.
- **Page columns:**

  | Column | Holds |
  | --- | --- |
  | A Designation | Repeated on every row, so a filter works |
  | B Operator | Three-letter code |
  | C Operator country | Country name |
  | D Local designation | For example, RB24J |
  | E IOC | Year |
  | F FOC | Year |
  | G First test | Year |
  | H Confidence | Dropdown: High, Medium or Low |
  | I Store(s) in game | Store ids |
  | J Date basis | |
  | K Sources / notes | |

  Years go in the date columns, as on the master list; full dates go in the notes.
- **Where the rows come from:**
  - The designer row copies the master row's dates, basis and sources.
  - Operator rows come from three places: the hidden sheet's "Moved from master list" rows (each holds a country's own dates), the master rows' research notes (which already name other countries' deliveries), and the SIPRI CSV.
- **The designer row and the master list must match.** Every later date change to a master row also updates that row on its page, in the same session.

### 3. Master list: Glossary tab

- A new tab placed right after README.
- One row per family across all ten workbooks, sorted A-Z. Columns:
  1. Family, linked to its page
  2. Category, linked to that workbook's Glossary sheet
  3. Designer country
  4. Operators

### 4. Groups B and C

- **Rebuild the list** by scanning master rows whose Country is not the designer: foreign-designed weapons, and local designations such as RB24/RB24J/RB24L, PL-2A/B and Japan's licensed sonobuoys. Show the list to Brikan on a question card before anything moves.
- **For each row:**
  1. Write the operator's row on the family page with its current dates, sources and store, and check it is there.
  2. Set the master row's Country to the designer. The Name, Store and other columns stay as they are.
  3. Replace its IOC/FOC/test dates with the designer's dates. These come from new research; until it is done, the cells keep the old values with a note.
  4. Add a note saying which country's research moved to which page.
- **A store's in-game dates:** for a store that belongs to an operator's mod (for example spa_iris-t), the dates that matter in game are the operator's. The family page row that lists the store holds them.

### 5. Research pass

- Paced research agents fill in the designer dates for the moved rows, and the operator codes and rows that the existing data does not cover.

## Order of work

Each step checks its result before the next one starts. Dates and sources are not lost if a step stops halfway.

1. Insert the master Operators column, then fill it from existing data: research notes, hidden-sheet rows and the SIPRI CSV.
2. Create the ten workbooks with their Glossary sheets only. Brikan checks the family groupings, and can comment on any of them.
3. Build the family pages and fill them from existing data.
4. Add the master Glossary tab with its links.
5. Move groups B and C, after Brikan confirms the list.
6. Run the research pass for designer dates and the remaining operators.
7. Verify:
   - every master row except fuel tanks (the D-704 included) appears on exactly one family page;
   - every link opens;
   - each workbook is under 200 sheets;
   - designer rows match the master list.

## Calls settled in review (mine, for Brikan to check)

1. **Every master row has exactly one place on a page.**
   - Each designation on the master list gets a heading on its family page, with its designer row under it, even when no other country used it.
   - A country's own designation sits under the matching base variant's heading, as that country's operator row, with its name in "Local designation". For example, Sweden's RB24J goes under "AIM-9J".
   - If that base variant has no master row, the heading takes the base designation, and the designer row comes from research.
2. **What counts for an operator code:**
   - A SIPRI delivery counts.
   - A research note that names its source counts.
   - A hidden-sheet row counts only if its research found real use. Rows whose notes say "no record found" do not count: for example, the Netherlands' Mk 11.
   - A mod's country, on its own, never counts.
   - Confidence on the family page:

     | Evidence | Confidence |
     | --- | --- |
     | Delivery or official record | High |
     | Press or manufacturer statement | Medium |
     | Photo or forum report | Low |
3. **Dates in a group B/C move.** The operator's dates go to its row on the family page first.
   - If the designer has a master row for the same weapon (AIM-9J for RB24J), the moved row takes that row's dates at once.
   - If there is no such row, the moved row's dates are cleared, and the note says "designer dates: research pending". The page's designer row stays blank until the research comes back. No row ever shows one country's dates under another country.
4. **Store and columns in a move.**
   - The master row keeps its Store: it is still the row for that mod's store.
   - On the family page, the store is listed on the operator's row.
   - Master Date basis and Sources/notes map to page columns J and K.
   - Master-only columns stay on the master list: Native, NATO, Nickname, Source, Aircraft store, Derived from, Also in game as, Licenses and Game IOC/FOC.
5. **Each master row belongs to one tab, and so to one workbook.** The same family name can appear in two workbooks, for example RB 04C as a missile and as its launcher. The master Glossary shows the category beside each family, so its entries stay unique.
6. **D-704.** It gets an Operators entry like every fuel tank, a page in the Pods and racks workbook and a master Glossary row pointing there. It is the one fuel-tank row the step 7 check includes.

## Left to the builder

- Edge cases in family grouping. The rule above decides them; Brikan reviews the Glossary sheets.
- Sheet names. "/" and other characters a sheet name can't take are replaced, and the full name goes on the page and in the Glossary.
- A page name for a store with no Name: use the Native or NATO name, else the store id.
- Column widths, wrapping and formats.
- How the sheet links are built (topic.sheets-whole-sheets).
- Batching, so each update stays under the Sheets limits.
