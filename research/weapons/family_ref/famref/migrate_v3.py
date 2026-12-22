"""One-off migration of the 10 live workbooks from layout V2 to layout V3 (famref.layout).

Builds, per page, the edits that turn the V2 rendering into the V3 one: every variant block gets
its Specifications table (label row, option-name row, "Real world" row and one row per store file),
an Operators header, a heading row that carries its designer row, and the page gets the blank row 2
and the new header. A designer row without an operator code moves into the heading and is deleted.
Nothing here is sent.

    python3 -m famref.migrate_v3 build [--out DIR] [--live NN=FILE ...] [--base NN=REV ...]
                                       [--leave NN SHEET ...] [--rewrite NN SHEET ...]

`--live NN=FILE` (an .xlsx download or a JSON {sheet: readCells result}) ties the build to the workbook
as it is: every page is compared with its V2 rendering and a page that differs gets no edits (it is
listed in SUMMARY.md). `--base NN=REV` needs it. A page in `leave` gets no edits either. A page in
`rewrite` (Torpedoes > MK 46) is written over in full from its live grid in the `--live` file; its
groups come first in the workbook's file, and SUMMARY.md lists every cell it overwrites.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from openpyxl.utils import column_index_from_string, get_column_letter

from famref.edits import MAX_CELLS, MAX_EDITS, weight
from famref.families import ROOT
from famref.layout import V2, OPERATOR_HEADER, V3_HEADER, grid_v3, page_row_number, render_page, render_page_v3
from famref.links import load_workbooks, page_link
from famref.specs import SpecData, block_stores, load_spec_data, option_list, spec_rows

OUT = ROOT / "out" / "v3"
# The live revisions the files are sent on: the last layout V2 send (out/applied/LAST_LAYOUT_REVS.tsv).
BASES = {"01": 43, "02": 49, "03": 34, "04": 11, "05": 18, "06": 5, "07": 24, "08": 35, "09": 7, "10": 6}
GRAY = {"kind": "rgb", "hex": "#d9d9d9"}
NO_FILL = {"kind": "none"}
NO_CONTROL = {"kind": "none"}
MAX_INSERT = MAX_EDITS // 4        # rows one insertRows may add inside one update
MAX_RANGES = 1000                  # ranges in one formatCells
BOLD = {"header", "spec-label", "spec-names", "op-header"}
BOLD_WIDE = {"spec-label", "spec-names"}   # bold over A..last; the other bold rows over A-K only
# rows whose formats the migration sets (headings and operator rows keep theirs)
FORMATTED = {"link", "top-blank", "header", "blank", "spec-label", "spec-names", "real-world", "store",
             "op-header", "gap"}
PLAN_FILE = "PLAN.json"           # which pages each workbook's file converts, rewrites or leaves (famref.verify_v3)
V2_WIDTH = 11                      # columns A-K: the only columns a V2 page carries formats in
FIRST_OPTION = "L"                 # the first column the tool fits (A-K keep the owner's widths)
_RANGE = re.compile(r"([A-Z]+)(\d+):([A-Z]+)(\d+)")


# ---- small helpers ---------------------------------------------------------------------------
def _runs(numbers: list[int]) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    for n in sorted(numbers):
        if out and n == out[-1][1] + 1:
            out[-1] = (out[-1][0], n)
        else:
            out.append((n, n))
    return out


def _area(rng: str) -> int:
    m = _RANGE.fullmatch(rng)
    if not m:
        raise ValueError(f"bad range {rng!r}")
    cols = column_index_from_string(m.group(3)) - column_index_from_string(m.group(1)) + 1
    return cols * (int(m.group(4)) - int(m.group(2)) + 1)


def _pieces(rng: str) -> list[str]:
    """A range cut into row bands of at most MAX_CELLS cells."""
    if _area(rng) <= MAX_CELLS:
        return [rng]
    c1, r1, c2, r2 = _RANGE.fullmatch(rng).groups()
    step = max(1, MAX_CELLS // (column_index_from_string(c2) - column_index_from_string(c1) + 1))
    return [f"{c1}{a}:{c2}{min(a + step - 1, int(r2))}" for a in range(int(r1), int(r2) + 1, step)]


def _format_edits(sheet: str, ranges: list[str], fmt: dict) -> list[dict]:
    """formatCells edits, each with at most MAX_RANGES ranges and MAX_CELLS formatted cells."""
    out: list[dict] = []
    cur: list[str] = []
    area = 0
    for piece in (p for r in ranges for p in _pieces(r)):
        a = _area(piece)
        if cur and (len(cur) >= MAX_RANGES or area + a > MAX_CELLS):
            out.append({"kind": "formatCells", "sheet": sheet, "ranges": cur, "format": fmt})
            cur, area = [], 0
        cur.append(piece)
        area += a
    if cur:
        out.append({"kind": "formatCells", "sheet": sheet, "ranges": cur, "format": fmt})
    return out


def v3_cells(edit: dict) -> int:
    """Cells an edit touches against the update's cell limit: written cells, formatted cells and the
    source area of a copy (famref.edits.cells counts only the written ones)."""
    kind = edit["kind"]
    if kind == "writeCells":
        return sum(len(r) for r in edit["rows"])
    if kind == "formatCells":
        return sum(_area(r) for r in edit["ranges"])
    if kind == "copyCells":
        return _area(edit["range"])
    return 0


def _write_rows(sheet: str, row: int, col: int, rows: list[list]) -> list[dict]:
    """writeCells over a rectangle from (row, col), in pieces under the cell limit."""
    width = max(len(r) for r in rows)
    step = max(1, MAX_CELLS // width)
    return [{"kind": "writeCells", "sheet": sheet, "topLeft": f"{get_column_letter(col)}{row + i}",
             "rows": [list(r) for r in rows[i:i + step]]} for i in range(0, len(rows), step)]


NULL_RUN = 8   # a run of this many nulls ends a written span


def _spans(row: list) -> list[tuple[int, int]]:
    """Column spans (first, last) of the non-null cells of a row; a run of NULL_RUN nulls splits a span."""
    spans: list[list[int]] = []
    for i, v in enumerate(row):
        if v is None:
            continue
        if spans and i - spans[-1][1] - 1 < NULL_RUN:
            spans[-1][1] = i
        else:
            spans.append([i, i])
    return [(a, b) for a, b in spans]


def _write_sparse(sheet: str, row: int, col: int, rows: list[list]) -> list[dict]:
    """Like _write_rows for cells that are already blank: a row is written from its first to its last
    value, in separate pieces where a run of NULL_RUN nulls would be written; consecutive rows with the
    same pieces share one writeCells."""
    spans = [_spans(r) for r in rows]
    out: list[dict] = []
    i = 0
    while i < len(rows):
        j = i
        while j + 1 < len(rows) and spans[j + 1] == spans[i]:
            j += 1
        for a, b in spans[i]:
            out += _write_rows(sheet, row + i, col + a, [r[a:b + 1] for r in rows[i:j + 1]])
        i = j + 1
    return out


def _cut(edits: list[dict], max_ops: int | None = None) -> list[list[dict]]:
    """Split a page's edits, in order, into groups that each fit one update (and, given `max_ops`, that
    many API operations: see `api_ops`)."""
    groups: list[list[dict]] = []
    cur: list[dict] = []
    w = c = o = 0
    for e in edits:
        ew, ec, eo = weight(e), v3_cells(e), api_ops(e)
        if ew > MAX_EDITS or ec > MAX_CELLS or (max_ops and eo > max_ops):
            raise ValueError(f"edit too big for one update (weight {ew}, cells {ec}): {e['kind']}")
        if cur and (w + ew > MAX_EDITS or c + ec > MAX_CELLS or (max_ops and o + eo > max_ops)):
            groups.append(cur)
            cur, w, c, o = [], 0, 0, 0
        cur.append(e)
        w += ew
        c += ec
        o += eo
    if cur:
        groups.append(cur)
    return groups


def pack_groups(groups: list[list[dict]], max_ops: int | None = None) -> list[list[dict]]:
    """famref.edits.pack_groups with the V3 cell count: each group stays whole in one update. Given
    `max_ops`, an update also stays within that many API operations (`api_ops`)."""
    updates: list[list[dict]] = [[]]
    w = c = o = 0
    for g in groups:
        gw, gc, go = sum(map(weight, g)), sum(map(v3_cells, g)), sum(map(api_ops, g))
        if gw > MAX_EDITS or gc > MAX_CELLS or (max_ops and go > max_ops):
            raise ValueError(f"edits too big for one update (weight {gw}, cells {gc}, operations {go}): {g[0]}")
        if updates[-1] and (w + gw > MAX_EDITS or c + gc > MAX_CELLS or (max_ops and o + go > max_ops)):
            updates.append([])
            w = c = o = 0
        updates[-1].extend(g)
        w += gw
        c += gc
        o += go
    # the guide: a fit is the last edit of an update (it only needs its own sheet to be wide enough)
    return [[e for e in u if e["kind"] != "fitColumns"] + [e for e in u if e["kind"] == "fitColumns"] for u in updates]


def _blocks(rendered) -> list[dict]:
    """Per variant block: the rendered index of its heading, its store count and the codeless rows."""
    heads = [i for i, r in enumerate(rendered) if r.kind == "heading"]
    out = []
    for i in heads:
        stores = 0
        j = i + 1
        while rendered[j].kind != "op-header":
            stores += rendered[j].kind == "store"
            j += 1
        out.append({"head": i, "stores": stores, "model": rendered[i].index})
    return out


def dropped_rows(rows: list, rendered) -> list[int]:
    """Model indexes of the rows V3 does not show as operator rows: each block's first designer row when
    it has no operator code (its data moved into the heading)."""
    kept = {r.index for r in rendered if r.kind == "data"}
    return [i for i, p in enumerate(rows) if not p.heading and i not in kept]


# ---- the normal path: V2 page -> V3 page -----------------------------------------------------
def page_groups(sheet: str, rows: list, link: str, options: list, specs, source: str | None = None) -> list[list[dict]]:
    """The edit groups of one page that reads back exactly as its V2 rendering.

    Blocks go in from the bottom up (so the V2 row numbers of the blocks above stay valid), then the
    top rows, then every changed row's formats. Inserted rows are blank, so only their values are
    written. The Specifications label and option-name rows are written once per workbook, on the page
    that has `source=None`; every block of the workbook's other pages copies them from that page."""
    rendered = render_page_v3(rows, link, options, specs)
    width = len(rendered[0].cells)
    last = get_column_letter(width)
    blocks = _blocks(rendered)
    drops = dropped_rows(rows, rendered)
    starts = [b["model"] for b in blocks] + [len(rows)]
    edits: list[dict] = []
    for b in reversed(range(len(blocks))):
        info = blocks[b]
        lo, hi = starts[b], starts[b + 1]
        h = page_row_number(rows, lo, V2)          # the heading's V2 sheet row
        s = info["stores"]
        c = 6 + s                                  # rows between the heading and the old data rows
        i = info["head"]
        left = c
        while left:
            n = min(left, MAX_INSERT)
            edits.append({"kind": "insertRows", "sheet": sheet, "besideRow": h, "side": "below", "count": n})
            edits += _no_dropdown(sheet, h + 1, h + n)
            left -= n
        edits += _write_sparse(sheet, h, 2, [list(rendered[i].cells)[1:11]])
        edits += _write_sparse(sheet, h + 4, 1, [list(r.cells) for r in rendered[i + 4:i + 5 + s]])  # Real world, stores
        edits += _write_rows(sheet, h + 6 + s, 2, [list(rendered[i + 6 + s].cells)[1:11]])         # Operators header
        old = hi - lo - 1                           # the block's V2 data rows
        if old:
            edits += _write_rows(sheet, h + c + 1, 1, [[None]] * old)   # A is blank on operator rows
        for idx in sorted((x for x in drops if lo < x < hi), reverse=True):
            r = h + c + (idx - lo)
            edits.append({"kind": "deleteRows", "sheet": sheet, "rows": f"{r}:{r}"})
    edits.append({"kind": "insertRows", "sheet": sheet, "besideRow": 1, "side": "below", "count": 1})
    edits += _no_dropdown(sheet, 2, 2)
    edits += _write_rows(sheet, 3, 1, [list(V3_HEADER)])
    edits.append({"kind": "setSheetSettings", "sheet": sheet, "settings": {"lastFrozenRow": 3, "lastFrozenColumn": "A"}})
    # the page is final: the label and option-name rows are V3 rows 6 and 7. They go in (or are copied
    # in) before any edit that names columns past the page's width, so the page is wide enough by then.
    src_row = blocks[0]["head"] + 3
    targets = blocks
    if source is None:
        edits += _write_sparse(sheet, src_row, 1, [list(r.cells) for r in rendered[blocks[0]["head"] + 2:blocks[0]["head"] + 4]])
        targets = blocks[1:]
    elif width > V2_WIDTH:
        # widen the page with one real cell (the last option name); the copy below writes it again
        edits += _write_rows(sheet, src_row + 1, width, [[rendered[blocks[0]["head"] + 3].cells[width - 1]]])
    for t in targets:
        edits.append({"kind": "copyCells", "sheet": source or sheet, "range": f"A{src_row}:{last}{src_row + 1}",
                      "toSheet": sheet, "toTopLeft": f"A{t['head'] + 3}"})
    edits += _format_page(sheet, rendered, last)
    return _cut(edits)


