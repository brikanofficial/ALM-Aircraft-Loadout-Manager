"""Sheet layouts for the reference workbooks: pure rendering of pages and Glossaries into rows.

V1 is the layout the live sheets have today; V2 adds a Glossary link row and blank rows between
variants on pages, and groups the Glossary by guidance type. No side effects, no file I/O.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from famref.books import GLOSSARY_COLUMNS, CategoryBook, GlossaryRow
from famref.links import _escape
from famref.model import MasterRow
from famref.pages import PAGE_COLUMNS, PageRow, page_cells
from famref.specs import block_stores

GLOSSARY_V2_COLUMNS = ["Designer country", "Family", "Guidance group", "Designations", "Operators"]
NO_GUIDANCE = "No guidance listed"
_TYPE_SEP = "; "


@dataclass(frozen=True)
class Layout:
    name: str
    top_rows: int  # rows above the first variant heading (link row and header row)
    variant_gap: int  # blank rows above every later variant heading
    glossary: str  # "family-first" or "grouped"


V1 = Layout("V1", 1, 0, "family-first")
V2 = Layout("V2", 2, 2, "grouped")
V3 = Layout("V3", 3, 2, "grouped")  # marker only: V3 pages are rendered by render_page_v3


@dataclass(frozen=True)
class Rendered:
    kind: str  # "link", "header", "heading", "data", "gap" or "group"
    cells: tuple
    index: int | None = None  # model row index (page) or Glossary row index; None for other kinds
    also: tuple = ()  # V3 heading: indexes of model rows folded into it (a designer row without a code)


def _check_start(rows: list[PageRow]) -> None:
    if rows and not rows[0].heading:
        raise ValueError(f"page must start with a variant heading, got a data row: {rows[0].designation!r}")


def render_page(rows: list[PageRow], layout: Layout, link: str | None = None) -> list[Rendered]:
    """The sheet rows 1..N of a page: [link row (V2)], header row, then the model rows with
    `layout.variant_gap` blank rows above every heading but the first."""
    _check_start(rows)
    out: list[Rendered] = []
    if layout.top_rows >= 2:
        if not link:
            raise ValueError(f"layout {layout.name} needs the Glossary link")
        cells = [{"markdown": f"[◀ Glossary]({link})"}] + [None] * (len(PAGE_COLUMNS) - 1)
        out.append(Rendered("link", tuple(cells)))
    out.append(Rendered("header", tuple(PAGE_COLUMNS)))
    for i, p in enumerate(rows):
        if p.heading and i > 0:
            out.extend(Rendered("gap", (None,) * len(PAGE_COLUMNS)) for _ in range(layout.variant_gap))
        out.append(Rendered("heading" if p.heading else "data", tuple(page_cells(p)), i))
    return out


def page_row_number(rows: list[PageRow], index: int, layout: Layout) -> int:
    """The 1-based sheet row of model row `index`."""
    _check_start(rows)
    if not 0 <= index < len(rows):
        raise IndexError(index)
    headings = sum(p.heading for p in rows[:index + 1])
    return layout.top_rows + 1 + index + layout.variant_gap * max(0, headings - 1)


def guidance_order(master: list[MasterRow], tab: str) -> list[str]:
    """Guidance values of `tab` in Glossary group order.

    The tab's master rows are walked in row order. A heading row starts a new block (0, 1, 2...;
    rows above the first heading form an earlier block) and its own guidance label, such as
    "0 = None", is never collected. Each non-empty guidance value belongs to the block where it
    first appears. Values are ordered by block; inside a block the value with the most rows in
    that block comes first, then the rest by count, descending, then case-insensitive A-Z."""
    block = -1
    owner: dict[str, int] = {}
    counts: dict[int, dict[str, int]] = {}
    for r in sorted((r for r in master if r.tab == tab), key=lambda r: r.row):
        if r.heading:
            block += 1
            continue
        g = (r.guidance or "").strip()
        if not g:
            continue
        b = owner.setdefault(g, block)
        if b == block:
            counts.setdefault(b, {})[g] = counts.get(b, {}).get(g, 0) + 1
    out: list[str] = []
    for b in sorted(counts):
        out += sorted(counts[b], key=lambda g: (-counts[b][g], g.casefold(), g))
    return out


def _types(guidance: str) -> list[str]:
    out: list[str] = []
    for t in (guidance or "").split(_TYPE_SEP):
        t = t.strip()
        if t and t not in out:
            out.append(t)
    return out


def _blank(v):
    return None if v in ("", None) else v


def render_glossary(book: CategoryBook, layout: Layout, order: list[str] | None = None,
                    family_link: Callable[[GlossaryRow], str | None] | None = None) -> list[Rendered]:
    def family_cell(g: GlossaryRow):
        url = family_link(g) if family_link else None
        return {"markdown": f"[{_escape(g.family)}]({url})"} if url else g.family

    if layout.glossary == "family-first":
        out = [Rendered("header", tuple(GLOSSARY_COLUMNS))]
        for i, g in enumerate(book.glossary):
            out.append(Rendered("data", (family_cell(g), _blank(g.designer), _blank(g.guidance),
                                         _blank(g.designations), _blank(g.operators)), i))
        return out
    if layout.glossary != "grouped":
        raise ValueError(f"unknown Glossary layout {layout.glossary!r}")

    members: dict[str, list[int]] = {}
    for i, g in enumerate(book.glossary):
        for t in _types(g.guidance) or [NO_GUIDANCE]:
            members.setdefault(t, []).append(i)
    known = [t for t in dict.fromkeys(order or []) if t != NO_GUIDANCE and t in members]
    unknown = sorted((t for t in members if t not in known and t != NO_GUIDANCE),
                     key=lambda s: (s.casefold(), s))
    groups = known + unknown + ([NO_GUIDANCE] if NO_GUIDANCE in members else [])

    out = [Rendered("header", tuple(GLOSSARY_V2_COLUMNS))]
    for label in groups:
        out.append(Rendered("group", (label, None, None, None, None)))
        for i in sorted(members[label], key=lambda i: (
                (book.glossary[i].designer or "").casefold(), book.glossary[i].family.casefold(),
                (book.glossary[i].guidance or "").casefold(), i)):
            g = book.glossary[i]
            out.append(Rendered("data", (_blank(g.designer), family_cell(g), _blank(g.guidance),
                                         _blank(g.designations), _blank(g.operators)), i))
    return out


# ---- Layout V3: variant blocks with a Specifications table -------------------------------------

V3_HEADER = ["Designation", "Designer", None, "Local designation", "IOC", "FOC", "First test", "Confidence", None,
             "Date basis", "Sources / notes"]
OPERATOR_HEADER = ["Operator", "Operator country", "Local designation", "IOC", "FOC", "First test",
                   "Confidence", "Store(s) in game", "Date basis", "Sources / notes"]

_V3_FORMATS = {
    "header": (True, False, False, False),
    "spec-label": (True, False, False, False),
    "op-header": (True, False, False, False),
    "heading": (True, True, True, False),
    "spec-names": (True, False, False, True),
    "data": (False, False, True, False),
}


def _blank_to_none(v):
    return None if v in ("", None) else v


def _heading_cells(h: PageRow, designer: PageRow | None) -> list:
    cells = [h.designation] + [None] * (len(PAGE_COLUMNS) - 1)
    if designer is not None:
        d = designer
        cells[1] = _blank_to_none(d.operator_country)
        cells[3] = _blank_to_none(d.local_designation)
        cells[4], cells[5], cells[6] = (_blank_to_none(v) for v in (d.ioc, d.foc, d.first_test))
        cells[7] = _blank_to_none(d.confidence)
        cells[9], cells[10] = _blank_to_none(d.date_basis), _blank_to_none(d.sources)
    return cells


def render_page_v3(rows: list[PageRow], link: str, options: list, specs: Callable) -> list[Rendered]:
    """Layout V3 rows of a page; `specs(block_rows)` gives the block's SpecRows for `options`
    (a list of (group label, key))."""
    _check_start(rows)
    if not link:
        raise ValueError("layout V3 needs the Glossary link")
    width = max(11, 3 + len(options))

    def R(kind, cells, index=None, also=()):
        return Rendered(kind, tuple(cells) + (None,) * (width - len(cells)), index, also)

    out = [R("link", [{"markdown": f"[◀ Glossary]({link})"}]), R("top-blank", []), R("header", V3_HEADER)]
    starts = [i for i, p in enumerate(rows) if p.heading] + [len(rows)]
    for b, (lo, hi) in enumerate(zip(starts, starts[1:])):
        block = rows[lo:hi]
        if b:
            out += [R("gap", []), R("gap", [])]
        designer = next((p for p in block if p.designer), None)
        first = next((j for j, p in enumerate(block) if j and p.designer), None)
        moved = first if first is not None and not block[first].operator else None
        codeless = () if moved is None else (lo + moved,)
        out.append(R("heading", _heading_cells(block[0], designer), lo, codeless))
        out.append(R("blank", []))
        label = ["Specifications", None, None]
        for n, (group, _key) in enumerate(options):
            if n == 0 or options[n - 1][0] != group:
                label.append(group)
            else:
                label.append(None)
        out.append(R("spec-label", label))
        out.append(R("spec-names", ["Store", "Source", "Used by ALM"] + [k for _g, k in options]))
        out.append(R("real-world", ["Real world"]))
        for s in (specs(block) if block_stores(block) else []):
            out.append(R("store", [_blank_to_none(v) for v in (s.store, s.source, s.marker, *s.values)]))
        out.append(R("blank", []))
        out.append(R("op-header", [None] + OPERATOR_HEADER))
        for j, p in enumerate(block):
            if j and j != moved:
                out.append(R("data", [None] + page_cells(p)[1:], lo + j))
    return out


def grid_v3(rendered: list[Rendered]) -> list[tuple[dict, tuple]]:
    """Each rendered row as (format record, cells)."""
    out = []
    for r in rendered:
        bold, fill, dropdown, wrap = _V3_FORMATS.get(r.kind, (False,) * 4)
        out.append(({"bold": bold, "fill": fill, "dropdown": dropdown, "wrap": wrap}, r.cells))
    return out


def page_row_number_v3(rendered: list[Rendered], index: int) -> int:
    """The 1-based row of model row `index`; a designer row without a code maps to its heading."""
    for n, r in enumerate(rendered, 1):
        if r.index == index or index in r.also:
            return n
    raise IndexError(index)
