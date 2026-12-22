"""Round 3: the owner's rulings (research/round3/PLAN.md), the round-3 research results and explicit
corrections, as edits from the live state after round 2.

The base is round 2 as sent. `live_after_round2` rebuilds the round-2 model from round 2's own
inputs, checks that its edit files equal out/round2 (sent unchanged: commit 93816c9), and replays
the sent master edits (the writes, then the block sorts) on the live master after the fix wave.
Every round-3 edit is a diff from that state. Nothing here is sent.

Round 3 reuses round 2's machinery (famref.round2) and adds:
- split_own (ruling 1): the designer row gives the designer's code to a new operator row for the
  designer's own use; the designer row keeps the first delivery anywhere, with no code. split_own
  lines run before the result lines, so that own-use lines find their rows.
- own-use result lines: an operators line for the designer's own code fills or updates that own
  row, never the designer row; a designer line leaves the designer row of a split heading codeless.
- check lines with a local designation write the designer row's Local designation (page column D;
  the master's Native column is never written).
- out_of_scope (ruling 6): the door guns' pending text becomes the owner's note.
- move_designer (ruling 25): a master row filed under the wrong country goes to its designer
  country, with its designer row and the page's Glossary designer.
- delete_row; a moved or deleted row takes its master Operators (G) link with it.

    python3 -m famref.round3 build [results.tsv ...] [--corrections PATH] [--out DIR] [--reports]
"""
from __future__ import annotations

import copy
import csv
import dataclasses
import json
import re
import sys
from pathlib import Path

from famref.families import ROOT
from famref.pages import CODE_COUNTRY, CONFIDENCE_LEVELS, HIDDEN_PREFIX, PENDING, PageRow, designer_codes
from famref.round2 import (
    DESIGNER_USED, PENDING_NOTE, Rejected, Round2, _block, _clip, _row_codes, _year,
)

ROUND3 = ROOT / "research" / "round3"
OUT = ROOT / "out" / "round3"
CORRECTIONS = ROUND3 / "corrections.tsv"
DROPS = ROUND3 / "drop.tsv"            # result lines to skip, or only to compare (an ioc column may pick one line)
DECISIONS = ROUND3 / "decisions.tsv"   # ruling titles, and the result lines each ruling covers
QUEUE_NOTES = ROUND3 / "queue_notes.tsv"  # what the controller adds to research/queue_next.tsv
# The live revisions the round-3 files are diffs from (after round 2; PLAN.md).
LIVE_REVISIONS = {"master": 228, "01": 25, "02": 25, "03": 21, "04": 7, "05": 11, "06": 4, "07": 12,
                  "08": 21, "09": 5, "10": 5}
OWN_PENDING = "own-use dates: research pending"  # an own row split off before its own dates are known
SCOPE_NOTE = "guns are out of scope (owner, Dec 2026); no date researched"  # ruling 6
ACTIONS3 = ("set", "move_row", "merge", "split_own", "move_designer", "delete_row", "out_of_scope", "merge_pairs",
            "rename_heading")
STRUCTURE = ("split_own", "move_designer")  # correction actions applied before the result lines
MOVE_DATE = "2026-12-14"  # the date round 3's designer moves were ruled (PLAN.md ruling 25)


@dataclasses.dataclass(frozen=True)
class Spec:
    """What differs from round to round: the number, the live revisions the files are sent on, the
    round the base is the live state after, and how the base is rebuilt and checked (SUMMARY)."""
    number: int
    revisions: dict
    after: str
    base_note: str


SPEC = Spec(3, LIVE_REVISIONS, "round 2",
            "`famref.round3.live_after_round2` rebuilds the round-2 model from round 2's inputs, checks that its "
            "edit files equal out/round2 as sent (commit 93816c9), and replays the sent master edits (writes, then "
            "the block sorts).")


def _round2_inputs(root: Path) -> dict:
    r2 = root / "research" / "round2"
    return {"results": [r2 / "results" / f"r2_0{n}.tsv" for n in range(1, 6)]
            + [r2 / "results" / "r2_06_juli.tsv", r2 / "phase_b_results.tsv"],
            "corrections_path": r2 / "corrections.tsv", "drops_path": r2 / "drop.tsv",
            "decisions_path": r2 / "decisions.tsv"}


# --- the base: the live sheets after round 2 -------------------------------------------------
@dataclasses.dataclass
class LiveState:
    base: Round2    # the round-2 model, rebuilt from round 2's inputs
    books: dict     # the live pages and Glossaries now (round 2's pages)
    live: list      # the live master now: round 2's writes and block sorts on the fix-wave master


def round2_base(root: Path = ROOT, fw=None) -> Round2:
    from famref.round2 import build_round2

    return build_round2(root, fw=fw, **_round2_inputs(root))


def live_after_round2(root: Path = ROOT, fw=None, base: Round2 | None = None) -> LiveState:
    """The live state after round 2: the round-2 model, proven equal to what was sent (its edit
    files equal out/round2, file for file), with the live master in the row order the sent block
    sorts left (the sent master edits replayed on the master after the fix wave)."""
    from famref.replay import apply_master_edits
    from famref.round2 import round2_outputs

    base = base or round2_base(root, fw)
    wave = round2_outputs(base)
    sent = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted((root / "out" / "round2").glob("*.json"))}
    mine = {k: json.loads(json.dumps(v, ensure_ascii=False)) for k, v in wave.files.items()}
    if wave.problems or mine != sent:
        raise ValueError("the round-2 model no longer gives out/round2 as sent: "
                         + ("; ".join(wave.problems) or ", ".join(sorted(set(mine) ^ set(sent)) or
                                                                 [k for k in mine if mine[k] != sent.get(k)])))
    live = apply_master_edits(base.fw.live, [e for u in sent.get("master.json", []) for e in u])
    by_store = {r.store: r for r in base.master if r.store}
    for r in live:
        if r.store and dataclasses.replace(by_store[r.store], row=r.row) != r:
            raise ValueError(f"{r.tab} row {r.row} ({r.store}): the replayed master differs from the round-2 model")
    return LiveState(base, copy.deepcopy(base.books), live)


# --- the round-3 model ------------------------------------------------------------------------
def build_round3(root: Path = ROOT, live: LiveState | None = None, results=(), corrections_path=CORRECTIONS,
                 drops_path=DROPS, decisions_path=DECISIONS, number: int = 3) -> Round2:
    """The round-3 model (or a later round's, on its own base): the live state, then the split_own
    and move_designer corrections, then the result files (less the lines drop.tsv names), then the
    other corrections. The base's master Operators changes and split headings carry over."""
    from famref.round2 import (
        Snapshot, _snapshot, _with_stores, apply_corrections, load_corrections, load_decisions, load_drops,
        refresh,
    )

    live = live or live_after_round2(root)
    base = live.base
    model = Round2(live, root, base.stage, base.rows, copy.deepcopy(live.books), list(live.live),
                   dict(base.by_design), copy.deepcopy(base.prior + _with_stores(base.accepted)), base.base_codes,
                   list(base.check_rows), dict(base.exempt_hidden))
    model.exports = copy.deepcopy(base.exports)
    model.own_exempt = set(base.own_exempt)
    model.code_changes = list(base.code_changes)
    model.splits = set(base.splits)
    model.round = number
    refresh(model)
    model.stages.append(("live", Snapshot(live.books, live.live)))
    model.inputs = {"results": [str(p) for p in results], "corrections": None, "drops": None, "decisions": None}
    if decisions_path and Path(decisions_path).exists():
        model.inputs["decisions"] = str(decisions_path)
        model.titles, model.tags = load_decisions(decisions_path)
    drops = []
    if drops_path and Path(drops_path).exists():
        model.inputs["drops"] = str(drops_path)
        drops = load_drops(drops_path)
    lines = []
    if corrections_path and Path(corrections_path).exists():
        model.inputs["corrections"] = str(corrections_path)
        lines = load_corrections(corrections_path)
    model.corrections = apply_corrections(model, [x for x in lines if x.get("action") in STRUCTURE], correct3)
    model.stages.append(("structure", _snapshot(model.books, model.master)))
    apply_results3(model, results, drops)
    model.stages.append(("results", _snapshot(model.books, model.master)))
    model.corrections += apply_corrections(model, [x for x in lines if x.get("action") not in STRUCTURE], correct3)
    model.stages.append(("corrections", _snapshot(model.books, model.master)))
    return model


