"""famref.move_v3: moving the JDAM families to the Bombs workbook (phase 1 and phase 2)."""
import copy
import json
from pathlib import Path

import pytest

from famref.edits import MAX_CELLS, MAX_EDITS, weight
from famref.layout import grid_v3
from famref.links import load_fragments, load_workbooks, page_link
from famref.livefile import load_live_file
from famref.migrate_v3 import api_ops, v3_cells
from famref.sheetsim import plain, simulate_book

ROOT = Path(__file__).resolve().parent.parent
POST = Path("/home/claude/live-downloads/post")
A2S, BOMBS = "Air-to-surface missiles", "Bombs"
MOVED = ["GBU-31", "GBU-32", "GBU-75"]
needs_downloads = pytest.mark.skipif(not (POST / "03.xlsx").exists(), reason="the owner's post-send downloads are not here")
BASES = {"02": 191, "03": 120, "master": 300}


# ---- phase 1 ---------------------------------------------------------------------------------
def test_phase1_adds_the_sheets_and_puts_each_after_its_predecessor():
    from famref.move_v3 import phase1, phase1_files
    from famref.v3model import v3_books

    edits = phase1(ROOT)
    assert list(edits) == ["03"]
    e = edits["03"]
    assert [x["kind"] for x in e] == ["addSheet"] * 3 + ["moveSheets"] * 3
    assert [x["name"] for x in e[:3]] == MOVED
    pages = list(v3_books(ROOT)[BOMBS].pages)
    assert [(x["sheets"], x["afterSheet"]) for x in e[3:]] == [
        ([s], pages[pages.index(s) - 1]) for s in MOVED]
    assert e[3]["afterSheet"] == "GBU-24" and e[4]["afterSheet"] == "GBU-31"
    files = phase1_files({"03": 120}, ROOT)
    assert list(files) == ["03.phase1.base120.json"] and len(files["03.phase1.base120.json"]) == 1
    with pytest.raises(ValueError, match="--base 03"):
        phase1_files({}, ROOT)


@needs_downloads
def test_phase1_leaves_the_sheets_in_the_v3_order():
    from famref.move_v3 import phase1
    from famref.v3model import v3_books

    live = load_live_file(POST / "03.xlsx")
    grids = {s: [(plain(), (None,))] for s in live}
    got = simulate_book(grids, phase1(ROOT)["03"])
    assert list(got) == ["Glossary", *v3_books(ROOT)[BOMBS].pages]


def test_phase1_cli_writes_the_file(tmp_path, capsys):
    from famref.move_v3 import main

    assert main(["phase1", "--base", "03=120", "--out", str(tmp_path)], ROOT) == 0
    data = json.loads((tmp_path / "03.phase1.base120.json").read_text())
    assert len(data) == 1 and len(data[0]) == 6
    assert main(["phase1"], ROOT) == 2
    assert main(["phase1", "--base", "02=1"], ROOT) == 2
    assert main(["nope"], ROOT) == 2


# ---- phase 2 against the real downloads ------------------------------------------------------
def with_new_sheets(live03: dict) -> dict:
    """Workbook 03 after phase 1: the three empty sheets, in the V3 order."""
    from famref.v3model import v3_books

    live = copy.deepcopy(live03)
    pages = [GLOSSARY := "Glossary", *v3_books(ROOT)[BOMBS].pages]
    out = {}
    for name in pages:
        out[name] = live.get(name) or {"rows": {}, "dropdowns": [], "formats": {}}
    return out


def fake_fragments() -> dict:
    frag = dict(load_fragments(ROOT, "03"))
    frag.update({s: f"#sheet-sht_fake.{100 + i}" for i, s in enumerate(MOVED)})
    return {"03": frag}


def fake_master() -> dict:
    """The live master Glossary: one row per family and category, links as the sent edits wrote them."""
    from famref.outputs_v2 import live_after_layout
    from famref.xlsx_out import master_rows

    books = live_after_layout(ROOT).books
    wbs = {w["tab"]: (n, w) for n, w in load_workbooks(ROOT).items()}
    rows = {"1": ["Family", "Category", "Designer country", "Operators"]}
    for i, (family, tab, g) in enumerate(master_rows(books), 2):
        n, w = wbs[tab]
        frag = load_fragments(ROOT, n)[g.sheet_name]
        rows[str(i)] = [{"markdown": f"[{family}]({w['url']}{frag})"},
                        {"markdown": f"[{tab}]({page_link(w)})"}, g.designer or None, g.operators or None]
    return {"Glossary": {"rows": rows, "dropdowns": [], "formats": {}}}


