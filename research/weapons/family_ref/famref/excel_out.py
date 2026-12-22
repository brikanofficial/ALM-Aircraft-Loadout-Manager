"""Excel files of the reference workbooks (layout V3, from the V3 model) and the master list's
links turned local.

    python3 -m famref.excel_out reference OUT_DIR
        writes "ALM weapon reference <tab>.xlsx" for every workbook but the dropped ones
    python3 -m famref.excel_out master IN.xlsx OUT.xlsx
        copies a master list download with every claude.ai link to a reference page or Glossary
        turned into a link to the local file (the reference files sit in the same folder)

A workbook listed in famref.reference.TYPES_FILES (Pods and racks) is laid out by type: one page per
type, and a Glossary of every item with its category and type, linked to the item's block.

Pages: rows 1-3 frozen with column A; headings bold on gray (A-K); header, Specifications label,
option-name and Operators header rows bold; option names wrapped; the Confidence dropdown
(High, Medium, Low) on H of heading and operator rows. Text cells are written as text (no
apostrophe), numbers as numbers. Links between sheets of a file are internal links.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.hyperlink import Hyperlink

from famref.families import ROOT
from famref.layout import V2, grid_v3, guidance_order, page_row_number_v3, render_glossary, render_page_v3
from famref.links import load_workbooks
from famref.reference import is_typed, typed_pages
from famref.specs import block_stores, load_spec_data, spec_rows
from famref.v3model import _live, v3_books, v3_options

DROPPED = {"09"}          # Countermeasures: dropped by the owner (2026-12-15)
GRAY = PatternFill("solid", fgColor="FFD9D9D9")
BOLD = Font(bold=True)
LINK_FONT = Font(color="FF0563C1", underline="single")
WRAP = Alignment(wrap_text=True, vertical="top")
PAGE_WIDTHS = {"A": 24, "B": 20, "C": 20, "D": 20, "E": 8, "F": 8, "G": 10, "H": 11, "I": 26, "J": 30, "K": 45}
OPTION_WIDTH = 14
GLOSSARY_WIDTHS = {"A": 22, "B": 22, "C": 26, "D": 45, "E": 60}
TYPED_GLOSSARY_COLUMNS = ["Designer country", "Family", "Category", "Type", "Designations", "Operators"]
TYPED_GLOSSARY_WIDTHS = {"A": 24, "B": 32, "C": 12, "D": 30, "E": 64, "F": 22}
_MD_LINK = re.compile(r"^\[(?P<text>.*)\]\((?P<url>[^)]*)\)$", re.S)


def file_name(tab: str) -> str:
    return f"ALM weapon reference {tab}.xlsx"


def _sheet_ref(sheet: str, row: int = 1) -> str:
    return "'" + sheet.replace("'", "''") + f"'!A{row}"


def _unescape(text: str) -> str:
    return re.sub(r"\\(.)", r"\1", text)


def _put(ws, row: int, col: int, value, link_location: str | None = None):
    """Write one cell: markdown links become text with an internal link, text loses its apostrophe."""
    cell = ws.cell(row=row, column=col)
    if isinstance(value, dict) and "markdown" in value:
        m = _MD_LINK.match(value["markdown"])
        text = _unescape(m["text"]) if m else value["markdown"]
        cell.value = text
        if link_location:
            cell.hyperlink = Hyperlink(ref=cell.coordinate, location=link_location, display=text)
            cell.font = LINK_FONT
        return cell
    if isinstance(value, str) and value.startswith("'"):
        value = value[1:]
    cell.value = value
    if link_location:
        cell.hyperlink = Hyperlink(ref=cell.coordinate, location=link_location, display=str(value))
        cell.font = LINK_FONT
    return cell


def _page(ws, rows, link_to_glossary: str):
    grid = grid_v3(rows)
    width = len(grid[0][1])
    dv = DataValidation(type="list", formula1='"High,Medium,Low"', allow_blank=True)
    dv_cells = []
    for r, (fmt, cells) in enumerate(grid, 1):
        for c, v in enumerate(cells, 1):
            if v is None:
                continue
            cell = _put(ws, r, c, v, link_to_glossary if (r == 1 and c == 1) else None)
            if fmt["bold"] and not (r == 1 and c == 1):
                cell.font = BOLD
            if fmt["wrap"]:
                cell.alignment = WRAP
        if fmt["bold"] and r != 1:
            for c in range(1, (11 if fmt["fill"] else width) + 1):
                ws.cell(row=r, column=c).font = BOLD
        if fmt["fill"]:
            for c in range(1, 12):
                ws.cell(row=r, column=c).fill = GRAY
        if fmt["wrap"]:
            for c in range(1, width + 1):
                ws.cell(row=r, column=c).alignment = WRAP
        if fmt["dropdown"]:
            dv_cells.append(f"H{r}")
    if dv_cells:
        for ref in dv_cells:
            dv.add(ref)
        ws.add_data_validation(dv)
    ws.freeze_panes = "B4"
    for col, w in PAGE_WIDTHS.items():
        ws.column_dimensions[col].width = w
    for c in range(12, width + 1):
        ws.column_dimensions[get_column_letter(c)].width = OPTION_WIDTH


def _glossary(ws, rendered, book):
    """`rendered` is the V2 Glossary without links; the Family cell (B) of a data row links to its page."""
    for r, row in enumerate(rendered, 1):
        for c, v in enumerate(row.cells, 1):
            if v is None:
                continue
            loc = None
            if row.kind == "data" and c == 2:
                g = book.glossary[row.index]
                loc = _sheet_ref(g.sheet_name) if g.sheet_name in book.pages else None
            cell = _put(ws, r, c, v, loc)
            if row.kind in ("header", "group"):
                cell.font = BOLD
        if row.kind == "group":
            for c in range(1, 6):
                ws.cell(row=r, column=c).fill = GRAY
                ws.cell(row=r, column=c).font = BOLD
    ws.freeze_panes = "B2"
    for col, w in GLOSSARY_WIDTHS.items():
        ws.column_dimensions[col].width = w


def _write_typed(n: str, tab: str, out_dir: Path, root: Path, data) -> Path:
    """A workbook laid out by type (famref.reference): one page per type, and a Glossary that lists
    every item under its type and links to the item's first block."""
    options = v3_options(n, root)
    pages = typed_pages(n, root)
    wb = Workbook()
    gl = wb.active
    gl.title = "Glossary"
    for c, v in enumerate(TYPED_GLOSSARY_COLUMNS, 1):
        gl.cell(row=1, column=c, value=v).font = BOLD
    r = 1
    for page in pages:
        ws = wb.create_sheet(page.type)
        rows = page.rows
        rendered = render_page_v3(rows, "#" + _sheet_ref("Glossary"), options,
                                  lambda block: spec_rows(block_stores(block), options, data))
        _page(ws, rendered, _sheet_ref("Glossary"))
        r += 1
        label = page.type if page.category == page.type else f"{page.category}: {page.type}"
        _put(gl, r, 1, label, _sheet_ref(page.type))
        for c in range(1, len(TYPED_GLOSSARY_COLUMNS) + 1):
            gl.cell(row=r, column=c).fill = GRAY
        gl.cell(row=r, column=1).font = Font(bold=True, color="FF0563C1", underline="single")
        for item in page.items:
            r += 1
            block_row = page_row_number_v3(rendered, page.start(item))
            for c, v in enumerate((item.designer, item.family, page.category, page.type, item.designations,
                                   item.operators), 1):
                if v not in ("", None):
                    _put(gl, r, c, v, _sheet_ref(page.type, block_row) if c == 2 else None)
    gl.freeze_panes = "B2"
    for col, w in TYPED_GLOSSARY_WIDTHS.items():
        gl.column_dimensions[col].width = w
    out = Path(out_dir) / file_name(tab)
    wb.save(out)
    return out


