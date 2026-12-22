"""V2 outputs for later research rounds (famref.outputs_v2)."""
import copy
import dataclasses
import re
from pathlib import Path

import pytest

from famref.layout import V2, guidance_order, page_row_number, render_glossary, render_page
from famref.pages import PageRow
from famref.sheetdiff import grid, simulate_rendered

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def live(after_round5):
    from famref.outputs_v2 import live_after_layout

    return live_after_layout(ROOT, r5=after_round5)


def _wb(tab):
    from famref.links import load_workbooks

    return next(w for w in load_workbooks(ROOT).values() if w["tab"] == tab)


def test_live_state_is_marked_v2(live, after_round5):
    assert live.layout is V2
    assert live.books is after_round5.books and live.live is after_round5.live


def test_empty_change_makes_no_edits(live):
    from famref.outputs_v2 import layout_outputs

    out = layout_outputs(live, copy.deepcopy(live.books), live.live, ROOT)
    assert out.problems == [] and out.files == {} and out.workbooks == {}
    assert out.master == [] and out.glossary_master == []


def test_one_ioc_change_lands_on_the_v2_row(live):
    from famref.outputs_v2 import layout_outputs

    tab = next(iter(live.books))
    new = copy.deepcopy(live.books)
    sheet, rows = next((s, r) for s, r in new[tab].pages.items() if sum(p.heading for p in r) >= 3)
    heads = [i for i, p in enumerate(rows) if p.heading]
    i = next(k for k in range(heads[2] + 1, len(rows)) if not rows[k].heading)
    rows[i] = dataclasses.replace(rows[i], ioc=1234 if rows[i].ioc != 1234 else 1235)
    out = layout_outputs(live, new, live.live, ROOT)
    assert out.problems == []
    mine = [e for e in out.workbooks[tab] if e.get("sheet") == sheet]
    assert len(mine) == 1 and mine[0]["kind"] == "writeCells"
    want = page_row_number(rows, i, V2)
    assert want >= i + 2 + 1 + 2 * 2  # link row, and two gap pairs above row i
    assert int(re.fullmatch(r"[A-Z]+(\d+)", mine[0]["topLeft"]).group(1)) == want
    assert set(out.files) == {f"{_wb(tab)['n']}.json"}


def test_new_heading_arrives_with_two_gaps_and_row3_format(live):
    from famref.outputs_v2 import layout_outputs
    from famref.links import page_link

    tab = next(iter(live.books))
    new = copy.deepcopy(live.books)
    sheet, rows = next((s, r) for s, r in new[tab].pages.items() if sum(p.heading for p in r) >= 2)
    old_rows = list(rows)
    rows += [PageRow(True, "Brand new variant"), PageRow(False, "New-1", ioc=2001)]
    out = layout_outputs(live, new, live.live, ROOT)
    assert out.problems == []
    mine = [e for e in out.workbooks[tab] if e.get("sheet") == sheet]
    link = page_link(_wb(tab))
    got = simulate_rendered(render_page(old_rows, V2, link), mine, sheet)
    assert got == grid(render_page(rows, V2, link))
    copies = [e for e in mine if e["kind"] == "copyCells"]
    assert len(copies) == 1 and copies[0]["range"] == "A3:K3"
    ins = [e for e in mine if e["kind"] == "insertRows"]
    assert len(ins) == 1 and ins[0]["side"] == "below" and ins[0]["count"] == 4  # 2 gaps, heading, data row
    assert ins[0]["besideRow"] == page_row_number(old_rows, len(old_rows) - 1, V2)


def test_multi_guidance_family_rows_all_update_and_resort_on_designer_change(live):
    from famref.outputs_v2 import layout_outputs
    from famref.links import family_linker, load_fragments

    tab, k, g = next((t, k, g) for t, b in live.books.items() for k, g in enumerate(b.glossary)
                     if len([x for x in g.guidance.split("; ") if x]) >= 2)
    types = [x for x in g.guidance.split("; ") if x]
    new = copy.deepcopy(live.books)
    new[tab].glossary[k] = dataclasses.replace(g, operators="Zed Navy", designer="Zzz Land")
    out = layout_outputs(live, new, live.live, ROOT)
    assert out.problems == []
    w = _wb(tab)
    frag = load_fragments(ROOT, w["n"])
    order_old = guidance_order(live.live, tab)
    old_r = render_glossary(live.books[tab], V2, order_old, family_linker(w, frag, live.books[tab]))
    new_r = render_glossary(new[tab], V2, order_old, family_linker(w, frag, new[tab]))
    mine = [e for e in out.workbooks[tab] if e.get("sheet") == "Glossary"]
    assert mine
    assert simulate_rendered(old_r, mine, "Glossary") == grid(new_r)
    copies = [r for r in new_r if r.kind == "data" and r.index == k]
    assert len(copies) == len(types)
    assert all(c.cells[0] == "Zzz Land" and c.cells[4] == "Zed Navy" for c in copies)


