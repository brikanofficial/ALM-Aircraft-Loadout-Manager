# Move of whole families between workbooks (phase 2)

Built with: `python3 -m famref.move_v3 phase2`

Send order: the new workbook first (its pages are written from the model, not copied), then the old workbook, then the master list. Each file holds one workbook's updates in order; update k uses base + k - 1. The old workbook's `deleteSheet` edits come last in its file and delete whole sheets: the owner's yes comes first.

## 02 Air-to-surface missiles

- File: `02.base191.json`: 1 updates, 6 edits, 320 characters of JSON, base revision 191, expected final revision 192
- Largest update: weight 28 of 64, 6 operations of 60, 0 cells of 5000; longest run of nulls in a write: 0
- New pages written: 0; existing pages given the new option columns: 0; Glossary edited: yes; sheets deleted: 3

## 03 Bombs

- File: `03.base115.json`: 9 updates, 350 edits, 56928 characters of JSON, base revision 115, expected final revision 124
- Largest update: weight 56 of 64, 60 operations of 60, 1250 cells of 5000; longest run of nulls in a write: 7
- New pages written: 3; existing pages given the new option columns: 64; Glossary edited: yes; sheets deleted: 0

## master list

- File: `master.base236.json`: 1 updates, 3 edits, 827 characters of JSON, base revision 236, expected final revision 237
- Largest update: weight 3 of 64, 3 operations of 60, 6 cells of 5000; longest run of nulls in a write: 0