def write_reference(n: str, out_dir: Path, root: Path = ROOT, data=None) -> Path:
    w = load_workbooks(root)[n]
    tab = w["tab"]
    data = data or load_spec_data(root)
    if is_typed(n):
        return _write_typed(n, tab, out_dir, root, data)
    book = v3_books(root)[tab]
    options = v3_options(n, root)
    wb = Workbook()
    gl = wb.active
    gl.title = "Glossary"
    order = guidance_order(_live(root).live, tab)
    _glossary(gl, render_glossary(book, V2, order, None), book)
    for sheet, rows in book.pages.items():
        ws = wb.create_sheet(sheet)
        rendered = render_page_v3(rows, "#" + _sheet_ref("Glossary"), options,
                                  lambda block: spec_rows(block_stores(block), options, data))
        _page(ws, rendered, _sheet_ref("Glossary"))
    out = Path(out_dir) / file_name(tab)
    wb.save(out)
    return out


def write_all(out_dir: Path, root: Path = ROOT) -> list[Path]:
    data = load_spec_data(root)
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    return [write_reference(n, out_dir, root, data) for n in load_workbooks(root) if n not in DROPPED]


def local_master(src: Path, dst: Path, root: Path = ROOT) -> dict:
    """Copy of a master list download whose links to the reference workbooks open the local files.

    A link to a dropped workbook becomes plain text. Returns counts."""
    wbs = load_workbooks(root)
    by_url = {w["url"]: w for w in wbs.values()}
    frags = {}
    for n in wbs:
        if n in DROPPED:
            continue
        from famref.links import load_fragments
        frags[n] = {v: k for k, v in load_fragments(root, n).items()}   # fragment -> sheet name
    wb = load_workbook(src)
    counts = {"local": 0, "dropped": 0, "kept": 0}
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                h = cell.hyperlink
                if h is None or not h.target:
                    continue
                url, _, frag = h.target.partition("#")
                w = by_url.get(url)
                if w is None:
                    counts["kept"] += 1
                    continue
                text = cell.value
                if w["n"] in DROPPED:
                    cell.hyperlink = None
                    cell.font = Font()
                    counts["dropped"] += 1
                    continue
                sheet = "Glossary" if frag == f"sheet-{w['glossary_sheet_id']}" else frags[w["n"]].get("#" + frag)
                if sheet is None:
                    raise ValueError(f"{ws.title}!{cell.coordinate}: no sheet for {h.target}")
                cell.hyperlink = Hyperlink(ref=cell.coordinate, target=f"{file_name(w['tab'])}#{_sheet_ref(sheet)}",
                                           display=text)
                counts["local"] += 1
    wb.save(dst)
    return counts


def main(argv: list[str]) -> int:
    if argv[:1] == ["reference"] and len(argv) == 2:
        for p in write_all(Path(argv[1])):
            print(p)
        return 0
    if argv[:1] == ["master"] and len(argv) == 3:
        print(local_master(Path(argv[1]), Path(argv[2])))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
