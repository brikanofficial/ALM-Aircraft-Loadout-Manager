"""A row simulator for the workbook API edits the V3 migration sends.

A grid is a list of (format record, cells) rows, sheet row 1 first. A format record is
{"bold", "fill", "dropdown", "wrap"}, one per row (the rows are formatted whole, or at least that is
all the layout cares about). `simulate` applies edits the way the sheet does:

- insertRows: the new rows take the format record of the row beside them;
- writeCells: grows the sheet past its last row or column (grown rows and columns are plain);
- copyCells: copies cells and format records;
- formatCells: any range that touches a row sets that attribute for the row; `cellControl` changes
  the row's dropdown flag only when the range includes column H (the Confidence column);
- setSheetSettings and fitColumns: no grid effect;
- addSheet adds a blank sheet of 1000 rows and 26 columns after the others, deleteSheet removes one and
  moveSheets puts the named sheets (in the order given) right after `afterSheet` (null: first);
- makeDropdown (H only, options High, Medium, Low, no color) gives the rows of its range the dropdown.

A cell of a dropdown (the row's dropdown flag, column H) may hold only None or one of its options; a
writeCells or copyCells that leaves other text there, or a dropdown set over such text, is refused
(cellOfDropdownHoldsNoOption), as the API does.

The API refuses a formatCells, copyCells (source or target) or fitColumns range that reaches past the
sheet's current column count, so the simulator does too; only writeCells (and a copy's rows) grow a sheet.
"""
from __future__ import annotations

import re

from openpyxl.utils import column_index_from_string

from famref.layout import V2, render_page

CONFIDENCE_COLUMN = 7  # H, zero-based
DROPDOWN_OPTIONS = ("High", "Medium", "Low")   # the Confidence dropdown's options
_A1 = re.compile(r"([A-Z]+)(\d+)")
_RANGE = re.compile(r"([A-Z]+)(\d+)(?::([A-Z]+)(\d+))?")
_FORMAT_KEYS = {"font", "fillColor", "alignment", "cellControl"}


def plain() -> dict:
    return {"bold": False, "fill": False, "dropdown": False, "wrap": False}


def _split(a1: str) -> tuple[int, int]:
    m = _A1.fullmatch(a1)
    if not m:
        raise ValueError(f"bad cell reference {a1!r}")
    return column_index_from_string(m.group(1)) - 1, int(m.group(2))


def _range(rng: str) -> tuple[int, int, int, int]:
    m = _RANGE.fullmatch(rng)
    if not m:
        raise ValueError(f"bad range {rng!r}")
    c1, r1 = column_index_from_string(m.group(1)) - 1, int(m.group(2))
    c2, r2 = (column_index_from_string(m.group(3)) - 1, int(m.group(4))) if m.group(3) else (c1, r1)
    if c2 < c1 or r2 < r1:
        raise ValueError(f"bad range {rng!r}")
    return c1, r1, c2, r2


def _grow_columns(state: list, width: int) -> None:
    for _fmt, cells in state:
        cells.extend([None] * (width - len(cells)))


def _width(state: list) -> int:
    return max((len(c) for _f, c in state), default=0)


def _check_dropdown(sheet: str, state: list, rows, options) -> None:
    for r in rows:
        fmt, cells = state[r - 1]
        if fmt["dropdown"] and len(cells) > CONFIDENCE_COLUMN:
            v = cells[CONFIDENCE_COLUMN]
            if v is not None and v not in options:
                raise ValueError(f"{sheet}: H{r} offers a dropdown and would hold {v!r}, which is none of its options")


NEW_SHEET_ROWS, NEW_SHEET_COLUMNS = 1000, 26


def _find(book: dict, name: str) -> str:
    """The sheet of `book` called `name` (sheet names are unique case-insensitively)."""
    for k in book:
        if k.casefold() == str(name).casefold():
            return k
    raise ValueError(f"no sheet {name!r} among {sorted(book)}")


def _apply_sheets(book: dict, e: dict) -> None:
    kind = e["kind"]
    if kind == "addSheet":
        name = e["name"]
        if not isinstance(name, str) or not name or any(k.casefold() == name.casefold() for k in book):
            raise ValueError(f"addSheet: {name!r} is empty or already a sheet")
        book[name] = [[plain(), [None] * NEW_SHEET_COLUMNS] for _ in range(NEW_SHEET_ROWS)]
    elif kind == "deleteSheet":
        if len(book) < 2:
            raise ValueError("deleteSheet: a workbook keeps at least one sheet")
        del book[_find(book, e["sheet"])]
    else:  # moveSheets
        names = [_find(book, n) for n in e["sheets"]]
        after = None if e["afterSheet"] is None else _find(book, e["afterSheet"])
        if not names or len(set(names)) != len(names) or after in names:
            raise ValueError(f"bad moveSheets {e}")
        moved = {n: book.pop(n) for n in names}
        items = list(book.items())
        book.clear()
        if after is None:
            book.update(moved)
        for k, v in items:
            book[k] = v
            if k == after:
                book.update(moved)


