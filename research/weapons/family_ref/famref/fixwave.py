"""The final fix wave: the corrected model, and the edits that turn the live sheets into it.

The live state is the replayed model (famref.replay, proven equal to what was sent). The
corrected model is built the same way with the current data and rules (build_all), with the
same accepted research results applied, plus the fix-wave changes. Every edit is a diff from
the live state to the corrected one.
"""
from __future__ import annotations

import dataclasses
import re
from collections import defaultdict
from pathlib import Path

from famref.codes import format_codes
from famref.families import FIXWAVE, ROOT, data_dir

STORE_SEP = " | "
PENDING_SOURCES = "designer dates: research pending"
CODE_KINDS = ("operators", "designer_dates")  # result kinds whose code joins master G


def research_codes(accepted) -> dict[str, set[str]]:
    """Store -> codes the accepted research results add to master G."""
    out: dict[str, set[str]] = defaultdict(set)
    for res in accepted:
        if res["kind"] in CODE_KINDS:
            for store in res["stores"].split(STORE_SEP):
                out[store].add(res["operator_code"])
    return out


def master_codes(root: Path = ROOT, accepted=(), as_sent: bool = False, stage: str | None = None) -> dict[str, str]:
    """Store -> the master Operators cell: counted evidence linked to the row, reviewed note
    codes, the codes research results added and (not as_sent) the designer codes of moves
    that took a designer master row's dates (designer_row_codes)."""
    from famref import operators

    rows, counted, _notes, _skipped = operators.collect(root, as_sent=as_sent, stage=stage)
    auto = [(r.tab, r.row, r.store or "", operators.row_codes(counted, r.tab, r.row)) for r in rows]
    final = operators.final_codes(auto, data_dir(root, as_sent, stage) / "note_kept.tsv")
    codes = {store: set(filter(None, c.split(", "))) for _t, _r, store, c in final}
    for store, extra in research_codes(accepted).items():
        codes[store] |= extra
    if not as_sent:
        for store, code in designer_row_codes(root, rows, counted, stage).items():
            codes[store].add(code)
    return {store: format_codes(c) for store, c in codes.items()}


def designer_row_codes(root: Path = ROOT, rows=None, counted=None, stage: str | None = None) -> dict[str, str]:
    """Moved rows that took a designer master row's dates (Task 8) -> that designer's code,
    when the designer row counts (its own forces received the weapon: an IOC year)."""
    from famref import operators
    from famref.edits import designer_row, load_moves
    from famref.families import load_local

    if rows is None or counted is None:
        rows, counted, _n, _s = operators.collect(root, stage=stage)
    data = data_dir(root, stage=stage)
    local = load_local(data / "local_designations.tsv")
    by_pos = {(r.tab, r.row): r for r in rows}
    out = {}
    for m in load_moves(data / "bc_moves.tsv"):
        row = by_pos[(m["tab"], int(m["row"]))]
        d = designer_row(m, row, rows, local)
        if d is None:
            continue
        codes = {e.code for e in counted if e.kind == "designer" and e.from_row == (d.tab, d.row)}
        if len(codes) == 1:
            out[m["store"]] = codes.pop()
    return out


# --- page diffs -----------------------------------------------------------------------------
CHUNK = 15  # rows per insertRows / deleteRows: weight 4 each (60), leaving room for its copy and write
HEADING_SOURCE = "A2:K2"  # row 2 of every page is a heading row (each page starts with one)
LAST_COL = "K"


def _col(i: int) -> str:
    return chr(ord("A") + i)


def _write_row(sheet, i, old_cells, new_cells) -> list[dict]:
    """One writeCells over the changed span of a row at page index i (sheet row i + 2)."""
    diff = [c for c in range(len(new_cells)) if old_cells[c] != new_cells[c]]
    if not diff:
        return []
    lo, hi = diff[0], diff[-1]
    return [{"kind": "writeCells", "sheet": sheet, "topLeft": f"{_col(lo)}{i + 2}",
             "rows": [new_cells[lo:hi + 1]]}]


def _delete(sheet, start, stop) -> list[dict]:
    """Delete page indexes start..stop-1, bottom chunk first."""
    out = []
    for a in reversed(range(start, stop, CHUNK)):
        b = min(a + CHUNK, stop)
        out.append({"kind": "deleteRows", "sheet": sheet, "rows": f"{a + 2}:{b + 1}"})
    return out


