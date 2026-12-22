"""The owner's move of whole families between workbooks (data/v3_moves.tsv), as edit files.

    python3 -m famref.move_v3 phase1 --base 03=REV [--out DIR]
    python3 -m famref.move_v3 phase2 --base 02=REV --base 03=REV --live 02=FILE --live 03=FILE
                                     [--master FILE --base master=REV] [--out DIR]

Phase 1 adds each moved family's sheet to its new workbook, empty, and puts it in its place among the
sheets (03.phase1.base<REV>.json). The controller sends it, reads readSheets, and adds the new sheets'
linkFragments to data/fragments/fragments_NN.json. Phase 2 (after phase 1; FILE is an .xlsx download or
readCells JSON, see famref.livefile) writes, per workbook:

- the new workbook: each moved page in layout V3 into its empty sheet (sparse writes, formats, freeze, fit,
  and the Confidence dropdown on H of the heading and operator rows only), the new option columns on every
  existing page (the label and option-name rows, nothing else), and the Glossary diff;
- the old workbook: the Glossary diff, then deleteSheet for each moved sheet;
- the master list (with --master): A:B of each moved family's row in its Glossary tab.

Every workbook's updates are simulated on the live grids and must produce the V3 model's grids
(famref.v3model) for every page they touch, and leave every other page as it is. A second run on the
moved state produces no edits. Nothing here is sent.
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from openpyxl.utils import get_column_letter

from famref.edits import MAX_CELLS, MAX_EDITS, weight
from famref.families import ROOT
from famref.layout import V2, grid_v3, guidance_order, render_glossary, render_page_v3
from famref.links import _escape, family_linker, load_fragments, load_workbooks, page_link
from famref.migrate_v3 import (BOLD, BOLD_WIDE, FIRST_OPTION, GRAY, V2_WIDTH, _cut, _fit, _format_edits,
                               _format_page, _norm, _runs, _same, _write_sparse, api_ops, pack_groups, v3_cells,
                               workbook_options)
from famref.outputs_v2 import GLOSSARY, GLOSSARY_HEADING_SOURCE, _sheet_edits
from famref.sheetdiff import grid as rendered_grid
from famref.sheetsim import NEW_SHEET_COLUMNS, NEW_SHEET_ROWS, plain, simulate_book
from famref.specs import block_stores, load_spec_data, spec_rows
from famref.v3model import layout_books, moved_sheets, v3_books, v3_options

OUT = ROOT / "out" / "move1"
MAX_OPS = 60
DROPDOWN_OPTIONS = [{"label": l, "color": {"kind": "none"}} for l in ("High", "Medium", "Low")]
HEADING_LAST = get_column_letter(V2_WIDTH)
_MARKDOWN = re.compile(r"^\[(.*)\]\(.*\)$", re.S)


class MoveError(ValueError):
    pass


# ---- phase 1 ---------------------------------------------------------------------------------
def phase1(root: Path = ROOT) -> dict[str, list[dict]]:
    """Workbook number -> the edits of its one update: addSheet for each moved sheet, then moveSheets
    so that each sits right after the sheet before it in the V3 book's page order (the Glossary for
    the first position)."""
    wbs = {w["tab"]: n for n, w in load_workbooks(root).items()}
    books = v3_books(root)
    out: dict[str, list[dict]] = {}
    for tab in dict.fromkeys(m["to_tab"] for m in moved_sheets(root)):
        mine = {m["sheet"] for m in moved_sheets(root) if m["to_tab"] == tab}
        order = [GLOSSARY, *books[tab].pages]
        adds = [{"kind": "addSheet", "name": s} for s in order if s in mine]
        moves = [{"kind": "moveSheets", "sheets": [s], "afterSheet": order[order.index(s) - 1]}
                 for s in order if s in mine]
        out[wbs[tab]] = adds + moves
    return out


def phase1_files(bases: dict[str, int], root: Path = ROOT) -> dict[str, list[list[dict]]]:
    edits = phase1(root)
    missing = [n for n in edits if n not in bases]
    if missing:
        raise MoveError(f"phase 1 needs --base {missing[0]}=REV")
    files = {}
    for n, es in edits.items():
        groups = _cut(es, MAX_OPS)
        files[f"{n}.phase1.base{bases[n]}.json"] = pack_groups(groups, MAX_OPS)
    return files


# ---- helpers ---------------------------------------------------------------------------------
def longest_null_run(edits: list[dict]) -> int:
    """The longest run of nulls in one row of any writeCells."""
    best = 0
    for e in edits:
        if e["kind"] != "writeCells":
            continue
        for r in e["rows"]:
            run = 0
            for v in r:
                run = run + 1 if v is None else 0
                best = max(best, run)
    return best


def live_from_grids(grids: dict[str, list]) -> dict[str, dict]:
    """A live file (the livefile form) from simulated grids: rows without trailing blanks, A's bold and fill."""
    out = {}
    for name, g in grids.items():
        rows, formats = {}, {}
        for n, (fmt, cells) in enumerate(g, 1):
            cells = list(cells)
            while cells and cells[-1] is None:
                cells.pop()
            if cells:
                rows[str(n)] = cells
            formats[str(n)] = {"bold": bool(fmt["bold"]), "fill": bool(fmt["fill"])}
        out[name] = {"rows": rows, "dropdowns": [], "formats": formats}
    return out


