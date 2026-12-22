"""The one-off migration of the 10 live workbooks from layout V2 to V3 (famref.migrate_v3, famref.sheetsim)."""
import json
from pathlib import Path

import pytest

from famref.edits import MAX_CELLS, MAX_EDITS, weight
from famref.migrate_v3 import v3_cells
from famref.layout import V2, grid_v3, render_page, render_page_v3
from famref.links import load_workbooks, page_link
from famref.pages import PageRow
from famref.sheetsim import live_grid, simulate, simulate_book, v2_grid
from famref.specs import SpecRow, block_stores, load_spec_data, option_list, spec_rows

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "v3"
LINK = "https://example.test/glossary"
GRAY = {"kind": "rgb", "hex": "#d9d9d9"}
NONE = {"kind": "none"}


def F(b=False, fi=False, d=False, w=False):
    return {"bold": b, "fill": fi, "dropdown": d, "wrap": w}


# ---- the simulator ---------------------------------------------------------------------------
def test_simulator_inserts_copy_the_neighbour_format_and_format_cells_sets_attributes_per_row():
    g = [(F(True, True, True), ("a", None)), (F(d=True), ("b", "c"))]
    edits = [
        {"kind": "insertRows", "sheet": "S", "besideRow": 1, "side": "below", "count": 2},
        {"kind": "insertRows", "sheet": "S", "besideRow": 4, "side": "above", "count": 1},
        {"kind": "writeCells", "sheet": "S", "topLeft": "B2", "rows": [["x", None], ["y", {"markdown": "[m](u)"}]]},
    ]
    out = simulate(g, edits, "S")
    assert [f for f, _ in out] == [F(True, True, True), F(True, True, True), F(True, True, True), F(d=True), F(d=True)]
    assert out[1][1] == (None, "x", None) and out[2][1][1] == "y"
    assert out[2][1][2] == {"markdown": "[m](u)"}
    assert len(out[0][1]) == 3  # grown by the write past the last column
    out = simulate(out, [
        {"kind": "formatCells", "sheet": "S", "ranges": ["A2:C2", "B4:B4"],
         "format": {"font": {"bold": False}, "fillColor": NONE, "alignment": {"wrap": "wrap"}}},
        {"kind": "formatCells", "sheet": "S", "ranges": ["A3:C3"], "format": {"cellControl": NONE}},
        {"kind": "formatCells", "sheet": "S", "ranges": ["B4:C4"], "format": {"cellControl": NONE}}], "S")
    assert out[1][0] == F(False, False, True, True)   # a range that stops before column H leaves the dropdown
    assert out[2][0] == F(True, True, True)
    assert out[3][0] == F(False, False, True, True)
    out = simulate([(F(d=True), tuple([None] * 9))],
                   [{"kind": "formatCells", "sheet": "S", "ranges": ["H1:H1"], "format": {"cellControl": NONE}}], "S")
    assert out[0][0]["dropdown"] is False
    out = simulate([(F(), tuple([None] * 9))], [
        {"kind": "formatCells", "sheet": "S", "ranges": ["H1:I1"],
         "format": {"cellControl": {"kind": "dropdown", "dropdownId": "d1"}}}], "S")
    assert out[0][0]["dropdown"] is True


def test_simulator_copy_delete_write_and_refusals():
    g = [(F(True), ("a", "b")), (F(w=True), ("c", "d")), (F(), ("e", "f")), (F(d=True), (None, None))]
    out = simulate(g, [{"kind": "copyCells", "sheet": "S", "range": "A1:B2", "toSheet": "S", "toTopLeft": "A3"},
                       {"kind": "deleteRows", "sheet": "S", "rows": "1:1"},
                       {"kind": "setSheetSettings", "sheet": "S", "settings": {"lastFrozenRow": 3}},
                       {"kind": "fitColumns", "sheet": "S", "columns": "A:B"}], "S")
    assert out == [(F(w=True), ("c", "d")), (F(True), ("a", "b")), (F(w=True), ("c", "d"))]
    with pytest.raises(ValueError):
        simulate(g, [{"kind": "writeCells", "sheet": "T", "topLeft": "A1", "rows": [["x"]]}], "S")
    with pytest.raises(ValueError):
        simulate(g, [{"kind": "sortRows", "sheet": "S"}], "S")
    with pytest.raises(ValueError):
        simulate(g, [{"kind": "deleteRows", "sheet": "S", "rows": "3:9"}], "S")
    with pytest.raises(ValueError):
        simulate(g, [{"kind": "formatCells", "sheet": "S", "ranges": ["A1:B1"], "format": {"borders": 1}}], "S")


# ---- a small synthetic page ------------------------------------------------------------------
def heading(name):
    return PageRow(True, name)


def designer(name, code="USA", **kw):
    return PageRow(False, name, operator=code, operator_country="United States", ioc=1972, foc=1975,
                   first_test=1970, confidence="High", date_basis="basis", sources="src", designer=True, **kw)


def op(name, code="GBR", **kw):
    return PageRow(False, name, operator=code, operator_country="Britain", confidence="Medium", **kw)


def opts(n):
    return [("General", f"G{i}") for i in range(n)]


def make_specs(n, values=None):
    def specs(block):
        out = []
        for s in block_stores(block):
            if s == "gone":
                out.append(SpecRow(s, "not found", "", (None,) * n))
            elif s == "dup":
                out += [SpecRow(s, "Base", "✓ 3 aircraft (copy unconfirmed)", tuple(range(n))),
                        SpecRow(s, "Mod", "✓ 3 aircraft (copy unconfirmed)", tuple(range(1, n + 1)))]
            else:
                out.append(SpecRow(s, "Base", "", tuple((values or ["'65,900", "'True", 0.1] * n)[:n])))
        return out
    return specs


def page_sim(rows, n_opts=3, specs=None):
    from famref.migrate_v3 import page_groups

    o = opts(n_opts)
    sp = specs or make_specs(n_opts)
    edits = [e for g in page_groups("S", rows, LINK, o, sp) for e in g]
    got = simulate(v2_grid(rows, LINK), edits, "S")
    want = grid_v3(render_page_v3(rows, LINK, o, sp))
    return edits, got, want


