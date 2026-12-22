"""Research pass: the queue of open questions, and the edits that research results turn into.

Master rows are addressed by Store in the live (rev 212) master; page rows by position in the
rev-203 model, which is what the live family pages still hold. Apply each workbook's results in
one run: the page positions are only valid while its pages are unchanged.
"""
from __future__ import annotations

import copy
import csv
import dataclasses
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

import openpyxl

from famref.codes import SOVIET_UNION_RUSSIA, code_for, format_codes
from famref.edits import PODS, LIVE_PLAIN, LIVE_PODS, load_moves, pack_updates, weight, cells
from famref.families import ROOT, book_of, load_designers, page_name_source
from famref.load import load_master
from famref.pages import CODE_COUNTRY, CONFIDENCE_LEVELS, PENDING, PageRow, designer_codes
from famref.verify import check_books
from famref.xlsx_out import master_rows

PENDING_NOTE = " Designer dates: research pending."
KINDS = ("designer_dates", "operators", "designer_export")
# designer_export (fix wave): the designer row takes the weapon's first delivery to anyone, an
# export the designer's own forces never received, so the designer gets no Operators code.
DESIGNER_KINDS = ("designer_dates", "designer_export")
QUEUE_COLUMNS = ["kind", "category", "family", "designation", "country", "stores", "workbook"]
RESULT_COLUMNS = ["kind", "family", "designation", "stores", "operator_code", "operator_country",
                  "local_designation", "ioc", "foc", "first_test", "confidence", "date_basis", "sources"]
STORE_SEP = " | "  # joins the stores of several master rows in one queue or result line
LIVE_MASTER = ROOT / "input" / "master_rev212.xlsx"
FUEL_TANKS = "Fuel tanks"
LIVE_NON_DATA_TABS = {"README", "Glossary", "Licenses"}


# --- results ----------------------------------------------------------------------------
def load_results(paths) -> list[dict]:
    out = []
    for path in paths:
        with open(path, encoding="utf-8", newline="") as f:
            for rec in csv.DictReader(f, delimiter="\t"):
                out.append({k: (v or "").strip() for k, v in rec.items() if k})
    return out


def _year(text: str):
    return int(text) if re.fullmatch(r"\d{4}", text) else (text or None)


def split_results(results: list[dict]) -> tuple[list[dict], list[tuple[dict, str]]]:
    """(accepted, rejected with the reason). A line needs a source; designer dates need IOC and FOC."""
    accepted, rejected = [], []
    for res in results:
        res = dict(res)
        reason = None
        if res.get("kind") not in KINDS:
            reason = f"unknown kind {res.get('kind')!r}"
        elif not (res.get("sources") or "").strip():
            reason = "no source"
        elif not re.fullmatch(r"[A-Z]{3}", res.get("operator_code") or ""):
            reason = "operator_code is not a three-letter code"
        elif (res.get("confidence") or "").title() not in CONFIDENCE_LEVELS:
            reason = f"confidence {res.get('confidence')!r} is not High, Medium or Low"
        elif res["kind"] in DESIGNER_KINDS and not (res.get("ioc") and res.get("foc")):
            reason = "designer dates need both IOC and FOC"
        elif not res.get("stores"):
            reason = "no stores"
        if reason:
            rejected.append((res, reason))
            continue
        res["confidence"] = res["confidence"].title()
        res["sources"] = res["sources"].strip()
        accepted.append(res)
    return accepted, rejected


def short_sources(sources: str) -> str:
    """Short form for the master note: host names of URLs, other sources cut to 40 characters."""
    parts = []
    for piece in re.split(r"\s*;\s*|\n", sources):
        piece = piece.strip()
        if not piece:
            continue
        host = urlparse(piece).netloc if re.match(r"https?://", piece) else ""
        short = re.sub(r"^www\.", "", host) if host else piece[:40].rstrip()
        if short not in parts:
            parts.append(short)
    return "; ".join(parts)


# --- locating rows ----------------------------------------------------------------------
@dataclasses.dataclass
class _Loc:
    wb_tab: str      # workbook (category book) holding the page
    sheet: str
    family: str
    index: int       # index of the row's page row in book.pages[sheet]
    heading: int     # index of its heading row


