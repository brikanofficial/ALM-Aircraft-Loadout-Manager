"""The round-5 build with its research files, rulings 1-12 (research/round5/PLAN.md; 1-4 are the
owner's cleanup, 10-12 the rulings on the build's concerns), its reports and its outputs (out/round5)."""
import csv
import re
import shlex
from pathlib import Path

import pytest

from tests.test_round4 import ROUND4_WORKBOOKS, duplicates

ROOT = Path(__file__).resolve().parent.parent
R5 = ROOT / "research" / "round5"
OUT = ROOT / "out" / "round5"
AAM, ASM, TORP, PODS = "Air-to-air missiles", "Air-to-surface missiles", "Torpedoes", "Pods and racks"
RESULTS = [R5 / "results" / f"r5_0{n}.tsv" for n in range(1, 3)] + [R5 / "applied_lines.tsv"]
SIPRI_NGA = ("SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv), record: Nigeria,Italy,1980,?,18,,A244,"
             "anti-submarine torpedo,18,?,1982; 1983; 1984,New,A244S version for Lynx ASW helicopters and probably for 1 "
             "MEKO-360 (Aradu) frigate,0.25,4.5,4.5")


@pytest.fixture(scope="module")
def r5(after_round4):
    from famref.round5 import build_round5, round5_outputs

    model = build_round5(live=after_round4, results=RESULTS)
    return model, round5_outputs(model)


def block(rows, heading):
    i = next(i for i, p in enumerate(rows) if p.heading and p.designation == heading)
    out = []
    for p in rows[i + 1:]:
        if p.heading:
            break
        out.append(p)
    return out


def m(model, store):
    return next(r for r in model.master if r.store == store)


def codes(text):
    return set(filter(None, (text or "").split(", ")))


def test_every_line_is_applied_dropped_or_corrected(r5):
    model, out = r5
    assert out.problems == [] and model.rejected == []
    assert len(model.accepted) == 11 and len(model.dropped) == 3
    assert [o for o, _ in model.corrections].count("applied") == len(model.corrections) == 29


PAIRS = (("AIM-26", "AIM-26B", "SWE", "swe_rb27", "SIPRI Arms Transfers Database: AIM-26B Falcon from United States"),
         ("AIM-4", "AIM-4C", "SWE", "swe_rb28", "SIPRI Arms Transfers Database: AIM-4C Falcon from United States"),
         ("AGM-158", "AGM-158A", "AUS", "raaf_agm-158a", "SIPRI Arms Transfers Database: AGM-158A JASSM from United States"),
         ("Penguin", "Penguin Mk 2 Mod 7", "ESP", "spa_agm-119b", "SIPRI Arms Transfers Database: Penguin-2 from Norway"))


def test_cleanup_1_each_sipri_pair_becomes_the_researched_row(r5, after_round4):
    model, _ = r5
    for sheet, heading, code, store, line in PAIRS:
        tab = AAM if sheet.startswith("AIM") else ASM
        before = [p for p in block(after_round4.books[tab].pages[sheet], heading) if p.operator == code]
        rows = [p for p in block(model.books[tab].pages[sheet], heading) if p.operator == code]
        assert len(before) == 2 and len(rows) == 1 and rows[0].from_row, heading
        kept = next(p for p in before if p.from_row)
        assert (rows[0].ioc, rows[0].foc, rows[0].first_test, rows[0].confidence) == (
            kept.ioc, kept.foc, kept.first_test, kept.confidence)  # dates do not change
        assert rows[0].sources == kept.sources + "\n" + line or rows[0].sources == kept.sources + " ; " + line
        assert code in codes(m(model, store).operators), heading  # G keeps the code
        assert m(model, store).date_sources == m(after_round4.base, store).date_sources  # a moved row: page only
    assert duplicates(model, ROUND4_WORKBOOKS) == set()  # cleanup rulings 1 and 2 leave no known pair


def test_cleanup_2_bru_61_keeps_every_master_link(r5):
    from famref import operators
    from famref.verify import check_hidden_rows

    model, _ = r5
    swe = [p for p in model.books[PODS].pages["BRU-61"] if p.operator == "SWE"]
    assert len(swe) == 1 and swe[0].stores == "mr_gripen_e_gbu39_bru61s, mr_gripen_gbu39_bru61"
    assert swe[0].sources.startswith("hidden sheet, from Pods and racks row 121; ")
    for store in ("usn_gbu-39_quad", "usn_bru-61a_storm", "usn_gbu-53_quad"):
        assert codes(m(model, store).operators) == {"SWE", "USA"}, store
    assert not [k for k in model.exempt_hidden if "gripen" in k]  # the hidden row lands without an exemption
    _rows, counted, _n, _s = operators.collect(model.root, stage=model.stage)
    assert check_hidden_rows(counted, model.books, model.exempt_hidden) == []


