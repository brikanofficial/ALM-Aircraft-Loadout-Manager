"""Specifications refresh and round outputs on live layout V3 pages (famref.outputs_v3)."""
import copy
import dataclasses
from pathlib import Path

import pytest

from famref.layout import V2, V3, grid_v3, render_page_v3
from famref.pageparse import parse_v3
from famref.pages import PageRow
from famref.sheetsim import plain, simulate
from famref.specs import SpecData, block_stores, option_list, spec_rows

ROOT = Path(__file__).resolve().parent.parent
LINK = "https://example.test/glossary"
BASE = "Sea Power (base game)"


def designer(name, code="USA", **kw):
    return PageRow(False, name, operator=code, operator_country="United States", ioc=1972, foc=1975,
                   first_test=1970, confidence="High", date_basis="basis", sources="src", designer=True, **kw)


def op(name, code="GBR", **kw):
    return PageRow(False, name, operator=code, operator_country="Britain", confidence="Medium", **kw)


def page(**kw):
    return [PageRow(True, "A"), designer("A", stores="s1, s2"), op("A", "GBR", ioc=1980),
            PageRow(True, "B"), designer("B", "FRA", stores="s1"), op("B", "")]


def cfg(source_id, name, **groups):
    return {"source_id": source_id, "source_name": name,
            "groups": [[g, [[k, v] for k, v in kv.items()]] for g, kv in groups.items()]}


def data(extra=None, **over):
    configs = {"s1": [cfg("base", BASE, General={"Mass": "5", "Name": "Big"})],
               "s2": [cfg("base", BASE, General={"Mass": "7"}, Physics={"Drag": "0.1"})],
               "s3": [cfg("base", BASE, General={"Mass": "9"})]}
    configs.update(over)
    load = [[{"position": 1, "id": "m1", "enabled": True}]] if extra else []
    return SpecData(configs, {}, {"active_list": 1 if extra else None, "rule": "first_enabled_wins"}, load)


def stores_of(rows):
    out = []
    for r in rows:
        out += [s for s in block_stores([r]) if s not in out]
    return out


def fresh(rows, d, link=LINK):
    options = option_list(stores_of(rows), d)
    rendered = render_page_v3(rows, link, options, lambda b: spec_rows(block_stores(b), options, d))
    return options, live_read(grid_v3(rendered))


def live_read(g):
    """The grid as a read returns it: text without its leading apostrophe."""
    def dec(v):
        return v[1:] if isinstance(v, str) and v.startswith("'") else v
    return [(dict(f), tuple(dec(v) for v in c)) for f, c in g]


def designations(rows):
    return {p.designation for p in rows if p.heading}


def parse(g, rows):
    return parse_v3("S", g, designations(rows))


# ---- refresh ---------------------------------------------------------------------------------
def test_refresh_of_a_fresh_page_makes_no_edits():
    from famref.outputs_v3 import refresh_edits

    rows, d = page(), data()
    options, g = fresh(rows, d)
    assert refresh_edits("S", parse(g, rows), g, options, d, last_written=g) == ([], [])


def test_hand_added_store_row_is_filled_on_refresh():
    from famref.outputs_v3 import refresh_edits

    rows, d = page(), data()
    options, g = fresh(rows, d)
    p = parse(g, rows)
    last = p.blocks[0].stores[-1]
    typed = [(plain(), ("s3", None, "typed", 99) + (None,) * (len(g[0][1]) - 4))]
    g2 = g[:last] + typed + g[last:]
    p2 = parse(g2, rows)
    edits, notes = refresh_edits("S", p2, g2, options, d, last_written=g)
    out = simulate(g2, edits, "S")
    row = out[last][1]
    assert row[:3] == ("s3", BASE, "typed")      # C is the owner's text: it stays
    assert row[3] == 9 and row[4] is None   # Mass 9 from s3's file; Name is not in s3's file
    assert [e["kind"] for e in edits] == ["writeCells"] * len(edits)


