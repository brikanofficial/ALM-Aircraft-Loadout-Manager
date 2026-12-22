"""famref.fixwave: the corrected model, its master codes and the diff edits."""
from pathlib import Path

import pytest

from famref.families import FIXWAVE
from famref.fixwave import master_codes
from famref.replay import replay

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def rep():
    return replay()


def test_master_codes_as_sent_equal_the_live_operators_column(rep):
    codes = master_codes(ROOT, rep.accepted, as_sent=True)
    live = {r.store: (r.operators or "") for r in rep.live if not r.heading and r.store}
    assert set(codes) == set(live)
    assert {s: c for s, c in codes.items() if c != live[s]} == {}


# --- page diff edits --------------------------------------------------------------------------
from famref.edits import MAX_EDITS, pack_updates, weight  # noqa: E402
from famref.fixwave import CHUNK, page_diff_edits, simulate  # noqa: E402
from famref.pages import PageRow, page_cells  # noqa: E402


def H(text):
    return PageRow(True, text)


def D(des, code, ioc=None, src="s"):
    return PageRow(False, des, code, "C-" + code, ioc=ioc, sources=src)


def grid(rows):
    return [page_cells(p) for p in rows]


def check(old, new):
    edits = page_diff_edits("S", old, new)
    assert simulate(grid(old), [r.heading for r in old], edits, "S") == (grid(new), [r.heading for r in new])
    return edits


def test_diff_deletes_inserts_and_writes_bottom_up():
    old = [H("A"), D("A", "USA", 1970), D("A", "GBR"), D("A", "NOR"), H("B"), D("B", "USA")]
    new = [H("A"), D("A", "USA", 1971), D("A", "NOR"), H("A (variant not stated)"), D("A (variant not stated)", "GBR"),
           H("B"), D("B", "USA"), D("B", "SWE")]
    edits = check(old, new)
    rows = [int(e.get("topLeft", "A0")[1:]) if e["kind"] == "writeCells" else e.get("besideRow", 0) for e in edits]
    assert edits[0]["kind"] == "insertRows" and edits[0]["besideRow"] == 7  # bottom first
    assert {"kind": "deleteRows", "sheet": "S", "rows": "4:4"} in edits


def test_new_heading_gets_heading_format_and_data_rows_never_sit_below_a_heading_insert():
    old = [H("A"), D("A", "USA"), H("C"), D("C", "FRA")]
    new = [H("A"), D("A", "USA"), H("B"), D("B", "ITA"), H("C"), D("C", "DEU"), D("C", "FRA")]
    edits = check(old, new)
    for e in edits:
        if e["kind"] == "insertRows":
            assert e["side"] == "below"
    copies = [e for e in edits if e["kind"] == "copyCells"]
    assert copies == [{"kind": "copyCells", "sheet": "S", "range": "A2:K2", "toSheet": "S", "toTopLeft": "A4"}]


def test_big_runs_are_cut_so_every_update_fits():
    old = [H("A"), D("A", "USA")] + [D("A", f"C{i:02d}") for i in range(40)]
    new = [H("A"), D("A", "USA"), H("G")] + [D("G", f"C{i:02d}") for i in range(40)]
    edits = check(old, new)
    assert all(weight(e) <= MAX_EDITS for e in edits)
    assert all(e.get("count", 0) <= CHUNK for e in edits)
    for u in pack_updates(edits):
        assert sum(map(weight, u)) <= MAX_EDITS


def test_cleared_cells_are_written_as_none():
    old = [H("A"), PageRow(False, "A", "RUS", "Russia", ioc=1997, sources="x")]
    new = [H("A"), PageRow(False, "A", "", "Russia", ioc=1997, sources="x")]
    edits = check(old, new)
    assert edits == [{"kind": "writeCells", "sheet": "S", "topLeft": "B3", "rows": [[None]]}]


# --- the corrected model ----------------------------------------------------------------------
from famref.fixwave import corrected_model  # noqa: E402
from famref.operators import GROUP_SUFFIX  # noqa: E402
from famref.pages import PENDING  # noqa: E402


@pytest.fixture(scope="module")
def model(rep):
    return corrected_model(rep=rep, stage=FIXWAVE)


def test_round2_queue_lists_every_pending_designer_row(model):
    from famref.research import round2_queue

    queue = round2_queue(model.books, ROOT / "research" / "queue.tsv")
    pending = sorted((tab, sheet, i + 2) for tab, b in model.books.items() for sheet, rows in b.pages.items()
                     for i, p in enumerate(rows) if p.sources == PENDING)
    assert sorted((q["category"], q["sheet"], int(q["page_row"])) for q in queue) == pending
    assert not any(q["designation"].endswith(GROUP_SUFFIX) for q in queue)
    by = {q["designation"]: q for q in queue}
    assert by["AIM-9JULI"]["round1"] == "yes" and by["AIM-9JULI"]["stores"] == "spa_aim-9juli"
    assert by["AIM-7C"]["round1"] == "no" and by["AIM-7C"]["basis"] == "SIPRI deliveries only"
    assert by["AIM-7C"]["country"] == "United States" and by["AIM-7C"]["workbook"] == "01"