class _Index:
    def __init__(self, rows, live, books):
        self.books = books
        self.old = {r.store: r for r in rows if not r.heading and r.store}
        self.live = {r.store: r for r in live if not r.heading and r.store}
        self.loc: dict[tuple[str, int], _Loc] = {}
        for tab, book in books.items():
            family = {g.sheet_name: g.family for g in book.glossary}
            for sheet, prows in book.pages.items():
                head = -1
                for i, p in enumerate(prows):
                    if p.heading:
                        head = i
                    elif p.from_row:
                        self.loc[p.from_row] = _Loc(tab, sheet, family[sheet], i, head)

    def of_store(self, store: str):
        """(live master row, page location or None) for a Store cell."""
        if store not in self.live:
            raise ValueError(f"store {store!r} is not in the live master")
        old = self.old.get(store)
        if old is None:
            raise ValueError(f"store {store!r} is not in the rev-203 master")
        return self.live[store], self.loc.get((old.tab, old.row))


def _block(prows, heading: int) -> range:
    end = heading + 1
    while end < len(prows) and not prows[end].heading:
        end += 1
    return range(heading + 1, end)


def workbook_numbers(books) -> dict[str, str]:
    return {tab: f"{n:02d}" for n, tab in enumerate(books, 1)}


# --- queue ------------------------------------------------------------------------------
def build_queue(rows, live, books, moves=None) -> list[dict]:
    """Open questions: designer dates for moved rows still pending, operators for blank G cells."""
    moves = moves if moves is not None else load_moves(ROOT / "data" / "bc_moves.tsv")
    idx = _Index(rows, live, books)
    nums = workbook_numbers(books)
    queue = []
    groups: dict[tuple, dict] = {}
    for m in moves:
        lrow, loc = idx.of_store(m["store"])
        if not (lrow.notes or "").endswith(PENDING_NOTE):
            continue
        if loc is None:
            raise ValueError(f"moved row {m['store']!r} has no page row")
        key = (lrow.tab, m["base_designation"], m["new_country"])
        g = groups.setdefault(key, {"kind": "designer_dates", "category": lrow.tab, "family": loc.family,
                                    "designation": m["base_designation"], "country": m["new_country"],
                                    "stores": [], "workbook": nums[loc.wb_tab]})
        g["stores"].append(m["store"])
    queue += [{**g, "stores": STORE_SEP.join(g["stores"])} for g in groups.values()]
    for r in live:
        if r.heading or r.operators:
            continue
        _, loc = idx.of_store(r.store)
        if loc is None:
            if r.tab == FUEL_TANKS:  # master-only line: tanks have no page
                queue.append({"kind": "operators", "category": r.tab, "family": "",
                              "designation": page_name_source(r), "country": r.country or "",
                              "stores": r.store, "workbook": ""})
            elif book_of(r) is not None:
                raise ValueError(f"{r.tab} row {r.row}: no page row")
            continue
        queue.append({"kind": "operators", "category": r.tab, "family": loc.family,
                      "designation": page_name_source(r), "country": r.country or "",
                      "stores": r.store, "workbook": nums[loc.wb_tab]})
    queue.sort(key=lambda q: (q["workbook"], q["kind"], q["family"].casefold(), q["designation"].casefold()))
    return queue


def queue_counts(queue) -> dict[tuple[str, str], int]:
    out: dict[tuple[str, str], int] = defaultdict(int)
    for q in queue:
        out[(q["category"], q["kind"])] += 1
    return dict(sorted(out.items()))


def write_queue(queue, path) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(QUEUE_COLUMNS)
        w.writerows([q[c] for c in QUEUE_COLUMNS] for q in queue)


ROUND2_COLUMNS = ["kind", "category", "family", "designation", "country", "stores", "workbook", "sheet",
                  "page_row", "round1", "basis"]


def round2_queue(books, round1_path) -> list[dict]:
    """Every designer row still "research pending" on the pages, one line per heading.

    stores: the master rows under that heading; round1: whether research/queue.tsv already
    asked for them; basis: what the heading rests on (a master row not the designer's, a hidden-sheet row, or
    SIPRI deliveries only)."""
    from famref.pages import HIDDEN_PREFIX

    with open(round1_path, encoding="utf-8", newline="") as f:
        asked = {s for q in csv.DictReader(f, delimiter="\t") if q["kind"] == "designer_dates"
                 for s in q["stores"].split(STORE_SEP)}
    nums = workbook_numbers(books)
    out = []
    for tab, book in books.items():
        family = {g.sheet_name: g.family for g in book.glossary}
        for g in book.glossary:
            prows = book.pages[g.sheet_name]
            for i, p in enumerate(prows):
                if p.sources != PENDING:
                    continue
                head = max(j for j in range(i) if prows[j].heading)
                block = [prows[j] for j in _block(prows, head)]
                stores = [q.stores for q in block if q.from_row]
                if stores:
                    basis = "master row, not the designer's"
                elif any(q.sources.startswith(HIDDEN_PREFIX) for q in block):
                    basis = "hidden-sheet row"
                else:
                    basis = "SIPRI deliveries only"
                out.append({"kind": "designer_dates", "category": tab, "family": family[g.sheet_name],
                            "designation": p.designation, "country": p.operator_country,
                            "stores": STORE_SEP.join(stores), "workbook": nums[tab], "sheet": g.sheet_name,
                            "page_row": str(i + 2),
                            "round1": "yes" if any(s in asked for s in stores) else "no",
                            "basis": basis})
    return out


