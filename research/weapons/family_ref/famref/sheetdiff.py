"""Generic diff of two rendered sheets (famref.layout.Rendered rows) into live-sheet edits, and a
simulator that applies those edits to a grid of (format, cells) rows.

Rows are inserted only below a "data" row (or below the "header" row when only heading and group
rows go in), so they take a data row's format and dropdowns; heading and group rows copy the
format of `heading_source`. Where a run would land right below a heading, group, link or gap row,
the first rows of the run are written over existing rows of the same format and the displaced
rows are inserted below the last data row written. Edits come bottom-up, so row numbers stay valid.
"""
from __future__ import annotations

import difflib
import json
import re

from openpyxl.utils import column_index_from_string, get_column_letter

from famref.fixwave import CHUNK
from famref.layout import Rendered

# kind -> row format. Gap rows are inserted below data rows, so they carry the data format.
FORMAT = {"link": "header", "header": "header", "heading": "heading", "group": "heading",
          "data": "data", "gap": "data"}
_CLASS = {"heading": "heading", "group": "heading", "data": "data", "gap": "data",
          "link": "link", "header": "header"}
_FIXED = ("link", "header")  # never inserted, deleted or displaced
_A1 = re.compile(r"([A-Z]+)(\d+)")
_RANGE = re.compile(r"([A-Z]+)(\d+)(?::([A-Z]+)(\d+))?")


def grid(rendered: list[Rendered]) -> list[tuple[str, tuple]]:
    return [(FORMAT[r.kind], tuple(r.cells)) for r in rendered]


# --- simulator --------------------------------------------------------------------------------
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
    return c1, r1, c2, r2


def _apply(state: list, e: dict, sheet: str) -> None:
    """Apply one edit to `state`, a list of [format, cells list] rows (sheet row 1 first)."""
    if e.get("sheet", sheet) != sheet:
        raise ValueError(f"edit for sheet {e['sheet']!r}, not {sheet!r}")
    kind = e["kind"]
    width = len(state[0][1]) if state else 11
    if kind in ("setSheetSettings", "fitColumns"):
        return
    if kind == "insertRows":
        idx = e["besideRow"] - 1
        if not 0 <= idx < len(state):
            raise ValueError(f"insertRows beside row {e['besideRow']} outside the sheet")
        pos = idx + 1 if e["side"] == "below" else idx
        for _ in range(e["count"]):
            state.insert(pos, [state[idx if e["side"] == "below" else pos][0], [None] * width])
    elif kind == "deleteRows":
        lo, hi = (int(x) for x in e["rows"].split(":"))
        if not 1 <= lo <= hi <= len(state):
            raise ValueError(f"deleteRows {e['rows']} outside the sheet")
        del state[lo - 1:hi]
    elif kind == "writeCells":
        c0, row = _split(e["topLeft"])
        for dy, vals in enumerate(e["rows"]):
            while row - 1 + dy >= len(state):
                state.append(["data", [None] * width])
            if c0 + len(vals) > len(state[row - 1 + dy][1]):
                raise ValueError(f"writeCells past the last column at {e['topLeft']}")
            for dx, v in enumerate(vals):
                state[row - 1 + dy][1][c0 + dx] = v
    elif kind == "copyCells":
        if e["toSheet"] != sheet:
            raise ValueError("only copies on the same sheet")
        c1, r1, c2, r2 = _range(e["range"])
        d0, dr = _split(e["toTopLeft"])
        if not (1 <= r1 <= r2 <= len(state) and 1 <= dr and dr - 1 + (r2 - r1) < len(state)):
            raise ValueError(f"{sheet}: copyCells {e['range']} to {e['toTopLeft']} outside the sheet")
        src = [(f, list(c[c1:c2 + 1])) for f, c in state[r1 - 1:r2]]
        for dy, (f, vals) in enumerate(src):
            state[dr - 1 + dy][0] = f
            state[dr - 1 + dy][1][d0:d0 + len(vals)] = vals
    elif kind == "formatCells":
        fmt = e.get("format", e)
        fill = fmt.get("fillColor")
        # the API takes a color object; a bare string is what it refused (formatNotReadable)
        is_gray = (isinstance(fill, dict) and set(fill) == {"kind", "hex"} and fill["kind"] == "rgb"
                   and isinstance(fill["hex"], str) and fill["hex"].lower() == "#d9d9d9")
        if not is_gray or not (fmt.get("font") or {}).get("bold"):
            raise ValueError(f"cannot simulate formatCells {fmt!r}")
        for rng in e.get("ranges") or [e["range"]]:
            _, r1, _, r2 = _range(rng)
            if not 1 <= r1 <= r2 <= len(state):
                raise ValueError(f"{sheet}: formatCells {rng} outside the sheet")
            for r in range(r1, r2 + 1):
                state[r - 1][0] = "heading"
    else:
        raise ValueError(f"cannot simulate {kind}")


