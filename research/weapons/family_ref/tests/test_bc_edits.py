import csv
from pathlib import Path

import pytest

from famref.edits import MAX_EDITS, bc_edits, pack_updates, weight
from famref.families import load_designers, load_local
from famref.load import load_master

ROOT = Path(__file__).resolve().parent.parent
DAY = "Moved 2026-12-14:"


@pytest.fixture(scope="module")
def master():
    return load_master(ROOT / "input" / "master.xlsx")


@pytest.fixture(scope="module")
def edits(master):
    """The Task 8 edits as sent: built from the data as it stood then (data/as_sent; the fix
    wave later moved RB 75T back to Sweden)."""
    from famref.edits import load_moves
    from famref.families import load_overrides

    sent = ROOT / "data" / "as_sent"
    local = load_local(sent / "local_designations.tsv")
    designers = load_designers(sent / "designers.tsv")
    return bc_edits(master, local, designers, moves=load_moves(sent / "bc_moves.tsv"),
                    overrides=load_overrides(sent / "family_overrides.tsv"),
                    by_design=load_designers(sent / "designation_designers.tsv"))


def cell(edits, tab, ref):
    """Value of one cell written for tab, or KeyError."""
    import re
    col, row = re.fullmatch(r"([A-Z]+)(\d+)", ref).groups()
    from openpyxl.utils import column_index_from_string as ci
    for e in edits:
        if e["kind"] != "writeCells" or e["sheet"] != tab:
            continue
        c0, r0 = re.fullmatch(r"([A-Z]+)(\d+)", e["topLeft"]).groups()
        for dy, vals in enumerate(e["rows"]):
            for dx, v in enumerate(vals):
                if (ci(c0) + dx, int(r0) + dy) == (ci(col), int(row)):
                    return v
    raise KeyError(ref)


def test_rb24j_takes_aim9p3_dates(master, edits):
    tab = "Air-to-air missiles"
    designer = next(r for r in master if r.tab == tab and r.name == "AIM-9P-3")
    assert cell(edits, tab, "B34") == "United States"
    assert (cell(edits, tab, "N34"), cell(edits, tab, "O34"), cell(edits, tab, "P34")) == (
        designer.first_test, designer.ioc, designer.foc)
    assert cell(edits, tab, "Q34") == designer.date_sources
    assert cell(edits, tab, "R34") == designer.date_basis
    note = cell(edits, tab, "S34")
    assert note.startswith(next(r for r in master if r.tab == tab and r.row == 34).notes + " ")
    assert note.endswith("Sweden's research (dates, sources) is on the AIM-9 page of ALM weapon "
                         "reference: Air-to-air missiles.")
    assert f" {DAY} " in note and "research pending" not in note


def test_no_designer_row_clears_dates(edits):
    tab = "Air-to-air missiles"
    assert cell(edits, tab, "B29") == "Germany"
    for col in "NOPQR":
        assert cell(edits, tab, f"{col}29") is None
    assert cell(edits, tab, "S29").endswith(" Designer dates: research pending.")


def test_pods_columns_and_game_dates_untouched(edits):
    tab = "Pods and racks"
    assert cell(edits, tab, "B51") == "Israel"
    assert cell(edits, tab, "T51").endswith("on the Litening page of ALM weapon reference: Pods and racks. Designer dates: research pending.")
    with pytest.raises(KeyError):
        cell(edits, tab, "Q51")


def test_no_edit_touches_store_or_other_columns(edits):
    from openpyxl.utils import column_index_from_string as ci
    import re
    allowed_plain = {"B", "N", "O", "P", "Q", "R", "S"}
    allowed_pods = {"B", "N", "O", "P", "R", "S", "T"}
    for e in edits:
        if e["kind"] != "writeCells":
            continue
        col = re.match(r"[A-Z]+", e["topLeft"]).group()
        width = len(e["rows"][0])
        assert len({len(r) for r in e["rows"]}) == 1
        cols = {chr(ord(col) + i) for i in range(width)}
        assert "H" not in cols
        assert cols <= (allowed_pods if e["sheet"] == "Pods and racks" else allowed_plain)


def test_writes_before_sorts_and_sort_shape(edits):
    kinds = [e["kind"] for e in edits]
    assert set(kinds) == {"writeCells", "sortRows"}
    first_sort = kinds.index("sortRows")
    assert "writeCells" not in kinds[first_sort:]
    sorts = [e for e in edits if e["kind"] == "sortRows"]
    for a, b in zip(sorts[::2], sorts[1::2]):
        assert a["byColumn"] == "C" and b["byColumn"] == "B"
        assert (a["sheet"], a["rows"]) == (b["sheet"], b["rows"])
        assert a["direction"] == b["direction"] == "ascending"


def test_each_update_within_limits(edits):
    updates = pack_updates(edits)
    for u in updates:
        assert sum(map(weight, u)) <= MAX_EDITS
    assert [e for u in updates for e in u] == edits


def test_31_moves_all_written(edits):
    n = sum(1 for e in edits if e["kind"] == "writeCells" and e["topLeft"].startswith("B"))
    assert n == 31


def test_a_designer_row_without_an_ioc_leaves_the_move_pending():
    """Task 8 minor: a designer row with blank dates is no designer data: the move is pending."""
    from famref.edits import bc_edit_groups
    from famref.model import MasterRow

    def row(n, country, name, ioc=None, heading=False):
        return MasterRow("Air-to-air missiles", n, "IR" if heading else None, None if heading else country,
                         None if heading else name, None, None, None, None if heading else f"s{n}", None,
                         None, ioc, None, None, None, "old note" if n == 3 else None, None, heading)

    rows = [row(2, None, None, heading=True), row(3, "Sweden", "RB X", ioc=1980), row(4, "United States", "AIM-X")]
    move = {"tab": "Air-to-air missiles", "row": "3", "store": "s3", "old_country": "Sweden",
            "new_country": "United States", "base_designation": "AIM-X"}
    groups, sorts = bc_edit_groups(rows, {"RB X": "AIM-X"}, {"AIM-X": "United States"}, moves=[move],
                                   overrides={}, by_design={}, master_path=ROOT / "input" / "master.xlsx")
    assert len(groups) == 1
    edits = groups[0]
    assert cell(edits, "Air-to-air missiles", "B3") == "United States"
    assert [cell(edits, "Air-to-air missiles", f"{c}3") for c in "NOPQR"] == [None] * 5
    assert cell(edits, "Air-to-air missiles", "S3").endswith(" Designer dates: research pending.")
    assert [e["kind"] for e in sorts] == ["sortRows", "sortRows"]
