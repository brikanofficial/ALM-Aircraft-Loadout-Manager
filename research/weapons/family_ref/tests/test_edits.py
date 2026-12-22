import json
from pathlib import Path

import pytest

from famref.edits import (
    MAX_EDITS, MAX_CELLS, load_codes, operator_column_edits, pack_updates, weight,
)
from famref.load import SKIP_TABS, load_master

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def master():
    return load_master(ROOT / "input" / "master.xlsx")


@pytest.fixture(scope="module")
def built(master):
    codes = load_codes(ROOT / "data" / "operators_final.tsv", master)
    return master, codes, operator_column_edits(master, codes)


def test_operator_edits_shape(built):
    master, codes, edits = built
    tabs = list(dict.fromkeys(r.tab for r in master))
    assert len(tabs) == 11 and not set(tabs) & SKIP_TABS
    inserts, writes = edits[:11], edits[11:]
    assert all(e["kind"] == "insertColumns" for e in inserts)
    assert [e["sheet"] for e in inserts] == tabs
    assert all(
        (e["besideColumn"], e["side"], e["count"]) == ("F", "right", 1) for e in inserts
    )
    assert [e["kind"] for e in writes] == ["writeCells"] * 11
    assert [e["sheet"] for e in writes] == tabs
    for e in writes:
        assert e["topLeft"] == "G1"
        assert e["rows"][0] == ["Operators"]
        assert all(len(r) == 1 for r in e["rows"])
        last = max(r.row for r in master if r.tab == e["sheet"])
        assert len(e["rows"]) == last
        by_row = {r.row: r for r in master if r.tab == e["sheet"]}
        for n, cell in enumerate(e["rows"][1:], start=2):
            r = by_row.get(n)
            if r is None or r.heading:
                assert cell == [None]
            else:
                assert cell == [codes.get((r.tab, r.row))]
    assert sum(weight(e) for e in edits) <= MAX_EDITS


def test_codes_written_for_coded_rows(built):
    import csv

    master, codes, edits = built
    with open(ROOT / "data" / "operators_final.tsv", encoding="utf-8", newline="") as f:
        coded = [r for r in csv.DictReader(f, delimiter="\t") if r["codes"]]
    n = sum(c[0] is not None for e in edits[11:] for c in e["rows"][1:])
    assert n == len(codes) == len(coded)


def test_operator_edits_match_the_live_read_back(built):
    """Independent of how the edits are built: Task 4's read-back of G2:G15 per tab (checked on
    the live sheet) and a few cells spelled out."""
    master, codes, edits = built
    check = json.loads((ROOT / "out" / "edits_operators_check.json").read_text(encoding="utf-8"))
    for e in edits[11:]:
        got = [c[0] for c in e["rows"][1:15]]
        assert got + [None] * (14 - len(got)) == check[e["sheet"]]["expected_G2_G15"], e["sheet"]
    aam = next(e for e in edits[11:] if e["sheet"] == "Air-to-air missiles")["rows"]
    assert aam[2] == ["CHN"] and aam[5] == ["CHN, MMR"] and aam[1] == [None]  # rows 3, 6; row 2 a heading


def test_pack_updates_refuses_an_edit_too_big_for_one_update():
    with pytest.raises(ValueError, match="one update"):
        pack_updates([{"kind": "insertRows", "sheet": "S", "besideRow": 2, "side": "below", "count": 17}])
    with pytest.raises(ValueError, match="one update"):
        pack_updates([{"kind": "writeCells", "sheet": "S", "topLeft": "A1", "rows": [[1]] * (MAX_CELLS + 1)}])


def test_pack_groups_keeps_each_group_in_one_update():
    from famref.edits import pack_groups

    w = lambda n: {"kind": "writeCells", "sheet": "S", "topLeft": f"A{n}", "rows": [[n]]}  # noqa: E731
    groups = [[w(i), w(i + 100)] for i in range(40)]
    updates = pack_groups(groups)
    assert [e for u in updates for e in u] == [e for g in groups for e in g]
    assert [len(u) for u in updates] == [64, 16]  # 32 whole groups, then 8
    with pytest.raises(ValueError, match="one update"):
        pack_groups([[w(i) for i in range(65)]])


def test_load_codes_refuses_a_row_given_twice(master, tmp_path):
    r = next(r for r in master if not r.heading)
    path = tmp_path / "c.tsv"
    path.write_text(f"tab\trow\tstore\tcodes\n{r.tab}\t{r.row}\t{r.store}\tUSA\n{r.tab}\t{r.row}\t{r.store}\tGBR\n",
                    encoding="utf-8")
    with pytest.raises(ValueError, match="twice"):
        load_codes(path, master)


def test_block_range_is_the_guidance_block(master):
    from famref.edits import block_range

    tab = "Air-to-surface missiles"
    rows = [r for r in master if r.tab == tab]
    heads = [r.row for r in rows if r.heading]
    for lo_head, hi_head in zip(heads, heads[1:]):
        if hi_head - lo_head > 1:
            assert block_range(master, tab, lo_head + 1) == (lo_head + 1, hi_head - 1)
            assert block_range(master, tab, hi_head - 1) == (lo_head + 1, hi_head - 1)
    last = max(r.row for r in rows)
    assert block_range(master, tab, last) == (heads[-1] + 1, last)


def test_live_columns_pods_and_plain():
    from famref.edits import LIVE_PLAIN, LIVE_PODS, live_columns

    assert live_columns(ROOT / "input" / "master.xlsx", "Pods and racks") == LIVE_PODS
    assert live_columns(ROOT / "input" / "master.xlsx", "Bombs") == LIVE_PLAIN
    assert (LIVE_PODS["date_sources"], LIVE_PODS["notes"], LIVE_PLAIN["date_sources"], LIVE_PLAIN["notes"]) == ("R", "T", "Q", "S")


def test_pack_updates_respects_limits(built):
    _, _, edits = built
    updates = pack_updates(edits)
    assert [e for u in updates for e in u] == edits
    for u in updates:
        assert sum(weight(e) for e in u) <= MAX_EDITS
        assert sum(len(e["rows"]) for e in u if e["kind"] == "writeCells") <= MAX_CELLS
    # the pack must keep each tab's insert before its write
    seen = set()
    for u in updates:
        for e in u:
            if e["kind"] == "insertColumns":
                seen.add(e["sheet"])
            else:
                assert e["sheet"] in seen


def test_pack_updates_splits_when_over_limit():
    ins = [{"kind": "insertColumns", "sheet": f"t{i}"} for i in range(20)]
    assert len(pack_updates(ins)) == 2


def test_delete_rows_weigh_like_insert_rows():
    """Fix wave: deleteRows weighs 4 per row, like insertRows."""
    from famref.edits import weight

    assert weight({"kind": "deleteRows", "sheet": "S", "rows": "12:13"}) == 8
    assert weight({"kind": "deleteRows", "sheet": "S", "rows": "5:5"}) == 4
    assert weight({"kind": "insertRows", "sheet": "S", "besideRow": 3, "side": "below", "count": 2}) == 8