def test_master_side_matches_round2_functions(live):
    from famref.outputs_v2 import layout_outputs
    from famref.round2 import master_edits, master_glossary_cell_edits

    master = copy.deepcopy(live.live)
    i = next(i for i, r in enumerate(master) if not r.heading and r.operators != "Test Navy")
    master[i] = dataclasses.replace(master[i], operators="Test Navy")
    new = copy.deepcopy(live.books)
    tab = next(iter(new))
    new[tab].glossary[0] = dataclasses.replace(new[tab].glossary[0], designer="Qq Land")
    out = layout_outputs(live, new, master, ROOT)
    assert out.problems == []
    assert out.master == master_edits(live.live, master) and out.master
    assert out.glossary_master == master_glossary_cell_edits(live.books, new)
    assert "master.json" in out.files and "glossary_master.json" in out.files


def test_unplaceable_sheet_goes_into_problems_and_adds_no_edits(live):
    from famref.outputs_v2 import layout_outputs

    tab = next(iter(live.books))
    old = copy.deepcopy(live.books)
    sheet, rows = next(iter(old[tab].pages.items()))
    other = list(old[tab].pages)[1]
    rows[:] = [rows[0]]  # a live page that is a bare heading
    state = dataclasses.replace(live, books=old)
    new = copy.deepcopy(old)
    new[tab].pages[sheet] = [rows[0], PageRow(True, "Bad one")]  # a second heading with no data row above it
    new[tab].pages[other] = [dataclasses.replace(r, ioc=1999) if not r.heading else r
                             for r in new[tab].pages[other]]
    out = layout_outputs(state, new, state.live, ROOT)
    assert any(tab in p and sheet in p for p in out.problems)
    assert not any(e.get("sheet") == sheet for e in out.workbooks.get(tab, []))
    assert any(e.get("sheet") == other for e in out.workbooks[tab])  # the other sheets still get theirs


def test_row_number_helpers(live):
    from famref.outputs_v2 import glossary_row_numbers, v2_row_number

    tab = next(iter(live.books))
    rows = next(r for r in live.books[tab].pages.values() if sum(p.heading for p in r) >= 3)
    assert v2_row_number(rows, len(rows) - 1) == page_row_number(rows, len(rows) - 1, V2)
    r = render_glossary(live.books[tab], V2, guidance_order(live.live, tab))
    nums = glossary_row_numbers(r, 0)
    assert nums and all(r[n - 1].kind == "data" and r[n - 1].index == 0 for n in nums)


def test_a_page_that_cannot_render_becomes_a_problem_line_naming_tab_and_sheet(live):
    from famref.outputs_v2 import layout_outputs

    tab = next(iter(live.books))
    new = copy.deepcopy(live.books)
    sheet = next(iter(new[tab].pages))
    new[tab].pages[sheet] = [PageRow(False, "No heading first")]  # render_page: must start with a heading
    out = layout_outputs(live, new, live.live, ROOT)
    assert any(p.startswith(f"{tab} / {sheet}:") for p in out.problems)
    assert not any(e.get("sheet") == sheet for e in out.workbooks.get(tab, []))


def test_a_glossary_that_cannot_render_becomes_a_problem_line(live, monkeypatch):
    from famref import outputs_v2

    def boom(*a, **k):
        raise ValueError("cannot render")

    monkeypatch.setattr(outputs_v2, "render_glossary", boom)
    out = outputs_v2.layout_outputs(live, copy.deepcopy(live.books), live.live, ROOT)
    assert out.problems and all(" / Glossary: cannot render" in p for p in out.problems)
    assert len(out.problems) == len(live.books)


def test_round2_outputs_refuses_a_v2_live_state(live):
    from famref.round2 import Round2, round2_outputs

    model = Round2.__new__(Round2)
    model.fw = live
    with pytest.raises(ValueError, match="outputs_v2.layout_outputs"):
        round2_outputs(model)
