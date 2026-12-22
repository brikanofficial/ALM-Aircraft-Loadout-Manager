"""Reads a live layout V3 page (famref.layout.render_page_v3) into blocks, by the labels on its rows.

A grid is the famref.sheetsim type: a list of (format record, cells), sheet row 1 first. Row numbers
in the result are 1-based sheet rows. Rows the layout does not know about are kept apart (`extra`
inside a block, `unknown` outside any block) so later edits can leave them alone.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

FIRST_DATA_ROW = 4          # rows 1-3 are the link, a blank row and the page header
_STORE_ID = re.compile(r"[\w.+\-]+")


@dataclass
class Block:
    designation: str
    heading: int
    spec_label: int
    names: int
    real_world: int
    op_header: int
    stores: list[int] = field(default_factory=list)
    operators: list[int] = field(default_factory=list)
    extra: list[int] = field(default_factory=list)


@dataclass
class ParsedPage:
    blocks: list[Block]
    unknown: list[int]


def cell(cells, i: int):
    """Cell i of a row as read: blank is None."""
    v = cells[i] if i < len(cells) else None
    return None if v == "" else v


def is_blank(cells) -> bool:
    return all(cell(cells, i) is None for i in range(len(cells)))


def _is_heading(fmt: dict, cells, designations: set[str]) -> bool:
    a = cell(cells, 0)
    return bool(fmt.get("bold") and fmt.get("fill") and isinstance(a, str) and a in designations)


def _block(sheet: str, designation: str, heading: int, rows: list[tuple[int, tuple]]) -> Block:
    where = f"{sheet}: block {designation!r} (row {heading})"
    stage = 0   # 1 label seen, 2 option names seen, 3 Real world seen, 4 Operators header seen
    found: dict[str, int] = {}
    stores: list[int] = []
    operators: list[int] = []
    extra: list[int] = []
    closed = False      # the Operators table ends at the first blank row after its header

    def need(at: int, label: str, n: int) -> None:
        if stage > at:
            raise ValueError(f"{where}: the {label} row is repeated or out of order (row {n})")
        if stage < at:
            raise ValueError(f"{where}: the {label} row (row {n}) comes before the rows it must follow")

    for n, cells in rows:
        if is_blank(cells):
            closed = closed or stage == 4
            continue
        a, b = cell(cells, 0), cell(cells, 1)
        if a == "Specifications":
            need(0, "Specifications label", n)
            found["spec_label"], stage = n, 1
        elif a == "Store":
            need(1, "option-name", n)
            found["names"], stage = n, 2
        elif a == "Real world":
            need(2, "Real world", n)
            found["real_world"], stage = n, 3
        elif a is None and b == "Operator":
            need(3, "Operators header", n)
            found["op_header"], stage = n, 4
        elif stage == 3 and isinstance(a, str) and _STORE_ID.fullmatch(a):
            stores.append(n)
        elif stage == 4 and not closed and a is None and any(cell(cells, i) is not None for i in range(1, 11)):
            operators.append(n)
        else:
            extra.append(n)
    for key, label in (("spec_label", "Specifications label"), ("names", "option-name"),
                       ("real_world", "Real world"), ("op_header", "Operators header")):
        if key not in found:
            raise ValueError(f"{where}: no {label} row")
    return Block(designation, heading, found["spec_label"], found["names"], found["real_world"],
                 found["op_header"], stores, operators, extra)


def parse_v3(sheet: str, grid: list, designations: set[str]) -> ParsedPage:
    """The blocks of a V3 page. A heading is a bold, filled row from row 4 whose A is in
    `designations`. Raises ValueError, naming the sheet, for a block that lacks, repeats or
    misorders its Specifications label, option-name, Real world or Operators header row, and for
    such a row outside any block. The Operators table is the run of rows after its header up to the
    first blank row; rows after that blank row go to `extra`."""
    heads = [n for n, (fmt, cells) in enumerate(grid, 1)
             if n >= FIRST_DATA_ROW and _is_heading(fmt, cells, designations)]
    first = heads[0] if heads else len(grid) + 1
    unknown = [n for n in range(FIRST_DATA_ROW, first) if not is_blank(grid[n - 1][1])]
    for n in unknown:
        a, b = cell(grid[n - 1][1], 0), cell(grid[n - 1][1], 1)
        label = {"Specifications": "Specifications label", "Store": "option-name",
                 "Real world": "Real world"}.get(a) or ("Operators header" if a is None and b == "Operator" else None)
        if label:
            raise ValueError(f"{sheet}: the {label} row (row {n}) is outside any block "
                             f"(a renamed or missing heading above it?)")
    blocks = []
    for lo, hi in zip(heads, heads[1:] + [len(grid) + 1]):
        rows = [(n, grid[n - 1][1]) for n in range(lo + 1, hi)]
        blocks.append(_block(sheet, str(cell(grid[lo - 1][1], 0)), lo, rows))
    return ParsedPage(blocks, unknown)
