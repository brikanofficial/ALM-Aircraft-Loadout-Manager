"""The V3 model: the books as they stand after the layout V3 send, with the owner's moves applied
(data/v3_moves.tsv), and each workbook's frozen option columns (data/v3_options/NN.json).

The past builds (rounds 2-5, layout V2, migrate_v3) never see the moves; only the V3 checks and the
move builder (famref.move_v3) use this module.

    python3 -m famref.v3model freeze     writes data/v3_options/NN.json for all 10 workbooks
"""
from __future__ import annotations

import copy
import csv
import json
import sys
from pathlib import Path

from famref.books import CategoryBook
from famref.families import ROOT
from famref.links import load_workbooks
from famref.specs import SpecData, block_stores, load_spec_data, option_list

MOVES_FILE = "v3_moves.tsv"
OPTIONS_DIR = "v3_options"
_LIVE: dict[Path, object] = {}


def load_moves(root: Path = ROOT) -> list[dict]:
    with open(Path(root) / "data" / MOVES_FILE, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _live(root: Path):
    from famref.outputs_v2 import live_after_layout

    key = Path(root).resolve()
    if key not in _LIVE:
        _LIVE[key] = live_after_layout(Path(root))
    return _LIVE[key]


def layout_books(root: Path = ROOT) -> dict[str, CategoryBook]:
    """live_after_layout(root).books, copied (the lists and dicts; the rows are shared and read-only)."""
    return {t: CategoryBook(b.tab, list(b.glossary), dict(b.pages), dict(b.groups))
            for t, b in _live(root).books.items()}


def _order(book: CategoryBook) -> None:
    book.glossary.sort(key=lambda g: (g.family.casefold(), g.family))
    book.pages = {g.sheet_name: book.pages[g.sheet_name] for g in book.glossary}
    book.groups = {g.sheet_name: book.groups[g.sheet_name] for g in book.glossary}


def apply_moves(books: dict[str, CategoryBook], moves: list[dict]) -> dict[str, CategoryBook]:
    """Move each family's Glossary row, page and master rows to its target book, keeping the sheet name."""
    for m in moves:
        src, dst = books.get(m["from_tab"]), books.get(m["to_tab"])
        if src is None or dst is None:
            raise ValueError(f"move {m['family']}: unknown tab {m['from_tab']!r} or {m['to_tab']!r}")
        found = [g for g in src.glossary if g.family == m["family"]]
        if len(found) != 1:
            raise ValueError(f"move {m['family']}: {len(found)} families of that name in {m['from_tab']}")
        g = found[0]
        if g.sheet_name.casefold() in {x.sheet_name.casefold() for x in dst.glossary} | {"glossary"}:
            raise ValueError(f"move {m['family']}: {m['to_tab']} already has a sheet named {g.sheet_name!r}")
        src.glossary.remove(g)
        dst.glossary.append(g)
        dst.pages[g.sheet_name] = src.pages.pop(g.sheet_name)
        dst.groups[g.sheet_name] = src.groups.pop(g.sheet_name)
    for tab in {m["from_tab"] for m in moves} | {m["to_tab"] for m in moves}:
        _order(books[tab])
    return books


def v3_books(root: Path = ROOT) -> dict[str, CategoryBook]:
    return apply_moves(layout_books(root), load_moves(root))


def moved_sheets(root: Path = ROOT) -> list[dict]:
    """One dict per move: family, from_tab, to_tab and the sheet name."""
    books = layout_books(root)
    out = []
    for m in load_moves(root):
        g = next(g for g in books[m["from_tab"]].glossary if g.family == m["family"])
        out.append({**m, "sheet": g.sheet_name})
    return out


def _stores(book: CategoryBook) -> list[str]:
    stores: list[str] = []
    for rows in book.pages.values():
        stores += [s for s in block_stores(rows) if s not in stores]
    return stores


def computed_options(root: Path = ROOT, data: SpecData | None = None) -> dict[str, list[tuple[str, str]]]:
    """Per workbook number: the options the send used (workbook_options over the layout books), then
    every key the V3 book's stores need that the send lacked, in option_list order."""
    from famref.migrate_v3 import workbook_options

    data = data or load_spec_data(root)
    sent, after = layout_books(root), v3_books(root)
    out = {}
    for n, w in load_workbooks(root).items():
        base = workbook_options(sent[w["tab"]], data)
        extra = [o for o in option_list(_stores(after[w["tab"]]), data) if o not in base]
        out[n] = base + extra
    return out


def v3_options(n: str, root: Path = ROOT) -> list[tuple[str, str]]:
    """The frozen column order of workbook `n`."""
    path = Path(root) / "data" / OPTIONS_DIR / f"{n}.json"
    return [tuple(o) for o in json.loads(path.read_text(encoding="utf-8"))]


def freeze(root: Path = ROOT) -> dict[str, int]:
    out_dir = Path(root) / "data" / OPTIONS_DIR
    out_dir.mkdir(exist_ok=True)
    counts = {}
    for n, opts in computed_options(root).items():
        (out_dir / f"{n}.json").write_text(json.dumps([list(o) for o in opts], ensure_ascii=False, indent=0) + "\n",
                                           encoding="utf-8")
        counts[n] = len(opts)
    return counts


if __name__ == "__main__":
    if sys.argv[1:] == ["freeze"]:
        print(freeze())
    else:
        sys.exit("usage: python3 -m famref.v3model freeze")