# --- fix 5 ------------------------------------------------------------------------------------
def page_block(books, tab, sheet, heading):
    rows = books[tab].pages[sheet]
    i = next(i for i, p in enumerate(rows) if p.heading and p.designation == heading)
    out = []
    for p in rows[i + 1:]:
        if p.heading:
            break
        out.append(p)
    return out


def master_row(model, store):
    return next(r for r in model.master if r.store == store)


def test_export_designer_rows_take_dates_without_a_code(model, rep):
    kh = page_block(model.books, "Air-to-surface missiles", "Kh-29", "Kh-29TE")[0]
    assert (kh.designer, kh.operator, kh.operator_country, kh.ioc, kh.foc) == (True, "", "Russia", 1997, 1999)
    pg = page_block(model.books, "Air-to-surface missiles", "Penguin", "Penguin Mk 2 Mod 7")[0]
    assert (pg.designer, pg.operator, pg.operator_country, pg.ioc, pg.foc) == (True, "", "Norway", 1994, 1996)
    for store, ioc in (("plaaf_kh-29te", 1997), ("spa_agm-119b", 1994)):
        new, old = master_row(model, store), next(r for r in rep.live if r.store == store)
        assert new.ioc == ioc and new.foc == ioc + 2
        assert old.notes.endswith(" Designer dates: research pending.")
        assert not new.notes.endswith("research pending.") and " Designer dates: " in new.notes
        assert store != "plaaf_kh-29te" or new.operators == old.operators  # no designer code
        assert "NOR" not in (new.operators or "") and "RUS" not in (new.operators or "")
    gl = {g.family: g.operators for g in model.books["Air-to-surface missiles"].glossary}
    assert "NOR" in gl["Penguin"]  # from Penguin Mk 2 (Norway's own row), not from Mod 7


def test_gbu49_us_filed_hidden_row_is_france(model, rep):
    old = page_block(rep.books, "Bombs", "GBU-49", "GBU-49")
    new = page_block(model.books, "Bombs", "GBU-49", "GBU-49")
    us = [p for p in old if p.operator == "USA" and p.sources.startswith("hidden sheet, from Bombs row 32")]
    fr = [p for p in new if p.sources.startswith("hidden sheet, from Bombs row 32")]
    assert len(us) == 1 and len(fr) == 1
    assert (fr[0].operator, fr[0].operator_country, fr[0].ioc) == ("FRA", "France", us[0].ioc)
    assert fr[0].sources == us[0].sources
    assert [p.operator for p in new] == ["USA", "FRA", "FRA", "SWE"]
    assert new[0].designer and new[0].ioc == 2018


def test_designer_rows_with_earlier_operator_rows_are_listed(model):
    from famref.fixwave import early_operator_rows

    early = early_operator_rows(model.books)
    gbu = [e for e in early if e["designation"] == "GBU-49"]
    assert {(e["operator"], e["operator_ioc"]) for e in gbu} == {("FRA", 2005), ("FRA", 2009), ("SWE", 2010)}
    assert all(e["designer_ioc"] == 2018 for e in gbu)
    assert all(isinstance(e["operator_ioc"], int) and e["operator_ioc"] < e["designer_ioc"] for e in early)


# --- fix 6 ------------------------------------------------------------------------------------
def test_rb75t_is_its_own_swedish_heading(model, rep):
    old = page_block(rep.books, "Air-to-surface missiles", "AGM-65", "AGM-65A")
    assert any(p.local_designation == "RB 75T" for p in old)
    a65 = page_block(model.books, "Air-to-surface missiles", "AGM-65", "AGM-65A")
    assert not any(p.stores == "mr_viggen_rb75t" for p in a65)
    rb = page_block(model.books, "Air-to-surface missiles", "AGM-65", "RB 75T")
    assert len(rb) == 1 and rb[0].designer and rb[0].operator == "SWE"
    assert (rb[0].ioc, rb[0].foc, rb[0].from_row) == (1989, 1991, ("Air-to-surface missiles", 133))
    heads = [p.designation for p in model.books["Air-to-surface missiles"].pages["AGM-65"] if p.heading]
    assert heads[-2:] == ["RB 75T", "AGM-65" + GROUP_SUFFIX]


def test_rb75t_master_row_is_restored(model, rep):
    from famref.load import load_master

    r203 = next(r for r in load_master(ROOT / "input" / "master.xlsx") if r.store == "mr_viggen_rb75t")
    new = master_row(model, "mr_viggen_rb75t")
    assert new.country == "Sweden"
    assert (new.first_test, new.ioc, new.foc, new.date_sources, new.date_basis) == (
        r203.first_test, r203.ioc, r203.foc, r203.date_sources, r203.date_basis)
    assert new.notes == "Moved back to Sweden 2026-12-14: Swedish conversion of the AGM-65A, not fielded by the US."
    assert new.operators == "SWE"


