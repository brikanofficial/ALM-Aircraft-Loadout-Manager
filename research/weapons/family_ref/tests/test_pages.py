import openpyxl
import pytest

from famref.books import CategoryBook, GlossaryRow, build_books
from famref.model import MasterRow
from famref.operators import Evidence
from famref.pages import PageFamily, PageRow, build_pages, page_families
from famref.xlsx_out import write_pages_xlsx

PAGE_COLUMNS = ["Designation", "Operator", "Operator country", "Local designation", "IOC", "FOC",
                "First test", "Confidence", "Store(s) in game", "Date basis", "Sources / notes"]


def mk(name, tab="Air-to-air missiles", country="United States", row=2, store="s", **kw):
    base = dict(tab=tab, row=row, guidance="IR", country=country, name=name, native=None, nato=None,
                nickname=None, store=store, source=None, first_test=None, ioc=1970, foc=1972,
                date_sources="src", date_basis="basis", notes=None, game_dates=None)
    base.update(kw)
    return MasterRow(**base)


def ev(code, designation, kind="moved", from_row=None, family="AIM-9", **kw):
    base = dict(family=family, designation=designation, code=code, kind=kind, confidence="Medium",
                from_row=from_row)
    base.update(kw)
    return Evidence(**base)


def test_page_order():
    rows = [
        mk("AIM-9B", row=2, store="usn_aim-9b"),
        mk("RB24J", country="Sweden", row=3, store="swe_rb24j"),
        mk("AIM-9J", row=4, store="usaf_aim-9j"),
        mk("AIM-9J", country="Germany", row=5, store="ger_aim-9j"),
        mk("AIM-9J", country="France", row=6, store="fra_aim-9j"),
    ]
    local = {"RB24J": "AIM-9J"}
    fams = {"AIM-9": PageFamily("AIM-9", "United States", rows)}
    evidence = [
        ev("USA", "AIM-9B", "designer", ("Air-to-air missiles", 2)),
        ev("SWE", "AIM-9J", "moved", ("Air-to-air missiles", 3), local_name="RB24J"),
        ev("USA", "AIM-9J", "designer", ("Air-to-air missiles", 4)),
        ev("DEU", "AIM-9J", "moved", ("Air-to-air missiles", 5)),
        ev("FRA", "AIM-9J", "moved", ("Air-to-air missiles", 6)),
        ev("NOR", None, "sipri", None, confidence="High", ioc=1980),
    ]
    pages = build_pages(fams, evidence, local)["AIM-9"]
    heads = [p.designation for p in pages if p.heading]
    assert heads == ["AIM-9B", "AIM-9J", "AIM-9 (variant not stated)"]
    j = pages.index(next(p for p in pages if p.heading and p.designation == "AIM-9J"))
    block = pages[j + 1:j + 5]
    assert [p.operator for p in block] == ["USA", "DEU", "FRA", "SWE"]
    assert block[3].local_designation == "RB24J" and block[3].from_row == ("Air-to-air missiles", 3)
    assert pages[-1].operator == "NOR" and pages[-1].from_row is None
    assert not any(p.heading for p in block)


def test_research_pending():
    rows = [mk("Litening", country="Spain", row=3, store="spa_litening")]
    fams = {"Litening": PageFamily("Litening", "Israel", rows)}
    evidence = [ev("ESP", "Litening", "moved", ("Air-to-air missiles", 3), family="Litening")]
    pages = build_pages(fams, evidence, {})["Litening"]
    assert [p.heading for p in pages] == [True, False, False]
    d = pages[1]
    assert d.operator == "ISR" and d.operator_country == "Israel"
    assert d.ioc is None and d.foc is None and d.first_test is None
    assert d.sources == "designer dates: research pending" and d.from_row is None
    assert pages[2].operator == "ESP" and pages[2].ioc == 1970


def test_designation_designer_overrides_family_designer():
    rows = [mk("AIM-9JULI", country="Spain", row=3)]
    fams = {"AIM-9": PageFamily("AIM-9", "United States", rows)}
    pages = build_pages(fams, [ev("ESP", "AIM-9JULI", "moved", ("Air-to-air missiles", 3))], {},
                        {"AIM-9JULI": "Germany"})["AIM-9"]
    assert pages[1].operator == "DEU" and pages[1].sources == "designer dates: research pending"


def _book(rows, designer="United States"):
    fams = {"F": PageFamily("F", designer, rows)}
    evidence = [ev("USA", r.name, "designer", (r.tab, r.row), family="F") for r in rows]
    pages = build_pages(fams, evidence, {})
    book = CategoryBook(rows[0].tab, [GlossaryRow("F", "F", designer, "", "", "USA")], pages, {"F": rows})
    return book


