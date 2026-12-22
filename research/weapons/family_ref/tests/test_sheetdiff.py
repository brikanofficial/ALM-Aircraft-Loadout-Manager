import random

import pytest

from famref.books import CategoryBook, GlossaryRow
from famref.edits import weight
from famref.layout import V1, V2, render_glossary, render_page
from famref.pages import PageRow
from famref.sheetdiff import grid, rendered_diff_edits, simulate_rendered

LINK = "https://example.test/wb#sheet-9"
S = "Sheet"
H = lambda d: PageRow(heading=True, designation=d)
D = lambda d, ioc=None: PageRow(heading=False, designation=d, operator="USA", operator_country="United States", ioc=ioc)


def pr(rows):
    return render_page(rows, V2, LINK)


def diff(old, new, src="A3:K3"):
    edits = rendered_diff_edits(S, old, new, src)
    assert all(weight(e) <= 64 for e in edits)
    assert simulate_rendered(old, edits, S) == grid(new)
    return edits


def test_grid_formats():
    g = grid(pr([H("A"), D("a"), H("B")]))
    assert [f for f, _ in g] == ["header", "header", "heading", "data", "data", "data", "heading"]


def test_cell_change_writes_one_cell_at_the_v2_row():
    old, new = pr([H("A"), D("a")]), pr([H("A"), D("a", 1990)])
    edits = diff(old, new)
    assert len(edits) == 1 and edits[0]["kind"] == "writeCells" and edits[0]["topLeft"] == "E4"
    assert edits[0]["rows"] == [[1990]]


def test_new_variant_block_inserts_gaps_heading_and_rows_and_copies_heading_format():
    old, new = pr([H("A"), D("a")]), pr([H("A"), D("a"), H("B"), D("b")])
    edits = diff(old, new)
    assert edits[0] == {"kind": "insertRows", "sheet": S, "besideRow": 4, "side": "below", "count": 4}
    copies = [e for e in edits if e["kind"] == "copyCells"]
    assert copies == [{"kind": "copyCells", "sheet": S, "range": "A3:K3", "toSheet": S, "toTopLeft": "A7"}]
    writes = [(e["topLeft"], len(e["rows"])) for e in edits if e["kind"] == "writeCells"]
    assert writes == [("A7", 2)]  # heading and data row in one write; the gap rows (5, 6) stay blank


def test_removing_a_variant_block_deletes_its_gaps_too():
    old = pr([H("A"), D("a"), H("B"), D("b")])
    edits = diff(old, pr([H("A"), D("a")]))
    assert edits == [{"kind": "deleteRows", "sheet": S, "rows": "5:8"}]
    diff(old, pr([H("B"), D("b")]))


def test_new_first_block_overwrites_in_place_and_inserts_below_a_data_row():
    old = pr([H("A"), D("a")])
    edits = diff(old, pr([H("N"), D("n"), H("A"), D("a")]))
    kinds = [e["kind"] for e in edits]
    assert kinds.count("insertRows") == 1
    ins = next(e for e in edits if e["kind"] == "insertRows")
    assert ins["besideRow"] == 4  # below the data row that was overwritten


def test_data_row_right_after_a_heading():
    old = pr([H("A"), D("a")])
    diff(old, pr([H("A"), D("z"), D("a")]))
    diff(old, pr([H("A"), D("z"), D("y"), D("a")]))


def test_heading_only_new_first_block():
    old = pr([H("A"), D("a"), D("a2"), D("a3")])
    diff(old, pr([H("N"), H("A"), D("a"), D("a2"), D("a3")]))


def test_no_placement_raises_with_sheet_name():
    old = pr([H("A")])
    with pytest.raises(ValueError, match="Sheet"):
        rendered_diff_edits(S, old, pr([H("A"), H("B")]), "A3:K3")


def test_link_and_header_are_never_inserted_or_deleted():
    old = pr([H("A"), D("a")])
    with pytest.raises(ValueError, match="Sheet"):
        rendered_diff_edits(S, old, render_page([H("A"), D("a")], V1), "A3:K3")


def test_large_blocks_are_chunked():
    old = pr([H("A"), D("a")])
    new = pr([H("A"), D("a")] + [x for i in range(20) for x in (H(f"B{i}"), D(f"b{i}"), D(f"c{i}"))])
    edits = diff(old, new)
    assert max(weight(e) for e in edits) <= 60


