"""Edits for later refreshes and research rounds, against the live sheets in layout V3 (famref.layout).

The live page is read first (famref.pageparse) and edited around rows the tool does not recognize:

- `refresh_edits` brings a page's Specifications tables up to date with the game and mod files
  (famref.specs): store rows are rewritten, new sources get rows, new options get columns.
- `round_edits` writes a research round's heading and operator rows, cell by cell, and lists a cell
  the owner changed since the tool last wrote it as a conflict instead of overwriting it.

Both work bottom-up, so every row number in an edit holds when the edits are applied in order.
Nothing here is sent. `round2_outputs` and `outputs_v2.layout_outputs` refuse a V3 live state.
"""
from __future__ import annotations

import dataclasses
import json
import re
from pathlib import Path

from openpyxl.utils import get_column_letter

from famref.layout import V3, Layout, render_page_v3
from famref.migrate_v3 import MAX_INSERT, NO_CONTROL, NO_FILL, V2_WIDTH, _format_edits, _write_rows, _write_sparse
from famref.pageparse import Block, ParsedPage, cell, parse_v3
from famref.round3 import LiveState
from famref.sheetsim import live_grid
from famref.specs import SpecData, bare_source, spec_rows

NOT_FOUND = "not found"
OPERATOR_COLUMNS = range(1, 11)     # B..K of a heading or operator row
FIRST_OPTION_COLUMN = 3             # D
STORES_IN_GAME = 8                  # I of an operator row
_TOOL_MARKER = re.compile(r"✓ .*aircraft.*|not found")


@dataclasses.dataclass
class V3LiveState(LiveState):
    """The live state after the V3 migration: pages in layout V3."""
    layout: Layout = V3


# ---- cells -----------------------------------------------------------------------------------
def decode_cell(v):
    """A cell as a live read returns it: text without its leading apostrophe."""
    return v[1:] if isinstance(v, str) and v.startswith("'") else v


def _norm(v):
    if isinstance(v, dict) and "markdown" in v:
        v = v["markdown"]
    return None if v in ("", None) else v


def _same(a, b) -> bool:
    a, b = _norm(a), _norm(b)
    return a == b or (a is not None and b is not None and str(a) == str(b))


def _a1(col: int, row: int) -> str:
    return f"{get_column_letter(col + 1)}{row}"


def _writes(sheet: str, changes: dict[int, dict[int, object]]) -> list[dict]:
    """writeCells for {row: {column: value}}: contiguous runs of changed cells, and rows below each
    other with the same run in one edit."""
    runs: list[tuple[int, int, int, list]] = []
    for row in sorted(changes):
        cols = sorted(changes[row])
        i = 0
        while i < len(cols):
            j = i
            while j + 1 < len(cols) and cols[j + 1] == cols[j] + 1:
                j += 1
            runs.append((row, cols[i], cols[j], [changes[row][c] for c in cols[i:j + 1]]))
            i = j + 1
    out: list[dict] = []
    k = 0
    while k < len(runs):
        row, c0, c1, _ = runs[k]
        m = k
        while m + 1 < len(runs) and runs[m + 1][:3] == (runs[m][0] + 1, c0, c1):
            m += 1
        out += _write_rows(sheet, row, c0 + 1, [runs[n][3] for n in range(k, m + 1)])
        k = m + 1
    return out


def _insert(sheet: str, anchor: int, count: int) -> list[dict]:
    """insertRows below `anchor`, in pieces of at most MAX_INSERT rows (the update's weight limit)."""
    out = []
    while count:
        n = min(count, MAX_INSERT)
        out.append({"kind": "insertRows", "sheet": sheet, "besideRow": anchor, "side": "below", "count": n})
        count -= n
    return out


def _plain_rows(sheet: str, first: int, last: int, width: int, dropdown: str | None) -> list[dict]:
    """Explicit formats for inserted rows first..last: plain, no fill, over A-K (V2 pages carry formats
    nowhere else); the Confidence dropdown on H when `dropdown` is given, no control otherwise."""
    rng = [f"A{first}:{get_column_letter(min(width, V2_WIDTH))}{last}"]
    control = {"kind": "dropdown", "dropdownId": dropdown} if dropdown else NO_CONTROL
    return (_format_edits(sheet, rng, {"font": {"bold": False}, "fillColor": NO_FILL})
            + _format_edits(sheet, [f"H{first}:H{last}"], {"cellControl": control}))


