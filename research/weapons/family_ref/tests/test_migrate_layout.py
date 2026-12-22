"""The one-off migration of the 10 live workbooks from layout V1 to V2 (famref.migrate_layout)."""
import re
from pathlib import Path

import pytest

from famref.edits import MAX_CELLS, MAX_EDITS, cells, weight
from famref.layout import V1, V2, guidance_order, render_glossary, render_page
from famref.links import family_linker, glossary_link_edits, load_fragments, load_workbooks, page_link
from famref.sheetdiff import grid, simulate_rendered

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "layout"
BASES = {"01": 28, "02": 30, "03": 25, "04": 8, "05": 13, "06": 4, "07": 13, "08": 25, "09": 6, "10": 5}


def workbooks():
    return load_workbooks(ROOT)


def fragments(n):
    return load_fragments(ROOT, n)


@pytest.fixture(scope="module")
def mig(after_round5):
    from famref.migrate_layout import migration_edits, migration_files

    return migration_edits(after_round5, ROOT), migration_files(after_round5, ROOT)


def test_every_page_simulates_to_its_v2_rendering(after_round5, mig):
    edits, _ = mig
    pages = 0
    for n, w in workbooks().items():
        book = after_round5.books[w["tab"]]
        link = page_link(w)
        for sheet, rows in book.pages.items():
            mine = [e for e in edits[n] if e["sheet"] == sheet]
            got = simulate_rendered(render_page(rows, V1), mine, sheet)
            assert got == grid(render_page(rows, V2, link)), (n, sheet)
            pages += 1
    assert pages == 368


def test_page_edits_have_the_exact_shape(after_round5, mig):
    edits, _ = mig
    w = workbooks()["01"]
    book = after_round5.books[w["tab"]]
    sheet, rows = next((s, r) for s, r in book.pages.items() if sum(p.heading for p in r) > 1)
    mine = [e for e in edits["01"] if e["sheet"] == sheet]
    link = page_link(w)
    assert mine[:3] == [
        {"kind": "insertRows", "sheet": sheet, "besideRow": 1, "side": "above", "count": 1},
        {"kind": "writeCells", "sheet": sheet, "topLeft": "A1", "rows": [[{"markdown": f"[◀ Glossary]({link})"}]]},
        {"kind": "setSheetSettings", "sheet": sheet, "settings": {"lastFrozenRow": 2, "lastFrozenColumn": "A"}}]
    gaps = mine[3:]
    assert gaps and all(e["kind"] == "insertRows" and e["side"] == "below" and e["count"] == 2 for e in gaps)
    assert [e["besideRow"] for e in gaps] == sorted((e["besideRow"] for e in gaps), reverse=True)
    heads = [i for i, p in enumerate(rows) if p.heading][1:]
    assert len(gaps) == len(heads)
    for e, i in zip(gaps, reversed(heads)):
        assert e["besideRow"] == i + 2  # the sheet row of model row i-1 once the link row is in, no gaps yet
        assert not rows[i - 1].heading


def test_glossary_becomes_the_v2_rendering(after_round5, mig):
    edits, _ = mig
    for n, w in workbooks().items():
        book = after_round5.books[w["tab"]]
        frag = fragments(n)
        family_link = family_linker(w, frag, book)
        order = guidance_order(after_round5.live, w["tab"])
        mine = [e for e in edits[n] if e["sheet"] == "Glossary"]
        v2 = render_glossary(book, V2, order, family_link)
        got = simulate_rendered(render_glossary(book, V1, None, family_link), mine, "Glossary")
        assert got == grid(v2), n
        assert [e["kind"] for e in mine if e["kind"] != "writeCells"] == ["formatCells", "fitColumns", "setSheetSettings"]
        assert mine[-1]["settings"] == {"lastFrozenRow": 1, "lastFrozenColumn": "A"}
        assert mine[-2] == {"kind": "fitColumns", "sheet": "Glossary", "columns": "A:B"}
        fmt = next(e for e in mine if e["kind"] == "formatCells")
        assert fmt["format"] == {"font": {"bold": True}, "fillColor": {"kind": "rgb", "hex": "#d9d9d9"}}
        assert fmt["ranges"] == [f"A{i + 1}:E{i + 1}" for i, r in enumerate(v2) if r.kind == "group"]


def test_updates_respect_limits_and_bases(mig):
    edits, files = mig
    assert sorted(files) == sorted(f"{n}.base{b}.json" for n, b in BASES.items())
    for name, updates in files.items():
        n = name[:2]
        assert [e for u in updates for e in u] == edits[n]
        for u in updates:
            assert u and sum(map(weight, u)) <= MAX_EDITS and sum(map(cells, u)) <= MAX_CELLS


def test_no_master_edits_and_edits_only_for_pages_and_the_glossary(after_round5, mig):
    edits, _ = mig
    for n, w in workbooks().items():
        book = after_round5.books[w["tab"]]
        assert {e["sheet"] for e in edits[n]} == set(book.pages) | {"Glossary"}
        for g in book.glossary:  # today every family has a page and a fragment
            assert g.sheet_name in book.pages and g.sheet_name in fragments(n)