def test_refresh_adds_sources_and_options_and_flags_missing_files():
    from famref.outputs_v3 import refresh_edits

    rows, d = page(), data()
    options, g = fresh(rows, d)
    typed = {"s2": [cfg("base", BASE, General={"Mass": "8"}, Physics={"Drag": "0.1"}, Guidance={"Range": "3"}),
                    cfg("m1", "Mod One", General={"Mass": "6"})],
             "s1": []}
    d2 = data(extra=True, **typed)
    options2 = option_list(stores_of(rows), d2)
    assert ("Guidance", "Range") in options2
    edits, notes = refresh_edits("S", parse(g, rows), g, options2, d2, last_written=g)
    out = simulate(g, edits, "S")
    p = parse(out, rows)
    a = p.blocks[0]
    names = out[a.names - 1][1]
    assert names[3:7] == ("Mass", "Name", "Drag", "Range")                 # existing columns stay, new key at the end
    assert out[a.spec_label - 1][1][6] == "Guidance"
    srcs = [(out[n - 1][1][0], out[n - 1][1][1]) for n in a.stores]
    assert srcs == [("s1", BASE), ("s2", BASE), ("s2", "Mod One")]        # the new source goes below the last store row
    s2 = out[a.stores[1] - 1][1]
    assert s2[3] == 8 and s2[6] == 3
    s1 = out[a.stores[0] - 1][1]
    assert s1[2] == "not found" and s1[3] == 5                              # file gone: values kept
    new = out[a.stores[2] - 1]
    assert new[0] == plain() and new[1][3] == 6
    # the inserted row is explicit about formats; block B keeps its own rows below
    assert [out[n - 1][1][0] for n in p.blocks[1].stores] == ["s1"]
    assert parse(simulate(g, edits, "S"), rows) == p


def test_not_found_placeholder_becomes_a_real_source_row():
    from famref.outputs_v3 import refresh_edits

    rows = page()
    d_gone = data(s1=[])
    options, g = fresh(rows, d_gone)
    p = parse(g, rows)
    first = g[p.blocks[0].stores[0] - 1][1]
    assert first[:2] == ("s1", "not found")
    # still no file anywhere: the row stays as it is
    assert refresh_edits("S", p, g, options, d_gone, last_written=g) == ([], [])
    # the store gets two sources
    d = data(extra=True, s1=[cfg("base", BASE, General={"Mass": "5"}), cfg("m1", "Mod One", General={"Mass": "6"})])
    options2 = option_list(stores_of(rows), d)
    out = simulate(g, refresh_edits("S", p, g, options2, d, last_written=g)[0], "S")
    q = parse(out, rows)
    a = q.blocks[0]
    got = [out[n - 1][1][:2] for n in a.stores]
    assert sorted(got) == sorted([("s1", BASE), ("s1", "Mod One"), ("s2", BASE)])
    assert ("s1", "not found") not in got and len(got) == 3
    assert out[a.stores[0] - 1][1][1] == spec_rows(["s1"], options2, d)[0].source


def test_refresh_never_touches_real_world_or_operators():
    from famref.outputs_v3 import refresh_edits

    rows, d = page(), data()
    options, g = fresh(rows, d)
    p = parse(g, rows)
    g = [(f, tuple(c)) for f, c in g]
    for blk in p.blocks:     # the owner types real-world values, and a note inside the block
        f, f_c = g[blk.real_world - 1]
        g[blk.real_world - 1] = (f, ("Real world", None, None, 44.5, "typed") + (None,) * (len(f_c) - 5))
    note_at = p.blocks[0].heading + 1
    g[note_at - 1] = (g[note_at - 1][0], ("a note",) + (None,) * (len(g[0][1]) - 1))
    p = parse(g, rows)
    d2 = data(s1=[cfg("base", BASE, General={"Mass": "50", "Name": "Big", "Extra": "1"})])
    options2 = option_list(stores_of(rows), d2)
    edits, notes = refresh_edits("S", p, g, options2, d2, last_written=g)
    assert edits
    out = simulate(g, edits, "S")
    for blk in p.blocks:
        for n in [blk.heading, blk.real_world, *blk.operators, *blk.extra]:
            assert out[n - 1] == g[n - 1], n
    assert out[p.blocks[0].stores[0] - 1][1][3] == 50
    assert [i for i, (a, b) in enumerate(zip(g, out)) if a[1] != b[1] and i + 1 not in
            {n for blk in p.blocks for n in (*blk.stores, blk.names, blk.spec_label)}] == []


