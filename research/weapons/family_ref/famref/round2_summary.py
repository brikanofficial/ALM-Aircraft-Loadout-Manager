"""out/round2/SUMMARY.md: what round 2 changes, step by step (decisions, results, corrections),
and what each file does to the live sheets."""
from __future__ import annotations

import difflib
from pathlib import Path

from famref.pages import PAGE_COLUMNS, page_cells

MASTER_FIELDS = ("country", "name", "operators", "first_test", "ioc", "foc", "date_sources", "date_basis", "notes")
DATA_FILES = ("designers.tsv", "designation_designers.tsv", "designer_moves.tsv", "family_overrides.tsv",
              "designation_aliases.tsv", "hidden_no_page.tsv", "hidden_overrides.tsv", "local_designations.tsv",
              "bc_moves.tsv", "sipri_aliases.tsv", "sipri_comment_variants.tsv", "note_kept.tsv")
STEP_TITLES = {"decisions": "Step 1: the owner's decisions (phase A)",
               "results": "Step 2: round-2 research results",
               "corrections": "Step 3: corrections (research/round2/corrections.tsv)"}


def _short(v, n=90) -> str:
    text = "" if v is None else str(v).replace("\n", " ")
    return text if len(text) <= n else text[:n - 1] + "…"


def _row_label(p) -> str:
    if p.heading:
        return f"heading **{p.designation}**"
    who = p.operator or f"({p.operator_country or 'no code'})"
    return f"{p.designation} / {who} / IOC {p.ioc if p.ioc is not None else '-'}"


def page_diff_lines(tab, sheet, old, new, when=("before", "after")) -> list[str]:
    """Rows removed, added or rewritten (with the cells) between two versions of a page."""
    a = [(p.heading, tuple(page_cells(p))) for p in old]
    b = [(p.heading, tuple(page_cells(p))) for p in new]
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        pairs = []
        if tag == "replace" and i2 - i1 == j2 - j1 and all(
                old[i1 + k].heading == new[j1 + k].heading and old[i1 + k].designation == new[j1 + k].designation
                and (old[i1 + k].operator, old[i1 + k].operator_country) == (new[j1 + k].operator, new[j1 + k].operator_country)
                for k in range(i2 - i1)):
            pairs = list(range(i2 - i1))
        for k in pairs:
            o, n = page_cells(old[i1 + k]), page_cells(new[j1 + k])
            cells = "; ".join(f"{PAGE_COLUMNS[c]} {_cell(o[c], 40)} -> {_cell(n[c], 60)}"
                              for c in range(len(o)) if o[c] != n[c])
            out.append(f"- {tab} / {sheet} row {i1 + k + 2} ({_row_label(new[j1 + k])}): {cells}")
        if pairs:
            continue
        for i in range(i1, i2):
            out.append(f"- {tab} / {sheet}: removed {when[0]} row {i + 2}: {_row_label(old[i])}")
        for j in range(j1, j2):
            out.append(f"- {tab} / {sheet}: added, {when[1]} row {j + 2}: {_row_label(new[j])}"
                       + ("" if new[j].heading else f" ({_short(new[j].sources, 60)})"))
    return out


def _cell(v, n) -> str:
    return "blank" if v in (None, "") else repr(v) if isinstance(v, int) else repr(_short(v, n))


def _master_change(f, a, b) -> str:
    if f == "notes" and isinstance(b, str) and b.startswith(a or "") and a != b:
        return f"notes: appends {b[len(a or ''):].strip()!r}"
    if f == "notes" and isinstance(a, str) and isinstance(b, str):
        k = 0
        while k < min(len(a), len(b)) and a[k] == b[k]:
            k += 1
        k = a.rfind(" ", 0, k) + 1 if " " in a[:k] else 0
        return f"notes: …{a[k:]!r} -> …{b[k:]!r}"
    return f"{f} {_cell(a, 50)} -> {_cell(b, 80)}"