def test_a_family_without_a_page_is_plain_text_and_gets_no_page_edit():
    from famref.books import CategoryBook, GlossaryRow
    from famref.migrate_layout import glossary_groups

    book = CategoryBook("T", [GlossaryRow("Ghost", "Ghost", "USA", "Guide", "G-1", ""),
                              GlossaryRow("Real", "Real", "USA", "Guide", "R-1", "")], pages={"Real": []})
    w = {"url": "https://x"}
    groups = glossary_groups(book, ["Guide"], family_linker(w, {"Ghost": "#sheet-7", "Real": "#sheet-1"}, book))
    rows = groups[0][0]["rows"]
    assert rows[2][1] == "Ghost" and rows[3][1] == {"markdown": "[Real](https://x#sheet-1)"}
    assert not any(e.get("sheet") == "Ghost" for g in groups for e in g)


def test_glossary_family_links_equal_the_link_cells_of_glossary_link_edits(after_round5, mig):
    edits, _ = mig
    for n, w in workbooks().items():
        book = after_round5.books[w["tab"]]
        want = {c["markdown"] for e in glossary_link_edits(book, fragments(n), w["url"])
                for row in e["rows"] for c in row[:1] if isinstance(c, dict)}
        got = {c["markdown"] for e in edits[n] if e["sheet"] == "Glossary" and e["kind"] == "writeCells"
               for row in e["rows"] for c in row[1:2] if isinstance(c, dict)}
        assert got == want and len(want) == len(book.glossary), n


def test_every_page_a1_link_goes_to_the_glossary_sheet(after_round5, mig):
    edits, _ = mig
    for n, w in workbooks().items():
        book = after_round5.books[w["tab"]]
        want = {"markdown": f"[◀ Glossary]({w['url']}#sheet-{w['glossary_sheet_id']})"}
        for sheet in book.pages:
            a1 = [e for e in edits[n] if e["sheet"] == sheet and e["kind"] == "writeCells" and e["topLeft"] == "A1"]
            assert len(a1) == 1 and a1[0]["rows"] == [[want]], (n, sheet)


def test_a_v2_glossary_with_fewer_rows_than_v1_raises_naming_the_workbook(monkeypatch):
    from famref import migrate_layout
    from famref.books import CategoryBook, GlossaryRow

    book = CategoryBook("Bombs", [GlossaryRow("A", "A", "USA", "Guide", "A-1", "")], pages={})
    monkeypatch.setattr(migrate_layout, "render_glossary", lambda *a, **k: [])
    with pytest.raises(ValueError, match="Bombs"):
        migrate_layout.glossary_groups(book, ["Guide"], lambda g: None)


def test_build_deletes_only_json_and_summary(after_round5, tmp_path):
    from famref.migrate_layout import build

    (tmp_path / "old.json").write_text("[]")
    (tmp_path / "SUMMARY.md").write_text("old")
    (tmp_path / "notes.txt").write_text("keep")
    (tmp_path / "keep.md").write_text("keep")
    build(after_round5, ROOT, tmp_path)
    assert not (tmp_path / "old.json").exists()
    assert (tmp_path / "notes.txt").read_text() == "keep" and (tmp_path / "keep.md").read_text() == "keep"
    assert "old" != (tmp_path / "SUMMARY.md").read_text()


def test_summary_states_base_rule_and_expected_final_revisions(after_round5, mig):
    from famref.migrate_layout import summary_markdown

    _, files = mig
    text = summary_markdown(after_round5, ROOT, files)
    assert "update k uses base + k - 1" in text
    final = {n: BASES[n] + len(files[f"{n}.base{BASES[n]}.json"]) for n in BASES}
    for n, rev in final.items():
        assert f"expected final revision {rev}" in text.split(f"## {n} ")[1].split("## ")[0], n


def test_a_page_whose_gap_has_no_data_row_raises():
    from famref.migrate_layout import page_edits
    from famref.pages import PageRow

    rows = [PageRow(heading=True, designation="A"), PageRow(heading=True, designation="B")]
    with pytest.raises(ValueError, match="Sheet X"):
        page_edits("Sheet X", rows, "https://x#sheet-1")


def test_rebuild_equals_committed_out_layout(after_round5, tmp_path):
    from famref.migrate_layout import build

    build(after_round5, ROOT, tmp_path)
    built = sorted(p.name for p in tmp_path.iterdir())
    assert built == sorted(p.name for p in OUT.iterdir())
    for name in built:
        assert (tmp_path / name).read_bytes() == (OUT / name).read_bytes(), name


def test_written_text_has_no_workflow_words():
    text = "".join(p.read_text(encoding="utf-8") for p in OUT.glob("*.json"))
    assert not re.search(r"\bround \d|\bruling\b|\bPHASE\b", text, re.I)