def test_check_books():
    from famref.verify import check_books

    rows = [mk("A-1", row=2), mk("A-2", row=3), mk("Tank", tab="Fuel tanks", row=2)]
    book = _book(rows[:2])
    assert check_books(rows, {"Air-to-air missiles": book}) == []
    # missing row
    book.pages["F"] = [p for p in book.pages["F"] if p.from_row != ("Air-to-air missiles", 3)]
    assert any("row 3" in p and "no page" in p for p in check_books(rows, {"Air-to-air missiles": book}))
    # duplicate
    book = _book(rows[:2])
    book.pages["F"].append(book.pages["F"][1])
    assert any("2 page rows" in p for p in check_books(rows, {"Air-to-air missiles": book}))
    # too many pages
    book = _book(rows[:2])
    book.pages = {f"S{i}": book.pages["F"] for i in range(200)}
    assert any("200 pages" in p for p in check_books(rows, {"Air-to-air missiles": book}))
    # designer dates differ from the master row
    book = _book(rows[:2])
    book.pages["F"][1] = PageRow(False, "A-1", "USA", "United States", ioc=1999, foc=1972,
                                 from_row=("Air-to-air missiles", 2))
    assert any("IOC" in p for p in check_books(rows, {"Air-to-air missiles": book}))


def test_page_families_and_pages_xlsx(tmp_path):
    rows = [mk("Zeta-1", tab="Bombs", row=2, store="a"), mk("Zeta-2", tab="Bombs", row=3, store="b")]
    books = build_books(rows, [("Bombs", 2, "a", "USA"), ("Bombs", 3, "b", "USA")], {}, {"Zeta": "United States"},
                        {"Zeta-1": "Zeta", "Zeta-2": "Zeta"})
    book = books["Bombs"]
    fams = page_families(book)
    assert list(fams) == ["Zeta"] and fams["Zeta"].designer == "United States"
    book.pages = build_pages(fams, [ev("USA", "Zeta-1", "designer", ("Bombs", 2), family="Zeta"),
                                    ev("USA", "Zeta-2", "designer", ("Bombs", 3), family="Zeta")], {})
    path = tmp_path / "p.xlsx"
    write_pages_xlsx(book, path)
    wb = openpyxl.load_workbook(path)
    assert wb.sheetnames == ["Zeta"]
    ws = wb["Zeta"]
    assert [c.value for c in ws[1]] == PAGE_COLUMNS and ws[1][0].font.b
    assert ws.freeze_panes == "B2"
    assert ws["A2"].value == "Zeta-1" and ws["A2"].font.b and ws["A2"].fill.fgColor.rgb.endswith("D9D9D9")
    assert ws["B3"].value == "USA" and ws["E3"].value == 1970
    dv = ws.data_validations.dataValidation[0]
    assert dv.type == "list" and dv.formula1 == '"High,Medium,Low"' and "H3" in dv.sqref


def test_glossary_link_edits():
    import pytest

    from famref.links import glossary_link_edits

    g = [GlossaryRow("A [x]", "A x", "France", "IR", "A-1", "FRA"), GlossaryRow("B", "B", "", "", "B-1", "")]
    book = CategoryBook("Bombs", g)
    frag = {"A x": "#gid=1", "B": "#gid=2"}
    e = glossary_link_edits(book, frag, "https://u", live_last=5)
    assert e[0]["topLeft"] == "A2" and e[0]["sheet"] == "Glossary"
    assert e[0]["rows"][0] == [{"markdown": "[A \\[x\\]](https://u#gid=1)"}, "France", "IR", "A-1", "FRA"]
    assert e[0]["rows"][1][1:] == [None, None, "B-1", None]
    assert e[1]["topLeft"] == "A4" and len(e[1]["rows"]) == 2
    assert len(glossary_link_edits(book, frag, "https://u")) == 1
    with pytest.raises(KeyError):
        glossary_link_edits(book, {"B": "#x"}, "https://u")


