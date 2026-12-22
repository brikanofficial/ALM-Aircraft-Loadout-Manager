"""Round 5 machinery: the live state after round 4 (out/round4 as sent, rebuilt and checked file for
file), an empty build, the round-4 state carried over, file names and the duplicate check."""
import copy
from pathlib import Path

import pytest

from tests.test_round4 import KNOWN_DUPLICATES, ROUND4_WORKBOOKS, apply, corr, duplicates, m

ROOT = Path(__file__).resolve().parent.parent
AAM, ASM, TORP, PODS = "Air-to-air missiles", "Air-to-surface missiles", "Torpedoes", "Pods and racks"


@pytest.fixture(scope="module")
def empty5(after_round4):
    from famref.round5 import build_round5

    return build_round5(live=after_round4, results=(), corrections_path=None, drops_path=None, decisions_path=None)


@pytest.fixture()
def fresh5(empty5):
    return copy.deepcopy(empty5)


def test_the_live_state_is_round_4_as_sent(after_round4):
    """live_after_round4 checked the round-4 model's files against out/round4 file for file and replayed
    the sent master edits (with round 4's two block sorts) on the master after round 3."""
    import dataclasses

    base = after_round4.base
    by_store = {r.store: r for r in base.master if r.store}
    for r in after_round4.live:
        if r.store:
            assert r == dataclasses.replace(by_store[r.store], row=r.row)
    jsm = next(r for r in after_round4.live if r.store == "usn_jsm")
    assert (jsm.country, jsm.operators, jsm.ioc, jsm.row) == ("Norway", "NOR", 2025, 31)  # after round 4's block sort


def test_an_empty_round5_build_makes_no_edits(empty5):
    from famref.round5 import round5_outputs

    out = round5_outputs(empty5)
    assert out.problems == [] and out.files == {}


def test_round_4_state_carries_over(empty5, after_round4):
    base = after_round4.base
    assert empty5.round == 5
    assert empty5.code_changes == base.code_changes and len(empty5.code_changes) == 7
    assert empty5.splits == base.splits and empty5.by_design.get("JSM") == "Norway"
    assert m(empty5, "usn_jsm_land").operators == "NOR"


def test_files_name_the_round5_base_revisions(fresh5):
    from famref.round5 import LIVE_REVISIONS, round5_outputs

    assert LIVE_REVISIONS == {"master": 235, "01": 27, "02": 29, "03": 24, "04": 8, "05": 12, "06": 4, "07": 13,
                              "08": 24, "09": 6, "10": 5}
    out = apply(fresh5, corr("set", "02", "Penguin", "Penguin Mk 2 Mod 7", "NOR|designer", "confidence", "Low"),
                corr("set", "08", "LAU-3", "LAU-3/A", "USA|designer", "confidence", "High"))
    assert [o for o, _ in out] == ["applied", "applied"], out
    wave = round5_outputs(fresh5)
    assert wave.problems == [] and sorted(wave.files) == ["02.base29.json", "08.base24.json"]


def test_the_duplicates_before_the_cleanup_are_round_4_s(empty5):
    assert duplicates(empty5, ROUND4_WORKBOOKS) == KNOWN_DUPLICATES


def test_merge_takes_identical_rows_as_one_and_keeps_every_master_link(fresh5):
    """Round 5's cleanup ruling 2: BRU-61/A's three identical SWE rows (one hidden-sheet row, linked to
    three master rows) merge into one. The kept row keeps the stores and sources, so the hidden row
    still lands on a page row without an exemption, and SWE stays in the G of all three master rows."""
    from famref import operators
    from famref.verify import check_hidden_rows

    stores = ("usn_gbu-39_quad", "usn_bru-61a_storm", "usn_gbu-53_quad")
    rows = fresh5.books[PODS].pages["BRU-61"]
    swe = [p for p in rows if p.operator == "SWE"]
    assert len(swe) == 3 and len({(p.stores, p.sources, p.date_basis, p.ioc, p.foc) for p in swe}) == 1
    out = apply(fresh5, corr("merge", "08", "BRU-61", "BRU-61/A", "SWE", value="keep=2016"))
    assert out[0][0] == "applied", out
    left = [p for p in fresh5.books[PODS].pages["BRU-61"] if p.operator == "SWE"]
    assert left == swe[:1]
    for s in stores:
        assert "SWE" in m(fresh5, s).operators.split(", "), s
    assert not [k for k in fresh5.exempt_hidden if "gripen" in k]
    _rows, counted, _n, _s = operators.collect(fresh5.root, stage=fresh5.stage)
    assert check_hidden_rows(counted, fresh5.books, fresh5.exempt_hidden) == []
    g = next(g for g in fresh5.books[PODS].glossary if g.sheet_name == "BRU-61")
    assert "SWE" in g.operators.split(", ")


