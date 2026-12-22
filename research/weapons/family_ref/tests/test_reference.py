"""The reference layer: Pods and racks laid out by type, with the Fuel tanks page (2026-12-15)."""
import collections
import re

import pytest
from openpyxl import load_workbook

from famref.families import ROOT

EXPECTED_PAGES = [
    ("Fuel tanks", "Fuel tanks"),
    ("Pods", "Active electronic jamming pods"),
    ("Pods", "Chaff dispenser pods"),
    ("Pods", "Defensive jamming pods"),
    ("Pods", "ELINT and ESM pods"),
    ("Pods", "Guidance and data-link pods"),
    ("Pods", "Gun pods"),
    ("Pods", "Reconnaissance modules"),
    ("Pods", "Refueling units"),
    ("Pods", "Sensor and acquisition pods"),
    ("Racks", "Bomb racks"),
    ("Racks", "Launch rails"),
    ("Racks", "Rocket and missile pods"),
]


@pytest.fixture(scope="module")
def book():
    from famref.v3model import v3_books

    return v3_books(ROOT)["Pods and racks"]


@pytest.fixture(scope="module")
def typed(book):
    from famref.reference import typed_pages

    return typed_pages("08", ROOT, book)


def test_thirteen_type_pages_in_three_categories(typed):
    assert [(p.category, p.type) for p in typed] == EXPECTED_PAGES


def test_every_row_of_the_family_pages_is_on_exactly_one_type_page(typed, book):
    old = collections.Counter(r for rows in book.pages.values() for r in rows)
    new = collections.Counter(r for p in typed if p.category != "Fuel tanks" for r in p.rows)
    assert new == old
    assert sum(len(p.items) for p in typed if p.category != "Fuel tanks") == len(book.glossary) == 82


def test_a_family_keeps_its_blocks_together_in_page_order(typed, book):
    page = {p.type: p for p in typed}["Rocket and missile pods"]
    item = next(i for i in page.items if i.family == "UB-16")
    assert list(item.rows) == book.pages["UB-16"]
    start = page.start(item)
    assert page.rows[start:start + len(item.rows)] == list(item.rows)
    assert page.rows[start].heading


def test_items_are_sorted_by_designer_country_then_name(typed):
    from famref.reference import item_key

    for p in typed:
        keys = [item_key(i) for i in p.items]
        assert keys == sorted(keys), p.type
    bombs = {p.type: p for p in typed}["Bomb racks"]
    assert [i.designer for i in bombs.items][:5] == ["China"] * 5
    assert [i.family for i in bombs.items][:3] == ["2-bomb rack (China)", "3-bomb rack (China)", "4-bomb rack (China)"]


@pytest.mark.parametrize("family, type_", [
    ("D-704", "Refueling units"), ("SUU-23", "Gun pods"), ("MER (United States)", "Bomb racks"),
    ("AWW-9", "Guidance and data-link pods"), ("BOZ chaff pod", "Chaff dispenser pods"),
    ("SRS-14", "ELINT and ESM pods"), ("ALQ-99", "Active electronic jamming pods"),
    ("ALQ-131", "Defensive jamming pods"), ("Litening", "Sensor and acquisition pods"),
    ("TARPS Pod", "Reconnaissance modules"), ("AKU-58", "Launch rails"), ("LAU-10", "Rocket and missile pods"),
])
def test_where_a_family_is_sorted(typed, family, type_):
    where = {i.family: p.type for p in typed for i in p.items if p.category != "Fuel tanks"}
    assert where[family] == type_


def test_a_family_missing_from_the_sorting_table_is_refused(book):
    from famref.reference import SortingError, load_types, regroup

    types = load_types("08", ROOT)
    with pytest.raises(SortingError, match="LAU-10"):
        regroup(book, {f: t for f, t in types.items() if f != "LAU-10"})
    with pytest.raises(SortingError, match="No such family"):
        regroup(book, {**types, "No such family": ("Pods", "Gun pods")})


def test_type_names_are_valid_sheet_names(typed):
    names = [p.type for p in typed]
    assert len({n.casefold() for n in names}) == len(names)
    for n in names:
        assert len(n) <= 31 and not re.search(r"[:\\/?*\[\]]", n) and n.casefold() != "glossary"