def _no_dropdown(sheet: str, first: int, last: int) -> list[dict]:
    """A row inserted beside a V2 row takes its Confidence dropdown, and a dropdown cell refuses any text
    but its options: take H's control off the inserted rows before anything is written into them."""
    return _format_edits(sheet, [f"H{first}:H{last}"], {"cellControl": NO_CONTROL})


def _fit(sheet: str, last: str) -> list[dict]:
    """Fit the option columns (L..last); A-K keep the owner's widths."""
    if column_index_from_string(last) <= V2_WIDTH:
        return []
    return [{"kind": "fitColumns", "sheet": sheet, "columns": f"{FIRST_OPTION}:{last}"}]


def _format_page(sheet: str, rendered, last: str) -> list[dict]:
    """Formats of a converted page. V2 pages carry formats only in A-K, so plain rows are set there
    only (the inserted rows can inherit nothing further out); bold goes as far as the row's used
    width. Headings and operator rows keep theirs."""
    k = get_column_letter(V2_WIDTH)
    kind = lambda n: rendered[n - 1].kind
    rows = range(1, len(rendered) + 1)
    bold_k = [n for n in rows if kind(n) in BOLD and kind(n) not in BOLD_WIDE]
    bold_wide = [n for n in rows if kind(n) in BOLD_WIDE]
    plain = [n for n in rows if kind(n) in FORMATTED and kind(n) not in BOLD]
    names = [n for n in rows if kind(n) == "spec-names"]
    every = sorted(bold_k + bold_wide + plain)
    rng = lambda runs, end: [f"A{a}:{end}{b}" for a, b in _runs(runs)]
    return (_format_edits(sheet, rng(bold_k, k), {"font": {"bold": True}, "fillColor": NO_FILL})
            + _format_edits(sheet, rng(bold_wide, last), {"font": {"bold": True}, "fillColor": NO_FILL})
            + _format_edits(sheet, rng(plain, k), {"font": {"bold": False}, "fillColor": NO_FILL})
            + _format_edits(sheet, rng(names, last), {"alignment": {"wrap": "wrap"}})
            + _format_edits(sheet, [f"H{a}:H{b}" for a, b in _runs(every)], {"cellControl": NO_CONTROL})
            + _fit(sheet, last))


