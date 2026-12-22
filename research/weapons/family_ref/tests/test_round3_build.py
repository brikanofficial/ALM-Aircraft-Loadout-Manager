"""The round-3 build with its research files, rulings 1-26 (research/round3/PLAN.md), its reports
and its outputs (out/round3)."""
import csv
import json
import re
import shlex
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
R3 = ROOT / "research" / "round3"
OUT = ROOT / "out" / "round3"
AAM, ASM, BOMBS, PODS = "Air-to-air missiles", "Air-to-surface missiles", "Bombs", "Pods and racks"
RESULTS = [R3 / "results" / f"r3_0{n}.tsv" for n in range(1, 7)] + [R3 / "applied_lines.tsv"]


@pytest.fixture(scope="module")
def r3(after_round2):
    from famref.round3 import build_round3, round3_outputs

    model = build_round3(live=after_round2, results=RESULTS)
    return model, round3_outputs(model)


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


def test_every_line_is_applied_dropped_or_corrected(r3):
    model, out = r3
    assert out.problems == [] and model.rejected == []
    assert len(model.accepted) == 62 and len(model.dropped) == 32
    assert [o for o, _ in model.corrections].count("applied") == len(model.corrections) == 64


FIRST_TESTS_KEPT = {"usaf_aim-9j": 1968, "usn_agm-65f": 1989, "plaaf_ls-6_250": 2006, "plaaf_ls-6_500": 2006,
                    "pla_type-2": 1967, "plaaf_500-ⅱ": 1967, "am_kb44": 1978, "am_stabo": 1978, "fr_type155_sneb": 1954,
                    "usn_pod_m260": 1980, "usn_mer_mk82_6": 1959, "usn_mer_mk82_snakeye_6": 1959}


def test_ruling_27_a_blank_first_test_keeps_the_old_one(r3):
    model, _ = r3
    for store, ft in FIRST_TESTS_KEPT.items():
        assert m(model, store).first_test == ft, store
    assert block(model.books[AAM].pages["AIM-9"], "AIM-9J")[0].first_test == 1968
    assert block(model.books[ASM].pages["AGM-65"], "AGM-65F")[0].first_test == 1989
    rbk = block(model.books[BOMBS].pages["RBK-250"], "RBK-250")[0]
    note = "; earlier first test 1970 dropped: later than the 1960 upper bound"
    assert (rbk.first_test, m(model, "wp_rbk-250").first_test) == (None, None)
    assert rbk.date_basis.endswith(note) and m(model, "wp_rbk-250").date_basis.endswith(note)


def test_ruling_1_and_2_split_own_rows(r3):
    model, _ = r3
    p3 = block(model.books[AAM].pages["AIM-9"], "AIM-9P-3")
    assert [p.operator for p in p3] == ["", "SWE", "TUR", "USA", "VEN"]
    assert (p3[0].ioc, p3[0].foc, p3[0].confidence) == (1977, 1979, "High")
    assert p3[0].date_basis == ("first delivery to anyone: Sweden (Rb 24J) 1977, an export model at first; US forces "
                                "adopted the AIM-9P in 1983 (see the USA row)")
    for store in ("usaf_aim-9p-3", "swe_rb24j, mr_viggen_rb24j"):
        assert (m(model, store).ioc, m(model, store).foc) == (1977, 1979)
    own = p3[3]
    assert (own.ioc, own.foc, own.designer) == (1983, 1985, False)
    assert own.date_basis.endswith("; research found the AIM-9P-3 listed in USAF service by 1985 (Air Force Magazine, "
                                   "May 1985) and USAF AIM-9P procurement from 1981, with no source against 1983")
    assert own.sources.endswith("May1985_72.pdf\nhttps://www.airandspaceforces.com/app/uploads/2024/09/AFmag_1981_11.pdf")
    met = block(model.books[AAM].pages["Meteor"], "Meteor")
    assert [p.operator for p in met] == ["", "ESP", "FRA", "GBR", "SWE", "SWE"]
    assert (met[0].ioc, met[0].foc, met[0].first_test) == (2014, 2020, 2012)
    assert met[0].date_basis == "first delivery to anyone: Spain (Ejército del Aire) 2014; deliveries 2014–2020"
    assert met[0].sources.startswith(met[1].sources + "\n")  # Spain's sources, then the master row's note
    assert (m(model, "mbda_meteor, eu_meteor").ioc, m(model, "mbda_meteor, eu_meteor").date_sources) == (2014, met[1].sources)
    assert (met[3].ioc, met[3].foc, met[3].confidence) == (2018, 2019, "High")
    gbu = block(model.books[BOMBS].pages["GBU-49"], "GBU-49")
    assert [(p.operator, p.ioc) for p in gbu] == [("", 2007), ("FRA", 2007), ("SWE", 2010), ("USA", 2018)]
    for sheet, tab, code in (("AIM-9", AAM, "USA"), ("Meteor", AAM, "GBR"), ("GBU-49", BOMBS, "USA")):
        assert code in codes(next(g for g in model.books[tab].glossary if g.sheet_name == sheet).operators)