def simulate_rendered(old: list[Rendered], edits: list[dict], sheet: str) -> list[tuple[str, tuple]]:
    """The (format, cells) rows of the sheet after `edits`, applied the way the sheet does: inserted
    rows take the format of the row they are inserted beside, copyCells copies format and cells."""
    state = [[f, list(c)] for f, c in grid(old)]
    for e in edits:
        _apply(state, e, sheet)
    return [(f, tuple(c)) for f, c in state]


# --- diff -------------------------------------------------------------------------------------
def _key(r: Rendered) -> str:
    # cells may hold {"markdown": ...} dicts, which do not hash
    return json.dumps([r.kind, list(r.cells)], sort_keys=True, ensure_ascii=False)


def _write_diff(sheet: str, row: int, old_cells, new_cells) -> list[dict]:
    """One writeCells over the changed span of sheet row `row`."""
    diff = [c for c in range(len(new_cells)) if old_cells[c] != new_cells[c]]
    if not diff:
        return []
    lo, hi = diff[0], diff[-1]
    return [{"kind": "writeCells", "sheet": sheet, "topLeft": f"{get_column_letter(lo + 1)}{row}",
             "rows": [list(new_cells[lo:hi + 1])]}]


class _Differ:
    def __init__(self, sheet: str, old: list[Rendered], heading_source: str):
        self.sheet = sheet
        self.state = [[f, list(c)] for f, c in grid(old)]
        self.out: list[dict] = []
        c1, r, c2, r2 = _range(heading_source)
        if r != r2:
            raise ValueError(f"{sheet}: heading source {heading_source!r} must be one row")
        if c1 != 0:
            raise ValueError(f"{sheet}: heading source {heading_source!r} must start in column A")
        self.src = (c1, c2, r)

    def emit(self, e: dict) -> None:
        self.out.append(e)
        _apply(self.state, e, self.sheet)

    def fail(self, why: str):
        raise ValueError(f"{self.sheet}: {why}")

    def source_row(self) -> int:
        c1, c2, r = self.src
        if r <= len(self.state) and self.state[r - 1][0] == "heading":
            return r
        for i, (f, _) in enumerate(self.state):
            if f == "heading":
                return i + 1
        self.fail("no heading row to copy the heading format from")

    def delete(self, lo: int, hi: int) -> None:
        """Delete sheet rows lo..hi, bottom chunk first."""
        for a in reversed(range(lo, hi + 1, CHUNK)):
            self.emit({"kind": "deleteRows", "sheet": self.sheet, "rows": f"{a}:{min(a + CHUNK - 1, hi)}"})

    def insert(self, anchor: int, rows: list[Rendered]) -> None:
        """Insert `rows` right below sheet row `anchor` (which must be a data row)."""
        chunks = [rows[i:i + CHUNK] for i in range(0, len(rows), CHUNK)]
        for chunk in reversed(chunks):  # each chunk goes in right below the anchor, so the first ends on top
            self.emit({"kind": "insertRows", "sheet": self.sheet, "besideRow": anchor, "side": "below",
                       "count": len(chunk)})
            c1, c2, _ = self.src
            for k, r in enumerate(chunk):
                if FORMAT[r.kind] == "heading":
                    s = self.source_row()
                    self.emit({"kind": "copyCells", "sheet": self.sheet,
                               "range": f"{get_column_letter(c1 + 1)}{s}:{get_column_letter(c2 + 1)}{s}",
                               "toSheet": self.sheet, "toTopLeft": f"A{anchor + 1 + k}"})
            k = 0
            while k < len(chunk):  # gap rows stay blank
                if chunk[k].kind == "gap":
                    k += 1
                    continue
                j = k
                while j < len(chunk) and chunk[j].kind != "gap":
                    j += 1
                self.emit({"kind": "writeCells", "sheet": self.sheet, "topLeft": f"A{anchor + 1 + k}",
                           "rows": [list(r.cells) for r in chunk[k:j]]})
                k = j

    def place(self, p: int, q: int, j2: int, new: list[Rendered], run: list[Rendered]) -> None:
        """Put `run` (new[q:j2]) in at state row index p; the rows below match new[j2:]."""
        if any(r.kind in _FIXED for r in run):
            self.fail("link and header rows cannot be inserted")
        above = new[q - 1] if q >= 1 and p >= 1 else None
        if above is None:
            self.fail("cannot insert above the first row")
        if above.kind == "data" or (above.kind == "header" and all(FORMAT[r.kind] == "heading" for r in run)
                                    and not any(f == "data" for f, _ in self.state[:p])):
            self.insert(p, run)
            return
        # Overwrite the first m rows below with the first m rows of run + below, then insert the
        # next len(run) rows below the last of them, which must be a data row.
        below = new[j2:]
        seq = run + below
        for m in range(1, len(below) + 1):
            t, e = seq[m - 1], below[m - 1]
            if t.kind in _FIXED or e.kind in _FIXED or FORMAT[t.kind] != FORMAT[e.kind]:
                break
            if t.kind in ("data", "gap") and e.kind in ("data", "gap"):  # gap rows carry the data format
                self.insert(p + m, seq[m:m + len(run)])
                for i in reversed(range(m)):
                    for w in _write_diff(self.sheet, p + i + 1, self.state[p + i][1], seq[i].cells):
                        self.emit(w)
                return
        self.fail(f"cannot place rows below the {above.kind} row at row {p}")

    def run(self, old: list[Rendered], new: list[Rendered]) -> None:
        a, b = [_key(r) for r in old], [_key(r) for r in new]
        for tag, i1, i2, j1, j2 in reversed(difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()):
            if tag == "equal":
                continue
            k = 0
            while (i1 + k < i2 and j1 + k < j2
                   and _CLASS[old[i1 + k].kind] == _CLASS[new[j1 + k].kind]):
                k += 1
            p, q = i1 + k, j1 + k
            if any(r.kind in _FIXED for r in old[p:i2]):
                self.fail(f"the {old[p].kind} row cannot be deleted")
            if i2 > p:
                self.delete(p + 1, i2)
            if j2 > q:
                self.place(p, q, j2, new, new[q:j2])
            for t in reversed(range(k)):
                for w in _write_diff(self.sheet, i1 + t + 1, old[i1 + t].cells, new[j1 + t].cells):
                    self.emit(w)


def rendered_diff_edits(sheet: str, old: list[Rendered], new: list[Rendered], heading_source: str) -> list[dict]:
    """Edits, bottom-up, that turn the rendering `old` (as live) into `new`.

    Rows that keep their kind in place are rewritten over their changed cells; other rows are
    deleted or inserted (runs of at most CHUNK rows). New heading and group rows copy the format
    of `heading_source`; new gap rows stay blank. Raises ValueError, naming the sheet, where no
    placement is possible.
    """
    d = _Differ(sheet, old, heading_source)
    d.run(old, new)
    if [(f, tuple(c)) for f, c in d.state] != grid(new):  # never hand out a diff that misses its target
        d.fail("the edits do not produce the new rendering")
    return d.out
