"""Edit files for later research rounds, against the live sheets in layout V2 (famref.layout).

After the layout migration (famref.migrate_layout) is sent, a later round's model is a set of
books (pages and Glossaries) and a master. `layout_outputs` turns the change from the live state
into edits: the pages and Glossaries are rendered in V2 before and after and diffed
(famref.sheetdiff), the master list and its Glossary tab keep their layout and use round 2's
functions unchanged. Rounds 2-5 stay on their V1 path and are not touched.
"""
from __future__ import annotations

import dataclasses
from pathlib import Path

from famref.families import ROOT
from famref.layout import V2, Layout, Rendered, guidance_order, page_row_number, render_glossary, render_page
from famref.links import family_linker, load_fragments, load_workbooks, page_link
from famref.round2 import Outputs, master_edits, master_glossary_cell_edits
from famref.round3 import LiveState
from famref.sheetdiff import grid, rendered_diff_edits, simulate_rendered

PAGE_HEADING_SOURCE = "A3:K3"      # the first variant heading of a V2 page
GLOSSARY_HEADING_SOURCE = "A2:E2"  # the first group row of a V2 Glossary
GLOSSARY = "Glossary"


@dataclasses.dataclass
class LayoutLiveState(LiveState):
    """The live state after the layout migration: the round-5 content, in layout V2."""
    layout: Layout = V2


def live_after_layout(root: Path = ROOT, r5: LiveState | None = None) -> LayoutLiveState:
    """The round-5 live state (famref.round5.live_after_round5), marked as layout V2."""
    from famref.round5 import live_after_round5

    s = r5 or live_after_round5(root)
    return LayoutLiveState(s.base, s.books, s.live)


def v2_row_number(rows: list, index: int) -> int:
    """The V2 sheet row of page model row `index` (for reports and summaries; never `index + 2`)."""
    return page_row_number(rows, index, V2)


def glossary_row_numbers(rendered: list[Rendered], index: int) -> list[int]:
    """The V2 Glossary sheet rows of Glossary row `index` (one per guidance type of the family)."""
    return [n for n, r in enumerate(rendered, 1) if r.kind == "data" and r.index == index]


def _sheet_edits(tab: str, sheet: str, render, source: str, problems: list[str]) -> list[dict]:
    """The diff of one sheet; `render()` returns its (old, new) renderings. Any ValueError, from
    rendering, diffing or simulating, becomes a line in `problems` naming the tab and the sheet."""
    try:
        old, new = render()
        edits = rendered_diff_edits(sheet, old, new, source)
        if simulate_rendered(old, edits, sheet) != grid(new):
            raise ValueError(f"{sheet}: the edits do not turn the live sheet into the new one")
    except ValueError as e:
        msg = str(e)
        problems.append(msg if msg.startswith(f"{tab} / ") else f"{tab} / {sheet}: {msg}")
        return []
    return edits


def layout_outputs(live: LayoutLiveState, books_after: dict, master_after: list, root: Path = ROOT) -> Outputs:
    """The edits from the live state (layout V2) to `books_after` and `master_after`, packed.

    Each page and each Glossary is rendered in V2 before and after, diffed, and the diff simulated
    against the new rendering. A sheet that cannot be placed or does not simulate contributes no
    edits and a line in `problems`, naming the workbook tab and the sheet. Nothing may be written
    when `problems` is not empty."""
    from famref.edits import pack_updates

    if live.layout is not V2:
        raise ValueError(f"layout_outputs needs layout V2, got {live.layout.name}")
    problems: list[str] = []
    workbooks: dict[str, list[dict]] = {}
    nums: dict[str, str] = {}
    for n, w in load_workbooks(root).items():
        tab = w["tab"]
        old, new = live.books[tab], books_after[tab]
        if set(old.pages) != set(new.pages):
            raise ValueError(f"{tab}: the set of pages changed")
        nums[tab] = n
        link = page_link(w)
        edits: list[dict] = []
        for sheet in old.pages:
            edits += _sheet_edits(
                tab, sheet,
                lambda sheet=sheet: (render_page(old.pages[sheet], V2, link), render_page(new.pages[sheet], V2, link)),
                PAGE_HEADING_SOURCE, problems)
        frag = load_fragments(root, n)
        edits += _sheet_edits(
            tab, GLOSSARY,
            lambda: (render_glossary(old, V2, guidance_order(live.live, tab), family_linker(w, frag, old)),
                     render_glossary(new, V2, guidance_order(master_after, tab), family_linker(w, frag, new))),
            GLOSSARY_HEADING_SOURCE, problems)
        if edits:
            workbooks[tab] = edits
    master = master_edits(live.live, master_after)
    gl_master = master_glossary_cell_edits(live.books, books_after)
    files = {"master.json": pack_updates([e for e in master if e["kind"] != "sortRows"])
                            + pack_updates([e for e in master if e["kind"] == "sortRows"]),
             "glossary_master.json": pack_updates(gl_master)}
    for tab, edits in workbooks.items():
        files[f"{nums[tab]}.json"] = pack_updates(edits)
    files = {k: [u for u in v if u] for k, v in files.items()}
    return Outputs({k: v for k, v in files.items() if v}, master, workbooks, gl_master, problems)
