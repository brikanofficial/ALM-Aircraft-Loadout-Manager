"""Consistency checks for the built workbooks."""
from __future__ import annotations

from collections import Counter

from famref.families import book_of
from famref.pages import page_codes

MAX_SHEETS = 199


def check_books(rows, books) -> list[str]:
    """Problems found across all category books (empty = fine).

    Every master row that has a page (not fuel tanks, not placeholders) must be the from_row of
    exactly one page row; a book holds at most 199 pages; a page row that is a master row must
    carry that row's IOC, FOC and first test; a Glossary row's Operators are exactly its page's
    codes (pending designer rows and rows with no code left out), both ways.
    """
    problems = []
    master = {(r.tab, r.row): r for r in rows if not r.heading}
    seen = Counter(p.from_row for b in books.values() for rows_ in b.pages.values()
                   for p in rows_ if p.from_row)
    for key, r in sorted(master.items()):
        if book_of(r) is None:
            continue
        n = seen.get(key, 0)
        if n == 0:
            problems.append(f"{key[0]} row {key[1]}: no page row")
        elif n > 1:
            problems.append(f"{key[0]} row {key[1]}: on {n} page rows, expected once")
    for key in sorted(k for k in seen if k not in master):
        problems.append(f"page row points to unknown master row {key}")
    for key in sorted(k for k in seen if k in master and book_of(master[k]) is None):
        problems.append(f"{key[0]} row {key[1]}: has a page row but gets no page")
    for tab, book in books.items():
        if len(book.pages) > MAX_SHEETS:
            problems.append(f"{tab}: {len(book.pages)} pages exceed {MAX_SHEETS}")
        glossary = {g.sheet_name: g for g in book.glossary}
        for sheet, page_rows in book.pages.items():
            for p in page_rows:
                r = master.get(p.from_row) if p.from_row else None
                if r is None:
                    continue
                for label, mine, theirs in (("IOC", p.ioc, r.ioc), ("FOC", p.foc, r.foc),
                                            ("first test", p.first_test, r.first_test)):
                    if mine != theirs:
                        problems.append(f"{tab} / {sheet}: {p.designation} {label} {mine!r} differs "
                                        f"from master row {p.from_row[1]} ({theirs!r})")
            g = glossary.get(sheet)
            if g:
                shown = page_codes(page_rows)
                listed = set(filter(None, g.operators.split(", ")))
                if listed - shown:
                    problems.append(f"{tab} / {sheet}: Glossary operators {sorted(listed - shown)} not on the page")
                if shown - listed:
                    problems.append(f"{tab} / {sheet}: page operators {sorted(shown - listed)} not in its Glossary row")
        if set(book.pages) != set(glossary):
            problems.append(f"{tab}: page sheets differ from Glossary rows")
    return problems


def load_hidden_no_page(path) -> dict[str, str]:
    """Store -> why a counted hidden-sheet row has no page (data/hidden_no_page.tsv)."""
    from famref.families import read_tsv

    return {c[0].strip(): c[1].strip() for c in read_tsv(path) if len(c) >= 2}


def check_hidden_rows(evidence, books, no_page: dict[str, str]) -> list[str]:
    """Every counted hidden-sheet row (fuel tanks aside: they get no pages) must land on a
    page as an operator row with its own sources, unless no_page lists its store."""
    import re

    from famref.pages import HIDDEN_PREFIX

    landed = {(p.operator, p.sources) for b in books.values() for rows in b.pages.values()
              for p in rows if not p.heading}
    problems = []
    for e in evidence:
        src = e.sources or ""
        if e.kind not in ("designer", "moved") or not src.startswith(HIDDEN_PREFIX):
            continue
        where = re.match(r"hidden sheet, from (.+?) row (\d+)", src)
        if where and where.group(1) == "Fuel tanks":
            continue
        if (e.code, src) in landed or e.stores in no_page:
            continue
        problems.append(f"hidden row {e.stores} ({e.code}, from {where.group(1)} row {where.group(2)}) is on no page")
    return problems


def check_own_codes(evidence, rows, books, exempt=frozenset()) -> list[str]:
    """Every master row's own evidence (its country, from its own research) must be the operator
    code of that row's page row, when the row has a page (fuel tanks and placeholders have none).
    exempt: (tab, row) keys whose code left the page on purpose ("designer used: no")."""
    from famref.pages import _is_own

    master = {(r.tab, r.row): r for r in rows if not r.heading}
    on_page = {p.from_row: p.operator for b in books.values() for prs in b.pages.values() for p in prs
               if p.from_row}
    problems = []
    for e in evidence:
        if not _is_own(e) or e.from_row not in master or book_of(master[e.from_row]) is None or e.from_row in exempt:
            continue
        if on_page.get(e.from_row) != e.code:
            problems.append(f"{e.from_row[0]} row {e.from_row[1]}: its own evidence ({e.code}) is on no page row")
    return problems
