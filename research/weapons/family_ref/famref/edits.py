"""Edit lists for the live master sheet (applyEdits payloads); this module never sends them."""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter

from famref.families import (
    real_country, family_of, load_designers, load_local, load_overrides, page_name_source,
)
from famref.load import load_master
from famref.model import MasterRow

MAX_EDITS = 64
MAX_CELLS = 5000
INSERT_WEIGHT = 4
SORT_WEIGHT = 5
MOVE_DATE = "2026-12-14"
HEADER = "Operators"
ROOT = Path(__file__).resolve().parent.parent


def weight(edit: dict) -> int:
    if edit["kind"] in ("addSheet", "deleteSheet", "makeDropdown"):  # the guide: fewer edits if many add a sheet or make a dropdown
        return INSERT_WEIGHT
    if edit["kind"] in ("insertColumns", "insertRows"):
        return INSERT_WEIGHT * edit.get("count", 1)
    if edit["kind"] == "deleteRows":  # weighs like insertRows: 4 per row
        lo, hi = (int(x) for x in edit["rows"].split(":"))
        return INSERT_WEIGHT * (hi - lo + 1)
    return SORT_WEIGHT if edit["kind"] == "sortRows" else 1


def cells(edit: dict) -> int:
    return sum(len(r) for r in edit["rows"]) if edit["kind"] == "writeCells" else 0


def load_codes(path, rows: list[MasterRow]) -> dict[tuple[str, int], str]:
    """(tab, row) -> codes for rows that have codes; the store must match the master row."""
    stores = {(r.tab, r.row): r.store for r in rows if not r.heading}
    out = {}
    seen = set()
    with open(path, encoding="utf-8", newline="") as f:
        for rec in csv.DictReader(f, delimiter="\t"):
            key = (rec["tab"], int(rec["row"]))
            if key not in stores:
                raise ValueError(f"{key} is not a data row in the master list")
            if (rec["store"] or None) != stores[key]:
                raise ValueError(f"{key}: store {rec['store']!r} differs from master {stores[key]!r}")
            if key in seen:
                raise ValueError(f"{key} is given twice in {path}")
            seen.add(key)
            if rec["codes"]:
                out[key] = rec["codes"]
    return out


def _tabs(rows: list[MasterRow]) -> list[str]:
    return list(dict.fromkeys(r.tab for r in rows))


def operator_column_edits(rows: list[MasterRow], codes: dict[tuple[str, int], str]) -> list[dict]:
    """All inserts first, then one writeCells per tab (G1 down to the tab's last row)."""
    tabs = _tabs(rows)
    inserts = [
        {"kind": "insertColumns", "sheet": t, "besideColumn": "F", "side": "right", "count": 1}
        for t in tabs
    ]
    writes = []
    for t in tabs:
        last = max(r.row for r in rows if r.tab == t)
        data = {r.row for r in rows if r.tab == t and not r.heading}
        col = [[HEADER]] + [
            [codes.get((t, n)) if n in data else None] for n in range(2, last + 1)
        ]
        writes.append({"kind": "writeCells", "sheet": t, "topLeft": "G1", "rows": col})
    return inserts + writes


def pack_updates(edits: list[dict]) -> list[list[dict]]:
    """Split in order into updates within the edit-weight and cell limits."""
    return pack_groups([[e] for e in edits])


def pack_groups(groups: list[list[dict]]) -> list[list[dict]]:
    """Like pack_updates, but each group of edits stays whole in one update (a move's writes, an
    insert with its write). A group (or edit) too big for one update raises ValueError."""
    updates: list[list[dict]] = [[]]
    w = c = 0
    for g in groups:
        gw, gc = sum(map(weight, g)), sum(map(cells, g))
        if gw > MAX_EDITS or gc > MAX_CELLS:
            raise ValueError(f"edits too big for one update (weight {gw}, cells {gc}): {g[0]}")
        if updates[-1] and (w + gw > MAX_EDITS or c + gc > MAX_CELLS):
            updates.append([])
            w = c = 0
        updates[-1].extend(g)
        w += gw
        c += gc
    return updates


def check_payload(rows: list[MasterRow], codes: dict[tuple[str, int], str]) -> dict:
    """What the controller compares against the live sheet."""
    tabs = {}
    for t in _tabs(rows):
        tr = [r for r in rows if r.tab == t]
        tabs[t] = {
            "stores": [[r.row, r.store] for r in tr],
            "expected_G2_G15": [
                codes.get((t, n)) if any(r.row == n and not r.heading for r in tr) else None
                for n in range(2, 16)
            ],
        }
    return tabs


# --- group B/C moves --------------------------------------------------------------------
# Header text in the downloaded master (before the Operators column) -> field.
_BC_HEADERS = {
    "Country": "country", "Store": "store", "First test": "first_test",
    "In service (IOC)": "ioc", "FOC": "foc", "Date sources": "date_sources",
    "Date basis": "date_basis", "Sources / notes": "notes",
}
LIVE_PLAIN = {"country": "B", "store": "H", "first_test": "N", "ioc": "O", "foc": "P",
               "date_sources": "Q", "date_basis": "R", "notes": "S"}
