"""Category workbooks: one per master tab with pages, each with a Glossary of its families."""
from __future__ import annotations

import csv
import os
import re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from famref.codes import format_codes
from famref.families import (
    ROOT, book_of, designer_of, family_of, load_designers, load_local, load_overrides,
    page_name_source,
)
from famref.load import load_master
from famref.operators import COUNTED_KINDS, Evidence

GLOSSARY_COLUMNS = ["Family", "Designer country", "Guidance group", "Designations", "Operators"]
# Where the .xlsx files for import go; FAMREF_OUT_DIR overrides it.
OUT_DIR = Path(os.environ.get("FAMREF_OUT_DIR") or "/mnt/user-data/outputs/family_ref")
_BAD = re.compile(r"[:\\/?*\[\]]")


@dataclass(frozen=True)
class GlossaryRow:
    family: str
    sheet_name: str
    designer: str
    guidance: str
    designations: str
    operators: str


@dataclass
class CategoryBook:
    tab: str
    glossary: list[GlossaryRow]
    pages: dict[str, list] = field(default_factory=dict)  # sheet name -> PageRow list
    groups: dict[str, list] = field(default_factory=dict)  # sheet name -> master rows of the family


def sheet_name(family: str, taken: set[str]) -> str:
    """A valid, unique (case-insensitive) sheet name of at most 31 characters.

    `taken` holds the casefolded names used so far; the result is added to it.
    "Glossary" is reserved.
    """
    base = re.sub(r"\s+", " ", _BAD.sub("-", family)).strip().strip("'").strip() or "Family"
    n = 1
    while True:
        suffix = "" if n == 1 else f" {n}"
        name = base[:31 - len(suffix)].rstrip().rstrip("'") + suffix
        if name.casefold() not in taken and name.casefold() != "glossary":
            taken.add(name.casefold())
            return name
        n += 1


def _natural(text: str):
    return [int(p) if p.isdigit() else p.casefold() for p in re.split(r"(\d+)", text)]


def _codes_by_row(evidence) -> dict[tuple[str, int], set[str]]:
    """Accepts operators_final tuples (tab, row, store, codes) or Evidence items."""
    out: dict[tuple[str, int], set[str]] = defaultdict(set)
    for e in evidence:
        if isinstance(e, Evidence):
            if e.kind in COUNTED_KINDS and e.from_row:
                out[e.from_row].add(e.code)
        else:
            tab, row, _store, codes = e
            out[(tab, int(row))] |= {c for c in codes.split(", ") if c}
    return out


def build_books(rows, evidence, local, designers, overrides) -> dict[str, CategoryBook]:
    """Glossary per workbook, sorted A-Z by family. `pages` is filled by pages.build_pages."""
    rows = [r for r in rows if not r.heading]
    codes = _codes_by_row(evidence)
    fams = {id(r): family_of(r, local, overrides) for r in rows}
    all_groups = defaultdict(list)
    for r in rows:
        all_groups[fams[id(r)]].append(r)
    per_book: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if book_of(r):
            per_book[book_of(r)][fams[id(r)]].append(r)
    order = []
    for r in rows:
        b = book_of(r)
        if b and b not in order:
            order.append(b)
    books = {}
    for tab in order:
        taken: set[str] = set()
        glossary = []
        groups = {}
        for family in sorted(per_book[tab], key=lambda f: (f.casefold(), f)):
            group = per_book[tab][family]
            designer = designer_of(family, all_groups[family], designers, set(local))
            names = sorted({n for r in group if (n := page_name_source(r))}, key=_natural)
            guidance = "; ".join(dict.fromkeys(r.guidance for r in group if r.guidance))
            ops = format_codes(c for r in group for c in codes.get((r.tab, r.row), ()))
            sheet = sheet_name(family, taken)
            glossary.append(GlossaryRow(family, sheet, designer, guidance, ", ".join(names), ops))
            groups[sheet] = group
        assert len(glossary) <= 199, f"{tab}: {len(glossary)} families exceed 199 sheets"
        books[tab] = CategoryBook(tab, glossary, {}, groups)
    return books


def workbook_title(tab: str) -> str:
    return f"ALM weapon reference: {tab}"


def glossary_cli(root: Path = ROOT, out_dir: Path = OUT_DIR):
    from famref.xlsx_out import write_glossary_xlsx

    rows = load_master(root / "input" / "master.xlsx")
    local = load_local(root / "data" / "local_designations.tsv")
    designers = load_designers(root / "data" / "designers.tsv")
    overrides = load_overrides(root / "data" / "family_overrides.tsv")
    with open(root / "data" / "operators_final.tsv", encoding="utf-8", newline="") as fh:
        final = [tuple(line) for line in csv.reader(fh, delimiter="\t")][1:]
    books = build_books(rows, final, local, designers, overrides)
    out_dir.mkdir(parents=True, exist_ok=True)
    (root / "out").mkdir(exist_ok=True)
    index = []
    for n, (tab, book) in enumerate(books.items(), 1):
        path = out_dir / f"{n:02d}-glossary.xlsx"
        write_glossary_xlsx(book, path)
        index.append((f"{n:02d}", tab, workbook_title(tab), len(book.glossary), str(path)))
    with open(root / "out" / "books_index.tsv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["n", "tab", "workbook title", "family count", "path"])
        w.writerows(index)
    return index


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["glossary"]:
        for line in glossary_cli():
            print("\t".join(map(str, line)))
    else:
        sys.exit("usage: python3 -m famref.books glossary")