def two_block_page():
    return [heading("A"), designer("A", stores="gone, dup, ok"), op("A UK", stores="ok"),
            heading("B"), designer("B", code=""), op("B UK", code="FRA"),
            heading("C"), op("C x", code="DEU")]


@pytest.mark.parametrize("n_opts", [3, 30, 60])
def test_synthetic_page_simulates_to_v3(n_opts):
    edits, got, want = page_sim(two_block_page(), n_opts)
    assert got == [(f, c) for f, c in want]
    assert got[0][0]["bold"] is False and got[1][0]["bold"] is False


def test_review_focus_1_not_found_and_duplicated_stores():
    edits, got, _ = page_sim(two_block_page())
    stores = [c for f, c in got if c[0] in ("gone", "dup", "ok") and c[1]]
    assert [(c[0], c[1], c[2]) for c in stores] == [
        ("gone", "not found", None), ("dup", "Base", "✓ 3 aircraft (copy unconfirmed)"),
        ("dup", "Mod", "✓ 3 aircraft (copy unconfirmed)"), ("ok", "Base", None)]


def test_review_focus_2_designer_rows_with_and_without_a_code():
    edits, got, _ = page_sim(two_block_page())
    heads = [c for f, c in got if f["fill"]]
    assert heads[0][:2] == ("A", "United States") and heads[1][:2] == ("B", "United States")
    ops = [c for f, c in got if f["dropdown"] and not f["fill"] and c[0] is None and c[1]]
    assert [c[1] for c in ops] == ["USA", "GBR", "FRA", "DEU"]   # B's codeless designer row is gone
    assert sum(e["kind"] == "deleteRows" for e in edits) == 1


def test_review_focus_3_block_without_stores_has_only_the_table_head():
    rows = [heading("Z"), designer("Z")]
    edits, got, want = page_sim(rows)
    assert got == want
    labels = [c[0] for f, c in got]
    assert labels[3:] == ["Z", None, "Specifications", "Store", "Real world", None, None, None]
    assert not any(e["kind"] == "copyCells" for e in edits)


def test_review_focus_4_values_are_written_as_numbers_and_apostrophe_text():
    edits, got, _ = page_sim([heading("A"), designer("A", stores="ok")])
    row = next(c for f, c in got if c[0] == "ok")
    assert row[3:6] == ("'65,900", "'True", 0.1) and isinstance(row[5], float)


def test_spec_label_and_option_rows_are_copied_for_later_blocks():
    edits, got, want = page_sim(two_block_page())
    copies = [e for e in edits if e["kind"] == "copyCells"]
    assert len(copies) == 2 and all(e["toSheet"] == "S" for e in copies)
    assert all(e["range"].startswith("A6:") and e["sheet"] == "S" for e in copies)
    writes = [e for e in edits if e["kind"] == "writeCells"]
    assert sum(1 for e in writes if e["rows"][0][0] == "Specifications") == 1


# ---- the full rewrite of a hand-edited page --------------------------------------------------
def mk46_live(n_cols=52):
    pad = lambda cells: list(cells) + [None] * (n_cols - len(cells))
    names = ["Store", "Source", "Used by ALM"] + [f"Key{i}" for i in range(n_cols - 3)]
    names[5] = "Kye5"   # a label typo
    rows = {
        "1": pad([{"markdown": f"[◀ Glossary]({LINK})"}]),
        "3": pad(["Designation", "Designer", None, None, "IOC", "FOC", "First test", "Confidence", None, "Date basis", "Sources / notes"]),
        "4": pad(["MK 46", "United States", None, None, 1972, 1975, 1965, "High", None, "basis", "src"]),
        "6": pad(["Specifications"]),
        "7": pad(names),
        "8": pad(["Real world", None, None, 44.5]),
        "9": pad(["MK46-A", "Sea Power (base game)", "typed by hand", 12, "typed", 3.5]),
        "11": pad([None, "Operator", "Operator country"]),
        "12": pad([None, "USA", "United States", None, 1972]),
    }
    return {"rows": rows, "dropdowns": [{"dropdownId": "dd-9", "ranges": ["H4:H4", "H12:H12"]}]}


def messy_formats(live):
    out = {}
    for k in live["rows"]:
        n = int(k)
        out[k] = F(n % 2 == 0, n % 3 == 0, n % 4 == 0, n % 5 == 0)
    return out


def test_rewrite_path_turns_a_hand_edited_grid_into_v3():
    from famref.migrate_v3 import rewrite_groups

    live = mk46_live()
    rows = [heading("MK 46"), designer("MK 46", stores="MK46-A, MK46-B"), op("MK 46 UK")]
    o = opts(49)
    sp = make_specs(49, values=[f"'v{i}" for i in range(49)])
    edits = [e for g in rewrite_groups("MK 46", rows, LINK, o, sp, live) for e in g]
    start = live_grid(live, messy_formats(live))
    got = simulate(start, edits, "MK 46")
    want = grid_v3(render_page_v3(rows, LINK, o, sp))
    height = max(len(want), 12)
    width = 52
    want = [(f, tuple(c) + (None,) * (width - len(c))) for f, c in want]
    want += [(F(), (None,) * width)] * (height - len(want))
    # dropdowns: heading and operator rows keep theirs, set explicitly from the live dropdown id
    assert got == want
    dd = [e for e in edits if e["kind"] == "formatCells" and "cellControl" in e["format"]
          and e["format"]["cellControl"]["kind"] == "dropdown"]
    assert dd and all(e["format"]["cellControl"]["dropdownId"] == "dd-9" for e in dd)
    assert all(weight(e) <= MAX_EDITS and v3_cells(e) <= MAX_CELLS for e in edits)
    assert edits[-1]["kind"] == "fitColumns"
    assert {"kind": "setSheetSettings", "sheet": "MK 46",
            "settings": {"lastFrozenRow": 3, "lastFrozenColumn": "A"}} in edits
    assert not any(e["kind"] == "insertRows" for e in edits)
    assert [e["rows"] for e in edits if e["kind"] == "deleteRows"] == ["5:12"]   # live rows 5..12
    assert longest_null_run(edits) < 8


