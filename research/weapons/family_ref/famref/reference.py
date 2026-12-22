"""The reference layer of the Excel files: a workbook laid out by type instead of by family.

Owner's decision of 2026-12-15 for Pods and racks (workbook 08): one page per type ("Bomb racks",
"Gun pods", ...) in three categories (Fuel tanks, Pods, Racks). data/reference_types_08.tsv sorts
every family of the V3 book into a category and a type; a family's blocks stay together on its
type's page, families sorted by designer country, then name. The Fuel tanks page holds the master
list's Fuel tanks rows (data/fuel_tanks.json, frozen from master revision 237; the D-704 is a pod
and has its block under Refueling units).

The V3 model (famref.v3model) is the record of what was sent to the Sheets and is not changed;
only famref.excel_out reads this layer.

    python3 -m famref.reference import-tanks MASTER.xlsx     rewrites data/fuel_tanks.json
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from famref.books import CategoryBook
from famref.codes import format_codes
from famref.families import ROOT
from famref.links import load_workbooks
from famref.pages import PageRow

TYPES_FILES = {"08": "reference_types_08.tsv"}   # workbook number -> its sorting table
TANKS_FILE = "fuel_tanks.json"
TANKS_IN = "08"
FUEL_TANKS = "Fuel tanks"
D704_STORE = "usn_d-704"
_BAD_SHEET = re.compile(r"[:\\/?*\[\]]")


class SortingError(ValueError):
    """The sorting table and the workbook's families do not match."""


@dataclass(frozen=True)
class Item:
    """One Glossary line: a family of the V3 book, or a fuel tank."""
    family: str
    designer: str
    designations: str
    operators: str
    rows: tuple[PageRow, ...]     # its blocks, each starting with a heading row


@dataclass(frozen=True)
class TypePage:
    category: str
    type: str                     # also the sheet name
    items: tuple[Item, ...]

    @property
    def rows(self) -> list[PageRow]:
        return [r for i in self.items for r in i.rows]

    def start(self, item: Item) -> int:
        """Index in `rows` of the item's first row (a heading)."""
        n = 0
        for i in self.items:
            if i is item:
                return n
            n += len(i.rows)
        raise ValueError(f"{item.family!r} is not on {self.type!r}")


def _natural(text: str):
    return [(0, int(p), "") if p.isdigit() else (1, 0, p.casefold()) for p in re.split(r"(\d+)", text) if p != ""]


def item_key(item: Item):
    return (item.designer.casefold(), _natural(item.family), item.designations)


def is_typed(n: str) -> bool:
    return n in TYPES_FILES


def load_types(n: str, root: Path = ROOT) -> dict[str, tuple[str, str]]:
    """Family -> (category, type) from the workbook's sorting table."""
    out: dict[str, tuple[str, str]] = {}
    with open(Path(root) / "data" / TYPES_FILES[n], encoding="utf-8", newline="") as fh:
        for line in csv.DictReader(fh, delimiter="\t"):
            family, category, type_ = line["family"], line["category"].strip(), line["type"].strip()
            if family in out:
                raise SortingError(f"{TYPES_FILES[n]}: {family!r} is listed twice")
            if not category or not type_:
                raise SortingError(f"{TYPES_FILES[n]}: {family!r} has no category or type")
            if len(type_) > 31 or _BAD_SHEET.search(type_) or type_.casefold() == "glossary":
                raise SortingError(f"{TYPES_FILES[n]}: {type_!r} cannot be a sheet name")
            out[family] = (category, type_)
    by_type: dict[str, set[str]] = defaultdict(set)
    for category, type_ in out.values():
        by_type[type_.casefold()].add(category)
    if by_type.get(FUEL_TANKS.casefold()):
        raise SortingError(f"{TYPES_FILES[n]}: {FUEL_TANKS!r} is the tanks' own page")
    twice = sorted(t for t, cats in by_type.items() if len(cats) > 1)
    if twice:
        raise SortingError(f"{TYPES_FILES[n]}: a type sits in two categories: {', '.join(twice)}")
    return out


