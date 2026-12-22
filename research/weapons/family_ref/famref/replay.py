"""Step 0 of the final fix wave: replay what was sent, so the model equals the live sheets.

The live family pages are the rev-203 import, then page_fix_03, then the accepted research
results applied batch by batch in the order they were sent. The live master is the rev-212
snapshot plus the cells those batches wrote. `replay()` rebuilds that state with the data and
rules the sheets were built from (build_all(as_sent=True)) and recomputes every edit file that
was sent, so a test can prove the model equal to out/applied.

`replay_fixwave()` goes on to the state after the final fix wave (master rev 225): the fix wave's
corrected model, rebuilt from the data it was built from (data/as_fixwave), recomputes every file
in out/fixwave, and the live master takes those writes and the RB 75T block sort.
"""
from __future__ import annotations

import dataclasses
from pathlib import Path

from famref.edits import PODS, LIVE_PLAIN, LIVE_PODS, pack_updates
from famref.families import ROOT, data_dir, load_designers
from famref.load import load_master
from famref.model import MasterRow

# (batch folder in out/applied, result chunks applied in it), in the order they were sent.
SENT_BATCHES = (
    ("01", ("chunk_01",)),
    ("02", ("chunk_02", "chunk_03")),
    ("03", ("chunk_04", "chunk_05")),
    ("07", ("chunk_06", "chunk_07")),
    ("final", ("chunk_08", "chunk_09", "chunk_10", "chunk_11", "chunk_11b")),
)
PAGE_FIX_BATCH = "03"  # page_fix_03.json went out first in batch 03
LIVE_MASTER = ROOT / "input" / "master_rev212.xlsx"


@dataclasses.dataclass
class Replay:
    rows: list[MasterRow]           # rev-203 master rows (page positions come from them)
    books: dict                     # tab -> CategoryBook: the live pages and Glossaries
    live: list[MasterRow]           # the live master: rev 212 plus the sent writes
    by_design: dict[str, str]       # designation -> designer used by the sent batches
    sent: dict[str, dict[str, list]]  # batch -> file name -> packed updates, as recomputed
    accepted: list[dict]            # every accepted result line, in sent order


def column_fields(tab: str) -> dict[str, str]:
    """Live master column letter -> MasterRow field (Operators in G, the store columns left out)."""
    cols = LIVE_PODS if tab == PODS else LIVE_PLAIN
    out = {letter: field for field, letter in cols.items() if field != "store"}
    out["G"] = "operators"
    if tab == PODS:
        out["Q"] = "game_dates"
    else:
        out["T"] = "game_dates"
    return out


def apply_master_writes(live: list[MasterRow], edits: list[dict]) -> list[MasterRow]:
    """The live master rows after writeCells edits (by sheet and row number); other kinds raise."""
    from openpyxl.utils import column_index_from_string, get_column_letter

    at = {(r.tab, r.row): i for i, r in enumerate(live)}
    out = list(live)
    for e in edits:
        if e["kind"] != "writeCells":
            raise ValueError(f"cannot replay a {e['kind']} on the master")
        col, row = _split(e["topLeft"])
        fields = column_fields(e["sheet"])
        for dy, values in enumerate(e["rows"]):
            i = at[(e["sheet"], row + dy)]
            change = {}
            for dx, v in enumerate(values):
                letter = get_column_letter(column_index_from_string(col) + dx)
                if letter not in fields:
                    raise ValueError(f"{e['sheet']}!{letter}{row + dy}: no field for that column")
                change[fields[letter]] = v
            out[i] = dataclasses.replace(out[i], **change)
    return out


def _split(ref: str) -> tuple[str, int]:
    import re

    col, row = re.fullmatch(r"([A-Z]+)(\d+)", ref).groups()
    return col, int(row)


def batch_results(root: Path, chunks) -> list[dict]:
    from famref.research import load_results

    return load_results([root / "research" / "results" / f"{c}.tsv" for c in chunks])


def replay(root: Path = ROOT) -> Replay:
    """Rebuild the live state from the sent inputs and recompute every sent edit file."""
    from famref.pages import build_all
    from famref.research import (
        apply_to_model, page_fix_edits, research_edits, split_results, workbook_numbers,
    )

    _, imported = build_all(root, as_sent=True, moved_rows=set())
    rows, books = build_all(root, as_sent=True)
    by_design = load_designers(data_dir(root, True) / "designation_designers.tsv")
    nums = workbook_numbers(books)
    sent: dict[str, dict[str, list]] = {b: {} for b, _ in SENT_BATCHES}
    for tab, edits in page_fix_edits(imported, books).items():
        sent[PAGE_FIX_BATCH][f"page_fix_{nums[tab]}.json"] = pack_updates(edits)
    live = load_master(root / "input" / "master_rev212.xlsx")
    accepted_all: list[dict] = []
    for batch, chunks in SENT_BATCHES:
        accepted, _rejected = split_results(batch_results(root, chunks))
        master, pages, glossary = research_edits(accepted, books, rows, live, by_design, as_sent=True)
        sent[batch]["research_edits_master.json"] = pack_updates(master)
        sent[batch]["research_edits_glossary_master.json"] = pack_updates(glossary)
        for tab, edits in pages.items():
            sent[batch][f"research_edits_{nums[tab]}.json"] = pack_updates(edits)
        apply_to_model(accepted, books, rows, live, by_design, as_sent=True)
        live = apply_master_writes(live, master)
        accepted_all += accepted
    return Replay(rows, books, live, by_design, sent, accepted_all)