def test_rewrite_path_needs_the_live_dropdown():
    from famref.migrate_v3 import rewrite_groups

    live = mk46_live()
    live["dropdowns"] = []
    with pytest.raises(ValueError, match="dropdown"):
        rewrite_groups("MK 46", [heading("M"), designer("M")], LINK, opts(3), make_specs(3), live)


# ---- changed pages are found by comparing the live read with the V2 rendering ----------------
def test_review_focus_5_a_changed_page_is_listed():
    from famref.migrate_v3 import page_differences

    rows = [heading("A"), designer("A"), op("A UK")]
    live = {"rows": {str(i + 1): list(r.cells) for i, r in enumerate(render_page(rows, V2, LINK))}}
    assert page_differences(rows, LINK, live) == []
    live["rows"]["5"][4] = 1999
    live["rows"]["9"] = ["typed below the page"]
    d = page_differences(rows, LINK, live)
    assert any("row 5" in x for x in d) and any("row 9" in x for x in d)


# ---- the real build --------------------------------------------------------------------------
@pytest.fixture(scope="module")
def mig(after_round5):
    from famref.migrate_v3 import migration_edits, migration_files

    data = load_spec_data(ROOT)
    return migration_edits(after_round5, data, ROOT, {}), migration_files(after_round5, data, ROOT, {}), data


def _options(book, data):
    stores = []
    for rows in book.pages.values():
        stores += [s for s in block_stores(rows) if s not in stores]
    return option_list(stores, data)


def test_every_unchanged_page_simulates_to_v3(after_round5, mig):
    edits, _, data = mig
    pages = 0
    for n, w in load_workbooks(ROOT).items():
        book = after_round5.books[w["tab"]]
        link = page_link(w)
        o = _options(book, data)

        def specs(block, o=o):
            return spec_rows(block_stores(block), o, data)

        got = simulate_book({s: v2_grid(r, link) for s, r in book.pages.items()}, edits[n])
        for sheet, rows in book.pages.items():
            assert got[sheet] == grid_v3(render_page_v3(rows, link, o, specs)), (n, sheet)
            pages += 1
    assert pages == 368


def _first_designer(rows, lo, hi):
    return next((i for i in range(lo + 1, hi) if rows[i].designer), None)


def test_only_each_blocks_first_codeless_designer_row_is_deleted(after_round5, mig):
    from famref.migrate_v3 import dropped_rows

    edits, _, data = mig
    total = 0
    for n, w in load_workbooks(ROOT).items():
        book = after_round5.books[w["tab"]]
        want = 0
        for rows in book.pages.values():
            heads = [i for i, p in enumerate(rows) if p.heading] + [len(rows)]
            for lo, hi in zip(heads, heads[1:]):
                f = _first_designer(rows, lo, hi)
                want += f is not None and not rows[f].operator
        assert sum(e["kind"] == "deleteRows" for e in edits[n]) == want, n
        total += want
    assert total > 0


def test_no_data_is_lost_in_the_final_grids(after_round5, mig):
    from collections import Counter

    edits, _, data = mig
    checked = 0
    for n, w in load_workbooks(ROOT).items():
        book = after_round5.books[w["tab"]]
        link = page_link(w)
        got = simulate_book({s: v2_grid(r, link) for s, r in book.pages.items()}, edits[n])
        for sheet, rows in book.pages.items():
            final = got[sheet]
            ops = Counter(tuple(c[1:11]) for f, c in final if f["dropdown"] and not f["fill"] and c[0] is None)
            heads = [c for f, c in final if f["fill"]]
            idx = [i for i, p in enumerate(rows) if p.heading] + [len(rows)]
            for b, (lo, hi) in enumerate(zip(idx, idx[1:])):
                first = _first_designer(rows, lo, hi)
                for i in range(lo + 1, hi):
                    cells = [None if v in ("", None) else v for v in
                             [rows[i].designation, rows[i].operator, rows[i].operator_country, rows[i].local_designation,
                              rows[i].ioc, rows[i].foc, rows[i].first_test, rows[i].confidence, rows[i].stores,
                              rows[i].date_basis, rows[i].sources]]
                    if i == first and not rows[i].operator:
                        h = heads[b]
                        assert [h[1], h[3], h[4], h[5], h[6], h[7], h[9], h[10]] == \
                            [cells[2], cells[3], cells[4], cells[5], cells[6], cells[7], cells[9], cells[10]], (n, sheet, i)
                    else:
                        key = tuple(cells[1:])
                        assert ops[key] > 0, (n, sheet, i, key)
                        ops[key] -= 1
                    checked += 1
    assert checked > 1000


def test_fresh_rows_get_no_runs_of_nulls():
    edits, _, _ = page_sim(two_block_page(), 60)
    for e in edits:
        if e["kind"] != "writeCells" or e["topLeft"] in ("A3",) or e["rows"] == [[None]] * len(e["rows"]):
            continue
        for r in e["rows"]:
            assert r[-1] is not None, e
            run = 0
            for v in r:
                run = run + 1 if v is None else 0
                assert run < 8, e


def test_labels_are_copied_across_sheets():
    from famref.migrate_v3 import page_groups

    o, sp = opts(30), make_specs(30)
    first = [e for g in page_groups("P1", two_block_page(), LINK, o, sp) for e in g]
    second = [e for g in page_groups("P2", two_block_page(), LINK, o, sp, source="P1") for e in g]
    assert sum(e["rows"][0][0] == "Specifications" for e in second if e["kind"] == "writeCells") == 0
    cp = [e for e in second if e["kind"] == "copyCells"]
    assert len(cp) == 3 and all(e["sheet"] == "P1" and e["toSheet"] == "P2" for e in cp)
    grids = {"P1": v2_grid(two_block_page(), LINK), "P2": v2_grid(two_block_page(), LINK)}
    got = simulate_book(grids, first + second)
    want = grid_v3(render_page_v3(two_block_page(), LINK, o, sp))
    assert got["P1"] == want and got["P2"] == want


