"""Write .xlsx files for import into Sheets."""
from __future__ import annotations

import re

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from famref.books import GLOSSARY_COLUMNS
from famref.pages import PAGE_COLUMNS

WIDTHS = {"Family": 28, "Designer country": 20, "Guidance group": 28, "Designations": 60, "Operators": 30}


def write_glossary_xlsx(book, path) -> None:
    """One sheet named "Glossary": bold header, frozen at row 1 and column A."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Glossary"
    ws.append(GLOSSARY_COLUMNS)
    for g in book.glossary:
        ws.append([g.family, g.designer, g.guidance, g.designations, g.operators])
    for cell in ws[1]:
        cell.font = Font(bold=True)
    ws.freeze_panes = "B2"
    for i, col in enumerate(GLOSSARY_COLUMNS):
        ws.column_dimensions[chr(ord("A") + i)].width = WIDTHS[col]
    wb.save(path)


MASTER_COLUMNS = ["Family", "Category", "Designer country", "Operators"]


def master_rows(books) -> list[tuple]:
    """(family, category, glossary row) for every family of every book, A-Z by family, then category."""
    rows = [(g.family, tab, g) for tab, book in books.items() for g in book.glossary]
    rows.sort(key=lambda r: (r[0].casefold(), r[0], r[1].casefold(), r[1]))
    return rows


def write_master_glossary_xlsx(books, path) -> None:
    """One sheet named "Glossary" for the master list: plain text cells, bold header, frozen at B2."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Glossary"
    ws.append(MASTER_COLUMNS)
    for family, tab, g in master_rows(books):
        ws.append([family, tab, g.designer, g.operators])
    for cell in ws[1]:
        cell.font = Font(bold=True)
    ws.freeze_panes = "B2"
    for col, w in zip("ABCD", (28, 26, 20, 30)):
        ws.column_dimensions[col].width = w
    wb.save(path)


PAGE_WIDTHS = [22, 9, 22, 18, 7, 7, 10, 11, 28, 60, 70]
_ILLEGAL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
HEADING_FILL = PatternFill("solid", start_color="D9D9D9", end_color="D9D9D9")


def _put(ws, row: int, values) -> None:
    for col, v in enumerate(values, 1):
        if v is None or v == "":
            continue
        if isinstance(v, str):
            v = _ILLEGAL.sub("", v)
        cell = ws.cell(row=row, column=col, value=v)
        if isinstance(v, str):
            cell.data_type = "s"  # never a formula, even if the text starts with "="


def write_pages_xlsx(book, path) -> None:
    """One sheet per family (Glossary order, no Glossary sheet): bold header, frozen at B2,
    a bold grey heading row per designation, and a High/Medium/Low dropdown on Confidence
    (data rows only)."""
    wb = Workbook()
    wb.remove(wb.active)
    for g in book.glossary:
        ws = wb.create_sheet(g.sheet_name)
        _put(ws, 1, PAGE_COLUMNS)
        for cell in ws[1]:
            cell.font = Font(bold=True)
        n = 1
        data_rows = []
        for p in book.pages[g.sheet_name]:
            n += 1
            if not p.heading:
                data_rows.append(n)
            if p.heading:
                _put(ws, n, [p.designation])
                for col in range(1, len(PAGE_COLUMNS) + 1):
                    cell = ws.cell(row=n, column=col)
                    cell.fill = HEADING_FILL
                    cell.font = Font(bold=True)
            else:
                _put(ws, n, [p.designation, p.operator, p.operator_country, p.local_designation,
                             p.ioc, p.foc, p.first_test, p.confidence, p.stores, p.date_basis, p.sources])
        ws.freeze_panes = "B2"
        for i, w in enumerate(PAGE_WIDTHS):
            ws.column_dimensions[chr(ord("A") + i)].width = w
        if data_rows:
            dv = DataValidation(type="list", formula1='"High,Medium,Low"', allow_blank=True)
            for lo, hi in _runs(data_rows):
                dv.add(f"H{lo}" if lo == hi else f"H{lo}:H{hi}")
            ws.add_data_validation(dv)
    wb.save(path)


def _runs(numbers) -> list[tuple[int, int]]:
    """Consecutive runs of sorted numbers as (first, last)."""
    out: list[list[int]] = []
    for n in numbers:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return [(a, b) for a, b in out]
