
import pytest

from famref.books import GLOSSARY_COLUMNS, CategoryBook, GlossaryRow
from famref.layout import (GLOSSARY_V2_COLUMNS, V1, V2, guidance_order, page_row_number,
                           render_glossary, render_page)
from famref.model import MasterRow
from famref.pages import PAGE_COLUMNS, PageRow, page_cells

H = lambda d: PageRow(heading=True, designation=d)
D = lambda d, op="USA": PageRow(heading=False, designation=d, operator=op, operator_country="United States")


def _m(tab, row, guidance, heading=False):
    return MasterRow(tab, row, guidance, None, None, None, None, None, None, None,
                     None, None, None, None, None, None, None, heading=heading)


def test_v1_page_is_header_then_rows():
    rows = [H("A"), D("A"), H("B"), D("B")]
    out = render_page(rows, V1)
    assert [r.kind for r in out] == ["header", "heading", "data", "heading", "data"]
    assert list(out[0].cells) == PAGE_COLUMNS
    assert [r.index for r in out] == [None, 0, 1, 2, 3]
    assert list(out[2].cells) == page_cells(rows[1])


def test_v2_page_has_link_header_and_two_gap_rows_before_later_headings():
    out = render_page([H("A"), D("A"), H("B"), D("B"), H("C"), D("C")], V2, link="https://x/a#sheet-g")
    assert [r.kind for r in out] == ["link", "header", "heading", "data", "gap", "gap", "heading",
                                     "data", "gap", "gap", "heading", "data"]
    assert out[0].cells[0] == {"markdown": "[◀ Glossary](https://x/a#sheet-g)"}
    assert list(out[1].cells) == PAGE_COLUMNS
    assert all(len(r.cells) == len(PAGE_COLUMNS) for r in out)
    assert all(c is None for c in out[4].cells)
    assert out[4].index is None and out[6].index == 2


def test_v2_single_variant_page_has_no_gap():
    assert [r.kind for r in render_page([H("A"), D("A")], V2, link="u")] == ["link", "header", "heading", "data"]


def test_v2_page_needs_link():
    with pytest.raises(ValueError):
        render_page([H("A"), D("A")], V2)


def test_page_must_start_with_a_heading():
    with pytest.raises(ValueError):
        render_page([D("A")], V2, link="u")
    with pytest.raises(ValueError):
        render_page([D("A")], V1)
    with pytest.raises(ValueError):
        page_row_number([D("A")], 0, V2)


def test_page_row_numbers():
    rows = [H("A"), D("A"), H("B"), D("B")]
    assert [page_row_number(rows, i, V1) for i in range(4)] == [2, 3, 4, 5]
    assert [page_row_number(rows, i, V2) for i in range(4)] == [3, 4, 7, 8]


def test_page_row_numbers_match_rendering():
    rows = [H("A"), D("A"), D("A", "FRA"), H("B"), D("B"), H("C"), D("C")]
    out = render_page(rows, V2, link="u")
    for i in range(len(rows)):
        assert out[page_row_number(rows, i, V2) - 1].index == i


def test_guidance_order_blocks_then_count_then_alphabetical():
    rows = [_m("Bombs", 9, "Laser"), _m("Bombs", 5, "IR homing"), _m("Bombs", 3, "Unguided / none"),
            _m("Bombs", 4, ""), _m("Bombs", 7, None), _m("Bombs", 12, "IR homing"),
            _m("Missiles", 1, "Radar")]
    # one block: most rows first, then count descending, then A-Z
    assert guidance_order(rows, "Bombs") == ["IR homing", "Laser", "Unguided / none"]


def test_guidance_order_excludes_heading_labels():
    rows = [_m("Bombs", 1, "0 = None", heading=True), _m("Bombs", 2, "Laser"),
            _m("Bombs", 3, "1 = TV", heading=True), _m("Bombs", 4, "Laser")]
    assert guidance_order(rows, "Bombs") == ["Laser"]


def test_guidance_order_minority_value_first_in_block_comes_after_majority():
    rows = [_m("Bombs", 1, "x", heading=True), _m("Bombs", 2, "GPS"), _m("Bombs", 3, "Unguided"),
            _m("Bombs", 4, "Unguided"), _m("Bombs", 5, "Unguided")]
    assert guidance_order(rows, "Bombs") == ["Unguided", "GPS"]


def test_guidance_order_block_order_beats_counts():
    rows = [_m("Bombs", 1, "x", heading=True), _m("Bombs", 2, "Laser"),
            _m("Bombs", 3, "y", heading=True), _m("Bombs", 4, "Unguided"), _m("Bombs", 5, "Unguided"),
            _m("Bombs", 6, "Laser"), _m("Bombs", 7, "alpha"), _m("Bombs", 8, "Beta")]
    # Laser belongs to block 0 (first appearance); block 1: Unguided (2), then alpha, Beta (1 each, A-Z)
    assert guidance_order(rows, "Bombs") == ["Laser", "Unguided", "alpha", "Beta"]