def _record_grid(page: dict, expected: list | None = None) -> list:
    """The page as a sheetsim grid. Bold and fill come from the live formats when the file carries them;
    the dropdown and wrap flags (which a download does not show) are taken from the expected page."""
    from famref.sheetsim import live_grid

    rows = {int(k): v for k, v in page["rows"].items()}
    height = max(rows, default=0)
    formats = {}
    for n in range(1, height + 1):
        rec = dict(expected[n - 1][0]) if expected and n <= len(expected) else plain()
        have = (page.get("formats") or {}).get(str(n))
        if have is not None:
            rec["bold"], rec["fill"] = bool(have.get("bold")), bool(have.get("fill"))
        formats[str(n)] = rec
    return live_grid(page, formats)


def _blank_sheet() -> list:
    return [(plain(), (None,) * NEW_SHEET_COLUMNS) for _ in range(NEW_SHEET_ROWS)]


def _is_blank(page: dict) -> bool:
    return all(_norm(v) is None for row in page["rows"].values() for v in row)


def _cell_diffs(got: list, want: list) -> set[tuple[int, int]]:
    """(row, column) positions, 1-based row and 0-based column, where two grids' cells differ."""
    out = set()
    for n in range(1, max(len(got), len(want)) + 1):
        g = list(got[n - 1][1]) if n <= len(got) else []
        w = list(want[n - 1][1]) if n <= len(want) else []
        for c in range(max(len(g), len(w))):
            if not _same(g[c] if c < len(g) else None, w[c] if c < len(w) else None):
                out.add((n, c))
    return out


def _format_diffs(got: list, want: list) -> set[int]:
    """Rows whose bold, fill, dropdown or wrap flags differ; a row past the end of a grid is plain."""
    out = set()
    for n in range(1, max(len(got), len(want)) + 1):
        a = got[n - 1][0] if n <= len(got) else plain()
        b = want[n - 1][0] if n <= len(want) else plain()
        if any(bool(a[k]) != bool(b[k]) for k in ("bold", "fill", "dropdown", "wrap")):
            out.add(n)
    return out


# ---- the new pages ---------------------------------------------------------------------------
def new_page_edits(sheet: str, rendered: list) -> list[dict]:
    """Edits that write a V3 page into a blank sheet: sparse writes, freeze, formats, one makeDropdown per
    run of heading and operator rows (H only), and a fit of the option columns last."""
    last = get_column_letter(len(rendered[0].cells))
    kinds = [r.kind for r in rendered]
    edits = _write_sparse(sheet, 1, 1, [list(r.cells) for r in rendered])
    edits.append({"kind": "setSheetSettings", "sheet": sheet, "settings": {"lastFrozenRow": 3, "lastFrozenColumn": "A"}})
    headings = [n for n, k in enumerate(kinds, 1) if k == "heading"]
    edits += _format_edits(sheet, [f"A{a}:{HEADING_LAST}{b}" for a, b in _runs(headings)],
                           {"font": {"bold": True}, "fillColor": GRAY})
    # the migration's formats, minus its "no dropdown" resets: a blank sheet has no dropdown to take off
    page_format = [e for e in _format_page(sheet, rendered, last) if "cellControl" not in e.get("format", {})]
    edits += [e for e in page_format if e["kind"] != "fitColumns"]
    drop = [n for n, k in enumerate(kinds, 1) if k in ("heading", "data")]
    for a, b in _runs(drop):
        edits.append({"kind": "makeDropdown", "sheet": sheet, "range": f"H{a}" if a == b else f"H{a}:H{b}",
                      "options": [dict(o) for o in DROPDOWN_OPTIONS]})
    return edits + _fit(sheet, last)


