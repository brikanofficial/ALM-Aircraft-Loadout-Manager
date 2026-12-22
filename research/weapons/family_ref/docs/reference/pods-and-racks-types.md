# Pods and racks laid out by type (2026-12-15)

Brikan's request: copy the fuel tanks into the Pods and racks reference file under their own
category; give racks and pods categories with types, so that a rack or pod is an entry on its type's
page and not a page of its own. Excel file only; no ALM change.

## Approved layout

- One page per type; each family's variant blocks sit on its type's page, families sorted by designer
  country, then name. 13 pages instead of 82.
- Categories and types:
  - Fuel tanks: Fuel tanks (one page).
  - Pods: Refueling units, Reconnaissance modules, Defensive jamming pods, Active electronic jamming
    pods, Sensor and acquisition pods (Brikan's five), and Gun pods, Guidance and data-link pods, Chaff
    dispenser pods, ELINT and ESM pods (suggested, all four approved).
  - Racks: Bomb racks, Launch rails, Rocket and missile pods.
- Glossary: every item (the 82 former families and each tank) under its type, with Category and Type
  columns; the Family cell links to the item's first block, the type row links to the page.

## Approaches

1. One page per type (chosen by Brikan): few pages, an item is found through the Glossary link.
2. One page per category with the types as sections: three very long pages. Not chosen.
3. Keeping a page per family and only grouping the Glossary: what he asked to get away from.

## How it is built

- `data/reference_types_08.tsv` sorts every family of the V3 book into (category, type). A family
  missing from the table, or a table line naming no family, stops the build (`SortingError`).
  Defensive and active jammers are told apart by real-world role (self-protection vs escort or
  stand-off jamming); the game files give both the same ECM type.
- `data/fuel_tanks.json` holds the 66 tank rows frozen from master revision 237 (all of the Fuel
  tanks tab but the D-704, which is a pod). One block per tank name and country; each master row is
  a row of the block. The country the master had a tank under stands as its designer: tank designers
  have not been researched. The operator code is the master's Operators cell.
- `famref/reference.py` builds the type pages on top of the V3 model; `famref/excel_out.py` writes a
  typed workbook with them. The V3 model, the record of what was sent to the Sheets, is unchanged.
- Settings columns: the workbook's 11 frozen columns; the tanks need no further ones.

## Checked

All 788 non-empty rows of the 82 former pages are on the new pages with the same values and formats.