def write_round2(queue, path) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(ROUND2_COLUMNS)
        w.writerows([q[c] for c in ROUND2_COLUMNS] for q in queue)


# --- plan -------------------------------------------------------------------------------
@dataclasses.dataclass
class Plan:
    master: dict          # (tab, row) -> {field: value}
    fills: dict           # (wb_tab, sheet, index) -> PageRow fields
    inserts: dict         # (wb_tab, sheet, position) -> [PageRow]  (insert before that index)
    glossary: dict        # (wb_tab, family) -> new Operators text


def _codes(text) -> set[str]:
    return {c for c in (text or "").split(", ") if c}


def _designer_fill(store, res, designer, as_sent) -> dict:
    """Operator and Operator country of a filled pending designer row (not as_sent).

    The result's code must be the designer's; a Soviet Union / Russia designer is SUN before
    1992 and RUS from 1992 by the IOC year. An export (designer_export) leaves the code out."""
    if as_sent:
        return {}
    code = res["operator_code"]
    if code not in designer_codes(designer):
        raise ValueError(f"{store!r}: result code {code} is not the designer's ({designer})")
    if designer == SOVIET_UNION_RUSSIA:
        year = _year(res["ioc"])
        expect = code_for(designer, year if isinstance(year, int) else None)
        if code != expect:
            raise ValueError(f"{store!r}: result code {code}, but IOC {res['ioc']} gives {expect}")
    return {"operator": "" if res["kind"] == "designer_export" else code,
            "operator_country": CODE_COUNTRY[code]}