# ---- the existing pages ----------------------------------------------------------------------
def existing_page_edits(sheet: str, rows: list, live_grid: list, rendered: list, sent_count: int) -> list[dict]:
    """The new option columns (index >= sent_count) of every block of a live page: the label row and the
    option-name row, bold, wrapped on the names, and a fit of those columns. Nothing else is touched. A
    block whose new cells are already there gets no write."""
    from famref.pageparse import parse_v3

    width = len(rendered[0].cells)
    first, last = 3 + sent_count, width
    if last <= first:
        return []
    c1, c2 = get_column_letter(first + 1), get_column_letter(last)
    parsed = parse_v3(sheet, live_grid, {p.designation for p in rows if p.heading})
    want = [(n, r) for n, r in enumerate(rendered, 1) if r.kind in ("spec-label", "spec-names")]
    store_rows = [r for r in rendered if r.kind == "store"]
    if any(v is not None for r in store_rows for v in r.cells[first:last]):
        raise MoveError(f"{sheet}: the new option columns have values in the store rows, which would need writes")
    labels = [r for _n, r in want if r.kind == "spec-label"]
    names = [r for _n, r in want if r.kind == "spec-names"]
    if not (len(parsed.blocks) == len(labels) == len(names)):
        raise MoveError(f"{sheet}: {len(parsed.blocks)} live blocks, {len(labels)} expected")
    writes, bold, wrap = [], [], []
    for b, lab, nam in zip(parsed.blocks, labels, names):
        if b.names != b.spec_label + 1:
            raise MoveError(f"{sheet}: block {b.designation!r}: the option-name row does not follow the label row")
        live_cells = [list(live_grid[r - 1][1]) for r in (b.spec_label, b.names)]
        target = [list(lab.cells[first:last]), list(nam.cells[first:last])]
        have = [(c + [None] * last)[first:last] for c in live_cells]
        if all(_same(x, y) for h, t in zip(have, target) for x, y in zip(h, t)):
            continue
        if any(_norm(v) is not None for h in have for v in h):
            raise MoveError(f"{sheet}: block {b.designation!r}: cells {c1}{b.spec_label}:{c2}{b.names} hold other text")
        writes.append({"kind": "writeCells", "sheet": sheet, "topLeft": f"{c1}{b.spec_label}", "rows": target})
        bold.append(f"{c1}{b.spec_label}:{c2}{b.names}")
        wrap.append(f"{c1}{b.names}:{c2}{b.names}")
    if not writes:
        return []
    return (writes + _format_edits(sheet, bold, {"font": {"bold": True}})
            + _format_edits(sheet, wrap, {"alignment": {"wrap": "wrap"}})
            + [{"kind": "fitColumns", "sheet": sheet, "columns": f"{c1}:{c2}"}])


# ---- the Glossaries --------------------------------------------------------------------------
def _same_rows(page: dict, rendered: list) -> bool:
    got = {int(k): v for k, v in page["rows"].items()}
    for n in range(1, max(len(rendered), max(got, default=0)) + 1):
        w = list(rendered[n - 1].cells) if n <= len(rendered) else []
        g = list(got.get(n, []))
        for c in range(max(len(w), len(g))):
            if not _same(_unescape(w[c]) if c < len(w) else None, _unescape(g[c]) if c < len(g) else None):
                return False
    return True


