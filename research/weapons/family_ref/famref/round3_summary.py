"""out/round3/SUMMARY.md: what round 3 changes, step by step (split_own, results, corrections), by
ruling, and what each file does to the live sheets."""
from __future__ import annotations

from pathlib import Path

from famref.round2_summary import _rel, _sort_lines, _swept_row, glossary_diff_lines, master_diff_lines, snapshot_diff


def _files_table(model, wave) -> list[str]:
    from famref.edits import cells, weight
    from famref.research import workbook_numbers

    nums = workbook_numbers(model.books)
    tabs = {nums[t]: t for t in model.books}
    out = ["| File | Target | Send on revision | Updates | Edits | Weight | Cells | Rows deleted | Rows inserted |",
           "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for name, updates in wave.files.items():
        edits = [e for u in updates for e in u]
        dele = sum(int(e["rows"].split(":")[1]) - int(e["rows"].split(":")[0]) + 1
                   for e in edits if e["kind"] == "deleteRows")
        ins = sum(e["count"] for e in edits if e["kind"] == "insertRows")
        stem, rev = name.split(".")[0], int(name.split(".")[1][len("base"):])
        target = ("master list (category tabs)" if stem == "master" else "master list, Glossary tab"
                  if stem == "glossary_master" else f"workbook {stem} {tabs[stem]}")
        out.append(f"| `{name}` | {target} | {rev} | {len(updates)} | {len(edits)} | {sum(map(weight, edits))} | "
                   f"{sum(map(cells, edits))} | {dele} | {ins} |")
    return out


def _step_lines(model, nums, key) -> list[str]:
    """Each applied line of a ruling, with what it changed (row numbers just before and after it)."""
    out = []
    prev = dict(model.stages)["live"]
    for st in model.steps:
        if st["decision"] == key:
            d = snapshot_diff(prev, st["snapshot"], nums)
            out += [f"- {st['kind']} {st['label']}"] + [f"  {x}" for x in (d or ["- (no sheet change)"])]
            if st.get("swept"):
                out += ["  - Pending moved rows this line also filled: "
                        + "; ".join(_swept_row(prev, st["snapshot"], s) for s in st["swept"])]
        prev = st["snapshot"]
    return out


def _by_ruling(model, nums) -> list[str]:
    out = ["## By ruling", "",
           "Each line below is one applied result or correction line; its changes are listed with the row numbers "
           "just before and after that line (the live row numbers are under \"Live sheet changes\").", ""]
    keys = sorted(set(model.titles) | {st["decision"] for st in model.steps if st["decision"]},
                  key=lambda k: (int(k) if k.isdigit() else 999, k))
    for key in keys:
        out += [f"### Ruling {key}: {model.titles.get(key, '')}", ""]
        lines = _step_lines(model, nums, key)
        out += (lines or ["- No line is tagged with this number; see its title."]) + [""]
    other = _step_lines(model, nums, "")
    if other:
        out += ["### Result lines applied as researched (no ruling)", ""] + other + [""]
    return out


def _code_lines(model) -> list[str]:
    out = ["## Master Operators (G) codes that follow moved or deleted rows", ""]
    # From round 4 on, the earlier rounds' changes carry over (still in effect); list this round's.
    carried = len(model.fw.base.code_changes) if model.round >= 4 else 0
    changes = model.code_changes[carried:]
    if not changes:
        out.append("- none")
    for op, store, code, why in changes:
        out.append(f"- {code} {'into' if op == 'add' else 'out of'} the G of {store} ({why})")
    if carried:
        out.append(f"- (the {carried} changes of earlier rounds carry over and stay in effect)")
    return out + [""]


def summary_markdown(model, wave, spec=None) -> str:
    from famref.research import workbook_numbers
    from famref.round3 import SPEC

    spec = spec or SPEC
    n, revisions = spec.number, spec.revisions
    nums = workbook_numbers(model.books)
    stages = dict(model.stages)
    res_files = model.inputs["results"]
    out = [f"# Round {n}: edits for the live sheets", "",
           "Nothing here has been sent. Each file is a list of updates (each a list of edits, within 64 edit "
           "weight and 5,000 cells; insertRows/deleteRows weigh 4 per row). Send the updates of a file in order, "
           "each on the latest revision; each file name gives the revision its first update goes on.", "",
           f"Base: the live state after {spec.after} (master rev " + str(revisions["master"]) + "; workbooks "
           + ", ".join(f"{k}={v}" for k, v in revisions.items() if k != "master") + "). "
           + spec.base_note + " Every edit below is a diff from that state.", "",
           "Inputs: results " + (", ".join(f"`{_rel(model.root, p)}`" for p in res_files) if res_files else "none")
           + "; corrections " + (f"`{_rel(model.root, model.inputs['corrections'])}`" if model.inputs["corrections"]
                                 else "none")
           + "; drops " + (f"`{_rel(model.root, model.inputs['drops'])}`" if model.inputs.get("drops") else "none")
           + "; ruling tags " + (f"`{_rel(model.root, model.inputs['decisions'])}`" if model.inputs.get("decisions")
                                 else "none") + ".", "",
           f"Built with: `python3 -m famref.round{n} build " + " ".join(_rel(model.root, p) for p in res_files) + "`",
           ""]
    out += _files_table(model, wave)
    same = [nums[t] for t in model.books if not any(n.startswith(f"{nums[t]}.") for n in wave.files)]
    out += ["", f"Workbooks {', '.join(same) or 'none'} do not change. The master file sends its cell writes first; "
            "a last update re-sorts the touched guidance blocks, if any. The master Glossary file also goes to the "
            "master list (its Glossary tab): send it after the master file, on the revision that one ends on. In each "
            "workbook file the page edits come first (each sheet bottom-up), then the Glossary writes.", ""]
    out += ["## Step 1: split_own and move_designer (before the results)", "",
            "These corrections run first, so that own-use result lines find their own rows (ruling 1) and designer "
            "lines find the designer's row (ruling 25).", ""]
    out += snapshot_diff(stages["live"], stages["structure"], nums) or ["- none"]
    out += [""] + _by_ruling(model, nums)
    out += [f"## Step 2: round-{n} research results", "",
            "Designer lines follow round 2's rule (the designer gets an Operators code only when the line says "
            "\"designer used: yes\"). An operators line for the designer's own code fills or updates the heading's own "
            "row, never the designer row. A check line with a local designation writes column D of the designer row; "
            "other check lines are answers for the controller.", ""]
    if n >= 4:
        out += ["Round 4 adds three rules. A designer line whose FOC is blank or only derived (\"FOC = IOC + 2\") "
                "fills the IOC of a row that had a sourced FOC and no IOC, and that FOC stays, with its source and a "
                "basis that says where it comes from (ruling 10). \"Designer use not established\" leaves the designer "
                "row's code as it stands (ruling 21). A designer line keeps the master note (a combined entry) that the "
                "page showed under the row's sources.", ""]
    out += [f"Applied ({len(model.accepted)}):", ""] + ([f"- {x}" for x in model.log["results"]] or ["- none"]) + [""]
    out += [f"Not applied ({len(model.rejected)}):", ""] + ([
        f"- {Path(f).name}: {r.get('kind')} {r.get('family')} / {r.get('designation')} "
        f"{r.get('operator_code')}: {why}" for f, r, why in model.rejected] or ["- none"]) + [""]
    drops = [d for d in model.dropped if d["mode"] == "drop"]
    compares = [d for d in model.dropped if d["mode"] == "compare"]
    out += [f"Dropped by research/round{n}/drop.tsv ({len(drops)}):", ""] + ([
        f"- {d['file']}: {d['line'].get('kind')} {d['line'].get('family')} / {d['designation']} "
        f"{d['operator_code'] or '(no code)'}" + (f" (IOC {d['ioc']})" if d.get("ioc") else "") + f": {d['reason']}"
        for d in drops] or ["- none"]) + [""]
    if compares:
        out += [f"Compared with the live designer row, not applied ({len(compares)}):", ""] + [
            f"- {d['file']}: {d['line'].get('family')} / {d['designation']}: {d['differences']} ({d['reason']})"
            for d in compares] + [""]
    out += [f"## Step 3: corrections (research/round{n}/corrections.tsv)", ""]
    out += [f"- {o}: {t}" for o, t in model.corrections] or ["- no corrections file or no lines"]
    out += [""] + _code_lines(model) + _sort_lines(model, wave)
    if n >= 5:
        from famref.round3 import master_mismatches

        found = master_mismatches(model)
        out += ["## Page rows against their live master rows", "",
                "Every page row backed by a master row (the row a master row is, in that row's country) is compared "
                "with the master row's IOC, FOC and first test after this round's edits (as page / master).", ""]
        out += [f"- {x}" for x in found] or ["- none: every such page row matches its master row"]
        out += [""]
    out += ["## Live sheet changes (all steps)", "",
            f"Live rows are the rows as they are now (after {spec.after}); new rows are after this round's edits.", ""]
    live, last = stages["live"], stages["corrections"]
    out += snapshot_diff(live, last, nums, ("live", "new")) or ["- none"]
    page_rows = [ln for ln in snapshot_diff(live, last, nums) if not ln.startswith(("- master", "- workbook"))]
    out += ["", "## Counts", "",
            f"- Page row lines: {sum(': removed' in x for x in page_rows)} removed, "
            f"{sum(': added' in x for x in page_rows)} added, "
            f"{sum(': removed' not in x and ': added' not in x for x in page_rows)} rewritten.",
            f"- Master rows with changed cells: {len(master_diff_lines(live.master, model.master))}; "
            f"block sorts: {sum(e['kind'] == 'sortRows' for e in wave.master) // 2}.",
            f"- Glossary rows changed: {len(glossary_diff_lines(live.books, model.books, nums))}.",
            f"- Results: {len(model.accepted)} applied, {len(model.rejected)} not applied, {len(drops)} dropped. "
            f"Corrections: {sum(o == 'applied' for o, _ in model.corrections)} applied, "
            f"{sum(o == 'rejected' for o, _ in model.corrections)} rejected.", ""]
    return "\n".join(out) + "\n"