def test_pending_row_despite_hidden_sheet_designer_row():
    """A moved master row whose designer has only a hidden-sheet row still gets the pending row."""
    rows = [mk("GBU-49", country="Sweden", row=3, store="mr_gripen_gbu49", tab="Bombs")]
    fams = {"GBU-49": PageFamily("GBU-49", "United States", rows)}
    evidence = [ev("SWE", "GBU-49", "moved", ("Bombs", 3), family="GBU-49"),
                ev("USA", "GBU-49", "moved", None, family="GBU-49", sources="hidden sheet, from Bombs row 32")]
    pages = build_pages(fams, evidence, {}, moved_rows={("Bombs", 3)})["GBU-49"]
    assert [(p.operator, p.sources) for p in pages[1:]][:2] == [
        ("USA", "designer dates: research pending"), ("USA", "hidden sheet, from Bombs row 32")]
    assert pages[3].operator == "SWE"
    # Not a moved row: the hidden-sheet designer row stands in, no pending row.
    plain = build_pages(fams, evidence, {})["GBU-49"]
    assert all(p.sources != "designer dates: research pending" for p in plain)


def test_check_books_reverse_glossary_check():
    """Fix wave, fix 3: every page code (not pending, not blank) is in its Glossary row."""
    from famref.verify import check_books

    rows = [mk("A-1", row=2), mk("A-2", row=3)]
    book = _book(rows)
    book.pages["F"].append(PageRow(False, "A-2", "NOR", "Norway", ioc=1980, sources="SIPRI"))
    assert any("NOR" in p and "not in its Glossary" in p
               for p in check_books(rows, {"Air-to-air missiles": book}))
    book = _book(rows)
    book.pages["F"].append(PageRow(False, "A-2", "DEU", "Germany", sources="designer dates: research pending"))
    book.pages["F"].append(PageRow(False, "A-2", "", "Norway", ioc=1980, sources="x"))
    assert check_books(rows, {"Air-to-air missiles": book}) == []


def test_glossary_operators_from_pages():
    from famref.pages import glossary_from_pages

    rows = [mk("A-1", row=2), mk("A-2", row=3)]
    book = _book(rows)
    book.pages["F"] += [PageRow(False, "A-2", "NOR", "Norway", ioc=1980, sources="SIPRI"),
                        PageRow(False, "A-2", "DEU", "Germany", sources="designer dates: research pending"),
                        PageRow(False, "A-2", "", "Spain", sources="x")]
    glossary_from_pages({"Air-to-air missiles": book})
    assert book.glossary[0].operators == "NOR, USA"


def test_check_own_codes_finds_own_evidence_that_landed_nowhere():
    from famref.operators import Evidence
    from famref.verify import check_own_codes

    r = MasterRow("Bombs", 2, None, "United States", "X-1", None, None, None, "s", None, None, 1980, None,
                  "src", None, None, None)
    ok = Evidence("X", "X-1", "USA", "designer", "High", ioc=1980, from_row=("Bombs", 2))
    lost = Evidence("X", "X-1", "USA", "designer", "High", ioc=1980, from_row=("Bombs", 3))
    tank = MasterRow("Fuel tanks", 4, None, "France", "T", None, None, None, "t", None, None, 1980, None,
                     "src", None, None, None)
    tank_ev = Evidence("T", "T", "FRA", "designer", "High", ioc=1980, from_row=("Fuel tanks", 4))

    class Book:
        pages = {"X": [PageRow(True, "X-1"), PageRow(False, "X-1", "USA", from_row=("Bombs", 2))]}

    rows = [r, tank, MasterRow(**{**r.__dict__, "row": 3, "store": "s3"})]
    assert check_own_codes([ok, tank_ev], rows, {"Bombs": Book()}) == []
    assert check_own_codes([ok, lost], rows, {"Bombs": Book()}) == [
        "Bombs row 3: its own evidence (USA) is on no page row"]


def test_real_pages_d704_as11a_and_rows_without_a_code():
    from famref import operators
    from famref.pages import build_all
    from famref.verify import check_own_codes

    rows, books = build_all()
    _r, counted, _n, _s = operators.collect()
    assert check_own_codes(counted, rows, books) == []
    d704 = [p for p in books["Pods and racks"].pages["D-704"] if p.from_row]
    assert [(p.from_row[0], p.operator, p.stores) for p in d704] == [("Fuel tanks", "USA", "usn_d-704")]
    kh58 = books["Air-to-surface missiles"].pages["Kh-58"]
    as11a = [p for p in kh58 if p.stores == "wp_as-11a"]
    assert len(as11a) == 1 and as11a[0].designation == "AS-11A" and any(
        p.heading and p.designation == "AS-11A" for p in kh58)
    # a master row with no IOC year is on its page without an operator code, with its country
    l_i = next(p for p in books["Air-to-air missiles"].pages["AIM-9"] if p.from_row and p.stores == "ger_aim-9l-i")
    assert (l_i.operator, l_i.operator_country, l_i.ioc, l_i.from_row) == ("", "Germany", None, ("Air-to-air missiles", 12))
