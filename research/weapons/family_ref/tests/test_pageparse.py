"""The sheet-first reader of live layout V3 pages (famref.pageparse)."""
import pytest

from famref.layout import grid_v3, render_page_v3
from famref.pageparse import parse_v3
from famref.pages import PageRow
from famref.specs import SpecRow, block_stores

LINK = "https://example.test/glossary"
DESIGNATIONS = {"A", "B"}


def designer(name, code="USA", **kw):
    return PageRow(False, name, operator=code, operator_country="United States", ioc=1972, foc=1975,
                   first_test=1970, confidence="High", date_basis="basis", sources="src", designer=True, **kw)


def op(name, code="GBR", **kw):
    return PageRow(False, name, operator=code, operator_country="Britain", confidence="Medium", **kw)


def rows():
    return [PageRow(True, "A"), designer("A", stores="s1, s2"), op("A", "GBR"),
            PageRow(True, "B"), designer("B", "FRA")]


def specs(block):
    return [SpecRow(s, "Base", "", (1,)) for s in block_stores(block)]


def page_grid(r=None):
    return [(f, tuple(c)) for f, c in grid_v3(render_page_v3(r or rows(), LINK, [("General", "Mass")], specs))]


def test_parse_finds_every_row_of_every_block():
    p = parse_v3("S", page_grid(), DESIGNATIONS)
    a, b = p.blocks
    assert p.unknown == []
    assert (a.designation, a.heading, a.spec_label, a.names, a.real_world) == ("A", 4, 6, 7, 8)
    assert a.stores == [9, 10] and a.op_header == 12 and a.operators == [13, 14] and a.extra == []
    assert (b.designation, b.heading, b.stores, b.operators) == ("B", 17, [], [24])


def test_unknown_rows_are_kept_and_reported():
    # a note above the first heading, one inside block A, one after the last block
    g = page_grid()
    width = len(g[0][1])
    note = lambda t: ({"bold": False, "fill": False, "dropdown": False, "wrap": False}, (t,) + (None,) * (width - 1))
    g.insert(3, note("a note under the header"))     # becomes row 4, above the first heading
    g.insert(9, note("a note beside the Real world row"))
    g.append(note("typed at the very bottom"))
    p = parse_v3("S", g, DESIGNATIONS)
    assert p.unknown == [4]
    assert p.blocks[0].extra == [10] and p.blocks[1].extra[-1] == len(g)
    assert p.blocks[0].heading == 5 and p.blocks[0].real_world == 9


@pytest.mark.parametrize("drop", ["Specifications", "Store", "Real world", "Operator"])
def test_unparseable_page_raises_naming_sheet(drop):
    g = page_grid()
    i = next(n for n, (f, c) in enumerate(g) if c[0] == drop or c[1] == drop and drop == "Operator")
    g[i] = (g[i][0], (None,) * len(g[i][1]))
    # row 3 holds the page header, whose B is "Designer", never "Operator"
    with pytest.raises(ValueError, match="Odd Sheet"):
        parse_v3("Odd Sheet", g, DESIGNATIONS)


def test_repeated_and_misordered_labels_raise():
    g = page_grid()
    with pytest.raises(ValueError, match="Odd Sheet"):
        parse_v3("Odd Sheet", g[:8] + [g[5]] + g[8:], DESIGNATIONS)           # a second Specifications label
    swapped = g[:6] + [g[7], g[6]] + g[8:]                                       # Real world before the option names
    with pytest.raises(ValueError, match="Odd Sheet"):
        parse_v3("Odd Sheet", swapped, DESIGNATIONS)


def test_codeless_operator_rows_are_kept():
    r = rows() + [op("B", "")]
    p = parse_v3("S", page_grid(r), DESIGNATIONS)
    assert len(p.blocks[1].operators) == 2 and p.blocks[1].extra == []


def test_store_ids_with_plus_and_unicode_letters_are_store_rows():
    r = [PageRow(True, "A"), designer("A", stores="plaaf_500-ⅱ, usaf_alq-131v2+")]
    p = parse_v3("S", page_grid(r), DESIGNATIONS)
    assert len(p.blocks[0].stores) == 2 and p.blocks[0].extra == []


def test_a_labelled_row_outside_any_block_raises_naming_the_sheet():
    # the first heading was renamed, so its block's rows are outside every block
    with pytest.raises(ValueError, match=r"^S: "):
        parse_v3("S", page_grid(), {"B"})


def test_operators_table_ends_at_the_first_blank_row():
    g = page_grid()
    p = parse_v3("S", g, DESIGNATIONS)
    last = p.blocks[0].operators[-1]
    width = len(g[0][1])
    g = list(g)
    # the gap rows after the operators: the first stays blank, the second now holds a note with B text
    g[last + 1] = (g[last + 1][0], (None, "TYPED", "typed note") + (None,) * (width - 3))
    p2 = parse_v3("S", g, DESIGNATIONS)
    assert p2.blocks[0].operators == p.blocks[0].operators
    assert last + 2 in p2.blocks[0].extra