def master_diff_lines(old, new) -> list[str]:
    before = {r.store: r for r in old if r.store}
    out = []
    for r in new:
        if not r.store:
            continue
        o = before[r.store]
        bits = [_master_change(f, getattr(o, f), getattr(r, f)) for f in MASTER_FIELDS if getattr(o, f) != getattr(r, f)]
        if bits:
            out.append(f"- master {r.tab} row {r.row} ({r.store}): " + "; ".join(bits))
    return out


def glossary_diff_lines(old_books, new_books, nums) -> list[str]:
    out = []
    for tab, book in new_books.items():
        for i, (o, n) in enumerate(zip(old_books[tab].glossary, book.glossary)):
            bits = []
            if o.designer != n.designer:
                bits.append(f"Designer country (B) {o.designer!r} -> {n.designer!r}")
            if o.designations != n.designations:
                bits.append(f"Designations (D) {o.designations!r} -> {n.designations!r}")
            if o.operators != n.operators:
                a, b = (set(filter(None, x.split(", "))) for x in (o.operators, n.operators))
                change = ", ".join(x for x in (("adds " + ", ".join(sorted(b - a))) if b - a else "",
                                               ("removes " + ", ".join(sorted(a - b))) if a - b else "") if x)
                bits.append(f"Operators (E) {change}")
            if bits:
                same = [x for x in ("C" if o.designer != n.designer else "", "D" if o.operators != n.operators else "") if x]
                out.append(f"- workbook {nums[tab]} Glossary row {i + 2} ({n.family}): " + "; ".join(bits)
                           + (f" (master Glossary: the same in {' / '.join(same)})" if same else ""))
    return out


def snapshot_diff(old, new, nums, when=("before", "after")) -> list[str]:
    lines = []
    for tab, book in new.books.items():
        for g in book.glossary:
            lines += page_diff_lines(tab, g.sheet_name, old.books[tab].pages[g.sheet_name],
                                     book.pages[g.sheet_name], when)
    return lines + master_diff_lines(old.master, new.master) + glossary_diff_lines(old.books, new.books, nums)


def data_changes(root: Path) -> list[str]:
    """Lines added to or removed from the data files since the fix wave (data/as_fixwave)."""
    out = []
    for name in DATA_FILES:
        new_path, old_path = root / "data" / name, root / "data" / "as_fixwave" / name
        new = new_path.read_text(encoding="utf-8").splitlines() if new_path.exists() else []
        old = old_path.read_text(encoding="utf-8").splitlines() if old_path.exists() else []
        added = [ln for ln in new[1:] if ln not in old]
        removed = [ln for ln in old[1:] if ln not in new]
        for ln in added:
            out.append(f"- `data/{name}` + {_short(ln.replace(chr(9), ' | '), 160)}")
        for ln in removed:
            out.append(f"- `data/{name}` - {_short(ln.replace(chr(9), ' | '), 160)}")
    return out


def _rel(root, path) -> str:
    try:
        return str(Path(path).resolve().relative_to(Path(root).resolve()))
    except ValueError:
        return str(path)


def _sort_lines(model, wave) -> list[str]:
    from famref.replay import apply_master_edits

    sorts = [e for e in wave.master if e["kind"] == "sortRows"]
    if not sorts:
        return []
    after = {r.store: r.row for r in apply_master_edits(model.master, sorts) if r.store}
    moves = [f"{r.name or r.store} ({r.store}) {r.row} -> {after[r.store]}" for r in model.master
             if r.store and after[r.store] != r.row]
    blocks = sorted({(e["sheet"], e["rows"]) for e in sorts})
    return ["## Master block sorts (the last update of `master.json`)", "",
            "Each block is sorted by C, then by B, after the writes (as Task 8 and the fix wave did): "
            + "; ".join(f"{t} rows {r}" for t, r in blocks) + ".", "",
            "Expected moves: " + ("; ".join(moves) if moves else "none") + ".", ""]