def test_updates_respect_limits(mig):
    _, files, _ = mig
    assert set(files) == {f"{n}.base{r}.json" for n, r in
                          zip(["01", "02", "03", "04", "05", "06", "07", "08", "09", "10"],
                              [43, 49, 34, 11, 18, 5, 24, 35, 7, 6])}
    for name, updates in files.items():
        for u in updates:
            assert u and sum(map(weight, u)) <= MAX_EDITS and sum(map(v3_cells, u)) <= MAX_CELLS, name
            for e in u:
                if e["kind"] == "formatCells":
                    assert len(e["ranges"]) <= 1000 and v3_cells(e) <= MAX_CELLS
                if e["kind"] == "writeCells":
                    assert all(v != "" for r in e["rows"] for v in r)


def test_no_glossary_or_master_edits(after_round5, mig):
    edits, _, _ = mig
    for n, w in load_workbooks(ROOT).items():
        pages = set(after_round5.books[w["tab"]].pages)
        assert {e["sheet"] for e in edits[n]} == pages
        assert "Glossary" not in pages


def test_review_focus_real_data(mig):
    edits, _, _ = mig
    flat = [v for es in edits.values() for e in es if e["kind"] == "writeCells" for r in e["rows"] for v in r]
    assert any(isinstance(v, str) and v.endswith("(copy unconfirmed)") for v in flat)
    assert any(isinstance(v, float) for v in flat) and any(isinstance(v, str) and v.startswith("'") for v in flat)


def test_leave_alone_and_rewrite_arguments(after_round5):
    from famref.migrate_v3 import migration_edits

    data = load_spec_data(ROOT)
    sheet = next(iter(after_round5.books["Torpedoes"].pages))
    edits = migration_edits(after_round5, data, ROOT, {}, leave={("05", sheet)})
    assert sheet not in {e["sheet"] for e in edits["05"]}
    assert {e["sheet"] for e in edits["01"]}


def test_main_rejects_bad_arguments(tmp_path):
    from famref.migrate_v3 import main

    assert main([]) == 2
    assert main(["build", "--base", "zz"], out=tmp_path) == 2


def test_rebuild_equals_committed_out_v3(after_round5, mig, tmp_path):
    from famref.migrate_v3 import build

    data = load_spec_data(ROOT)
    build(after_round5, data, ROOT, tmp_path)
    names = sorted(p.name for p in tmp_path.iterdir())
    assert names == sorted(p.name for p in OUT.iterdir())
    for name in names:
        assert (tmp_path / name).read_bytes() == (OUT / name).read_bytes(), name


def test_summary_has_totals_and_copy_counts():
    text = (OUT / "SUMMARY.md").read_text(encoding="utf-8")
    assert "characters of JSON" in text and "copyCells" in text and "not found" in text
    assert "round" not in text.lower().replace("rounds", "").replace("surround", "").replace("around", "")


# ---- A1: widen before formatting; the simulator refuses what the API would ------------------
def test_simulator_refuses_ranges_past_the_sheets_width():
    g = [(F(), ("a", "b", "c")), (F(), ("d", "e", "f"))]
    with pytest.raises(ValueError):
        simulate(g, [{"kind": "formatCells", "sheet": "S", "ranges": ["A1:D1"], "format": {"font": {"bold": True}}}], "S")
    with pytest.raises(ValueError):
        simulate(g, [{"kind": "copyCells", "sheet": "S", "range": "A1:D1", "toSheet": "S", "toTopLeft": "A2"}], "S")
    with pytest.raises(ValueError):
        simulate(g, [{"kind": "copyCells", "sheet": "S", "range": "A1:C1", "toSheet": "S", "toTopLeft": "B2"}], "S")
    with pytest.raises(ValueError):
        simulate(g, [{"kind": "fitColumns", "sheet": "S", "columns": "B:D"}], "S")
    # a write grows the sheet; after it the same ranges are valid, and a wider grid stays valid
    out = simulate(g, [{"kind": "writeCells", "sheet": "S", "topLeft": "D1", "rows": [["x"]]},
                       {"kind": "formatCells", "sheet": "S", "ranges": ["A1:D2"], "format": {"font": {"bold": True}}},
                       {"kind": "copyCells", "sheet": "S", "range": "A1:D1", "toSheet": "S", "toTopLeft": "A2"},
                       {"kind": "fitColumns", "sheet": "S", "columns": "B:D"}], "S")
    assert out[1][1] == ("a", "b", "c", "x")
    simulate(g, [{"kind": "formatCells", "sheet": "S", "ranges": ["A1:C2"], "format": {"font": {"bold": True}}}], "S")


@pytest.mark.parametrize("source", [None, "P1"])
def test_page_edits_widen_the_page_before_naming_columns_past_its_width(source):
    from famref.migrate_v3 import page_groups

    o, sp = opts(60), make_specs(60)
    rows = two_block_page()
    edits = [e for g in page_groups("P2", rows, LINK, o, sp, source) for e in g]
    grids = {"P1": v2_grid(rows, LINK), "P2": v2_grid(rows, LINK)}
    if source:   # the label source page was converted first
        first = [e for g in page_groups("P1", rows, LINK, o, sp) for e in g]
        simulate_book(grids, first + edits)   # raises if any range reaches past the width
    else:
        simulate_book(grids, edits)
    from openpyxl.utils import column_index_from_string, get_column_letter
    import re

    def reach(e):   # the last column an edit names, 1-based
        if e["kind"] == "writeCells":
            return column_index_from_string(re.match(r"[A-Z]+", e["topLeft"]).group()) + max(map(len, e["rows"])) - 1
        if e["kind"] == "copyCells":
            return column_index_from_string(re.match(r"[A-Z]+", e["toTopLeft"]).group()) + 62
        if e["kind"] == "formatCells":
            return max(column_index_from_string(re.match(r"[A-Z]+", r.split(":")[1]).group()) for r in e["ranges"])
        if e["kind"] == "fitColumns":
            return column_index_from_string(e["columns"].split(":")[1])
        return 0

    widest_write = next(i for i, e in enumerate(edits) if e["kind"] == "writeCells" and reach(e) == 63)
    wide = [i for i, e in enumerate(edits) if e["kind"] != "writeCells" and reach(e) > 11]
    assert wide and min(wide) > widest_write
    # sending the formats before the widening is what the API may refuse
    bad = [e for e in edits if e["kind"] == "formatCells"] + edits
    with pytest.raises(ValueError):
        simulate(v2_grid(rows, LINK), bad, "P2") if source is None else simulate_book(grids, bad)