LIVE_PODS = {**LIVE_PLAIN, "date_sources": "R", "date_basis": "S", "notes": "T"}
PODS = "Pods and racks"


def live_columns(master_path, tab: str) -> dict[str, str]:
    """field -> live column letter: downloaded header position, +1 for columns right of F."""
    wb = openpyxl.load_workbook(master_path, read_only=True)
    header = next(wb[tab].iter_rows(values_only=True, max_row=1))
    out = {}
    for i, h in enumerate(header):
        field = _BC_HEADERS.get(str(h).strip()) if h else None
        if field:
            out[field] = get_column_letter(i + 1 + (1 if i >= 6 else 0))
    expected = LIVE_PODS if tab == PODS else LIVE_PLAIN
    if out != expected:
        raise ValueError(f"{tab}: live columns {out} differ from the expected {expected}")
    return out


def _key(text: str | None) -> str:
    text = re.sub(r"^K?AN/", "", (text or "").strip().upper())
    return re.sub(r"[^A-Z0-9]", "", text)


def load_moves(path, active_only: bool = True) -> list[dict]:
    """The approved group B/C moves. A move with a `reversed` entry (moved back, kept as a
    record) is left out unless active_only is False."""
    with open(path, encoding="utf-8", newline="") as f:
        moves = list(csv.DictReader(f, delimiter="\t"))
    return [m for m in moves if not (active_only and (m.get("reversed") or "").strip())]


def load_designer_moves(path) -> list[dict]:
    """Round-2 moves (data/designer_moves.tsv): a master row goes to its designer country, and the
    hidden sheet's copy of the designer (designer_copy, a store) is that designer's row on the
    page. A missing file is empty."""
    path = Path(path)
    if not path.exists():
        return []
    with open(path, encoding="utf-8", newline="") as f:
        return [{k: (v or "").strip() for k, v in m.items()} for m in csv.DictReader(f, delimiter="\t")]


def designer_row(move: dict, row: MasterRow, rows: list[MasterRow], local: dict[str, str]) -> MasterRow | None:
    """The new country's master row for the move's base designation, or None (pending)."""
    base = local.get(page_name_source(row)) or re.sub(r"\s*\([^)]*\)\s*$", "", move["base_designation"])
    key = _key(base)
    hits = [
        r for r in rows
        if r.tab == row.tab and not r.heading and r is not row and r.name
        and real_country(r.country) == real_country(move["new_country"]) and _key(r.name) == key
    ]
    if len(hits) > 1:
        raise ValueError(f"{row.tab} row {row.row}: several designer rows for {base!r}: {[h.row for h in hits]}")
    return hits[0] if hits else None


def block_range(rows: list[MasterRow], tab: str, n: int) -> tuple[int, int]:
    """Data rows of the guidance block holding row n (between heading rows)."""
    tr = sorted((r for r in rows if r.tab == tab), key=lambda r: r.row)
    start = max(r.row for r in tr if r.heading and r.row < n) + 1
    later = [r.row for r in tr if r.heading and r.row > n]
    end = (min(later) - 1) if later else max(r.row for r in tr)
    return start, end


def _plan(rows, local, designers, moves=None, overrides=None, by_design=None, master_path=None):
    moves = moves if moves is not None else load_moves(ROOT / "data" / "bc_moves.tsv")
    if overrides is None:
        overrides = load_overrides(ROOT / "data" / "family_overrides.tsv")
    if by_design is None:
        by_design = load_designers(ROOT / "data" / "designation_designers.tsv")
    master_path = master_path or ROOT / "input" / "master.xlsx"
    by_pos = {(r.tab, r.row): r for r in rows}
    plan = []
    for m in moves:
        row = by_pos[(m["tab"], int(m["row"]))]
        if row.heading or (row.store or "") != m["store"] or row.country != m["old_country"]:
            raise ValueError(f"{m['tab']} row {m['row']}: master row differs from the approved move")
        src = page_name_source(row)
        expected = by_design.get(local.get(src, src)) or None
        family = family_of(row, local, overrides)
        if expected is None:
            expected = designers.get(family)
        if expected is not None and real_country(expected) != real_country(m["new_country"]):
            raise ValueError(f"{m['tab']} row {m['row']}: designer of {family!r} is {expected}, move says {m['new_country']}")
        d = designer_row(m, row, rows, local)
        if d is not None and not isinstance(d.ioc, int):
            d = None  # a designer row without an IOC year has no dates to give: pending
        plan.append((m, row, family, d))
    return plan, live_columns(master_path, PODS), master_path


def bc_edits(rows, local, designers, moves=None, overrides=None, by_design=None, master_path=None) -> list[dict]:
    """Writes for every approved move, then two stable sorts per touched guidance block."""
    groups, sorts = bc_edit_groups(rows, local, designers, moves, overrides, by_design, master_path)
    return [e for g in groups for e in g] + sorts