# --- round-3 result lines ---------------------------------------------------------------------
def _drop_hit(drops, name: str, res: dict):
    """The drop.tsv line for a result line: file, designation and code, and its IOC when the drop
    line gives one (two lines with the same code under one heading)."""
    for d in drops:
        if (d["file"], d["designation"], d["operator_code"]) == (
                name, res.get("designation", ""), res.get("operator_code", "")) and (
                not d.get("ioc") or d["ioc"] == res.get("ioc", "")):
            return d
    return None


def apply_results3(model: Round2, paths, drops=()) -> None:
    from famref.research import load_results
    from famref.round2 import _compare, _step, round2_kind

    for path in paths:
        name = Path(path).name
        for res in load_results([path]):
            hit = _drop_hit(drops, name, res)
            if hit:
                model.dropped.append(dict(hit, line=res, differences=_compare(model, dict(res, stores=res.get(
                    "stores") or "")) if hit["mode"] == "compare" else ""))
                continue
            res = dict(res, kind=round2_kind(res), stores=(res.get("stores") or "").strip())
            decision = res.get("decision") or model.tags.get((name, res.get("designation", ""),
                                                              res.get("operator_code", "")), "")
            before = (copy.deepcopy(model.books), list(model.master), list(model.check_rows), list(model.exports),
                      set(model.own_exempt), list(model.prior), dict(model.exempt_hidden), list(model.code_changes))
            try:
                what = _apply_line(model, res, decision)
            except (Rejected, ValueError, KeyError) as e:
                (model.books, model.master, model.check_rows, model.exports, model.own_exempt, model.prior,
                 model.exempt_hidden, model.code_changes) = before
                model.rejected.append((str(path), res, str(e).strip("'\"")))
                continue
            label = f"{name}: {res['kind']} {res.get('family')} / {res.get('designation')} {res.get('operator_code')}"
            model.accepted.append(res)
            model.log["results"].append(f"{label}: {what}")
            _step(model, "result", f"{label}: {what}", decision)


def _check_fields(res: dict, blank_foc: bool = False) -> None:
    """research.split_results' checks, without the stores rule (a line may be placed by its heading).
    blank_foc (round 4, ruling 13): a designer line may leave the FOC blank; it must then keep a
    sourced FOC (_keep_focs), or it is rejected after all."""
    from famref.research import DESIGNER_KINDS, KINDS

    if res["kind"] not in KINDS + ("check",):
        raise Rejected(f"unknown kind {res['kind']!r}")
    if not (res.get("sources") or "").strip():
        raise Rejected("no source")
    if not re.fullmatch(r"[A-Z]{3}", res.get("operator_code") or ""):
        raise Rejected("operator_code is not a three-letter code")
    if (res.get("confidence") or "").title() not in CONFIDENCE_LEVELS:
        raise Rejected(f"confidence {res.get('confidence')!r} is not High, Medium or Low")
    if res["kind"] in DESIGNER_KINDS and not (res.get("ioc") and (res.get("foc") or blank_foc)):
        raise Rejected("designer dates need both IOC and FOC")
    res["confidence"] = res["confidence"].title()
    res["sources"] = res["sources"].strip()


def _apply_line(model: Round2, res: dict, decision: str) -> str:
    from famref.research import DESIGNER_KINDS, STORE_SEP
    from famref.round2 import _apply_planned, _locate_heading, _master_by_store, _update_designer_row

    _check_fields(res, blank_foc=model.round >= 4)
    if res["kind"] == "check":
        if not (res.get("local_designation") or "").strip():
            raise Rejected("a check answer: the controller turns it into corrections.tsv lines")
        return _apply_local(model, res)
    tab, sheet, head = _locate_heading(model, res)
    prows = model.books[tab].pages[sheet]
    g = next(g for g in model.books[tab].glossary if g.sheet_name == sheet)
    designer = model.by_design.get(prows[head].designation, g.designer)
    if model.round >= 4 and res["kind"] in DESIGNER_KINDS and _NOT_ESTABLISHED.search(res.get("date_basis") or "") \
            and not DESIGNER_USED.search(res.get("date_basis") or ""):
        # Round 4's ruling 21: no evidence either way; the designer row keeps its code as it stands.
        carries = any(prows[i].designer and prows[i].operator == res["operator_code"] for i in _block(prows, head))
        res["kind"] = "designer_dates" if carries else "designer_export"
    if res["kind"] == "operators" and res["operator_code"] in designer_codes(designer):
        return _apply_own(model, res, tab, sheet, head, decision)
    if not res["stores"] and res["kind"] not in DESIGNER_KINDS:
        raise Rejected("no stores: an operators line names the master rows it adds its code to "
                       "(write its values as corrections)")
    stores = [s for s in res["stores"].split(STORE_SEP) if s]
    notes = [(_master_by_store(model, s).notes or "") for s in stores]
    before = _first_tests(model, tab, sheet, head)
    if res["kind"] not in DESIGNER_KINDS or (stores and all(n.endswith(PENDING_NOTE) for n in notes)):
        what = _apply_planned(model, res, decision)
    else:
        what = _update_designer_row(model, res, decision)
    if res["kind"] in DESIGNER_KINDS:
        what += _keep_first_tests(model, res, tab, sheet, head, before)
        if model.round >= 4:
            what = _keep_focs(model, res, tab, sheet, head, before, what)
            what += _keep_notes(model, tab, sheet, head, before)
        what += _keep_split(model, tab, sheet, prows[head].designation, designer)
    return what


def _first_tests(model: Round2, tab, sheet, head):
    """The heading's designer rows (by index) and every master row (by store), before a line."""
    prows = model.books[tab].pages[sheet]
    return ({i: prows[i] for i in _block(prows, head) if prows[i].designer},
            {r.store: r for r in model.master if r.store})


# Round 5 (ruling 12): an FOC taken from a rack's contents is the contents' date, not the row's own.
_CONTENTS_FOC = re.compile(r"\blater of the carrier and its contents\b", re.I)
_NOT_ESTABLISHED = re.compile(r"\bdesigner use not established\b", re.I)
_DERIVED_FOC = re.compile(r"\bFOC\s*=\s*(?:IOC|test|announcement)\s*\+\s*2\b", re.I)
# The FOC clause a kept FOC replaces: a derived FOC or a blank one, with a parenthesis after it.
_FOC_CLAUSE = re.compile(r"\bFOC\s*(?:=\s*(?:IOC|test|announcement)\s*\+\s*2|left blank)\b(?:\s*\([^()]*\))?", re.I)
_SHEET_ROW = re.compile(r"^sonobuoy research: .*?\(research sheet (.+?) row (\d+)\)")


