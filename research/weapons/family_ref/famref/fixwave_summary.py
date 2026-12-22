"""out/fixwave/SUMMARY.md: what the fix wave changes live, sorted by fix.

Each changed page row and master cell is put under the fix that caused it, by what the row
is (its sources, heading and counterpart in the other model); a change no rule explains
gets fix 0, which the tests do not allow.
"""
from __future__ import annotations

import dataclasses
import re
from collections import Counter, defaultdict
from pathlib import Path

from famref.families import FIXWAVE, ROOT, data_dir
from famref.operators import GROUP_SUFFIX, load_designation_aliases

FIX_TITLES = {
    1: "Group-level SIPRI deliveries no longer credited to a more specific row",
    2: "Surface-launched SIPRI deliveries left out (aircraft use only)",
    3: "Glossary Operators = the union of the page's codes",
    4: "Bogus headings folded into real or group headings; round-2 queue",
    5: "Designer rows: operator code/country on fill, held export cases, GBU-49 France",
    6: "RB 75T back to Sweden",
    7: "Designer codes in G for the six moves that took a designer row's dates",
    8: "Hidden-sheet rows missed by spelling now on their pages",
    9: "codes.py comment (no live change)",
}
PENDING = "designer dates: research pending"
HIDDEN = "hidden sheet, from"
SIPRI = "SIPRI Arms Transfers Database: "


@dataclasses.dataclass(frozen=True)
class PageChange:
    fix: int
    tab: str
    sheet: str
    sign: str          # "-" removed, "+" added
    heading: bool
    designation: str
    operator: str
    ioc: object
    source: str
    row: int = 0       # sheet row: in the live page for "-", in the corrected page for "+"


@dataclasses.dataclass(frozen=True)
class MasterChange:
    fix: int
    tab: str
    row: int
    store: str
    field: str
    old: object
    new: object


def _sipri_strings(sources: str) -> str:
    m = re.match(re.escape(SIPRI) + r"(.*) from ", sources or "")
    return m.group(1) if m else ""


class _Ctx:
    def __init__(self, root: Path, stage: str | None = FIXWAVE):
        from famref.fixwave import reversed_moves

        aliases = load_designation_aliases(data_dir(root, stage=stage) / "designation_aliases.tsv")
        with open(data_dir(root, stage=stage) / "designation_aliases.tsv", encoding="utf-8") as f:
            self.alias_from = {line.split("\t")[1] for line in f.read().splitlines()[1:] if "\t" in line}
        self.alias_to = {t if k == "variant" else t + GROUP_SUFFIX for t, k in aliases.values()}
        self.reversed_stores = {m["store"] for m in reversed_moves(root, stage)}


def _fix_of_row(p, sign, side_old, side_new, new_heads, ctx) -> int:
    other = side_new if sign == "-" else side_old
    if p.stores in ctx.reversed_stores or (sign == "+" and p.designation == "RB 75T"):
        return 6
    if p.sources == PENDING:
        if sign == "-" and any(q.designation == p.designation and q.designer for q in side_new):
            return 5
        if p.designation in ctx.alias_from:
            return 4
        if p.designation + GROUP_SUFFIX in new_heads:
            return 1
        return 2
    if p.designer and p.from_row is None:
        return 5
    if p.sources.startswith(HIDDEN):
        twin = [q for q in other if q.sources == p.sources]
        if twin:
            return 5 if twin[0].operator != p.operator else 4
        return 8 if sign == "+" else 0
    if p.sources.startswith(SIPRI):
        twin = [q for q in other if q.operator == p.operator
                and _sipri_strings(q.sources) == _sipri_strings(p.sources)]
        if not twin or twin[0].designation == p.designation:
            return 2
        old_h, new_h = (p.designation, twin[0].designation) if sign == "-" else (twin[0].designation, p.designation)
        if old_h in ctx.alias_from or new_h in ctx.alias_to:
            return 4
        return 1 if new_h.endswith(GROUP_SUFFIX) else 0
    return 0