def test_cleanup_3_the_snakeye_ter_row_takes_the_other_us_ter_row(r5):
    model, _ = r5
    rows = block(model.books[PODS].pages["TER (United States)"], "TER")
    other = next(p for p in rows if p.stores == "usn_ter_mk82_3")
    snake = next(p for p in rows if p.stores == "usn_ter_mk82_snakeye_3")
    assert (snake.operator, snake.ioc, snake.foc, snake.confidence) == ("USA", 1967, 1969, "Low")  # FOC 1966 dropped
    assert snake.date_basis == other.date_basis
    assert snake.sources == other.sources + " ; TER cut from the MER for the F4H-1 Phantom at VX-5"
    r = m(model, "usn_ter_mk82_snakeye_3")
    assert (r.ioc, r.foc, r.operators) == (1967, 1969, "USA")


def test_cleanup_4_and_ruling_10_nigeria_s_a244s_row(r5):
    model, _ = r5
    nga = [p for p in block(model.books[TORP].pages["A.244"], "A.244/S") if p.operator == "NGA"]
    assert len(nga) == 1 and [p.designation for p in model.books[TORP].pages["A.244"] if p.operator == "NGA"] == [
        "A.244/S"]  # ruling 10: the row under "A.244 (variant not stated)" is gone
    g = next(g for g in model.books[TORP].glossary if g.sheet_name == "A.244")
    assert "NGA" in codes(g.operators)
    p = nga[0]
    assert (p.ioc, p.foc, p.confidence, p.date_basis) == (1982, 1984, "High", "SIPRI first delivery year (Lynx helicopters, 1982–84)")
    assert p.sources == SIPRI_NGA
    assert codes(m(model, "mm_a244s_air, it_a-244s_air").operators) == {"ARG", "CHN", "NGA"}


def test_rulings_5_to_7(r5):
    model, _ = r5
    p4 = block(model.books[AAM].pages["AIM-9"], "AIM-9P-4")
    d = next(p for p in p4 if p.designer)
    own = next(p for p in p4 if p.operator == "USA" and not p.designer)
    assert (d.operator, d.ioc, d.foc, d.confidence) == ("", 1986, 1988, "Low")
    assert d.date_basis.startswith("first delivery to anyone: Egypt, SIPRI order of AIM-9P-3 and AIM-9P-4")
    assert (own.ioc, own.foc, own.confidence) == (1994, 1996, "Low")
    assert own.date_basis.startswith("in service by 1994 (upper bound): Kopp, Australian Aviation, April 1994")
    assert "USA" in codes(m(model, "usaf_aim-9p-4").operators)
    derby = next(p for p in block(model.books[AAM].pages["Derby"], "Derby") if p.designer)
    assert (derby.operator, derby.ioc, derby.foc, derby.confidence) == ("ISR", 2002, 2004, "Medium")
    assert derby.date_basis.endswith("; IAF use not confirmed: Rafael said in 2001 the missile was not yet in IAF "
                                     "service, and only missilery.info gives IAF adoption in 2002")
    assert "FOC = IOC + 2; designer use not established. Conflict:" in derby.date_basis  # ruling 11
    assert "designer used: yes" not in derby.date_basis
    assert "web.archive.org" in derby.sources and "flightglobal.com" in derby.sources  # r5_01's and the old ones
    for heading in ("A.244", "A.244/S M1"):
        d = next(p for p in block(model.books[TORP].pages["A.244"], heading) if p.designer)
        assert d.operator == "ITA" and d.date_basis.endswith("and airwar.ru says the Navy chose the Mk 46 over the A244/S")
        assert "svppbellum.blogspot.com" in d.sources and "airwar.ru" in d.sources


