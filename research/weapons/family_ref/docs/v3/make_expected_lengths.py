"""Writes docs/v3/expected-lengths.json: for each workbook, the last filled row of every page the
page of the V3 model (famref.v3model: the V3 books with the owner's moves, the frozen option columns),
except the pages out/v3-send/PLAN.json lists as left alone, from its V3 rendering.

    python3 docs/v3/make_expected_lengths.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from famref.links import load_workbooks, page_link  # noqa: E402
from famref.specs import load_spec_data  # noqa: E402
from famref.v3model import v3_books, v3_options  # noqa: E402
from famref.verify_v3 import expected_grid  # noqa: E402


def last_filled(grid) -> int:
    rows = [n for n, (_fmt, cells) in enumerate(grid, 1) if any(c not in (None, "") for c in cells)]
    return rows[-1] if rows else 0


def main() -> int:
    plan = json.loads((ROOT / "out/v3-send/PLAN.json").read_text())   # the plan of what is sent
    books, data = v3_books(ROOT), load_spec_data()
    out = {}
    for n, w in load_workbooks(ROOT).items():
        book = books[w["tab"]]
        options, link = v3_options(n, ROOT), page_link(w)
        pages = [s for s in book.pages if s not in plan[n]["left"]]
        out[n] = {s: last_filled(expected_grid(book, s, link, options, data)) for s in pages}
    tmp = ROOT / "docs/v3/expected-lengths.json.tmp"
    tmp.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    tmp.replace(ROOT / "docs/v3/expected-lengths.json")   # atomic: senders may be reading it
    print({n: len(v) for n, v in out.items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