def plan_research(results, books, rows, live, by_design=None, as_sent=False) -> Plan:
    by_design = by_design if by_design is not None else load_designers(ROOT / "data" / "designation_designers.tsv")
    accepted, _ = split_results(results)
    idx = _Index(rows, live, books)
    plan = Plan({}, {}, defaultdict(list), {})
    new_codes: dict[tuple[str, str], set[str]] = defaultdict(set)
    op_codes: dict[tuple[str, int], set[str]] = {}
    for res in accepted:
        for store in res["stores"].split(STORE_SEP):
            lrow, loc = idx.of_store(store)
            if loc is None:
                if lrow.tab != FUEL_TANKS or res["kind"] != "operators":
                    raise ValueError(f"{store!r}: the row has no page")
                have = op_codes.setdefault((lrow.tab, lrow.row), _codes(lrow.operators))
                have.add(res["operator_code"])  # master only, never dates
                plan.master.setdefault((lrow.tab, lrow.row), {})["operators"] = format_codes(have)
                continue
            if loc.family != res["family"]:
                raise ValueError(f"{store!r}: result says family {res['family']!r}, the page is {loc.family!r}")
            prows = books[loc.wb_tab].pages[loc.sheet]
            if res["kind"] in DESIGNER_KINDS:
                notes = lrow.notes or ""
                if not notes.endswith(PENDING_NOTE):
                    raise ValueError(f"{store!r}: notes do not end with the pending sentence")
                plan.master.setdefault((lrow.tab, lrow.row), {}).update({
                    "first_test": _year(res["first_test"]), "ioc": _year(res["ioc"]), "foc": _year(res["foc"]),
                    "date_sources": res["sources"], "date_basis": res["date_basis"] or None,
                    "notes": notes[:-len(PENDING_NOTE)] + f" Designer dates: {short_sources(res['sources'])}.",
                })
                pend = next((i for i in _block(prows, loc.heading) if prows[i].sources == PENDING), None)
                if pend is None:
                    raise ValueError(f"{store!r}: no pending designer row under {prows[loc.heading].designation!r}")
                if res["kind"] == "designer_dates":
                    # The designer used the designation: its code joins G and the Glossary Operators.
                    have = op_codes.setdefault((lrow.tab, lrow.row), _codes(lrow.operators))
                    have.add(res["operator_code"])
                    new_codes[(loc.wb_tab, loc.family)].add(res["operator_code"])
                    plan.master[(lrow.tab, lrow.row)]["operators"] = format_codes(have)
                g = next(g for g in books[loc.wb_tab].glossary if g.sheet_name == loc.sheet)
                designer = by_design.get(prows[loc.heading].designation, g.designer)
                plan.fills[(loc.wb_tab, loc.sheet, pend)] = {
                    **_designer_fill(store, res, designer, as_sent),
                    "ioc": _year(res["ioc"]), "foc": _year(res["foc"]), "first_test": _year(res["first_test"]),
                    "confidence": res["confidence"], "date_basis": res["date_basis"], "sources": res["sources"]}
                continue
            code = res["operator_code"]
            have = op_codes.setdefault((lrow.tab, lrow.row), _codes(lrow.operators))
            have.add(code)
            new_codes[(loc.wb_tab, loc.family)].add(code)
            plan.master.setdefault((lrow.tab, lrow.row), {})["operators"] = format_codes(have)
            block = _block(prows, loc.heading)
            heading = prows[loc.heading].designation
            if any(prows[i].operator == code for i in block):
                continue
            pos = _pos(prows, loc, block, code, by_design, books)
            if any(p.operator == code for p in plan.inserts[(loc.wb_tab, loc.sheet, pos)]):
                continue
            plan.inserts[(loc.wb_tab, loc.sheet, pos)].append(PageRow(
                False, heading, code, res["operator_country"], res["local_designation"],
                _year(res["ioc"]), _year(res["foc"]), _year(res["first_test"]), res["confidence"],
                store, res["date_basis"], res["sources"], None))
    for key, prs in plan.inserts.items():
        prs.sort(key=lambda p: p.operator)
    for (tab, family), codes in new_codes.items():
        g = next(g for g in books[tab].glossary if g.family == family)
        merged = format_codes(_codes(g.operators) | codes)
        if merged != g.operators:
            plan.glossary[(tab, family)] = merged
    plan.inserts = {k: v for k, v in plan.inserts.items() if v}
    return plan


def _pos(prows, loc: _Loc, block: range, code: str, by_design, books) -> int:
    """Index to insert before: operators after the designer rows go A-Z by code."""
    g = next(g for g in books[loc.wb_tab].glossary if g.sheet_name == loc.sheet)
    heading = prows[loc.heading].designation
    own = designer_codes(by_design.get(heading, g.designer))
    i = block.start
    while i < block.stop and (prows[i].sources == PENDING or not prows[i].operator or prows[i].operator in own):
        i += 1
    while i < block.stop and prows[i].operator <= code:
        i += 1
    return i


# --- edits ------------------------------------------------------------------------------
OPERATORS_COL = "G"  # the live master's Operators column (Task 4)


def _master_edits(plan: Plan) -> list[dict]:
    from openpyxl.utils import column_index_from_string as ci

    out = []
    for (tab, n), f in sorted(plan.master.items()):
        if "operators" in f:
            out.append({"kind": "writeCells", "sheet": tab, "topLeft": f"{OPERATORS_COL}{n}", "rows": [[f["operators"]]]})
        if "ioc" not in f:
            continue
        cols = LIVE_PODS if tab == PODS else LIVE_PLAIN
        dates = [f["first_test"], f["ioc"], f["foc"]]
        tail = [f["date_sources"], f["date_basis"], f["notes"]]
        if ci(cols["date_sources"]) == ci(cols["foc"]) + 1:  # N:S in one run
            out.append({"kind": "writeCells", "sheet": tab, "topLeft": f"{cols['first_test']}{n}", "rows": [dates + tail]})
        else:  # Pods and racks: Game IOC / FOC (Q) sits between, untouched
            out.append({"kind": "writeCells", "sheet": tab, "topLeft": f"{cols['first_test']}{n}", "rows": [dates]})
            out.append({"kind": "writeCells", "sheet": tab, "topLeft": f"{cols['date_sources']}{n}", "rows": [tail]})
    return out


def _page_values(p: PageRow) -> list:
    return [p.designation, p.operator, p.operator_country, p.local_designation or None, p.ioc, p.foc,
            p.first_test, p.confidence, p.stores or None, p.date_basis or None, p.sources]


