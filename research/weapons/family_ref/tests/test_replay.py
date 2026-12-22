"""Step 0 of the fix wave: the model replayed from the sent inputs equals what is live."""
import json
from pathlib import Path

import openpyxl
import pytest

from famref.edits import pack_updates
from famref.load import load_master
from famref.replay import SENT_BATCHES, apply_master_writes, replay

ROOT = Path(__file__).resolve().parent.parent
APPLIED = ROOT / "out" / "applied"
IMPORTED = Path("/mnt/user-data/outputs/family_ref")


@pytest.fixture(scope="module")
def rep():
    return replay()


def _load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_batches_in_sent_order():
    assert [b for b, _ in SENT_BATCHES] == ["01", "02", "03", "07", "final"]
    assert SENT_BATCHES[2][1] == ("chunk_04", "chunk_05")
    assert SENT_BATCHES[4][1] == ("chunk_08", "chunk_09", "chunk_10", "chunk_11", "chunk_11b")


def test_page_fix_is_reproduced(rep):
    assert rep.sent["03"]["page_fix_03.json"] == _load(APPLIED / "03" / "page_fix_03.json")


def test_every_applied_file_is_reproduced_cell_for_cell(rep):
    for batch, _chunks in SENT_BATCHES:
        folder = APPLIED / batch
        files = sorted(p.name for p in folder.glob("*.json"))
        assert sorted(rep.sent[batch]) == files, batch
        for name in files:
            assert rep.sent[batch][name] == _load(folder / name), f"{batch}/{name}"


def test_live_master_is_rev212_plus_the_sent_writes(rep):
    rev212 = {r.store: r for r in load_master(ROOT / "input" / "master_rev212.xlsx") if r.store}
    written = {}
    for batch, _ in SENT_BATCHES:
        for update in _load(APPLIED / batch / "research_edits_master.json"):
            for e in update:
                written[(e["sheet"], e["topLeft"])] = e["rows"][0]
    changed = 0
    for r in rep.live:
        if r.heading or not r.store:
            continue
        old = rev212[r.store]
        if (r.tab, f"G{r.row}") in written:
            assert r.operators == written[(r.tab, f"G{r.row}")][0]
            changed += 1
        else:
            assert r.operators == old.operators, r.store
    assert changed == sum(1 for (_t, ref) in written if ref.startswith("G"))
    kh = next(r for r in rep.live if r.store == "mr_gripen_gbu49")
    assert (kh.ioc, kh.foc) == (2018, 2020)


def test_apply_master_writes_maps_pods_columns():
    live = load_master(ROOT / "input" / "master_rev212.xlsx")
    pods = next(r for r in live if r.tab == "Pods and racks" and not r.heading)
    out = apply_master_writes(live, [
        {"kind": "writeCells", "sheet": "Pods and racks", "topLeft": f"N{pods.row}", "rows": [[1, 2, 3]]},
        {"kind": "writeCells", "sheet": "Pods and racks", "topLeft": f"R{pods.row}", "rows": [["ds", "db", "nn"]]},
    ])
    new = next(r for r in out if r.store == pods.store)
    assert (new.first_test, new.ioc, new.foc, new.game_dates) == (1, 2, 3, pods.game_dates)
    assert (new.date_sources, new.date_basis, new.notes) == ("ds", "db", "nn")


def _cells(ws):
    out = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        vals = [None if v in ("", None) else v for v in row[:11]]
        vals += [None] * (11 - len(vals))
        out.append(vals)
    while out and all(v is None for v in out[-1]):
        out.pop()
    return out


@pytest.mark.skipif(not (IMPORTED / "01-pages.xlsx").exists(), reason="imported files not here")
def test_base_model_equals_the_imported_pages():
    from famref.pages import build_all, page_cells
    _rows, base = build_all(as_sent=True, moved_rows=set())
    for n, (tab, book) in enumerate(base.items(), 1):
        wb = openpyxl.load_workbook(IMPORTED / f"{n:02d}-pages.xlsx", read_only=True)
        assert wb.sheetnames == [g.sheet_name for g in book.glossary], tab
        for g in book.glossary:
            assert _cells(wb[g.sheet_name]) == [page_cells(p) for p in book.pages[g.sheet_name]], (tab, g.sheet_name)


def test_base_glossaries_equal_the_sent_glossary_writes():
    from famref.pages import build_all
    _rows, base = build_all(as_sent=True, moved_rows=set())
    for n, (tab, book) in enumerate(base.items(), 1):
        sent = _load(ROOT / "out" / f"glossary_edits_{n:02d}.json")[0]["rows"]
        assert [r[1:] for r in sent] == [[g.designer or None, g.guidance or None, g.designations or None,
                                          g.operators or None] for g in book.glossary], tab