# ---- A2/A3: formats only where they matter, counted against the cell limit ------------------
def test_formats_are_a_to_k_for_plain_rows_and_follow_the_used_width_for_bold():
    from famref.migrate_v3 import page_groups
    import re

    o = opts(60)
    edits = [e for g in page_groups("S", two_block_page(), LINK, o, make_specs(60)) for e in g]
    last = "BK"    # 3 + 60 option columns = column 63
    from openpyxl.utils import get_column_letter
    last = get_column_letter(63)
    plain = [e for e in edits if e["kind"] == "formatCells" and e["format"] == {"font": {"bold": False}, "fillColor": NONE}]
    assert plain and all(r.split(":")[1].startswith("K") for e in plain for r in e["ranges"])
    bold = [e for e in edits if e["kind"] == "formatCells" and e["format"].get("font") == {"bold": True}]
    ends = {re.match(r"A\d+:([A-Z]+)", r).group(1) for e in bold for r in e["ranges"]}
    assert ends == {"K", last}
    ctl = [e for e in edits if e["kind"] == "formatCells" and "cellControl" in e["format"]]
    assert ctl and all(re.fullmatch(r"H\d+:H\d+", r) for e in ctl for r in e["ranges"])
    wrap = [r for e in edits if e["kind"] == "formatCells" and "alignment" in e["format"] for r in e["ranges"]]
    assert wrap and all(r.split(":")[1].startswith(last) for r in wrap)


def test_each_converted_page_fits_only_the_option_columns():
    from famref.migrate_v3 import page_groups

    for n, col in ((60, "BK"), (30, "AG")):
        edits = [e for g in page_groups("S", two_block_page(), LINK, opts(n), make_specs(n)) for e in g]
        from openpyxl.utils import get_column_letter
        fits = [e for e in edits if e["kind"] == "fitColumns"]
        assert fits == [{"kind": "fitColumns", "sheet": "S", "columns": f"L:{get_column_letter(3 + n)}"}]
    edits = [e for g in page_groups("S", two_block_page(), LINK, opts(5), make_specs(5)) for e in g]
    assert not any(e["kind"] == "fitColumns" for e in edits)


def test_formatted_cells_and_copied_areas_count_against_the_cell_limit():
    from famref.migrate_v3 import page_groups, _format_edits, pack_groups

    big = [heading(f"H{i}") if j == 0 else designer(f"H{i}", stores="ok") for i in range(120) for j in range(2)]
    groups = page_groups("S", big, LINK, opts(60), make_specs(60))
    for g in groups:
        assert sum(map(v3_cells, g)) <= MAX_CELLS and sum(map(weight, g)) <= MAX_EDITS
    for u in pack_groups(groups):
        assert sum(map(v3_cells, u)) <= MAX_CELLS
    assert sum(v3_cells(e) for g in groups for e in g if e["kind"] == "formatCells") > MAX_CELLS
    # one range of more than the limit is cut into row bands
    edits = _format_edits("S", ["A1:BK300"], {"font": {"bold": False}})
    assert len(edits) > 1 and all(v3_cells(e) <= MAX_CELLS for e in edits)
    assert sum(v3_cells(e) for e in edits) == 63 * 300
    assert v3_cells({"kind": "copyCells", "range": "A6:BK7"}) == 126


# ---- A1/A2/A4: the rewritten page --------------------------------------------------------------
def test_rewrite_clears_bold_and_fill_over_the_live_width_and_grays_headings_over_a_to_k():
    from famref.migrate_v3 import rewrite_groups

    live = mk46_live()
    rows = [heading("MK 46"), designer("MK 46", stores="MK46-A"), op("MK 46 UK")]
    edits = [e for g in rewrite_groups("MK 46", rows, LINK, opts(49), make_specs(49), live) for e in g]
    fmts = [e for e in edits if e["kind"] == "formatCells" and "font" in e["format"]]
    first = fmts[0]
    assert first["ranges"][0].startswith("A1:AZ") and first["format"]["fillColor"] == NONE
    gray = [e for e in fmts if e["format"].get("fillColor") == GRAY]
    assert gray and all(r.split(":")[1].startswith("K") for e in gray for r in e["ranges"])
    assert {"kind": "fitColumns", "sheet": "MK 46", "columns": "L:AZ"} in edits


def test_overwritten_cells_lists_owner_cells_and_specifications_cells():
    from famref.migrate_v3 import overwritten_cells

    live = mk46_live()
    live["rows"]["40"] = [None, None, None, "a note far below the page"]
    rows = [heading("MK 46"), designer("MK 46", stores="MK46-A, MK46-B"), op("MK 46 UK")]
    o = opts(49)
    got = overwritten_cells("MK 46", rows, LINK, o, make_specs(49, values=[f"'v{i}" for i in range(49)]), live)
    by_cell = {c[0]: c for c in got}
    assert by_cell["G4"] == ("G4", 1965, 1970, "owner")           # the hand-typed 1965
    assert by_cell["D40"][3] == "owner" and by_cell["D40"][2] is None
    assert by_cell["F7"][3] == "specifications" and by_cell["F7"][1] == "Kye5"   # a typo in the option-name row
    assert by_cell["D8"][3] == "owner"                              # the owner's Real world value is not a store value
    assert by_cell["D9"][3] == "specifications"                    # a typed store cell
    assert not any(c[0] in ("A4", "B4") for c in got)               # unchanged cells are not listed
    assert all(c[3] in ("owner", "specifications") for c in got)