def _book():
    return CategoryBook("T", [
        GlossaryRow("AGM-65", "AGM-65", "United States", "IR homing; Laser; TV", "AGM-65A", "USA"),
        GlossaryRow("Kh-29", "Kh-29", "Soviet Union / Russia", "Laser; TV", "Kh-29L", "SUN"),
        GlossaryRow("AS.30", "AS.30", "France", "Laser", "AS.30L", "FRA")], {}, {})


def test_v2_glossary_groups_sorts_and_repeats_multi_guidance_families():
    out = render_glossary(_book(), V2, order=["IR homing", "Laser", "TV"],
                          family_link=lambda g: f"u#{g.sheet_name}")
    assert list(out[0].cells) == GLOSSARY_V2_COLUMNS
    assert out[0].kind == "header"
    labels = [(r.kind, r.cells[0], r.cells[1]) for r in out[1:]]
    assert labels == [("group", "IR homing", None), ("data", "United States", {"markdown": "[AGM-65](u#AGM-65)"}),
                      ("group", "Laser", None), ("data", "France", {"markdown": "[AS.30](u#AS.30)"}),
                      ("data", "Soviet Union / Russia", {"markdown": "[Kh-29](u#Kh-29)"}),
                      ("data", "United States", {"markdown": "[AGM-65](u#AGM-65)"}),
                      ("group", "TV", None), ("data", "Soviet Union / Russia", {"markdown": "[Kh-29](u#Kh-29)"}),
                      ("data", "United States", {"markdown": "[AGM-65](u#AGM-65)"})]
    assert out[2].cells[2] == "IR homing; Laser; TV"
    assert out[2].cells[3:] == ("AGM-65A", "USA")
    assert out[2].index == 0 and out[1].index is None
    assert all(len(r.cells) == 5 for r in out)


def test_v2_glossary_unknown_and_empty_guidance_are_kept():
    book = CategoryBook("T", [
        GlossaryRow("A", "A", "France", "Laser", "a", "FRA"),
        GlossaryRow("B", "B", "France", "Zed; Alpha", "b", "FRA"),
        GlossaryRow("C", "C", "France", "", "c", "FRA")], {}, {})
    out = render_glossary(book, V2, order=["Laser"])
    groups = [r.cells[0] for r in out if r.kind == "group"]
    assert groups == ["Laser", "Alpha", "Zed", "No guidance listed"]
    assert out[-1].cells[1] == "C" and out[-1].cells[2] is None
    assert render_glossary(book, V2)[1].cells[0] == "Alpha"  # order=None: all A-Z


def test_family_without_page_is_plain_text():
    out = render_glossary(_book(), V2, order=["Laser"], family_link=lambda g: None)
    assert [r.cells[1] for r in out if r.kind == "data"] == [
        "AS.30", "Kh-29", "AGM-65", "AGM-65", "Kh-29", "AGM-65"]  # plain text, no markdown dicts
    out = render_glossary(_book(), V1)
    assert out[1].cells[0] == "AGM-65"


def test_family_link_escapes_markdown():
    book = CategoryBook("T", [GlossaryRow("X [1] (a)", "X", "France", "Laser", "", "")], {}, {})
    out = render_glossary(book, V2, order=["Laser"], family_link=lambda g: "u")
    assert out[2].cells[1] == {"markdown": "[X \\[1\\] \\(a\\)](u)"}


def test_v2_sort_is_case_insensitive():
    book = CategoryBook("T", [GlossaryRow("b", "b", "france", "L", "", ""), GlossaryRow("A", "A", "France", "L", "", ""),
                              GlossaryRow("a", "a", "France", "L", "", "")], {}, {})
    out = render_glossary(book, V2, order=["L"])
    assert [r.cells[1] for r in out if r.kind == "data"] == ["A", "a", "b"]


def test_v1_glossary_matches_todays_columns():
    out = render_glossary(_book(), V1, family_link=lambda g: None if g.family == "Kh-29" else f"u#{g.sheet_name}")
    assert out[0].kind == "header" and list(out[0].cells) == GLOSSARY_COLUMNS
    assert [r.kind for r in out[1:]] == ["data"] * 3
    assert [r.index for r in out[1:]] == [0, 1, 2]
    assert out[1].cells == ({"markdown": "[AGM-65](u#AGM-65)"}, "United States", "IR homing; Laser; TV", "AGM-65A", "USA")
    assert out[2].cells[0] == "Kh-29"