def page_fix_edits(old_books, new_books) -> dict[str, list[dict]]:
    """Per workbook tab: edits (bottom-up insertRows + writeCells) that turn live pages built
    from `old_books` into `new_books`. Only inserted operator rows are supported."""
    import difflib

    out: dict[str, list[dict]] = {}
    for tab, new in new_books.items():
        for sheet, rows in new.pages.items():
            old = old_books[tab].pages[sheet]
            ops = difflib.SequenceMatcher(None, old, rows, autojunk=False).get_opcodes()
            for tag, i1, i2, j1, j2 in reversed(ops):
                if tag == "equal":
                    continue
                if tag != "insert" or any(p.heading for p in rows[j1:j2]):
                    raise ValueError(f"{tab} / {sheet}: change {tag} at {i1}:{i2} is not a plain row insert")
                out.setdefault(tab, []).extend([
                    {"kind": "insertRows", "sheet": sheet, "besideRow": i1 + 1, "side": "below", "count": j2 - j1},
                    {"kind": "writeCells", "sheet": sheet, "topLeft": f"A{i1 + 2}",
                     "rows": [_page_values(p) for p in rows[j1:j2]]}])
    return out


def _page_edits(plan: Plan, books) -> dict[str, list[dict]]:
    ops: dict[tuple[str, str], list] = defaultdict(list)  # (wb, sheet) -> [(position, tie, edits)]
    for (tab, sheet, i), f in plan.fills.items():
        r = i + 2
        who = ([{"kind": "writeCells", "sheet": sheet, "topLeft": f"B{r}",
                 "rows": [[f["operator"] or None, f["operator_country"]]]}] if "operator" in f else [])
        ops[(tab, sheet)].append((i, 0, who + [
            {"kind": "writeCells", "sheet": sheet, "topLeft": f"E{r}",
             "rows": [[f["ioc"], f["foc"], f["first_test"], f["confidence"]]]},
            {"kind": "writeCells", "sheet": sheet, "topLeft": f"J{r}", "rows": [[f["date_basis"] or None, f["sources"]]]}]))
    for (tab, sheet, pos), prs in plan.inserts.items():
        rows = [_page_values(p) for p in prs]
        ops[(tab, sheet)].append((pos, 1, [
            {"kind": "insertRows", "sheet": sheet, "besideRow": pos + 1, "side": "below", "count": len(prs)},
            {"kind": "writeCells", "sheet": sheet, "topLeft": f"A{pos + 2}", "rows": rows}]))
    out: dict[str, list[dict]] = defaultdict(list)
    for (tab, _sheet), items in sorted(ops.items()):
        for _pos_, _tie, edits in sorted(items, key=lambda x: (-x[0], x[1])):  # bottom-up; fills first on ties
            out[tab] += edits
    for (tab, family), codes in plan.glossary.items():
        i = next(i for i, g in enumerate(books[tab].glossary) if g.family == family)
        out[tab].append({"kind": "writeCells", "sheet": "Glossary", "topLeft": f"E{i + 2}", "rows": [[codes]]})
    return dict(out)


def _glossary_edits(plan: Plan, books) -> list[dict]:
    order = {(tab, family): i for i, (family, tab, _g) in enumerate(master_rows(books))}
    return [{"kind": "writeCells", "sheet": "Glossary", "topLeft": f"D{order[key] + 2}", "rows": [[codes]]}
            for key, codes in sorted(plan.glossary.items(), key=lambda kv: order[kv[0]])]


def research_edits(results, books, rows, live, by_design=None, as_sent=False):
    """(master edits, page edits by workbook tab, master Glossary edits); results without a
    source are ignored here (split_results reports them). The workbook Glossary writes are
    in the page edits, last. as_sent: the rules the sent batches used (a filled designer row
    kept its Operator and Operator country)."""
    plan = plan_research(results, books, rows, live, by_design, as_sent)
    return _master_edits(plan), _page_edits(plan, books), _glossary_edits(plan, books)


def apply_to_model(results, books, rows, live, by_design=None, as_sent=False) -> None:
    """Put the same changes into the page rows and Glossary rows of `books` (in place)."""
    plan = plan_research(results, books, rows, live, by_design, as_sent)
    for (tab, sheet, i), f in plan.fills.items():
        books[tab].pages[sheet][i] = dataclasses.replace(books[tab].pages[sheet][i], **f)
    for (tab, sheet, pos), prs in sorted(plan.inserts.items(), key=lambda kv: -kv[0][2]):
        books[tab].pages[sheet][pos:pos] = prs
    for (tab, family), codes in plan.glossary.items():
        book = books[tab]
        book.glossary = [dataclasses.replace(g, operators=codes) if g.family == family else g
                         for g in book.glossary]