@pytest.fixture(scope="module")
def real():
    from famref.move_v3 import phase2

    live = {"02": load_live_file(POST / "02.xlsx"), "03": with_new_sheets(load_live_file(POST / "03.xlsx"))}
    master = fake_master()
    result = phase2(live, BASES, ROOT, fake_fragments(), master)
    return live, master, result


@needs_downloads
def test_phase2_writes_one_file_per_workbook(real):
    _live, _master, r = real
    assert sorted(r.files) == ["02.base191.json", "03.base120.json", "master.base300.json"]


def all_edits(r, name):
    return [e for u in r.files[name] for e in u]


@needs_downloads
def test_new_pages_are_written_sparsely_with_freeze_fit_and_formats(real):
    _live, _master, r = real
    edits = all_edits(r, "03.base120.json")
    for sheet in MOVED:
        mine = [e for e in edits if e.get("sheet") == sheet]
        assert not any(e["kind"] in ("insertRows", "deleteRows", "copyCells") for e in mine)
        assert [e for e in mine if e["kind"] == "setSheetSettings"][0]["settings"] == {"lastFrozenRow": 3, "lastFrozenColumn": "A"}
        fits = [e for e in mine if e["kind"] == "fitColumns"]
        assert [f["columns"] for f in fits] == ["L:CN"]
        assert mine[-1] is fits[0]
        assert any(e["kind"] == "formatCells" and e["format"].get("alignment") == {"wrap": "wrap"} for e in mine)
        assert any(e["kind"] == "formatCells" and e["format"].get("fillColor", {}).get("hex") == "#d9d9d9" for e in mine)
        assert not any(e["kind"] == "formatCells" and "cellControl" in e["format"] for e in mine)


@needs_downloads
def test_no_write_holds_a_run_of_eight_nulls(real):
    from famref.move_v3 import longest_null_run

    _live, _master, r = real
    for name in r.files:
        assert longest_null_run(all_edits(r, name)) < 8, name


@needs_downloads
def test_dropdown_only_on_h_of_heading_and_operator_rows(real):
    from famref.move_v3 import DROPDOWN_OPTIONS
    from famref.specs import block_stores, load_spec_data, spec_rows
    from famref.layout import render_page_v3
    from famref.v3model import v3_books, v3_options

    _live, _master, r = real
    edits = all_edits(r, "03.base120.json")
    w = load_workbooks(ROOT)["03"]
    opts, data = v3_options("03", ROOT), load_spec_data(ROOT)
    pages = v3_books(ROOT)[BOMBS].pages
    assert DROPDOWN_OPTIONS == [{"label": l, "color": {"kind": "none"}} for l in ("High", "Medium", "Low")]
    total = 0
    for sheet in MOVED:
        rendered = render_page_v3(pages[sheet], page_link(w), opts, lambda b: spec_rows(block_stores(b), opts, data))
        want = {n for n, x in enumerate(rendered, 1) if x.kind in ("heading", "data")}
        got = set()
        mine = [e for e in edits if e["kind"] == "makeDropdown" and e["sheet"] == sheet]
        for e in mine:
            assert e["options"] == DROPDOWN_OPTIONS and e["range"].startswith("H")
            lo, _, hi = e["range"][1:].partition(":H")
            got |= set(range(int(lo), int(hi or lo) + 1))
        assert got == want
        assert len(mine) == {"GBU-31": 4, "GBU-32": 2, "GBU-75": 2}[sheet]   # one per run: each block's heading, its operator rows
        total += len(mine)
    assert not [e for e in edits if e["kind"] == "makeDropdown" and e["sheet"] not in MOVED]
    assert total == 8


@needs_downloads
def test_limits_per_update(real):
    _live, _master, r = real
    for name, updates in r.files.items():
        for u in updates:
            assert 0 < sum(map(weight, u)) <= MAX_EDITS, name
            assert sum(map(api_ops, u)) <= 60, name
            assert sum(map(v3_cells, u)) <= MAX_CELLS, name
            kinds = [e["kind"] for e in u]
            fits = [i for i, k in enumerate(kinds) if k == "fitColumns"]
            assert fits == list(range(len(kinds) - len(fits), len(kinds))), "fitColumns last"