# ---- the last-written file -------------------------------------------------------------------
def write_last_written(path, grids: dict[str, list]) -> None:
    """{sheet: grid} as out/applied/v3_state/NN.json: per sheet "rows" (a readCells result's rows) and
    "formats" (one record per row), values as they read back."""
    data = {sheet: {"rows": {str(n): list(c) for n, (_f, c) in enumerate(g, 1)},
                    "formats": {str(n): dict(f) for n, (f, _c) in enumerate(g, 1)}}
            for sheet, g in grids.items()}
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def read_last_written(path) -> dict[str, list]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {sheet: live_grid({"rows": v["rows"]}, v["formats"]) for sheet, v in data.items()}


# ---- Specifications refresh ------------------------------------------------------------------
def _live_columns(block: Block, grid: list, options: list) -> tuple[list[tuple], int]:
    """The block's columns, live ones first in their live order, then the options that are new:
    (index into `options` or None, group, key). Also the number of live columns."""
    names = list(grid[block.names - 1][1][FIRST_OPTION_COLUMN:])
    while names and cell(names, len(names) - 1) is None:
        names.pop()
    labels = grid[block.spec_label - 1][1]
    by_pair = {o: i for i, o in enumerate(options)}
    by_key: dict = {}
    for i, (_g, k) in enumerate(options):
        by_key.setdefault(k, i)
    cols: list[tuple] = []
    group = None
    for j, key in enumerate(names):
        key = _norm(key)
        group = _norm(cell(labels, FIRST_OPTION_COLUMN + j)) or group
        opt = by_pair.get((group, key), by_key.get(key)) if key is not None else None
        cols.append((opt, group, key))
    present = {c[0] for c in cols if c[0] is not None}
    live = len(cols)
    cols += [(i, g, k) for i, (g, k) in enumerate(options) if i not in present]
    return cols, live


def _values(cols: list[tuple], values: tuple) -> list:
    return [values[opt] if opt is not None else None for opt, _g, _k in cols]


def _tool_text(v) -> bool:
    """Column C text the tool wrote: blank, a "Used by ALM" marker or "not found"."""
    v = _norm(v)
    return v is None or bool(_TOOL_MARKER.fullmatch(str(v)))


def _key(store) -> str:
    return str(store).strip().lower()


def _pairs(grid: list, block: Block | None) -> set[tuple[str, str]]:
    """(store, bare source) of a block's store rows; a row with no source counts as "not found"."""
    out = set()
    for n in (block.stores if block else []):
        store, source = cell(grid[n - 1][1], 0), cell(grid[n - 1][1], 1)
        out.add((_key(store), bare_source(str(source)) if source else NOT_FOUND))
    return out


