# ALM weapon reference: Claude Sheets are the source of truth (from 2026-12-15)

The 9 reference workbooks live as Claude Sheets. Edit them there, either by hand or by asking Claude,
who edits the cells directly. Nothing is regenerated any more.

| Workbook | Sheet |
| --- | --- |
| Air-to-air missiles | https://claude.ai/artifact/EhHnkP8zHzx2jQDsiRgqEB |
| Air-to-surface missiles | https://claude.ai/artifact/4BfcoNZhBk3j1zNTpdB4aR |
| Bombs | https://claude.ai/artifact/KhrT73WKZsG6Muaf2fAWMx |
| Rockets | https://claude.ai/artifact/UcPCLK31mSMDF6osrQn4YK |
| Torpedoes | https://claude.ai/artifact/GhBnpycMCSnLS6XzsMKDQA |
| ASW missiles, rockets, charges | https://claude.ai/artifact/QCdTNQ9AzZqQ26KRQEvTLd |
| Sonobuoys | https://claude.ai/artifact/LJ1nNCXmdzRJV1AJ8AZnaJ |
| Pods and racks | https://claude.ai/artifact/4fVnKWbCtrLQgxCFJTAeTK |

Countermeasures (https://claude.ai/artifact/KMzbKQKirsHcBTvcqWcRrH) is dropped and no longer kept up.

Other (https://claude.ai/artifact/H8DQfyXTQ9tq8xFSqc1h3i) held only racks. On 2026-12-15 they were merged
into Pods and racks: LAU-117, LAU-118 and usmc_quad_tow as Launch rails families; usn_mer and usn_ter as
blocks of the MER (United States) and TER (United States) families on Bomb racks. Other is no longer kept up.

## Local copies (export)

- To get a local copy, download the Sheet as .xlsx from its page and save it in this folder as
  "ALM weapon reference <workbook>.xlsx". That replaces the file of the same name.
- The .xlsx files here are copies only. Edits made to them do not go back to the Sheets.
- Nothing in the ALM build reads these files today (checked 2026-12-15).

## Quick edits (how Claude does them)

- Each change is one direct edit of the live Sheet (one revision): fixing a cell, adding an operator row,
  or moving a family's block to another page or type (insert rows, copy the block, delete the old rows,
  fix its Glossary row and link). No rebuild, so hand edits are never overwritten.
- Before an edit, Claude reads the cells it changes, and it asks before replacing, clearing or deleting
  anything you did not ask to change.
- Glossary links point at a block's heading row (`<sheet link>~A<row>-K<row>`). When rows are inserted or
  deleted above a block, its Glossary link is updated in the same edit.
- Version history on each Sheet's page can restore any earlier state.

## Retired

- famref (`..\family_ref`) no longer writes the reference workbooks. `python3 -m famref.excel_out` would
  overwrite edits, so don't run it for these files.
- The master weapon list (`ALM master weapon and equipment list.xlsx`) is a read-only archive.