def _kept_foc_basis(basis: str, foc: int, old_basis: str) -> str:
    """The line's basis with its FOC clause naming where the kept FOC comes from."""
    m = _SHEET_ROW.match(old_basis or "")
    origin = f"the sonobuoy research sheet ({m.group(1)} tab, row {m.group(2)})" if m else "the row's earlier sources"
    clause = f"FOC {foc} kept from {origin}"
    if _FOC_CLAUSE.search(basis or ""):
        return _FOC_CLAUSE.sub(clause, basis, count=1)
    return f"{basis}; {clause}" if basis else clause


def _keep_focs(model: Round2, res: dict, tab, sheet, head, before, what: str = "") -> str:
    """Round 4's rulings 10 and 13: a designer line whose FOC is blank or only derived ("FOC = IOC
    + 2") fills the IOC of a row that had an FOC but no IOC, and leaves that FOC when the row's
    basis did not derive it (an FOC sourced elsewhere, as on the sonobuoy research sheet) and it is
    not earlier than the IOC. The kept FOC stays sourced: the line's FOC clause says where it comes
    from and the row's old sources follow the line's. Applies to the designer row and to the master
    rows the line wrote; a blank FOC that keeps nothing rejects the line. Returns the line's outcome
    text (what) with the kept FOC in it."""
    from famref.research import STORE_SEP
    from famref.round2 import _check_override, _designer_note, _merged_sources

    blank = not (res.get("foc") or "").strip()
    if not (blank or _DERIVED_FOC.search(res.get("date_basis") or "")):
        return what
    page, master = before
    prows = model.books[tab].pages[sheet]
    kept = set()

    def keeps(old, new):
        return (old.ioc is None and isinstance(old.foc, int) and not _DERIVED_FOC.search(old.date_basis or "")
                and not (model.round >= 5 and _CONTENTS_FOC.search(old.date_basis or ""))
                and isinstance(new.ioc, int) and old.foc >= new.ioc)

    def plain(sources, notes):  # a row's sources without the master note shown under them
        return sources[:-len(notes) - 1] if notes and (sources or "").endswith("\n" + notes) else sources

    for i, old in page.items():
        p = prows[i]
        if p is old or not keeps(old, p):
            continue
        mine = master.get(next((r.store for r in model.rows if (r.tab, r.row) == old.from_row), None))
        prows[i] = dataclasses.replace(p, foc=old.foc, date_basis=_kept_foc_basis(p.date_basis, old.foc, old.date_basis),
                                       sources=_merged_sources(p.sources, [plain(old.sources, mine and mine.notes)]))
        what = what.replace(f" -> {p.ioc}/{p.foc}, code", f" -> {p.ioc}/{old.foc}, code", 1)
        if p.from_row:
            _check_override(model, p.from_row, prows[i])
        kept.add(old.foc)
    stores = set(filter(None, (res.get("stores") or "").split(STORE_SEP)))
    for k, r in enumerate(model.master):
        old = master.get(r.store) if r.store in stores else None
        if old is None or r is old or not keeps(old, r):
            continue
        sources = _merged_sources(r.date_sources, [old.date_sources or ""])
        model.master[k] = dataclasses.replace(r, foc=old.foc, date_basis=_kept_foc_basis(r.date_basis, old.foc, old.date_basis),
                                              date_sources=sources, notes=_designer_note(r.notes, sources) or None)
        kept.add(old.foc)
    if blank and not kept:
        raise Rejected("designer dates need both IOC and FOC (a blank FOC only keeps a sourced FOC of a row with no IOC)")
    if not kept:
        return what
    return what + (f"; FOC {', '.join(map(str, sorted(kept)))} kept (sourced; the line "
                   + ("gives none)" if blank else "only derives one)"))


def _keep_notes(model: Round2, tab, sheet, head, before) -> str:
    """Round 4: a designer line replaces the designer row's sources; a master note the page showed
    under them (a combined entry) stays under the new sources, as a sources set keeps it (round 3)."""
    page, master = before
    prows = model.books[tab].pages[sheet]
    now = {r.store: r for r in model.master if r.store}
    kept = []
    for i, old in page.items():
        p = prows[i]
        store = next((r.store for r in model.rows if (r.tab, r.row) == old.from_row), None) if old.from_row else None
        was, mine = master.get(store), now.get(store)
        if p is old or was is None or mine is None or not was.notes or not mine.notes:
            continue
        if (old.sources or "").endswith("\n" + was.notes) and not (p.sources or "").endswith("\n" + mine.notes):
            prows[i] = dataclasses.replace(p, sources=(p.sources or "") + "\n" + mine.notes)
            kept.append(store)
    return f"; the master note of {', '.join(kept)} stays under the page sources" if kept else ""


def _keep_first_tests(model: Round2, res: dict, tab, sheet, head, before) -> str:
    """Ruling 27: a blank first test in a designer line means unknown, not "no test". The designer
    row and the master rows the line wrote keep their first test, unless it is later than their new
    IOC: then it goes, and their basis says so ("; earlier first test Y dropped: later than the
    <IOC> upper bound", or "IOC" when the basis gives no upper bound)."""
    from famref.round2 import _check_override

    if _year(res.get("first_test") or "") is not None:
        return ""
    page, master = before
    prows = model.books[tab].pages[sheet]
    kept, dropped = set(), set()

    def note(ft, ioc, basis):
        kind = "upper bound" if (basis or "").startswith("in service by") else "IOC"
        return f"; earlier first test {ft} dropped: later than the {ioc} {kind}"

    for i, row in page.items():
        old, p = row.first_test, prows[i]
        if not (isinstance(old, int) and p.first_test is None):
            continue
        if isinstance(p.ioc, int) and old > p.ioc:
            prows[i] = dataclasses.replace(p, date_basis=(p.date_basis or "") + note(old, p.ioc, p.date_basis))
            dropped.add(old)
            continue
        prows[i] = dataclasses.replace(p, first_test=old)
        if p.from_row:
            _check_override(model, p.from_row, prows[i])
        kept.add(old)
    for k, r in enumerate(model.master):
        old = master[r.store].first_test if r.store in master else None
        if not (isinstance(old, int) and r.first_test is None):
            continue
        if isinstance(r.ioc, int) and old > r.ioc:
            model.master[k] = dataclasses.replace(r, date_basis=(r.date_basis or "") + note(old, r.ioc, r.date_basis))
            dropped.add(old)
            continue
        model.master[k] = dataclasses.replace(r, first_test=old)
        kept.add(old)
    return ((f"; first test {', '.join(map(str, sorted(kept)))} kept (the line gives none)" if kept else "")
            + (f"; first test {', '.join(map(str, sorted(dropped)))} dropped (later than the new IOC)" if dropped else ""))


def _own_rows(prows, head, code) -> list[int]:
    return [i for i in _block(prows, head) if prows[i].operator == code and not prows[i].designer]