def test_ruling_6_door_guns(r3):
    from famref.round3 import SCOPE_NOTE

    model, _ = r3
    for sheet, store in (("2 × M2HB", "rn_wessex_2xm2hb"), ("4 × M2HB", "fr_alouette_4xm2hb, fr_alouette_iii_4xm2hb")):
        d = block(model.books[PODS].pages[sheet], sheet)[0]
        assert SCOPE_NOTE in d.date_basis and "n/a" not in d.date_basis.split("; ")
        assert m(model, store).date_basis == d.date_basis and d.ioc is None


def test_rulings_8_to_12_the_sipri_five(r3):
    model, _ = r3
    aim26 = block(model.books[AAM].pages["AIM-26"], "AIM-26B")
    assert "CAN" not in [p.operator for p in aim26] and (aim26[0].ioc, aim26[0].foc) == (1962, 1964)
    assert "see final message" not in aim26[0].date_basis
    assert "CAN" not in codes(m(model, "swe_rb27").operators)
    assert "CAN" not in codes(next(g for g in model.books[AAM].glossary if g.sheet_name == "AIM-26").operators)
    assert "FRA" not in [p.operator for p in block(model.books[AAM].pages["AIM-9"], "AIM-9E")]
    fra = next(p for p in block(model.books[AAM].pages["AIM-9"], "AIM-9B") if p.operator == "FRA")
    assert (fra.ioc, fra.foc, fra.confidence, fra.stores) == (1966, 1968, "Low", "usn_aim-9b")
    assert "labeled AIM-9E" in fra.date_basis and "organization" in fra.date_basis
    assert fra.sources.endswith(" ; SIPRI Arms Transfers Database: AIM-9E Sidewinder from United States (SIPRI labels "
                                "it AIM-9E)")
    assert "FRA" in codes(m(model, "usn_aim-9b").operators) and "FRA" not in codes(m(model, "usaf_aim-9e").operators)
    e9 = block(model.books[AAM].pages["AIM-9"], "AIM-9E")[0]
    assert (e9.ioc, e9.foc, e9.confidence) == (1967, 1969, "Medium")
    j = block(model.books[AAM].pages["AIM-9"], "AIM-9J")
    irn = next(p for p in j if p.operator == "IRN")
    assert (j[0].ioc, j[0].foc, j[0].confidence) == (1972, 1974, "Medium")
    assert (irn.ioc, irn.foc, irn.confidence) == (1973, 1975, "Low") and "own-use line" not in irn.date_basis
    asp = block(model.books[AAM].pages["Aspide"], "Aspide Mk. 1A")
    assert (asp[0].operator, asp[0].ioc, asp[0].foc, asp[0].confidence) == ("ITA", 1988, 1990, "Medium")
    chn = next(p for p in asp if p.operator == "CHN")
    assert (chn.ioc, chn.confidence) == (1987, "Low") and chn.date_basis.endswith("; SIPRI only; a Japanese source conflicts")
    f65 = block(model.books[ASM].pages["AGM-65"], "AGM-65F")
    assert [(p.operator, p.ioc, p.confidence) for p in f65] == [("USA", 1991, "High")]
    esp = next(p for p in block(model.books[ASM].pages["AGM-65"], "AGM-65G") if p.operator == "ESP")
    assert (esp.ioc, esp.confidence, esp.date_basis) == (1990, "Low", "SIPRI lists AGM-65F and AGM-65G together; "
                                                         "Spanish Hornet sources name only the AGM-65G")
    assert codes(m(model, "usn_agm-65f").operators) == {"USA"} and "ESP" in codes(m(model, "usaf_agm-65g").operators)
    assert esp.sources.endswith("\nhttps://en.aviation-report.com/spanish-f-18-hornets-of-ala-15-in-zaragoza")


