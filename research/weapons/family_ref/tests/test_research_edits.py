import re
from pathlib import Path

import pytest
from openpyxl.utils import column_index_from_string as ci

from famref.codes import format_codes
from famref.edits import MAX_CELLS, MAX_EDITS, cells, pack_updates, weight
from famref.load import load_master
from famref.pages import PENDING, build_all
from famref.research import (
    apply_to_model, build_queue, check_live_columns, research_edits, split_results,
)
from famref.verify import check_books
from famref.xlsx_out import master_rows

ROOT = Path(__file__).resolve().parent.parent
PENDING_NOTE = " Designer dates: research pending."


@pytest.fixture(scope="module")
def built():
    return build_all()  # (rows rev 203, books)


@pytest.fixture(scope="module")
def live():
    return load_master(ROOT / "input" / "master_rev212.xlsx")


@pytest.fixture(scope="module")
def queue(built, live):
    return build_queue(built[0], live, built[1])


def cell(edits, tab, ref):
    col, row = re.fullmatch(r"([A-Z]+)(\d+)", ref).groups()
    for e in edits:
        if e["kind"] != "writeCells" or e["sheet"] != tab:
            continue
        c0, r0 = re.fullmatch(r"([A-Z]+)(\d+)", e["topLeft"]).groups()
        for dy, vals in enumerate(e["rows"]):
            for dx, v in enumerate(vals):
                if (ci(c0) + dx, int(r0) + dy) == (ci(col), int(row)):
                    return v
    raise KeyError(ref)


def live_row(live, store):
    return next(r for r in live if r.store == store)


def result(kind, q, **kw):
    base = dict(kind=kind, family=q["family"], designation=q["designation"], stores=q["stores"],
                operator_code="", operator_country="", local_designation="", ioc="", foc="",
                first_test="", confidence="High", date_basis="", sources="")
    base.update(kw)
    return base


def dd_result(q, **kw):
    return result("designer_dates", q, operator_code="USA", operator_country="United States",
                  ioc="1957", foc="1959", first_test="1953", date_basis="first delivery",
                  sources="https://en.wikipedia.org/wiki/Test; Jane's Weapons", **kw)


def first(queue, kind, tab=None):
    return next(q for q in queue if q["kind"] == kind and (tab is None or q["category"] == tab))


def test_live_counts(live):
    assert len(live) == 695
    assert {r.tab for r in live} == {
        "Air-to-air missiles", "Air-to-surface missiles", "Bombs", "Rockets", "Torpedoes",
        "ASW missiles, rockets, charges", "Sonobuoys", "Pods and racks", "Fuel tanks",
        "Countermeasures", "Other"}
    data = [r for r in live if not r.heading]
    assert sum(not r.operators for r in data) == 170
    assert len({r.store for r in data}) == len(data)


def test_live_columns_are_the_expected_ones():
    check_live_columns(ROOT / "input" / "master_rev212.xlsx")


def test_queue_counts(queue):
    kinds = {k: sum(q["kind"] == k for q in queue) for k in ("designer_dates", "operators")}
    # Task 9 queued 22 lines for 25 rows; the fix wave moved RB 75T back to Sweden (21 / 24).
    assert kinds == {"designer_dates": 21, "operators": 154}
    pending = sum(len(q["stores"].split(" | ")) for q in queue if q["kind"] == "designer_dates")
    assert pending == 24  # the moved rows Task 8 left without designer dates
    assert all(q["workbook"] for q in queue if q["category"] != "Fuel tanks")
    tanks = [q for q in queue if q["category"] == "Fuel tanks"]
    assert len(tanks) == 7 and all(q["workbook"] == "" and q["kind"] == "operators" for q in tanks)
    assert not any(q["category"] == "Other" and "pilot" in q["stores"] for q in queue)


def test_designer_dates_fill_master_and_page(built, live, queue):
    rows, books = built
    q = first(queue, "designer_dates")
    res = dd_result(q)
    master, pages, _g = research_edits([res], books, rows, live)
    tab = q["category"]
    stores = q["stores"].split(" | ")
    ft_col, ioc_col, foc_col = "N", "O", "P"
    for s in stores:
        n = live_row(live, s).row
        assert (cell(master, tab, f"{ft_col}{n}"), cell(master, tab, f"{ioc_col}{n}"),
                cell(master, tab, f"{foc_col}{n}")) == (1953, 1957, 1959)
        old = live_row(live, s).notes
        new = cell(master, tab, f"{'T' if tab == 'Pods and racks' else 'S'}{n}")
        assert old.endswith(PENDING_NOTE)
        assert new == old[:-len(PENDING_NOTE)] + " Designer dates: en.wikipedia.org; Jane's Weapons."
    page = [e for e in pages[tab] if e["sheet"] != "Glossary"]
    sheet = page[0]["sheet"]
    book = books[tab]
    idx = next(i for i, p in enumerate(book.pages[sheet]) if p.sources == PENDING)
    r = idx + 2
    assert [cell(page, sheet, f"{c}{r}") for c in "EFG"] == [1957, 1959, 1953]
    assert cell(page, sheet, f"H{r}") == "High"
    assert cell(page, sheet, f"J{r}") == "first delivery"
    assert cell(page, sheet, f"K{r}").startswith("https://en.wikipedia.org")
    assert not any(e["kind"] == "insertRows" for e in pages[tab])


