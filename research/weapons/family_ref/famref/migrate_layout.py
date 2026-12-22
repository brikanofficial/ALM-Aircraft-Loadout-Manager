"""One-off migration of the 10 live workbooks from layout V1 to layout V2 (famref.layout).

Builds, per workbook, the edits that turn each page (Glossary link row, two blank rows above every
later variant heading, frozen rows) and the Glossary (grouped by guidance type) into their V2
rendering, from the live state after round 5. Nothing here is sent.

    python3 -m famref.migrate_layout build [--out DIR]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from famref.edits import MAX_CELLS, pack_groups
from famref.families import ROOT
from famref.layout import V2, GLOSSARY_V2_COLUMNS, guidance_order, render_glossary
from famref.links import GLOSSARY_SHEET, family_linker, load_fragments, load_workbooks, page_link

OUT = ROOT / "out" / "layout"
# The live revisions the files are sent on (the live sheets after round 5).
BASES = {"01": 28, "02": 30, "03": 25, "04": 8, "05": 13, "06": 4, "07": 13, "08": 25, "09": 6, "10": 5}
GROUP_FORMAT = {"font": {"bold": True}, "fillColor": {"kind": "rgb", "hex": "#d9d9d9"}}


def page_groups(sheet: str, rows: list, link: str) -> list[list[dict]]:
    """The edit groups of one page: the top (link row, frozen rows), then one group per gap, bottom-up.

    Sheet rows are those with the link row in and no gap yet, so the gaps go in from the bottom up."""
    if not rows or not rows[0].heading:
        raise ValueError(f"{sheet}: the page must start with a variant heading")
    groups = [[
        {"kind": "insertRows", "sheet": sheet, "besideRow": 1, "side": "above", "count": 1},
        {"kind": "writeCells", "sheet": sheet, "topLeft": "A1", "rows": [[{"markdown": f"[◀ Glossary]({link})"}]]},
        {"kind": "setSheetSettings", "sheet": sheet, "settings": {"lastFrozenRow": 2, "lastFrozenColumn": "A"}},
    ]]
    for i in reversed(range(1, len(rows))):
        if not rows[i].heading:
            continue
        if rows[i - 1].heading:
            raise ValueError(f"{sheet}: the variant heading {rows[i].designation!r} has no data row above it")
        # model row i-1 sits on V1 row i + 2 (header row 1, model row 0 on row 2), one lower with the link row
        groups.append([{"kind": "insertRows", "sheet": sheet, "besideRow": (i - 1) + 3, "side": "below",
                        "count": V2.variant_gap}])
    return groups


def page_edits(sheet: str, rows: list, link: str) -> list[dict]:
    return [e for g in page_groups(sheet, rows, link) for e in g]


def glossary_groups(book, order: list[str], family_link) -> list[list[dict]]:
    """The Glossary's edit groups: the V2 rendering written from A1 (in blocks under the cell limit),
    the group rows formatted, the columns fitted and the sheet frozen."""
    rendered = render_glossary(book, V2, order, family_link)
    if len(rendered) < len(book.glossary) + 1:
        raise ValueError(f"{book.tab}: the V2 Glossary has {len(rendered)} rows, fewer than the "
                         f"{len(book.glossary) + 1} of the V1 Glossary; a V1 row would be left behind")
    assert tuple(rendered[0].cells) == tuple(GLOSSARY_V2_COLUMNS)
    rows = [list(r.cells) for r in rendered]
    step = MAX_CELLS // len(GLOSSARY_V2_COLUMNS)
    writes = [{"kind": "writeCells", "sheet": GLOSSARY_SHEET, "topLeft": f"A{i + 1}", "rows": rows[i:i + step]}
              for i in range(0, len(rows), step)]
    rest = [
        {"kind": "formatCells", "sheet": GLOSSARY_SHEET,
         "ranges": [f"A{i + 1}:E{i + 1}" for i, r in enumerate(rendered) if r.kind == "group"],
         "format": GROUP_FORMAT},
        {"kind": "fitColumns", "sheet": GLOSSARY_SHEET, "columns": "A:B"},
        {"kind": "setSheetSettings", "sheet": GLOSSARY_SHEET, "settings": {"lastFrozenRow": 1, "lastFrozenColumn": "A"}},
    ]
    groups = [[w] for w in writes]
    groups[-1] = groups[-1] + rest
    return groups


def _groups(live, root: Path) -> dict[str, list[list[dict]]]:
    out: dict[str, list[list[dict]]] = {}
    for n, w in load_workbooks(root).items():
        book = live.books[w["tab"]]
        frag = load_fragments(root, n)
        link = page_link(w)
        family_link = family_linker(w, frag, book)
        groups: list[list[dict]] = []
        for sheet, rows in book.pages.items():
            groups += page_groups(sheet, rows, link)
        groups += glossary_groups(book, guidance_order(live.live, w["tab"]), family_link)
        out[n] = groups
    return out


def migration_edits(live, root: Path = ROOT) -> dict[str, list[dict]]:
    """Workbook number -> its edits in order."""
    return {n: [e for g in gs for e in g] for n, gs in _groups(live, root).items()}


def migration_files(live, root: Path = ROOT) -> dict[str, list[list[dict]]]:
    """File name (carrying the base revision) -> the packed updates, in the order they are sent."""
    return {f"{n}.base{BASES[n]}.json": pack_groups(gs) for n, gs in _groups(live, root).items()}


def summary_markdown(live, root: Path, files: dict[str, list[list[dict]]]) -> str:
    wbs = load_workbooks(root)
    lines = ["# Layout V2 migration", "",
             "Built with: `python3 -m famref.migrate_layout build`", "",
             "Each file holds one workbook's updates, in the order they are sent. The first update of each file "
             "uses the base revision in its name; update k uses base + k - 1. The master list gets no edit.", ""]
    total_updates = total_edits = 0
    for n, w in wbs.items():
        book = live.books[w["tab"]]
        name = f"{n}.base{BASES[n]}.json"
        updates = files[name]
        rendered = render_glossary(book, V2, guidance_order(live.live, w["tab"]))
        groups = [r.cells[0] for r in rendered if r.kind == "group"]
        gaps = sum(sum(p.heading for p in rows[1:]) for rows in book.pages.values())
        multi = [(g.family, [t for t in (g.guidance or "").split("; ") if t]) for g in book.glossary
                 if "; " in (g.guidance or "")]
        total_updates += len(updates)
        total_edits += sum(len(u) for u in updates)
        lines += [f"## {n} {w['tab']}", "",
                  f"- File: `{name}`: {len(updates)} updates, {sum(len(u) for u in updates)} edits, base revision {BASES[n]}, "
                  f"expected final revision {BASES[n] + len(updates)}",
                  f"- Pages changed: {len(book.pages)}",
                  f"- Gap pairs inserted: {gaps}",
                  f"- Glossary rows: {len(book.glossary) + 1} before, {len(rendered)} after",
                  f"- Groups in order ({len(groups)}): " + "; ".join(groups),
                  f"- Families under several guidance types ({len(multi)}): "
                  + ("; ".join(f"{f} ({', '.join(ts)})" for f, ts in multi) or "none"), ""]
    lines += [f"Total: {len(files)} files, {total_updates} updates, {total_edits} edits.", ""]
    return "\n".join(lines)


def build(live, root: Path = ROOT, out: Path = OUT) -> dict[str, list[list[dict]]]:
    files = migration_files(live, root)
    out.mkdir(parents=True, exist_ok=True)
    for old in [*out.glob("*.json"), out / "SUMMARY.md"]:
        old.unlink(missing_ok=True)
    for name, updates in files.items():
        (out / name).write_text(json.dumps(updates, ensure_ascii=False), encoding="utf-8")
    (out / "SUMMARY.md").write_text(summary_markdown(live, root, files), encoding="utf-8")
    return files


def main(argv: list[str], root: Path = ROOT, out: Path = OUT) -> int:
    if not argv or argv[0] != "build":
        print("usage: python3 -m famref.migrate_layout build [--out DIR]", file=sys.stderr)
        return 2
    args = argv[1:]
    if "--out" in args:
        k = args.index("--out")
        out = Path(args[k + 1])
    from famref.round5 import live_after_round5

    files = build(live_after_round5(root), root, out)
    for name, updates in files.items():
        print(f"{name}: {len(updates)} updates, {sum(len(u) for u in updates)} edits")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
