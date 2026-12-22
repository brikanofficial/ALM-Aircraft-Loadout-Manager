"""Checks a live workbook against the layout V3 the migration was meant to leave.

    python3 -m famref.verify_v3 NN FILE [--plan DIR] [--model v3|migration]

FILE is an .xlsx download of workbook NN or a JSON object {sheet name: readCells result} (see
famref.livefile). Every page the build converted or rewrote is compared, cell by cell and (when the
file carries formats) row by row for bold and fill, with its V3 rendering; pages the build left alone
are listed as skipped. The build's PLAN.json (in DIR, default out/v3) says which pages are which.

Two models say what the expected pages are. `v3` (the default) is famref.v3model: the V3 books with the
owner's moves and the frozen option columns; every page of the workbook's V3 book is checked except the
pages the PLAN lists as left alone. `migration` is the migration as it was sent: the round-5 books, the
options the build computed, and only the pages the PLAN lists as converted or rewritten.
Prints `<sheet>!<cell>: expected ..., found ...` for every mismatch and exits non-zero if there is one.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from openpyxl.utils import get_column_letter

from famref.families import ROOT
from famref.layout import grid_v3, render_page_v3
from famref.links import load_workbooks, page_link
from famref.livefile import load_live_file
from famref.migrate_v3 import OUT, PLAN_FILE, _decode, _norm, _same, workbook_options
from famref.specs import block_stores, load_spec_data, spec_rows


def expected_grid(book, sheet: str, link: str, options: list, data) -> list[tuple[dict, tuple]]:
    return grid_v3(render_page_v3(book.pages[sheet], link, options,
                                  lambda block: spec_rows(block_stores(block), options, data)))


def page_mismatches(sheet: str, want: list[tuple[dict, tuple]], live: dict) -> list[str]:
    """Mismatch lines of one page: cells, then each row's bold and fill when the live page has formats."""
    got = {int(k): v for k, v in live["rows"].items()}
    formats = live.get("formats")
    out = []
    for n in range(1, max(len(want), max(got, default=0)) + 1):
        w = list(want[n - 1][1]) if n <= len(want) else []
        g = list(got.get(n, []))
        for c in range(max(len(w), len(g))):
            e = _decode(w[c]) if c < len(w) else None
            f = g[c] if c < len(g) else None
            if not _same(e, f):
                out.append(f"{sheet}!{get_column_letter(c + 1)}{n}: expected {_norm(e)!r}, found {_norm(f)!r}")
        if formats is not None:
            fmt = want[n - 1][0] if n <= len(want) else {"bold": False, "fill": False}
            have = formats.get(str(n), {"bold": False, "fill": False})
            for key in ("bold", "fill"):
                if bool(have.get(key)) != fmt[key]:
                    out.append(f"{sheet}!A{n}: expected {key} {fmt[key]}, found {bool(have.get(key))}")
    return out


MODELS = ("v3", "migration")


def verify(n: str, pages: dict[str, dict], live_model, data, root: Path = ROOT, plan_dir: Path = OUT,
           model: str = "v3"):
    """-> (mismatch lines, skipped sheets, checked sheets). `live_model` (the round-5 state) is only
    used by the `migration` model."""
    if model not in MODELS:
        raise ValueError(f"unknown model {model!r}: use one of {MODELS}")
    plan = json.loads((plan_dir / PLAN_FILE).read_text(encoding="utf-8"))[n]
    w = load_workbooks(root)[n]
    link = page_link(w)
    lines: list[str] = []
    if model == "v3":
        from famref.v3model import v3_books, v3_options

        book = v3_books(root)[w["tab"]]
        options = v3_options(n, root)
        left = set(plan["left"])
        checked = [s for s in book.pages if s not in left]
        skipped = [s for s in plan["left"] if s in book.pages]
    else:
        book = live_model.books[w["tab"]]
        options = workbook_options(book, data)
        checked = [*plan["rewritten"], *plan["converted"]]
        skipped = list(plan["left"])
    for sheet in checked:
        if sheet not in pages:
            lines.append(f"{sheet}: the page is missing from the file")
            continue
        lines += page_mismatches(sheet, expected_grid(book, sheet, link, options, data), pages[sheet])
    return lines, skipped, checked


def main(argv: list[str], root: Path = ROOT, plan_dir: Path = OUT) -> int:
    args = list(argv)
    try:
        if "--plan" in args:
            i = args.index("--plan")
            plan_dir = Path(args[i + 1])
            del args[i:i + 2]
        model = "v3"
        if "--model" in args:
            i = args.index("--model")
            model = args[i + 1]
            del args[i:i + 2]
        n, path = args
        if n not in load_workbooks(root):
            raise ValueError(f"unknown workbook {n!r}")
        pages = load_live_file(path)
        live_model = None
        if model == "migration":
            from famref.round5 import live_after_round5

            live_model = live_after_round5(root)
        lines, skipped, checked = verify(n, pages, live_model, load_spec_data(root), root, plan_dir, model)
    except (ValueError, OSError, KeyError, IndexError) as e:
        print(f"{e}\nusage: python3 -m famref.verify_v3 NN FILE [--plan DIR] [--model v3|migration]", file=sys.stderr)
        return 2
    for line in lines:
        print(line)
    print(f"{n}: {len(checked)} pages checked, {len(skipped)} skipped"
          + (f" ({', '.join(skipped)})" if skipped else "") + f", {len(lines)} mismatches")
    return 1 if lines else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
