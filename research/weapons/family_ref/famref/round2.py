"""Round 2: the owner's phase-A decisions, round-2 research results and explicit corrections, as
edits from the live state after the final fix wave (famref.replay.replay_fixwave).

The round-2 model is rebuilt the way the fix wave built its model: the current data and rules
(the phase-A decisions are data: designers.tsv, designation_designers.tsv, designer_moves.tsv,
family_overrides.tsv, designation_aliases.tsv, hidden_no_page.tsv), every result accepted so far
re-applied, then the round-2 results, then research/round2/corrections.tsv. Every edit is a diff
from the live state after the fix wave. Nothing here is sent.

    python3 -m famref.round2 build [results.tsv ...] [--corrections PATH] [--out DIR]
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

from famref.codes import SOVIET_UNION_RUSSIA, code_for, format_codes
from famref.families import ROOT, data_dir, load_designers, real_country
from famref.pages import CODE_COUNTRY, CONFIDENCE_LEVELS, HIDDEN_PREFIX, PENDING, PageRow, designer_codes, page_cells

ROUND2 = ROOT / "research" / "round2"
OUT = ROOT / "out" / "round2"
CORRECTIONS = ROUND2 / "corrections.tsv"
DROPS = ROUND2 / "drop.tsv"            # result lines to skip, or only to compare with the live rows
DECISIONS = ROUND2 / "decisions.tsv"   # decision titles, and the result lines each decision covers
DROP_COLUMNS = ["file", "designation", "operator_code", "mode", "reason"]
DROP_MODES = ("drop", "compare")
CORRECTION_COLUMNS = ["action", "workbook", "sheet", "heading", "operator_code", "field", "value", "source", "note"]
ACTIONS = ("set", "move_row", "merge")
# set: page field -> master field (None: the page only; the master has no such column)
SET_FIELDS = {"ioc": "ioc", "foc": "foc", "first_test": "first_test", "confidence": None,
              "date_basis": "date_basis", "sources": "date_sources",
              "add_source": "date_sources",  # one more source, in the cell's own separator (ruling 24)
              "local_designation": None,
              "master_date_basis": "date_basis",  # the master row's Date basis only; the page row keeps its own
              "designer_used": None}       # "no": the designer row loses its code (and G its designer code)
YEAR_FIELDS = ("ioc", "foc", "first_test")
DESIGNER_USED = re.compile(r"designer used:\s*(yes|no)\b", re.I)
PENDING_NOTE = " Designer dates: research pending."
# The live revisions the round-2 files are diffs from (after the fix wave; brief and ledger).
LIVE_REVISIONS = {"master": 225, "01": 24, "02": 24, "03": 20, "04": 7, "05": 11, "06": 4, "07": 12,
                  "08": 20, "09": 5, "10": 5}


class Rejected(ValueError):
    """A result or correction line that cannot be applied; the build goes on without it."""


# --- the model --------------------------------------------------------------------------------
@dataclasses.dataclass
class Snapshot:
    books: dict
    master: list


@dataclasses.dataclass
class Round2:
    fw: object                  # famref.replay.FixwaveReplay: the live state the edits start from
    root: Path
    stage: str | None           # data stage (None: data/; FIXWAVE: the fix wave's frozen data)
    rows: list                  # rev-203 master rows (page positions)
    books: dict                 # tab -> CategoryBook: the pages and Glossaries after round 2
    master: list                # the live master rows (fix-wave positions) with round-2 values
    by_design: dict             # designation -> designer
    prior: list                 # results accepted before round 2 (sent batches, fix wave)
    base_codes: dict            # store -> G codes from the evidence (no research results)
    check_rows: list            # rows for check_books: rev 203 with the round-2 values of master-backed page rows
    exempt_hidden: dict         # hidden-sheet store -> why its row is not on a page as it was (data, merges, sets)
    accepted: list = dataclasses.field(default_factory=list)    # round-2 result lines applied (kind as applied)
    rejected: list = dataclasses.field(default_factory=list)    # (file, line, reason): result lines not applied
    dropped: list = dataclasses.field(default_factory=list)     # drop.tsv matches: line, mode, reason (compare: differences)
    corrections: list = dataclasses.field(default_factory=list)  # (outcome, text) per corrections.tsv line
    log: dict = dataclasses.field(default_factory=lambda: defaultdict(list))  # step -> what each decision did
    stages: list = dataclasses.field(default_factory=list)      # [(step, Snapshot)]: live, decisions, results, corrections
    steps: list = dataclasses.field(default_factory=list)       # one per applied line: kind, label, decision, snapshot
    swept: list = dataclasses.field(default_factory=list)       # pending moved rows the last result line filled
    exports: list = dataclasses.field(default_factory=list)     # designer rows set to "designer used: no" in round 2
    removed_codes: list = dataclasses.field(default_factory=list)  # G codes those take out (store, code, heading, decision)
    own_exempt: set = dataclasses.field(default_factory=set)    # from_row keys whose own code left the page on purpose
    titles: dict = dataclasses.field(default_factory=dict)      # decision -> title (decisions.tsv)
    tags: dict = dataclasses.field(default_factory=dict)        # (file, designation, code) -> decision
    inputs: dict = dataclasses.field(default_factory=dict)      # what the build read
    round: int = 2              # round 3 (famref.round3) adds its own rules: codes follow moved and deleted rows
    code_changes: list = dataclasses.field(default_factory=list)  # round 3: (add|remove, store, code, why) for G
    splits: set = dataclasses.field(default_factory=set)        # round 3: (tab, sheet, heading, code) split_own split


def _clip(v, n=70):
    text = v if isinstance(v, str) else v
    if isinstance(text, str):
        text = text.replace("\n", " ")
        return text if len(text) <= n else text[:n - 1] + "…"
    return text


def _year(text):
    text = (text or "").strip() if isinstance(text, str) else text
    if isinstance(text, int) or text is None:
        return text
    return int(text) if re.fullmatch(r"\d{4}", text) else (text or None)


def _with_codes(master, codes):
    return [r if r.heading or not r.store else dataclasses.replace(r, operators=codes.get(r.store) or None)
            for r in master]


def _country_codes(name) -> set[str]:
    """Operator codes a country name stands for (Soviet Union / Russia: SUN and RUS)."""
    if not name:
        return set()
    if real_country(name) == SOVIET_UNION_RUSSIA or name in ("Soviet Union", "Russia"):
        return {"SUN", "RUS"}
    try:
        return {code_for(name)}
    except KeyError:
        return set()


def _row_codes(p: PageRow) -> set[str]:
    return {p.operator} if p.operator else _country_codes(p.operator_country)


def _snapshot(books, master) -> Snapshot:
    return Snapshot(copy.deepcopy(books), list(master))


def build_round2(root: Path = ROOT, fw=None, results=(), corrections_path=CORRECTIONS, stage: str | None = None,
                 drops_path=DROPS, decisions_path=DECISIONS) -> Round2:
    """The round-2 model: phase-A decisions (data), then the round-2 results files (less the lines
    drop.tsv names), then the corrections file. stage: build from a frozen data stage (FIXWAVE gives
    the live state itself: no decisions)."""
    from famref.fixwave import FIXWAVE_RESULTS, master_codes
    from famref.load import load_master
    from famref.pages import build_all, glossary_from_pages
    from famref.replay import SENT_BATCHES, batch_results, replay_fixwave
    from famref.research import apply_to_model, split_results
    from famref.verify import load_hidden_no_page

    fw = fw or replay_fixwave(root)
    data = data_dir(root, stage=stage)
    rows, books = build_all(root, stage=stage)
    live212 = load_master(root / "input" / "master_rev212.xlsx")
    by_design = load_designers(data / "designation_designers.tsv")
    prior: list[dict] = []
    for _batch, chunks in SENT_BATCHES + (("fixwave", FIXWAVE_RESULTS),):
        acc, rej = split_results(batch_results(root, chunks))
        if rej and _batch == "fixwave":
            raise ValueError(f"fix-wave results rejected: {rej}")
        apply_to_model(acc, books, rows, live212, by_design)
        prior += acc
    glossary_from_pages(books)
    base = {store: set(filter(None, c.split(", "))) for store, c in master_codes(root, (), stage=stage).items()}
    model = Round2(fw, root, stage, rows, books, list(fw.live), by_design, prior, base, list(rows),
                   load_hidden_no_page(data / "hidden_no_page.tsv"))
    model.stages.append(("live", Snapshot(fw.books, fw.live)))
    model.inputs = {"results": [str(p) for p in results], "corrections": None, "drops": None, "decisions": None}
    if decisions_path and Path(decisions_path).exists():
        model.inputs["decisions"] = str(decisions_path)
        model.titles, model.tags = load_decisions(decisions_path)
    drops = []
    if drops_path and Path(drops_path).exists():
        model.inputs["drops"] = str(drops_path)
        drops = load_drops(drops_path)
    # Phase A: the decisions in the data, and the designer moves on the master.
    apply_designer_moves(model, data)
    refresh(model)
    model.stages.append(("decisions", _snapshot(model.books, model.master)))
    # Round-2 results.
    apply_results(model, results, drops)
    model.stages.append(("results", _snapshot(model.books, model.master)))
    # Corrections.
    if corrections_path and Path(corrections_path).exists():
        model.inputs["corrections"] = str(corrections_path)
        model.corrections = apply_corrections(model, load_corrections(corrections_path))
    model.stages.append(("corrections", _snapshot(model.books, model.master)))
    return model


def refresh(model: Round2) -> None:
    """Glossary Operators = the page union; master G = the evidence codes, the codes of the result
    lines that name master rows, less the designer codes that "designer used: no" takes out."""
    from famref.fixwave import research_codes
    from famref.pages import glossary_from_pages

    glossary_from_pages(model.books)
    codes = {store: set(c) for store, c in model.base_codes.items()}
    for store, extra in research_codes(model.prior + _with_stores(model.accepted)).items():
        codes.setdefault(store, set()).update(extra)
    removed = []
    for x in model.exports:
        prows = model.books[x["tab"]].pages[x["sheet"]]
        for store in x["stores"]:
            for code in sorted(codes.get(store, set()) & x["codes"]):
                if _other_own_row(prows, x["heading"], code):
                    continue
                codes[store].discard(code)
                if not any((r["store"], r["code"]) == (store, code) for r in removed):
                    removed.append({"store": store, "code": code, "heading": x["heading"], "sheet": x["sheet"],
                                    "decision": x.get("decision", "")})
    model.removed_codes = removed
    for op, store, code, _why in model.code_changes:  # round 3: codes that follow moved or deleted rows
        if op == "add":
            codes.setdefault(store, set()).add(code)
        else:
            codes.get(store, set()).discard(code)
    model.master = _with_codes(model.master, {s: format_codes(c) for s, c in codes.items()})


def _other_own_row(prows, heading, code) -> bool:
    """A sourced operator row (not the designer row, not pending) with this code under the heading."""
    head = next((i for i, p in enumerate(prows) if p.heading and p.designation == heading), None)
    if head is None:
        return False
    return any(prows[i].operator == code and not prows[i].designer and prows[i].sources
               and prows[i].sources != PENDING for i in _block(prows, head))


def _step(model: Round2, kind: str, label: str, decision: str) -> None:
    refresh(model)
    model.steps.append({"kind": kind, "label": label, "decision": decision, "swept": model.swept,
                        "snapshot": _snapshot(model.books, model.master)})
    model.swept = []


def load_decisions(path) -> tuple[dict, dict]:
    """research/round2/decisions.tsv (decision, title, file, designation, operator_code): a line with a
    title names a decision; a line with a file tags that result line with the decision."""
    titles, tags = {}, {}
    with open(path, encoding="utf-8", newline="") as f:
        for rec in csv.DictReader(f, delimiter="\t"):
            rec = {k: (v or "").strip() for k, v in rec.items() if k}
            if rec.get("title"):
                titles[rec["decision"]] = rec["title"]
            if rec.get("file"):
                tags[(rec["file"], rec.get("designation", ""), rec.get("operator_code", ""))] = rec["decision"]
    return titles, tags


def load_drops(path) -> list[dict]:
    """research/round2/drop.tsv: result lines to skip (mode drop) or to compare with the live
    designer row and leave alone (mode compare)."""
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        missing = [c for c in DROP_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{path}: missing columns {missing}")
        out = [{k: (v or "").strip() for k, v in rec.items() if k} for rec in reader]
    for d in out:
        if d["mode"] not in DROP_MODES:
            raise ValueError(f"{path}: mode {d['mode']!r} is not drop or compare")
    return out


def _with_stores(results) -> list[dict]:
    """Result lines that name master rows (G codes come only from those)."""
    return [r for r in results if (r.get("stores") or "").strip()]


# --- phase A: designer moves ------------------------------------------------------------------
_HIDDEN_PROVENANCE = re.compile(r"^hidden sheet, from .+? row \d+(?:; ?|\n|$)")


def apply_designer_moves(model: Round2, data: Path) -> None:
    """data/designer_moves.tsv: the master row goes to its designer country and takes the dates,
    date sources (without the hidden-sheet provenance) and date basis of the designer's row on the
    page, which is the hidden sheet's copy (designer_copy). The old country keeps its own row on
    the page as an operator row (its research must be sourced); the note says so."""
    from famref.edits import load_designer_moves

    by_store = {r.store: i for i, r in enumerate(model.master) if r.store}
    for m in load_designer_moves(data / "designer_moves.tsv"):
        i = by_store[m["store"]]
        r = model.master[i]
        if real_country(r.country) != real_country(m["old_country"]):
            raise ValueError(f"{m['store']}: live country {r.country!r}, the move says {m['old_country']!r}")
        copies = [(tab, sheet, p) for tab, b in model.books.items() for sheet, prs in b.pages.items()
                  for p in prs if not p.heading and p.from_row is None and p.stores == m["designer_copy"]]
        if len(copies) != 1 or not copies[0][2].designer:
            raise ValueError(f"{m['store']}: designer copy {m['designer_copy']!r} is not one designer row on a page")
        tab, sheet, d = copies[0]
        old = next(r203 for r203 in model.rows if r203.store == m["store"] and not r203.heading)
        own = next(p for p in model.books[tab].pages[sheet] if p.from_row == (old.tab, old.row))
        if not (old.date_sources or "").strip():
            raise ValueError(f"{m['store']}: {m['old_country']}'s values are not sourced; its row cannot stay")
        if own.designer:
            raise ValueError(f"{m['store']}: {m['old_country']}'s row is still the designer row")
        note = (f"Moved to {m['new_country']} {m['date']} (designer: {m['maker']}); "
                f"{m['old_country']}'s dates are on its operator row.")
        sources = _HIDDEN_PROVENANCE.sub("", d.sources or "").strip() or None
        model.master[i] = dataclasses.replace(
            r, country=m["new_country"], first_test=d.first_test, ioc=d.ioc, foc=d.foc, date_sources=sources,
            date_basis=d.date_basis or None, notes=f"{r.notes} {note}" if r.notes else note)
        model.log["decisions"].append(
            f"{r.tab} row {r.row} ({r.store}): {m['old_country']} -> {m['new_country']}; dates "
            f"{d.first_test}/{d.ioc}/{d.foc} (first test/IOC/FOC) from the designer row {d.stores} on "
            f"{tab} / {sheet}; {m['old_country']}'s row stays an operator row ({old.ioc}). {m['reason']}")


# --- round-2 results --------------------------------------------------------------------------
def round2_kind(res: dict) -> str:
    """Round 2's rule for designer rows: the designer gets an Operators code only if the result
    says "designer used: yes"; otherwise the line fills the designer row as an export."""
    if res.get("kind") == "designer_dates":
        m = DESIGNER_USED.search(res.get("date_basis") or "")
        return "designer_dates" if m and m.group(1).lower() == "yes" else "designer_export"
    return res.get("kind") or ""


def split_round2(results) -> tuple[list[dict], list[tuple[dict, str]]]:
    """(accepted, rejected): research.split_results with the round-2 kinds; designer lines may
    name no stores (a heading with SIPRI rows only); check lines go to the controller."""
    from famref.research import DESIGNER_KINDS, split_results

    accepted, rejected = [], []
    for res in results:
        res = dict(res, kind=round2_kind(res))
        if res["kind"] == "check":
            rejected.append((res, "a check answer: the controller turns it into corrections.tsv lines"))
            continue
        stores = (res.get("stores") or "").strip()
        probe = dict(res, stores=stores or ("(heading)" if res["kind"] in DESIGNER_KINDS else ""))
        acc, rej = split_results([probe])
        if rej:
            why = rej[0][1]
            if why == "no stores":
                why = "no stores: an operators line names the master rows it adds its code to (write its values as corrections)"
            rejected.append((res, why))
        else:
            accepted.append(dict(acc[0], stores=stores))
    return accepted, rejected


def apply_results(model: Round2, paths, drops=()) -> None:
    from famref.research import DESIGNER_KINDS, STORE_SEP, load_results

    for path in paths:
        name = Path(path).name
        lines = load_results([path])
        for res in lines:
            hit = next((d for d in drops if (d["file"], d["designation"], d["operator_code"]) == (
                name, res.get("designation", ""), res.get("operator_code", ""))), None)
            if hit:
                model.dropped.append(dict(hit, line=res, differences=_compare(model, res) if hit["mode"] == "compare" else ""))
        lines = [r for r in lines if not any((d["file"], d["designation"], d["operator_code"]) == (
            name, r.get("designation", ""), r.get("operator_code", "")) for d in drops)]
        accepted, rejected = split_round2(lines)
        model.rejected += [(str(path), res, why) for res, why in rejected]
        for res in accepted:
            label = f"{name}: {res['kind']} {res['family']} / {res['designation']} {res['operator_code']}"
            decision = res.get("decision") or model.tags.get((name, res["designation"], res["operator_code"]), "")
            before = (copy.deepcopy(model.books), list(model.master), list(model.check_rows), list(model.exports),
                      set(model.own_exempt), list(model.prior))
            try:
                stores = [s for s in res["stores"].split(STORE_SEP) if s]
                notes = [(_master_by_store(model, s).notes or "") for s in stores]
                if res["kind"] not in DESIGNER_KINDS or (stores and all(n.endswith(PENDING_NOTE) for n in notes)):
                    what = _apply_planned(model, res, decision)
                else:
                    what = _update_designer_row(model, res, decision)
            except (Rejected, ValueError, KeyError) as e:
                (model.books, model.master, model.check_rows, model.exports, model.own_exempt,
                 model.prior) = before
                model.rejected.append((str(path), res, str(e).strip("'\"")))
                continue
            model.accepted.append(res)
            model.log["results"].append(f"{label}: {what}")
            _step(model, "result", f"{label}: {what}", decision)


def _designer_target(model: Round2, res: dict):
    """(tab, sheet, heading index, designer row index, designer country) for a designer line."""
    tab, sheet, head = _locate_heading(model, res)
    prows = model.books[tab].pages[sheet]
    blk = _block(prows, head)
    target = next((i for i in blk if prows[i].sources == PENDING), None)
    if target is None and model.round >= 5 and (res.get("stores") or "").strip():
        # Round 5 (cleanup ruling 3): under a heading with several designer rows, a line that names
        # a store fills that store's own designer row (round 3 filled the first one).
        named = {s.strip() for s in res["stores"].split(",") if s.strip()} | {res["stores"].strip()}
        own = {(r.tab, r.row) for r in model.rows if not r.heading and r.store in named}
        target = next((i for i in blk if prows[i].designer and prows[i].from_row in own), None)
    if target is None:
        target = next((i for i in blk if prows[i].designer), None)
    if target is None:
        raise Rejected(f"no designer row under {prows[head].designation!r} on {tab} / {sheet}")
    g = next(g for g in model.books[tab].glossary if g.sheet_name == sheet)
    return tab, sheet, head, target, model.by_design.get(prows[head].designation, g.designer)


def _compare(model: Round2, res: dict) -> str:
    """How a designer line differs from the live designer row (nothing is changed)."""
    try:
        tab, sheet, _head, target, _d = _designer_target(model, res)
    except (Rejected, ValueError, KeyError) as e:
        return f"cannot compare: {e}"
    p = model.books[tab].pages[sheet][target]
    pairs = (("IOC", p.ioc, _year(res.get("ioc"))), ("FOC", p.foc, _year(res.get("foc"))),
             ("first test", p.first_test, _year(res.get("first_test"))),
             ("confidence", p.confidence, (res.get("confidence") or "").title()),
             ("date basis", p.date_basis or "", res.get("date_basis") or ""),
             ("sources", p.sources or "", res.get("sources") or ""))
    diff = [f"{label} {a!r} -> {b!r}" if label not in ("date basis", "sources") else f"{label} differ"
            for label, a, b in pairs if a != b]
    return "; ".join(diff) if diff else "equal"


def _master_by_store(model, store):
    for r in model.master:
        if r.store == store:
            return r
    raise Rejected(f"store {store!r} is not in the live master")


def _apply_planned(model: Round2, res: dict, decision: str = "") -> str:
    """Pending moved rows and operator lines: the round-1 machinery (research.plan_research),
    unchanged; then a designer fill also fills the other pending moved rows under its heading.
    G is recomputed (refresh) from the accepted lines."""
    from famref.replay import apply_master_writes
    from famref.research import DESIGNER_KINDS, STORE_SEP, apply_to_model, plan_research, research_edits

    plan = plan_research([res], model.books, model.rows, model.master, model.by_design)
    master, _pages, _gl = research_edits([res], model.books, model.rows, model.master, model.by_design)
    apply_to_model([res], model.books, model.rows, model.master, model.by_design)
    model.master = apply_master_writes(model.master, [e for e in master if not e["topLeft"].startswith("G")])
    if plan.fills:
        tab, sheet, head, target, designer = _designer_target(model, dict(res, kind="designer_dates"))
        row = model.books[tab].pages[sheet][target]
        swept = _sweep_pending(model, tab, sheet, head, row, designer)
        stores = [s for s in res["stores"].split(STORE_SEP) if s]
        for i, mrow in enumerate(model.master):  # one sentence form for round 2 (titles for non-URL sources)
            if mrow.store in stores:
                model.master[i] = dataclasses.replace(mrow, notes=_designer_note(mrow.notes, row.sources))
        res["stores"] = STORE_SEP.join(dict.fromkeys(stores + swept))
        if res["kind"] == "designer_export":
            _export(model, tab, sheet, head, designer, res["stores"].split(STORE_SEP), None, decision)
        more = f"; also the pending moved rows {', '.join(swept)}" if swept else ""
        return f"filled the pending designer row under {model.books[tab].pages[sheet][head].designation}; master rows {', '.join(stores)}{more}"
    if plan.inserts:
        (tab, sheet, pos), prs = next(iter(plan.inserts.items()))
        return f"new row under {prs[0].designation} on {tab} / {sheet}"
    if res["kind"] in DESIGNER_KINDS:
        return "no page change"
    return "already on its heading (master G only)"


def _sweep_pending(model: Round2, tab, sheet, head, row: PageRow, designer) -> list[str]:
    """Moved master rows under the heading still "research pending" whose country is the
    designer's take the designer row's dates (the designer row is the heading's, so all of them)."""
    prows = model.books[tab].pages[sheet]
    keys = {prows[i].from_row for i in _block(prows, head) if prows[i].from_row}
    stores = {r.store for r in model.rows if not r.heading and (r.tab, r.row) in keys}
    out = []
    for i, m in enumerate(model.master):
        if m.store in stores and (m.notes or "").endswith(PENDING_NOTE) and _country_codes(m.country) & designer_codes(designer):
            model.master[i] = dataclasses.replace(
                m, first_test=row.first_test, ioc=row.ioc, foc=row.foc, date_sources=row.sources or None,
                date_basis=row.date_basis or None, notes=_designer_note(m.notes, row.sources))
            out.append(m.store)
    model.swept += out
    return out


def short_sources(sources: str) -> str:
    """research.short_sources for round 2: URL host names; a source that is not a URL by its title
    (the text before a parenthesis or comma, at most 40 characters)."""
    from urllib.parse import urlparse

    parts = []
    for piece in re.split(r"\s*;\s*|\n", sources or ""):
        piece = piece.strip()
        if not piece:
            continue
        if re.match(r"https?://", piece):
            short = re.sub(r"^www\.", "", urlparse(piece).netloc)
        else:
            short = re.split(r"\s*[(,]", piece, maxsplit=1)[0][:40].rstrip() or piece[:40].rstrip()
        if short not in parts:
            parts.append(short)
    return "; ".join(parts)


def _designer_note(notes, sources):
    """The master note's last sentence "Designer dates: <hosts>." (or the pending one) for these sources."""
    if not notes:
        return notes
    if notes.endswith(PENDING_NOTE):
        return notes[:-len(PENDING_NOTE)] + f" Designer dates: {short_sources(sources or '')}."
    k = notes.rfind(" Designer dates: ")
    if k < 0 or "\n" in notes[k:]:
        return notes
    return notes[:k] + f" Designer dates: {short_sources(sources or '')}."


def _export(model: Round2, tab, sheet, head, designer, stores, from_row, decision) -> None:
    """A designer row set to "designer used: no": its designer code leaves the G of these master rows
    (refresh), and its own master row's own code is no longer expected on the page."""
    prows = model.books[tab].pages[sheet]
    model.exports.append({"tab": tab, "sheet": sheet, "heading": prows[head].designation,
                          "codes": designer_codes(designer), "stores": [s for s in stores if s],
                          "decision": decision})
    if from_row:
        model.own_exempt.add(from_row)


def _locate_heading(model: Round2, res: dict):
    """(book tab, sheet, heading index) of the result: by its stores' page rows, else by family
    and designation (a heading with no master row)."""
    from famref.research import STORE_SEP

    stores = [s for s in res["stores"].split(STORE_SEP) if s]
    if stores:
        spots = set()
        for s in stores:
            old = next((r for r in model.rows if r.store == s and not r.heading), None)
            if old is None:
                raise Rejected(f"store {s!r} is not in the rev-203 master")
            for tab, b in model.books.items():
                for sheet, prs in b.pages.items():
                    for i, p in enumerate(prs):
                        if p.from_row == (old.tab, old.row):
                            spots.add((tab, sheet, max(j for j in range(i) if prs[j].heading)))
        if len(spots) != 1:
            raise Rejected(f"stores {res['stores']!r} are not under one heading")
        return spots.pop()
    hits = []
    for tab, b in model.books.items():
        for g in b.glossary:
            if g.family != res["family"]:
                continue
            for i, p in enumerate(b.pages[g.sheet_name]):
                if p.heading and p.designation == res["designation"]:
                    hits.append((tab, g.sheet_name, i))
    if len(hits) != 1:
        raise Rejected(f"no single heading {res['designation']!r} on the {res['family']!r} page "
                       f"({len(hits)} found); a line with no stores is placed by its heading")
    return hits[0]


def _block(prows, head) -> range:
    end = head + 1
    while end < len(prows) and not prows[end].heading:
        end += 1
    return range(head + 1, end)


def _candidates(model: Round2, prows, head, p) -> list[int]:
    """Master rows under the page row's heading whose live country is the row's (dates aside)."""
    stores = {r.store for r in model.rows if not r.heading
              and (r.tab, r.row) in {prows[i].from_row for i in _block(prows, head) if prows[i].from_row}}
    return [i for i, m in enumerate(model.master) if m.store in stores and _country_codes(m.country) & _row_codes(p)]


def _backed_or_refuse(model: Round2, prows, head, p) -> list[int]:
    """_backed, but a page row that is a master row's (from_row) or a designer row refuses when its
    country's master rows under the heading exist and none has its dates: a set would otherwise
    change the page and silently skip the master (M5). An old-country row (a moved row's own
    research, Greece on AS.11, Italy on CLDP) has no such master row: page only, as intended."""
    backed = _backed(model, prows, head, p)
    if backed or not (p.from_row or p.designer):
        return backed
    cands = _candidates(model, prows, head, p)
    if cands:
        m = model.master[cands[0]]
        raise Rejected(f"the page row and its master row {m.store} disagree (page {p.ioc}/{p.foc}/{p.first_test}, "
                       f"master {m.ioc}/{m.foc}/{m.first_test} as IOC/FOC/first test): set the dates in an order that "
                       "keeps them equal")
    return backed


def _backed(model: Round2, prows, head, p) -> list[int]:
    """Indexes of the live master rows whose values a page row shows: master rows under its
    heading whose country is the row's and whose dates are the row's (the row a master row is,
    a filled designer row of moved rows, a designer copy of a moved row)."""
    stores = {r.store for r in model.rows if not r.heading
              and (r.tab, r.row) in {prows[i].from_row for i in _block(prows, head) if prows[i].from_row}}
    out = []
    for i, m in enumerate(model.master):
        if m.store in stores and _country_codes(m.country) & _row_codes(p) and (m.ioc, m.foc, m.first_test) == (
                p.ioc, p.foc, p.first_test):
            out.append(i)
    return out


def _update_designer_row(model: Round2, res: dict, decision: str = "") -> str:
    """A designer result for a designer row that is not a pending moved row: a heading with no
    master row (SIPRI deliveries only), a master row that is the designer's own row, or a row
    already filled (a re-check). The designer row takes the result; so do the master rows it
    backs, the line's own stores (which must be the designer's) and the pending moved rows under
    the heading. Their "Designer dates" sentence follows the new sources."""
    from famref.research import DESIGNER_KINDS, STORE_SEP, _designer_fill

    tab, sheet, head, target, designer = _designer_target(model, res)
    prows = model.books[tab].pages[sheet]
    heading = prows[head].designation
    fill = _designer_fill(res["stores"] or heading, res, designer, as_sent=False)
    old = prows[target]
    backed = _backed(model, prows, head, old) if old.sources != PENDING else []
    stores = [s for s in res["stores"].split(STORE_SEP) if s]
    for s in stores:
        m = _master_by_store(model, s)
        if not (_country_codes(m.country) & designer_codes(designer)):
            raise Rejected(f"{s!r} is {m.country}'s row, not the designer's ({designer})")
        backed.append(model.master.index(m))
    new = dataclasses.replace(
        old, operator=fill["operator"], operator_country=old.operator_country if old.from_row else fill["operator_country"],
        ioc=_year(res["ioc"]), foc=_year(res["foc"]), first_test=_year(res["first_test"]),
        confidence=res["confidence"], date_basis=res["date_basis"], sources=res["sources"], designer=True)
    prows[target] = new
    if old.from_row:
        _check_override(model, old.from_row, new)
    for i in sorted(set(backed)):
        m = model.master[i]
        model.master[i] = dataclasses.replace(
            m, first_test=new.first_test, ioc=new.ioc, foc=new.foc, date_sources=res["sources"],
            date_basis=res["date_basis"] or None, notes=_designer_note(m.notes, res["sources"]) or None)
    swept = _sweep_pending(model, tab, sheet, head, new, designer)
    # The line now stands for every master row it wrote (their G takes its code if the designer
    # used it), and earlier designer lines for those rows give no code any more.
    wrote = list(dict.fromkeys(stores + [model.master[i].store for i in sorted(set(backed))] + swept))
    res["stores"] = STORE_SEP.join(wrote)
    if wrote:
        model.prior = [r for r in model.prior if not (r["kind"] in DESIGNER_KINDS
                                                      and set(r["stores"].split(STORE_SEP)) & set(wrote))]
    if res["kind"] == "designer_export":
        _export(model, tab, sheet, head, designer, wrote, old.from_row, decision)
    was = "pending" if old.sources == PENDING else f"{old.ioc}/{old.foc}"
    return (f"designer row under {heading} on {tab} / {sheet} ({was} -> {new.ioc}/{new.foc}, code "
            f"{new.operator or 'none'}); master rows {', '.join(wrote) or 'none'}")


def _check_override(model: Round2, key, p: PageRow) -> None:
    """The master row a page row IS (from_row) now carries these dates: check_books compares with them."""
    model.check_rows = [dataclasses.replace(r, ioc=p.ioc, foc=p.foc, first_test=p.first_test)
                        if (r.tab, r.row) == key else r for r in model.check_rows]


# --- corrections ------------------------------------------------------------------------------
def load_corrections(path) -> list[dict]:
    """research/round2/corrections.tsv lines (with their file line numbers)."""
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        missing = [c for c in CORRECTION_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{path}: missing columns {missing}")
        return [dict({k: (v or "").strip() for k, v in rec.items() if k}, line=n)
                for n, rec in enumerate(reader, start=2) if any((v or "").strip() for v in rec.values())]


def apply_corrections(model: Round2, lines, correct=None) -> list[tuple[str, str]]:
    """Apply each line in order; (outcome, text) per line. A line that cannot be applied is
    rejected (and changes nothing). A note starting "decision N" tags the line. correct: the
    function that applies one line (round 3 passes its own, which knows more actions)."""
    out = []
    for line in lines:
        label = (f"line {line.get('line', '?')}: {line.get('action')} {line.get('workbook')} / {line.get('sheet')} / "
                 f"{line.get('heading')} / {line.get('operator_code')}"
                 + (f" {line.get('field')}" if line.get("field") else "")
                 + (f" = {_clip(line.get('value'))!r}" if line.get("value") else ""))
        before = (copy.deepcopy(model.books), list(model.master), list(model.check_rows), dict(model.exempt_hidden),
                  list(model.exports), set(model.own_exempt), list(model.code_changes))
        try:
            what = (correct or _correct)(model, line)
        except (Rejected, ValueError, KeyError) as e:
            (model.books, model.master, model.check_rows, model.exempt_hidden, model.exports,
             model.own_exempt, model.code_changes) = before
            out.append(("rejected", f"{label}: {str(e).strip(chr(39))}"))
            continue
        out.append(("applied", f"{label}: {what}"))
        m = re.match(r"decision (\w+)", line.get("note") or "", re.I)
        _step(model, "correction", f"{label}: {what}", m.group(1) if m else "")
    model.log["corrections"] += [text for _o, text in out]
    return out


def _book_tab(model: Round2, workbook: str) -> str:
    from famref.research import workbook_numbers

    nums = workbook_numbers(model.books)
    by_num = {n: t for t, n in nums.items()}
    if workbook in by_num:
        return by_num[workbook]
    if workbook in model.books:
        return workbook
    raise Rejected(f"no workbook {workbook!r}")


def _matches(prows, head, code) -> list[int]:
    return [i for i in _block(prows, head) if prows[i].sources != PENDING and code in _row_codes(prows[i])
            and (prows[i].operator == code or not prows[i].operator)]


def _locate(model: Round2, line):
    tab = _book_tab(model, line["workbook"])
    prows = model.books[tab].pages.get(line["sheet"])
    if prows is None:
        raise Rejected(f"no sheet {line['sheet']!r} in workbook {line['workbook']}")
    head = next((i for i, p in enumerate(prows) if p.heading and p.designation == line["heading"]), None)
    if head is None:
        raise Rejected(f"no heading {line['heading']!r} on {line['sheet']}")
    code, _bar, selector = line["operator_code"].partition("|")
    if not re.fullmatch(r"[A-Z]{3}", code):
        raise Rejected(f"operator_code {line['operator_code']!r} is not a three-letter code")
    hits = _matches(prows, head, code)
    if selector == "master":  # the row that is a master row's own (from_row)
        hits = [i for i in hits if prows[i].from_row]
    elif selector.startswith("sources~") and selector[8:]:
        hits = [i for i in hits if selector[8:] in (prows[i].sources or "")]
    elif selector == "designer":  # the heading's designer row
        hits = [i for i in hits if prows[i].designer]
    elif selector == "own":  # the operator row that carries the code, not the designer row
        hits = [i for i in hits if not prows[i].designer and prows[i].operator == code]
    elif selector:
        raise Rejected(f"row selector {selector!r} is not master, designer, own or sources~<text>")
    return tab, prows, head, hits


def _correct(model: Round2, line) -> str:
    action = line.get("action")
    if action not in ACTIONS:
        raise Rejected(f"unknown action {action!r} (set, move_row or merge)")
    if not line.get("source"):
        raise Rejected("no source")
    tab, prows, head, hits = _locate(model, line)
    if action == "set":
        return _set(model, line, prows, head, hits)
    if action == "move_row":
        return _move_row(model, line, tab, prows, head, hits)
    return _merge(model, line, prows, head, hits)


def _value(field, text):
    if field in YEAR_FIELDS:
        return _year(text)
    if field == "confidence":
        if text.title() not in CONFIDENCE_LEVELS:
            raise Rejected(f"confidence {text!r} is not High, Medium or Low")
        return text.title()
    if field in ("sources", "add_source") and not text:
        raise Rejected(f"{field} cannot be blank")
    return text


def _set(model, line, prows, head, hits) -> str:
    field = line.get("field")
    if field not in SET_FIELDS:
        raise Rejected(f"field {field!r} cannot be set ({', '.join(SET_FIELDS)})")
    if len(hits) != 1:
        raise Rejected(f"{len(hits)} rows with code {line['operator_code']} under {line['heading']!r} (need one)")
    i = hits[0]
    old = prows[i]
    if field == "designer_used":
        return _set_designer_used(model, line, prows, head, i)
    if field == "master_date_basis":
        return _set_master_cell(model, line, prows, head, i, "date_basis")
    value = _value(field, line.get("value", ""))
    added = None
    if field == "add_source" and model.round >= 4 and value and value == _master_note(model, old):
        # Round 4 (ruling 28): the row's own master note goes back under the page sources, on its own
        # line, as round 3 showed it; the master keeps it in its notes, not in its Date sources.
        if (old.sources or "").endswith("\n" + value):
            return f"add_source {_clip(value)!r}: already under the sources (page only)"
        prows[i] = dataclasses.replace(old, sources=(old.sources or "") + "\n" + value)
        return f"add_source {_clip(value)!r}: the master note is under the sources again (page only)"
    # Round 3: a master row's own page row whose Sources / notes cell ends with that row's master
    # note keeps the note under the sources; the master's Date sources take the sources alone.
    suffix = _note_suffix(model, old) if model.round >= 3 and field in ("sources", "add_source") else ""
    if field == "add_source":  # appended where it is missing, then written as a sources set
        own = old.sources[:-len(suffix)] if suffix else old.sources
        added, value, field = value, _merged_sources(own, [value]), "sources"
    backed = _backed_or_refuse(model, prows, head, old) if SET_FIELDS[field] else []
    prows[i] = dataclasses.replace(old, **{field: value + suffix if field == "sources" else value})
    if old.from_row and field in YEAR_FIELDS:
        _check_override(model, old.from_row, prows[i])
    if field == "sources" and (old.sources or "").startswith(HIDDEN_PREFIX) and old.stores:
        model.exempt_hidden[old.stores] = f"its page row's sources set by corrections.tsv line {line.get('line', '?')}"
    note_sources = prows[i].sources[:-len(suffix)] if suffix else prows[i].sources
    for k in backed:
        change = {SET_FIELDS[field]: value if value != "" else None}
        if old.designer and field in YEAR_FIELDS + ("sources",):
            change["notes"] = _designer_note(model.master[k].notes, note_sources)
        model.master[k] = dataclasses.replace(model.master[k], **change)
    where = f"; master {', '.join(model.master[k].store for k in backed)}" if backed else " (page only)"
    if added is not None:
        return (f"add_source {added!r}: {'already in the sources' if value + suffix == old.sources else 'added'}"
                f"{where}")
    return f"{field} {_clip(getattr(old, field))!r} -> {_clip(value)!r}{where}"


def _master_note(model, p) -> str:
    """The master note of the master row a page row is (from_row), or ''."""
    if not p.from_row:
        return ""
    r203 = next((r for r in model.rows if (r.tab, r.row) == p.from_row), None)
    m = next((r for r in model.master if r203 is not None and r.store == r203.store), None)
    return (m.notes or "") if m is not None else ""


def _note_suffix(model, p) -> str:
    """'\n' + the master note when a master row's own page row shows it under its sources, else ''."""
    if not p.from_row:
        return ""
    r203 = next((r for r in model.rows if (r.tab, r.row) == p.from_row), None)
    m = next((r for r in model.master if r203 is not None and r.store == r203.store), None)
    if m is None or not m.notes or not (p.sources or "").endswith("\n" + m.notes):
        return ""
    return "\n" + m.notes


def _set_designer_used(model, line, prows, head, i) -> str:
    if line.get("value", "").lower() != "no":
        raise Rejected("designer_used can only be set to no (a yes needs a designer_dates result line)")
    old = prows[i]
    if not old.designer:
        raise Rejected("designer_used applies to the designer row only")
    backed = _backed_or_refuse(model, prows, head, old)
    prows[i] = dataclasses.replace(old, operator="")
    tab = next(t for t, b in model.books.items() if any(prs is prows for prs in b.pages.values()))
    g = next(g for g in model.books[tab].glossary if g.sheet_name == line["sheet"])
    designer = model.by_design.get(prows[head].designation, g.designer)
    _export(model, tab, line["sheet"], head, designer, [model.master[k].store for k in backed], old.from_row,
            (re.match(r"decision (\w+)", line.get("note") or "", re.I) or [None, ""])[1])
    return f"designer row code {old.operator!r} -> blank; designer code out of master G of {', '.join(model.master[k].store for k in backed) or 'none'}"


def _master_rows_of(model, prows, head, old) -> list[int]:
    """The live master rows a page row backs, its own master row (from_row) included."""
    backed = _backed(model, prows, head, old)
    if old.from_row:
        r203 = next(r for r in model.rows if (r.tab, r.row) == old.from_row)
        k = next(k for k, m in enumerate(model.master) if m.store == r203.store)
        backed = list(dict.fromkeys(backed + [k]))
    if not backed:
        raise Rejected("the row backs no master row")
    return backed


def _set_master_cell(model, line, prows, head, i, field) -> str:
    """One master cell of the rows the page row backs; the page is left as it is."""
    value = line.get("value", "")
    if not value:
        raise Rejected(f"master {field} cannot be blank")
    backed = _master_rows_of(model, prows, head, prows[i])
    for k in backed:
        model.master[k] = dataclasses.replace(model.master[k], **{field: value})
    return f"master {field} -> {_clip(value)!r} on {', '.join(model.master[k].store for k in backed)} (master only)"


def _heading_key(h, family):
    from famref.pages import _natural

    return (h == f"{family} (variant not stated)", _natural(h))


def _move_row(model, line, tab, prows, head, hits) -> str:
    target = line.get("value", "")
    if not target or target == line["heading"]:
        raise Rejected("move_row needs a target heading (value) other than the row's own")
    if len(hits) != 1:
        raise Rejected(f"{len(hits)} rows with code {line['operator_code']} under {line['heading']!r} (need one)")
    p = prows[hits[0]]
    if p.designer:
        th = next((i for i, q in enumerate(prows) if q.heading and q.designation == target), None)
        if th is not None and any(prows[i].designer or prows[i].sources == PENDING for i in _block(prows, th)):
            raise Rejected(f"{target!r} has its own designer row; a designer row moves only to a heading without one")
    del prows[hits[0]]
    done = [x for x in (_designer_row_kept(model, tab, line["sheet"], prows, line["heading"]),) if x]
    g = next(g for g in model.books[tab].glossary if g.sheet_name == line["sheet"])
    th = next((i for i, q in enumerate(prows) if q.heading and q.designation == target), None)
    made = th is None
    if made:
        key = _heading_key(target, g.family)
        th = next((i for i, q in enumerate(prows) if q.heading and _heading_key(q.designation, g.family) > key),
                  len(prows))
        prows.insert(th, PageRow(True, target))
    own = designer_codes(model.by_design.get(target, g.designer))
    blk = _block(prows, th)
    k = blk.start
    if not p.designer:  # a designer row goes first; an operator row after the designer rows, by code
        while k < blk.stop and (prows[k].sources == PENDING or prows[k].designer or not prows[k].operator
                                or prows[k].operator in own):
            k += 1
        while k < blk.stop and prows[k].operator and prows[k].operator <= p.operator:
            k += 1
    prows.insert(k, dataclasses.replace(p, designation=target))
    done += [x for x in (_designer_row_kept(model, tab, line["sheet"], prows, target),) if x]
    return f"row moved to {'new heading ' if made else ''}{target!r}" + "".join(f"; {x}" for x in done)


def _designer_row_kept(model: Round2, tab, sheet, prows, heading) -> str | None:
    """After a move (decision 18): a heading with rows but no designer row gets the "research
    pending" designer row of its designer country (pages._pending), right under the heading; a
    heading left with no rows, or only that placeholder, goes. Group headings get none."""
    from famref.operators import GROUP_SUFFIX
    from famref.pages import _pending

    head = next((i for i, q in enumerate(prows) if q.heading and q.designation == heading), None)
    if head is None:
        return None
    blk = _block(prows, head)
    if not any(prows[i].sources != PENDING for i in blk):
        del prows[head:blk.stop]
        return f"heading {heading!r} removed (no rows left)"
    if any(prows[i].designer or prows[i].sources == PENDING for i in blk) or heading.endswith(GROUP_SUFFIX):
        return None
    g = next(g for g in model.books[tab].glossary if g.sheet_name == sheet)
    pend = _pending(heading, model.by_design.get(heading, g.designer))
    if pend is None:
        return None
    prows.insert(head + 1, pend)
    return f"research-pending designer row ({pend.operator}) added under {heading!r}"


def _merge(model, line, prows, head, hits) -> str:
    m = re.fullmatch(r"keep=(\d{4})(?:;(.+))?", line.get("value", ""))
    if not m:
        raise Rejected("merge needs value keep=<IOC year>, or keep=<IOC year>;<text in the kept row's sources>")
    if len(hits) < 2:
        raise Rejected(f"{len(hits)} row(s) with code {line['operator_code']} under {line['heading']!r} (need two)")
    keep = [i for i in hits if prows[i].ioc == int(m.group(1)) and (not m.group(2) or m.group(2) in (prows[i].sources or ""))]
    if model.round >= 5 and len(keep) > 1 and all(prows[i] == prows[keep[0]] for i in keep):
        keep = keep[:1]  # round 5 (cleanup ruling 2): rows identical in every cell are one row; the first stays
    if len(keep) != 1:
        raise Rejected(f"{len(keep)} rows with IOC {m.group(1)}{' and ' + repr(m.group(2)) if m.group(2) else ''} (need one to keep)")
    drop = [i for i in hits if i != keep[0]]
    for i in drop:
        if prows[i].from_row:
            raise Rejected(f"the row to delete is master row {prows[i].stores}'s own row; set its fields instead")
    kept = prows[keep[0]]
    code = line["operator_code"].partition("|")[0]
    carried = {}
    if not kept.operator and not kept.designer:  # ruling 25: the kept row takes the merged code (a designer
        carried["operator"] = code                 # row's code follows "designer used" instead)
        carried["operator_country"] = kept.operator_country or CODE_COUNTRY.get(code, "")
    sources = _merged_sources(kept.sources, [prows[i].sources for i in drop])
    if sources != kept.sources:
        carried["sources"] = sources
    gone = []
    final = (carried.get("operator", kept.operator), carried.get("sources", kept.sources))
    for i in sorted(drop, reverse=True):
        p = prows.pop(i)
        ioc = f" {p.ioc}" if p.ioc not in (None, "") else ", no IOC"
        gone.append(f"{p.operator}{ioc} ({((p.sources or '').splitlines() or [''])[0][:60]})")
        if model.round >= 5 and (p.operator, p.sources) == final:
            continue  # round 5: the kept row carries this row's code and sources, so its hidden row still lands
        if (p.sources or "").startswith(HIDDEN_PREFIX) and p.stores:
            model.exempt_hidden[p.stores] = f"merged away by corrections.tsv line {line.get('line', '?')}"
    k = next(i for i, q in enumerate(prows) if q is kept)
    prows[k] = dataclasses.replace(kept, **carried)
    if kept.sources != prows[k].sources and (kept.sources or "").startswith(HIDDEN_PREFIX) and kept.stores:
        model.exempt_hidden[kept.stores] = f"its page row's sources merged by corrections.tsv line {line.get('line', '?')}"
    took = [f"code {carried['operator']}" if "operator" in carried else "",
            "the deleted rows' sources" if "sources" in carried else ""]
    took = " and ".join(x for x in took if x)
    return f"kept IOC {m.group(1)}{'; it takes ' + took if took else ''}; deleted {'; '.join(gone)}"


def _source_pieces(text) -> list[str]:
    return [x.strip() for x in re.split(r"\s+;\s+|\n", text or "") if x.strip()]


def _source_key(piece) -> str:
    """A source without its trailing field tag ("https://x [ioc]" is https://x)."""
    return re.sub(r"\s*\[[^\]]*\]$", "", piece).strip()


def _merged_sources(kept, others) -> str:
    """The kept row's sources, then every source of the deleted rows it lacks, in the kept row's
    separator (newlines or " ; ")."""
    have = {_source_key(x) for x in _source_pieces(kept)}
    extra = []
    for text in others:
        for piece in _source_pieces(text):
            if _source_key(piece) not in have:
                have.add(_source_key(piece))
                extra.append(piece)
    if not extra:
        return kept
    sep = "\n" if "\n" in (kept or "") and " ; " not in (kept or "") else " ; "
    return sep.join(([kept] if kept else []) + extra)


# --- the next round's queue ---------------------------------------------------------------------
NEXT_QUEUE_COLUMNS = ["kind", "category", "family", "designation", "country", "stores", "workbook", "sheet",
                      "page_row", "field", "value", "question"]


def next_queue(model: Round2) -> list[dict]:
    """research/queue_next.tsv: what round 2 leaves for the next round, with page rows as they stand
    after round 2: designer rows move_row left "research pending" (ruling 18), designer rows still
    pending because drop.tsv held their designer line (the held SIPRI labels), the local designations
    of applied designer lines (column D candidates, review M1), and Penguin's first test 1990 (M6)."""
    from famref.research import DESIGNER_KINDS, workbook_numbers

    nums = workbook_numbers(model.books)
    family = {(t, g.sheet_name): g.family for t, b in model.books.items() for g in b.glossary}
    live = dict(model.stages)["live"].books
    out = []

    def line(kind, tab, sheet, i, field="", value="", question=""):
        p = model.books[tab].pages[sheet][i]
        return {"kind": kind, "category": tab, "family": family[(tab, sheet)], "designation": p.designation,
                "country": p.operator_country, "stores": p.stores, "workbook": nums[tab], "sheet": sheet,
                "page_row": i + 2, "field": field, "value": value, "question": question}

    for tab, b in model.books.items():
        for sheet, prows in b.pages.items():
            before = {(p.designation, p.operator) for p in live[tab].pages[sheet] if p.sources == PENDING}
            for i, p in enumerate(prows):
                if p.sources == PENDING and (p.designation, p.operator) not in before:
                    out.append(line("designer_dates", tab, sheet, i, question=(
                        f"First delivery (to anyone) of the {p.designation}: the designer row ({p.operator_country}) "
                        "is research pending since round 2 moved the other rows off its heading.")))
    for d in model.dropped:  # held designer lines: their designer rows stay pending
        res = d["line"]
        if d["mode"] != "drop" or res["kind"] not in DESIGNER_KINDS:
            continue
        why = re.sub(r"^PHASE-B:\s*", "", d.get("reason") or "")
        why = (re.fullmatch(r"hold \((.+)\)", why) or [None, why])[1]
        for tab, b in model.books.items():
            for g in b.glossary:
                if g.family != res["family"]:
                    continue
                for i, p in enumerate(b.pages[g.sheet_name]):
                    if p.sources == PENDING and not p.heading and p.designation == res["designation"]:
                        out.append(line("designer_dates", tab, g.sheet_name, i, question=(
                            f"Round 2 held this designer line ({why}; the line said IOC {res.get('ioc') or '?'}, "
                            f"FOC {res.get('foc') or '?'}, {res.get('confidence') or 'no confidence'}): is the "
                            f"{p.designation} a variant of its own, and if so, when was its first delivery (to anyone)?")))
    for res in model.accepted:
        local = (res.get("local_designation") or "").strip()
        if res["kind"] not in DESIGNER_KINDS or not local:
            continue
        for tab, b in model.books.items():
            for g in b.glossary:
                if g.family != res["family"]:
                    continue
                prows = b.pages[g.sheet_name]
                for i, p in enumerate(prows):
                    if (p.designer and not p.heading and p.designation == res["designation"]
                            and p.sources == res["sources"]):
                        out.append(line("local_designation", tab, g.sheet_name, i, "local_designation", local,
                                        "Write this local designation from the designer line to column D of the "
                                        "designer row? (Not written in round 2.)"))
    for tab, b in model.books.items():
        for sheet, prows in b.pages.items():
            if family[(tab, sheet)] != "Penguin":
                continue
            head = None
            for i, p in enumerate(prows):
                if p.heading:
                    head = p.designation
                elif head == "Penguin Mk 2 Mod 7" and p.first_test == 1990:
                    out.append(line("check", tab, sheet, i, "first_test", "1990",
                                    "First test 1990 is the Techeval/Opeval firings, which decision 14 says are not a "
                                    "first test: blank it, or find the real first test? (Left as live in round 2.)"))
    return out


def write_next_queue(model: Round2, path) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(NEXT_QUEUE_COLUMNS)
        w.writerows([q[c] for c in NEXT_QUEUE_COLUMNS] for q in next_queue(model))


# --- edits ------------------------------------------------------------------------------------
@dataclasses.dataclass
class Outputs:
    files: dict          # file name -> list of updates
    master: list         # master edits: writes, then the block sorts
    workbooks: dict      # tab -> edits (pages bottom-up per sheet, then Glossary B and E)
    glossary_master: list
    problems: list


def glossary_cell_edits(old_book, new_book) -> list[dict]:
    """Workbook Glossary: Designer country (B), Designations (D) and Operators (E) where they
    changed; Family and Guidance group must not change."""
    from famref.fixwave import _column_runs

    if [g.family for g in old_book.glossary] != [g.family for g in new_book.glossary]:
        raise ValueError(f"{new_book.tab}: Glossary families changed")
    for o, n in zip(old_book.glossary, new_book.glossary):
        if (o.sheet_name, o.guidance) != (n.sheet_name, n.guidance):
            raise ValueError(f"{new_book.tab} / {n.family}: a Glossary column other than B, D and E changed")
    pairs = list(zip(old_book.glossary, new_book.glossary))
    return (_column_runs("Glossary", "B", {i + 2: n.designer or None for i, (o, n) in enumerate(pairs) if o.designer != n.designer})
            + _column_runs("Glossary", "D", {i + 2: n.designations or None for i, (o, n) in enumerate(pairs)
                                             if o.designations != n.designations})
            + _column_runs("Glossary", "E", {i + 2: n.operators or None for i, (o, n) in enumerate(pairs)
                                             if o.operators != n.operators}))


def master_glossary_cell_edits(old_books, new_books) -> list[dict]:
    """Master Glossary: Designer country (C) and Operators (D), in master_rows order."""
    from famref.fixwave import _column_runs
    from famref.xlsx_out import master_rows

    old, new = master_rows(old_books), master_rows(new_books)
    if [(f, t) for f, t, _ in old] != [(f, t) for f, t, _ in new]:
        raise ValueError("master Glossary rows changed")
    pairs = [(o, n) for (_f, _t, o), (_f2, _t2, n) in zip(old, new)]
    return (_column_runs("Glossary", "C", {i + 2: n.designer or None for i, (o, n) in enumerate(pairs) if o.designer != n.designer})
            + _column_runs("Glossary", "D", {i + 2: n.operators or None for i, (o, n) in enumerate(pairs)
                                             if o.operators != n.operators}))


MASTER_FIELDS = ("country", "operators", "first_test", "ioc", "foc", "date_sources", "date_basis", "notes")


def master_cell_edits(before, after) -> list[dict]:
    """writeCells for every changed cell of the live master, one edit per run of adjacent columns
    (the Name, column C, must not change)."""
    from openpyxl.utils import column_index_from_string, get_column_letter

    from famref.replay import column_fields

    old = {(r.tab, r.row): r for r in before}
    out = []
    for r in after:
        o = old[(r.tab, r.row)]
        if (o.store or None) != (r.store or None):
            raise ValueError(f"{r.tab} row {r.row}: store {o.store!r} became {r.store!r}")
        if o.name != r.name:  # decision 16: column C is the in-game display name, which ALM sets
            raise ValueError(f"{r.tab} row {r.row}: the master Name (C) would change; round 2 never writes it")
        letters = {v: k for k, v in column_fields(r.tab).items()}
        changed = sorted((column_index_from_string(letters[f]), getattr(r, f))
                         for f in MASTER_FIELDS if getattr(o, f) != getattr(r, f))
        run: list = []
        for col, value in changed + [(None, None)]:
            if run and (col is None or col != run[-1][0] + 1):
                out.append({"kind": "writeCells", "sheet": r.tab, "topLeft": f"{get_column_letter(run[0][0])}{r.row}",
                            "rows": [[v for _c, v in run]]})
                run = []
            if col is not None:
                run.append((col, value))
    return out


def master_edits(live, master) -> list[dict]:
    """Cell writes, then a re-sort (by C, then by B, as Task 8 did) of the guidance block of
    every row whose country changed."""
    from famref.edits import block_range

    edits = master_cell_edits(live, master)
    before = {(r.tab, r.row): r.country for r in live}
    tabs = list(dict.fromkeys(r.tab for r in live))
    blocks = sorted({(r.tab, block_range(live, r.tab, r.row)) for r in master
                     if not r.heading and r.country != before[(r.tab, r.row)]},
                    key=lambda b: (tabs.index(b[0]), b[1]))
    for tab, (lo, hi) in blocks:
        for col in ("C", "B"):
            edits.append({"kind": "sortRows", "sheet": tab, "rows": f"{lo}:{hi}", "byColumn": col,
                          "direction": "ascending"})
    return edits


def round2_outputs(model: Round2) -> Outputs:
    """The edits from the live state (after the fix wave) to the round-2 model, packed, with the
    model checks and a replay of every page edit (nothing is written if problems is not empty)."""
    from famref import layout as layout_mod
    from famref import operators
    from famref.edits import pack_updates
    from famref.fixwave import page_diff_edits, simulate
    from famref.research import workbook_numbers
    from famref.verify import check_books, check_hidden_rows, check_own_codes

    if getattr(model.fw, "layout", None) is layout_mod.V2:
        raise ValueError("round2_outputs writes layout V1 edits; V2 sheets need famref.outputs_v2.layout_outputs")
    if getattr(model.fw, "layout", None) is layout_mod.V3:
        raise ValueError("round2_outputs writes layout V1 edits; V3 sheets need famref.outputs_v3")
    fw = model.fw
    master = master_edits(fw.live, model.master)
    workbooks = {}
    problems = []
    for tab, book in model.books.items():
        old = fw.books[tab]
        if set(old.pages) != set(book.pages):
            raise ValueError(f"{tab}: the set of pages changed")
        edits = []
        for g in book.glossary:
            mine = page_diff_edits(g.sheet_name, old.pages[g.sheet_name], book.pages[g.sheet_name])
            got = simulate([page_cells(p) for p in old.pages[g.sheet_name]], [p.heading for p in old.pages[g.sheet_name]],
                           mine, g.sheet_name)
            want = ([page_cells(p) for p in book.pages[g.sheet_name]], [p.heading for p in book.pages[g.sheet_name]])
            if got != want:
                problems.append(f"{tab} / {g.sheet_name}: the edits do not turn the live page into the round-2 page")
            edits += mine
        edits += glossary_cell_edits(old, book)
        if edits:
            workbooks[tab] = edits
    gl_master = master_glossary_cell_edits(fw.books, model.books)
    _rows, counted, _n, _s = operators.collect(model.root, stage=model.stage)
    problems += (check_books(model.check_rows, model.books)
                 + check_hidden_rows(counted, model.books, model.exempt_hidden)
                 + check_own_codes(counted, model.rows, model.books, model.own_exempt))
    nums = workbook_numbers(model.books)
    files = {"master.json": pack_updates([e for e in master if e["kind"] != "sortRows"])
                            + pack_updates([e for e in master if e["kind"] == "sortRows"]),
             "glossary_master.json": pack_updates(gl_master)}
    for tab, edits in workbooks.items():
        files[f"{nums[tab]}.json"] = pack_updates(edits)
    files = {k: [u for u in v if u] for k, v in files.items()}
    return Outputs({k: v for k, v in files.items() if v}, master, workbooks, gl_master, problems)


# --- CLI --------------------------------------------------------------------------------------
def main(argv: list[str], root: Path = ROOT, out: Path = OUT) -> int:
    from famref.round2_summary import summary_markdown

    if not argv or argv[0] != "build":
        print("usage: python3 -m famref.round2 build [results.tsv ...] [--corrections PATH] [--out DIR]",
              file=sys.stderr)
        return 2
    args = argv[1:]
    corrections = root / "research" / "round2" / "corrections.tsv"
    if "--corrections" in args:
        k = args.index("--corrections")
        corrections = Path(args[k + 1])
        del args[k:k + 2]
    if "--out" in args:
        k = args.index("--out")
        out = Path(args[k + 1])
        del args[k:k + 2]
    results = [Path(a) for a in args]
    model = build_round2(root, results=results, corrections_path=corrections,
                         drops_path=root / "research" / "round2" / "drop.tsv",
                         decisions_path=root / "research" / "round2" / "decisions.tsv")
    wave = round2_outputs(model)
    if wave.problems:
        print("\n".join(wave.problems), file=sys.stderr)
        raise SystemExit(f"{len(wave.problems)} problems; nothing written")
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.json"):
        old.unlink()
    for name, updates in wave.files.items():
        (out / name).write_text(json.dumps(updates, ensure_ascii=False), encoding="utf-8")
    (out / "SUMMARY.md").write_text(summary_markdown(model, wave), encoding="utf-8")
    for name, updates in wave.files.items():
        print(f"{name}: {len(updates)} updates, {sum(len(u) for u in updates)} edits")
    print(f"results: {len(model.accepted)} applied, {len(model.rejected)} not applied; corrections: "
          f"{sum(o == 'applied' for o, _ in model.corrections)} applied, "
          f"{sum(o == 'rejected' for o, _ in model.corrections)} rejected")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