def _apply_own(model: Round2, res: dict, tab, sheet, head, decision: str) -> str:
    """An operators line for the designer's own code: it fills or updates the heading's own row
    (split off by split_own), never the designer row."""
    from famref.round2 import _apply_planned

    prows = model.books[tab].pages[sheet]
    heading, code = prows[head].designation, res["operator_code"]
    own = _own_rows(prows, head, code)
    if len(own) > 1:
        raise Rejected(f"{len(own)} {code} operator rows under {heading!r} (need one)")
    if not own:
        if any(prows[i].designer and prows[i].operator == code for i in _block(prows, head)):
            raise Rejected(f"the designer row under {heading!r} carries {code}: a split_own correction makes the "
                           "own row first")
        if not res["stores"]:
            raise Rejected(f"no {code} own row under {heading!r} and no stores to add one")
        return _apply_planned(model, res, decision)
    i = own[0]
    old = prows[i]
    prows[i] = dataclasses.replace(
        old, ioc=_year(res["ioc"]), foc=_year(res["foc"]), first_test=_year(res["first_test"]),
        confidence=res["confidence"], date_basis=res["date_basis"], sources=res["sources"],
        local_designation=(res.get("local_designation") or "").strip() or old.local_designation)
    was = "research pending" if old.sources == OWN_PENDING else f"{old.ioc}/{old.foc}"
    return (f"own row {code} under {heading} on {tab} / {sheet} ({was} -> {prows[i].ioc}/{prows[i].foc}, "
            f"{prows[i].confidence}); the designer row is not changed")


def _keep_split(model: Round2, tab, sheet, heading, designer) -> str:
    """After a designer line: the designer row of a heading split_own split carries no code (its own
    row does). Other headings keep round 2's rule, even with an operator row in the designer's code."""
    prows = model.books[tab].pages[sheet]
    head = next(i for i, p in enumerate(prows) if p.heading and p.designation == heading)
    own = {code for (t, sh, h, code) in model.splits if (t, sh, h) == (tab, sheet, heading)} & designer_codes(designer)
    for i in _block(prows, head):
        if prows[i].designer and prows[i].operator in own:
            prows[i] = dataclasses.replace(prows[i], operator="")
            return f"; the designer row stays without a code (the own {prows[i].operator_country} row carries it)"
    return ""


def _apply_local(model: Round2, res: dict) -> str:
    """Ruling 4: a check line's local designation goes to the designer row's column D only."""
    from famref.round2 import _locate_heading

    tab, sheet, head = _locate_heading(model, res)
    prows = model.books[tab].pages[sheet]
    heading = prows[head].designation
    rows = [i for i in _block(prows, head) if prows[i].designer]
    if len(rows) > 1:
        rows = [i for i in rows if res["operator_code"] in _row_codes(prows[i])]
    if len(rows) != 1:
        raise Rejected(f"{len(rows)} designer rows under {heading!r} for {res['operator_code']} (need one)")
    old = prows[rows[0]]
    local = res["local_designation"].strip()
    prows[rows[0]] = dataclasses.replace(old, local_designation=local)
    return (f"Local designation (D) of the designer row under {heading} on {tab} / {sheet}: "
            f"{old.local_designation or 'blank'!r} -> {local!r} (page only)")


# --- round-3 corrections ----------------------------------------------------------------------
def correct3(model: Round2, line) -> str:
    """One corrections.tsv line: round 2's set and merge, and round 3's move_row (codes follow
    the row), split_own, delete_row and out_of_scope."""
    from famref.round2 import _correct, _locate

    action = line.get("action")
    if action not in ACTIONS3:
        raise Rejected(f"unknown action {action!r} ({', '.join(ACTIONS3)})")
    if not line.get("source"):
        raise Rejected("no source")
    if action == "set":
        return _correct(model, line)
    if action == "merge":
        return _merge3(model, line)
    if action == "merge_pairs":
        return _merge_pairs(model, line)
    if action == "rename_heading":
        return _rename_heading(model, line)
    tab, prows, head, hits = _locate(model, line)
    return {"move_row": _move_row3, "split_own": _split_own, "move_designer": _move_designer,
            "delete_row": _delete_row, "out_of_scope": _out_of_scope}[action](model, line, tab, prows, head, hits)


def _rename_heading(model: Round2, line) -> str:
    """Round 4's ruling 18: a page heading takes a new name (value): the heading row, the rows under
    it (their Designation, column A) and the page's Glossary Designations. The master keeps its name."""
    from famref.round2 import _book_tab

    if model.round < 4:
        raise Rejected("rename_heading is a round-4 action")
    new = (line.get("value") or "").strip()
    tab = _book_tab(model, line["workbook"])
    prows = model.books[tab].pages.get(line["sheet"])
    if prows is None:
        raise Rejected(f"no sheet {line['sheet']!r} in workbook {line['workbook']}")
    heads = [i for i, p in enumerate(prows) if p.heading and p.designation == line["heading"]]
    if len(heads) != 1:
        raise Rejected(f"no heading {line['heading']!r} on {line['sheet']}" if not heads else
                       f"{len(heads)} headings {line['heading']!r} on {line['sheet']}")
    if not new or any(p.heading and p.designation == new for p in prows):
        raise Rejected(f"the new heading {new!r} is blank or already on {line['sheet']}")
    head = heads[0]
    for i in [head, *_block(prows, head)]:
        prows[i] = dataclasses.replace(prows[i], designation=new)
    book = model.books[tab]
    book.glossary = [dataclasses.replace(g, designations=", ".join(new if d == line["heading"] else d
                                                                    for d in g.designations.split(", ")))
                     if g.sheet_name == line["sheet"] else g for g in book.glossary]
    if line["heading"] in model.by_design:
        model.by_design[new] = model.by_design[line["heading"]]
    return (f"heading {line['heading']!r} -> {new!r} on {tab} / {line['sheet']} ({len(_block(prows, head)) + 1} rows) "
            "and in its Glossary Designations; the master keeps its name")


def _move_designer(model: Round2, line, tab, prows, head, hits) -> str:
    """Ruling 25, round 2's designer move for a row with no designer copy: the master row(s) the
    designer row is and backs go to the new designer country (master column B; the block re-sorts
    when that changes the order), with a note; the designer row and the page's Glossary designer
    follow. The old country's code leaves the designer row; dates come from the result lines."""
    from famref.round2 import _master_rows_of

    new = (line.get("value") or "").strip()
    if not designer_codes(new):
        raise Rejected(f"move_designer needs the new designer country (value), not {new!r}")
    des = [i for i in hits if prows[i].designer]
    if len(des) != 1:
        raise Rejected(f"{len(des)} designer rows under {prows[head].designation!r} (need one)")
    i = des[0]
    d = prows[i]
    old = d.operator_country
    if not d.from_row:
        raise Rejected("the designer row is no master row's own row: there is no master row to move")
    heading = prows[head].designation
    backed = _master_rows_of(model, prows, head, d)
    note = f"Moved to {new} {MOVE_DATE}: the designer is {new}, not {old} (owner, Dec 2026)."
    for k in backed:
        r = model.master[k]
        model.master[k] = dataclasses.replace(r, country=new, notes=f"{r.notes} {note}" if r.notes else note)
    prows[i] = dataclasses.replace(d, operator="", operator_country=new)
    book = model.books[tab]
    book.glossary = [dataclasses.replace(g, designer=new) if g.sheet_name == line["sheet"] and g.designer == old else g
                     for g in book.glossary]
    model.by_design[heading] = new
    model.own_exempt.add(d.from_row)
    out = []
    if model.round >= 4:  # round 4 (ruling 24): G follows the page; the old code goes where no row keeps it
        why = f"corrections.tsv line {line.get('line', '?')}"
        for k in backed:
            r = model.master[k]
            for code in sorted(designer_codes(old) & set(filter(None, (r.operators or "").split(", ")))):
                if not _still_under(prows, heading, code):
                    model.code_changes.append(("remove", r.store, code, why))
                    out.append(f"{code} out of master G of {r.store}")
    return (f"designer {old} -> {new}: master {', '.join(model.master[k].store for k in backed)} (column B), the "
            f"designer row and the Glossary designer of {line['sheet']}" + "".join(f"; {x}" for x in out))