def refresh_edits(sheet: str, parsed: ParsedPage, grid: list, options: list, data: SpecData,
                  *, last_written: list) -> tuple[list[dict], list[str]]:
    """The edits that bring each block's Specifications table up to date with the files, and note lines.

    A store row is matched to its file by (store id, bare source name), the id compared without regard
    to case, the bare name being B without the alias suffixes the tool adds. A matched row gets its B
    rewritten to the current label, C to the current marker when C holds tool text (blank, a marker or
    "not found"; other C text stays) and D onward from the files, including stores typed in by hand.
    A row whose source file is gone gets C = "not found" (tool text only) and keeps its values; the
    marker comes back with the file. A store with no file anywhere gets B = "not found" when B is blank
    and no value cells. A (store, source) pair that is on neither the live page nor `last_written` is
    inserted below the block's last store row; a pair `last_written` has and the page lacks is a note
    line and is not restored. Stores named in the block's operator rows (Store(s) in game) that have no
    store row and are not in `last_written` get rows too. A new option is appended as a column after the
    block's live columns (live columns never move, so the Real world row stays under its keys). Only
    cells whose live value differs are written. The Real world row, heading, operator and unknown rows
    are never edited."""
    names = {b.designation for b in parsed.blocks}
    before = parse_v3(sheet, last_written, names)
    old_block: dict[str, Block] = {}
    for b in before.blocks:
        old_block.setdefault(b.designation, b)
    cache: dict[str, list] = {}

    def sources(store: str) -> list:
        key = _key(store)
        if key not in cache:
            cache[key] = spec_rows([key], options, data)
        return cache[key]

    def has_files(wanted: list) -> bool:
        return not (len(wanted) == 1 and wanted[0].source == NOT_FOUND)

    edits: list[dict] = []
    notes: list[str] = []
    for block in reversed(parsed.blocks):
        old = old_block.get(block.designation)
        old_pairs = _pairs(last_written, old)
        cols, live_cols = _live_columns(block, grid, options)
        width = max(11, FIRST_OPTION_COLUMN + len(cols))
        changes: dict[int, dict[int, object]] = {}

        def put(row: int, col: int, new, decoded=None) -> None:
            if not _same(cell(grid[row - 1][1], col), decode_cell(new) if decoded is None else decoded):
                changes.setdefault(row, {})[col] = new

        for j in range(live_cols, len(cols)):
            _opt, group, key = cols[j]
            put(block.names, FIRST_OPTION_COLUMN + j, key)
            if j == 0 or cols[j - 1][1] != group:
                put(block.spec_label, FIRST_OPTION_COLUMN + j, group)
        used: dict[str, set] = {}
        live_pairs = _pairs(grid, block)
        live_stores: dict[str, str] = {}
        for n in block.stores:
            store, source, marker = (cell(grid[n - 1][1], i) for i in (0, 1, 2))
            key = _key(store)
            live_stores.setdefault(key, str(store))
            wanted = sources(key)
            if not has_files(wanted):
                # no file anywhere: no value cell is written. A blank B becomes "not found"; a B that
                # still names a source means that source's file is gone
                if source is None:
                    put(n, 1, NOT_FOUND)
                if _tool_text(marker):
                    put(n, 2, NOT_FOUND if source not in (None, NOT_FOUND) else wanted[0].marker or None)
                continue
            bare = bare_source(str(source)) if source else NOT_FOUND
            taken = used.setdefault(key, set())
            if bare == NOT_FOUND:     # the placeholder (or a blank B) counts as a row with no source yet
                target = next((w for w in wanted if bare_source(w.source) not in taken
                               and (key, bare_source(w.source)) not in live_pairs), wanted[0])
            else:
                target = next((w for w in wanted if bare_source(w.source) == bare and bare not in taken), None)
                if target is None:
                    if _tool_text(marker):
                        put(n, 2, NOT_FOUND)     # the file is gone: the values stay
                    continue
            taken.add(bare_source(target.source))
            put(n, 1, target.source)
            if _tool_text(marker):
                put(n, 2, target.marker or None)
            for j, v in enumerate(_values(cols, target.values)):
                put(n, FIRST_OPTION_COLUMN + j, v)
        edits += _writes(sheet, changes)

        # store rows to add: sources new to the page and the files, and stores only named in the operator rows
        new_rows = []
        everywhere = dict.fromkeys([*live_stores, *(k for k, _b in sorted(old_pairs))])
        for key in everywhere:
            wanted = sources(key)
            if not has_files(wanted):
                continue
            for w in wanted:
                pair = (key, bare_source(w.source))
                if pair in live_pairs or pair[1] in used.get(key, set()):
                    continue
                if pair in old_pairs:
                    notes.append(f"{sheet}: block {block.designation!r}: the row {key} / {w.source} was written "
                                 f"last time and is gone from the page; it was not added back")
                else:
                    new_rows.append([live_stores.get(key, key), w.source, w.marker or None, *_values(cols, w.values)])
        known = set(everywhere) | {k for k, _b in old_pairs}
        for n in block.operators:
            for raw in str(cell(grid[n - 1][1], STORES_IN_GAME) or "").split(","):
                key = _key(raw)
                if key and key not in known:
                    known.add(key)
                    new_rows += [[w.store, w.source, w.marker or None, *_values(cols, w.values)]
                                 for w in sources(key)]
        if new_rows:
            anchor = block.stores[-1] if block.stores else block.real_world
            first, last = anchor + 1, anchor + len(new_rows)
            edits += _insert(sheet, anchor, len(new_rows))
            edits += _write_sparse(sheet, first, 1, new_rows)
            edits += _plain_rows(sheet, first, last, width, None)
        if live_cols < len(cols):     # the new columns' label and option-name cells: bold, names wrapped
            a, z = (get_column_letter(FIRST_OPTION_COLUMN + live_cols + 1), get_column_letter(FIRST_OPTION_COLUMN + len(cols)))
            rows_ = [block.spec_label, block.names]
            edits += _format_edits(sheet, [f"{a}{r}:{z}{r}" for r in rows_], {"font": {"bold": True}, "fillColor": NO_FILL})
            edits += _format_edits(sheet, [f"{a}{block.names}:{z}{block.names}"], {"alignment": {"wrap": "wrap"}})
    return edits, notes


# ---- research rounds -------------------------------------------------------------------------
def _targets(new_rows: list) -> list[tuple[str, tuple, list[tuple]]]:
    """(designation, heading cells, operator-row cells) of each block, as render_page_v3 shows them."""
    out: list[tuple[str, tuple, list]] = []
    for r in render_page_v3(new_rows, "-", [], lambda block: []):
        if r.kind == "heading":
            out.append((r.cells[0], r.cells, []))
        elif r.kind == "data":
            out[-1][2].append(r.cells)
    return out