# ---- rounds ----------------------------------------------------------------------------------
def test_round_lists_conflict_instead_of_overwriting():
    from famref.outputs_v3 import round_edits

    rows = page()
    options, last = fresh(rows, data())
    p = parse(last, rows)
    gbr = p.blocks[0].operators[1]
    live = [(dict(f), list(c)) for f, c in last]
    live[gbr - 1][1][4] = 1990                                    # the owner changed the IOC by hand
    live = [(f, tuple(c)) for f, c in live]
    new = [dataclasses.replace(x, ioc=2001, foc=2005) if x.operator == "GBR" else x for x in rows]
    edits, conflicts = round_edits("S", parse(live, rows), live, new, last_written=last, dropdown="dd-1")
    assert len(conflicts) == 1
    assert conflicts[0].startswith("S") and f"E{gbr}" in conflicts[0]
    assert "1990" in conflicts[0] and "1980" in conflicts[0] and "2001" in conflicts[0]
    out = simulate(live, edits, "S")
    assert out[gbr - 1][1][4] == 1990 and out[gbr - 1][1][5] == 2005   # the conflict cell kept, the free one updated


def test_round_inserts_new_codes_after_the_last_operator_and_updates_headings():
    from famref.outputs_v3 import round_edits

    rows = page()
    options, g = fresh(rows, data())
    p = parse(g, rows)
    new = copy.deepcopy(rows)
    new.insert(3, op("A", "DEU", ioc=1999))
    new[1] = dataclasses.replace(new[1], ioc=1971)
    with pytest.raises(ValueError, match="dropdown"):
        round_edits("S", p, g, new, last_written=g)
    edits, conflicts = round_edits("S", p, g, new, last_written=g, dropdown="dd-1")
    assert conflicts == []
    out = simulate(g, edits, "S")
    q = parse(out, rows)
    a = q.blocks[0]
    assert [out[n - 1][1][1] for n in a.operators] == ["USA", "GBR", "DEU"]
    assert out[a.heading - 1][1][4] == 1971
    row = out[a.operators[2] - 1]
    assert row[0] == {"bold": False, "fill": False, "dropdown": True, "wrap": False} and row[1][5] is None
    assert row[1][4] == 1999
    assert [out[n - 1][1][1] for n in q.blocks[1].operators] == ["FRA", None]
    assert q.blocks[1].heading == p.blocks[1].heading + 1
    assert edits and simulate(out, round_edits("S", q, out, new, last_written=out, dropdown="dd-1")[0], "S") == out


def test_round_blank_code_rows_and_missing_blocks():
    from famref.outputs_v3 import round_edits

    rows = page()
    options, g = fresh(rows, data())
    p = parse(g, rows)
    new = [dataclasses.replace(x, ioc=1960) if x.operator == "" and not x.heading else x for x in rows]
    new += [PageRow(True, "Z"), designer("Z")]
    edits, conflicts = round_edits("S", p, g, new, last_written=g, dropdown="dd-1")
    out = simulate(g, edits, "S")
    blank = p.blocks[1].operators[1]
    assert out[blank - 1][1][4] == 1960
    assert len(conflicts) == 1 and "Z" in conflicts[0] and conflicts[0].startswith("S")
    assert not any("Z" in str(e) for e in edits)


# ---- guards and the last-written file ------------------------------------------------------------
def test_round2_and_v2_outputs_refuse_v3_state():
    from famref.outputs_v2 import layout_outputs
    from famref.outputs_v3 import V3LiveState
    from famref.round2 import Round2, round2_outputs

    live = V3LiveState(None, {}, [])
    assert live.layout is V3 and V3 is not V2
    with pytest.raises(ValueError, match="V3"):
        layout_outputs(live, {}, [], ROOT)
    model = Round2.__new__(Round2)
    model.fw = live
    with pytest.raises(ValueError, match="outputs_v3"):
        round2_outputs(model)


def test_last_written_round_trips(tmp_path):
    from famref.outputs_v3 import read_last_written, write_last_written

    rows = page()
    _, g = fresh(rows, data())
    g[0] = (g[0][0], ({"markdown": "[x](u)"},) + g[0][1][1:])
    path = tmp_path / "v3_state" / "01.json"
    write_last_written(path, {"S": g})
    assert read_last_written(path) == {"S": g}


# ---- every real page, as the migration builds it ---------------------------------------------
@pytest.fixture(scope="module")
def real_pages(after_round5):
    from famref.links import load_workbooks, page_link
    from famref.migrate_v3 import migration_edits, workbook_options
    from famref.sheetsim import simulate_book, v2_grid
    from famref.specs import load_spec_data

    data_ = load_spec_data(ROOT)
    edits = migration_edits(after_round5, data_, ROOT, {})
    out = []
    for n, w in load_workbooks(ROOT).items():
        book = after_round5.books[w["tab"]]
        link = page_link(w)
        options = workbook_options(book, data_)
        got = simulate_book({s: v2_grid(r, link) for s, r in book.pages.items()}, edits[n])
        for sheet, rows in book.pages.items():
            out.append((w["tab"], sheet, rows, live_read(got[sheet]), options))
    return out, data_