# ---- the full rewrite of one page ------------------------------------------------------------
def _dropdown_id(live: dict) -> str:
    drops = live.get("dropdowns") or []
    for d in drops:
        if any(str(r).startswith("H") for r in d.get("ranges", [])):
            return d["dropdownId"]
    if drops:
        return drops[0]["dropdownId"]
    raise ValueError("the live grid lists no dropdown: cannot set the Confidence dropdown")


KEEP_ROWS = 4          # a rewrite keeps rows 1-4 of the live page (row 4 holds the Confidence dropdown on H4)
DELETE_CHUNK = 16      # rows one deleteRows removes in a rewrite
MAX_API_OPS = 60       # API operations per update of a rewrite


def api_ops(edit: dict) -> int:
    """What the API counts an edit as: a copyCells is 1 + the rows it copies, a formatCells 2, the rest 1."""
    if edit["kind"] == "copyCells":
        m = _RANGE.fullmatch(edit["range"])
        return 1 + int(m.group(4)) - int(m.group(2)) + 1
    return 2 if edit["kind"] == "formatCells" else 1


def _write_cells(sheet: str, row: int, target: list, need: list[int]) -> list[dict]:
    """Write the cells `need` (column indexes) of one row to their `target` values: one writeCells per
    run of needed cells, runs joined across gaps of unneeded blanks while no run of NULL_RUN nulls forms.
    A needed cell whose target is None clears it; clearing never makes a null run of NULL_RUN or more."""
    segs: list[list[int]] = []
    trailing = 0                                   # nulls at the end of the open segment
    for j in need:
        if segs:
            gap = j - segs[-1][1] - 1
            run = trailing + gap + (1 if target[j] is None else 0)
            if run < NULL_RUN:
                segs[-1][1] = j
                trailing = run if target[j] is None else 0
                continue
        segs.append([j, j])
        trailing = 1 if target[j] is None else 0
    return [e for a, b in segs for e in _write_rows(sheet, row, a + 1, [target[a:b + 1]])]