def _by_code(grid: list, rows: list[int]) -> dict:
    out: dict = {}
    for n in rows:
        out.setdefault(_norm(cell(grid[n - 1][1], 1)), []).append(n)
    return out


def round_edits(sheet: str, parsed: ParsedPage, grid: list, new_rows: list, *, last_written: list,
                dropdown: str | None = None) -> tuple[list[dict], list[str]]:
    """The edits that bring each block's heading and operator rows to `new_rows`, and the conflict lines.

    Blocks are matched by designation, operator rows by code (rows without a code in order). A target
    cell is written only when it is not blank and differs from the live cell; a live cell that also
    differs from `last_written` (the grid the tool sent last) is a conflict line and is not written.
    Nothing is cleared and no row is deleted. A code with no live row is inserted after the block's
    last operator row, with explicit formats and the Confidence dropdown `dropdown` on H, unless the
    tool wrote that code in this block last time (the owner deleted or re-coded the row) or a row the
    tool does not know holds it in column B: those are conflict lines."""
    targets = _targets(new_rows)
    names = {t[0] for t in targets} | {b.designation for b in parsed.blocks}
    before = parse_v3(sheet, last_written, names)
    live_block = {}
    for b in parsed.blocks:
        live_block.setdefault(b.designation, b)
    old_block = {}
    for b in before.blocks:
        old_block.setdefault(b.designation, b)
    conflicts: list[str] = []
    plans = []
    for designation, heading, ops in targets:
        block = live_block.get(designation)
        if block is None:
            conflicts.append(f"{sheet}: no block {designation!r} on the page; its rows were not written")
            continue
        old = old_block.get(designation)
        changes: dict[int, dict[int, object]] = {}

        def merge(row: int, wanted: tuple, old_row: int | None) -> None:
            live_cells = grid[row - 1][1]
            old_cells = last_written[old_row - 1][1] if old_row else ()
            for col in (c for c in OPERATOR_COLUMNS if _norm(wanted[c]) is not None):
                live = cell(live_cells, col)
                if _same(live, wanted[col]):
                    continue
                if _same(live, cell(old_cells, col)):
                    changes.setdefault(row, {})[col] = wanted[col]
                else:
                    conflicts.append(f"{sheet}!{_a1(col, row)}: live {_norm(live)!r}, last written "
                                     f"{_norm(cell(old_cells, col))!r}, wanted {_norm(wanted[col])!r}")

        merge(block.heading, heading, old.heading if old else None)
        live_ops = _by_code(grid, block.operators)
        stray = _by_code(grid, block.extra)
        old_ops = _by_code(last_written, old.operators) if old else {}
        wanted_ops: dict = {}
        for w in ops:
            wanted_ops.setdefault(_norm(w[1]), []).append(w)
        added: list[tuple] = []
        for code, ws in wanted_ops.items():
            rows_here, rows_old = live_ops.get(code, []), old_ops.get(code, [])
            if code is None and len(rows_here) != len(ws):
                conflicts.append(f"{sheet}: block {designation!r} has {len(rows_here)} operator rows without a "
                                 f"code, the page wants {len(ws)}; they were not written")
                continue
            for i, w in enumerate(ws):
                if i < len(rows_here):
                    merge(rows_here[i], w, rows_old[i] if i < len(rows_old) else None)
                elif i < len(rows_old):
                    conflicts.append(f"{sheet}: block {designation!r}: operator {code!r} was written last time "
                                     f"and has no row now (deleted or re-coded since the last write); not restored")
                elif code in stray:
                    conflicts.append(f"{sheet}: block {designation!r}: operator {code!r} is in row "
                                     f"{stray[code][0]}, which the tool does not know; not inserted")
                else:
                    added.append(w)
        plans.append((block, changes, added))
    edits: list[dict] = []
    for block, changes, added in sorted(plans, key=lambda p: -p[0].heading):
        edits += _writes(sheet, changes)
        if added:
            if not dropdown:
                raise ValueError(f"{sheet}: block {block.designation!r} gets new operator rows, which need the "
                                 f"page's Confidence dropdown id (dropdown=...)")
            anchor = block.operators[-1] if block.operators else block.op_header
            rows = [list(w[:11]) for w in added]
            edits += _insert(sheet, anchor, len(rows))
            edits += _write_sparse(sheet, anchor + 1, 1, rows)
            edits += _plain_rows(sheet, anchor + 1, anchor + len(rows), 11, dropdown)
    return edits, conflicts
