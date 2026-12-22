import json

import openpyxl

from famref.books import CategoryBook, GlossaryRow
from famref.links import master_link_edits
from famref.xlsx_out import write_master_glossary_xlsx


def gr(family, sheet=None, designer="United States", operators="USA"):
    return GlossaryRow(family, sheet or family, designer, "IR", "x", operators)


BOOKS = {
    "Air-to-air missiles": CategoryBook("Air-to-air missiles", [gr("RB 04C", "RB 04C"), gr("AIM-9 (Sidewinder)", "AIM-9")]),
    "Air-to-surface missiles": CategoryBook("Air-to-surface missiles", [gr("RB 04C", "RB 04C"), gr("AGM-65")]),
}
WORKBOOKS = [
    {"n": "01", "tab": "Air-to-air missiles", "url": "https://x/aa", "glossary_sheet_id": "sht_g1.0"},
    {"n": "02", "tab": "Air-to-surface missiles", "url": "https://x/as", "glossary_sheet_id": "sht_g2.0"},
]
FRAGS = {"01": {"RB 04C": "#sheet-a.1", "AIM-9": "#sheet-a.0"}, "02": {"RB 04C": "#sheet-b.1", "AGM-65": "#sheet-b.0"}}


def test_master_glossary_rows(tmp_path):
    path = tmp_path / "m.xlsx"
    write_master_glossary_xlsx(BOOKS, path)
    wb = openpyxl.load_workbook(path)
    assert wb.sheetnames == ["Glossary"]
    ws = wb["Glossary"]
    rows = [[c.value for c in r] for r in ws.iter_rows()]
    assert rows[0] == ["Family", "Category", "Designer country", "Operators"]
    assert len(rows) - 1 == sum(len(b.glossary) for b in BOOKS.values())
    assert [r[0] for r in rows[1:]] == ["AGM-65", "AIM-9 (Sidewinder)", "RB 04C", "RB 04C"]
    assert [r[1] for r in rows[1:] if r[0] == "RB 04C"] == ["Air-to-air missiles", "Air-to-surface missiles"]
    assert ws["A1"].font.bold and ws.freeze_panes == "B2"


def test_master_link_edits_match_xlsx_order():
    edits = master_link_edits(BOOKS, WORKBOOKS, FRAGS)
    assert len(edits) == 1 and edits[0]["kind"] == "writeCells" and edits[0]["sheet"] == "Glossary"
    assert edits[0]["topLeft"] == "A2"
    rows = edits[0]["rows"]
    assert rows[0] == [{"markdown": "[AGM-65](https://x/as#sheet-b.0)"},
                       {"markdown": "[Air-to-surface missiles](https://x/as#sheet-sht_g2.0)"}]
    assert rows[1][0] == {"markdown": "[AIM-9 \\(Sidewinder\\)](https://x/aa#sheet-a.0)"}
    assert rows[2][1]["markdown"] == "[Air-to-air missiles](https://x/aa#sheet-sht_g1.0)"
    assert rows[3][0]["markdown"].endswith("(https://x/as#sheet-b.1)")


def test_master_link_edits_split_at_half_the_cell_limit():
    from famref.edits import MAX_CELLS

    n = MAX_CELLS // 2 + 3
    books = {"Bombs": CategoryBook("Bombs", [gr(f"F{i:05d}") for i in range(n)])}
    workbooks = [{"n": "03", "tab": "Bombs", "url": "https://x/b", "glossary_sheet_id": "sht_g.0"}]
    frags = {"03": {f"F{i:05d}": f"#sheet-{i}" for i in range(n)}}
    edits = master_link_edits(books, workbooks, frags)
    assert [(e["topLeft"], len(e["rows"])) for e in edits] == [("A2", MAX_CELLS // 2), (f"A{MAX_CELLS // 2 + 2}", 3)]
    assert all(sum(len(r) for r in e["rows"]) <= MAX_CELLS for e in edits)


def test_glossary_link_edits_blank_the_leftover_live_rows():
    from famref.links import glossary_link_edits

    book = CategoryBook("Bombs", [gr("A"), gr("B (x)")])
    edits = glossary_link_edits(book, {"A": "#sheet-1", "B (x)": "#sheet-2"}, "https://x/b", live_last=5)
    assert edits[0]["topLeft"] == "A2" and edits[0]["rows"][1][0] == {"markdown": "[B \\(x\\)](https://x/b#sheet-2)"}
    assert edits[1] == {"kind": "writeCells", "sheet": "Glossary", "topLeft": "A4", "rows": [[None] * 5] * 2}
    assert len(glossary_link_edits(book, {"A": "#1", "B (x)": "#2"}, "u", live_last=3)) == 1


def test_master_cli_writes_where_it_is_told(tmp_path):
    from famref.links import master_cli

    xlsx, out = master_cli(xlsx_dir=tmp_path, json_path=tmp_path / "edits.json")
    assert xlsx == tmp_path / "master-glossary.xlsx" and xlsx.exists()
    updates = json.loads(out.read_text(encoding="utf-8"))
    assert updates and all(e["sheet"] == "Glossary" for u in updates for e in u)