def test_every_migrated_page_parses_refreshes_and_rounds_to_nothing(real_pages):
    from famref.outputs_v3 import refresh_edits, round_edits

    pages, data_ = real_pages
    assert len(pages) == 368
    bad = []
    for tab, sheet, rows, g, options in pages:
        name = f"{tab} / {sheet}"
        try:
            p = parse_v3(name, g, designations(rows))
        except ValueError as e:
            bad.append(str(e))
            continue
        if p.unknown or any(b.extra for b in p.blocks):
            bad.append(f"{name}: unknown {p.unknown}, extra {[b.extra for b in p.blocks if b.extra]}")
        if len(p.blocks) != sum(r.heading for r in rows):
            bad.append(f"{name}: {len(p.blocks)} blocks, {sum(r.heading for r in rows)} headings")
        if refresh_edits(name, p, g, options, data_, last_written=g) != ([], []):
            bad.append(f"{name}: refresh is not empty")
        edits, conflicts = round_edits(name, p, g, rows, last_written=g, dropdown="dd")
        if edits or conflicts:
            bad.append(f"{name}: round edits {len(edits)}, conflicts {conflicts[:2]}")
    assert bad == [], bad[:10]


# ---- B1: never restore what the owner deleted or re-coded ---------------------------------------
def _gbr_row_removed(g, p):
    """The grid without block A's GBR operator row, as the owner deletes it."""
    n = p.blocks[0].operators[1]
    return g[:n - 1] + g[n:]


def test_round_does_not_restore_a_code_the_owner_deleted_or_recoded():
    from famref.outputs_v3 import round_edits

    rows = page()
    _, last = fresh(rows, data())
    p = parse(last, rows)
    live = _gbr_row_removed(last, p)
    edits, conflicts = round_edits("S", parse(live, rows), live, rows, last_written=last, dropdown="dd-1")
    assert edits == []
    assert len(conflicts) == 1 and "GBR" in conflicts[0] and "deleted or re-coded since the last write" in conflicts[0]
    # a code that was never written is still inserted
    new = copy.deepcopy(rows)
    new.insert(3, op("A", "DEU", ioc=1999))
    edits, conflicts = round_edits("S", parse(live, rows), live, new, last_written=last, dropdown="dd-1")
    assert any(e["kind"] == "insertRows" for e in edits) and len(conflicts) == 1


def test_round_does_not_insert_a_code_that_sits_in_a_row_the_tool_does_not_know():
    from famref.outputs_v3 import round_edits

    rows = page()
    _, last = fresh(rows, data())
    p = parse(last, rows)
    live = [(dict(f), list(c)) for f, c in last]
    at = p.blocks[0].heading + 1                       # the blank row under block A's heading
    live[at - 1][1][1] = "DEU"                          # the owner typed a DEU row where the tool has no operator row
    live[at - 1][1][4] = 1955
    live = [(f, tuple(c)) for f, c in live]
    q = parse(live, rows)
    assert at in q.blocks[0].extra
    new = copy.deepcopy(rows)
    new.insert(3, op("A", "DEU", ioc=1999))
    edits, conflicts = round_edits("S", q, live, new, last_written=last, dropdown="dd-1")
    assert not any(e["kind"] == "insertRows" for e in edits)
    assert len(conflicts) == 1 and "DEU" in conflicts[0]


# ---- B2/B3/B4: refresh matches by store and bare source ------------------------------------------
def test_bare_source_strips_every_suffix_the_label_can_carry():
    from famref.specs import bare_source

    for label in ("Mod One", "Mod One (alias of tgt)", "Mod One (alias of tgt); target copy unconfirmed",
                  "Mod One (alias of tgt) (alias target not found)", "Mod One (no gameplay values)"):
        assert bare_source(label) == "Mod One"
    assert bare_source("Mod (x)") == "Mod (x)"


