import pytest

from famref.layout import (OPERATOR_HEADER, V3_HEADER, grid_v3, page_row_number_v3, render_page_v3)
from famref.pages import PageRow
from famref.specs import SpecRow

LINK = "https://example.test/glossary"
OPTIONS = [("General", "Mass"), ("General", "Name"), ("Physics", "Speed")]


def specs(rows):
    stores = [s.strip() for r in rows for s in r.stores.split(",") if s.strip()]
    stores = list(dict.fromkeys(stores))
    return [SpecRow(s, "Base", "✓ 2 aircraft" if s == "a" else "", (1, "'x", None)) for s in stores]


def heading(name):
    return PageRow(True, name)


def designer(name, code="USA", **kw):
    return PageRow(False, name, operator=code, operator_country="United States", ioc=1972, foc=1975,
                   first_test=1970, confidence="High", date_basis="basis", sources="src",
                   designer=True, **kw)


def op(name, code="GBR", **kw):
    return PageRow(False, name, operator=code, operator_country="Britain", stores="a", **kw)


def kinds(r):
    return [x.kind for x in r]


def page_one():
    return [heading("MK 46"), designer("MK 46", stores="a, b"), op("Mk 46 UK")]


def test_page_top_rows_and_header():
    r = render_page_v3(page_one(), LINK, OPTIONS, specs)
    assert kinds(r)[:3] == ["link", "top-blank", "header"]
    assert r[0].cells[0] == {"markdown": f"[◀ Glossary]({LINK})"}
    assert r[2].cells[:11] == tuple(V3_HEADER)
    assert V3_HEADER == ["Designation", "Designer", None, "Local designation", "IOC", "FOC", "First test", "Confidence",
                         None, "Date basis", "Sources / notes"]
    assert {len(x.cells) for x in r} == {11}


def test_block_order_and_spec_rows():
    r = render_page_v3(page_one(), LINK, OPTIONS, specs)
    assert kinds(r)[3:] == ["heading", "blank", "spec-label", "spec-names", "real-world", "store",
                            "store", "blank", "op-header", "data", "data"]
    label, names, rw = r[5].cells, r[6].cells, r[7].cells
    assert label[:6] == ("Specifications", None, None, "General", None, "Physics")
    assert names[:6] == ("Store", "Source", "Used by ALM", "Mass", "Name", "Speed")
    assert rw[0] == "Real world" and all(c is None for c in rw[1:])


def test_store_rows_follow_real_world_row():
    r = render_page_v3(page_one(), LINK, OPTIONS, specs)
    assert r[8].cells[:6] == ("a", "Base", "✓ 2 aircraft", 1, "'x", None)
    assert r[9].cells[:3] == ("b", "Base", None)
    assert r[10].kind == "blank"


def test_two_blocks_have_two_gap_rows_between():
    rows = page_one() + [heading("Other"), designer("Other")]
    r = render_page_v3(rows, LINK, OPTIONS, specs)
    k = kinds(r)
    i = [n for n, x in enumerate(k) if x == "heading"][1]
    assert k[i - 3:i] == ["data", "gap", "gap"]
    assert k[-1] != "gap"


def test_heading_takes_designer_row_and_codeless_designer_row_is_dropped():
    rows = [heading("X"), designer("X", code=""), op("X UK")]
    r = render_page_v3(rows, LINK, OPTIONS, specs)
    h = r[3].cells
    assert h[:11] == ("X", "United States", None, None, 1972, 1975, 1970, "High", None, "basis", "src")
    assert kinds(r).count("data") == 1
    assert r[-1].cells[1] == "GBR"
    assert page_row_number_v3(r, 1) == 4          # codeless designer -> its heading's row
    assert page_row_number_v3(r, 2) == len(r)
    assert page_row_number_v3(r, 0) == 4
    with pytest.raises(IndexError):
        page_row_number_v3(r, 3)


def test_designer_with_code_in_both_places():
    r = render_page_v3(page_one(), LINK, OPTIONS, specs)
    assert r[3].cells[0] == "MK 46"
    data = [x for x in r if x.kind == "data"]
    assert [x.cells[1] for x in data] == ["USA", "GBR"]
    assert page_row_number_v3(r, 1) == r.index(data[0]) + 1


def test_no_designer_row_leaves_heading_blank():
    r = render_page_v3([heading("Y"), op("Y UK")], LINK, OPTIONS, specs)
    assert r[3].cells[0] == "Y" and all(c is None for c in r[3].cells[1:])


def test_block_without_stores_has_only_table_head():
    rows = [heading("Z"), designer("Z")]
    r = render_page_v3(rows, LINK, OPTIONS, specs)
    assert kinds(r)[3:] == ["heading", "blank", "spec-label", "spec-names", "real-world", "blank",
                            "op-header", "data"]


def test_operator_rows_have_blank_a():
    r = render_page_v3(page_one(), LINK, OPTIONS, specs)
    for x in r:
        if x.kind == "data":
            assert x.cells[0] is None
    oh = [x for x in r if x.kind == "op-header"][0]
    assert oh.cells[:11] == (None,) + tuple(OPERATOR_HEADER)


def test_formats_by_row_kind():
    r = render_page_v3(page_one(), LINK, OPTIONS, specs)
    g = {}
    for x, (fmt, cells) in zip(r, grid_v3(r)):
        assert cells == x.cells
        g.setdefault(x.kind, fmt)
    T, F = True, False
    def f(b=F, fi=F, d=F, w=F):
        return {"bold": b, "fill": fi, "dropdown": d, "wrap": w}
    assert g["heading"] == f(T, T, T)
    assert g["header"] == g["spec-label"] == g["op-header"] == f(T)
    assert g["spec-names"] == f(T, w=T)
    assert g["data"] == f(d=T)
    for k in ("link", "top-blank", "blank", "real-world", "store", "gap"):
        assert g.get(k, f()) == f()


def test_rows_have_equal_width_wide_options():
    opts = [("General", f"k{i}") for i in range(20)]
    r = render_page_v3(page_one(), LINK, opts, lambda rows: [SpecRow("a", "B", "", (None,) * 20)])
    assert {len(x.cells) for x in r} == {23}


def test_blank_store_text_cells_render_none():
    r = render_page_v3(page_one(), LINK, OPTIONS,
                       lambda rows: [SpecRow("a", "", "", ("", "'x", None))])
    store = [x for x in r if x.kind == "store"][0]
    assert store.cells[:6] == ("a", None, None, None, "'x", None)
    for x in r:
        assert "" not in x.cells


def test_non_designer_row_without_a_code_stays_an_operator_row():
    rows = [heading("X"), designer("X", code=""), op("X UK"), PageRow(False, "X", operator="", operator_country="Sweden")]
    r = render_page_v3(rows, LINK, OPTIONS, specs)
    data = [x for x in r if x.kind == "data"]
    assert [x.cells[2] for x in data] == ["Britain", "Sweden"]
    assert [x.index for x in data] == [2, 3]
    assert r[3].also == (1,)


def test_only_the_first_designer_row_moves_into_the_heading():
    second = designer("X", code="", local_designation="K-37")
    rows = [heading("X"), designer("X", code="", local_designation="izdelie 610"), second, op("X UK")]
    r = render_page_v3(rows, LINK, OPTIONS, specs)
    assert r[3].cells[3] == "izdelie 610" and r[3].also == (1,)
    data = [x for x in r if x.kind == "data"]
    assert [x.index for x in data] == [2, 3]
    assert data[0].cells[3] == "K-37" and data[0].cells[0] is None
