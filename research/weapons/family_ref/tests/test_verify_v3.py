"""famref.verify_v3: the check of a live workbook after the V3 send."""
import json
from pathlib import Path

import openpyxl
import pytest
from openpyxl.styles import Font, PatternFill

from famref.links import load_workbooks, page_link
from famref.migrate_v3 import build, migration_edits
from famref.sheetsim import simulate_book, v2_grid
from famref.specs import load_spec_data

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def sent(after_round5, tmp_path_factory):
    """Workbook 09 after the migration, as an .xlsx the way a download reads, with the build's plan."""
    data = load_spec_data(ROOT)
    w = load_workbooks(ROOT)["09"]
    book = after_round5.books[w["tab"]]
    link = page_link(w)
    first = next(iter(book.pages))
    out = tmp_path_factory.mktemp("v3")
    build(after_round5, data, ROOT, out, leave={("09", first)} if len(book.pages) > 1 else frozenset())
    edits = migration_edits(after_round5, data, ROOT, leave={("09", first)} if len(book.pages) > 1 else frozenset())["09"]
    got = simulate_book({s: v2_grid(r, link) for s, r in book.pages.items()}, edits)
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for sheet, grid in got.items():
        ws = wb.create_sheet(sheet)
        for n, (fmt, cells) in enumerate(grid, 1):
            for c, v in enumerate(cells, 1):
                if isinstance(v, dict):
                    cell = ws.cell(n, c, "◀ Glossary")
                    cell.hyperlink = link
                elif v is not None:
                    ws.cell(n, c, v[1:] if isinstance(v, str) and v.startswith("'") else v)
            a = ws.cell(n, 1)
            a.font = Font(bold=fmt["bold"])
            if fmt["fill"]:
                a.fill = PatternFill("solid", fgColor="FFD9D9D9")
    wb.create_sheet("Dropdown options")
    return wb, out, book, first


def test_an_exact_copy_reports_nothing_and_a_wrong_digit_is_found(sent, tmp_path, capsys):
    from famref.verify_v3 import main

    wb, plan, book, first = sent
    path = tmp_path / "09.xlsx"
    wb.save(path)
    assert main(["09", str(path), "--plan", str(plan)]) == 0
    out = capsys.readouterr().out
    assert "0 mismatches" in out and (f"1 skipped ({first})" in out or len(book.pages) == 1)
    page = next(s for s in book.pages if s != first) if len(book.pages) > 1 else first
    ws = wb[page]
    cell = next(c for row in ws.iter_rows(min_row=4) for c in row if isinstance(c.value, int) and not isinstance(c.value, bool))
    cell.value += 1
    wb.save(path)
    assert main(["09", str(path), "--plan", str(plan)]) == 1
    line = next(l for l in capsys.readouterr().out.splitlines() if "mismatch" not in l)
    assert line.startswith(f"{page}!{cell.coordinate}: expected {cell.value - 1}, found {cell.value}")


def test_a_wrong_bold_or_fill_is_found(sent, tmp_path, capsys):
    from famref.verify_v3 import main

    wb, plan, book, first = sent
    page = next(s for s in book.pages if s != first) if len(book.pages) > 1 else first
    ws = wb[page]
    ws["A3"].font = Font(bold=False)
    path = tmp_path / "09.xlsx"
    wb.save(path)
    assert main(["09", str(path), "--plan", str(plan)]) == 1
    assert f"{page}!A3: expected bold True, found False" in capsys.readouterr().out


def test_bad_arguments(tmp_path):
    from famref.verify_v3 import main

    assert main([]) == 2
    assert main(["99", "x.xlsx"]) == 2
    assert main(["09", str(tmp_path / "missing.xlsx")]) == 2


POST = Path("/home/claude/live-downloads/post")
needs_downloads = pytest.mark.skipif(not (POST / "02.xlsx").exists(), reason="the owner's post-send downloads are not here")
PLAN_DIR = ROOT / "out" / "v3-send"


@needs_downloads
def test_v3_model_checks_every_page_of_the_v3_book_and_migration_model_the_old_pages(capsys):
    from famref.verify_v3 import main

    # 02 as sent holds the three JDAM pages that the V3 book no longer has: the V3 model does not look at them
    assert main(["02", str(POST / "02.xlsx"), "--plan", str(PLAN_DIR)]) == 0
    assert "02: 69 pages checked, 0 skipped, 0 mismatches" in capsys.readouterr().out
    assert main(["02", str(POST / "02.xlsx"), "--plan", str(PLAN_DIR), "--model", "migration"]) == 0
    assert "02: 72 pages checked, 0 skipped, 0 mismatches" in capsys.readouterr().out


@needs_downloads
def test_v3_model_expects_the_moved_pages_and_new_columns_in_03(capsys):
    from famref.verify_v3 import main

    assert main(["03", str(POST / "03.xlsx"), "--plan", str(PLAN_DIR)]) == 1
    out = capsys.readouterr().out
    assert [l for l in out.splitlines() if "missing from the file" in l] == [
        f"{s}: the page is missing from the file" for s in ("GBU-31", "GBU-32", "GBU-75")]
    assert "03: 67 pages checked" in out


def test_unknown_model_is_refused(tmp_path):
    from famref.verify_v3 import main

    assert main(["09", str(tmp_path / "x.xlsx"), "--model", "nope"]) == 2


def test_expected_lengths_come_from_the_v3_model(tmp_path):
    lengths = json.loads((ROOT / "docs" / "v3" / "expected-lengths.json").read_text())
    assert {"GBU-31", "GBU-32", "GBU-75"} <= set(lengths["03"])
    assert not {"GBU-31", "GBU-32", "GBU-75"} & set(lengths["02"])
    assert len(lengths["02"]) == 69 and len(lengths["03"]) == 67