def _alias_data(rule):
    configs = {"tgt": [cfg("base", BASE, General={"Mass": "5"}), cfg("m1", "Mod One", General={"Mass": "6"})],
               "ssq-101": [cfg("m1", "Mod One", General={"Name": "N"}) | {"alias": "tgt"}]}
    return SpecData(configs, {"3853685923": {"ssq-101": 2}},
                    {"active_list": 1, "rule": rule},
                    [[{"position": 1, "id": "m1", "enabled": True}, {"position": 2, "id": "3853685923", "enabled": True}]])


def test_a_changed_precedence_rule_rewrites_labels_without_not_found_or_duplicates():
    from famref.outputs_v3 import refresh_edits

    rows = [PageRow(True, "A"), designer("A", stores="SSQ-101")]
    d0 = _alias_data(None)
    options = option_list(["ssq-101"], d0)
    spec0 = lambda b: spec_rows(["ssq-101"], options, d0)
    g = live_read(grid_v3(render_page_v3(rows, LINK, options, spec0)))
    p = parse(g, rows)
    stores = [g[n - 1][1][:3] for n in p.blocks[0].stores]
    assert stores == [("ssq-101", "Mod One (alias of tgt); target copy unconfirmed", "✓ 2 aircraft")]
    d1 = _alias_data("first_enabled_wins")
    edits, notes = refresh_edits("S", p, g, options, d1, last_written=g)
    out = simulate(g, edits, "S")
    row = out[p.blocks[0].stores[0] - 1][1]
    assert row[:3] == ("ssq-101", "Mod One (alias of tgt)", "✓ 2 aircraft")
    assert not any(e["kind"] == "insertRows" for e in edits) and notes == []
    assert [out[n - 1][1][1] for n in parse(out, rows).blocks[0].stores] == ["Mod One (alias of tgt)"]
    # a typed store id in other letters still matches
    g2 = [(f, tuple("SSQ-101" if c == "ssq-101" else c for c in cells)) for f, cells in g]
    edits, _ = refresh_edits("S", parse(g2, rows), g2, options, d1, last_written=g2)
    assert not any(e["kind"] == "insertRows" for e in edits)


def test_owner_text_in_c_stays_and_tool_text_is_replaced_and_a_returning_file_brings_the_marker_back():
    from famref.outputs_v3 import refresh_edits

    rows = [PageRow(True, "A"), designer("A", stores="s1")]
    d = data()
    options, g = fresh(rows, d)
    p = parse(g, rows)
    n = p.blocks[0].stores[0]
    mine = [(dict(f), list(c)) for f, c in g]
    mine[n - 1][1][2] = "my own note"
    mine = [(f, tuple(c)) for f, c in mine]
    edits, _ = refresh_edits("S", parse(mine, rows), mine, options, d, last_written=g)
    assert simulate(mine, edits, "S")[n - 1][1][2] == "my own note"
    # the file goes: C becomes "not found", the values stay; it returns with a marker: C gets the marker
    d_used = SpecData(d.configs, {"3853685923": {"s1": 4}}, {"active_list": 1, "rule": "first_enabled_wins"},
                      [[{"position": 1, "id": "3853685923", "enabled": True}]])
    gone = SpecData({**d.configs, "s1": []}, d_used.usage, d_used.precedence, d_used.load_order)
    edits, _ = refresh_edits("S", p, g, options, gone, last_written=g)
    out = simulate(g, edits, "S")
    assert out[n - 1][1][2] == "not found" and out[n - 1][1][3] == 5
    p2 = parse(out, rows)
    edits, _ = refresh_edits("S", p2, out, options, d_used, last_written=out)
    assert simulate(out, edits, "S")[n - 1][1][2] == "✓ 4 aircraft"


def test_a_store_with_no_file_anywhere_writes_no_value_cells():
    from famref.outputs_v3 import refresh_edits

    rows = [PageRow(True, "A"), designer("A", stores="s1, todo")]
    d = data()
    options, g = fresh(rows, d)
    p = parse(g, rows)
    n = p.blocks[0].stores[1]
    typed = [(dict(f), list(c)) for f, c in g]
    typed[n - 1][1][:5] = ["TODO", None, None, "check the warhead weight", "ask Brikan"]
    typed = [(f, tuple(c)) for f, c in typed]
    edits, _ = refresh_edits("S", parse(typed, rows), typed, options, d, last_written=g)
    out = simulate(typed, edits, "S")
    assert out[n - 1][1][1] == "not found"          # B was blank
    assert out[n - 1][1][3:] == typed[n - 1][1][3:]  # D onward is never written
    assert out[n - 1][1][0] == "TODO"