def test_simulator_extras():
    old = pr([H("A"), D("a")])
    edits = [{"kind": "insertRows", "sheet": S, "besideRow": 1, "side": "above", "count": 1},
             {"kind": "setSheetSettings", "sheet": S, "settings": {"lastFrozenRow": 2}},
             {"kind": "fitColumns", "sheet": S, "columns": "A:B"},
             {"kind": "writeCells", "sheet": S, "topLeft": "A1", "rows": [["x", None]]}]
    g = simulate_rendered(old, edits, S)
    assert g[0][0] == "header" and g[0][1][:2] == ("x", None) and len(g) == 5
    g = simulate_rendered(old, [{"kind": "formatCells", "sheet": S, "ranges": ["A4:K4"],
                                 "format": {"font": {"bold": True}, "fillColor": {"kind": "rgb", "hex": "#d9d9d9"}}}], S)
    assert g[3][0] == "heading"
    g = simulate_rendered(old, [{"kind": "writeCells", "sheet": S, "topLeft": "A5", "rows": [["t"]]}], S)
    assert g[4][0] == "data" and g[4][1][0] == "t"
    with pytest.raises(ValueError):
        simulate_rendered(old, [{"kind": "deleteRows", "sheet": "Other", "rows": "3:3"}], S)


# --- Glossaries ------------------------------------------------------------------------------
def G(fam, designer, guidance, ops="USA"):
    return GlossaryRow(fam, fam, designer, guidance, fam + "-1", ops)


def gl(rows, order=("IR homing", "Laser", "TV")):
    return render_glossary(CategoryBook("T", list(rows)), V2, order=list(order),
                           family_link=lambda g: f"u#{g.sheet_name}")


BASE = [G("AGM-65", "United States", "IR homing; Laser"), G("Kh-29", "Soviet Union", "Laser"),
        G("AS.30", "France", "Laser"), G("Maverick", "United States", "IR homing"), G("Kh-59", "Soviet Union", "TV")]


def test_glossary_designer_change_moves_row_within_group():
    old = gl(BASE)
    new_rows = list(BASE)
    new_rows[1] = G("Kh-29", "Zimbabwe", "Laser")
    diff(old, gl(new_rows), "A2:E2")


def test_glossary_second_guidance_type_new_group_top_new_family_top_and_removal():
    old = gl(BASE)
    for rows, order in [
            (BASE[:4] + [G("Kh-59", "Soviet Union", "TV; Laser")], ("IR homing", "Laser", "TV")),
            (BASE + [G("Zed", "Austria", "Radar")], ("Radar", "IR homing", "Laser", "TV")),
            (BASE + [G("Alpha", "Argentina", "IR homing")], ("IR homing", "Laser", "TV")),
            (BASE + [G("Alpha", "Argentina", "Laser; IR homing")], ("IR homing", "Laser", "TV")),
            (BASE[1:], ("IR homing", "Laser", "TV")),
            (BASE[:3], ("IR homing", "Laser", "TV")),
            (BASE[3:], ("IR homing", "Laser", "TV"))]:
        diff(old, gl(rows, order), "A2:E2")


# --- property test ---------------------------------------------------------------------------
def _page(rng):
    rows = [H("H0")]
    for _ in range(rng.randint(1, 3)):
        rows.append(D(f"d{rng.randint(0, 99)}"))
    for h in range(rng.randint(0, 4)):
        rows.append(H(f"H{h + 1}"))
        rows += [D(f"d{rng.randint(0, 99)}") for _ in range(rng.randint(1, 3))]
    return rows


def _mutate(rng, rows):
    rows = list(rows)
    op = rng.choice(["add_heading", "rm_heading", "add_after_heading", "rm_first", "rm_last", "cell", "add_data",
                     "add_top", "add_bottom"])
    heads = [i for i, r in enumerate(rows) if r.heading]
    if op == "add_heading":
        rows[rng.choice(heads + [len(rows)]) if rows else 0:0] = [H(f"N{rng.randint(0, 99)}"), D("nd")]
    elif op == "rm_heading" and len(heads) > 1:
        del rows[rng.choice(heads)]
    elif op == "add_after_heading":
        rows.insert(rng.choice(heads) + 1, D(f"n{rng.randint(0, 99)}"))
    elif op == "rm_first" and len(heads) > 1:
        del rows[:heads[1]]
    elif op == "rm_last" and len(heads) > 1:
        del rows[heads[-1]:]
    elif op == "cell":
        i = rng.randrange(len(rows))
        r = rows[i]
        rows[i] = PageRow(**{**r.__dict__, "ioc": rng.randint(1950, 2000)}) if not r.heading else H(r.designation + "x")
    elif op == "add_data":
        rows.insert(rng.randint(1, len(rows)), D(f"n{rng.randint(0, 99)}"))
    elif op == "add_top":
        rows[:0] = [H("Top"), D("top")]
    elif op == "add_bottom":
        rows += [H("Bottom"), D("bottom")]
    if not rows or not rows[0].heading:
        return None
    if any(r.heading and (i + 1 >= len(rows) or rows[i + 1].heading) for i, r in enumerate(rows)):
        return None  # never a heading-only block
    return rows