def _merge3(model: Round2, line) -> str:
    """Round 2's merge; then the master rows the kept row backs take the sources it carried (their
    Date sources mirror the page row, without a master note shown under them)."""
    from famref.round2 import _backed, _correct, _locate, _note_suffix

    _tab, prows, head, hits = _locate(model, line)
    m = re.fullmatch(r"keep=(\d{4})(?:;(.+))?", line.get("value", ""))
    keep = [i for i in hits if m and prows[i].ioc == int(m.group(1))
            and (not m.group(2) or m.group(2) in (prows[i].sources or ""))]
    kept = prows[keep[0]] if len(keep) == 1 else None
    backed = _backed(model, prows, head, kept) if kept is not None and kept.designer else []
    suffix = _note_suffix(model, kept) if kept is not None else ""
    what = _correct(model, line)
    if kept is None or not backed:
        return what
    new = next(p for p in prows if p.designation == kept.designation and p.from_row == kept.from_row
               and p.operator == kept.operator and p.ioc == kept.ioc and p.designer)
    if new.sources == kept.sources:
        return what
    value = new.sources[:-len(suffix)] if suffix else new.sources
    for k in backed:
        model.master[k] = dataclasses.replace(model.master[k], date_sources=value or None)
    verb = "takes" if len(backed) == 1 else "take"
    return what + f"; master {', '.join(model.master[k].store for k in backed)} {verb} the sources too"


def _pair_left(p, d) -> str | None:
    """Why an operator row with the designer row's code is not merged into it (ruling 32), or None."""
    if p.from_row:
        return "the operator row is a master row's own row"
    mine, theirs = set(filter(None, (p.stores or "").split(", "))), set(filter(None, (d.stores or "").split(", ")))
    if mine and mine != theirs:
        return f"different stores ({p.stores!r}; the designer row {d.stores or 'blank'!r})"
    if isinstance(p.ioc, int) and not isinstance(d.ioc, int):
        return f"the operator row has IOC {p.ioc} and the designer row none"
    if isinstance(p.ioc, int) and p.ioc < d.ioc:
        return f"an earlier IOC ({p.ioc}; the designer row {d.ioc})"
    return None


def _merge_pairs(model: Round2, line) -> str:
    """Ruling 32: under every heading of the workbook, an operator row whose code is the designer
    row's merges into the designer row when its stores are blank or the same and its IOC is blank
    or no earlier. The designer row keeps its dates, confidence and basis, adds the operator row's
    sources it lacks (without the hidden-sheet provenance) and takes its local designation when it
    has none; the master rows it backs take the sources too. The code stays on the designer row, so
    G does not change. Pairs that do not qualify are left and listed."""
    from famref.round2 import _HIDDEN_PROVENANCE, _backed, _book_tab, _merged_sources, _note_suffix

    tab = _book_tab(model, line["workbook"])
    why_line = f"corrections.tsv line {line.get('line', '?')}"
    merged, left = [], []
    for sheet, prows in model.books[tab].pages.items():
        for head in reversed([i for i, p in enumerate(prows) if p.heading]):
            heading = prows[head].designation
            seen_left = set()
            while True:
                blk = list(_block(prows, head))
                pair = None
                for d in (i for i in blk if prows[i].designer and prows[i].operator and prows[i].sources != PENDING):
                    for i in blk:
                        p = prows[i]
                        if i == d or p.designer or p.operator != prows[d].operator:
                            continue
                        why = _pair_left(p, prows[d])
                        if why:
                            if i not in seen_left:
                                seen_left.add(i)
                                left.append(f"{sheet} / {heading} {p.operator}: {why}")
                            continue
                        pair = (d, i)
                        break
                    if pair:
                        break
                if not pair:
                    break
                d, i = pair
                des, op = prows[d], prows[i]
                suffix = _note_suffix(model, des)
                own = des.sources[:-len(suffix)] if suffix else des.sources
                sources = _merged_sources(own, [_HIDDEN_PROVENANCE.sub("", op.sources or "").strip()])
                backed = _backed(model, prows, head, des)
                prows[d] = dataclasses.replace(des, sources=sources + suffix,
                                               local_designation=des.local_designation or op.local_designation)
                for k in backed:
                    model.master[k] = dataclasses.replace(model.master[k], date_sources=sources or None)
                if (op.sources or "").startswith(HIDDEN_PREFIX) and op.stores:
                    model.exempt_hidden[op.stores] = f"merged into its designer row by {why_line}"
                del prows[i]
                seen_left = {j - 1 if j > i else j for j in seen_left}
                merged.append(f"{sheet} / {heading} {op.operator}")
    return (f"{len(merged)} merged into their designer rows" + (f": {'; '.join(merged)}" if merged else "")
            + (f". Left ({len(left)}): {'; '.join(left)}" if left else ""))


def _split_own(model: Round2, line, tab, prows, head, hits) -> str:
    """Ruling 1: the designer row's code (and, unless value is "pending", its dates, confidence,
    basis and sources) go to a new own row, placed by code among the operators. The designer row
    keeps its values with no code; its master rows stay with it; G and the Glossary keep the code."""
    from famref.round2 import _note_suffix

    code = line["operator_code"].partition("|")[0]
    value = line.get("value", "")
    if value not in ("", "pending"):
        raise Rejected("split_own takes no value, or the value pending (an own row with no dates yet)")
    heading = prows[head].designation
    des = [i for i in hits if prows[i].designer]
    if len(des) != 1:
        raise Rejected(f"{len(des)} designer rows for {code} under {heading!r} (need one)")
    i = des[0]
    d = prows[i]
    if d.operator != code:
        raise Rejected(f"the designer row under {heading!r} does not carry {code}: there is nothing to split")
    if _own_rows(prows, head, code):
        raise Rejected(f"{heading!r} already has an own {code} row")
    suffix = _note_suffix(model, d)
    country = d.operator_country or CODE_COUNTRY.get(code, "")
    if value == "pending":
        own = PageRow(False, d.designation, code, country, "", None, None, None, "Low", d.stores, "", OWN_PENDING)
    else:
        own = PageRow(False, d.designation, code, country, "", d.ioc, d.foc, d.first_test, d.confidence, d.stores,
                      d.date_basis, d.sources[:-len(suffix)] if suffix else d.sources)
    prows[i] = dataclasses.replace(d, operator="")
    blk = _block(prows, head)
    k = blk.start
    while k < blk.stop and (prows[k].designer or prows[k].sources == PENDING):
        k += 1
    while k < blk.stop and (prows[k].operator or "~") <= code:
        k += 1
    prows.insert(k, own)
    model.splits.add((tab, line["sheet"], heading, code))
    if d.from_row:
        model.own_exempt.add(d.from_row)  # its own code is on the own row now
    dates = "research pending" if value else f"{own.ioc}/{own.foc}"
    return (f"{code} moves from the designer row to a new own row under {heading} ({dates}); the designer row keeps "
            f"{d.ioc}/{d.foc} with no code")