def _insert(sheet, old, p, rows) -> list[dict]:
    """Insert `rows` at page index p, below the data row at p - 1 (so the new rows take a data
    row's format and dropdown). Heading rows then get row 2's heading format (copyCells)."""
    from famref.pages import page_cells

    if p < 1 or old[p - 1].heading:
        raise ValueError(f"{sheet}: cannot insert at index {p}: the row above is not a data row")
    if not old[0].heading:
        raise ValueError(f"{sheet}: row 2 is not a heading row")
    anchor = p + 1  # sheet row of old[p - 1]
    chunks = [rows[i:i + CHUNK] for i in range(0, len(rows), CHUNK)]
    out = []
    for chunk in reversed(chunks):  # each chunk goes in right below the anchor, so the first ends on top
        out.append({"kind": "insertRows", "sheet": sheet, "besideRow": anchor, "side": "below",
                    "count": len(chunk)})
        for k, r in enumerate(chunk):
            if r.heading:
                out.append({"kind": "copyCells", "sheet": sheet, "range": HEADING_SOURCE,
                            "toSheet": sheet, "toTopLeft": f"A{anchor + 1 + k}"})
        out.append({"kind": "writeCells", "sheet": sheet, "topLeft": f"A{anchor + 1}",
                    "rows": [page_cells(r) for r in chunk]})
    return out


def page_diff_edits(sheet: str, old, new) -> list[dict]:
    """Edits that turn the page rows `old` (as live) into `new`, bottom-up.

    Rows that keep their kind (heading or data) in place are rewritten over their changed
    cells; other rows are deleted or inserted. A new run goes in below a data row, and its
    heading rows copy row 2's heading format.
    """
    import difflib

    from famref.pages import page_cells

    a = [(p.heading, tuple(page_cells(p))) for p in old]
    b = [(p.heading, tuple(page_cells(p))) for p in new]
    edits: list[dict] = []
    for tag, i1, i2, j1, j2 in reversed(difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()):
        if tag == "equal":
            continue
        k = 0
        while i1 + k < i2 and j1 + k < j2 and old[i1 + k].heading == new[j1 + k].heading:
            k += 1
        p = i1 + k
        if i2 > p:
            edits += _delete(sheet, p, i2)
        run = new[j1 + k:j2]
        if run and p >= 1 and old[p - 1].heading:
            # The run would sit right below a heading: write its first row over the (unchanged)
            # data row that follows, and insert the rest plus that row below it.
            if i2 >= len(old) or j2 >= len(new) or old[i2].heading or run[0].heading or b[j2] != a[i2]:
                raise ValueError(f"{sheet}: cannot place rows below the heading at index {p - 1}")
            edits += _insert(sheet, old[:p] + [run[0]], p + 1, run[1:] + [old[i2]])
            edits += _write_row(sheet, p, list(a[i2][1]), list(page_cells(run[0])))
        elif run:
            edits += _insert(sheet, old, p, run)
        for t in reversed(range(k)):
            edits += _write_row(sheet, i1 + t, list(a[i1 + t][1]), list(b[j1 + t][1]))
    return edits


def simulate(cells, kinds, edits, sheet):
    """Apply page edits to a grid (row 2 first) and its row formats (True = heading), the way
    the sheet does: inserted rows take the format of the row they are inserted beside."""
    import re

    from openpyxl.utils import column_index_from_string

    cells = [list(r) for r in cells]
    kinds = list(kinds)
    width = len(cells[0]) if cells else 11
    for e in edits:
        if e["sheet"] != sheet:
            raise ValueError(f"edit for sheet {e['sheet']!r}")
        if e["kind"] == "insertRows":
            idx = e["besideRow"] - 2
            if idx < 0:
                raise ValueError("insert beside the header row")
            pos = idx + 1 if e["side"] == "below" else idx
            inherit = kinds[idx]
            for _ in range(e["count"]):
                cells.insert(pos, [None] * width)
                kinds.insert(pos, inherit)
        elif e["kind"] == "deleteRows":
            lo, hi = (int(x) for x in e["rows"].split(":"))
            del cells[lo - 2:hi - 1]
            del kinds[lo - 2:hi - 1]
        elif e["kind"] == "writeCells":
            col, row = re.fullmatch(r"([A-Z]+)(\d+)", e["topLeft"]).groups()
            c0 = column_index_from_string(col) - 1
            for dy, vals in enumerate(e["rows"]):
                for dx, v in enumerate(vals):
                    cells[int(row) - 2 + dy][c0 + dx] = v
        elif e["kind"] == "copyCells":
            m = re.fullmatch(r"A(\d+):K(\d+)", e["range"])
            src = int(m.group(1))
            if src != int(m.group(2)) or e["toSheet"] != sheet:
                raise ValueError("only one-row copies on the same sheet")
            dst = int(e["toTopLeft"][1:])
            cells[dst - 2] = list(cells[src - 2])
            kinds[dst - 2] = kinds[src - 2]
        else:
            raise ValueError(f"cannot simulate {e['kind']}")
    return cells, kinds