def test_rulings_15_to_19_the_queue(r3):
    model, _ = r3
    lau = block(model.books[PODS].pages["LAU-68"], "LAU-68")[0]
    assert (lau.operator, lau.ioc, lau.foc, lau.confidence) == ("USA", 1969, 1971, "Low")
    assert lau.sources.endswith(" ; https://fsb.raafansw.org.au/docPDF/HIST03-Going-Solo-The-Royal-Australian-Air-"
                                "Force-1946-1971.pdf")
    kh31 = model.books[ASM].pages["Kh-31"]
    assert [p.designation for p in kh31 if p.heading] == ["KH-31A", "Kh-31M", "KH-31P", "Kh-31 (variant not stated)"]
    assert [p.operator for p in block(kh31, "Kh-31 (variant not stated)")] == [
        "CHN", "IDN", "IND", "MYS", "SYR", "UGA", "VEN", "VNM", "YEM"]
    assert (block(kh31, "KH-31A")[0].ioc, block(kh31, "KH-31A")[0].confidence) == (1989, "High")
    kh58 = model.books[ASM].pages["Kh-58"]
    assert "Kh-58A" not in [p.designation for p in kh58 if p.heading]
    assert [(p.operator, p.ioc) for p in block(kh58, "Kh-58")] == [("SUN", 1980), ("CSK", 1987)]
    pen = block(model.books[ASM].pages["Penguin"], "Penguin Mk 2 Mod 7")
    assert pen[0].first_test == 1990 and m(model, "spa_agm-119b").first_test == 1990
    assert pen[0].date_basis.endswith("; first test: earliest sourced firing 11 Jan 1990, Wallops Island (first of "
                                      "eight helicopter test firings, FFI)")
    assert "ffi.no" in m(model, "spa_agm-119b").notes
    assert [p.first_test for p in pen if p.operator == "USA" or (p.operator == "ESP" and p.from_row)] == [1990, 1990]
    local = {(s, h): block(model.books[t].pages[s], h)[0].local_designation for t, s, h in (
        (AAM, "AIM-7", "AIM-7C"), (ASM, "AGM-45", "AGM-45A"), (ASM, "Kh-31", "Kh-31M"), (ASM, "Marte", "Marte-1"),
        (PODS, "AVQ-23", "AVQ-23E"))}
    assert local == {("AIM-7", "AIM-7C"): "AAM-N-6", ("AGM-45", "AGM-45A"): "ASM-N-10", ("Kh-31", "Kh-31M"): "Kh-31AD",
                     ("Marte", "Marte-1"): "Marte Mk 1", ("AVQ-23", "AVQ-23E"): ""}
    assert all(r.native == s.native for r, s in zip(model.master, dict(model.stages)["live"].master))