def test_merge_still_refuses_rows_that_differ_with_the_same_ioc(fresh5):
    out = apply(fresh5, corr("merge", "01", "AIM-26", "AIM-26B", "SWE", value="keep=1965"))
    assert out[0][0] == "rejected" and "need one to keep" in out[0][1]


def test_a_designer_line_naming_a_store_fills_that_store_s_own_designer_row(fresh5, tmp_path):
    """Round 5's cleanup ruling 3: under US TER, a designer line for usn_ter_mk82_snakeye_3 fills that
    master row's own page row (row 4), not the first designer row of the heading (round 3 wrote the
    master row and left the page row as it was)."""
    from tests.test_round4 import results4
    from famref.verify import check_books

    line = dict(kind="designer_dates", family="TER (United States)", designation="TER",
                stores="usn_ter_mk82_snakeye_3", operator_code="USA", operator_country="United States", ioc="1967",
                foc="1969", confidence="Low", date_basis="in service by 1967 (upper bound): A-4E SAC; FOC = IOC + 2; "
                                                         "designer used: yes", sources="https://example.org/ter")
    acc, rej = results4(fresh5, tmp_path, line)
    assert len(acc) == 1, rej
    rows = fresh5.books[PODS].pages["TER (United States)"]
    snakeye = next(p for p in rows if p.stores == "usn_ter_mk82_snakeye_3")
    other = next(p for p in rows if p.stores == "usn_ter_mk82_3")
    assert (snakeye.operator, snakeye.ioc, snakeye.foc, snakeye.sources) == ("USA", 1967, 1969, "https://example.org/ter")
    assert other.sources != "https://example.org/ter"
    assert check_books(fresh5.check_rows, fresh5.books) == []


MISMATCHES_AFTER_ROUND_4 = [
    "workbook 03 / Type 500 row 6 (Type 500-3, pla_type-3-500): page none/1992/none, master 1993/1995/none",
    "workbook 08 / MER (United States) row 4 (MER, usn_mer_mk82_6): page none/1957/1959, master 1965/1967/1959",
    "workbook 08 / MER (United States) row 5 (MER, usn_mer_mk82_snakeye_6): page none/1966/1959, master 1965/1967/1959",
    "workbook 08 / TER (United States) row 4 (TER, usn_ter_mk82_snakeye_3): page none/1966/none, master 1967/1969/none",
]


def test_the_master_check_lists_page_rows_that_differ_from_their_live_master_row(empty5):
    """Round 5's ruling 12: every page row backed by a master row (the row a master row is, in that
    row's country) is compared with the live master's IOC, FOC and first test. After round 4 four
    differ: round 3's second designer line under a heading wrote the master row and refilled the first
    designer row instead of the store's own."""
    from famref.round3 import master_mismatches

    assert master_mismatches(empty5) == MISMATCHES_AFTER_ROUND_4


def test_an_foc_taken_from_the_contents_is_not_kept(fresh5, tmp_path):
    """A designer line that only derives its FOC does not keep an old FOC that came from the contents
    ("later of the carrier and its contents"): MER row 5's 1966 goes (ruling 12)."""
    from tests.test_round4 import results4
    from famref.round3 import master_mismatches

    line = dict(kind="designer_dates", family="MER (United States)", designation="MER",
                stores="usn_mer_mk82_snakeye_6", operator_code="USA", operator_country="United States", ioc="1965",
                foc="1967", confidence="Low", date_basis="in service by 1965 (upper bound): Osprey; FOC = IOC + 2; "
                                                         "designer used: yes", sources="https://example.org/mer")
    acc, rej = results4(fresh5, tmp_path, line)
    assert len(acc) == 1, rej
    row = next(p for p in fresh5.books[PODS].pages["MER (United States)"] if p.stores == "usn_mer_mk82_snakeye_6")
    assert (row.ioc, row.foc, row.first_test, row.operator) == (1965, 1967, 1959, "USA")
    assert not [x for x in master_mismatches(fresh5) if "usn_mer_mk82_snakeye_6" in x]