def test_refresh_reports_a_row_the_owner_removed_and_does_not_restore_it():
    from famref.outputs_v3 import refresh_edits

    rows = [PageRow(True, "A"), designer("A", stores="s1, s2")]
    d = data()
    options, g = fresh(rows, d)
    p = parse(g, rows)
    n = p.blocks[0].stores[1]
    live = g[:n - 1] + g[n:]
    edits, notes = refresh_edits("S", parse(live, rows), live, options, d, last_written=g)
    assert not any(e["kind"] == "insertRows" for e in edits)
    assert len(notes) == 1 and "s2" in notes[0] and notes[0].startswith("S")


def test_stores_named_in_the_operator_rows_get_store_rows_unless_written_before():
    from famref.outputs_v3 import refresh_edits

    rows = [PageRow(True, "A"), designer("A", stores="s1"), op("A", "GBR", stores="s1")]
    d = data()
    options, g = fresh(rows, d)
    # the Store(s) in game cell of GBR now also lists s3 (typed by the owner), which has no store row
    p = parse(g, rows)
    live = [(dict(f), list(c)) for f, c in g]
    gbr = p.blocks[0].operators[-1]
    live[gbr - 1][1][8] = "s1, S3"
    live = [(f, tuple(c)) for f, c in live]
    edits, notes = refresh_edits("S", parse(live, rows), live, options, d, last_written=g)
    out = simulate(live, edits, "S")
    q = parse(out, rows)
    assert [out[n - 1][1][0] for n in q.blocks[0].stores] == ["s1", "S3"] or \
        [out[n - 1][1][0].lower() for n in q.blocks[0].stores] == ["s1", "s3"]
    assert out[q.blocks[0].stores[1] - 1][1][3] == 9
    # written before and since removed by the owner: not added back
    g_with = out
    live2 = live
    edits, _ = refresh_edits("S", parse(live2, rows), live2, options, d, last_written=g_with)
    assert not any(e["kind"] == "insertRows" for e in edits)


# ---- B6: inserts within the weight limit, formats of rewritten rows ------------------------------
def test_big_inserts_are_split_and_new_rows_are_formatted():
    from famref.outputs_v3 import refresh_edits

    rows = [PageRow(True, "A"), designer("A", stores="s1")]
    many = [cfg(f"m{i}", f"Mod {i}", General={"Mass": str(i)}) for i in range(20)]
    d = data(s1=[cfg("base", BASE, General={"Mass": "5", "Name": "Big"})] + many)
    d = SpecData(d.configs, {}, {"active_list": 1, "rule": "first_enabled_wins"},
                 [[{"position": i + 1, "id": f"m{i}", "enabled": True} for i in range(20)]])
    d1 = SpecData({**d.configs, "s1": d.configs["s1"][:1]}, {}, d.precedence, d.load_order)
    options, g = fresh(rows, d1)
    p = parse(g, rows)
    options2 = option_list(["s1"], d) + [("Guidance", "Range")]
    edits, _ = refresh_edits("S", p, g, options2, d, last_written=g)
    inserts = [e for e in edits if e["kind"] == "insertRows"]
    assert len(inserts) == 2 and sorted(e["count"] for e in inserts) == [4, 16]
    out = simulate(g, edits, "S")
    q = parse(out, rows)
    assert len(q.blocks[0].stores) == 21
    for n in q.blocks[0].stores[1:]:
        assert out[n - 1][0] == plain()
    fmts = [e for e in edits if e["kind"] == "formatCells"]
    assert any(e["format"].get("font") == {"bold": True} for e in fmts)       # the new label/option-name cells
    assert any(e["format"].get("alignment") == {"wrap": "wrap"} for e in fmts)
    assert any("cellControl" in e["format"] for e in fmts)
    assert out[q.blocks[0].names - 1][0]["bold"] and out[q.blocks[0].names - 1][0]["wrap"]
    assert all(weight_ok for weight_ok in [e["count"] * 4 <= 64 for e in inserts])