def page_changes(rep, model, root: Path = ROOT, stage: str | None = FIXWAVE) -> list[PageChange]:
    from famref.pages import page_cells

    ctx = _Ctx(root, stage)
    out = []
    for tab, book in model.books.items():
        for g in book.glossary:
            old, new = rep.books[tab].pages[g.sheet_name], book.pages[g.sheet_name]
            key = lambda p: (p.heading, tuple(page_cells(p)))  # noqa: E731
            gone = Counter(key(p) for p in old) - Counter(key(p) for p in new)
            came = Counter(key(p) for p in new) - Counter(key(p) for p in old)
            removed, added, where = [], [], {}
            for side, rows_, left in ((removed, old, gone), (added, new, came)):
                for i, p in enumerate(rows_):
                    if left[key(p)] > 0:
                        left[key(p)] -= 1
                        side.append(p)
                        where[id(p)] = i + 2
            new_heads = {p.designation for p in new if p.heading}
            rows = []
            for sign, items in (("-", removed), ("+", added)):
                for p in items:
                    if p.heading:
                        continue
                    fix = _fix_of_row(p, sign, [q for q in removed if not q.heading],
                                      [q for q in added if not q.heading], new_heads, ctx)
                    rows.append(PageChange(fix, tab, g.sheet_name, sign, False, p.designation, p.operator,
                                           p.ioc, (p.sources or "").split("\n")[0][:90], where[id(p)]))
            for sign, items in (("-", removed), ("+", added)):
                for p in (q for q in items if q.heading):
                    fixes = [c.fix for c in rows if c.sign == sign and c.designation == p.designation]
                    rows.append(PageChange(fixes[0] if fixes else 4, tab, g.sheet_name, sign, True,
                                           p.designation, "", None, "", where[id(p)]))
            out += rows
    return out


def master_changes(rep, model, root: Path = ROOT, stage: str | None = FIXWAVE) -> list[MasterChange]:
    """Changed master cells; G is split into one change per removed or added code."""
    from famref import operators
    from famref.fixwave import MASTER_FIELDS, designer_row_codes, reversed_moves

    export = {s for r in model.accepted if r["kind"] == "designer_export" for s in r["stores"].split(" | ")}
    back = {m["store"] for m in reversed_moves(root, stage)}
    seven = designer_row_codes(root, stage=stage)
    _r, sent_ev, _n, _s = operators.collect(root, as_sent=True)
    rows203, new_ev, _n2, _s2 = operators.collect(root, stage=stage)
    at = {r.store: (r.tab, r.row) for r in rows203}
    before = {r.store: r for r in rep.live if r.store}
    out = []
    for r in model.master:
        if r.heading or not r.store:
            continue
        o = before[r.store]
        for f in MASTER_FIELDS:
            a, b = getattr(o, f), getattr(r, f)
            if a == b:
                continue
            if f != "operators":
                fix = 6 if r.store in back else 5 if r.store in export else 0
                out.append(MasterChange(fix, r.tab, r.row, r.store, f, a, b))
                continue
            olds, news = (set(filter(None, (x or "").split(", "))) for x in (a, b))
            key = at[r.store]
            for code in sorted(olds - news):
                ev = [e for e in sent_ev if e.from_row == key and e.code == code]
                fix = 1 if any(e.kind == "sipri" and _is_group_link(e, rows203, key) for e in ev) else 2
                out.append(MasterChange(fix, r.tab, r.row, r.store, "G -", code, None))
            for code in sorted(news - olds):
                ev = [e for e in new_ev if e.from_row == key and e.code == code]
                if seven.get(r.store) == code:
                    fix = 7
                elif any((e.sources or "").startswith(HIDDEN) and _newly_paged(e, rep) for e in ev):
                    fix = 8
                elif ev:
                    fix = 4
                else:
                    fix = 0
                out.append(MasterChange(fix, r.tab, r.row, r.store, "G +", None, code))
    return out