def test_ruling_12_round_3_s_lines_fill_each_store_s_own_page_row(r5):
    from famref.round3 import master_mismatches

    model, _ = r5
    for tab, sheet, heading, store, dates, note in (
            ("Bombs", "Type 500", "Type 500-3", "pla_type-3-500", (1993, 1995, None), "Sea Power/PLA store; same bomb as W0242"),
            (PODS, "MER (United States)", "MER", "usn_mer_mk82_6", (1965, 1967, 1959),
             "later of the carrier and its contents (usn_mk-82)"),
            (PODS, "MER (United States)", "MER", "usn_mer_mk82_snakeye_6", (1965, 1967, 1959),
             "later of the carrier and its contents (usn_mk-82_snakeye)")):
        p = next(p for p in block(model.books[tab].pages[sheet], heading) if p.stores == store)
        assert (p.ioc, p.foc, p.first_test, p.confidence) == dates + ("Low",), store
        assert p.sources.endswith(" ; " + note) and p.operator in ("CHN", "USA")
        r = m(model, store)
        assert (r.ioc, r.foc, r.first_test) == dates
    assert master_mismatches(model) == []


R9 = {(ASM, "BRM-90", "BRM-90A"): "FS90A / BRM-1", (ASM, "KD-63", "KD-63C"): "K/AKF063C",
      (ASM, "CJ-20", "CJ-20"): "K/AKD-20 / KD-20", (ASM, "YJ-1", "YJ-1"): "C-101", (AAM, "R-37", "R-37"): "K-37 / izdelie 610"}


def test_ruling_9_alternate_names(r5, after_round4):
    model, _ = r5
    for (tab, sheet, heading), local in R9.items():
        d = next(p for p in block(model.books[tab].pages[sheet], heading) if p.designer)
        assert d.local_designation == local, heading
    yj98 = next(p for p in block(model.books[ASM].pages["YJ-98"], "YJ-98") if p.designer)
    before = next(p for p in block(after_round4.books[ASM].pages["YJ-98"], "YJ-98") if p.designer)
    assert yj98.local_designation == before.local_designation != "AKF98A"


def _read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def test_the_reports_are_the_model_s(r5):
    from famref.round3 import EARLY_COLUMNS, NEXT_QUEUE_COLUMNS, OWN_USE_COLUMNS, early_ioc, next_queue3, own_use_candidates

    model, _ = r5
    for path, columns, rows in ((R5 / "early_ioc.tsv", EARLY_COLUMNS, early_ioc(model)),
                                (R5 / "own_use_candidates.tsv", OWN_USE_COLUMNS, own_use_candidates(model)),
                                (ROOT / "research" / "queue_next.tsv", NEXT_QUEUE_COLUMNS,
                                 next_queue3(model, R5 / "queue_notes.tsv"))):
        assert _read(path) == [{c: str(r[c]) for c in columns} for r in rows], path.name
    assert early_ioc(model) == []
    assert [c["designation"] for c in own_use_candidates(model)] == ["Derby"]  # AIM-9P-4 is split now


def test_summary_lists_each_ruling(r5):
    from famref.round3_summary import summary_markdown
    from famref.round5 import SPEC

    model, out = r5
    md = summary_markdown(model, out, SPEC)
    for n in range(1, 13):
        assert f"### Ruling {n}:" in md
    assert "## Page rows against their live master rows" in md and "- none: every such page row matches" in md


def test_each_file_names_its_base_revision(r5):
    from famref.round5 import LIVE_REVISIONS

    _model, out = r5
    assert sorted(out.files) == ["01.base27.json", "02.base29.json", "03.base24.json", "05.base12.json",
                                 "08.base24.json", "master.base235.json"]
    for n in out.files:
        stem, base = re.fullmatch(r"(\w+)\.base(\d+)\.json", n).groups()
        assert int(base) == LIVE_REVISIONS["master" if stem == "master" else stem]


def _command():
    md = (OUT / "SUMMARY.md").read_text(encoding="utf-8")
    found = re.search(r"Built with: `python3 -m famref\.round5 (build[^`]*)`", md)
    assert found, "SUMMARY.md names the build command"
    return shlex.split(found.group(1))


def test_a_rebuild_equals_the_committed_out_round5(tmp_path):
    from famref.round5 import main

    assert main(_command(), out=tmp_path) == 0
    built = sorted(p.name for p in tmp_path.iterdir())
    assert built == sorted(p.name for p in OUT.iterdir())
    for name in built:
        assert (tmp_path / name).read_bytes() == (OUT / name).read_bytes(), name


def test_written_text_is_us_english_with_no_workflow_notes():
    from tests.test_round2_outputs import written_problems
    from tests.test_round4_build import _BANNED4

    banned = re.compile(_BANNED4.pattern + r"|\br5_0\d\b|\bround 5\b", re.I)
    assert written_problems(sorted(OUT.glob("*.json")), banned) == []