def _master_stores(model: Round2, p) -> set[str]:
    """Live master stores a page row names in its Store(s) column."""
    have = {r.store for r in model.master if r.store}
    stores = (p.stores or "").strip()
    return ({stores} if stores in have else set()) | {s for s in stores.split(", ") if s in have}


def _designer_master_stores(model: Round2, prows, head) -> set[str]:
    """Master stores of the heading's designer rows that are master rows (from_row)."""
    keys = {prows[i].from_row for i in _block(prows, head) if prows[i].designer and prows[i].from_row}
    stores = {r.store for r in model.rows if not r.heading and (r.tab, r.row) in keys}
    return {s for s in stores if any(m.store == s for m in model.master)}


def _g_codes(model: Round2, store) -> set[str]:
    return set(filter(None, (next((r.operators for r in model.master if r.store == store), None) or "").split(", ")))


def _still_under(prows, heading, code, gone_row=None) -> bool:
    head = next((i for i, p in enumerate(prows) if p.heading and p.designation == heading), None)
    return head is not None and any(prows[i].operator == code and prows[i].sources not in (PENDING,)
                                    and prows[i] is not gone_row for i in _block(prows, head))


def _delete_row(model: Round2, line, tab, prows, head, hits) -> str:
    """An operator row leaves the page. Its code leaves the G of the master rows it was linked to
    (its own stores, the heading's designer master rows) unless the heading keeps a row with it."""
    from famref.round2 import _designer_row_kept

    if len(hits) != 1:
        raise Rejected(f"{len(hits)} rows with code {line['operator_code']} under {prows[head].designation!r} (need one)")
    p = prows[hits[0]]
    if p.from_row:
        raise Rejected("the row is a master row's own row; it is never deleted")
    if p.designer:
        raise Rejected("the designer row is never deleted")
    heading = prows[head].designation
    link = _master_stores(model, p) | _designer_master_stores(model, prows, head)
    del prows[hits[0]]
    why = f"corrections.tsv line {line.get('line', '?')}"
    if (p.sources or "").startswith(HIDDEN_PREFIX) and p.stores:
        model.exempt_hidden[p.stores] = f"deleted by {why}"
    out = []
    if p.operator and not _still_under(prows, heading, p.operator):
        for s in sorted(link):
            if p.operator in _g_codes(model, s):
                model.code_changes.append(("remove", s, p.operator, why))
                out.append(s)
    kept = _designer_row_kept(model, tab, line["sheet"], prows, heading)
    first = ((p.sources or "").splitlines() or [""])[0][:60]
    return (f"deleted {p.operator or p.operator_country} {p.ioc if p.ioc is not None else '(no IOC)'} ({first})"
            + (f"; {p.operator} out of master G of {', '.join(out)}" if out else "") + (f"; {kept}" if kept else ""))


def _move_row3(model: Round2, line, tab, prows, head, hits) -> str:
    """Round 2's move_row; then the row's master Operators link follows it: its code leaves the G
    of the master rows it was linked to under the old heading (unless a row with it stays there)
    and joins the G of the new heading's designer master rows, and a Store(s) cell that named the
    old heading's master row names the new one's."""
    from famref.round2 import _move_row

    if len(hits) != 1:
        return _move_row(model, line, tab, prows, head, hits)  # it refuses
    p = prows[hits[0]]
    source = prows[head].designation
    link = _master_stores(model, p) | _designer_master_stores(model, prows, head) if p.operator and not p.designer else set()
    what = _move_row(model, line, tab, prows, head, hits)
    target = line["value"]
    if not link or _still_under(prows, source, p.operator):
        return what
    removed = [s for s in sorted(link) if p.operator in _g_codes(model, s)]
    if not removed:
        return what
    th = next(i for i, q in enumerate(prows) if q.heading and q.designation == target)
    added = sorted(_designer_master_stores(model, prows, th))
    why = f"corrections.tsv line {line.get('line', '?')}"
    model.code_changes += [("remove", s, p.operator, why) for s in removed]
    model.code_changes += [("add", s, p.operator, why) for s in added]
    moved = dataclasses.replace(p, designation=target)
    k = next(i for i in _block(prows, th) if prows[i] == moved)
    if added and _master_stores(model, p) and set((p.stores or "").split(", ")) <= link | {p.stores}:
        prows[k] = dataclasses.replace(moved, stores=", ".join(added))
    return (what + f"; {p.operator} out of master G of {', '.join(removed)}"
            + (f", into master G of {', '.join(added)}" if added else "")
            + (f"; Store(s) {p.stores!r} -> {prows[k].stores!r}" if prows[k].stores != p.stores else ""))


def _scope_basis(basis: str, note: str = SCOPE_NOTE) -> str:
    """The basis with its "n/a" placeholder (or nothing) replaced by the note; else the note first."""
    basis = basis or ""
    if basis in ("", "n/a"):
        return note
    if basis.startswith("n/a; "):
        return note + basis[3:]
    if "; n/a; " in basis:
        return basis.replace("; n/a; ", f"; {note}; ", 1)
    if basis.endswith("; n/a"):
        return basis[:-3] + note
    return f"{note}; {basis}"


def _scope_notes(notes, note: str = SCOPE_NOTE):
    """A master note's "Designer dates: research pending." becomes "Designer dates: not researched (<reason>)."."""
    if not notes:
        return notes
    reason = note.split(" (")[0]
    if notes.strip() == PENDING_NOTE.strip():
        return f"Designer dates: not researched ({reason})."
    if notes.endswith(PENDING_NOTE):
        return notes[:-len(PENDING_NOTE)] + f" Designer dates: not researched ({reason})."
    return notes


def _out_of_scope(model: Round2, line, tab, prows, head, hits) -> str:
    """Ruling 6: on the heading's designer row and the master rows it backs, the pending text
    becomes the note (value): the basis's "n/a" placeholder, a pending source, and the master
    note's pending "Designer dates" sentence. No dates are set."""
    from famref.round2 import _master_rows_of

    note = (line.get("value") or "").strip()
    if not note:
        raise Rejected("out_of_scope needs the note (value)")
    des = [i for i in hits if prows[i].designer]
    if len(des) != 1:
        raise Rejected(f"{len(des)} designer rows under {prows[head].designation!r} (need one)")
    i = des[0]
    old = prows[i]
    try:
        backed = _master_rows_of(model, prows, head, old)
    except Rejected:
        backed = []
    prows[i] = dataclasses.replace(old, date_basis=_scope_basis(old.date_basis, note),
                                   sources=note if old.sources == PENDING else old.sources)
    for k in backed:
        r = model.master[k]
        model.master[k] = dataclasses.replace(
            r, date_basis=_scope_basis(r.date_basis or "", note), notes=_scope_notes(r.notes, note),
            date_sources=note if r.date_sources == PENDING else r.date_sources)
    return (f"Date basis {_clip(old.date_basis)!r} -> {_clip(prows[i].date_basis)!r}"
            + (f"; master {', '.join(model.master[k].store for k in backed)}" if backed else " (page only)"))


# --- outputs ----------------------------------------------------------------------------------
def base_name(name: str, master_updates: int, revisions: dict | None = None) -> str:
    """'master.json' -> 'master.base228.json': each file names the revision it is sent on (the
    master Glossary goes on the revision the master updates end on)."""
    revisions = revisions or LIVE_REVISIONS
    stem = name[:-len(".json")]
    if stem == "master":
        rev = revisions["master"]
    elif stem == "glossary_master":
        rev = revisions["master"] + master_updates
    else:
        rev = revisions[stem]
    return f"{stem}.base{rev}.json"