def _is_group_link(e, rows, key) -> bool:
    from famref.operators import spaced

    row = next(r for r in rows if (r.tab, r.row) == key)
    name = row.name or ""
    return spaced(name) != spaced(e.designation or "") and spaced(name).startswith(spaced(e.designation or ""))


def _newly_paged(e, rep) -> bool:
    """A hidden-sheet row that was on no live page."""
    return not any(p.sources == e.sources for b in rep.books.values() for rows in b.pages.values() for p in rows)


# --- markdown ---------------------------------------------------------------------------------
def _ranges(nums) -> str:
    out, start = [], None
    for i, n in enumerate(nums):
        if start is None:
            start = n
        if i + 1 == len(nums) or nums[i + 1] != n + 1:
            out.append(str(start) if start == n else f"{start}-{n}")
            start = None
    return ", ".join(out)


def _codes(changes) -> str:
    return ", ".join(sorted({c.operator or "(blank)" for c in changes}))


def _page_lines(changes) -> list[str]:
    lines = []
    groups = defaultdict(list)
    for c in changes:
        groups[(c.tab, c.sheet, c.designation, c.sign, c.heading)].append(c)
    for (tab, sheet, des, sign, head), cs in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2], kv[0][4] is False, kv[0][3])):
        at = _ranges(sorted(c.row for c in cs))
        where = "live" if sign == "-" else "new"
        if head:
            verb = "heading removed" if sign == "-" else "heading added"
            lines.append(f"- {tab} / {sheet}: {verb} ({where} row {at}): **{des}**")
        else:
            what = "removed" if sign == "-" else "added"
            lines.append(f"- {tab} / {sheet} / {des}: {len(cs)} row(s) {what} ({where} rows {at}): {_codes(cs)}")
    return lines