def rewrite_groups(sheet: str, rows: list, link: str, options: list, specs, live: dict) -> list[list[dict]]:
    """Rewrite a page in place without wide rectangles of nulls. Rows 1-4 of the live page stay (row 4
    holds the dropdown on H4, so the dropdown survives); rows 5..(live height) are deleted, 16 at a time;
    rows 2-4 are written over A-K (cells past K that hold a value are cleared with short null writes);
    rows 5.. of the V3 grid go into the fresh rows sparsely, like `page_groups`. Then every row's formats are
    set explicitly. `live` is the page's readCells result."""
    dropdown = _dropdown_id(live)
    rendered = render_page_v3(rows, link, options, specs)
    live_rows = {int(k): v for k, v in live["rows"].items()}
    height = len(rendered)
    width = max(len(rendered[0].cells), max((len(v) for v in live_rows.values()), default=0))
    last = get_column_letter(width)              # the widest of the live page and the V3 rendering
    used = get_column_letter(len(rendered[0].cells))   # where the V3 rendering ends
    k = get_column_letter(V2_WIDTH)
    grid = [list(r.cells) + [None] * (width - len(r.cells)) for r in rendered]
    live_height = max(live_rows, default=0)    # the sheet is at least this long; the writes below grow it
    edits: list[dict] = []
    # H2:H3 never offer the dropdown (the header's H is text); H4 keeps it, so its id survives the deletes
    if live_height >= 2:
        edits += _no_dropdown(sheet, 2, min(3, live_height))
    row = KEEP_ROWS + 1
    while row <= live_height:                  # rows shift up after each delete: the same first row each time
        n = min(DELETE_CHUNK, live_height - row + 1)
        edits.append({"kind": "deleteRows", "sheet": sheet, "rows": f"{KEEP_ROWS + 1}:{KEEP_ROWS + n}"})
        live_height -= n
    # rows 1-4: row 1 changes only where it differs; rows 2-4 are written over A-K, and any other cell
    # of them that holds a value is cleared
    for n in range(1, min(KEEP_ROWS, height) + 1):
        have = list(live_rows.get(n, [])) + [None] * (width - len(live_rows.get(n, [])))
        if n == 1:
            need = [c for c in range(width) if have[c] != grid[0][c]]
        else:
            need = [c for c in range(width) if grid[n - 1][c] is not None or have[c] is not None]
        edits += _write_cells(sheet, n, grid[n - 1], need)
    edits += _write_sparse(sheet, KEEP_ROWS + 1, 1, grid[KEEP_ROWS:])
    kinds = [r.kind for r in rendered]
    pick = lambda pred: [n for n, kd in enumerate(kinds, 1) if pred(kd)]
    rng = lambda runs, end: [f"A{a}:{end}{b}" for a, b in _runs(runs)]
    h_rows = lambda ns: [f"H{a}:H{b}" for a, b in _runs(ns)]
    headings, data = pick(lambda kd: kd == "heading"), pick(lambda kd: kd == "data")
    bold_k = pick(lambda kd: kd in BOLD and kd not in BOLD_WIDE)
    bold_wide = pick(lambda kd: kd in BOLD_WIDE)
    others = pick(lambda kd: kd not in ("heading", "data"))
    names = pick(lambda kd: kd == "spec-names")
    # the old template may have formats anywhere: clear bold, fill and wrap over the whole live width first
    edits += _format_edits(sheet, [f"A1:{last}{height}"],
                           {"font": {"bold": False}, "fillColor": NO_FILL, "alignment": {"wrap": "overflow"}})
    edits += _format_edits(sheet, rng(headings, k), {"font": {"bold": True}, "fillColor": GRAY})
    edits += _format_edits(sheet, rng(bold_k, k), {"font": {"bold": True}, "fillColor": NO_FILL})
    edits += _format_edits(sheet, rng(bold_wide, used), {"font": {"bold": True}, "fillColor": NO_FILL})
    edits += _format_edits(sheet, rng(names, used), {"alignment": {"wrap": "wrap"}})
    edits += _format_edits(sheet, h_rows(others), {"cellControl": NO_CONTROL})
    edits += _format_edits(sheet, h_rows(headings + data), {"cellControl": {"kind": "dropdown", "dropdownId": dropdown}})
    edits.append({"kind": "setSheetSettings", "sheet": sheet, "settings": {"lastFrozenRow": 3, "lastFrozenColumn": "A"}})
    edits += _fit(sheet, used)               # a fit is the last edit of its update
    return _cut(edits, MAX_API_OPS)


