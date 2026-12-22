"""Read the master list and the hidden sheet exports, mapping columns by header."""
from __future__ import annotations

import re

import openpyxl

from famref.model import MasterRow, MovedRow

SKIP_TABS = {"README", "Licenses", "Glossary"}
MOVED_TAB = "Moved from master list"

# Header text -> field name. Shared by the master tabs and the moved tab.
HEADERS = {
    "Guidance": "guidance",
    "Country": "country",
    "Name": "name",
    "Native name": "native",
    "NATO name": "nato",
    "Nickname": "nickname",
    "Operators": "operators",
    "Store": "store",
    "Source (game or mod)": "source",
    "First test": "first_test",
    "In service (IOC)": "ioc",
    "FOC": "foc",
    "Date sources": "date_sources",
    "Date basis": "date_basis",
    "Sources / notes": "notes",
    "Game IOC / FOC": "game_dates",
}
DATE_FIELDS = {"first_test", "ioc", "foc", "game_dates"}


def _clean(field: str, value):
    if value is None:
        return None
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    if isinstance(value, str):
        value = value.strip()
        if value == "":
            return None
        if field in DATE_FIELDS and re.fullmatch(r"\d{4}", value):
            return int(value)
    return value


def _header_key(text) -> str:
    """Header text compared without case and with runs of spaces as one."""
    return re.sub(r"\s+", " ", str(text)).strip().casefold() if text is not None else ""


_HEADER_KEYS = {_header_key(h): field for h, field in HEADERS.items()}


def _fields(header_row, ws_title: str) -> dict[int, str]:
    mapping = {}
    for i, h in enumerate(header_row):
        field = _HEADER_KEYS.get(_header_key(h))
        if field is None:
            continue
        if field in mapping.values():
            raise ValueError(f"{ws_title}: the header for {field!r} appears twice")
        mapping[i] = field
    for needed in ("guidance", "country", "name", "store", "ioc", "foc"):
        if needed not in mapping.values():
            raise ValueError(f"{ws_title}: no header for {needed!r}")
    return mapping


def _records(ws):
    rows = ws.iter_rows(values_only=True)
    mapping = _fields(next(rows), ws.title)
    for n, raw in enumerate(rows, start=2):
        values = {f: _clean(f, raw[i]) if i < len(raw) else None for i, f in mapping.items()}
        if all(v is None for v in values.values()):
            continue
        yield n, raw, values


def load_master(path) -> list[MasterRow]:
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    out: list[MasterRow] = []
    for ws in wb.worksheets:
        if ws.title in SKIP_TABS:
            continue
        for n, _raw, v in _records(ws):
            # A heading is a guidance label with everything else empty.
            heading = v.get("guidance") is not None and all(
                val is None for f, val in v.items() if f != "guidance"
            )
            out.append(MasterRow(tab=ws.title, row=n, heading=heading, **_kw(v)))
    return out


def load_moved(path) -> list[MovedRow]:
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[MOVED_TAB]
    header = next(ws.iter_rows(values_only=True, max_row=1))
    from_col = [_header_key(h) for h in header].index(_header_key("From tab"))
    out = []
    for n, raw, v in _records(ws):
        from_tab = str(raw[from_col]).strip() if from_col < len(raw) and raw[from_col] is not None else ""
        if not from_tab:
            raise ValueError(f"{MOVED_TAB} row {n}: blank From tab")
        out.append(MovedRow(tab=from_tab, row=n, heading=False, from_tab=from_tab, **_kw(v)))
    return out


def _kw(v: dict) -> dict:
    keys = [
        "guidance", "country", "name", "native", "nato", "nickname", "store",
        "source", "first_test", "ioc", "foc", "date_sources", "date_basis",
        "notes", "game_dates", "operators",
    ]
    return {k: v.get(k) for k in keys}
