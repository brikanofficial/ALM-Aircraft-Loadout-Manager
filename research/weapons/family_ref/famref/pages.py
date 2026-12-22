"""Family pages: one sheet per family, one heading per designation, operator rows under it."""
from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field, replace

from famref.codes import COUNTRY_CODES, SOVIET_UNION_RUSSIA, code_for
from famref.families import real_country, page_name_source
from famref.model import MasterRow
from famref.operators import GROUP_SUFFIX, Evidence, row_confidence, designation_of

PAGE_COLUMNS = ["Designation", "Operator", "Operator country", "Local designation", "IOC", "FOC",
                "First test", "Confidence", "Store(s) in game", "Date basis", "Sources / notes"]
CONFIDENCE_LEVELS = ("High", "Medium", "Low")
PENDING = "designer dates: research pending"
HIDDEN_PREFIX = "hidden sheet, from"  # moved_evidence marks its sources this way
_NO_DESIGNER = ("Generic", "Unknown", "Unmapped")


@dataclass(frozen=True)
class PageRow:
    heading: bool
    designation: str
    operator: str = ""
    operator_country: str = ""
    local_designation: str = ""
    ioc: int | str | None = None
    foc: int | str | None = None
    first_test: int | str | None = None
    confidence: str = ""
    stores: str = ""
    date_basis: str = ""
    sources: str = ""
    from_row: tuple[str, int] | None = None  # the master row this row IS (one per master row)
    designer: bool = False  # the designer's own row: its master row, or the pending/filled row


@dataclass
class PageFamily:
    family: str
    designer: str
    rows: list[MasterRow] = field(default_factory=list)


def page_families(book) -> dict[str, PageFamily]:
    """Sheet name -> family, designer and master rows, from a CategoryBook built by build_books."""
    return {g.sheet_name: PageFamily(g.family, g.designer, book.groups[g.sheet_name])
            for g in book.glossary}


def _natural(text: str):
    return [int(p) if p.isdigit() else p.casefold() for p in re.split(r"(\d+)", text)]


def _code_countries() -> dict[str, str]:
    out: dict[str, str] = {}
    for name, code in COUNTRY_CODES.items():
        if code not in out or len(name) < len(out[code]):
            out[code] = name
    return out


CODE_COUNTRY = _code_countries()


def designer_codes(designer: str) -> set[str]:
    if designer == SOVIET_UNION_RUSSIA:
        return {"SUN", "RUS"}
    try:
        return {code_for(designer)}
    except KeyError:
        return set()


def _is_own(e: Evidence) -> bool:
    return (e.kind in ("designer", "moved") and e.from_row is not None
            and not (e.sources or "").startswith(HIDDEN_PREFIX))


def _text(*parts) -> str:
    return "\n".join(str(p) for p in parts if p)


def _own_row(r: MasterRow, heading: str, own: Evidence | None, local) -> PageRow:
    src = page_name_source(r)
    # No operator code when the row is not counted evidence (no IOC, or never fielded).
    return PageRow(
        False, heading, own.code if own else "", r.country or "", src if src in local else "",
        r.ioc, r.foc, r.first_test, own.confidence if own else row_confidence(r),
        r.store or "", r.date_basis or "", _text(r.date_sources, r.notes), (r.tab, r.row))


def _extra_row(e: Evidence, heading: str, store: str | None) -> PageRow:
    return PageRow(False, heading, e.code, CODE_COUNTRY.get(e.code, ""), e.local_name or "",
                   e.ioc, e.foc, e.first_test, e.confidence, e.stores or store or "",
                   e.date_basis or "", e.sources or "", None)


def _pending(designation: str, designer: str) -> PageRow | None:
    if designer in _NO_DESIGNER:
        return None
    try:
        code = code_for(designer)
    except KeyError:
        return None
    return PageRow(False, designation, code, designer, confidence="Low", sources=PENDING, designer=True)