# --- the corrected model ----------------------------------------------------------------------
@dataclasses.dataclass
class Model:
    rows: list          # rev-203 master rows (page positions)
    books: dict         # tab -> CategoryBook: corrected pages and Glossaries
    master: list        # the live master rows with corrected values (same rows and order as live)
    accepted: list      # research results applied (sent batches, then the fix-wave lines)


def corrected_model(root: Path = ROOT, rep=None, stage: str | None = None) -> Model:
    """Current rules and data (or a stage's frozen data, FIXWAVE: what the fix wave was built
    from), the same accepted research results, and the fix-wave changes."""
    from famref.load import load_master
    from famref.pages import build_all, glossary_from_pages
    from famref.replay import SENT_BATCHES, batch_results, replay
    from famref.families import load_designers
    from famref.replay import apply_master_writes
    from famref.research import apply_to_model, research_edits, split_results

    rep = rep or replay(root)
    rows, books = build_all(root, stage=stage)
    live212 = load_master(root / "input" / "master_rev212.xlsx")
    by_design = load_designers(data_dir(root, stage=stage) / "designation_designers.tsv")
    accepted: list[dict] = []
    for _batch, chunks in SENT_BATCHES:
        acc, _rejected = split_results(batch_results(root, chunks))
        apply_to_model(acc, books, rows, live212, by_design)
        accepted += acc
    # Fix 5: the held export cases fill their designer rows (dates, no designer code).
    extra, rejected = split_results(batch_results(root, FIXWAVE_RESULTS))
    if rejected:
        raise ValueError(f"fix-wave results rejected: {rejected}")
    extra_master, _pages, _gl = research_edits(extra, books, rows, rep.live, by_design)
    apply_to_model(extra, books, rows, live212, by_design)
    accepted += extra
    glossary_from_pages(books)
    codes = master_codes(root, accepted, stage=stage)
    master = [r if r.heading or not r.store else dataclasses.replace(r, operators=codes[r.store] or None)
              for r in apply_master_writes(rep.live, [e for e in extra_master if not e["topLeft"].startswith("G")])]
    master = restore_reversed_moves(master, rows, reversed_moves(root, stage))
    return Model(rows, books, master, accepted)


def reversed_moves(root: Path = ROOT, stage: str | None = None) -> list[dict]:
    from famref.edits import load_moves

    return [m for m in load_moves(data_dir(root, stage=stage) / "bc_moves.tsv", active_only=False)
            if (m.get("reversed") or "").strip()]


_MOVED_NOTE = re.compile(r"\s*Moved \d{4}-\d{2}-\d{2}: [^.]*'s research \(dates, sources\) is on the [^\n]*?"
                         r"ALM weapon reference: [^.]+\.(?: Designer dates: [^\n]*?\.)?$")


def restore_reversed_moves(master, rows203, moves) -> list:
    """Moves reversed after they were sent (fix 6, RB 75T): the row gets its old country and its
    own rev-203 dates, date sources and basis back, and the move note becomes "Moved back"."""
    by_store = {r.store: r for r in rows203 if not r.heading}
    out = list(master)
    for m in moves:
        i = next(i for i, r in enumerate(out) if r.store == m["store"])
        old = by_store[m["store"]]
        notes = out[i].notes or ""
        if not _MOVED_NOTE.search(notes):
            raise ValueError(f"{m['store']}: no move note to replace in {notes!r}")
        back = f"Moved back to {m['old_country']} {m['reversed'].strip()}"
        kept = _MOVED_NOTE.sub("", notes)
        out[i] = dataclasses.replace(
            out[i], country=m["old_country"], first_test=old.first_test, ioc=old.ioc, foc=old.foc,
            date_sources=old.date_sources, date_basis=old.date_basis,
            notes=f"{kept} {back}" if kept else back)
    return out


def master_wave_edits(rep, model) -> list[dict]:
    """Master cell writes, then a re-sort (by C, then by B, as Task 8 did) of the guidance block
    of each row whose country changed back."""
    from famref.edits import block_range

    edits = master_diff_edits(rep.live, model.master)
    before = {(r.tab, r.row): r.country for r in rep.live}
    blocks = sorted({(r.tab, block_range(rep.live, r.tab, r.row)) for r in model.master
                     if not r.heading and r.country != before[(r.tab, r.row)]})
    for tab, (lo, hi) in blocks:
        for col in ("C", "B"):
            edits.append({"kind": "sortRows", "sheet": tab, "rows": f"{lo}:{hi}", "byColumn": col,
                          "direction": "ascending"})
    return edits