def test_operator_adds_page_row_and_master_code(built, live, queue):
    rows, books = built
    q = first(queue, "operators", "Air-to-air missiles")
    res = result("operators", q, operator_code="ARG", operator_country="Argentina", ioc="1975",
                 foc="1977", sources="SIPRI Arms Transfers Database; https://example.org/arg")
    master, pages, _g = research_edits([res], books, rows, live)
    tab, n = q["category"], live_row(live, q["stores"]).row
    assert cell(master, tab, f"G{n}") == format_codes({"ARG"} | set(filter(None, (live_row(live, q["stores"]).operators or "").split(", "))))
    assert not [e for e in master if cell_col(e) not in ("G",)]
    page = [e for e in pages[tab] if e["sheet"] != "Glossary"]
    ins = [i for i, e in enumerate(page) if e["kind"] == "insertRows"]
    assert len(ins) == 1
    e = page[ins[0]]
    assert e["side"] == "below" and e["count"] == 1
    w = page[ins[0] + 1]
    assert w["kind"] == "writeCells" and w["sheet"] == e["sheet"]
    assert w["topLeft"] == f"A{e['besideRow'] + 1}"
    row = w["rows"][0]
    assert row[1:3] == ["ARG", "Argentina"] and row[4:6] == [1975, 1977] and len(row) == 11
    assert row[10].startswith("SIPRI")


def cell_col(e):
    return re.match(r"[A-Z]+", e["topLeft"]).group(0)


def test_operator_without_source_is_rejected(built, live, queue):
    rows, books = built
    q = first(queue, "operators")
    bad = result("operators", q, operator_code="ARG", operator_country="Argentina", sources=" ")
    ok, rejected = split_results([bad])
    assert ok == [] and len(rejected) == 1
    master, pages, g = research_edits([bad], books, rows, live)
    assert master == [] and pages == {} and g == []


def test_two_operators_same_heading_one_insert_sorted(built, live, queue):
    rows, books = built
    q = first(queue, "operators", "Bombs")
    a = result("operators", q, operator_code="NOR", operator_country="Norway", sources="doc A")
    b = result("operators", q, operator_code="ARG", operator_country="Argentina", sources="doc B")
    _m, pages, _g = research_edits([a, b], books, rows, live)
    page = [e for e in pages["Bombs"] if e["sheet"] != "Glossary"]
    ins = [e for e in page if e["kind"] == "insertRows"]
    assert len(ins) == 1 and ins[0]["count"] == 2
    w = next(e for e in page if e["kind"] == "writeCells" and e["topLeft"] == f"A{ins[0]['besideRow'] + 1}")
    assert [r[1] for r in w["rows"]] == ["ARG", "NOR"]


def test_operator_already_on_heading_is_skipped(built, live, queue):
    rows, books = built
    for q in (x for x in queue if x["kind"] == "operators" and x["workbook"]):
        for prows in books[q["category"]].pages.values():
            at = next((i for i, p in enumerate(prows) if p.stores == q["stores"] and not p.heading), None)
            if at is None:
                continue
            head = max(i for i in range(at) if prows[i].heading)
            codes = [p.operator for p in prows[head + 1:] if p.operator and p.designation == prows[head].designation]
            if not codes:
                continue
            res = result("operators", q, operator_code=codes[0], operator_country="x", sources="doc")
            master, pages, _g = research_edits([res], books, rows, live)
            assert not any(e["kind"] == "insertRows" for e in pages.get(q["category"], []))
            assert cell(master, q["category"], f"G{live_row(live, q['stores']).row}") == codes[0]
            return
    pytest.fail("no queue row with an operator on its heading")


def test_glossary_operators_updated_in_workbook_and_master(built, live, queue):
    rows, books = built
    q = first(queue, "operators", "Air-to-air missiles")
    res = result("operators", q, operator_code="ARG", operator_country="Argentina", sources="doc")
    _m, pages, g = research_edits([res], books, rows, live)
    book = books[q["category"]]
    i, gl = next((i, g_) for i, g_ in enumerate(book.glossary) if g_.family == q["family"])
    expect = format_codes(set(filter(None, gl.operators.split(", "))) | {"ARG"})
    assert cell(pages[q["category"]], "Glossary", f"E{i + 2}") == expect
    j = next(j for j, (fam, tab, _g) in enumerate(master_rows(books))
             if fam == q["family"] and tab == q["category"])
    assert cell(g, "Glossary", f"D{j + 2}") == expect