def build_pages(book_families, evidence, local=None, by_design=None, moved_rows=None) -> dict[str, list[PageRow]]:
    """Sheet name -> page rows.

    Per designation a heading row, then the designer's rows (own master rows first, or a
    "research pending" row when the designer has none), then other operators A-Z by code.
    Each master row becomes exactly one row with from_row set; SIPRI, hidden-sheet and
    reviewed-note evidence become further rows with from_row None. Evidence with no
    designation goes under "<family> (variant not stated)", last.
    """
    local, by_design, moved_rows = local or {}, by_design or {}, moved_rows or set()
    by_family: dict[str, list[Evidence]] = defaultdict(list)
    for e in evidence:
        by_family[e.family].append(e)
    out = {}
    for sheet, fam in book_families.items():
        row_of = {(r.tab, r.row): r for r in fam.rows}
        # A row's own evidence for a row of another book (a family on two books) or of a row with
        # no page belongs elsewhere; verify.check_own_codes proves each one landed on its row.
        own_ev = {e.from_row: e for e in by_family[fam.family] if _is_own(e) and e.from_row in row_of}
        # heading -> [(is_designer_row, sort key, PageRow)]
        groups: dict[str, list] = defaultdict(list)
        designers: dict[str, str] = {}

        def designer_for(heading):
            return designers.setdefault(heading, by_design.get(heading, fam.designer))

        for r in fam.rows:
            heading = designation_of(r, local)
            d = designer_for(heading)
            row = _own_row(r, heading, own_ev.get((r.tab, r.row)), local)
            is_d = real_country(r.country) == d or (row.operator in designer_codes(d) and bool(row.operator))
            row = replace(row, designer=is_d)
            groups[heading].append((is_d, 0, row.operator or "~", r.row, row))
        for e in by_family[fam.family]:
            if _is_own(e):
                continue  # a master row's own evidence: it became that row above
            linked = row_of.get(e.from_row) if e.from_row else None
            if linked:
                heading = designation_of(linked, local)
            else:
                heading = e.designation or f"{fam.family} (variant not stated)"
            d = designer_for(heading)
            row = _extra_row(e, heading, linked.store if linked else None)
            order = {"moved": 1, "sipri": 2, "note": 3}.get(e.kind, 4)
            groups[heading].append((e.code in designer_codes(d), order, e.code, row.ioc if isinstance(row.ioc, int) else 0, row))
        rows_out: list[PageRow] = []
        not_stated = f"{fam.family} (variant not stated)"
        for heading in sorted(groups, key=lambda h: (h == not_stated, _natural(h))):
            members = groups[heading]
            d = designer_for(heading)
            designer_rows = sorted((m for m in members if m[0]), key=lambda m: (m[1], m[2], m[3]))
            others = sorted((m for m in members if not m[0]), key=lambda m: (m[2], m[1], m[3]))
            rows_out.append(PageRow(True, heading))
            # Nothing at all for the designer, or a moved master row whose designer has no master
            # row of its own (hidden-sheet or SIPRI rows are not that row's dates).
            moved_here = any((r.tab, r.row) in moved_rows and designation_of(r, local) == heading for r in fam.rows)
            own_designer = any(m[4].from_row for m in designer_rows)
            group = heading.endswith(GROUP_SUFFIX)  # SIPRI or hidden records naming no single variant
            if not group and (not designer_rows or (moved_here and not own_designer)):
                pend = _pending(heading, d)
                if pend:
                    rows_out.append(pend)
            rows_out += [m[4] for m in designer_rows + others]
        out[sheet] = rows_out
    return out


def page_codes(rows) -> set[str]:
    """Operator codes on a page: every row with a code, except unfilled pending designer rows."""
    return {p.operator for p in rows if not p.heading and p.operator and p.sources != PENDING}


def glossary_from_pages(books) -> None:
    """Set every Glossary row's Operators to the union of its page's codes (in place)."""
    import dataclasses

    from famref.codes import format_codes

    for book in books.values():
        book.glossary = [dataclasses.replace(g, operators=format_codes(page_codes(book.pages[g.sheet_name])))
                         for g in book.glossary]


def page_cells(p: PageRow) -> list:
    """The 11 cell values of a page row as they stand in the sheet (blank = None)."""
    if p.heading:
        return [p.designation] + [None] * (len(PAGE_COLUMNS) - 1)
    vals = [p.designation, p.operator, p.operator_country, p.local_designation, p.ioc, p.foc,
            p.first_test, p.confidence, p.stores, p.date_basis, p.sources]
    return [None if v in ("", None) else v for v in vals]