# --- the live state after the final fix wave -------------------------------------------------
# Live column letter -> MasterRow field, for sortRows keys (the loaded columns only).
SORT_FIELDS = {"A": "guidance", "B": "country", "C": "name", "D": "native", "E": "nato", "F": "nickname",
               "G": "operators", "H": "store", "I": "source"}


def _sort_key(value):
    """Ascending, as Sheets sorts (locale collation, like ICU's root order): numbers, then text,
    blanks last. Text compares character by character: spaces < punctuation < symbols < digits <
    letters, letters without case or accents first ("2 × M2HB" < "2 in rocket pack" <
    "BOX 3" after "Bomb rack"), then case (lower first). Every block of the live master is in
    this (B, C) order (test)."""
    import unicodedata

    if value is None or value == "":
        return (2, [], "")
    if isinstance(value, (int, float)):
        return (0, [(0, value)], "")
    text = str(value)
    primary = []
    for ch in text:
        if ch.isspace():
            primary.append((0, " "))
        elif ch.isdigit():
            primary.append((3, ch))
        elif ch.isalpha():
            primary.append((4, "".join(c for c in unicodedata.normalize("NFD", ch.casefold())
                                       if not unicodedata.combining(c))))
        else:
            primary.append((1 if unicodedata.category(ch).startswith("P") else 2, ch))
    return (1, primary, text.swapcase())


def sort_block(live: list[MasterRow], edit: dict) -> list[MasterRow]:
    """The live master after one sortRows edit: rows lo..hi of the sheet sorted stably, ascending,
    by one column; the rows take their new row numbers, every other row is untouched."""
    if edit["kind"] != "sortRows" or edit.get("direction", "ascending") != "ascending":
        raise ValueError(f"cannot replay {edit}")
    lo, hi = (int(x) for x in edit["rows"].split(":"))
    field = SORT_FIELDS[edit["byColumn"]]
    block = sorted((r for r in live if r.tab == edit["sheet"] and lo <= r.row <= hi), key=lambda r: r.row)
    if [r.row for r in block] != list(range(lo, hi + 1)) or any(r.heading for r in block):
        raise ValueError(f"{edit['sheet']} rows {edit['rows']}: not a block of data rows")
    moved = {id(r): lo + i for i, r in enumerate(sorted(block, key=lambda r: _sort_key(getattr(r, field))))}
    tabs = {t: i for i, t in enumerate(dict.fromkeys(r.tab for r in live))}
    return [dataclasses.replace(r, row=moved[id(r)]) if id(r) in moved else r for r in
            sorted(live, key=lambda r: (tabs[r.tab], moved.get(id(r), r.row)))]


def apply_master_edits(live: list[MasterRow], edits: list[dict]) -> list[MasterRow]:
    """The live master after writeCells and sortRows edits, in order."""
    out = list(live)
    for e in edits:
        out = sort_block(out, e) if e["kind"] == "sortRows" else apply_master_writes(out, [e])
    return out


@dataclasses.dataclass
class FixwaveReplay:
    before: Replay                  # the live state before the fix wave
    rows: list[MasterRow]           # rev-203 master rows (page positions come from them)
    books: dict                     # tab -> CategoryBook: the live pages and Glossaries now
    live: list[MasterRow]           # the live master now (rev 225): the fix wave's writes, then its sort
    by_design: dict[str, str]       # designation -> designer, as the fix wave had it
    accepted: list[dict]            # every accepted result line (sent batches, then the fix wave's)
    files: dict[str, list]          # out/fixwave file name -> packed updates, as recomputed
    model: object                   # famref.fixwave.Model (its master in the rows' pre-sort places)


def replay_fixwave(root: Path = ROOT, rep: Replay | None = None) -> FixwaveReplay:
    """The live state after the final fix wave: the corrected model rebuilt from the data the fix
    wave was built from (data/as_fixwave), its edit files recomputed (tests: equal to out/fixwave
    cell for cell) and the live master moved on by those edits (writes, then the block sort)."""
    from famref.families import FIXWAVE
    from famref.fixwave import corrected_model, wave_outputs

    rep = rep or replay(root)
    model = corrected_model(root, rep, FIXWAVE)
    wave = wave_outputs(rep, model, root, FIXWAVE)
    if wave.problems:
        raise ValueError("fix-wave replay: " + "; ".join(wave.problems))
    live = apply_master_edits(rep.live, wave.master)
    by_design = load_designers(data_dir(root, stage=FIXWAVE) / "designation_designers.tsv")
    return FixwaveReplay(rep, model.rows, model.books, live, by_design, model.accepted, wave.files, model)