def test_model_stays_consistent(built, live, queue):
    rows, books = built
    import copy
    books = copy.deepcopy(books)
    dd = first(queue, "designer_dates")
    dd_heading = next(p.designation for pg in books[dd["category"]].pages.values() for p in pg
                      if p.sources == PENDING and any(r.stores == dd["stores"].split(" | ")[0] for r in pg
                                                      if r.designation == p.designation))
    res = [dd_result(dd)]
    q = first(queue, "operators", "Air-to-air missiles")
    res.append(result("operators", q, operator_code="ARG", operator_country="Argentina", sources="doc"))
    apply_to_model(res, books, rows, live)
    assert check_books(rows, books) == []
    assert any(p.operator == "ARG" and p.from_row is None and p.sources == "doc"
               for pg in books[q["category"]].pages.values() for p in pg)
    assert not any(p.sources == PENDING and p.designation == dd_heading
                   for pg in books[dd["category"]].pages.values() for p in pg)


def test_packing_respects_limits(built, live, queue):
    rows, books = built
    res = [result("operators", q, operator_code="ARG", operator_country="Argentina", sources="doc")
           for q in queue if q["kind"] == "operators"]
    master, pages, _g = research_edits(res, books, rows, live)
    for updates in [pack_updates(pages[t]) for t in pages] + [pack_updates(master)]:
        for u in updates:
            assert sum(map(weight, u)) <= MAX_EDITS and sum(map(cells, u)) <= MAX_CELLS


def test_designer_dates_add_designer_code_to_g_and_glossaries(built, live, queue):
    rows, books = built
    q = first(queue, "designer_dates")
    master, pages, g = research_edits([dd_result(q)], books, rows, live)
    tab = q["category"]
    for s in q["stores"].split(" | "):
        lr = live_row(live, s)
        assert cell(master, tab, f"G{lr.row}") == format_codes({"USA"} | set(filter(None, (lr.operators or "").split(", "))))
    gl = next((i, x) for i, x in enumerate(books[tab].glossary) if x.family == q["family"])
    expect = format_codes({"USA"} | set(filter(None, gl[1].operators.split(", "))))
    assert expect != gl[1].operators  # the first queue line (AIM-26) lacks USA: the Glossaries change
    assert cell(pages[tab], "Glossary", f"E{gl[0] + 2}") == expect
    assert expect in [e["rows"][0][0] for e in g]


def test_pods_designer_dates_go_to_n_and_r_to_t(built, live, queue):
    """Pods and racks: N:P dates, Q (Game IOC / FOC) untouched, R:T sources, basis, notes."""
    rows, books = built
    q = next(x for x in queue if x["kind"] == "designer_dates" and x["family"] == "Brimstone launcher")
    res = result("designer_dates", q, operator_code="GBR", operator_country="United Kingdom", ioc="2005",
                 foc="2007", first_test="2002", date_basis="RAF triple launcher", sources="https://example.org/b")
    master, _pages, _g = research_edits([res], books, rows, live)
    n = live_row(live, q["stores"]).row
    tab = "Pods and racks"
    assert [cell(master, tab, f"{c}{n}") for c in "NOP"] == [2002, 2005, 2007]
    assert [cell(master, tab, f"{c}{n}") for c in "RS"] == ["https://example.org/b", "RAF triple launcher"]
    assert cell(master, tab, f"T{n}").endswith(" Designer dates: example.org.")
    with pytest.raises(KeyError):
        cell(master, tab, f"Q{n}")
    assert {e["topLeft"] for e in master} == {f"G{n}", f"N{n}", f"R{n}"}


def test_fuel_tank_result_writes_only_master_g(built, live, queue):
    rows, books = built
    q = first(queue, "operators", "Fuel tanks")
    assert q["workbook"] == ""
    res = result("operators", q, operator_code="ARG", operator_country="Argentina", ioc="1970", sources="doc")
    master, pages, g = research_edits([res], books, rows, live)
    n = live_row(live, q["stores"]).row
    assert master == [{"kind": "writeCells", "sheet": "Fuel tanks", "topLeft": f"G{n}", "rows": [["ARG"]]}]
    assert pages == {} and g == []