def _unescape(v):
    if isinstance(v, dict) and "markdown" in v:
        return {"markdown": v["markdown"].replace("\\", "")}
    return v


def glossary_edits(tab: str, w: dict, frag: dict, old, new, order: list[str], page: dict) -> tuple[list[dict], list]:
    """(edits, new rendering): the V2 Glossary diff from the live Glossary to the book `new`. A live
    Glossary that already shows `new` gets none; one that shows neither is an error."""
    old_r = render_glossary(old, V2, order, family_linker(w, frag, old))
    new_r = render_glossary(new, V2, order, family_linker(w, frag, new))
    if _same_rows(page, new_r):
        return [], new_r
    if not _same_rows(page, old_r):
        raise MoveError(f"{tab} / Glossary: the live Glossary is neither the old nor the new rendering")
    problems: list[str] = []
    edits = _sheet_edits(tab, GLOSSARY, lambda: (old_r, new_r), GLOSSARY_HEADING_SOURCE, problems)
    if problems:
        raise MoveError("; ".join(problems))
    return edits, new_r


# ---- the master list -------------------------------------------------------------------------
def _family_of_cell(v) -> str | None:
    if isinstance(v, dict) and "markdown" in v:
        m = _MARKDOWN.match(v["markdown"])
        v = m.group(1) if m else v["markdown"]
        return re.sub(r"\\(.)", r"\1", v)
    return v if isinstance(v, str) else None


def master_edits(page: dict, moves: list[dict], wbs: dict, fragments: dict[str, dict]) -> list[dict]:
    """writeCells A:B of each moved family's row of the master Glossary: a link to its new page and to the
    Glossary of its new workbook. A family must be found exactly once; a row already right gets no write."""
    by_tab = {w["tab"]: (n, w) for n, w in wbs.items()}
    rows = {int(k): v for k, v in page["rows"].items()}
    edits = []
    for m in moves:
        hits = [n for n, r in rows.items() if n > 1 and r and _family_of_cell(r[0]) == m["family"]]
        if len(hits) != 1:
            raise MoveError(f"master Glossary: {m['family']!r} is in {len(hits)} rows, not exactly one")
        n, w = by_tab[m["to_tab"]]
        frag = fragments[n].get(m["sheet"])
        if frag is None:
            raise MoveError(f"master: no linkFragment for {m['to_tab']}: {m['sheet']} (read it after phase 1)")
        want = [{"markdown": f"[{_escape(m['family'])}]({w['url']}{frag})"},
                {"markdown": f"[{_escape(w['tab'])}]({page_link(w)})"}]
        have = list(rows[hits[0]]) + [None, None]
        if all(_same(_unescape(a), _unescape(b)) for a, b in zip(want, have[:2])):
            continue
        edits.append({"kind": "writeCells", "sheet": GLOSSARY, "topLeft": f"A{hits[0]}", "rows": [want]})
    return edits


# ---- phase 2 ---------------------------------------------------------------------------------
@dataclass
class Phase2:
    files: dict[str, list[list[dict]]] = field(default_factory=dict)
    final: dict[str, dict] = field(default_factory=dict)      # workbook -> sheet -> simulated grid
    expected: dict[str, dict] = field(default_factory=dict)   # workbook -> page -> expected V3 grid
    notes: dict[str, dict] = field(default_factory=dict)      # workbook -> counts for the summary


def _pack(groups: list[list[dict]]) -> list[list[dict]]:
    return pack_groups([g for g in groups if g], MAX_OPS)