# ---- B8: rows moved since the last write; several new rows in several blocks ---------------------
def test_round_after_rows_moved_since_the_last_write():
    from famref.outputs_v3 import round_edits

    rows = page()
    _, last = fresh(rows, data())
    p = parse(last, rows)
    gbr = p.blocks[0].operators[1]
    live = [(dict(f), list(c)) for f, c in last]
    live[gbr - 1][1][4] = 1990                                    # the owner changed the IOC by hand
    note = (plain(), ("a note",) + (None,) * (len(last[0][1]) - 1))
    live = live[:3] + [note, note] + live[3:]                      # two note rows above block A
    live = [(f, tuple(c)) for f, c in live]
    q = parse(live, rows)
    assert q.blocks[0].heading == p.blocks[0].heading + 2
    new = [dataclasses.replace(x, ioc=2001, foc=2005) if x.operator == "GBR" else x for x in rows]
    edits, conflicts = round_edits("S", q, live, new, last_written=last, dropdown="dd-1")
    assert len(conflicts) == 1 and f"E{gbr + 2}" in conflicts[0]
    out = simulate(live, edits, "S")
    assert out[gbr + 1][1][4] == 1990 and out[gbr + 1][1][5] == 2005
    assert out[3:5] == [note, note]


def test_round_with_several_new_codes_in_several_blocks_and_refresh_with_several_new_sources():
    from famref.outputs_v3 import refresh_edits, round_edits

    rows = [PageRow(True, "A"), designer("A", stores="s1"), op("A", "GBR"),
            PageRow(True, "B"), designer("B", "FRA", stores="s2"), op("B", "ITA")]
    d = data()
    options, g = fresh(rows, d)
    new = copy.deepcopy(rows)
    new = [new[0], new[1], op("A", "DEU", ioc=1), op("A", "ESP", ioc=2), new[2],
           new[3], new[4], op("B", "JPN", ioc=3), op("B", "KOR", ioc=4), new[5]]
    edits, conflicts = round_edits("S", parse(g, rows), g, new, last_written=g, dropdown="dd-1")
    out = simulate(g, edits, "S")
    q = parse(out, rows)
    assert conflicts == []
    assert [out[n - 1][1][1] for n in q.blocks[0].operators] == ["USA", "GBR", "DEU", "ESP"]
    assert [out[n - 1][1][1] for n in q.blocks[1].operators] == ["FRA", "ITA", "JPN", "KOR"]
    assert [out[n - 1][1][4] for n in q.blocks[1].operators[2:]] == [3, 4]
    # several new sources in each block
    d2 = data(s1=[cfg("base", BASE, General={"Mass": "5", "Name": "Big"}), cfg("m1", "Mod One", General={"Mass": "6"}),
                  cfg("m2", "Mod Two", General={"Mass": "7"})],
              s2=[cfg("base", BASE, General={"Mass": "7"}, Physics={"Drag": "0.1"}), cfg("m1", "Mod One", General={"Mass": "8"}),
                  cfg("m2", "Mod Two", General={"Mass": "9"})])
    d2 = SpecData(d2.configs, {}, {"active_list": 1, "rule": "first_enabled_wins"},
                  [[{"position": 1, "id": "m1", "enabled": True}, {"position": 2, "id": "m2", "enabled": True}]])
    options2 = option_list(["s1", "s2"], d2)
    edits, notes = refresh_edits("S", parse(g, rows), g, options2, d2, last_written=g)
    out = simulate(g, edits, "S")
    q = parse(out, rows)
    assert [tuple(out[n - 1][1][:2]) for n in q.blocks[0].stores] == [("s1", BASE), ("s1", "Mod One"), ("s1", "Mod Two")] or \
        sorted(tuple(out[n - 1][1][:2]) for n in q.blocks[0].stores) == sorted([("s1", BASE), ("s1", "Mod One"), ("s1", "Mod Two")])
    assert len(q.blocks[1].stores) == 3 and q.blocks[1].heading == parse(g, rows).blocks[1].heading + 2


def test_round_rows_inserted_under_the_operators_header_obey_the_dropdown_rule():
    from famref.outputs_v3 import round_edits

    rows = [PageRow(True, "A"), designer("A", code="", stores="s1")]      # no operator row: the designer row is folded
    _, g = fresh(rows, data())
    p = parse(g, rows)
    assert p.blocks[0].operators == []
    new = rows + [op("A", "GBR", ioc=1980)]
    edits, conflicts = round_edits("S", p, g, new, last_written=g, dropdown="dd-1")
    out = simulate(g, edits, "S")             # raises if a write meets a dropdown cell with text
    q = parse(out, rows)
    assert [out[n - 1][1][7] for n in q.blocks[0].operators] == ["Medium"]
    assert out[q.blocks[0].operators[0] - 1][0]["dropdown"] is True