def test_real_rewrite_comes_first_in_the_workbook_file_and_the_summary_lists_the_cells(after_round5, tmp_path):
    from famref.migrate_v3 import build, migration_edits

    data = load_spec_data(ROOT)
    book = after_round5.books["Torpedoes"]
    rows = book.pages["MK 46"]
    link = page_link(load_workbooks(ROOT)["05"])
    live = {"rows": {str(i): list(r.cells) for i, r in enumerate(render_page(rows, V2, link), 1)},
            "dropdowns": [{"dropdownId": "dd-1", "ranges": ["H4:H5"]}]}
    live["rows"]["60"] = [None, None, None, "a note far below"]
    edits = migration_edits(after_round5, data, ROOT, {("05", "MK 46"): live})["05"]
    sheets = [e["sheet"] for e in edits]
    assert sheets[0] == "MK 46" and sheets.index("MK 46") == 0
    last_mk = max(i for i, s in enumerate(sheets) if s == "MK 46")
    assert all(s != "MK 46" for s in sheets[last_mk + 1:]) and set(sheets[:last_mk + 1]) == {"MK 46"}
    build(after_round5, data, ROOT, tmp_path, rewrite={("05", "MK 46"): live})
    text = (tmp_path / "SUMMARY.md").read_text(encoding="utf-8")
    assert "cells the full rewrite overwrites" in text and "owner D60" in text
    # row numbers are live sheet rows (V2), not model indexes
    from famref.migrate_v3 import dropped_rows
    from famref.layout import page_row_number
    sample = next(r for r in text.splitlines() if "moves into the heading" in r and "(9)" not in r)
    assert "row" in sample


def test_summary_names_live_sheet_rows_of_folded_designer_rows(after_round5):
    from famref.layout import page_row_number
    from famref.migrate_v3 import dropped_rows

    text = (OUT / "SUMMARY.md").read_text(encoding="utf-8")
    book = after_round5.books["Air-to-air missiles"]
    rows = book.pages["AIM-9"]
    link = page_link(load_workbooks(ROOT)["01"])
    rendered = render_page_v3(rows, link, [], lambda b: [])
    for i in dropped_rows(rows, rendered):
        assert f"AIM-9 row {page_row_number(rows, i, V2)} ({rows[i].designation})" in text
    assert "AIM-9 row 85 (AIM-9JULI)" not in text


# ---- A5: the live file ties the build to the workbook -------------------------------------
def _v2_live(book, link, only=None):
    return {sheet: {"rows": {str(i): list(r.cells) for i, r in enumerate(render_page(rows, V2, link), 1)},
                    "dropdowns": []} for sheet, rows in book.pages.items() if only is None or sheet in only}


def test_xlsx_loader_reads_an_unchanged_workbook_as_its_v2_rendering(after_round5, tmp_path):
    import openpyxl
    from famref.livefile import load_live_file
    from famref.migrate_v3 import page_differences

    w = load_workbooks(ROOT)["09"]
    book = after_round5.books[w["tab"]]
    link = page_link(w)
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for sheet, rows in book.pages.items():
        ws = wb.create_sheet(sheet)
        for i, r in enumerate(render_page(rows, V2, link), 1):
            for j, v in enumerate(r.cells, 1):
                if isinstance(v, dict):
                    c = ws.cell(i, j, "◀ Glossary")
                    c.hyperlink = link
                elif v is not None:
                    ws.cell(i, j, v)
    path = tmp_path / "09.xlsx"
    wb.save(path)
    pages = load_live_file(path)
    assert set(pages) == set(book.pages)
    for sheet, rows in book.pages.items():
        assert page_differences(rows, link, pages[sheet]) == [], sheet
    # a typed change shows up
    wb[next(iter(book.pages))]["E5"] = 1234
    wb.save(path)
    pages = load_live_file(path)
    first = next(iter(book.pages))
    assert page_differences(book.pages[first], link, pages[first])


def test_json_loader_and_bad_files(tmp_path):
    from famref.livefile import load_live_file

    p = tmp_path / "x.json"
    p.write_text(json.dumps({"S": {"rows": {"1": ["a"]}}}), encoding="utf-8")
    assert load_live_file(p) == {"S": {"rows": {"1": ["a"]}, "dropdowns": []}}
    p.write_text(json.dumps([1]), encoding="utf-8")
    with pytest.raises(ValueError):
        load_live_file(p)


def test_check_live_leaves_differing_pages_alone_and_needs_every_page(after_round5):
    from famref.migrate_v3 import check_live

    w = load_workbooks(ROOT)["09"]
    book = after_round5.books[w["tab"]]
    link = page_link(w)
    pages = _v2_live(book, link)
    rewrite, left, diffs = check_live(after_round5, ROOT, {"09": pages})
    assert rewrite == {} and left == set() and diffs == {}
    first = next(iter(book.pages))
    pages[first]["rows"]["5"][4] = 1111
    rewrite, left, diffs = check_live(after_round5, ROOT, {"09": pages})
    assert left == {("09", first)} and any("row 5" in d for d in diffs[("09", first)])
    # an explicit rewrite takes its live grid from the file and is not compared
    rewrite, left, diffs = check_live(after_round5, ROOT, {"09": pages}, {("09", first)})
    assert rewrite == {("09", first): pages[first]} and left == set() and diffs == {}
    del pages[first]
    with pytest.raises(ValueError, match="missing"):
        check_live(after_round5, ROOT, {"09": pages})
    with pytest.raises(ValueError, match="--live"):
        check_live(after_round5, ROOT, {}, {("09", first)})


def test_main_needs_live_for_base_and_rewrite(tmp_path):
    from famref.migrate_v3 import main

    assert main(["build", "--base", "09=7"], out=tmp_path) == 2
    assert main(["build", "--rewrite", "05", "MK 46"], out=tmp_path) == 2
    assert main(["build", "--live", "05"], out=tmp_path) == 2
    assert main(["build", "--live", "05=" + str(tmp_path / "missing.json")], out=tmp_path) == 2