def summary_markdown(model, wave) -> str:
    from famref.edits import cells, weight
    from famref.fixwave import page_diff_edits  # noqa: F401  (the page edits come from it)
    from famref.research import workbook_numbers
    from famref.round2 import LIVE_REVISIONS

    nums = workbook_numbers(model.books)
    tabs = {f"{nums[t]}.json": t for t in model.books}
    out = ["# Round 2: edits for the live sheets", "",
           "Nothing here has been sent. Each file is a list of updates (each a list of edits, within 64 edit "
           "weight and 5,000 cells; insertRows/deleteRows weigh 4 per row). Send the updates of a file in order, "
           "each on the latest revision.", "",
           "Base: the live state after the fix wave. `famref.replay.replay_fixwave` rebuilds it (the fix wave's "
           "model from its frozen data, data/as_fixwave; tests: it reproduces every out/fixwave file cell for cell, "
           "and the sent files applied to the state before give the same pages, Glossaries and master). Every edit "
           "below is a diff from that state.", ""]
    res_files = model.inputs["results"]
    out += ["Inputs: results " + (", ".join(f"`{_rel(model.root, p)}`" for p in res_files) if res_files else "none")
            + "; corrections " + (f"`{_rel(model.root, model.inputs['corrections'])}`" if model.inputs["corrections"]
                                  else "none")
            + "; drops " + (f"`{_rel(model.root, model.inputs['drops'])}`" if model.inputs.get("drops") else "none")
            + "; decision tags " + (f"`{_rel(model.root, model.inputs['decisions'])}`" if model.inputs.get("decisions")
                                    else "none") + ".", "",
            "Built with: `python3 -m famref.round2 build " + " ".join(_rel(model.root, p) for p in res_files) + "`", ""]
    out += ["| File | Target | Send on revision | Updates | Edits | Weight | Cells | Rows deleted | Rows inserted |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for name, updates in wave.files.items():
        edits = [e for u in updates for e in u]
        dele = sum(int(e["rows"].split(":")[1]) - int(e["rows"].split(":")[0]) + 1
                   for e in edits if e["kind"] == "deleteRows")
        ins = sum(e["count"] for e in edits if e["kind"] == "insertRows")
        if name in ("master.json", "glossary_master.json"):
            target = "master list (category tabs)" if name == "master.json" else "master list, Glossary tab"
            rev = LIVE_REVISIONS["master"]
        else:
            target, rev = f"workbook {name[:2]} {tabs[name]}", LIVE_REVISIONS[name[:2]]
        out.append(f"| `{name}` | {target} | {rev} | {len(updates)} | {len(edits)} | {sum(map(weight, edits))} | "
                   f"{sum(map(cells, edits))} | {dele} | {ins} |")
    same = [nums[t] for t in model.books if f"{nums[t]}.json" not in wave.files]
    out += ["", f"Workbooks {', '.join(same) or 'none'} do not change. `master.json` sends its cell writes first; "
            "its last update re-sorts the touched guidance blocks (read the writes back before it). "
            "`glossary_master.json` also goes to the master list (its Glossary tab): send it after `master.json`, on "
            "the revision that one ends on. In each workbook file the page edits come first (each sheet bottom-up), "
            "then the Glossary writes (B Designer country, E Operators). New heading rows take row 2's heading "
            "format with copyCells.", ""]
    stages = dict(model.stages)
    order = [s for s, _ in model.stages]
    # Step 1: phase A.
    out += [f"## {STEP_TITLES['decisions']} (decision 11 of PHASE-B.md)", ""]
    out += ["Data changed since the fix wave (data/as_fixwave -> data/):", ""] + (data_changes(model.root) or ["- none"]) + [""]
    if model.log["decisions"]:
        out += ["Designer moves (data/designer_moves.tsv):", ""] + [f"- {x}" for x in model.log["decisions"]] + [""]
    diff = snapshot_diff(stages["live"], stages["decisions"], nums)
    out += ["Changes (row numbers before and after this step):", ""] + (diff or ["- none"]) + [""]
    # Phase B, by decision: every applied result or correction line with the rows and cells it changed.
    out += _decision_lines(model, nums)
    # Result lines and corrections in full.
    out += [f"## {STEP_TITLES['results']}", "",
            "Designer lines follow round 2's rule: the designer gets an Operators code only when the line says "
            "\"designer used: yes\" (otherwise the row is filled as an export, with no code). A designer line also "
            "fills every pending moved row under its heading. Check lines are answers for the controller.", ""]
    out += [f"Applied ({len(model.accepted)}):", ""] + ([f"- {x}" for x in model.log["results"]] or ["- none"]) + [""]
    out += [f"Not applied ({len(model.rejected)}):", ""] + ([
        f"- {Path(f).name}: {r.get('kind')} {r.get('family')} / {r.get('designation')} "
        f"{r.get('operator_code')}: {why}" for f, r, why in model.rejected] or ["- none"]) + [""]
    locals_ = local_designation_lines(model)
    out += [f"Local designations in the applied designer lines, not written ({len(locals_)}; a designer row's "
            "column D is not written this round):", ""] + (locals_ or ["- none"]) + [""]
    drops = [d for d in model.dropped if d["mode"] == "drop"]
    compares = [d for d in model.dropped if d["mode"] == "compare"]
    out += [f"Dropped by research/round2/drop.tsv ({len(drops)}):", ""] + ([
        f"- {d['file']}: {d['line'].get('kind')} {d['line'].get('family')} / {d['designation']} "
        f"{d['operator_code'] or '(no code)'}: {d['reason']}" for d in drops] or ["- none"]) + [""]
    out += [f"Compared with the live designer row, not applied ({len(compares)}):", ""] + ([
        f"- {d['file']}: {d['line'].get('family')} / {d['designation']}: {d['differences']} ({d['reason']})"
        for d in compares]
        or ["- none"]) + [""]
    out += [f"## {STEP_TITLES['corrections']}", ""]
    out += [f"- {o}: {t}" for o, t in model.corrections] or ["- no corrections file or no lines"]
    out += [""]
    out += _export_lines(model, nums)
    out += left_as_live_lines(model)
    out += _sort_lines(model, wave)
    out += ["## Live sheet changes (all steps)", "",
            "Live rows are the rows as they are now (after the fix wave); new rows are after this round's edits.", ""]
    live = stages["live"]
    out += snapshot_diff(live, stages[order[-1]], nums, ("live", "new")) or ["- none"]
    page_rows = [ln for ln in snapshot_diff(live, stages[order[-1]], nums) if not ln.startswith(("- master", "- workbook"))]
    out += ["", "## Counts", "",
            f"- Page row lines: {sum(': removed' in x for x in page_rows)} removed, "
            f"{sum(': added' in x for x in page_rows)} added, "
            f"{sum(': removed' not in x and ': added' not in x for x in page_rows)} rewritten.",
            f"- Master rows with changed cells: {len(master_diff_lines(live.master, model.master))}; "
            f"block sorts: {sum(e['kind'] == 'sortRows' for e in wave.master) // 2}.",
            f"- Glossary rows changed: {len(glossary_diff_lines(live.books, model.books, nums))} (in the workbooks; "
            "Designer country and Operators also in the master Glossary).",
            f"- Results: {len(model.accepted)} applied, {len(model.rejected)} not applied. Corrections: "
            f"{sum(o == 'applied' for o, _ in model.corrections)} applied, "
            f"{sum(o == 'rejected' for o, _ in model.corrections)} rejected.", ""]
    return "\n".join(out) + "\n"


def _decision_lines(model, nums) -> list[str]:
    """Per PHASE-B decision: its result and correction lines and the rows and cells each changed."""
    if not model.steps and not model.titles:
        return []
    out = ["## Phase B, by decision", "",
           "Each line below is one applied result or correction line; its changes are listed with the row numbers "
           "just before and after that line (the live row numbers are under \"Live sheet changes\").", ""]
    prev = dict(model.stages)["decisions"]
    diffs, prev_of = [], {}
    for st in model.steps:
        diffs.append((st, snapshot_diff(prev, st["snapshot"], nums)))
        prev_of[id(st)] = prev
        prev = st["snapshot"]
    keys = sorted(set(model.titles) | {st["decision"] for st in model.steps if st["decision"]},
                  key=lambda k: (int(k) if k.isdigit() else 999, k))
    for key in keys:
        mine = [(st, d) for st, d in diffs if st["decision"] == key]
        out += [f"### Decision {key}: {model.titles.get(key, '')}", ""]
        if not mine:
            out += ["- No line is tagged with this number" + (": see step 1 above." if key == "11" else
                                                             "; see its title."), ""]
            continue
        for st, d in mine:
            out += [f"- {st['kind']} {st['label']}"] + [f"  {x}" for x in (d or ["- (no sheet change)"])]
            if st.get("swept"):
                out += ["  - Pending moved rows this line also filled (decision 19: kept as built; G takes the "
                        "designer's own code when designer used: yes): "
                        + "; ".join(_swept_row(prev_of[id(st)], st["snapshot"], store) for store in st["swept"])]
        removed = [r for r in model.removed_codes if r["decision"] == key]
        if removed:
            out += [f"- G codes out (designer used: no): " + "; ".join(f"{r['store']} {r['code']}" for r in removed)]
        out += [""]
    other = [(st, d) for st, d in diffs if not st["decision"]]
    if other:
        out += ["### Other result lines (PHASE-B: apply all other designer_dates / operators lines)", ""]
        for st, d in other:
            out += [f"- {st['kind']} {st['label']}"] + [f"  {x}" for x in (d or ["- (no sheet change)"])]
        out += [""]
    return out


def _export_lines(model, nums) -> list[str]:
    """Every code "designer used: no" takes out: master G per row, and the Glossary Operators."""
    out = ["## \"designer used: no\": codes taken out", ""]
    if not model.exports:
        return out + ["- none", ""]
    for r in model.removed_codes:
        out.append(f"- master G of {r['store']}: {r['code']} out ({r['sheet']} / {r['heading']}"
                   + (f", decision {r['decision']}" if r["decision"] else "") + ")")
    live = dict(model.stages)["live"]
    for x in model.exports:
        g_old = next(g for g in live.books[x["tab"]].glossary if g.sheet_name == x["sheet"])
        g_new = next(g for g in model.books[x["tab"]].glossary if g.sheet_name == x["sheet"])
        gone = sorted(set(filter(None, g_old.operators.split(", "))) - set(filter(None, g_new.operators.split(", "))))
        kept = sorted(x["codes"] & set(filter(None, g_new.operators.split(", "))))
        out.append(f"- {x['sheet']} / {x['heading']}: Glossary Operators "
                   + (f"lose {', '.join(gone)}" if gone else "lose nothing")
                   + (f" (other rows on the page keep {', '.join(kept)})" if kept else ""))
    if not model.removed_codes:
        out.append("- no master G code had to come out")
    return out + [""]


def _swept_row(before, after, store) -> str:
    """'<tab> row <n> (<store>): G <old> -> <new>, O/P <old> -> <new>' for one master row."""
    o = next(r for r in before.master if r.store == store)
    n = next(r for r in after.master if r.store == store)
    return (f"{n.tab} row {n.row} ({store}): G {_cell(o.operators, 40)} -> {_cell(n.operators, 40)}, O/P "
            f"{o.ioc if o.ioc is not None else 'blank'}/{o.foc if o.foc is not None else 'blank'} -> {n.ioc}/{n.foc}")


def local_designation_lines(model) -> list[str]:
    """M1: designer lines carry local designations that are not written (a designer row's column D
    is not written this round)."""
    from famref.research import DESIGNER_KINDS

    out = []
    for res in model.accepted:
        if res["kind"] in DESIGNER_KINDS and (res.get("local_designation") or "").strip():
            out.append(f"- {res['family']} / {res['designation']}: {res['local_designation'].strip()!r}")
    return out


def left_as_live_lines(model) -> list[str]:
    """Items this build leaves as they are live, on purpose."""
    out = ["## Left as live", "",
           "- Penguin Mk 2 Mod 7: the USA row and the Spain row keep first test 1990 (the Techeval/Opeval figure that "
           "decision 14 says is not a first test); the owner has not ruled (review M6).",
           "- AIM-9JULI: its designer row (\"research pending\") and its master row spa_aim-9juli (dates, G) stay as they "
           "are live: researched again first, sent later in a batch of their own (ruling 21; the line is dropped above)."]
    return out + [""]
