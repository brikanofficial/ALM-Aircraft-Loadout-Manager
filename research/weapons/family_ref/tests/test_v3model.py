"""famref.v3model: the V3 books with the owner's moves, and the frozen option columns."""
import json
import re
from pathlib import Path

import pytest

from famref.books import CategoryBook, GlossaryRow
from famref.links import load_workbooks

ROOT = Path(__file__).resolve().parent.parent
A2S, BOMBS = "Air-to-surface missiles", "Bombs"
FAMILIES = ["GBU-31", "GBU-32", "GBU-75"]
SENT_COUNTS = {"01": 92, "02": 153, "03": 85, "04": 33, "05": 79, "06": 66, "07": 24, "08": 7, "09": 6, "10": 0}


def test_moves_file_is_data():
    lines = (ROOT / "data" / "v3_moves.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0] == "family\tfrom_tab\tto_tab"
    assert [l.split("\t") for l in lines[1:]] == [[f, A2S, BOMBS] for f in FAMILIES]


def test_sent_counts_match_the_send_summary():
    text = (ROOT / "out" / "v3-send" / "SUMMARY.md").read_text(encoding="utf-8")
    got = {m.group(1): int(m.group(2)) for m in re.finditer(r"## (\d\d) .*?option columns: (\d+)", text, re.S)}
    assert got == SENT_COUNTS


@pytest.fixture(scope="module")
def models():
    from famref.outputs_v2 import live_after_layout
    from famref.v3model import v3_books

    return live_after_layout(ROOT).books, v3_books(ROOT)


def test_families_move_with_page_groups_and_sheet_name(models):
    old, new = models
    for f in FAMILIES:
        g = next(g for g in old[A2S].glossary if g.family == f)
        assert not any(x.family == f for x in new[A2S].glossary)
        assert g.sheet_name not in new[A2S].pages and g.sheet_name not in new[A2S].groups
        assert g in new[BOMBS].glossary
        assert new[BOMBS].pages[g.sheet_name] == old[A2S].pages[g.sheet_name]
        assert new[BOMBS].groups[g.sheet_name] == old[A2S].groups[g.sheet_name]
    assert len(new[A2S].glossary) == len(old[A2S].glossary) - 3
    assert len(new[BOMBS].glossary) == len(old[BOMBS].glossary) + 3
    for tab in new:
        if tab not in (A2S, BOMBS):
            assert new[tab] == old[tab]


def test_books_are_ordered_like_build_books(models):
    _old, new = models
    for tab in (A2S, BOMBS):
        b = new[tab]
        keys = [(g.family.casefold(), g.family) for g in b.glossary]
        assert keys == sorted(keys)
        assert list(b.pages) == [g.sheet_name for g in b.glossary] == list(b.groups)
    names = [g.family for g in new[BOMBS].glossary]
    assert names.index("GBU-24") < names.index("GBU-31") < names.index("GBU-32") < names.index("GBU-39")
    assert names.index("GBU-53") < names.index("GBU-75")


def test_a_name_clash_is_an_error():
    from famref.v3model import apply_moves

    g = GlossaryRow("X", "Sheet", "", "", "", "")
    h = GlossaryRow("Y", "SHEET", "", "", "", "")
    books = {"a": CategoryBook("a", [g], {"Sheet": []}, {"Sheet": []}), "b": CategoryBook("b", [h], {"SHEET": []}, {"SHEET": []})}
    with pytest.raises(ValueError, match="already has a sheet"):
        apply_moves(books, [{"family": "X", "from_tab": "a", "to_tab": "b"}])
    with pytest.raises(ValueError, match="0 families"):
        apply_moves(books, [{"family": "Q", "from_tab": "a", "to_tab": "b"}])


def test_frozen_options_exist_for_all_workbooks_with_the_sent_base():
    from famref.v3model import v3_options

    for n, count in SENT_COUNTS.items():
        assert (ROOT / "data" / "v3_options" / f"{n}.json").exists()
        opts = v3_options(n, ROOT)
        assert all(isinstance(o, tuple) and len(o) == 2 for o in opts)
        assert len(opts) == len(set(opts))
        # 03: the four Seeker keys of the JDAM move; 08: the D-704's Buddy refueling group (2026-12-15)
        assert len(opts) == count + (4 if n in ("03", "08") else 0)


def test_03_appends_the_four_seeker_keys_in_option_list_order(models):
    from famref.migrate_v3 import workbook_options
    from famref.specs import load_spec_data
    from famref.v3model import v3_options

    old, _new = models
    base = workbook_options(old[BOMBS], load_spec_data(ROOT))
    opts = v3_options("03", ROOT)
    assert len(opts) == 89 and opts[:85] == base
    assert opts[85:] == [("Seeker", k) for k in ("PassiveRadarGuidanceFrequencies", "Frequency", "PeakPower", "RangeGate")]


def test_08_appends_the_buddy_refueling_group_after_the_sent_columns():
    """Brikan 2026-12-15: only the D-704's [BuddyRefueling] settings are added; the sent columns keep
    their positions."""
    from famref.v3model import v3_options

    opts = v3_options("08", ROOT)
    assert opts[:7] == [("General", k) for k in ("Type", "Mass", "Fuel", "IOCDate", "FOCDate", "AmmoPoints")] \
        + [("Guidance", "CircularErrorRadius")]
    assert opts[7:] == [("Buddy refueling", k)
                        for k in ("System", "FuelLoadSpeed", "SupplyRange", "RecoveryFuelReserveFraction")]


def test_other_workbooks_keep_exactly_what_was_sent(models):
    from famref.migrate_v3 import workbook_options
    from famref.specs import load_spec_data
    from famref.v3model import v3_options

    old, _new = models
    data = load_spec_data(ROOT)
    for n, w in load_workbooks(ROOT).items():
        if n != "03":
            assert v3_options(n, ROOT) == workbook_options(old[w["tab"]], data), n


def test_frozen_files_equal_a_fresh_computation():
    from famref.v3model import computed_options, v3_options

    for n, opts in computed_options(ROOT).items():
        assert v3_options(n, ROOT) == opts


def test_freeze_cli_writes_the_files(tmp_path, monkeypatch):
    import famref.v3model as m

    monkeypatch.setattr(m, "computed_options", lambda root: {"03": [("Seeker", "Frequency")], "02": []})
    (tmp_path / "data").mkdir()
    assert m.freeze(tmp_path) == {"03": 1, "02": 0}
    assert json.loads((tmp_path / "data" / "v3_options" / "03.json").read_text()) == [["Seeker", "Frequency"]]