def test_main_builds_with_a_live_file_and_lists_the_left_page(after_round5, tmp_path, capsys):
    from famref.migrate_v3 import main

    w = load_workbooks(ROOT)["09"]
    book = after_round5.books[w["tab"]]
    pages = _v2_live(book, page_link(w))
    first = next(iter(book.pages))
    pages[first]["rows"]["5"][4] = 1111
    live = tmp_path / "09.json"
    live.write_text(json.dumps(pages, ensure_ascii=False), encoding="utf-8")
    out = tmp_path / "out"
    assert main(["build", "--out", str(out), "--live", f"09={live}", "--base", "09=99"], out=out) == 0
    assert (out / "09.base99.json").exists()
    text = (out / "SUMMARY.md").read_text(encoding="utf-8")
    assert f"### {first}: left alone" in text and "row 5, column E" in text
    edits = [e for u in json.loads((out / "09.base99.json").read_text(encoding="utf-8")) for e in u]
    assert first not in {e["sheet"] for e in edits}


DOWNLOADS = Path("/home/claude/live-downloads/pre")


@pytest.mark.skipif(not DOWNLOADS.is_dir(), reason="the owner's downloads are not here")
def test_real_downloads_of_untouched_workbooks_equal_their_v2_renderings(after_round5):
    from famref.livefile import load_live_file
    from famref.migrate_v3 import page_differences

    differing = {}
    for n, w in load_workbooks(ROOT).items():
        f = DOWNLOADS / f"{n}.xlsx"
        if not f.exists():
            continue
        pages = load_live_file(f)
        assert "Dropdown options" not in pages
        for sheet, rows in after_round5.books[w["tab"]].pages.items():
            if page_differences(rows, page_link(w), pages[sheet]):
                differing[(n, sheet)] = True
    assert set(differing) <= {("05", "MK 46")}


# ---- canary fix: a dropdown cell may hold only its options --------------------------------------
def test_simulator_refuses_text_that_a_dropdown_cell_would_hold():
    g = [(F(d=True), (None,) * 9), (F(), (None,) * 9)]
    w = lambda cell, v: {"kind": "writeCells", "sheet": "S", "topLeft": cell, "rows": [[v]]}
    for ok in ("High", "Medium", "Low", None):
        simulate(g, [w("H1", ok)], "S")
    with pytest.raises(ValueError, match="dropdown"):
        simulate(g, [w("H1", "Confidence")], "S")
    with pytest.raises(ValueError, match="dropdown"):
        simulate(g, [{"kind": "writeCells", "sheet": "S", "topLeft": "G1", "rows": [["a", "x"]]}], "S")
    simulate(g, [w("H2", "anything")], "S")      # no dropdown on that row
    simulate(g, [w("H1", "Fine")], "S", options=("Fine",))   # the options are a parameter
    # a copy brings the source row's formats (no dropdown) with it, so it may land on a dropdown row
    out = simulate([(F(d=True), (None,) * 9), (F(), ("a",) * 7 + ("x", "a"))],
                   [{"kind": "copyCells", "sheet": "S", "range": "A2:I2", "toSheet": "S", "toTopLeft": "A1"}], "S")
    assert out[0][0]["dropdown"] is False
    # a dropdown over cells that hold other text is refused too
    with pytest.raises(ValueError, match="dropdown"):
        simulate([(F(), (None,) * 7 + ("Confidence", None))],
                 [{"kind": "formatCells", "sheet": "S", "ranges": ["H1:H1"],
                   "format": {"cellControl": {"kind": "dropdown", "dropdownId": "d"}}}], "S")


def test_the_build_never_writes_text_into_a_cell_that_still_has_the_dropdown(after_round5):
    from famref.migrate_v3 import migration_edits

    data = load_spec_data(ROOT)
    w = load_workbooks(ROOT)["06"]
    book = after_round5.books[w["tab"]]
    link = page_link(w)
    edits = migration_edits(after_round5, data, ROOT, {})["06"]
    got = simulate_book({s: v2_grid(r, link) for s, r in book.pages.items()}, edits)   # raises on a refused write
    assert got


def test_inserted_rows_lose_the_dropdown_before_anything_is_written_into_them():
    from famref.migrate_v3 import page_groups

    edits = [e for g in page_groups("S", two_block_page(), LINK, opts(3), make_specs(3)) for e in g]
    for i, e in enumerate(edits):
        if e["kind"] == "insertRows":
            beside, count = e["besideRow"], e["count"]
            first = beside + 1 if e["side"] == "below" else beside
            nxt = edits[i + 1]
            assert nxt["kind"] == "formatCells" and nxt["format"] == {"cellControl": NONE_CONTROL}
            assert nxt["ranges"] == [f"H{first}:H{first + count - 1}"], (e, nxt)


NONE_CONTROL = {"kind": "none"}


def test_rewrite_takes_the_dropdown_off_the_header_rows_first_and_sets_it_after_the_values():
    from famref.migrate_v3 import rewrite_groups

    live = mk46_live()
    formats = {k: F(d=True) for k in live["rows"]}
    rows = [heading("MK 46"), designer("MK 46", stores="MK46-A"), op("MK 46 UK")]
    edits = [e for g in rewrite_groups("MK 46", rows, LINK, opts(49), make_specs(49), live) for e in g]
    first_write = next(i for i, e in enumerate(edits) if e["kind"] == "writeCells")
    assert edits[0]["kind"] == "formatCells" and edits[0]["format"] == {"cellControl": NONE_CONTROL}
    assert edits[0]["ranges"] == ["H2:H3"]          # H4 keeps its dropdown, so the id survives the deletes
    assert all(e["kind"] != "writeCells" for e in edits[:first_write])
    start = live_grid(live, formats)
    simulate(start, edits, "MK 46")      # raises if a dropdown cell holds text
    dd = [i for i, e in enumerate(edits) if e["kind"] == "formatCells" and e["format"].get("cellControl", {}).get("kind") == "dropdown"]
    assert dd and min(dd) > max(i for i, e in enumerate(edits) if e["kind"] == "writeCells")


def test_a_fit_is_the_last_edit_of_its_update(mig):
    _, files, _ = mig
    n = 0
    for updates in files.values():
        for u in updates:
            kinds = [e["kind"] for e in u]
            if "fitColumns" in kinds:
                n += 1
                assert kinds[kinds.index("fitColumns"):] == ["fitColumns"] * kinds.count("fitColumns")
    assert n > 100