def _make_dropdown(sheet: str, state: list, e: dict) -> None:
    c1, r1, c2, r2 = _range(e["range"])
    if c1 != CONFIDENCE_COLUMN or c2 != CONFIDENCE_COLUMN:
        raise ValueError(f"{sheet}: makeDropdown {e['range']} is not in column H")
    if r2 > len(state):
        raise ValueError(f"{sheet}: makeDropdown {e['range']} outside the sheet")
    opts = e["options"]
    if [o.get("label") for o in opts] != list(DROPDOWN_OPTIONS) or any(o.get("color") != {"kind": "none"} for o in opts):
        raise ValueError(f"{sheet}: makeDropdown options must be {DROPDOWN_OPTIONS} with color none, got {opts}")
    if set(e) - {"kind", "sheet", "range", "options"}:
        raise ValueError(f"{sheet}: makeDropdown with unknown keys {sorted(e)}")
    for r in range(r1, r2 + 1):
        cells = state[r - 1][1]
        v = cells[CONFIDENCE_COLUMN] if len(cells) > CONFIDENCE_COLUMN else None
        if v is not None and v not in DROPDOWN_OPTIONS:
            raise ValueError(f"{sheet}: H{r} would hold {v!r}, which is none of its options")
    for r in range(r1, r2 + 1):
        state[r - 1][0]["dropdown"] = True


def _apply(book: dict, e: dict, options=DROPDOWN_OPTIONS) -> None:
    """Apply one edit to `book`, sheet name -> [format record, cells list] rows (sheet row 1 first).
    A copyCells reads from its `sheet` and writes to its `toSheet`; every other edit works on its `sheet`."""
    kind = e["kind"]
    if kind in ("addSheet", "deleteSheet", "moveSheets"):
        return _apply_sheets(book, e)
    sheet = e["toSheet"] if kind == "copyCells" else e["sheet"]
    if e["sheet"] not in book or sheet not in book:
        raise ValueError(f"edit for sheet {e['sheet']!r} / {sheet!r}, not one of {sorted(book)}")
    state = book[sheet]
    width = _width(state)
    if kind == "setSheetSettings":
        return
    if kind == "makeDropdown":
        return _make_dropdown(sheet, state, e)
    if kind == "fitColumns":
        first, _, last = e["columns"].partition(":")
        if column_index_from_string(last or first) > width:
            raise ValueError(f"{sheet}: fitColumns {e['columns']} reaches past column {width}")
        return
    if kind == "insertRows":
        beside = e["besideRow"]
        if not 1 <= beside <= len(state) or e["side"] not in ("above", "below") or e["count"] < 1:
            raise ValueError(f"{sheet}: bad insertRows {e}")
        pos = beside if e["side"] == "below" else beside - 1
        fmt = dict(state[beside - 1][0])
        for _ in range(e["count"]):
            state.insert(pos, [dict(fmt), [None] * width])
    elif kind == "deleteRows":
        lo, hi = (int(x) for x in e["rows"].split(":"))
        if not 1 <= lo <= hi <= len(state):
            raise ValueError(f"{sheet}: deleteRows {e['rows']} outside the sheet")
        del state[lo - 1:hi]
    elif kind == "writeCells":
        c0, row = _split(e["topLeft"])
        need = max((c0 + len(v) for v in e["rows"]), default=0)
        if need > width:
            _grow_columns(state, need)
        while len(state) < row - 1 + len(e["rows"]):
            state.append([plain(), [None] * _width(state)])
        for dy, vals in enumerate(e["rows"]):
            for dx, v in enumerate(vals):
                if v == "":
                    raise ValueError(f"{sheet}: writeCells must write null, not an empty string")
                state[row - 1 + dy][1][c0 + dx] = v
        _check_dropdown(sheet, state, range(row, row + len(e["rows"])), options)
    elif kind == "copyCells":
        c1, r1, c2, r2 = _range(e["range"])
        d0, dr = _split(e["toTopLeft"])
        source = book[e["sheet"]]
        if r2 > len(source) or c2 + 1 > _width(source):
            raise ValueError(f"{e['sheet']}: copyCells {e['range']} outside the sheet")
        src = [(dict(f), list(c[c1:c2 + 1]) + [None] * max(0, c2 + 1 - len(c))) for f, c in source[r1 - 1:r2]]
        if d0 + (c2 - c1 + 1) > width:
            raise ValueError(f"{sheet}: copyCells to {e['toTopLeft']} reaches past column {width}")
        while len(state) < dr - 1 + len(src):
            state.append([plain(), [None] * _width(state)])
        for dy, (f, vals) in enumerate(src):
            state[dr - 1 + dy][0] = f
            state[dr - 1 + dy][1][d0:d0 + len(vals)] = vals
        _check_dropdown(sheet, state, range(dr, dr + len(src)), options)
    elif kind == "formatCells":
        fmt = e["format"]
        if not fmt or set(fmt) - _FORMAT_KEYS:
            raise ValueError(f"cannot simulate formatCells {fmt!r}")
        for rng in e["ranges"]:
            c1, r1, c2, r2 = _range(rng)
            if r2 > len(state) or c2 + 1 > width:
                raise ValueError(f"{sheet}: formatCells {rng} outside the sheet")
            for r in range(r1, r2 + 1):
                rec = state[r - 1][0]
                if "font" in fmt:
                    rec["bold"] = bool(fmt["font"]["bold"])
                if "fillColor" in fmt:
                    fill = fmt["fillColor"]
                    if fill["kind"] == "rgb":
                        if fill["hex"].lower() != "#d9d9d9":
                            raise ValueError(f"cannot simulate fill {fill!r}")
                        rec["fill"] = True
                    elif fill["kind"] == "none":
                        rec["fill"] = False
                    else:
                        raise ValueError(f"cannot simulate fill {fill!r}")
                if "alignment" in fmt:
                    w = fmt["alignment"]["wrap"]
                    if w not in ("wrap", "overflow"):
                        raise ValueError(f"cannot simulate wrap {w!r}")
                    rec["wrap"] = w == "wrap"
                if "cellControl" in fmt and c1 <= CONFIDENCE_COLUMN <= c2:
                    kind_ = fmt["cellControl"]["kind"]
                    if kind_ not in ("none", "dropdown"):
                        raise ValueError(f"cannot simulate cellControl {fmt['cellControl']!r}")
                    rec["dropdown"] = kind_ == "dropdown"
            if "cellControl" in fmt and fmt["cellControl"]["kind"] == "dropdown" and c1 <= CONFIDENCE_COLUMN <= c2:
                _check_dropdown(sheet, state, range(r1, r2 + 1), options)
    else:
        raise ValueError(f"cannot simulate {kind}")


