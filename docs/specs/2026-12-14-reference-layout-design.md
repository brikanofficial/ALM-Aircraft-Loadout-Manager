# Reference workbook layout change — design (owner's request and card answers, Dec 14 2026)

## What the owner asked

In the 10 "ALM weapon reference" workbooks (Sheets artifacts):

1. On every weapon/equipment page, a quick link back to the workbook's Glossary at the top.
2. Breaks between variants on every page, to make room for per-variant specifications.
3. Glossary columns reordered so they read country first, family second, guidance type third (A and B swapped).
4. Glossary rows grouped by guidance type (column C), with row breaks between groups.
5. Glossary rows sorted alphabetically by A, B and C.

## Decisions (owner's cards)

- Group order: the Sea Power order the owner set for the master list (None, Radio command, Wire command, IR, Semi-active radar, Active radar, Anti-radiation, Laser, TV, Active sonar, Passive sonar, Wake). Taken in practice from the order the guidance groups appear in each matching master-list tab; values a tab does not have go after, A–Z.
- Glossary break: a labeled heading row (bold, gray fill D9D9D9) naming the guidance type, like the master list.
- Variant break: two blank rows above each variant heading except the first.
- Back link: a new top row 1 "◀ Glossary" (link to the Glossary sheet); column headers move to row 2; rows 1–2 and column A frozen.
- Families that mix guidance types (22 today, e.g. AGM-65, AIM-9): listed under each of their types, each row linking to the same page; column C keeps the full list.

## Scope and constraints

- Spreadsheet only; no ALM code, build or version change. The master list (and its Glossary tab) does not change.
- Inside a group: sort by Designer country, then Family, then Guidance group (case-insensitive A–Z).
- Pages keep their columns (A–K) and contents; only the link row and the blank rows are added.
- The famref build code must keep working for later research rounds on the new layout, and rounds 2–5 must still rebuild byte-identically on the old one.
- US English in written text.

## Approaches considered

- Rebuild each workbook from a new .xlsx import: rejected — imports only fill blank sheets, so it would mean new artifacts and new links.
- Spacer rows stored in the page model: rejected — every rule that walks a page (operators, merges, early-IOC, designer rows) would have to skip them.
- Chosen: keep the model as it is and add a rendering layer (layout V1/V2) between the model and the sheet; diffs and row numbers go through the rendering. A one-off migration takes the live sheets from V1 to V2.