def test_every_pending_moved_row_has_a_pending_page_row(built, live):
    rows, books = built
    from famref.research import _Index, _block
    idx = _Index(rows, live, books)
    from famref.fixwave import reversed_moves
    back = {m["store"] for m in reversed_moves()}  # moved back: no longer a moved row
    for r in live:
        if r.heading or not (r.notes or "").endswith(PENDING_NOTE) or r.store in back:
            continue
        _, loc = idx.of_store(r.store)
        prows = books[loc.wb_tab].pages[loc.sheet]
        assert any(prows[i].sources == PENDING for i in _block(prows, loc.heading)), r.store


def test_page_fix_inserts_the_missing_pending_row():
    from famref.research import page_fix_edits
    rows, fixed = build_all(as_sent=True)  # the sent fix (since the fix wave the GBU-49 US row is France's)
    _, old = build_all(as_sent=True, moved_rows=set())  # the model the live pages were imported from
    fixes = page_fix_edits(old, fixed)
    assert list(fixes) == ["Bombs"]
    ins, w = fixes["Bombs"]
    assert ins == {"kind": "insertRows", "sheet": "GBU-49", "besideRow": 2, "side": "below", "count": 1}
    assert w["topLeft"] == "A3" and w["rows"][0][:3] == ["GBU-49", "USA", "United States"]
    assert w["rows"][0][10] == PENDING and len(fixes["Bombs"]) == 2


# --- fix wave, fix 5: designer rows ------------------------------------------------------------
def soviet_line(queue):
    return next(q for q in queue if q["kind"] == "designer_dates" and q["stores"] == "plaaf_kh-29te")


def pending_cells(pages, sheet, books, tab):
    idx = next(i for i, p in enumerate(books[tab].pages[sheet]) if p.sources == PENDING
               and p.designation == "Kh-29TE")
    return idx + 2


def test_fill_writes_operator_and_country_soviet_code_by_year(built, live, queue):
    rows, books = built
    q = soviet_line(queue)
    late = result("designer_dates", q, operator_code="RUS", operator_country="Russia", ioc="1997",
                  foc="1999", sources="https://bigenc.ru/x")
    _m, pages, _g = research_edits([late], books, rows, live)
    page = [e for e in pages[q["category"]] if e["sheet"] == "Kh-29"]
    r = pending_cells(page, "Kh-29", books, q["category"])
    assert cell(page, "Kh-29", f"B{r}") == "RUS" and cell(page, "Kh-29", f"C{r}") == "Russia"
    early = dict(late, operator_code="SUN", ioc="1985", foc="1987")
    _m, pages, _g = research_edits([early], books, rows, live)
    page = [e for e in pages[q["category"]] if e["sheet"] == "Kh-29"]
    assert cell(page, "Kh-29", f"B{r}") == "SUN" and cell(page, "Kh-29", f"C{r}") == "Soviet Union"
    with pytest.raises(ValueError, match="code"):
        research_edits([dict(late, operator_code="SUN")], books, rows, live)  # 1997 is RUS
    with pytest.raises(ValueError, match="designer"):
        research_edits([dict(late, operator_code="USA")], books, rows, live)


def test_as_sent_fill_leaves_operator_and_country(built, live, queue):
    rows, books = built
    q = soviet_line(queue)
    late = result("designer_dates", q, operator_code="RUS", operator_country="Russia", ioc="1997",
                  foc="1999", sources="https://bigenc.ru/x")
    _m, pages, _g = research_edits([late], books, rows, live, as_sent=True)
    page = [e for e in pages[q["category"]] if e["sheet"] == "Kh-29"]
    r = pending_cells(page, "Kh-29", books, q["category"])
    with pytest.raises(KeyError):
        cell(page, "Kh-29", f"B{r}")


def test_export_designer_dates_fill_dates_but_add_no_code(built, live, queue):
    rows, books = built
    q = soviet_line(queue)
    exp = result("designer_export", q, operator_code="RUS", operator_country="Russia", ioc="1997",
                 foc="1999", sources="https://bigenc.ru/c/aviatsionnaia-raketa-kh-29te-7d327e")
    master, pages, glossary = research_edits([exp], books, rows, live)
    n = live_row(live, "plaaf_kh-29te").row
    assert cell(master, q["category"], f"O{n}") == 1997
    assert cell(master, q["category"], f"S{n}").endswith(" Designer dates: bigenc.ru.")
    with pytest.raises(KeyError):
        cell(master, q["category"], f"G{n}")
    page = [e for e in pages[q["category"]] if e["sheet"] == "Kh-29"]
    r = pending_cells(page, "Kh-29", books, q["category"])
    assert cell(page, "Kh-29", f"B{r}") is None and cell(page, "Kh-29", f"C{r}") == "Russia"
    assert cell(page, "Kh-29", f"E{r}") == 1997
    assert glossary == [] and not [e for e in pages[q["category"]] if e["sheet"] == "Glossary"]