def regroup(book: CategoryBook, types: dict[str, tuple[str, str]]) -> list[TypePage]:
    """The book's families on one page per type; every family must be in the table and the reverse."""
    families = [g.family for g in book.glossary]
    missing = [f for f in families if f not in types]
    unknown = [f for f in types if f not in set(families)]
    if missing or unknown:
        raise SortingError(f"{book.tab}: not in the sorting table: {missing}; in the table but not a family: {unknown}")
    by: dict[tuple[str, str], list[Item]] = defaultdict(list)
    for g in book.glossary:
        by[types[g.family]].append(Item(g.family, g.designer, g.designations, g.operators,
                                        tuple(book.pages[g.sheet_name])))
    return [TypePage(c, t, tuple(sorted(items, key=item_key))) for (c, t), items in by.items()]


def load_tanks(root: Path = ROOT) -> list[dict]:
    return json.loads((Path(root) / "data" / TANKS_FILE).read_text(encoding="utf-8"))


def _text(*parts) -> str:
    return "\n".join(str(p) for p in parts if p)


def tank_items(root: Path = ROOT) -> list[Item]:
    """One item (one block) per tank name and country; each master row is one row of the block.

    The country the master list has the tank under stands as the designer: nobody has researched who
    designed the tanks. A row's operator code is the master list's Operators cell (blank = no code)."""
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for t in load_tanks(root):
        groups[(t["country"] or "", t["name"] or t["store"])].append(t)
    out = []
    for (country, name), tanks in groups.items():
        rows = [PageRow(True, name)]
        for t in sorted(tanks, key=lambda t: t["row"]):
            rows.append(PageRow(False, name, t["operators"] or "", country, "", t["ioc"], t["foc"], t["first_test"],
                                t["confidence"], t["store"] or "", t["date_basis"] or "",
                                _text(t["date_sources"], t["notes"]), (FUEL_TANKS, t["row"]), True))
        stores = [s.strip() for t in tanks for s in (t["store"] or "").split(",") if s.strip()]
        codes = [c.strip() for t in tanks for c in (t["operators"] or "").split(",") if c.strip()]
        out.append(Item(name, country, ", ".join(dict.fromkeys(stores)), format_codes(codes), tuple(rows)))
    return out


def typed_pages(n: str = "08", root: Path = ROOT, book: CategoryBook | None = None) -> list[TypePage]:
    """The type pages of workbook `n`, sorted by category, then type."""
    if book is None:
        from famref.v3model import v3_books
        book = v3_books(root)[load_workbooks(root)[n]["tab"]]
    pages = regroup(book, load_types(n, root))
    if n == TANKS_IN:
        pages.append(TypePage(FUEL_TANKS, FUEL_TANKS, tuple(sorted(tank_items(root), key=item_key))))
    return sorted(pages, key=lambda p: (p.category.casefold(), p.type.casefold()))


def import_tanks(master: Path, root: Path = ROOT) -> int:
    """Freeze the master list's Fuel tanks rows (all but the D-704) into data/fuel_tanks.json."""
    from famref.load import load_master
    from famref.operators import row_confidence

    def val(v):
        return None if v in ("", None) else v

    out = []
    for r in load_master(Path(master)):
        if r.tab != FUEL_TANKS or r.heading or r.store == D704_STORE:
            continue
        out.append({"row": r.row, "country": val(r.country), "name": val(r.name), "native": val(r.native),
                    "nato": val(r.nato), "nickname": val(r.nickname), "operators": val(r.operators),
                    "store": val(r.store), "source": val(r.source), "first_test": val(r.first_test),
                    "ioc": val(r.ioc), "foc": val(r.foc), "date_sources": val(r.date_sources),
                    "date_basis": val(r.date_basis), "notes": val(r.notes), "game_dates": val(r.game_dates),
                    "confidence": row_confidence(r)})
    out.sort(key=lambda t: t["row"])
    (Path(root) / "data" / TANKS_FILE).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                 encoding="utf-8")
    return len(out)


if __name__ == "__main__":
    if sys.argv[1:2] == ["import-tanks"] and len(sys.argv) == 3:
        print(import_tanks(Path(sys.argv[2])), "tank rows")
    else:
        sys.exit(__doc__)