# ---- the rewrite of a full page: deletes the old rows, writes the fresh ones sparsely ---------------
def api_ops(e):
    """API operations of one edit: a copy is 1 + its rows, a format 2, anything else 1."""
    if e["kind"] == "copyCells":
        lo, hi = (int("".join(c for c in p if c.isdigit())) for p in e["range"].split(":"))
        return 1 + hi - lo + 1
    return 2 if e["kind"] == "formatCells" else 1


def full_mk46_live(height=46, width=52):
    """Every cell of rows 1..46 and columns A..AZ holds a value; the Confidence dropdown sits on H4, H6, H11:H46."""
    rows = {}
    for n in range(1, height + 1):
        rows[str(n)] = [f"r{n}c{c}" for c in range(width)]
    rows["1"][0] = {"markdown": f"[◀ Glossary]({LINK})"}
    rows["3"][7] = "Confidence"
    for n in [4, 6, *range(11, height + 1)]:
        rows[str(n)][7] = "High"
    live = {"rows": rows, "dropdowns": [{"dropdownId": "ddn_x.11", "ranges": ["H4", "H6", "H11:H46"]}]}
    formats = {str(n): F(bool(n % 2), bool(n % 3), n in (4, 6) or n >= 11, bool(n % 5)) for n in range(1, height + 1)}
    return live, formats


def full_rewrite_case():
    live, formats = full_mk46_live()
    stores = ", ".join(f"MK46-{c}" for c in "ABCDEFGH")
    rows = [heading("MK 46"), designer("MK 46", stores=stores), op("MK 46 UK"), op("MK 46 FR", code="FRA"),
            heading("MK 46 B"), designer("MK 46 B", stores="MK46-Z"), op("MK 46 B UK")]
    o = opts(49)
    sp = make_specs(49, values=[f"'v{i}" for i in range(49)])
    groups = rewrite_groups_of(rows, o, sp, live)
    return live, formats, rows, o, sp, groups


def rewrite_groups_of(rows, o, sp, live):
    from famref.migrate_v3 import rewrite_groups
    return rewrite_groups("MK 46", rows, LINK, o, sp, live)


def longest_null_run(edits):
    best = 0
    for e in edits:
        if e["kind"] != "writeCells":
            continue
        for r in e["rows"]:
            run = 0
            for v in r:
                run = run + 1 if v is None else 0
                best = max(best, run)
    return best


def test_full_page_rewrite_simulates_to_the_v3_grid_with_the_dropdown_rule():
    live, formats, rows, o, sp, groups = full_rewrite_case()
    edits = [e for g in groups for e in g]
    got = simulate(live_grid(live, formats), edits, "MK 46")      # raises if a dropdown cell holds text
    want = grid_v3(render_page_v3(rows, LINK, o, sp))
    want = [(f, tuple(c) + (None,) * (52 - len(c))) for f, c in want]
    assert got == want
    dd = [e for e in edits if e["kind"] == "formatCells" and e["format"].get("cellControl", {}).get("kind") == "dropdown"]
    assert dd and all(e["format"]["cellControl"]["dropdownId"] == "ddn_x.11" for e in dd)


def test_full_page_rewrite_deletes_rows_5_on_in_chunks_of_16_and_keeps_rows_1_to_4():
    live, formats, rows, o, sp, groups = full_rewrite_case()
    edits = [e for g in groups for e in g]
    dels = [e["rows"] for e in edits if e["kind"] == "deleteRows"]
    assert dels == ["5:20", "5:20", "5:14"]          # rows 5..46, the rows shifting up after each delete
    assert not any(e["kind"] == "insertRows" for e in edits)
    first_write = next(i for i, e in enumerate(edits) if e["kind"] == "writeCells")
    assert all(e["kind"] != "writeCells" for e in edits[:first_write])
    # row 4 keeps the dropdown: no edit takes H4's control off before the deletes are done
    last_delete = max(i for i, e in enumerate(edits) if e["kind"] == "deleteRows")
    for e in edits[:last_delete]:
        if e["kind"] == "formatCells":
            assert not any(r == "H4" or r.startswith("H4:") or r.startswith("H1:") for r in e["ranges"])


def test_full_page_rewrite_has_no_long_null_run_and_clears_stray_cells_past_k_with_short_writes():
    live, formats, rows, o, sp, groups = full_rewrite_case()
    edits = [e for g in groups for e in g]
    assert longest_null_run(edits) < 8
    top = [e for e in edits if e["kind"] == "writeCells" and int(e["topLeft"].lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")) <= 4]
    assert top and any(e["topLeft"].startswith(("L", "M", "N")) or e["topLeft"][0] > "K" for e in top)  # live had values past K


def test_full_page_rewrite_updates_stay_within_60_api_operations_and_the_other_limits():
    live, formats, rows, o, sp, groups = full_rewrite_case()
    for g in groups:
        assert sum(api_ops(e) for e in g) <= 60
        assert sum(weight(e) for e in g) <= MAX_EDITS and sum(v3_cells(e) for e in g) <= MAX_CELLS
    edits = [e for g in groups for e in g]
    # formats come after every write (the page is as wide as it gets by then); a fit ends its group
    last_write = max(i for i, e in enumerate(edits) if e["kind"] == "writeCells")
    first_format = next(i for i, e in enumerate(edits) if e["kind"] == "formatCells" and "font" in e["format"])
    assert first_format > last_write
    for g in groups:
        kinds = [e["kind"] for e in g]
        if "fitColumns" in kinds:
            assert kinds[kinds.index("fitColumns"):] == ["fitColumns"] * kinds.count("fitColumns")


def test_packed_workbook_with_a_rewrite_stays_within_60_api_operations(after_round5, tmp_path):
    from famref.migrate_v3 import migration_files

    data = load_spec_data(ROOT)
    live, _ = full_mk46_live()
    files = migration_files(after_round5, data, ROOT, rewrite={("05", "MK 46"): live})
    assert all(sum(api_ops(e) for e in u) <= 60 for u in files["05.base18.json"])