def test_rb75t_move_is_inactive_but_recorded():
    from famref.edits import load_moves

    active = load_moves(ROOT / "data" / "bc_moves.tsv")
    every = load_moves(ROOT / "data" / "bc_moves.tsv", active_only=False)
    assert "mr_viggen_rb75t" not in {m["store"] for m in active}
    assert len(every) == len(active) + 1
    assert next(m for m in every if m["store"] == "mr_viggen_rb75t")["reversed"].startswith("2026-12-14")


def test_rb75t_block_is_resorted_after_the_writes(model, rep):
    from famref.fixwave import master_wave_edits

    edits = master_wave_edits(rep, model)
    sorts = [e for e in edits if e["kind"] == "sortRows"]
    n = next(r for r in rep.live if r.store == "mr_viggen_rb75t").row
    assert [(s["sheet"], s["byColumn"]) for s in sorts] == [("Air-to-surface missiles", "C"),
                                                           ("Air-to-surface missiles", "B")]
    lo, hi = (int(x) for x in sorts[0]["rows"].split(":"))
    assert lo <= n <= hi and sorts[0]["rows"] == sorts[1]["rows"]
    assert edits[-2:] == sorts
    assert {"kind": "writeCells", "sheet": "Air-to-surface missiles", "topLeft": f"B{n}",
            "rows": [["Sweden"]]} in edits


# --- fix 7 ------------------------------------------------------------------------------------
SIX = {"pla_pl-2, plaaf_pl-2": "SUN", "swe_rb24": "USA", "swe_rb24j, mr_viggen_rb24j": "USA",
       "swe_rb24l, mr_viggen_rb74, mr_gripen_rb74": "USA", "mr_gripen_rb99": "USA",
       "alm_kan-ssq-53d": "USA"}


def test_moves_with_designer_dates_get_the_designer_code(model, rep):
    from famref.fixwave import designer_row_codes

    assert designer_row_codes(ROOT, stage=FIXWAVE) == SIX
    for store, code in SIX.items():
        old = next(r for r in rep.live if r.store == store)
        new = master_row(model, store)
        assert code not in (old.operators or "").split(", "), store
        assert code in new.operators.split(", ") and set(filter(None, (old.operators or "").split(", "))) <= set(
            new.operators.split(", ")), store


# --- the outputs ------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def wave(rep, model):
    from famref.fixwave import wave_outputs

    return wave_outputs(rep, model, stage=FIXWAVE)


def test_outputs_fit_the_limits_and_master_sorts_come_last(wave):
    from famref.edits import MAX_CELLS, cells

    for name, updates in wave.files.items():
        for u in updates:
            assert u and sum(map(weight, u)) <= MAX_EDITS and sum(map(cells, u)) <= MAX_CELLS, name
    master = wave.files["master.json"]
    assert [e["kind"] for e in master[-1]] == ["sortRows", "sortRows"]
    assert not any(e["kind"] == "sortRows" for u in master[:-1] for e in u)
    assert set(wave.files) == {"master.json", "glossary_master.json", "01.json", "02.json", "03.json",
                               "05.json", "08.json"}


def test_page_edits_turn_every_live_page_into_the_corrected_page(rep, model, wave):
    from famref.research import workbook_numbers

    nums = workbook_numbers(model.books)
    for tab, book in model.books.items():
        edits = [e for u in wave.files.get(f"{nums[tab]}.json", []) for e in u]
        for g in book.glossary:
            old, new = rep.books[tab].pages[g.sheet_name], book.pages[g.sheet_name]
            mine = [e for e in edits if e["sheet"] == g.sheet_name]
            got = simulate(grid(old), [p.heading for p in old], mine, g.sheet_name)
            assert got == (grid(new), [p.heading for p in new]), (tab, g.sheet_name)


def test_glossary_edits_write_the_page_union(rep, model, wave):
    from famref.xlsx_out import master_rows

    rows = master_rows(model.books)
    for e in (e for u in wave.files["glossary_master.json"] for e in u):
        first = int(e["topLeft"][1:])
        assert e["topLeft"][0] == "D"
        for k, (v,) in enumerate(e["rows"]):
            assert v == (rows[first - 2 + k][2].operators or None)
    assert wave.problems == []


# --- controller ruling 1: Penguin codes re-derived ----------------------------------------------
def test_penguin_mk2_g_has_only_lines_that_name_no_mod(model, rep):
    assert master_row(model, "knm_penguin_mk2").operators == "BRA, NOR"
    old = next(r for r in rep.live if r.store == "spa_agm-119b")
    new = master_row(model, "spa_agm-119b").operators.split(", ")
    assert set(filter(None, (old.operators or "").split(", "))) <= set(new)
    assert {"AUS", "GRC", "NZL", "TUR", "USA"} <= set(new)