def phase2(live: dict[str, dict[str, dict]], bases: dict[str, int], root: Path = ROOT,
           fragments: dict[str, dict] | None = None, master: dict[str, dict] | None = None) -> Phase2:
    """The phase-2 files. `live` maps workbook number -> the loaded live file (famref.livefile);
    `fragments` overrides data/fragments (workbook number -> {sheet: linkFragment}); `master` is the
    loaded live master list."""
    wbs = load_workbooks(root)
    data = load_spec_data(root)
    moves = moved_sheets(root)
    old_books, new_books = layout_books(root), v3_books(root)
    frag = {n: dict((fragments or {}).get(n) or load_fragments(root, n)) for n in wbs}
    tab_n = {w["tab"]: n for n, w in wbs.items()}
    involved = list(dict.fromkeys(tab_n[t] for m in moves for t in (m["from_tab"], m["to_tab"])))
    for n in involved:
        if n not in live:
            raise MoveError(f"phase 2 needs --live {n}=FILE")
        if n not in bases:
            raise MoveError(f"phase 2 needs --base {n}=REV")
    from famref.round5 import live_after_round5  # guidance order comes from the master model rows
    from famref.outputs_v2 import live_after_layout

    master_rows = live_after_layout(root).live
    out = Phase2()
    for n in involved:
        w, tab = wbs[n], wbs[n]["tab"]
        link, page_set = page_link(w), live[n]
        book_old, book_new = old_books[tab], new_books[tab]
        options = v3_options(n, root)
        sent = workbook_options(book_old, data)
        if options[:len(sent)] != sent:
            raise MoveError(f"{tab}: the frozen options do not start with the options that were sent")
        arrive = [m["sheet"] for m in moves if m["to_tab"] == tab]
        leave = [m["sheet"] for m in moves if m["from_tab"] == tab]
        for m in moves:
            if m["to_tab"] == tab and frag[n].get(m["sheet"]) is None:
                raise MoveError(f"{tab}: no linkFragment for the new sheet {m['sheet']!r}: read it after phase 1 "
                                f"and add it to data/fragments/fragments_{n}.json")
        specs = lambda block, options=options: spec_rows(block_stores(block), options, data)
        expected: dict[str, list] = {}
        rendered: dict[str, list] = {}
        for sheet, rows in book_new.pages.items():
            rendered[sheet] = render_page_v3(rows, link, options, specs)
            expected[sheet] = grid_v3(rendered[sheet])
        sims: dict[str, list] = {}
        groups: list[list[dict]] = []
        touched: set[str] = set()
        allowed: dict[str, set] = {}
        for name, page in page_set.items():
            if name == GLOSSARY:
                sims[name] = _record_grid(page)
            elif name in expected:
                sims[name] = _record_grid(page, expected[name])
            elif name in leave:
                sims[name] = _record_grid(page)
            else:
                raise MoveError(f"{tab}: the live file has a sheet {name!r} that the V3 book does not")
        for sheet in book_new.pages:
            if sheet not in sims:
                raise MoveError(f"{tab}: the page {sheet!r} is not in the live file"
                                + (" (phase 1 not sent?)" if sheet in arrive else ""))
        if GLOSSARY not in sims:
            raise MoveError(f"{tab}: the live file has no Glossary")
        for sheet in book_new.pages:                      # new pages first, then the existing ones
            if sheet in arrive:
                if _is_blank(page_set[sheet]):
                    sims[sheet] = _blank_sheet()
                    groups += _cut(new_page_edits(sheet, rendered[sheet]), MAX_OPS)
                    touched.add(sheet)
                elif _cell_diffs(sims[sheet], expected[sheet]) or _format_diffs(sims[sheet], expected[sheet]):
                    raise MoveError(f"{tab}: the sheet {sheet!r} is not blank and is not the V3 page")
        for sheet, rows in book_new.pages.items():
            if sheet in arrive:
                continue
            es = existing_page_edits(sheet, rows, sims[sheet], rendered[sheet], len(sent))
            if es:
                groups += _cut(es, MAX_OPS)
                touched.add(sheet)
                first = 3 + len(sent)
                allowed[sheet] = {(r, c) for r in range(1, len(sims[sheet]) + len(rendered[sheet]) + 1)
                                  for c in range(first, len(rendered[sheet][0].cells))}
        order = guidance_order(master_rows, tab)
        g_edits, g_new = glossary_edits(tab, w, frag[n], book_old, book_new, order, page_set[GLOSSARY])
        if g_edits:
            groups += _cut(g_edits, MAX_OPS)
            touched.add(GLOSSARY)
        deletes = [{"kind": "deleteSheet", "sheet": s} for s in leave if s in page_set]
        if deletes:
            groups.append(deletes)
        if not any(groups):
            continue
        updates = _pack(groups)
        flat = [e for u in updates for e in u]
        final = simulate_book(sims, flat)
        _check(tab, n, final, sims, expected, book_new, touched, allowed, g_new, leave)
        name = f"{n}.base{bases[n]}.json"
        out.files[name] = updates
        out.final[n], out.expected[n] = final, expected
        out.notes[n] = {"new_pages": len([s for s in arrive if s in touched]),
                        "existing": len([s for s in touched if s not in arrive and s != GLOSSARY]),
                        "glossary": GLOSSARY in touched, "deleted": len(deletes)}
    if master is not None:
        if "master" not in bases:
            raise MoveError("--master needs --base master=REV")
        if GLOSSARY not in master:
            raise MoveError("the master file has no Glossary sheet")
        es = master_edits(master[GLOSSARY], moves, wbs, frag)
        if es:
            updates = _pack([es])
            sims = {GLOSSARY: _record_grid(master[GLOSSARY])}
            final = simulate_book(sims, [e for u in updates for e in u])
            _check_master(final[GLOSSARY], es)
            out.files[f"master.base{bases['master']}.json"] = updates
            out.final["master"] = final
    return out