def test_rulings_20_to_26_pods_and_bombs(r3):
    model, _ = r3
    skipped = (R3 / "undated_skipped.tsv").read_text(encoding="utf-8")
    for store in ("swe_lp_rb04c", "swe_lp_rb04d", "swe_lp_rb24"):
        assert store in skipped and m(model, store).ioc is None
    sps = block(model.books[PODS].pages["SPS-141"], "SPS-141")[0]
    assert sps.confidence == "Low" and sps.date_basis.startswith("in service by 1969 (approximate: end of the 1960s): ")
    er = block(model.books[BOMBS].pages["LS-6"], "LS-6 500kg (ER)")[0]
    assert (er.ioc, er.first_test) == (None, 2005) and m(model, "plaaf_ls-6_500_zc").first_test == 2005
    assert "PAK" not in codes(m(model, "plaaf_ls-6_500_zc").operators)
    for store in ("am_kb44", "am_stabo"):
        assert m(model, store).country == "Germany"
    kb = block(model.books[BOMBS].pages["KB 44"], "KB 44")
    assert [(p.operator, p.ioc, p.foc, p.confidence) for p in kb] == [("DEU", 1984, 1986, "Medium")]
    assert "kudos.dfo.no" in kb[0].sources and m(model, "am_kb44").date_sources == kb[0].sources
    assert "Italy" not in [p.operator_country for p in kb] and codes(m(model, "am_kb44").operators) == {"DEU"}
    st = block(model.books[BOMBS].pages["STABO"], "STABO")
    assert [(p.operator, p.ioc, p.foc, p.confidence) for p in st] == [("DEU", 1987, 1989, "Medium"),
                                                                      ("ITA", 1989, 1991, "Low")]
    assert codes(m(model, "am_stabo").operators) == {"DEU", "ITA"}
    for sheet in ("KB 44", "STABO"):
        assert next(g for g in model.books[BOMBS].glossary if g.sheet_name == sheet).designer == "Germany"
    ofab = block(model.books[BOMBS].pages["OFAB-100"], "OFAB-100-120")[0]
    assert "1989 is only the end of the Afghan war" in ofab.date_basis
    ls500 = block(model.books[BOMBS].pages["LS-6"], "LS-6/500")[0]
    assert (ls500.operator, ls500.ioc, ls500.confidence) == ("", 2010, "Medium")


def _read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def test_the_reports_are_the_model_s(r3):
    from famref.round3 import EARLY_COLUMNS, NEXT_QUEUE_COLUMNS, OWN_USE_COLUMNS, early_ioc, next_queue3, own_use_candidates

    model, _ = r3
    for path, columns, rows in ((R3 / "early_ioc.tsv", EARLY_COLUMNS, early_ioc(model)),
                                (R3 / "own_use_candidates.tsv", OWN_USE_COLUMNS, own_use_candidates(model)),
                                (R3 / "queue_next.tsv", NEXT_QUEUE_COLUMNS, next_queue3(model))):
        assert _read(path) == [{c: str(r[c]) for c in columns} for r in rows], path.name
    queue = _read(R3 / "queue_next.tsv")  # round 3's queue as built (research/queue_next.tsv moves on with round 4)
    assert {(q["designation"], q["country"]) for q in queue if q["kind"] in ("check", "designer_dates")} == {
        ("AIM-9B", "France"), ("BD3-UMK2B", "Soviet Union / Russia"), ("HF-6", "China"), ("LS-6 500kg (ER)", "China"),
        ("BRPS-500", "Spain")}
    assert [q["designation"] for q in queue if q["kind"] == "own_use"] == [
        "AIM-9P-4", "AIM-9S", "Aspide Mk. 1A", "JSM", "JSM LAND", "Kh-31M"]  # ruling 31: not split now
    early = {(e["sheet"], e["designation"]) for e in early_ioc(model)}
    assert ("Aspide", "Aspide Mk. 1A") in early  # ruling 11 keeps the designer row
    assert not early & {("AIM-9", "AIM-9P-3"), ("Meteor", "Meteor"), ("AIM-9", "AIM-9J"), ("AGM-65", "AGM-65F")}