def _norm(v):
    if isinstance(v, dict) and "markdown" in v:
        v = v["markdown"]
    return None if v in ("", None) else v


def _same(a, b) -> bool:
    a, b = _norm(a), _norm(b)
    return a == b or (a is not None and b is not None and str(a) == str(b))


def page_differences(rows: list, link: str, live: dict) -> list[str]:
    """The cells where a live readCells result differs from the page's V2 rendering (empty = same)."""
    want = [r.cells for r in render_page(rows, V2, link)]
    got = {int(k): v for k, v in live["rows"].items()}
    out = []
    for n in range(1, max(len(want), max(got, default=0)) + 1):
        w = list(want[n - 1]) if n <= len(want) else []
        g = list(got.get(n, []))
        for c in range(max(len(w), len(g))):
            if not _same(w[c] if c < len(w) else None, g[c] if c < len(g) else None):
                out.append(f"row {n}, column {get_column_letter(c + 1)}: live {g[c] if c < len(g) else None!r}, "
                           f"expected {w[c] if c < len(w) else None!r}")
    return out


# ---- the workbooks ---------------------------------------------------------------------------
def workbook_options(book, data: SpecData) -> list[tuple[str, str]]:
    """The workbook's option list: its stores in page order."""
    stores: list[str] = []
    for rows in book.pages.values():
        stores += [s for s in block_stores(rows) if s not in stores]
    return option_list(stores, data)


def _groups(live, data: SpecData, root: Path, rewrite: dict, leave) -> dict[str, list[list[dict]]]:
    unknown = [k for k in (*rewrite, *leave) if k[0] not in load_workbooks(root)]
    if unknown:
        raise ValueError(f"unknown workbook in {unknown}")
    out: dict[str, list[list[dict]]] = {}
    for n, w in load_workbooks(root).items():
        book = live.books[w["tab"]]
        link = page_link(w)
        options = workbook_options(book, data)

        def specs(block, options=options):
            return spec_rows(block_stores(block), options, data)

        for key in (*rewrite, *leave):
            if key[0] == n and key[1] not in book.pages:
                raise ValueError(f"{w['tab']}: no page {key[1]!r}")
        groups: list[list[dict]] = []
        # a rewritten page goes first: if its shapes are refused, nothing else of the workbook was sent
        for sheet, rows in book.pages.items():
            if (n, sheet) in rewrite and (n, sheet) not in leave:
                groups += rewrite_groups(sheet, rows, link, options, specs, rewrite[(n, sheet)])
        source = None   # the first converted page holds the label and option-name rows
        for sheet, rows in book.pages.items():
            if (n, sheet) in leave or (n, sheet) in rewrite:
                continue
            groups += page_groups(sheet, rows, link, options, specs, source)
            source = source or sheet
        out[n] = groups
    return out


def migration_edits(live, data: SpecData | None = None, root: Path = ROOT, rewrite: dict | None = None,
                    leave=frozenset()) -> dict[str, list[dict]]:
    """Workbook number -> its edits in order. `rewrite` maps (workbook number, sheet) to the live readCells
    result of a page written over in full; pages in `leave` get no edits."""
    gs = _groups(live, data or load_spec_data(root), root, rewrite or {}, set(leave))
    return {n: [e for g in groups for e in g] for n, groups in gs.items()}


