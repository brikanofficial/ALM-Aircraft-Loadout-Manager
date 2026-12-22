"""Edit lists that turn the live Glossary's Family cells into links to the family pages."""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

from famref.edits import MAX_CELLS, MAX_EDITS
from famref.families import ROOT

GLOSSARY_SHEET = "Glossary"
# Last used row of the live Glossary when it is not families + 1 (the book shrank after Task 5).
LIVE_LAST_ROW = {"02": 74, "10": 13}


def _escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]").replace("(", "\\(").replace(")", "\\)")


def load_workbooks(root: Path = ROOT) -> dict[str, dict]:
    """data/workbooks.tsv rows by workbook number."""
    with open(root / "data" / "workbooks.tsv", encoding="utf-8", newline="") as fh:
        return {w["n"]: w for w in csv.DictReader(fh, delimiter="\t")}


def load_fragments(root: Path, n: str) -> dict[str, str]:
    """sheet name -> linkFragment of workbook `n`."""
    return json.loads((root / "data" / "fragments" / f"fragments_{n}.json").read_text(encoding="utf-8"))


def page_link(w: dict) -> str:
    """The Glossary link a workbook's pages carry."""
    return f"{w['url']}#sheet-{w['glossary_sheet_id']}"


def family_linker(w: dict, frag: dict, book):
    """The Glossary Family link function of a workbook: the family's page link, or None without a page."""
    def family_link(g):
        return w["url"] + frag[g.sheet_name] if g.sheet_name in frag and g.sheet_name in book.pages else None
    return family_link


def glossary_link_edits(book, fragments: dict[str, str], url: str, live_last: int | None = None) -> list[dict]:
    """One writeCells for Glossary A2:E<last> (Family as a markdown link to its page), plus a
    second one that blanks leftover rows when the live Glossary is longer than the book.

    `fragments` maps sheet name -> linkFragment from readSheets; `url` is the workbook link.
    """
    missing = [g.sheet_name for g in book.glossary if g.sheet_name not in fragments]
    if missing:
        raise KeyError(f"no linkFragment for sheets: {missing}")
    rows = [[{"markdown": f"[{_escape(g.family)}]({url}{fragments[g.sheet_name]})"},
             g.designer or None, g.guidance or None, g.designations or None, g.operators or None]
            for g in book.glossary]
    edits = [{"kind": "writeCells", "sheet": GLOSSARY_SHEET, "topLeft": "A2", "rows": rows}]
    last = len(rows) + 1
    if live_last and live_last > last:
        blank = [[None] * 5 for _ in range(live_last - last)]
        edits.append({"kind": "writeCells", "sheet": GLOSSARY_SHEET, "topLeft": f"A{last + 1}", "rows": blank})
    assert len(edits) <= MAX_EDITS and sum(len(r) for e in edits for r in e["rows"]) <= MAX_CELLS
    return edits


def master_link_edits(books, workbooks, fragments: dict[str, dict[str, str]]) -> list[dict]:
    """writeCells on the master Glossary, A2:B<last>, in the same row order as the master .xlsx:
    Family links to its page, Category links to that workbook's Glossary.

    `workbooks` is the rows of data/workbooks.tsv; `fragments` maps workbook n -> {sheet name -> linkFragment}.
    The rows are split in several writeCells only if one would pass MAX_CELLS.
    """
    from famref.xlsx_out import master_rows

    by_tab = {w["tab"]: w for w in workbooks}
    rows = []
    for family, tab, g in master_rows(books):
        w = by_tab[tab]
        frag = fragments[w["n"]].get(g.sheet_name)
        if frag is None:
            raise KeyError(f"no linkFragment for {tab}: {g.sheet_name}")
        rows.append([{"markdown": f"[{_escape(family)}]({w['url']}{frag})"},
                     {"markdown": f"[{_escape(tab)}]({w['url']}#sheet-{w['glossary_sheet_id']})"}])
    step = MAX_CELLS // 2
    return [{"kind": "writeCells", "sheet": "Glossary", "topLeft": f"A{i + 2}", "rows": rows[i:i + step]}
            for i in range(0, len(rows), step)]


def master_cli(root: Path = ROOT, xlsx_dir: Path | None = None, json_path: Path | None = None) -> tuple[Path, Path]:
    """Write the master Glossary .xlsx (into xlsx_dir, default books.OUT_DIR) and its link edits
    (json_path, default out/master_glossary_edits.json)."""
    from famref.books import OUT_DIR
    from famref.pages import build_all
    from famref.xlsx_out import write_master_glossary_xlsx

    with open(root / "data" / "workbooks.tsv", encoding="utf-8", newline="") as fh:
        workbooks = list(csv.DictReader(fh, delimiter="\t"))
    _rows, books = build_all(root)
    fragments = {w["n"]: json.loads((root / "data" / "fragments" / f"fragments_{w['n']}.json").read_text(encoding="utf-8"))
                 for w in workbooks}
    xlsx = Path(xlsx_dir or OUT_DIR) / "master-glossary.xlsx"
    xlsx.parent.mkdir(parents=True, exist_ok=True)
    write_master_glossary_xlsx(books, xlsx)
    updates, current, cells = [], [], 0
    for e in master_link_edits(books, workbooks, fragments):
        n = sum(len(r) for r in e["rows"])
        if current and (len(current) >= MAX_EDITS or cells + n > MAX_CELLS):
            updates.append(current)
            current, cells = [], 0
        current.append(e)
        cells += n
    updates.append(current)
    out = Path(json_path) if json_path else root / "out" / "master_glossary_edits.json"
    out.write_text(json.dumps(updates, ensure_ascii=False), encoding="utf-8")
    return xlsx, out


def glossary_cli(n: str, fragments_path: str, root: Path = ROOT) -> Path:
    from famref.pages import build_all

    with open(root / "data" / "workbooks.tsv", encoding="utf-8", newline="") as fh:
        wb = next(r for r in csv.DictReader(fh, delimiter="\t") if r["n"] == n)
    _rows, books = build_all(root)
    book = books[wb["tab"]]
    fragments = json.loads(Path(fragments_path).read_text(encoding="utf-8"))
    edits = glossary_link_edits(book, fragments, wb["url"], LIVE_LAST_ROW.get(n, len(book.glossary) + 1))
    out = root / "out" / f"glossary_edits_{n}.json"
    out.write_text(json.dumps(edits, ensure_ascii=False), encoding="utf-8")
    return out


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "glossary":
        print(glossary_cli(sys.argv[2], sys.argv[3]))
    elif len(sys.argv) == 2 and sys.argv[1] == "master":
        print(*master_cli(), sep="\n")
    else:
        sys.exit("usage: python3 -m famref.links glossary <NN> <fragments.json> | master")