def bc_edit_groups(rows, local, designers, moves=None, overrides=None, by_design=None, master_path=None):
    """(one group of writes per move, the sorts): pack the groups with pack_groups so that a
    move's writes never straddle two updates."""
    plan, _, master_path = _plan(rows, local, designers, moves, overrides, by_design, master_path)
    groups, blocks = [], {}
    for m, row, family, d in plan:
        writes = []
        tab, n = m["tab"], row.row
        cols = live_columns(master_path, tab)
        note = (f"Moved {MOVE_DATE}: {m['old_country']}'s research (dates, sources) is on the "
                f"{family} page of ALM weapon reference: {tab}."
                + ("" if d else " Designer dates: research pending."))
        notes = f"{row.notes} {note}" if row.notes else note
        dates = [d.first_test, d.ioc, d.foc] if d else [None] * 3
        basis = [d.date_sources, d.date_basis] if d else [None] * 2
        w = lambda col, vals: {"kind": "writeCells", "sheet": tab, "topLeft": f"{col}{n}", "rows": [vals]}
        writes.append(w(cols["country"], [m["new_country"]]))
        writes.append(w(cols["first_test"], dates))
        if tab == PODS:
            writes.append(w(cols["date_sources"], basis + [notes]))
        else:  # Q, R, S are adjacent: Date sources, Date basis, notes
            writes[-1]["rows"][0] += basis + [notes]
        groups.append(writes)
        blocks.setdefault(tab, set()).add(block_range(rows, tab, n))
    sorts = []
    for tab, ranges in blocks.items():
        for lo, hi in sorted(ranges):
            for col in ("C", "B"):
                sorts.append({"kind": "sortRows", "sheet": tab, "rows": f"{lo}:{hi}",
                              "byColumn": col, "direction": "ascending"})
    return groups, sorts


def bc_check(rows, local, designers, **kw) -> dict:
    """Per tab: expected live Store/notes before the write, and the cells to read back after."""
    plan, _, master_path = _plan(rows, local, designers, **kw)
    out: dict = {}
    for m, row, family, d in plan:
        cols = live_columns(master_path, m["tab"])
        t = out.setdefault(m["tab"], {"stores": [], "notes_before": [], "after": []})
        t["stores"].append([row.row, row.store])
        t["notes_before"].append([row.row, row.notes])
        t["after"].append({
            "row": row.row, "country": m["new_country"],
            "date_cols": [cols["first_test"], cols["ioc"], cols["foc"]],
            "dates": [d.first_test, d.ioc, d.foc] if d else [None] * 3,
            "notes_col": cols["notes"], "designer_row": d.row if d else None,
        })
    return out


def bc_table(rows, local, designers, **kw) -> list[tuple]:
    plan, _, _ = _plan(rows, local, designers, **kw)
    return [(m["tab"], int(m["row"]), page_name_source(row), m["old_country"], m["new_country"],
             family, d.row if d else None) for m, row, family, d in plan]


def main_bc() -> int:
    rows = load_master(ROOT / "input" / "master.xlsx")
    local = load_local(ROOT / "data" / "local_designations.tsv")
    designers = load_designers(ROOT / "data" / "designers.tsv")
    groups, sorts = bc_edit_groups(rows, local, designers)
    # Sorts start their own update, so the controller can read the writes back before rows move.
    updates = pack_groups(groups) + pack_updates(sorts)
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    (out / "edits_bc.json").write_text(json.dumps(updates, ensure_ascii=False), encoding="utf-8")
    (out / "edits_bc_check.json").write_text(
        json.dumps(bc_check(rows, local, designers), ensure_ascii=False, indent=1), encoding="utf-8")
    for tab, n, name, old, new, fam, drow in bc_table(rows, local, designers):
        print(f"{tab} {n} {name}: {old} -> {new} [{fam}] designer row {drow or 'pending'}")
    for i, u in enumerate(updates, 1):
        print(f"update {i}: {len(u)} edits, weight {sum(map(weight, u))}, cells {sum(map(cells, u))}")
    return 0


def main(argv: list[str]) -> int:
    if argv == ["bc"]:
        return main_bc()
    if argv != ["operators"]:
        print("usage: python3 -m famref.edits operators|bc", file=sys.stderr)
        return 2
    rows = load_master(ROOT / "input" / "master.xlsx")
    codes = load_codes(ROOT / "data" / "operators_final.tsv", rows)
    updates = pack_updates(operator_column_edits(rows, codes))
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    (out / "edits_operators.json").write_text(json.dumps(updates, ensure_ascii=False), encoding="utf-8")
    (out / "edits_operators_check.json").write_text(
        json.dumps(check_payload(rows, codes), ensure_ascii=False, indent=1), encoding="utf-8"
    )
    for i, u in enumerate(updates, 1):
        print(f"update {i}: {len(u)} edits, weight {sum(map(weight, u))}, cells {sum(map(cells, u))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