def _check(tab, n, final, before, expected, book_new, touched, allowed, g_new, leave) -> None:
    """The simulated workbook must equal the V3 model on every page the edits touch, and leave the rest alone."""
    for s in leave:
        if s in final:
            raise MoveError(f"{tab}: the sheet {s!r} is still there after the edits")
    if set(final) != set(book_new.pages) | {GLOSSARY}:
        raise MoveError(f"{tab}: the sheets after the edits are {sorted(final)}")
    for sheet, got in final.items():
        if sheet == GLOSSARY:
            want = rendered_grid(g_new)
            bad = _cell_diffs(got, [(None, c) for _f, c in want])
            if bad:
                raise MoveError(f"{tab} / Glossary: the edits do not produce the new Glossary ({len(bad)} cells differ)")
            continue
        if sheet not in touched:
            if got != before[sheet]:
                raise MoveError(f"{tab} / {sheet}: an untouched page changed")
            continue
        want = expected[sheet]
        if sheet in allowed:      # an existing page: it may keep the differences it had, and gets no others
            was = _cell_diffs(before[sheet], want)
            now = _cell_diffs(got, want)
            if now - was:
                raise MoveError(f"{tab} / {sheet}: the edits leave cells that differ from the V3 page: {sorted(now - was)[:5]}")
            changed = _cell_diffs(got, before[sheet])
            if changed - allowed[sheet]:
                raise MoveError(f"{tab} / {sheet}: the edits change cells outside the new columns: {sorted(changed - allowed[sheet])[:5]}")
            if _format_diffs(got, want) - _format_diffs(before[sheet], want):
                raise MoveError(f"{tab} / {sheet}: the edits leave formats that differ from the V3 page")
        elif _cell_diffs(got, want) or _format_diffs(got, want):
            raise MoveError(f"{tab} / {sheet}: the edits do not produce the V3 page "
                            f"({len(_cell_diffs(got, want))} cells, {len(_format_diffs(got, want))} row formats differ)")


def _check_master(got: list, edits: list[dict]) -> None:
    for e in edits:
        n = int(e["topLeft"][1:])
        if not all(_same(a, b) for a, b in zip(e["rows"][0], got[n - 1][1][:2])):
            raise MoveError(f"master Glossary row {n}: the edit does not read back")


# ---- limits, summary, CLI --------------------------------------------------------------------
def update_stats(updates: list[list[dict]]) -> dict:
    return {"updates": len(updates), "edits": sum(len(u) for u in updates),
            "chars": len(json.dumps(updates, ensure_ascii=False)),
            "max_weight": max((sum(map(weight, u)) for u in updates), default=0),
            "max_ops": max((sum(map(api_ops, u)) for u in updates), default=0),
            "max_cells": max((sum(map(v3_cells, u)) for u in updates), default=0),
            "longest_null_run": max((longest_null_run(u) for u in updates), default=0)}