def migration_files(live, data: SpecData | None = None, root: Path = ROOT, rewrite: dict | None = None,
                    leave=frozenset(), bases: dict | None = None) -> dict[str, list[list[dict]]]:
    """File name (carrying the base revision) -> the packed updates, in the order they are sent."""
    bases = {**BASES, **(bases or {})}
    gs = _groups(live, data or load_spec_data(root), root, rewrite or {}, set(leave))
    # a workbook with a rewritten page is packed within the API's operation limit too (its senders copy by hand)
    rewritten = {n for n, _ in (rewrite or {})}
    return {f"{n}.base{bases[n]}.json": pack_groups(groups, MAX_API_OPS if n in rewritten else None)
            for n, groups in gs.items()}


# ---- the live check: every page of a downloaded workbook against its V2 rendering ------------
def check_live(live, root: Path, files: dict[str, dict], rewrite_keys=(), leave=()) -> tuple[dict, set, dict]:
    """Compare every page of each workbook in `files` (workbook number -> {sheet: readCells result})
    with its V2 rendering. Returns (rewrite, leave, differences): `rewrite` maps each page of
    `rewrite_keys` to its live result from the file; `leave` is `leave` plus every page that differs;
    `differences` maps those pages to their cell differences. A page missing from the file is an
    error."""
    for key in rewrite_keys:
        if key[0] not in files:
            raise ValueError(f"--rewrite {key[0]} {key[1]}: needs --live {key[0]}=FILE")
    rewrite: dict = {}
    left = set(leave)
    differences: dict = {}
    for n, pages in files.items():
        w = load_workbooks(root).get(n)
        if w is None:
            raise ValueError(f"unknown workbook {n!r}")
        book = live.books[w["tab"]]
        link = page_link(w)
        for sheet, rows in book.pages.items():
            if sheet not in pages:
                raise ValueError(f"{w['tab']}: page {sheet!r} is missing from the live file")
            if (n, sheet) in rewrite_keys:
                rewrite[(n, sheet)] = pages[sheet]
                continue
            diffs = page_differences(rows, link, pages[sheet])
            if diffs:
                differences[(n, sheet)] = diffs
                left.add((n, sheet))
    return rewrite, left, differences


# ---- the cells a full rewrite overwrites -----------------------------------------------------
def _decode(v):
    return v[1:] if isinstance(v, str) and v.startswith("'") else v


def _spec_row_numbers(live_rows: dict[int, list]) -> set[int]:
    """Rows of the live page's Specifications tables: the label row (a "Specifications" cell in A-C,
    the owner may have shifted the table), the option-name row after it and the store rows under a
    "Real world" row. The Real world row itself holds the owner's values."""
    out: set[int] = set()
    state = None
    head = lambda row: [_norm(v) for v in row[:3]]
    for n in sorted(live_rows):
        row = live_rows[n]
        if all(_norm(v) is None for v in row):
            state = None if state == "stores" else state
            continue
        if "Specifications" in head(row):
            out.add(n)
            state = "label"
        elif state == "label":
            out.add(n)           # the option-name row
            state = "names"
        elif "Real world" in head(row):
            state = "stores"
        elif state == "stores":
            if head(row)[0] is None:
                state = None
            else:
                out.add(n)
    return out


def overwritten_cells(sheet: str, rows: list, link: str, options: list, specs, live: dict) -> list[tuple[str, object, object, str]]:
    """(A1 cell, live value, new value, kind) for every live cell whose value the full rewrite changes
    or clears. kind is "specifications" for the live Specifications table's label, option-name and store
    rows (the approved replacements) and "owner" for every other cell: the heading, operator rows,
    notes and any Real world values. Compared as `page_differences` compares; the new value is shown the
    way a read returns it (text without its leading apostrophe)."""
    rendered = render_page_v3(rows, link, options, specs)
    want = {n: list(r.cells) for n, r in enumerate(rendered, 1)}
    got = {int(k): v for k, v in live["rows"].items()}
    spec = _spec_row_numbers(got)
    out = []
    for n in sorted(got):
        w = want.get(n, [])
        for c, v in enumerate(got[n]):
            if _norm(v) is None:
                continue
            new = _decode(w[c]) if c < len(w) else None
            if not _same(v, new):
                out.append((f"{get_column_letter(c + 1)}{n}", v, new, "specifications" if n in spec else "owner"))
    return out


def rewrite_overwrites(live, data: SpecData, root: Path, rewrite: dict) -> dict[tuple[str, str], list]:
    out = {}
    for (n, sheet), page in rewrite.items():
        w = load_workbooks(root)[n]
        book = live.books[w["tab"]]
        options = workbook_options(book, data)
        out[(n, sheet)] = overwritten_cells(
            sheet, book.pages[sheet], page_link(w), options,
            lambda block, options=options: spec_rows(block_stores(block), options, data), page)
    return out


