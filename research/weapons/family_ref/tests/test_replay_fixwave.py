"""Round 2, step 1: the replay reaches the live state after the fix wave (master rev 225)."""
import json
from pathlib import Path

from famref.model import MasterRow
from famref.pages import page_cells
from famref.replay import apply_master_edits, sort_block

ROOT = Path(__file__).resolve().parent.parent
FIXWAVE_OUT = ROOT / "out" / "fixwave"
ASM = "Air-to-surface missiles"


def _load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_every_fixwave_file_is_reproduced_cell_for_cell(after_fixwave):
    files = sorted(p.name for p in FIXWAVE_OUT.glob("*.json"))
    assert sorted(after_fixwave.files) == files
    for name in files:
        assert after_fixwave.files[name] == _load(FIXWAVE_OUT / name), name


def test_live_master_is_the_sent_master_file_applied(replayed, after_fixwave):
    sent = [e for u in _load(FIXWAVE_OUT / "master.json") for e in u]
    assert apply_master_edits(replayed.live, sent) == after_fixwave.live
    rb = next(r for r in after_fixwave.live if r.store == "mr_viggen_rb75t")
    assert (rb.tab, rb.row, rb.country, rb.ioc) == (ASM, 132, "Sweden", 1989)  # verified live after the send
    names = {r.row: r.name for r in after_fixwave.live if r.tab == ASM and 132 <= r.row <= 135}
    assert names == {132: "RB 75T", 133: "AJ.168", 134: "AGM-65B", 135: "RB 75"}
    before = {r.store: r for r in replayed.live if r.store}
    moved = {r.store for r in after_fixwave.live if r.store and r.row != before[r.store].row}
    assert moved == {"mr_viggen_rb75t", "tsr_martel_aj168", "usn_agm-65b", "mr_gripen_rb75"}


def test_live_master_values_are_the_corrected_model(after_fixwave):
    model = {r.store: r for r in after_fixwave.model.master if r.store}
    for r in after_fixwave.live:
        if r.store:
            assert r == MasterRow(**{**model[r.store].__dict__, "row": r.row}), r.store


def _apply_glossary(glossary, edits, col):
    ops = [g.operators or None for g in glossary]
    for e in edits:
        if e["sheet"] == "Glossary":
            assert e["topLeft"][0] == col
            first = int(e["topLeft"][1:])
            for k, (v,) in enumerate(e["rows"]):
                ops[first - 2 + k] = v
    return ops


def test_live_pages_and_glossaries_are_the_sent_files_applied(replayed, after_fixwave):
    from famref.fixwave import simulate
    from famref.research import workbook_numbers
    from famref.xlsx_out import master_rows

    nums = workbook_numbers(after_fixwave.books)
    for tab, book in after_fixwave.books.items():
        path = FIXWAVE_OUT / f"{nums[tab]}.json"
        edits = [e for u in _load(path) for e in u] if path.exists() else []
        old = replayed.books[tab]
        for g in book.glossary:
            rows_old, rows_new = old.pages[g.sheet_name], book.pages[g.sheet_name]
            got = simulate([page_cells(p) for p in rows_old], [p.heading for p in rows_old],
                           [e for e in edits if e["sheet"] == g.sheet_name], g.sheet_name)
            assert got == ([page_cells(p) for p in rows_new], [p.heading for p in rows_new]), (tab, g.sheet_name)
        assert _apply_glossary(old.glossary, edits, "E") == [g.operators or None for g in book.glossary], tab
    sent = [e for u in _load(FIXWAVE_OUT / "glossary_master.json") for e in u]
    old_rows = [g for _f, _t, g in master_rows(replayed.books)]
    assert _apply_glossary(old_rows, sent, "D") == [g.operators or None for _f, _t, g in master_rows(after_fixwave.books)]


def _row(tab, row, country, name, heading=False):
    return MasterRow(tab, row, "g" if heading else None, country, name, None, None, None,
                     None if heading else f"s{row}", None, None, None, None, None, None, None, None, heading)


def test_sort_block_is_stable_case_insensitive_and_keeps_other_rows():
    live = [_row("T", 2, None, None, True), _row("T", 3, "Turkey", "b"), _row("T", 4, "sweden", "a"),
            _row("T", 5, "Sweden", None), _row("T", 6, None, "c"), _row("T", 7, None, None, True),
            _row("U", 3, "A", "z")]
    by_c = sort_block(live, {"kind": "sortRows", "sheet": "T", "rows": "3:6", "byColumn": "C", "direction": "ascending"})
    out = sort_block(by_c, {"kind": "sortRows", "sheet": "T", "rows": "3:6", "byColumn": "B", "direction": "ascending"})
    assert [(r.row, r.store) for r in out if r.tab == "T"] == [(2, None), (3, "s4"), (4, "s5"), (5, "s3"),
                                                              (6, "s6"), (7, None)]
    assert [r for r in out if r.tab == "U"] == [live[-1]]


def test_every_live_block_is_already_in_sort_order(after_fixwave):
    """Task 8 and the fix wave sorted blocks live (by C, then B); sort_block reproduces that
    order everywhere, so its collation matches the sheet's."""
    from famref.edits import block_range

    live = after_fixwave.live
    for tab, (lo, hi) in sorted({(r.tab, block_range(live, r.tab, r.row)) for r in live if not r.heading}):
        out = live
        for col in "CB":
            out = sort_block(out, {"kind": "sortRows", "sheet": tab, "rows": f"{lo}:{hi}", "byColumn": col})
        assert out == live, (tab, lo, hi)


def test_sort_key_orders_symbols_digits_letters_like_the_sheet():
    from famref.replay import _sort_key

    names = ["Matra Type 155", "BOX 3", "2 in rocket pack (22)", "Bomb rack", "2 × M2HB", None, "4 × M2HB", "CLDP"]
    assert sorted(names, key=_sort_key) == ["2 × M2HB", "2 in rocket pack (22)", "4 × M2HB", "Bomb rack", "BOX 3",
                                            "CLDP", "Matra Type 155", None]