@needs_downloads
def test_new_pages_equal_the_v3_model_and_existing_pages_gain_only_the_new_columns(real):
    live, _master, r = real
    final, want = r.final["03"], r.expected["03"]
    for sheet in MOVED:
        got = final[sheet]
        for n, (f, cells) in enumerate(want[sheet], 1):
            assert tuple(got[n - 1][1][:len(cells)]) == tuple(cells)
            assert {k: got[n - 1][0][k] for k in f} == f
        assert all(not any(cells) and fmt == plain() for fmt, cells in got[len(want[sheet]):])   # nothing below the page
    # every page of 03 other than the Glossary: only label and option-name rows, new columns, changed
    from famref.v3model import v3_options

    n_sent = 85
    for sheet, rows in live["03"].items():
        if sheet == "Glossary" or sheet in MOVED:
            continue
        before = {int(k): v for k, v in rows["rows"].items()}
        after = {n: list(c) for n, (_f, c) in enumerate(final[sheet], 1)}
        for n, cells in after.items():
            old = list(before.get(n, []))
            assert [_n(v) for v in cells[:3 + n_sent]] == [_n(v) for v in (old + [None] * 99)[:3 + n_sent]], (sheet, n)
            assert any(c is not None for c in cells[3 + n_sent:]) <= (cells[0] in ("Specifications", "Store"))
    assert len(v3_options("03", ROOT)) == 89


def _n(v):
    return None if v in ("", None) else (v["markdown"] if isinstance(v, dict) else v)


@needs_downloads
def test_existing_pages_get_only_label_and_name_cells_bold_wrap_and_a_fit(real):
    _live, _master, r = real
    edits = [e for e in all_edits(r, "03.base120.json") if e.get("sheet") not in (*MOVED, "Glossary")]
    kinds = {e["kind"] for e in edits}
    assert kinds == {"writeCells", "formatCells", "fitColumns"}
    for e in edits:
        if e["kind"] == "writeCells":
            assert e["topLeft"].startswith("CK") and len(e["rows"]) == 2 and all(len(x) == 4 for x in e["rows"])
        if e["kind"] == "fitColumns":
            assert e["columns"] == "CK:CN"
    # the new run continues the group of the column before it, so no new label is written
    assert all(e["rows"][0] == [None] * 4 and e["rows"][1] == [
        "PassiveRadarGuidanceFrequencies", "Frequency", "PeakPower", "RangeGate"] for e in edits if e["kind"] == "writeCells")


@needs_downloads
def test_glossaries_show_the_new_families(real):
    from famref.layout import render_glossary
    from famref.v3model import v3_books

    _live, _master, r = real
    for n, tab in (("02", A2S), ("03", BOMBS)):
        got = r.final[n]["Glossary"]
        names = [c[1]["markdown"] if isinstance(c[1], dict) else c[1] for _f, c in got if c[1]]
        have = [x for x in MOVED if any(f"[{x}]" in str(y) for y in names)]
        assert have == (MOVED if n == "03" else [])
    links = [c[1]["markdown"] for _f, c in r.final["03"]["Glossary"] if isinstance(c[1], dict) and c[1]["markdown"].startswith("[GBU-31]")]
    # GBU-31 guides two ways (Unguided / none; IR homing), so it has a row in each group
    assert links == ["[GBU-31](https://claude.ai/artifact/KhrT73WKZsG6Muaf2fAWMx#sheet-sht_fake.100)"] * 2


@needs_downloads
def test_02_deletes_the_moved_sheets_last(real):
    _live, _master, r = real
    edits = all_edits(r, "02.base191.json")
    assert [e["sheet"] for e in edits if e["kind"] == "deleteSheet"] == MOVED
    assert [e["kind"] for e in edits[-3:]] == ["deleteSheet"] * 3
    assert not set(MOVED) & set(r.final["02"])
    assert len(r.final["02"]) == 70   # 69 pages + Glossary


@needs_downloads
def test_master_rows_are_found_and_written_a_to_b(real):
    _live, master, r = real
    edits = all_edits(r, "master.base300.json")
    assert [e["kind"] for e in edits] == ["writeCells"] * 3
    w3 = load_workbooks(ROOT)["03"]
    rows = {int(k): v for k, v in master["Glossary"]["rows"].items()}
    for e, family, frag in zip(edits, MOVED, ("#sheet-sht_fake.100", "#sheet-sht_fake.101", "#sheet-sht_fake.102")):
        row = int(e["topLeft"][1:])
        assert e["topLeft"][0] == "A" and rows[row][0]["markdown"].startswith(f"[{family}](")
        assert e["rows"] == [[{"markdown": f"[{family}]({w3['url']}{frag})"},
                              {"markdown": f"[Bombs]({w3['url']}#sheet-{w3['glossary_sheet_id']})"}]]


