from pathlib import Path

import pytest

from famref.align import check_alignment
from famref.load import load_master, load_moved

INPUT = Path(__file__).resolve().parent.parent / "input"


@pytest.fixture(scope="module")
def master():
    return load_master(INPUT / "master.xlsx")


@pytest.fixture(scope="module")
def moved():
    return load_moved(INPUT / "hidden.xlsx")


def tab(rows, name):
    return [r for r in rows if r.tab == name]


def test_counts_at_rev203(master):
    aam = tab(master, "Air-to-air missiles")
    ats = tab(master, "Air-to-surface missiles")
    assert (sum(not r.heading for r in aam), sum(r.heading for r in aam)) == (97, 4)
    assert (sum(not r.heading for r in ats), sum(r.heading for r in ats)) == (125, 9)


def test_tabs_loaded(master):
    tabs = {r.tab for r in master}
    assert "README" not in tabs and "Licenses" not in tabs
    assert "Pods and racks" in tabs and "Sonobuoys" in tabs


def test_heading_rows_skipped(master):
    ats = tab(master, "Air-to-surface missiles")
    radio = [r for r in ats if r.guidance == "0A = Radio Command"]
    assert len(radio) == 1 and radio[0].heading
    assert radio[0].name is None and radio[0].store is None
    first = tab(master, "Air-to-air missiles")[0]
    assert first.row == 2 and first.heading and first.guidance == "1 = IR Homing"
    assert not any(r.heading and r.store for r in master)
    assert any(r.heading for r in tab(master, "Sonobuoys"))


def test_data_rows_have_country_and_store(master):
    for r in master:
        if not r.heading:
            assert r.country, (r.tab, r.row)
            assert r.store, (r.tab, r.row)


def test_pods_headers(master):
    """Pods has "Game IOC / FOC" before "Date sources"; every field is mapped by its header."""
    import openpyxl

    pods = [r for r in tab(master, "Pods and racks") if not r.heading]
    assert any(isinstance(r.ioc, int) for r in pods)
    ws = openpyxl.load_workbook(INPUT / "master.xlsx", read_only=True)["Pods and racks"]
    header = [str(h).strip() if h else "" for h in next(ws.iter_rows(values_only=True, max_row=1))]
    col = {h: i for i, h in enumerate(header)}
    assert col["Game IOC / FOC"] < col["Date sources"] < col["Date basis"] < col["Sources / notes"]
    raw = {n: v for n, v in enumerate(ws.iter_rows(values_only=True, min_row=2), start=2)}
    for r in pods:
        cells = raw[r.row]
        for field, name in (("game_dates", "Game IOC / FOC"), ("date_sources", "Date sources"),
                            ("date_basis", "Date basis"), ("notes", "Sources / notes"), ("store", "Store")):
            v = cells[col[name]] if col[name] < len(cells) else None
            assert getattr(r, field) == (v.strip() or None if isinstance(v, str) else v), (r.row, field)
    assert any(r.game_dates for r in pods) and any(r.date_sources for r in pods)


def test_date_cells_keep_types(master):
    vals = [v for r in master for v in (r.first_test, r.ioc, r.foc)]
    assert any(isinstance(v, int) for v in vals)
    assert not any(isinstance(v, float) for v in vals)


def test_clean_keeps_marks_and_text_as_str():
    from famref.load import _clean

    assert _clean("ioc", 1985.0) == 1985
    assert _clean("ioc", "1985") == 1985
    assert _clean("ioc", "?") == "?"
    assert _clean("ioc", " c. 1985 ") == "c. 1985"
    assert _clean("ioc", "  ") is None


def test_moved_rows(moved):
    assert len(moved) == 120
    assert {r.row: r for r in moved}[104].store == "plaaf_aspide-1a"
    assert moved[0].from_tab == "Air-to-air missiles"
    assert moved[0].tab == "Air-to-air missiles"
    assert moved[0].guidance == "Active radar" and moved[0].ioc == 1997
    assert not any(r.heading for r in moved)


def test_header_spellings_are_matched_loosely_and_duplicates_raise():
    from famref.load import _fields

    got = _fields(["guidance", " Country ", "NAME", "Store", "In  service (IOC)", "foc", "date basis"], "T")
    assert got == {0: "guidance", 1: "country", 2: "name", 3: "store", 4: "ioc", 5: "foc", 6: "date_basis"}
    with pytest.raises(ValueError, match="twice"):
        _fields(["Guidance", "Country", "Name", "Store", "In service (IOC)", "FOC", "Country"], "T")


def test_moved_row_with_a_blank_from_tab_raises(tmp_path):
    import openpyxl

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Moved from master list"
    ws.append(["From tab", "Guidance", "Country", "Name", "Store", "In service (IOC)", "FOC"])
    ws.append([None, "IR", "France", "X", "fr_x", 1990, 1992])
    wb.save(tmp_path / "h.xlsx")
    with pytest.raises(ValueError, match="From tab"):
        load_moved(tmp_path / "h.xlsx")


def test_alignment_strips_live_values():
    from famref.model import MasterRow

    r = MasterRow("T", 2, None, "X", "x", None, None, None, "s_x", None, None, None, None, None, None, None, None)
    assert check_alignment({2: " s_x "}, [r], "T") == []
    assert check_alignment({2: "  "}, [r], "T") == ["T row 2: live store None, downloaded 's_x'"]


def test_alignment_ok(master):
    tabname = "Air-to-air missiles"
    rows = tab(master, tabname)
    live = {r.row: r.store for r in rows}
    assert check_alignment(live, rows, tabname) == []


def test_alignment_detects_shifted_rows(master):
    tabname = "Air-to-air missiles"
    rows = tab(master, tabname)
    live = {r.row: r.store for r in rows}
    victim = next(r for r in rows if r.store and r.row > 10)
    live[victim.row + 1], live[victim.row] = victim.store, live[victim.row + 1]
    problems = check_alignment(live, rows, tabname)
    assert problems
    assert any(f"row {victim.row}" in p for p in problems)