# ---- summary and build -----------------------------------------------------------------------
def _workbook_stats(book, data: SpecData, options, link, left) -> dict:
    """Numbers over the pages that get edits (converted and rewritten); the folded designer rows are
    named by their live V2 sheet row."""
    blocks = store_rows = 0
    lost: list[str] = []
    not_found: list[str] = []
    dups: dict[str, str] = {}
    for sheet, rows in book.pages.items():
        blocks += sum(p.heading for p in rows)
        if sheet in left:
            continue
        for s in dict.fromkeys(block_stores(rows)):
            got = spec_rows([s], options, data)
            if got[0].source == "not found" and s not in not_found:
                not_found.append(s)
            elif len(got) > 1:
                state = ("copy unconfirmed" if any("copy unconfirmed" in g.marker for g in got) else
                         "marker on the winning copy" if any(g.marker for g in got) else "no ALM marker")
                dups.setdefault(s, f"{len(got)} copies, {state}")
        rendered = render_page_v3(rows, link, options, lambda block: spec_rows(block_stores(block), options, data))
        store_rows += sum(r.kind == "store" for r in rendered)
        for i in dropped_rows(rows, rendered):
            lost.append(f"{sheet} row {page_row_number(rows, i, V2)} ({rows[i].designation})")
    return {"blocks": blocks, "store_rows": store_rows, "not_found": not_found, "dups": dups, "lost": lost}


def _nulls(update: list[dict]) -> int:
    return sum(v is None for e in update if e["kind"] == "writeCells" for r in e["rows"] for v in r)


def _show(v) -> str:
    text = repr(_norm(v))
    return text if len(text) <= 80 else text[:77] + "..."


def summary_markdown(live, data: SpecData, root: Path, files: dict[str, list[list[dict]]], bases: dict,
                     rewrite: dict, leave, differences: dict | None = None, overwrites: dict | None = None) -> str:
    differences = differences or {}
    overwrites = overwrites if overwrites is not None else rewrite_overwrites(live, data, root, rewrite)
    sizes = {name: len(json.dumps(u, ensure_ascii=False)) for name, u in files.items()}
    total_updates = sum(len(u) for u in files.values())
    lines = ["# Layout V3 migration", "",
             "Built with: `python3 -m famref.migrate_v3 build`", "",
             "Each file holds one workbook's updates, in the order they are sent. The first update of each file "
             "uses the base revision in its name; update k uses base + k - 1. The Glossary sheets and the master "
             "list get no edit. The Specifications label and option-name rows are written once per page and copied "
             "(copyCells) for every other block of the workbook, across sheets. Rows that were just inserted are blank, so only their values are written. "
             "Row numbers below are rows of the live sheet as it is today (layout V2).", "",
             f"Total: {len(files)} files, {total_updates} updates, {sum(sizes.values())} characters of JSON "
             f"({sum(sizes.values()) / 1e6:.1f} MB), {sum(len(u) for us in files.values() for u in us)} edits, "
             f"{sum(_nulls(u) for us in files.values() for u in us)} null cells written.", ""]
    for n, w in load_workbooks(root).items():
        book = live.books[w["tab"]]
        name = f"{n}.base{bases[n]}.json"
        updates = files[name]
        options = workbook_options(book, data)
        rewritten = sorted(s for (k, s) in rewrite if k == n)
        left = {s for (k, s) in leave if k == n}
        st = _workbook_stats(book, data, options, page_link(w), left)
        copies = sum(e["kind"] == "copyCells" for u in updates for e in u)
        lines += [f"## {n} {w['tab']}", "",
                  f"- File: `{name}`: {len(updates)} updates, {sum(len(u) for u in updates)} edits, "
                  f"{sizes[name]} characters of JSON, base revision {bases[n]}, "
                  f"expected final revision {bases[n] + len(updates)}",
                  f"- Pages: {len(book.pages)} ({len(book.pages) - len(left) - len(rewritten)} converted, "
                  f"{len(rewritten)} rewritten in full, {len(left)} left alone)",
                  f"- Variant blocks: {st['blocks']}; option columns: {len(options)}",
                  f"- Store rows: {st['store_rows']}",
                  f"- copyCells edits: {copies}; null cells written: {sum(_nulls(u) for u in updates)}",
                  f"- Stores not found in any source ({len(st['not_found'])}): " + (", ".join(st["not_found"]) or "none"),
                  f"- Stores with several source files ({len(st['dups'])}): "
                  + ("; ".join(f"{s} ({v})" for s, v in st["dups"].items()) or "none"),
                  f"- Each block's first designer row, when it has no operator code, moves into the heading and is deleted "
                  f"(country to B, local designation to D, dates to E-G, confidence to H, basis to J, sources to K, "
                  f"stores to the store rows) ({len(st['lost'])}): "
                  + ("; ".join(st["lost"]) or "none"),
                  f"- Rewritten in full: " + (", ".join(rewritten) or "none"),
                  f"- Left alone (live page differs from its V2 rendering, or left by hand): "
                  + (", ".join(sorted(left)) or "none"), ""]
        for sheet in rewritten:
            cells_ = overwrites[(n, sheet)]
            owner = [c for c in cells_ if c[3] == "owner"]
            spec = [c for c in cells_ if c[3] == "specifications"]
            lines += [f"### {sheet}: cells the full rewrite overwrites", "",
                      f"{len(owner)} owner cells (the owner approves these before the send), "
                      f"{len(spec)} Specifications cells (the approved replacements: label and option-name rows, store rows).", ""]
            lines += [f"- owner {c[0]}: live {_show(c[1])}, new {_show(c[2])}" for c in owner]
            lines += [f"- specifications {c[0]}: live {_show(c[1])}, new {_show(c[2])}" for c in spec]
            lines.append("")
        for sheet in sorted(left):
            diffs = differences.get((n, sheet))
            lines += [f"### {sheet}: left alone", ""]
            lines += [f"- {d}" for d in diffs] if diffs else ["- left by hand (--leave)"]
            lines.append("")
    return "\n".join(lines)