@needs_downloads
def test_master_family_must_be_found_exactly_once():
    from famref.move_v3 import MoveError, master_edits
    from famref.v3model import moved_sheets

    page = fake_master()["Glossary"]
    wbs = load_workbooks(ROOT)
    frag = {**{n: load_fragments(ROOT, n) for n in wbs}, **fake_fragments()}
    rows = dict(page["rows"])
    gone = {k: v for k, v in rows.items() if "[GBU-75]" not in str(v[0])}
    with pytest.raises(MoveError, match="GBU-75.*0 rows"):
        master_edits({"rows": gone}, moved_sheets(ROOT), wbs, frag)
    twice = dict(rows)
    twice["999"] = next(v for v in rows.values() if "[GBU-75]" in str(v[0]))
    with pytest.raises(MoveError, match="GBU-75.*2 rows"):
        master_edits({"rows": twice}, moved_sheets(ROOT), wbs, frag)
    # The moved sheets' real fragments were recorded after phase 1 (47d6596): leave them out to keep
    # testing the missing-fragment refusal.
    real = {n: load_fragments(ROOT, n) for n in wbs}
    real["03"] = {s: f for s, f in real["03"].items() if s not in MOVED}
    with pytest.raises(MoveError, match="linkFragment"):
        master_edits(page, moved_sheets(ROOT), wbs, real)


@needs_downloads
def test_a_second_run_on_the_moved_state_produces_no_edits(real):
    from famref.move_v3 import live_from_grids, phase2

    _live, master, r = real
    moved = {n: live_from_grids(r.final[n]) for n in ("02", "03")}
    again = phase2(moved, BASES, ROOT, fake_fragments(), live_from_grids(r.final["master"])["Glossary"] and
                   live_from_grids(r.final["master"]))
    assert again.files == {}


@needs_downloads
def test_phase2_refuses_missing_fragments_missing_sheets_and_nonblank_new_sheets(real):
    from famref.move_v3 import MoveError, phase2

    live, _master, _r = real
    # The moved sheets' real fragments were recorded after phase 1 (47d6596): leave them out.
    real03 = {s: f for s, f in load_fragments(ROOT, "03").items() if s not in MOVED}
    with pytest.raises(MoveError, match="linkFragment.*GBU-31"):
        phase2(live, BASES, ROOT, {"03": real03})
    no_sheet = {"02": live["02"], "03": {k: v for k, v in live["03"].items() if k != "GBU-32"}}
    with pytest.raises(MoveError, match="GBU-32.*phase 1"):
        phase2(no_sheet, BASES, ROOT, fake_fragments())
    dirty = copy.deepcopy(live)
    dirty["03"]["GBU-32"]["rows"] = {"1": ["something"]}
    with pytest.raises(MoveError, match="not blank"):
        phase2(dirty, BASES, ROOT, fake_fragments())
    with pytest.raises(MoveError, match="--live 03"):
        phase2({"02": live["02"]}, BASES, ROOT, fake_fragments())
    with pytest.raises(MoveError, match="--base master"):
        phase2(live, {"02": 1, "03": 1}, ROOT, fake_fragments(), fake_master())


@needs_downloads
def test_a_live_glossary_that_is_neither_old_nor_new_is_refused(real):
    from famref.move_v3 import MoveError, phase2

    live, _master, _r = real
    bad = copy.deepcopy(live)
    bad["03"]["Glossary"]["rows"]["5"] = ["tampered"]
    with pytest.raises(MoveError, match="Glossary"):
        phase2(bad, BASES, ROOT, fake_fragments())


@needs_downloads
def test_cli_phase2_writes_files_and_summary(tmp_path, real, capsys):
    from famref.move_v3 import main, live_from_grids

    live, master, _r = real
    # the CLI reads files: write the faked phase-1 state as JSON in the readCells form
    for n in ("02", "03"):
        (tmp_path / f"{n}.json").write_text(json.dumps(live[n]), encoding="utf-8")
    (tmp_path / "master.json").write_text(json.dumps(master), encoding="utf-8")
    out = tmp_path / "out"
    code = main(["phase2", "--base", "02=191", "--base", "03=120", "--base", "master=300",
                 "--live", f"02={tmp_path / '02.json'}", "--live", f"03={tmp_path / '03.json'}",
                 "--master", str(tmp_path / "master.json"), "--out", str(out)], ROOT, fragments=fake_fragments())
    assert code == 0
    assert sorted(p.name for p in out.iterdir()) == ["02.base191.json", "03.base120.json", "SUMMARY.md", "master.base300.json"]
    text = (out / "SUMMARY.md").read_text()
    assert "longest run of nulls" in text and "expected final revision" in text
    assert main(["phase2", "--base", "02=1"], ROOT) == 2
    assert main(["phase2", "--live", "02=nothere.xlsx"], ROOT) == 2