def test_summary_lists_each_ruling(r3):
    from famref.round3_summary import summary_markdown

    model, out = r3
    md = summary_markdown(model, out)
    for n in range(1, 33):
        assert f"### Ruling {n}:" in md
    assert "- FRA into the G of usn_aim-9b" in md and "- CAN out of the G of swe_rb27" in md


def test_each_file_names_its_base_revision(r3):
    from famref.round3 import LIVE_REVISIONS

    _model, out = r3
    names = list(out.files)
    master = next(n for n in names if n.startswith("master."))
    assert master == f"master.base{LIVE_REVISIONS['master']}.json"
    gl = next(n for n in names if n.startswith("glossary_master."))
    assert gl == f"glossary_master.base{LIVE_REVISIONS['master'] + len(out.files[master])}.json"
    for n in names:
        stem, base = re.fullmatch(r"(\w+)\.base(\d+)\.json", n).groups()
        if stem.isdigit():
            assert int(base) == LIVE_REVISIONS[stem]


def _command():
    md = (OUT / "SUMMARY.md").read_text(encoding="utf-8")
    found = re.search(r"Built with: `python3 -m famref\.round3 (build[^`]*)`", md)
    assert found, "SUMMARY.md names the build command"
    return shlex.split(found.group(1))


def test_a_rebuild_equals_the_committed_out_round3(tmp_path):
    from famref.round3 import main

    assert main(_command(), out=tmp_path) == 0
    built = sorted(p.name for p in tmp_path.iterdir())
    assert built == sorted(p.name for p in OUT.iterdir())
    for name in built:
        assert (tmp_path / name).read_bytes() == (OUT / name).read_bytes(), name


_BANNED3 = re.compile(r"PHASE-B|defence|programme|organis\w*|labelled|modelling|licence|final message|"
                      r"operators line|\bround [123]\b", re.I)


def test_written_text_is_us_english_with_no_workflow_notes():
    from tests.test_round2_outputs import written_problems

    assert written_problems(sorted(OUT.glob("*.json")), _BANNED3) == []


# Operator rows that repeat another operator row (not the designer row): ruling 32 does not cover them.
KNOWN_DUPLICATES = {("01", "AIM-26", "AIM-26B", "SWE"), ("01", "AIM-4", "AIM-4C", "SWE"),
                    ("02", "AGM-158", "AGM-158A", "AUS"), ("02", "Penguin", "Penguin Mk 2 Mod 7", "ESP"),
                    ("08", "BRU-61", "BRU-61/A", "SWE")}


def test_ruling_32_no_heading_repeats_a_code_with_the_same_or_blank_stores(r3):
    from famref.pages import PENDING
    from famref.research import workbook_numbers

    model, _ = r3
    nums = workbook_numbers(model.books)

    def stores(p):
        return set(filter(None, (p.stores or "").split(", ")))

    found = set()
    for tab, b in model.books.items():
        if nums[tab] not in ("01", "02", "03", "08"):
            continue
        for sheet, prows in b.pages.items():
            for h in (p for p in prows if p.heading):
                rows = [p for p in block(prows, h.designation) if p.operator and p.sources != PENDING]
                for a in range(len(rows)):
                    for c in range(a + 1, len(rows)):
                        x, y = rows[a], rows[c]
                        if x.operator == y.operator and (not stores(x) or not stores(y) or stores(x) == stores(y)):
                            found.add((nums[tab], sheet, h.designation, x.operator))
                            assert not (x.designer or y.designer), (sheet, h.designation, x.operator)
    assert found == KNOWN_DUPLICATES
    texts = [t for _o, t in model.corrections if "merge_pairs" in t]
    assert [int(re.search(r": (\d+) merged", t).group(1)) for t in texts] == [0, 0, 12, 14]  # 01, 02, 03, 08
    left = " ".join(t.split(". Left")[1] for t in texts if ". Left" in t)
    assert left.count("different stores") == 3 and "AGM-114K USA" in left and "GBU-12D USA" in left
