from pathlib import Path

import openpyxl

from famref.books import GLOSSARY_COLUMNS, GlossaryRow, CategoryBook, build_books, sheet_name
from famref.xlsx_out import write_glossary_xlsx
from famref.model import MasterRow

FORBIDDEN = set(':\\/?*[]')


def mk(name, tab="Bombs", country="United States", row=2, guidance="Laser", store="s", **kw):
    base = dict(tab=tab, row=row, guidance=guidance, country=country, name=name, native=None,
                nato=None, nickname=None, store=store, source=None, first_test=None,
                ioc=None, foc=None, date_sources=None, date_basis=None, notes=None,
                game_dates=None)
    base.update(kw)
    return MasterRow(**base)


def test_sheet_names_unique_and_valid():
    taken: set[str] = set()
    raw = ["GBU-12/B", "GBU-12", "gbu-12", "Glossary", "glossary", "A" * 40, "A" * 31 + "x",
           "A" * 45, "What? [a]*:\\/", "'quoted'", "", "MER (United States)", "MER (United States)"]
    names = [sheet_name(f, taken) for f in raw]
    for n in names:
        assert 0 < len(n) <= 31
        assert not FORBIDDEN & set(n)
        assert not n.startswith("'") and not n.endswith("'")
        assert n.casefold() != "glossary"
    assert len({n.casefold() for n in names}) == len(names)
    assert {n.casefold() for n in names} == taken


def test_glossary_sorted_and_columns(tmp_path):
    rows = [mk("Zeta-1", row=2, store="a"), mk("alpha-2", row=3, store="b"),
            mk("Mid-3", row=4, store="c", guidance="TV"), mk("Mid-3B", row=5, store="d", guidance="Laser")]
    designers = {"Zeta": "France", "alpha": "United States", "Mid": "Germany"}
    overrides = {"Zeta-1": "Zeta", "alpha-2": "alpha", "Mid-3": "Mid", "Mid-3B": "Mid"}
    final = [("Bombs", 2, "a", "FRA"), ("Bombs", 3, "b", "USA"), ("Bombs", 4, "c", "DEU"),
             ("Bombs", 5, "d", "ESP")]
    books = build_books(rows, final, {}, designers, overrides)
    book = books["Bombs"]
    assert [g.family for g in book.glossary] == ["alpha", "Mid", "Zeta"]
    mid = book.glossary[1]
    assert mid.designations == "Mid-3, Mid-3B" and mid.operators == "DEU, ESP"
    assert mid.designer == "Germany" and mid.guidance == "TV; Laser"
    assert book.pages == {}
    path = tmp_path / "g.xlsx"
    write_glossary_xlsx(book, path)
    wb = openpyxl.load_workbook(path)
    assert wb.sheetnames == ["Glossary"]
    ws = wb["Glossary"]
    assert [c.value for c in ws[1]] == GLOSSARY_COLUMNS == [
        "Family", "Designer country", "Guidance group", "Designations", "Operators"]
    assert ws.max_row == 4 and ws.freeze_panes == "B2" and ws["A1"].font.b


def test_build_books_gives_colliding_families_their_own_sheets():
    rows = [mk("AN/AAQ-28", row=2, store="a"), mk("AN-AAQ-28", row=3, store="b")]
    overrides = {"AN/AAQ-28": "AN/AAQ-28", "AN-AAQ-28": "AN-AAQ-28"}
    books = build_books(rows, [("Bombs", 2, "a", "USA"), ("Bombs", 3, "b", "ISR")], {},
                        {"AN/AAQ-28": "United States", "AN-AAQ-28": "Israel"}, overrides)
    gl = books["Bombs"].glossary
    assert [(g.family, g.sheet_name, g.operators) for g in gl] == [
        ("AN-AAQ-28", "AN-AAQ-28", "ISR"), ("AN/AAQ-28", "AN-AAQ-28 2", "USA")]
    assert {s: [r.store for r in g] for s, g in books["Bombs"].groups.items()} == {"AN-AAQ-28": ["b"], "AN-AAQ-28 2": ["a"]}


def test_page_dropdown_covers_data_rows_only(tmp_path):
    from famref.pages import PageRow
    from famref.xlsx_out import write_pages_xlsx

    book = CategoryBook("Bombs", [GlossaryRow("X", "X", "United States", "", "X-1, X-2", "USA")])
    book.pages = {"X": [PageRow(True, "X-1"), PageRow(False, "X-1", "USA"), PageRow(False, "X-1", "GBR"),
                        PageRow(True, "X-2"), PageRow(False, "X-2", "USA")]}
    write_pages_xlsx(book, tmp_path / "p.xlsx")
    ws = openpyxl.load_workbook(tmp_path / "p.xlsx")["X"]
    (dv,) = ws.data_validations.dataValidation
    assert sorted(str(r) for r in dv.sqref.ranges) == ["H3:H4", "H6"]


def test_out_dir_follows_the_environment(monkeypatch, tmp_path):
    import importlib

    import famref.books as books_mod

    monkeypatch.setenv("FAMREF_OUT_DIR", str(tmp_path))
    try:
        assert importlib.reload(books_mod).OUT_DIR == tmp_path
    finally:
        monkeypatch.delenv("FAMREF_OUT_DIR")
        importlib.reload(books_mod)
    assert str(books_mod.OUT_DIR) == "/mnt/user-data/outputs/family_ref"