def round3_outputs(model: Round2, revisions: dict | None = None):
    """round2_outputs from the live state after round 2, with each file named by its base revision."""
    from famref.round2 import round2_outputs

    from famref.edits import pack_updates
    from famref.replay import apply_master_edits

    wave = round2_outputs(model)
    sorts = [e for e in wave.master if e["kind"] == "sortRows"]
    if sorts:
        after = {r.store: r.row for r in apply_master_edits(model.master, sorts) if r.store}
        if all(after[r.store] == r.row for r in model.master if r.store):  # the sort model needs no re-sort
            writes = [e for e in wave.master if e["kind"] != "sortRows"]
            files = dict(wave.files, **{"master.json": [u for u in pack_updates(writes) if u]})
            wave = dataclasses.replace(wave, master=writes, files={k: v for k, v in files.items() if v})
    n = len(wave.files.get("master.json", []))
    return dataclasses.replace(wave, files={base_name(k, n, revisions): v for k, v in wave.files.items()})


# --- reports ----------------------------------------------------------------------------------
EARLY_COLUMNS = ["category", "sheet", "designation", "designer", "designer_ioc", "operator", "operator_ioc",
                 "operator_source"]
OWN_USE_COLUMNS = ["category", "workbook", "sheet", "page_row", "designation", "designer_code", "designer_ioc",
                   "reason", "evidence"]
# Words that name a country in a basis (demonyms and service names the bases use).
_DEMONYMS = {"american": "USA", "us": "USA", "usaf": "USA", "usn": "USA", "british": "GBR", "raf": "GBR",
             "french": "FRA", "german": "DEU", "italian": "ITA", "spanish": "ESP", "swedish": "SWE",
             "israeli": "ISR", "chinese": "CHN", "soviet": "SUN", "russian": "RUS", "indian": "IND",
             "japanese": "JPN", "norwegian": "NOR", "dutch": "NLD", "turkish": "TUR", "pakistani": "PAK"}


def early_ioc(model: Round2) -> list[dict]:
    """The early-IOC list after round 3: designer rows with an operator row of the same heading
    whose sourced IOC is earlier (famref.fixwave.early_operator_rows)."""
    from famref.fixwave import early_operator_rows

    return early_operator_rows(model.books)


_HEDGE = re.compile(r"\b(not|cannot|expected|unconfirmed|if|would)\b", re.I)


def _first_country(basis: str, designer_set: set[str]) -> str | None:
    """The words around a plain "first delivery" (or "first service entry") of a basis that name
    another country: a few words before it, the rest of its clause after it (up to 100 characters).
    A window with a negation or a hedge next to the phrase does not count ("not taken as the first
    delivery", "first deliveries expected 1989")."""
    from famref.codes import COUNTRY_CODES

    text = basis or ""
    for mm in re.finditer(r"\bfirst (?:deliver(?:y|ies)|service entry)\b", text, re.I):
        raw = text[max(0, mm.start() - 30):mm.start()]
        if mm.start() > 30 and not text[mm.start() - 31].isspace() and " " in raw:
            raw = raw.split(" ", 1)[1]  # from a word start
        before = raw.split(";")[-1].split(". ")[-1]
        after = text[mm.end():mm.end() + 100].split(";")[0]
        if _HEDGE.search(before[-20:]) or _HEDGE.search(after[:25]):
            continue
        window = before + mm.group(0) + after
        words = {w.lower() for w in re.findall(r"[A-Za-z]+", window)}
        found = {code for name, code in COUNTRY_CODES.items() if re.search(rf"\b{re.escape(name)}\b", window)}
        found |= {code for w, code in _DEMONYMS.items() if w in words}
        if found - designer_set:
            return window.strip()
    return None


def own_use_candidates(model: Round2) -> list[dict]:
    """Designer rows that carry the designer's code but whose basis says the first delivery went to
    another country, or that have an earlier-dated operator row: candidates for a later split_own."""
    from famref.research import workbook_numbers

    nums = workbook_numbers(model.books)
    out = []
    for tab, b in model.books.items():
        for g in b.glossary:
            prows = b.pages[g.sheet_name]
            for head, h in enumerate(prows):
                if not h.heading:
                    continue
                own = designer_codes(model.by_design.get(h.designation, g.designer))
                for i in _block(prows, head):
                    d = prows[i]
                    if not (d.designer and d.operator and d.operator in own and d.sources != PENDING):
                        continue
                    reasons = []
                    clause = _first_country(d.date_basis, own)
                    if clause:
                        reasons.append(("basis names another first country", clause))
                    if isinstance(d.ioc, int):
                        early = sorted((o.ioc, o.operator or o.operator_country) for o in
                                       (prows[j] for j in _block(prows, head))
                                       if not o.designer and isinstance(o.ioc, int) and o.ioc < d.ioc and o.sources
                                       and o.sources not in (PENDING, OWN_PENDING) and o.operator not in own)
                        if early:
                            reasons.append(("earlier operator row", f"{early[0][1]} {early[0][0]}"))
                    for reason, evidence in reasons:
                        out.append({"category": tab, "workbook": nums[tab], "sheet": g.sheet_name, "page_row": i + 2,
                                    "designation": h.designation, "designer_code": d.operator, "designer_ioc": d.ioc,
                                    "reason": reason, "evidence": evidence})
    return out


NEXT_QUEUE_COLUMNS = ["kind", "category", "family", "designation", "country", "stores", "workbook", "sheet",
                      "page_row", "field", "value", "question"]