def summary_markdown(rep, model, wave, root: Path = ROOT, stage: str | None = FIXWAVE) -> str:
    from famref.edits import cells, weight
    from famref.research import workbook_numbers
    from famref.xlsx_out import master_rows

    pch = page_changes(rep, model, root, stage)
    mch = master_changes(rep, model, root, stage)
    nums = workbook_numbers(model.books)
    out = ["# Final fix wave: edits for the live sheets", "",
           "Nothing here has been sent. Each file is a list of updates (each a list of edits, "
           "within 64 edit weight and 5,000 cells; insertRows/deleteRows weigh 4 per row). Send the "
           "updates of a file in order, each on the latest revision.", "",
           "Step 0: famref.replay rebuilds the live state (rev-203 import, page_fix_03, the accepted "
           "results of batches 01, 02, 03, 07 and final in sent order; master = rev 212 plus the sent "
           "writes, i.e. rev 222) and reproduces every file in out/applied cell for cell "
           "(tests/test_replay.py). Every edit below is a diff from that state.", "",
           "| File | Target | Updates | Edits | Weight | Cells | Rows deleted | Rows inserted |",
           "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    targets = {"master.json": "master list (category tabs)", "glossary_master.json": "master list, Glossary tab"}
    targets.update({f"{nums[t]}.json": f"workbook {nums[t]} {t}" for t in model.books})
    for name, updates in wave.files.items():
        edits = [e for u in updates for e in u]
        dele = sum(int(e["rows"].split(":")[1]) - int(e["rows"].split(":")[0]) + 1
                   for e in edits if e["kind"] == "deleteRows")
        ins = sum(e["count"] for e in edits if e["kind"] == "insertRows")
        out.append(f"| `{name}` | {targets[name]} | {len(updates)} | {len(edits)} | "
                   f"{sum(map(weight, edits))} | {sum(map(cells, edits))} | {dele} | {ins} |")
    same = [nums[t] for t in model.books if f"{nums[t]}.json" not in wave.files]
    out += ["", f"Workbooks {', '.join(same) or 'none'} do not change. In each workbook file the page edits "
            "come first (each sheet bottom-up), then the Glossary column E writes. New heading rows "
            "are inserted below a data row and then take row 2's heading format with copyCells "
            "(A2:K2, a heading on every page) before their text is written.", ""]
    master_sorts = [e for e in wave.master if e["kind"] == "sortRows"]
    for n in range(1, 10):
        out += [f"## Fix {n}: {FIX_TITLES[n]}", ""]
        pages = [c for c in pch if c.fix == n]
        master = [c for c in mch if c.fix == n]
        if pages:
            out += [f"Page rows ({sum(not c.heading for c in pages)} rows, "
                    f"{sum(c.heading for c in pages)} headings):", ""] + _page_lines(pages) + [""]
        if master:
            out += ["Master list:", ""] + _master_lines(master) + [""]
        if n == 2:
            out += _surface_table(model, pch, mch, root, stage)
        if n == 3:
            out += _glossary_lines(rep, model, nums, master_rows)
        if n == 4:
            out += [f"research/queue_round2.tsv: {len(wave.queue2)} designer rows still pending "
                    "(no research run now):", ""]
            out += [f"- {q['category']} / {q['sheet']} row {q['page_row']}: {q['designation']} "
                    f"({q['country']}; {q['basis']}; asked in round 1: {q['round1']})" for q in wave.queue2]
            out += [""]
        if n == 5:
            out += ["### Designer rows with an earlier operator row (not changed; for the controller)", "",
                    "| Workbook / sheet | Designation | Designer row | IOC | Operator row | IOC | Its source |",
                    "| --- | --- | --- | ---: | --- | ---: | --- |"]
            out += [f"| {nums[e['category']]} / {e['sheet']} | {e['designation']} | {e['designer']} | "
                    f"{e['designer_ioc']} | {e['operator']} | {e['operator_ioc']} | "
                    f"{e['operator_source'].replace('|', '/')} |" for e in wave.early]
            out += [""]
        if n == 6 and master_sorts:
            out += [f"Then the guidance block is re-sorted (last update of `master.json`): "
                    f"{master_sorts[0]['sheet']} rows {master_sorts[0]['rows']}, by C, then by B. "
                    + _sort_note(rep, master_sorts[0]), ""]
        if n == 9:
            out += ["famref/codes.py: the comment now says North and South Yemen are coded (YEM, YMD).", ""]
        if not (pages or master) and n not in (3, 9):
            out += ["No live change.", ""]
    out += _owner_lines(wave)
    return "\n".join(out) + "\n"


def surface_line_counts(root: Path = ROOT, stage: str | None = FIXWAVE) -> dict[str, int]:
    """Family -> delivered SIPRI lines that fix 2 leaves out (surface launch)."""
    from famref.operators import SIPRI_CSV, sipri_lines, load_aliases, surface_only

    rules = [(f, re.compile(rx)) for f, rx in load_aliases(data_dir(root, stage=stage) / "sipri_aliases.tsv").items()]
    out: Counter = Counter()
    for line in sipri_lines(SIPRI_CSV):
        if not re.findall(r"\d{4}", line[10]) or not surface_only(line[12]):
            continue
        for family, rx in rules:
            if rx.search(line[6].strip()):
                out[family] += 1
    return dict(out)


def _surface_table(model, pch, mch, root, stage) -> list[str]:
    family_of_sheet = {(t, g.sheet_name): g.family for t, b in model.books.items() for g in b.glossary}
    family_of_row = {p.from_row: family_of_sheet[(t, sheet)] for t, b in model.books.items()
                     for sheet, rows in b.pages.items() for p in rows if p.from_row}
    rows_out: Counter = Counter(family_of_sheet[(c.tab, c.sheet)] for c in pch
                                if c.fix == 2 and c.sign == "-" and not c.heading)
    family_of_store = {r.store: family_of_row[(r.tab, r.row)] for r in model.rows
                       if (r.tab, r.row) in family_of_row}
    g_out: Counter = Counter(family_of_store.get(c.store, "?") for c in mch if c.fix == 2 and c.field == "G -")
    lines = surface_line_counts(root, stage)
    out = ["Per family: SIPRI lines left out, page rows removed and codes removed from master G "
           "(other rows of a family may only have a later IOC or fewer suppliers listed):", "",
           "| Family | SIPRI lines left out | Page rows removed | G codes removed |",
           "| --- | ---: | ---: | ---: |"]
    for family in sorted(lines, key=lambda f: (-lines[f], f)):
        out.append(f"| {family} | {lines[family]} | {rows_out.get(family, 0)} | {g_out.get(family, 0)} |")
    out.append(f"| **Total** | {sum(lines.values())} | {sum(rows_out.values())} | {sum(g_out.values())} |")
    return out + [""]


def _owner_lines(wave) -> list[str]:
    return ["## Left for the owner (nothing changed)", "",
            f"- The {len(wave.early)} designer rows with an earlier operator row (table under fix 5).",
            "- AIM-9L/I (Air-to-air missiles / AIM-9): the designer row is pending under the family designer, "
            "the United States, but the master row is German and the AIM-9L/I may be a German upgrade like "
            "the AIM-9JULI (Germany in data/designation_designers.tsv); in research/queue_round2.tsv.",
            "- fr_tv-ct_cldp (hidden sheet, Pods and racks row 36, France, 1993): probably the Thomson-CSF "
            "CLDP, whose master row am_cldp is filed under Italy; on no page (data/hidden_no_page.tsv).",
            "- MBDA Marte ER (master row 67, store it_marte_mk2): keeps its own heading and its own row's "
            "dates (IOC 1987, which looks like the Marte Mk 2's); SIPRI's Marte-ER (Qatar, 2023) is on that "
            "heading; nothing is taken from the Marte MK 2/S row.", ""]


def _master_lines(changes) -> list[str]:
    lines = []
    by_row = defaultdict(list)
    for c in changes:
        by_row[(c.tab, c.row, c.store)].append(c)
    for (tab, row, store), cs in sorted(by_row.items()):
        parts = []
        removed = [c.old for c in cs if c.field == "G -"]
        added = [c.new for c in cs if c.field == "G +"]
        if removed:
            parts.append("G removes " + ", ".join(removed))
        if added:
            parts.append("G adds " + ", ".join(added))
        for c in cs:
            if c.field.startswith("G"):
                continue
            new = str(c.new).replace("\n", " ")
            parts.append(f"{c.field} {c.old!r} -> {new[:100]!r}")
        lines.append(f"- {tab} row {row} ({store}): " + "; ".join(parts))
    return lines


def _glossary_lines(rep, model, nums, master_rows) -> list[str]:
    lines = ["Workbook Glossary column E (Operators) cells rewritten:", ""]
    for tab, book in model.books.items():
        old = rep.books[tab].glossary
        changed = [(o, n) for o, n in zip(old, book.glossary) if o.operators != n.operators]
        if not changed:
            continue
        lines.append(f"- {nums[tab]} {tab}: {len(changed)} rows")
        for o, n in changed:
            a, b = (set(filter(None, x.split(", "))) for x in (o.operators, n.operators))
            bits = []
            if b - a:
                bits.append("adds " + ", ".join(sorted(b - a)))
            if a - b:
                bits.append("removes " + ", ".join(sorted(a - b)))
            lines.append(f"  - {n.family}: " + "; ".join(bits))
    old_m = master_rows(rep.books)
    new_m = master_rows(model.books)
    n_master = sum(o[2].operators != n[2].operators for o, n in zip(old_m, new_m))
    lines += ["", f"Master Glossary column D: {n_master} rows rewritten (the same families and values).", ""]
    return lines


def _sort_note(rep, sort) -> str:
    lo, hi = (int(x) for x in sort["rows"].split(":"))
    block = [r for r in rep.live if r.tab == sort["sheet"] and lo <= r.row <= hi]
    model_country = {"mr_viggen_rb75t": "Sweden"}
    keyed = sorted(sorted(block, key=lambda r: (r.name or "")),
                   key=lambda r: model_country.get(r.store, r.country or ""))
    moves = [f"{r.name} {r.row} -> {lo + i}" for i, r in enumerate(keyed) if r.row != lo + i]
    return "Expected moves: " + ("; ".join(moves) if moves else "none") + "."