def simulate_book(grids: dict[str, list[tuple[dict, tuple]]], edits: list[dict], options=DROPDOWN_OPTIONS) -> dict[str, list[tuple[dict, tuple]]]:
    """Every sheet of a workbook after `edits`, applied in order (copyCells may cross sheets)."""
    book = {}
    for name, g in grids.items():
        state = [[dict(f), list(c)] for f, c in g]
        _grow_columns(state, _width(state))
        book[name] = state
    for e in edits:
        _apply(book, e, options)
    return {name: [(f, tuple(c)) for f, c in state] for name, state in book.items()}


def simulate(grid: list[tuple[dict, tuple]], edits: list[dict], sheet: str, options=DROPDOWN_OPTIONS) -> list[tuple[dict, tuple]]:
    """The (format record, cells) rows of one sheet after `edits`."""
    return simulate_book({sheet: grid}, edits, options)[sheet]


def v2_grid(rows, link: str) -> list[tuple[dict, tuple]]:
    """The live V2 page: link and header rows bold; headings bold, filled and with the dropdown;
    data and gap rows with the dropdown (the formats the canary read back)."""
    formats = {"link": (True, False, False), "header": (True, False, False), "heading": (True, True, True),
               "data": (False, False, True), "gap": (False, False, True)}
    out = []
    for r in render_page(rows, V2, link):
        b, f, d = formats[r.kind]
        out.append(({"bold": b, "fill": f, "dropdown": d, "wrap": False}, tuple(r.cells)))
    return out


def live_grid(live: dict, formats: dict | None = None) -> list[tuple[dict, tuple]]:
    """A grid from a readCells result ({"rows": {"1": [...], ...}}) and optional per-row format
    records ({"1": {...}}); a row without one is plain."""
    rows = {int(k): v for k, v in live["rows"].items()}
    height = max(rows, default=0)
    width = max((len(v) for v in rows.values()), default=0)
    out = []
    for n in range(1, height + 1):
        cells = list(rows.get(n, [])) + [None] * (width - len(rows.get(n, [])))
        out.append((dict((formats or {}).get(str(n), plain())), tuple(cells)))
    return out