def next_queue3(model: Round2, notes_path=QUEUE_NOTES) -> list[dict]:
    """research/queue_next.tsv after round 3: the controller's notes (research/round3/queue_notes.tsv:
    kind, family, designation, country, question), placed on their rows as they stand after round 3;
    the own-use candidates (ruling 31: split candidates for a later round); the local designations of
    applied designer lines (column D candidates); designer rows round 3 left "research pending"."""
    from famref.research import DESIGNER_KINDS, workbook_numbers

    nums = workbook_numbers(model.books)
    family = {(t, g.sheet_name): g.family for t, b in model.books.items() for g in b.glossary}
    out = []
    n = model.round
    r3 = "ruling" if n == 3 else "round-3 ruling"  # round 3's rulings carry over

    def line(kind, tab, sheet, i, field="", value="", question="", country=None):
        p = model.books[tab].pages[sheet][i]
        return {"kind": kind, "category": tab, "family": family[(tab, sheet)], "designation": p.designation,
                "country": country if country is not None else p.operator_country, "stores": p.stores,
                "workbook": nums[tab], "sheet": sheet, "page_row": i + 2, "field": field, "value": value,
                "question": question}

    def find(fam, designation, country, kind):
        """(tab, sheet, row index): the designer row for a designer_dates note, else the row of that
        country under the heading (or the designer row)."""
        for tab, b in model.books.items():
            for g in b.glossary:
                if g.family != fam:
                    continue
                prows = b.pages[g.sheet_name]
                for head, h in enumerate(prows):
                    if h.heading and h.designation == designation:
                        blk = list(_block(prows, head))
                        hit = [] if kind == "designer_dates" else [
                            i for i in blk if prows[i].operator_country == country and not prows[i].designer]
                        hit = hit or [i for i in blk if prows[i].designer] or [head]
                        return tab, g.sheet_name, hit[0]
        raise ValueError(f"queue note: no heading {designation!r} on the {fam!r} page")

    if notes_path and Path(notes_path).exists():
        with open(notes_path, encoding="utf-8", newline="") as f:
            for rec in csv.DictReader(f, delimiter="\t"):
                rec = {k: (v or "").strip() for k, v in rec.items() if k}
                tab, sheet, i = find(rec["family"], rec["designation"], rec["country"], rec["kind"])
                out.append(line(rec["kind"], tab, sheet, i, question=rec["question"], country=rec["country"]))
    seen = set()
    for c in own_use_candidates(model):
        if (c["category"], c["sheet"], c["designation"]) in seen:
            continue
        seen.add((c["category"], c["sheet"], c["designation"]))
        reasons = "; ".join(f"{x['reason']}: {x['evidence']}" for x in own_use_candidates(model)
                            if (x["category"], x["sheet"], x["designation"]) == (c["category"], c["sheet"], c["designation"]))
        out.append(line("own_use", c["category"], c["sheet"], c["page_row"] - 2, question=(
            f"Split candidate ({r3} 1): did the designer's own forces adopt the {c['designation']} later than the "
            f"first delivery anywhere? The designer row carries {c['designer_code']} with IOC {c['designer_ioc']} ("
            f"{reasons}). Not split in round {n}.")))
    live = dict(model.stages)["live"].books
    for tab, b in model.books.items():
        for sheet, prows in b.pages.items():
            before = {(p.designation, p.operator) for p in live[tab].pages[sheet] if p.sources == PENDING}
            for i, p in enumerate(prows):
                if p.sources == PENDING and (p.designation, p.operator) not in before:
                    out.append(line("designer_dates", tab, sheet, i, question=(
                        f"First delivery (to anyone) of the {p.designation}: the designer row ({p.operator_country}) "
                        f"is research pending since round {n} moved the other rows off its heading.")))
    for res in model.accepted:
        local = (res.get("local_designation") or "").strip()
        if res["kind"] not in DESIGNER_KINDS or not local:
            continue
        for tab, b in model.books.items():
            for g in b.glossary:
                if g.family != res["family"]:
                    continue
                for i, p in enumerate(b.pages[g.sheet_name]):
                    # The designer row the line filled: its sources (from round 4 on, sources carried after them).
                    filled = p.sources == res["sources"] or (n >= 4 and (p.sources or "").startswith(res["sources"]))
                    if (p.designer and not p.heading and p.designation == res["designation"] != local
                            and filled and p.local_designation != local):
                        q = line("local_designation", tab, g.sheet_name, i, "local_designation", local,
                                 "Check this local designation from the designer line before it goes to column D "
                                 f"of the designer row ({r3} 4). (Not written in round {n}.)")
                        if q not in out:
                            out.append(q)
    return out


def master_mismatches(model: Round2) -> list[str]:
    """Round 5 (ruling 12): page rows backed by a master row (the row a master row is, in that row's
    country) whose IOC, FOC or first test differ from the live master row's, as report lines."""
    from famref.research import workbook_numbers
    from famref.round2 import _country_codes

    nums = workbook_numbers(model.books)
    store_of = {(r.tab, r.row): r.store for r in model.rows if not r.heading}
    master = {r.store: r for r in model.master if r.store}

    def years(*values):
        return "/".join("none" if v in (None, "") else str(v) for v in values)

    out = []
    for tab, book in model.books.items():
        for sheet, prows in book.pages.items():
            for i, p in enumerate(prows):
                r = master.get(store_of.get(p.from_row)) if p.from_row and not p.heading else None
                if r is None or not (p.designer or _country_codes(r.country) & _row_codes(p)):
                    continue
                if (p.ioc, p.foc, p.first_test) != (r.ioc, r.foc, r.first_test):
                    out.append(f"workbook {nums[tab]} / {sheet} row {i + 2} ({p.designation}, {r.store}): page "
                               f"{years(p.ioc, p.foc, p.first_test)}, master {years(r.ioc, r.foc, r.first_test)}")
    return out


def _write_tsv(path, columns, rows) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(columns)
        w.writerows([r[c] for c in columns] for r in rows)


def write_reports(model: Round2, root: Path = ROOT, number: int = 3) -> dict:
    """research/roundN/early_ioc.tsv, research/roundN/own_use_candidates.tsv, research/queue_next.tsv
    (with research/roundN/queue_notes.tsv)."""
    folder = root / "research" / f"round{number}"
    paths = {"early": folder / "early_ioc.tsv", "own_use": folder / "own_use_candidates.tsv",
             "queue": root / "research" / "queue_next.tsv"}
    early, own, queue = early_ioc(model), own_use_candidates(model), next_queue3(model, folder / "queue_notes.tsv")
    _write_tsv(paths["early"], EARLY_COLUMNS, early)
    _write_tsv(paths["own_use"], OWN_USE_COLUMNS, own)
    _write_tsv(paths["queue"], NEXT_QUEUE_COLUMNS, queue)
    return {k: (paths[k], n) for k, n in (("early", len(early)), ("own_use", len(own)), ("queue", len(queue)))}


# --- CLI --------------------------------------------------------------------------------------
def main(argv: list[str], root: Path = ROOT, out: Path = OUT, spec: Spec = SPEC, build=None) -> int:
    """`python3 -m famref.round<N> build …`: the edit files, SUMMARY.md and, with --reports, the
    reports. spec and build: the round's (round 3 by default)."""
    from famref.round3_summary import summary_markdown

    build = build or build_round3
    folder = root / "research" / f"round{spec.number}"
    if not argv or argv[0] != "build":
        print(f"usage: python3 -m famref.round{spec.number} build [results.tsv ...] [--corrections PATH] [--out DIR] "
              "[--reports]", file=sys.stderr)
        return 2
    args = argv[1:]
    corrections = folder / "corrections.tsv"
    reports = "--reports" in args
    if reports:
        args.remove("--reports")
    if "--corrections" in args:
        k = args.index("--corrections")
        corrections = Path(args[k + 1])
        del args[k:k + 2]
    if "--out" in args:
        k = args.index("--out")
        out = Path(args[k + 1])
        del args[k:k + 2]
    results = [Path(a) for a in args]
    model = build(root, results=results, corrections_path=corrections, drops_path=folder / "drop.tsv",
                  decisions_path=folder / "decisions.tsv")
    wave = round3_outputs(model, spec.revisions)
    if wave.problems:
        print("\n".join(wave.problems), file=sys.stderr)
        raise SystemExit(f"{len(wave.problems)} problems; nothing written")
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.json"):
        old.unlink()
    for name, updates in wave.files.items():
        (out / name).write_text(json.dumps(updates, ensure_ascii=False), encoding="utf-8")
    (out / "SUMMARY.md").write_text(summary_markdown(model, wave, spec), encoding="utf-8")
    for name, updates in wave.files.items():
        print(f"{name}: {len(updates)} updates, {sum(len(u) for u in updates)} edits")
    print(f"results: {len(model.accepted)} applied, {len(model.rejected)} not applied, {len(model.dropped)} dropped "
          f"or compared; corrections: {sum(o == 'applied' for o, _ in model.corrections)} applied, "
          f"{sum(o == 'rejected' for o, _ in model.corrections)} rejected")
    if spec.number >= 5:
        print(f"page rows against their live master rows: {len(master_mismatches(model))} mismatches")
    if reports:
        for key, (path, n) in write_reports(model, root, spec.number).items():
            print(f"{path.relative_to(root)}: {n} lines")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