def build(live, data: SpecData | None = None, root: Path = ROOT, out: Path = OUT, bases: dict | None = None,
          rewrite: dict | None = None, leave=frozenset(), differences: dict | None = None) -> dict[str, list[list[dict]]]:
    data = data or load_spec_data(root)
    bases = {**BASES, **(bases or {})}
    rewrite = rewrite or {}
    files = migration_files(live, data, root, rewrite, leave, bases)
    out.mkdir(parents=True, exist_ok=True)
    for old in [*out.glob("*.json"), out / "SUMMARY.md"]:
        old.unlink(missing_ok=True)
    for name, updates in files.items():
        (out / name).write_text(json.dumps(updates, ensure_ascii=False), encoding="utf-8")
    (out / "SUMMARY.md").write_text(summary_markdown(live, data, root, files, bases, rewrite, set(leave), differences),
                                    encoding="utf-8")
    plan = {n: {"converted": [], "rewritten": [], "left": []} for n in load_workbooks(root)}
    for n, w in load_workbooks(root).items():
        for sheet in live.books[w["tab"]].pages:
            kind = "left" if (n, sheet) in leave else "rewritten" if (n, sheet) in rewrite else "converted"
            plan[n][kind].append(sheet)
    (out / PLAN_FILE).write_text(json.dumps(plan, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return files


USAGE = ("usage: python3 -m famref.migrate_v3 build [--out DIR] [--live NN=FILE ...] [--base NN=REV ...] "
         "[--leave NN SHEET ...] [--rewrite NN SHEET ...]\n"
         "  --live NN=FILE: an .xlsx download of workbook NN or a JSON object {sheet name: readCells result}; "
         "every page is compared with its V2 rendering and a page that differs is left alone.\n"
         "  --base NN=REV needs --live NN=FILE. --rewrite NN SHEET takes the page's live grid from the --live file.")


def main(argv: list[str], root: Path = ROOT, out: Path = OUT) -> int:
    if not argv or argv[0] != "build":
        print(USAGE, file=sys.stderr)
        return 2
    args = argv[1:]
    bases: dict[str, int] = {}
    live_paths: dict[str, str] = {}
    rewrite_keys: set[tuple[str, str]] = set()
    leave: set[tuple[str, str]] = set()
    try:
        while args:
            a = args.pop(0)
            if a == "--out":
                out = Path(args.pop(0))
            elif a == "--base":
                n, _, rev = args.pop(0).partition("=")
                if n not in BASES or not rev.isdigit():
                    raise ValueError(f"bad --base {n}={rev}")
                bases[n] = int(rev)
            elif a == "--live":
                n, _, path = args.pop(0).partition("=")
                if n not in BASES or not path:
                    raise ValueError(f"bad --live {n}={path}")
                live_paths[n] = path
            elif a == "--leave":
                leave.add((args.pop(0), args.pop(0)))
            elif a == "--rewrite":
                rewrite_keys.add((args.pop(0), args.pop(0)))
            else:
                raise ValueError(f"unknown argument {a!r}")
        for n in bases:
            if n not in live_paths:
                raise ValueError(f"--base {n}=REV needs --live {n}=FILE: a revision is only valid for the workbook read at it")
        for n, sheet in rewrite_keys:
            if n not in live_paths:
                raise ValueError(f"--rewrite {n} {sheet} needs --live {n}=FILE")
        from famref.livefile import load_live_file

        files = {n: load_live_file(p) for n, p in live_paths.items()}
    except (ValueError, IndexError, OSError) as e:
        print(f"{e}\n{USAGE}", file=sys.stderr)
        return 2
    from famref.round5 import live_after_round5

    model = live_after_round5(root)
    data = load_spec_data(root)
    try:
        rewrite, left, differences = check_live(model, root, files, rewrite_keys, leave)
        built = build(model, data, root, out, bases, rewrite, left, differences)
    except ValueError as e:
        print(f"{e}\n{USAGE}", file=sys.stderr)
        return 2
    for name, updates in built.items():
        print(f"{name}: {len(updates)} updates, {sum(len(u) for u in updates)} edits")
    for (n, sheet), cells_ in rewrite_overwrites(model, data, root, rewrite).items():
        print(f"{n} {sheet}: the rewrite overwrites {sum(c[3] == 'owner' for c in cells_)} owner cells "
              f"(listed in SUMMARY.md) and {sum(c[3] == 'specifications' for c in cells_)} Specifications cells")
    for (n, sheet), diffs in sorted(differences.items()):
        print(f"{n} {sheet}: left alone, {len(diffs)} differences from its V2 rendering")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