FIXWAVE_RESULTS = ("fixwave_export",)  # research/results/<name>.tsv applied by the fix wave


def early_operator_rows(books) -> list[dict]:
    """Designer rows (master-backed or filled) with an operator row of the same heading whose
    sourced IOC is earlier: for the controller to decide; nothing is changed."""
    out = []
    for tab, book in books.items():
        for g in book.glossary:
            rows = book.pages[g.sheet_name]
            heading = None
            block: list = []
            for p in rows + [None]:
                if p is None or p.heading:
                    for d in (q for q in block if q.designer and isinstance(q.ioc, int)):
                        for o in block:
                            if (not o.designer and isinstance(o.ioc, int) and o.ioc < d.ioc
                                    and o.sources and o.sources != PENDING_SOURCES):
                                out.append({"category": tab, "sheet": g.sheet_name, "designation": heading,
                                            "designer": d.operator or d.operator_country, "designer_ioc": d.ioc,
                                            "operator": o.operator or o.operator_country, "operator_ioc": o.ioc,
                                            "operator_source": o.sources.split("\n")[0][:120]})
                    if p is not None:
                        heading, block = p.designation, []
                else:
                    block.append(p)
    return out


# --- master and Glossary diffs ---------------------------------------------------------------
MASTER_FIELDS = ("country", "operators", "first_test", "ioc", "foc", "date_sources", "date_basis", "notes")


def master_diff_edits(before, after) -> list[dict]:
    """writeCells for every changed cell of the live master, one edit per run of adjacent columns."""
    from openpyxl.utils import column_index_from_string

    from famref.replay import column_fields

    old = {(r.tab, r.row): r for r in before}
    out = []
    for r in after:
        o = old[(r.tab, r.row)]
        if (o.store or None) != (r.store or None):
            raise ValueError(f"{r.tab} row {r.row}: store {o.store!r} became {r.store!r}")
        letters = {v: k for k, v in column_fields(r.tab).items()}
        changed = sorted((column_index_from_string(letters[f]), getattr(r, f))
                         for f in MASTER_FIELDS if getattr(o, f) != getattr(r, f))
        run: list = []
        for col, value in changed + [(None, None)]:
            if run and (col is None or col != run[-1][0] + 1):
                out.append({"kind": "writeCells", "sheet": r.tab, "topLeft": f"{_col(run[0][0] - 1)}{r.row}",
                            "rows": [[v for _c, v in run]]})
                run = []
            if col is not None:
                run.append((col, value))
    return out


def _column_runs(sheet, col, changes) -> list[dict]:
    """writeCells per run of consecutive changed rows in one column; changes = {row: value}."""
    out, run = [], []
    for n in sorted(changes) + [None]:
        if run and (n is None or n != run[-1] + 1):
            out.append({"kind": "writeCells", "sheet": sheet, "topLeft": f"{col}{run[0]}",
                        "rows": [[changes[m]] for m in run]})
            run = []
        if n is not None:
            run.append(n)
    return out


def glossary_edits(old_book, new_book) -> list[dict]:
    """Workbook Glossary: column E (Operators) where it changed; other columns must not change."""
    if [g.family for g in old_book.glossary] != [g.family for g in new_book.glossary]:
        raise ValueError(f"{new_book.tab}: Glossary families changed")
    for o, n in zip(old_book.glossary, new_book.glossary):
        if (o.sheet_name, o.designer, o.guidance, o.designations) != (n.sheet_name, n.designer, n.guidance, n.designations):
            raise ValueError(f"{new_book.tab} / {n.family}: a Glossary column other than Operators changed")
    changes = {i + 2: n.operators or None for i, (o, n) in enumerate(zip(old_book.glossary, new_book.glossary))
               if o.operators != n.operators}
    return _column_runs("Glossary", "E", changes)


def master_glossary_edits(old_books, new_books) -> list[dict]:
    """Master Glossary: column D (Operators) in master_rows order."""
    from famref.xlsx_out import master_rows

    old = master_rows(old_books)
    new = master_rows(new_books)
    if [(f, t) for f, t, _ in old] != [(f, t) for f, t, _ in new]:
        raise ValueError("master Glossary rows changed")
    changes = {i + 2: n.operators or None for i, ((_f, _t, o), (_f2, _t2, n)) in enumerate(zip(old, new))
               if o.operators != n.operators}
    return _column_runs("Glossary", "D", changes)