# --- live master header check -----------------------------------------------------------
def check_live_columns(path) -> None:
    """The live master's columns must be the ones the edits address by letter."""
    wb = openpyxl.load_workbook(path, read_only=True)
    for ws in wb.worksheets:
        if ws.title in LIVE_NON_DATA_TABS:
            continue
        header = [str(h).strip() if h else "" for h in next(ws.iter_rows(values_only=True, max_row=1))]
        cols = LIVE_PODS if ws.title == PODS else LIVE_PLAIN
        want = {"G": "Operators", "H": "Store", "N": "First test", "O": "In service (IOC)", "P": "FOC",
                cols["date_sources"]: "Date sources", cols["date_basis"]: "Date basis", cols["notes"]: "Sources / notes"}
        for letter, name in want.items():
            if header[openpyxl.utils.column_index_from_string(letter) - 1] != name:
                raise ValueError(f"{ws.title}: column {letter} is {header[openpyxl.utils.column_index_from_string(letter) - 1]!r}, expected {name!r}")


# --- CLI --------------------------------------------------------------------------------
def _write_json(path, updates) -> None:
    path.write_text(json.dumps(updates, ensure_ascii=False), encoding="utf-8")


def _report(label, updates) -> None:
    for i, u in enumerate(updates, 1):
        print(f"{label} update {i}: {len(u)} edits, weight {sum(map(weight, u))}, cells {sum(map(cells, u))}")


def main_queue() -> int:
    from famref.pages import build_all

    check_live_columns(LIVE_MASTER)
    rows, books = build_all()
    queue = build_queue(rows, load_master(LIVE_MASTER), books)
    path = ROOT / "research" / "queue.tsv"
    write_queue(queue, path)
    for (cat, kind), n in queue_counts(queue).items():
        print(f"{cat} / {kind}: {n}")
    print(f"total {len(queue)} -> {path}")
    return 0


def main_apply(paths: list[str]) -> int:
    from famref.pages import build_all

    check_live_columns(LIVE_MASTER)
    rows, books = build_all()
    live = load_master(LIVE_MASTER)
    results = load_results(paths)
    accepted, rejected = split_results(results)
    for res, why in rejected:
        print(f"rejected ({why}): {res.get('kind')} {res.get('family')} {res.get('stores')} {res.get('operator_code')}", file=sys.stderr)
    model = copy.deepcopy(books)
    apply_to_model(accepted, model, rows, live)
    problems = check_books(rows, model)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        raise SystemExit(f"{len(problems)} problems after applying; no files written")
    master, pages, glossary = research_edits(accepted, books, rows, live)
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    nums = workbook_numbers(books)
    _write_json(out / "research_edits_master.json", pack_updates(master))
    _report("master", pack_updates(master))
    for tab, edits in pages.items():
        _write_json(out / f"research_edits_{nums[tab]}.json", pack_updates(edits))
        _report(f"{nums[tab]} {tab}", pack_updates(edits))
    _write_json(out / "research_edits_glossary_master.json", pack_updates(glossary))
    _report("master Glossary", pack_updates(glossary))
    print(f"{len(accepted)} results accepted, {len(rejected)} rejected")
    return 0


def main_pagefix() -> int:
    from famref.pages import build_all

    _, old = build_all(moved_rows=set())
    _, new = build_all()
    nums = workbook_numbers(new)
    out = ROOT / "out"
    for tab, edits in page_fix_edits(old, new).items():
        _write_json(out / f"page_fix_{nums[tab]}.json", pack_updates(edits))
        for e in edits:
            print(f"{nums[tab]} {tab}: {e['kind']} on {e['sheet']} "
                  + (f"below row {e['besideRow']} x{e['count']}" if e["kind"] == "insertRows" else f"at {e['topLeft']}"))
    return 0


def main(argv: list[str]) -> int:
    if argv == ["pagefix"]:
        return main_pagefix()
    if argv == ["queue"]:
        return main_queue()
    if argv[:1] == ["apply"] and len(argv) > 1:
        return main_apply(argv[1:])
    print("usage: python3 -m famref.research queue | pagefix | apply <results.tsv>...", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