def count_pending(pages: dict[str, list[PageRow]]) -> int:
    return sum(p.sources == PENDING for rows in pages.values() for p in rows)


def note_evidence(data, rows, local, overrides) -> list[Evidence]:
    """The reviewed note pairs (<data>/note_kept.tsv) as kind "note" evidence; they count."""
    from famref.families import read_tsv, family_of

    by_key = {(r.tab, r.row): r for r in rows}
    out = []
    for tab, row, store, code, conf, source, reason in (line[:7] for line in read_tsv(data / "note_kept.tsv")):
        r = by_key[(tab, int(row))]
        out.append(Evidence(family=family_of(r, local, overrides), designation=designation_of(r, local),
                            code=code.strip(), kind="note", confidence=conf.strip(), stores=store,
                            date_basis=reason.strip(), sources=source.strip(), from_row=(tab, int(row))))
    return out


def build_all(root=None, out_dir=None, sipri_csv=None, moved_rows=None, as_sent=False, stage=None):
    """Glossary books with pages filled; returns (rows, books). Writes nothing.

    as_sent: build with the data files and rules the live sheets were built from (the model
    famref.replay replays); otherwise with the current rules and the current data, or the
    frozen data of a stage (data_dir)."""
    from famref import operators
    from famref.books import build_books
    from famref.families import ROOT, data_dir, load_designers, load_local, load_overrides
    import csv

    root = root or ROOT
    data = data_dir(root, as_sent, stage)
    rows, counted, _notes, _skipped = operators.collect(root, sipri_csv or operators.SIPRI_CSV, as_sent, stage)
    local = load_local(data / "local_designations.tsv")
    designers = load_designers(data / "designers.tsv")
    overrides = load_overrides(data / "family_overrides.tsv")
    by_design = load_designers(data / "designation_designers.tsv")
    with open(data / "operators_final.tsv", encoding="utf-8", newline="") as fh:
        final = [tuple(line) for line in csv.reader(fh, delimiter="\t")][1:]
    if moved_rows is None:  # the approved group B/C moves still in force
        from famref.edits import load_moves

        moved_rows = {(m["tab"], int(m["row"])) for m in load_moves(data / "bc_moves.tsv")}
    books = build_books(rows, final, local, designers, overrides)
    evidence = counted + note_evidence(data, rows, local, overrides)
    from famref.edits import load_designer_moves

    copies = {m["designer_copy"] for m in load_designer_moves(data / "designer_moves.tsv")}
    for book in books.values():
        book.pages = build_pages(page_families(book), evidence, local, by_design, moved_rows)
        if copies:  # round 2: the hidden sheet's designer copy is the designer's own row
            book.pages = {sheet: [replace(p, designer=True) if not p.heading and p.from_row is None
                                  and p.stores in copies else p for p in prs]
                          for sheet, prs in book.pages.items()}
    if not as_sent:  # fix wave: the Glossary lists every operator on the page
        glossary_from_pages(books)
    return rows, books


def pages_cli(out_dir=None):
    import csv
    import sys

    from famref.books import OUT_DIR, workbook_title
    from famref.families import ROOT
    from famref.verify import check_books
    from famref.xlsx_out import write_pages_xlsx

    out_dir = out_dir or OUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    rows, books = build_all()
    problems = check_books(rows, books)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        raise SystemExit(f"{len(problems)} problems; no files written")
    index = []
    for n, (tab, book) in enumerate(books.items(), 1):
        path = out_dir / f"{n:02d}-pages.xlsx"
        write_pages_xlsx(book, path)
        pages = sum(len(r) for r in book.pages.values())
        index.append((f"{n:02d}", tab, workbook_title(tab), len(book.glossary),
                      str(out_dir / f"{n:02d}-glossary.xlsx"), str(path)))
        print(f"{n:02d} {tab}: {len(book.glossary)} pages, {pages} rows, "
              f"{count_pending({tab: [p for r in book.pages.values() for p in r]})} research pending, "
              f"{path.stat().st_size} bytes")
    with open(ROOT / "out" / "books_index.tsv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["n", "tab", "workbook title", "family count", "path", "pages path"])
        w.writerows(index)


if __name__ == "__main__":
    pages_cli()