def workbook_edits(old_book, new_book) -> list[dict]:
    """Page edits for every changed sheet (Glossary order), then the Glossary column E writes."""
    if set(old_book.pages) != set(new_book.pages):
        raise ValueError(f"{new_book.tab}: the set of pages changed")
    out = []
    for g in new_book.glossary:
        out += page_diff_edits(g.sheet_name, old_book.pages[g.sheet_name], new_book.pages[g.sheet_name])
    return out + glossary_edits(old_book, new_book)


# --- outputs and CLI --------------------------------------------------------------------------
OUT = ROOT / "out" / "fixwave"


@dataclasses.dataclass
class WaveOutputs:
    files: dict          # file name -> list of updates (each a list of edits)
    master: list         # master edits (writes, then sorts)
    workbooks: dict      # tab -> edits (pages bottom-up per sheet, then Glossary column E)
    glossary_master: list
    problems: list       # model checks and replays that failed (empty = fine)
    queue2: list         # research/queue_round2.tsv lines
    early: list          # designer rows with an earlier operator row (report only)


def _simulation_problems(rep, model, workbooks) -> list[str]:
    from famref.pages import page_cells

    out = []
    for tab, book in model.books.items():
        for g in book.glossary:
            old, new = rep.books[tab].pages[g.sheet_name], book.pages[g.sheet_name]
            edits = [e for e in workbooks.get(tab, []) if e["sheet"] == g.sheet_name]
            got = simulate([page_cells(p) for p in old], [p.heading for p in old], edits, g.sheet_name)
            if got != ([page_cells(p) for p in new], [p.heading for p in new]):
                out.append(f"{tab} / {g.sheet_name}: the edits do not turn the live page into the corrected one")
    return out


def wave_outputs(rep, model, root: Path = ROOT, stage: str | None = None) -> WaveOutputs:
    from famref import operators
    from famref.edits import pack_updates
    from famref.research import round2_queue, workbook_numbers
    from famref.verify import check_books, check_hidden_rows, load_hidden_no_page

    master = master_wave_edits(rep, model)
    workbooks = {}
    for tab in model.books:
        edits = workbook_edits(rep.books[tab], model.books[tab])
        if edits:
            workbooks[tab] = edits
    gl_master = master_glossary_edits(rep.books, model.books)
    _rows, counted, _n, _s = operators.collect(root, stage=stage)
    problems = (check_books(model.rows, model.books)
                + check_hidden_rows(counted, model.books,
                                    load_hidden_no_page(data_dir(root, stage=stage) / "hidden_no_page.tsv"))
                + _simulation_problems(rep, model, workbooks))
    nums = workbook_numbers(model.books)
    files = {"master.json": pack_updates([e for e in master if e["kind"] != "sortRows"])
                            + pack_updates([e for e in master if e["kind"] == "sortRows"]),
             "glossary_master.json": pack_updates(gl_master)}
    files = {k: [u for u in v if u] for k, v in files.items()}
    for tab, edits in workbooks.items():
        files[f"{nums[tab]}.json"] = pack_updates(edits)
    return WaveOutputs(files, master, workbooks, gl_master, problems,
                       round2_queue(model.books, root / "research" / "queue.tsv"),
                       early_operator_rows(model.books))


def main(root: Path = ROOT, out: Path = OUT, stage: str | None = FIXWAVE) -> int:
    """Rebuild out/fixwave from the data the fix wave was built from (stage FIXWAVE: data/as_fixwave)."""
    import json
    import sys

    from famref.replay import replay
    from famref.research import write_round2

    rep = replay(root)
    model = corrected_model(root, rep, stage)
    wave = wave_outputs(rep, model, root, stage)
    if wave.problems:
        print("\n".join(wave.problems), file=sys.stderr)
        raise SystemExit(f"{len(wave.problems)} problems; nothing written")
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.json"):
        old.unlink()
    for name, updates in wave.files.items():
        (out / name).write_text(json.dumps(updates, ensure_ascii=False), encoding="utf-8")
    write_round2(wave.queue2, root / "research" / "queue_round2.tsv")
    from famref.fixwave_summary import summary_markdown

    (out / "SUMMARY.md").write_text(summary_markdown(rep, model, wave, root, stage), encoding="utf-8")
    for name, updates in wave.files.items():
        print(f"{name}: {len(updates)} updates, {sum(len(u) for u in updates)} edits")
    print(f"research/queue_round2.tsv: {len(wave.queue2)} pending designer rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
