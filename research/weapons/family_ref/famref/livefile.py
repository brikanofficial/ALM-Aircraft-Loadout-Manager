"""Reads a live workbook given as a file: an .xlsx download or a JSON object of readCells results.

    load_live_file(path) -> {sheet name: {"rows": {"1": [...], ...}, "dropdowns": [...]}}

The JSON form is {sheet name: readCells result}. The .xlsx form gives values the way the API reads
them: text without a leading apostrophe, numbers as numbers, a hyperlink cell as the markdown the
Glossary link cell reads back as ("[text](url)"), a blank cell as None. It has no dropdown ids. Each page
also carries "formats": {row: {"bold", "fill"}} read from column A (bold font, solid #D9D9D9 fill); a JSON
file may carry the same key. The "Dropdown options" helper sheet is not a page and is dropped.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HELPER_SHEET = "Dropdown options"   # holds the Confidence dropdown's list; not a page
_HYPERLINK = re.compile(r'^=HYPERLINK\(\s*"((?:[^"]|"")*)"\s*,\s*"((?:[^"]|"")*)"\s*\)$', re.I)


def _cell(c):
    v = c.value
    if isinstance(v, str):
        m = _HYPERLINK.match(v)
        if m:
            return {"markdown": f"[{m.group(2).replace(chr(34) * 2, chr(34))}]({m.group(1).replace(chr(34) * 2, chr(34))})"}
        if v == "":
            return None
        link = c.hyperlink
        target = (link.target or (f"#{link.location}" if link.location else None)) if link else None
        if target:
            return {"markdown": f"[{v}]({target})"}
        return v
    return v


def _xlsx_pages(path: Path) -> dict[str, dict]:
    import openpyxl

    wb = openpyxl.load_workbook(path)
    out: dict[str, dict] = {}
    for ws in wb.worksheets:
        if ws.title == HELPER_SHEET:
            continue
        rows: dict[str, list] = {}
        formats: dict[str, dict] = {}
        for n in range(1, ws.max_row + 1):
            a = ws.cell(n, 1)
            fill = a.fill
            formats[str(n)] = {"bold": bool(a.font and a.font.b),
                               "fill": bool(fill and fill.fill_type == "solid"
                                            and str(fill.fgColor.rgb or "").upper().endswith("D9D9D9"))}
        for r in ws.iter_rows():
            cells = [_cell(c) for c in r]
            while cells and cells[-1] is None:
                cells.pop()
            if cells:
                rows[str(r[0].row)] = cells
        out[ws.title] = {"rows": rows, "dropdowns": [], "formats": formats}
    return out


def load_live_file(path) -> dict[str, dict]:
    p = Path(path)
    if p.suffix.lower() in (".xlsx", ".xlsm"):
        return _xlsx_pages(p)
    data = json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not all(isinstance(v, dict) and "rows" in v for v in data.values()):
        raise ValueError(f"{p}: expected a JSON object {{sheet name: readCells result}}")
    out = {name: {"rows": v["rows"], "dropdowns": v.get("dropdowns") or []} for name, v in data.items()
           if name != HELPER_SHEET}
    for name, v in data.items():
        if name in out and v.get("formats"):
            out[name]["formats"] = v["formats"]
    return out