def test_pages_simulate_to_the_new_rendering_for_random_edits():
    rng = random.Random(20261214)
    done = 0
    while done < 300:
        old = _page(rng)
        new = _mutate(rng, old)
        if new is None:
            continue
        o, n = pr(old), pr(new)
        edits = rendered_diff_edits(S, o, n, "A3:K3")
        assert all(weight(e) <= 64 for e in edits)
        assert simulate_rendered(o, edits, S) == grid(n), (old, new)
        done += 1


def test_heading_only_block_raises_naming_the_sheet():
    with pytest.raises(ValueError, match="Sheet"):
        rendered_diff_edits(S, pr([H("A")]), pr([H("A"), H("B")]), "A3:K3")


def test_heading_source_must_start_in_column_a():
    old = pr([H("A"), D("a")])
    with pytest.raises(ValueError, match="column A"):
        rendered_diff_edits(S, old, old, "B3:K3")


def test_out_of_range_format_and_copy_rows_raise_value_error_naming_the_sheet():
    old = pr([H("A"), D("a")])
    fmt = {"font": {"bold": True}, "fillColor": {"kind": "rgb", "hex": "#d9d9d9"}}
    with pytest.raises(ValueError, match="Sheet"):
        simulate_rendered(old, [{"kind": "formatCells", "sheet": S, "ranges": ["A99:K99"], "format": fmt}], S)
    with pytest.raises(ValueError, match="Sheet"):
        simulate_rendered(old, [{"kind": "copyCells", "sheet": S, "range": "A99:K99", "toSheet": S,
                                 "toTopLeft": "A3"}], S)
    with pytest.raises(ValueError, match="Sheet"):
        simulate_rendered(old, [{"kind": "copyCells", "sheet": S, "range": "A3:K3", "toSheet": S,
                                 "toTopLeft": "A99"}], S)


def test_glossaries_simulate_to_the_new_rendering_for_random_edits():
    rng = random.Random(7)
    fams = [f"F{i}" for i in range(12)]
    countries = ["Austria", "France", "Germany", "United States", "Soviet Union"]
    types = ["Radar", "IR homing", "Laser", "TV"]

    def book():
        rows = []
        for f in rng.sample(fams, rng.randint(1, 8)):
            g = "; ".join(rng.sample(types, rng.randint(1, 2)))
            rows.append(G(f, rng.choice(countries), g))
        return rows

    for _ in range(200):
        a = book()
        b = list(a)
        op = rng.choice(["designer", "guidance", "add", "remove"])
        i = rng.randrange(len(b))
        if op == "designer":
            r = b[i]
            b[i] = G(r.family, rng.choice(countries), r.guidance)
        elif op == "guidance":
            r = b[i]
            b[i] = G(r.family, r.designer, "; ".join(rng.sample(types, rng.randint(1, 2))))
        elif op == "add":
            f = rng.choice([x for x in fams if x not in {r.family for r in b}] or ["Q"])
            b.append(G(f, rng.choice(countries), "; ".join(rng.sample(types, rng.randint(1, 2)))))
        elif len(b) > 1:
            del b[i]
        old, new = gl(a, types), gl(b, types)
        edits = rendered_diff_edits("T", old, new, "A2:E2")
        assert all(weight(e) <= 64 for e in edits)
        assert simulate_rendered(old, edits, "T") == grid(new)


def test_simulator_heading_fill_is_the_color_object_only():
    old = pr([H("A"), D("a")])

    def fmt_edit(fill):
        return [{"kind": "formatCells", "sheet": S, "ranges": ["A4:K4"],
                 "format": {"font": {"bold": True}, "fillColor": fill}}]

    for hexv in ("#d9d9d9", "#D9D9D9"):
        g = simulate_rendered(old, fmt_edit({"kind": "rgb", "hex": hexv}), S)
        assert g[3][0] == "heading"
    # the bare string is what the live API refused (formatNotReadable), so it must not simulate
    for bad in ("#D9D9D9", {"kind": "rgb", "hex": "#ffffff"}, {"kind": "theme", "hex": "#d9d9d9"}, {"hex": "#d9d9d9"}):
        with pytest.raises(ValueError, match="cannot simulate formatCells"):
            simulate_rendered(old, fmt_edit(bad), S)