def test_fuel_tanks_page_holds_every_master_tank_row_once_without_the_d704(typed):
    page = typed[0]
    rows = [r for r in page.rows if not r.heading]
    assert len(rows) == 66
    assert len({r.from_row for r in rows}) == 66 and {r.from_row[0] for r in rows} == {"Fuel tanks"}
    stores = [s.strip() for r in rows for s in r.stores.split(",")]
    assert len(stores) == 68 and len(set(stores)) == 68 and "usn_d-704" not in stores
    assert all(r.designer for r in rows)


def test_a_fuel_tank_block_copies_the_master_row(typed):
    page = typed[0]
    item = next(i for i in page.items if i.family == "3000 l. Droptank")
    assert (item.designer, item.designations, item.operators) == ("Soviet Union / Russia", "wp_fueltank3000_w", "SUN")
    heading, row = item.rows
    assert heading.heading and heading.designation == "3000 l. Droptank"
    assert (row.designation, row.operator, row.operator_country, row.ioc, row.foc, row.stores, row.from_row) == (
        "3000 l. Droptank", "SUN", "Soviet Union / Russia", 1973, 1975, "wp_fueltank3000_w", ("Fuel tanks", row.from_row[1]))
    assert row.confidence in ("High", "Medium", "Low") and row.date_basis


def test_tanks_of_one_name_and_country_share_a_block_and_an_unfielded_tank_has_no_code(typed):
    page = typed[0]
    soviet = [i for i in page.items if i.family == "800 l. Droptank" and i.designer == "Soviet Union / Russia"]
    assert len(soviet) == 1 and [r.stores for r in soviet[0].rows if not r.heading] == [
        "wp_fueltank800_f", "wp_fueltank800_w", "wp_tank_800_ko-45"]
    tsr = next(i for i in page.items if i.designations == "tsr_tank_450")
    assert [r.operator for r in tsr.rows if not r.heading] == [""] and tsr.operators == ""
    unnamed = next(i for i in page.items if i.designations == "usn_tank_280_f-14")
    assert unnamed.family == "usn_tank_280_f-14"


@pytest.fixture(scope="module")
def xlsx(tmp_path_factory):
    from famref.excel_out import write_reference

    return load_workbook(write_reference("08", tmp_path_factory.mktemp("xl")))


def test_excel_sheets_are_the_glossary_and_the_type_pages(xlsx, typed):
    assert xlsx.sheetnames == ["Glossary"] + [p.type for p in typed]
    gl = xlsx["Glossary"]
    assert [c.value for c in gl[1]][:6] == ["Designer country", "Family", "Category", "Type", "Designations", "Operators"]
    assert gl.freeze_panes == "B2"


def test_glossary_lists_every_item_and_links_to_its_block(xlsx, typed):
    gl = xlsx["Glossary"]
    expect = {(p.type, i.designer, i.family, i.designations): i for p in typed for i in p.items}
    seen = 0
    for row in gl.iter_rows(min_row=2):
        designer, family, category, type_, designations, operators = row[:6]
        if family.value is None:
            # a group row: "Category: Type" (or the category alone), linked to the page
            assert designer.font.b and designer.hyperlink.location.endswith("!A1")
            continue
        item = expect.pop((type_.value, designer.value, family.value, designations.value))
        seen += 1
        assert operators.value == (item.operators or None)
        sheet, cell = re.fullmatch(r"'(.+)'!(A\d+)", family.hyperlink.location).groups()
        assert sheet == type_.value
        target = xlsx[sheet][cell]
        assert target.value == item.rows[0].designation and target.font.b
        assert category.value == next(p.category for p in typed if p.type == type_.value)
    assert not expect and seen == sum(len(p.items) for p in typed)


def test_a_type_page_keeps_the_v3_block_layout(xlsx):
    ws = xlsx["Refueling units"]
    assert ws["A1"].value == "◀ Glossary" and ws["A1"].hyperlink.location == "'Glossary'!A1"
    assert [ws.cell(3, c).value for c in (1, 2, 4, 5, 6)] == ["Designation", "Designer", "Local designation", "IOC", "FOC"]
    assert ws["A4"].value == "D-704 Refueling Pod" and ws["B4"].value == "United States"
    assert [ws.cell(9, c).value for c in range(11, 15)] == ["ProbeAndDrogue", 23, 5, 0.25]
    assert ws.freeze_panes == "B4"
    tanks = xlsx["Fuel tanks"]
    assert tanks["A4"].value == "1817 l. Droptank" and tanks["B4"].value == "Canada"
    assert tanks["A9"].value == "rcaf_cf-18_tank_1820" and tanks["D9"].value == "Fueltank" and tanks["F9"].value == 1412
