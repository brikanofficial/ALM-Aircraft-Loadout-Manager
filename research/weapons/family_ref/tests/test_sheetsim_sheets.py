"""sheetsim: addSheet, deleteSheet, moveSheets and makeDropdown; edits.weight for the new kinds."""
import pytest

from famref.edits import MAX_EDITS, weight
from famref.sheetsim import plain, simulate_book

DD = [{"label": l, "color": {"kind": "none"}} for l in ("High", "Medium", "Low")]


def book():
    return {"Glossary": [(plain(), ("a", None))], "B": [(plain(), ("x", None))]}


def test_add_sheet_is_blank_1000_by_26_and_goes_last():
    got = simulate_book(book(), [{"kind": "addSheet", "name": "New"}])
    assert list(got) == ["Glossary", "B", "New"]
    assert len(got["New"]) == 1000 and all(len(c) == 26 and not any(c) for _f, c in got["New"])
    with pytest.raises(ValueError, match="already"):
        simulate_book(book(), [{"kind": "addSheet", "name": "b"}])


def test_move_sheets_keeps_the_order_the_edit_says():
    edits = [{"kind": "addSheet", "name": "C"}, {"kind": "addSheet", "name": "D"},
             {"kind": "moveSheets", "sheets": ["C"], "afterSheet": "Glossary"},
             {"kind": "moveSheets", "sheets": ["D"], "afterSheet": "C"}]
    assert list(simulate_book(book(), edits)) == ["Glossary", "C", "D", "B"]
    assert list(simulate_book(book(), [{"kind": "moveSheets", "sheets": ["B"], "afterSheet": None}])) == ["B", "Glossary"]
    with pytest.raises(ValueError):
        simulate_book(book(), [{"kind": "moveSheets", "sheets": ["Zed"], "afterSheet": None}])


def test_delete_sheet_and_edits_on_a_deleted_sheet_are_refused():
    assert list(simulate_book(book(), [{"kind": "deleteSheet", "sheet": "B"}])) == ["Glossary"]
    with pytest.raises(ValueError):
        simulate_book(book(), [{"kind": "deleteSheet", "sheet": "B"}, {"kind": "writeCells", "sheet": "B", "topLeft": "A1", "rows": [["q"]]}])
    with pytest.raises(ValueError):
        simulate_book(book(), [{"kind": "deleteSheet", "sheet": "Nope"}])


def test_make_dropdown_sets_the_flag_on_h_and_refuses_other_text():
    b = {"S": [(plain(), tuple([None] * 8)) for _ in range(5)]}
    ok = [{"kind": "writeCells", "sheet": "S", "topLeft": "H2", "rows": [["High"], [None], ["Low"]]},
          {"kind": "makeDropdown", "sheet": "S", "range": "H2:H4", "options": DD}]
    got = simulate_book(b, ok)["S"]
    assert [f["dropdown"] for f, _c in got] == [False, True, True, True, False]
    bad = [{"kind": "writeCells", "sheet": "S", "topLeft": "H2", "rows": [["Maybe"]]},
           {"kind": "makeDropdown", "sheet": "S", "range": "H2", "options": DD}]
    with pytest.raises(ValueError, match="none of its options"):
        simulate_book(b, bad)
    for rng in ("G2:G3", "H2:I3", "H9"):
        with pytest.raises(ValueError):
            simulate_book(b, [{"kind": "makeDropdown", "sheet": "S", "range": rng, "options": DD}])
    with pytest.raises(ValueError, match="options"):
        simulate_book(b, [{"kind": "makeDropdown", "sheet": "S", "range": "H2", "options": DD[:2]}])


def test_new_kinds_weigh_like_inserted_rows():
    for kind in ("addSheet", "deleteSheet", "makeDropdown"):
        assert weight({"kind": kind}) == 4
    assert weight({"kind": "moveSheets"}) == 1 and MAX_EDITS == 64