def summary_markdown(result: Phase2, bases: dict[str, int], root: Path = ROOT) -> str:
    wbs = load_workbooks(root)
    lines = ["# Move of whole families between workbooks (phase 2)", "",
             "Built with: `python3 -m famref.move_v3 phase2`", "",
             "Send order: the new workbook first (its pages are written from the model, not copied), then the old "
             "workbook, then the master list. Each file holds one workbook's updates in order; update k uses "
             "base + k - 1. The old workbook's `deleteSheet` edits come last in its file and delete whole sheets: "
             "the owner's yes comes first.", ""]
    for name, updates in result.files.items():
        s = update_stats(updates)
        n = name.split(".")[0]
        title = "master list" if n == "master" else f"{n} {wbs[n]['tab']}"
        note = result.notes.get(n, {})
        lines += [f"## {title}", "",
                  f"- File: `{name}`: {s['updates']} updates, {s['edits']} edits, {s['chars']} characters of JSON, "
                  f"base revision {bases[n]}, expected final revision {bases[n] + s['updates']}",
                  f"- Largest update: weight {s['max_weight']} of {MAX_EDITS}, {s['max_ops']} operations of {MAX_OPS}, "
                  f"{s['max_cells']} cells of {MAX_CELLS}; longest run of nulls in a write: {s['longest_null_run']}"]
        if note:
            lines.append(f"- New pages written: {note['new_pages']}; existing pages given the new option columns: "
                         f"{note['existing']}; Glossary edited: {'yes' if note['glossary'] else 'no'}; "
                         f"sheets deleted: {note['deleted']}")
        lines.append("")
    if not result.files:
        lines += ["No edits: every workbook already shows the moved state.", ""]
    return "\n".join(lines)


USAGE = ("usage: python3 -m famref.move_v3 phase1 --base 03=REV [--out DIR]\n"
         "       python3 -m famref.move_v3 phase2 --base 02=REV --base 03=REV --live 02=FILE --live 03=FILE "
         "[--master FILE --base master=REV] [--out DIR]")


def _write(out: Path, files: dict[str, list[list[dict]]], summary: str | None) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for name, updates in files.items():
        (out / name).write_text(json.dumps(updates, ensure_ascii=False), encoding="utf-8")
    if summary is not None:
        (out / "SUMMARY.md").write_text(summary, encoding="utf-8")


def main(argv: list[str], root: Path = ROOT, out: Path = OUT, fragments: dict | None = None) -> int:
    args = list(argv)
    try:
        if not args or args[0] not in ("phase1", "phase2"):
            raise ValueError("phase1 or phase2")
        phase = args.pop(0)
        bases: dict[str, int] = {}
        lives: dict[str, str] = {}
        master_path = None
        while args:
            a = args.pop(0)
            if a == "--out":
                out = Path(args.pop(0))
            elif a == "--base":
                k, _, rev = args.pop(0).partition("=")
                if not rev.isdigit() or (k not in load_workbooks(root) and k != "master"):
                    raise ValueError(f"bad --base {k}={rev}")
                bases[k] = int(rev)
            elif a == "--live" and phase == "phase2":
                k, _, path = args.pop(0).partition("=")
                if k not in load_workbooks(root) or not path:
                    raise ValueError(f"bad --live {k}={path}")
                lives[k] = path
            elif a == "--master" and phase == "phase2":
                master_path = args.pop(0)
            else:
                raise ValueError(f"unknown argument {a!r}")
        if phase == "phase1":
            files = phase1_files(bases, root)
            _write(out, files, None)
        else:
            from famref.livefile import load_live_file

            for n in bases:
                if n != "master" and n not in lives:
                    raise ValueError(f"--base {n}=REV needs --live {n}=FILE: a revision is only valid for the workbook read at it")
            result = phase2({n: load_live_file(p) for n, p in lives.items()}, bases, root, fragments,
                            load_live_file(master_path) if master_path else None)
            files = result.files
            _write(out, files, summary_markdown(result, bases, root))
    except (ValueError, IndexError, OSError, KeyError) as e:
        print(f"{e}\n{USAGE}", file=sys.stderr)
        return 2
    for name, updates in files.items():
        print(f"{name}: {len(updates)} updates, {sum(len(u) for u in updates)} edits")
    if not files:
        print("no edits")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
