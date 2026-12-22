"""The round-4 build with its research files, rulings 1-30 (research/round4/PLAN.md; 27-30 are the
fix round), its reports and its outputs (out/round4)."""
import csv
import re
import shlex
from pathlib import Path

import pytest

from tests.test_round4 import KNOWN_DUPLICATES, ROUND4_WORKBOOKS, duplicates

ROOT = Path(__file__).resolve().parent.parent
R4 = ROOT / "research" / "round4"
OUT = ROOT / "out" / "round4"
AAM, ASM, BOMBS, ROCKETS = "Air-to-air missiles", "Air-to-surface missiles", "Bombs", "Rockets"
TORP, SONO, CM = "Torpedoes", "Sonobuoys", "Countermeasures"
RESULTS = [R4 / "results" / f"r4_0{n}.tsv" for n in range(1, 9)] + [R4 / "applied_lines.tsv"]


@pytest.fixture(scope="module")
def r4(after_round3):
    from famref.round4 import build_round4, round4_outputs

    model = build_round4(live=after_round3, results=RESULTS)
    return model, round4_outputs(model)


def block(rows, heading):
    i = next(i for i, p in enumerate(rows) if p.heading and p.designation == heading)
    out = []
    for p in rows[i + 1:]:
        if p.heading:
            break
        out.append(p)
    return out


def designer(model, tab, sheet, heading):
    rows = [p for p in block(model.books[tab].pages[sheet], heading) if p.designer]
    assert len(rows) == 1, (sheet, heading, rows)
    return rows[0]


def m(model, store):
    return next(r for r in model.master if r.store == store)


def codes(text):
    return set(filter(None, (text or "").split(", ")))


def dates(p):
    return p.ioc, p.foc, p.first_test, p.confidence


def test_every_line_is_applied_dropped_or_corrected(r4):
    model, out = r4
    assert out.problems == [] and model.rejected == []
    assert len(model.accepted) == 49 and len(model.dropped) == 29
    assert [o for o, _ in model.corrections].count("applied") == len(model.corrections) == 41


def test_rulings_1_to_4_air_to_surface(r4):
    model, _ = r4
    agm = designer(model, ASM, "AGM-45", "AGM-45B")
    assert dates(agm)[:2] + (agm.confidence,) == (1973, 1975, "Low")
    assert agm.date_basis.startswith("in service by 1973 (upper bound): introduced in the early 1970s (designation-systems)")
    cj = designer(model, ASM, "CJ-20", "CJ-20")
    assert (cj.ioc, cj.confidence, cj.operator) == (2012, "Low", "CHN") and "an inference" in cj.date_basis
    gbu = designer(model, ASM, "GBU-75", "GBU-75")
    assert dates(gbu) == (2026, 2028, 2026, "High") and gbu.operator == ""
    assert gbu.date_basis.startswith("not yet delivered; dated by its first test")
    jl = designer(model, ASM, "JL-1", "JL-1")
    assert dates(jl) == (2024, 2026, 2016, "Medium") and jl.operator == "CHN"
    assert jl.date_basis.startswith("deployed by Aug 2024 per a DIA assessment; unveiled at the Sept 2025 parade")
    assert [p.operator for p in block(model.books[ASM].pages["JL-1"], "JL-1")] == ["CHN"]  # the CHN row merged in
    assert "https://envantermedya.com/en/china-nuclear-triad" in jl.sources  # the CHN row's source (the DIA claim)
    assert (m(model, "plaaf_jl-1").ioc, m(model, "plaaf_jl-1").foc) == (2024, 2026)


def test_rulings_5_7_and_30_kormoran_moves_to_germany(r4):
    model, _ = r4
    rows = model.books[ASM].pages["AS.34"]
    k1 = block(rows, "AS.34 Kormoran")
    assert [(p.operator, p.designer) for p in k1] == [("DEU", True), ("ITA", False)]
    d, ita = k1
    assert (dates(d), d.local_designation, d.operator_country) == ((1977, 1979, 1969, "Medium"), "Kormoran 1", "Germany")
    assert d.date_basis.count("Feb 1978") == 1  # ruling 30: the researched basis gives it; nothing appended
    assert dates(ita) == (1982, 1984, None, "High") and ita.local_designation == "Kormoran 1"
    assert "https://www.milavia.net/specials/36stormo-tornado-60k" in ita.sources  # r4_02's ITA line
    assert "https://it.wikipedia.org/wiki/AS.34_Kormoran [ioc]" in ita.sources    # Italy's old designer data
    k2 = block(rows, "AS.34 Kormoran 2")
    assert [(p.operator, p.designer) for p in k2] == [("DEU", True)]  # the DEU row merged in
    assert dates(k2[0]) == (1991, 1993, 1986, "Medium")
    assert k2[0].date_basis.endswith("; another source gives first deliveries in 1992") and "chunk" not in k2[0].date_basis
    assert "https://dserver.bundestag.de/btd/16/031/1603169.pdf" in k2[0].sources
    for store, g in (("am_as34", {"DEU", "ITA"}), ("am_as34_2", {"DEU"})):
        r = m(model, store)
        assert r.country == "Germany" and codes(r.operators) == g and "Moved to Germany 2026-12-14" in r.notes
    assert (m(model, "am_as34").ioc, m(model, "am_as34").first_test) == (1977, 1969)
    g = next(g for g in model.books[ASM].glossary if g.sheet_name == "AS.34")
    assert g.designer == "Germany" and codes(g.operators) == {"DEU", "ITA"}


def test_rulings_6_8_and_9_the_rest_of_air_to_surface(r4):
    model, _ = r4
    yj1 = designer(model, ASM, "YJ-1", "YJ-1")
    assert dates(yj1)[:3] == (1983, 1985, 1983) and yj1.operator == ""
    assert yj1.date_basis.startswith("never fielded; dated by its first test (first flight with the CF-08 ramjet, 24 Jun 1983)")
    assert "speculative" in designer(model, ASM, "YJ-98", "YJ-98").date_basis
    kh41 = designer(model, ASM, "Kh-41", "Kh-41")
    assert (kh41.ioc, kh41.confidence, kh41.operator) == (1992, "Low", "") and "RUS" not in codes(m(model, "wp_as-27").operators)
    for sheet, heading, ioc in (("AGM-65", "AGM-65D-2", 2007), ("AKF-98", "AKF-98", 2022), ("AKF-98", "AKF-98A", 2022),
                                ("BRM-90", "BRM-90A", 2012), ("KD-63", "KD-63B", 2013), ("KD-63", "KD-63C", 2024),
                                ("LD-8", "LD-8A", 2024), ("RB 04", "RB 04D", 1969), ("YJ-15", "YJ-15", 2025),
                                ("YJ-83", "YJ-83KH", 2017)):
        d = designer(model, ASM, sheet, heading)
        assert (d.ioc, d.confidence) == (ioc, "Low"), heading


def test_rulings_10_to_13_sonobuoys_keep_their_sourced_foc(r4):
    model, _ = r4
    sheet = "Sonobuoy research sheet https://claude.ai/artifact/H5npcbeURtJqd46srGqC3b (Sonobuoys tab, row {})"
    for page, heading, ioc, foc, row in (("SSQ-2", "AN/SSQ-2B", 1951, 1956, 134), ("SSQ-41", "AN/SSQ-41A", 1971, 1973, 144),
                                         ("SSQ-48", "AN/SSQ-48", 1965, 1967, 145), ("SSQ-926", "SSQ-926", 2021, 2021, 53)):
        d = designer(model, SONO, page, heading)
        assert (d.ioc, d.foc, d.confidence) == (ioc, foc, "Low"), heading
        assert f"FOC {foc} kept from the sonobuoy research sheet (Sonobuoys tab, row {row})" in d.date_basis
        assert "FOC = IOC + 2" not in d.date_basis and "left blank" not in d.date_basis
        assert sheet.format(row) in d.sources
        r = m(model, d.stores)
        assert (r.ioc, r.foc, r.date_basis) == (ioc, foc, d.date_basis)
    ssq2 = block(model.books[SONO].pages["SSQ-2"], "AN/SSQ-2B")
    assert [p.operator for p in ssq2] == ["USA", "CAN"]  # USA merged in; CAN stays
    assert ssq2[0].date_basis.endswith("; the 1956 FOC may reflect the improved SSQ-2 (XN-8) of 1956, per Holler")
    for page, heading in (("SSQ-75", "AN/SSQ-75"), ("SSQ-904", "SSQ-904"), ("SSQ-50", "AN/SSQ-50A"), ("HQS-7", "HQS-7"),
                          ("SKF-1", "SKF-1")):
        assert designer(model, SONO, page, heading).ioc is None, heading  # ruling 12 drops, ruling 11 no line


def test_rulings_14_to_16_air_to_air_and_rockets(r4):
    model, _ = r4
    for sheet in ("psrak m-49B", "hpsrak m-49B"):
        d = next(p for p in model.books[ROCKETS].pages[sheet] if p.designer)
        assert (d.ioc, d.foc) == (None, 1957)
    for sheet, heading, want, start in (
            ("R-37", "R-37", (1988, 1990, 1988, "Medium"), "never fielded; dated by its first test"),
            ("AIM-424", "AIM-424", (2026, 2028, 2026, "Medium"), "not yet in service; dated by its first test"),
            ("ATASK", "ATASK", (1998, 2000, 1998, "Medium"), "never fielded; dated by its first test")):
        d = designer(model, AAM, sheet, heading)
        assert dates(d) == want and d.operator == "" and d.date_basis.startswith(start), heading
    assert "programme" not in designer(model, AAM, "ATASK", "ATASK").date_basis
    assert codes(m(model, "wp_aa-13").operators) == set()
    assert dates(designer(model, AAM, "AIM-7", "AIM-7E-4"))[:2] == (1975, 1977)
    aim92 = designer(model, AAM, "AIM-92", "AIM-92")
    assert dates(aim92) == (1987, 1990, 1981, "Medium") and "scheduled" in aim92.date_basis
    derby = designer(model, AAM, "Derby", "Derby")
    assert dates(derby)[:2] + (derby.confidence, derby.operator) == (2002, 2004, "Medium", "ISR")
    assert "Rafael said in May 2001" in derby.date_basis and "flightglobal.com" in derby.sources
    assert "ISR" not in [p.operator for p in block(model.books[AAM].pages["Derby"], "Derby") if not p.designer]
    assert designer(model, AAM, "PL-12", "PL-12A").ioc == 2016
    ffar = designer(model, ROCKETS, "90-1 FFAR", "90-1 FFAR")
    assert ffar.ioc == 2002 and "probably in use well before 2002; no earlier dated source found" in ffar.date_basis
    assert designer(model, ROCKETS, "130-2 FFAR", "130-2 FFAR").ioc is None


def test_rulings_17_18_and_27_torpedoes_and_chaff(r4):
    model, _ = r4
    a244 = designer(model, TORP, "A.244", "A.244/S")
    assert dates(a244)[:2] + (a244.confidence, a244.operator) == (1982, 1984, "Medium", "")
    store = "mm_a244s_air, it_a-244s_air"
    assert codes(m(model, store).operators) == {"ARG", "CHN"}
    assert a244.sources.endswith("\n" + m(model, store).notes) and m(model, store).notes.startswith("Combined entry: ")
    assert not [p for p in block(model.books[TORP].pages["A.244"], "A.244/S") if p.operator in ("ITA", "NGA")]
    yu12 = designer(model, TORP, "Yu-12", "Yu-12")  # ruling 27: the unsourced 2027 follows the convention
    assert dates(yu12)[:2] == (2026, 2028) and "FOC = IOC + 2" in yu12.date_basis and "Combined entry: " in yu12.sources
    rows = model.books[CM].pages["Chaff (United States)"]
    assert {p.designation for p in rows} == {"RR-144"}
    rr = designer(model, CM, "Chaff (United States)", "RR-144")
    assert dates(rr)[:2] + (rr.confidence, rr.operator) == (1991, 1993, "Low", "USA")
    assert m(model, "usn_rr144_chaff").name == "Chaff"
    g = next(g for g in model.books[CM].glossary if g.sheet_name == "Chaff (United States)")
    assert g.designations == "RR-144"
    assert {p.designation for p in model.books[CM].pages["Chaff (Soviet Union - Russia)"]} == {"Chaff"}


def test_rulings_19_to_23_own_use_and_france(r4):
    from famref.round3 import early_ioc

    model, _ = r4
    fra = next(p for p in block(model.books[AAM].pages["AIM-9"], "AIM-9B") if p.operator == "FRA")
    assert dates(fra)[:2] + (fra.confidence,) == (1965, 1967, "Low")
    assert fra.date_basis.startswith("in service by 1965 (upper bound): French Air Force Mirage IIIC (EC 2/2)")
    assert "traditions-air.fr" in fra.sources and "ffaa.net" in fra.sources
    ls6 = block(model.books[BOMBS].pages["LS-6"], "LS-6 500kg (ER)")
    srb = next(p for p in ls6 if p.operator == "SRB")
    assert (srb.ioc, srb.foc, srb.confidence) == (2026, 2028, "Low")
    assert "identified as the ER version by size class only; sources call it LS-6-500" in srb.date_basis
    assert next(p for p in ls6 if p.designer).ioc is None  # the ER designer row stays pending
    p4 = designer(model, AAM, "AIM-9", "AIM-9P-4")  # ruling 21: the designer-used logic keeps USA
    assert dates(p4)[:2] + (p4.confidence, p4.operator) == (1986, 1988, "Low", "USA")
    assert "designer use not established" in p4.date_basis and "USA" in codes(m(model, "usaf_aim-9p-4").operators)
    s = designer(model, AAM, "AIM-9", "AIM-9S")
    assert dates(s)[:2] + (s.confidence, s.operator) == (1993, 1995, "Medium", "")
    assert "USA" not in codes(m(model, "usn_aim-9s").operators)
    asp = block(model.books[AAM].pages["Aspide"], "Aspide Mk. 1A")
    assert [(p.operator, p.ioc, p.foc, p.confidence) for p in asp] == [("ITA", 1988, 1990, "Medium"),
                                                                       ("CHN", 1990, 1992, "Medium")]
    assert asp[1].date_basis.startswith("agreement Sep 1988; first 25 missiles delivered Aug 1990")
    assert asp[1].sources.endswith(  # ruling 29: the register record its basis cites
        " ; SIPRI Arms Transfers Database: Aspide from Italy, ordered 1986, delivered 1987–1991")
    assert early_ioc(model) == []  # ruling 23 clears the last one


def test_rulings_24_and_25_jsm_and_kh_31m(r4):
    model, _ = r4
    for heading, store in (("JSM", "usn_jsm"), ("JSM LAND", "usn_jsm_land")):
        d = designer(model, ASM, "JSM", heading)
        assert dates(d)[:2] + (d.confidence, d.operator, d.operator_country) == (2025, 2027, "High", "NOR", "Norway")
        assert "USA" not in [p.operator for p in block(model.books[ASM].pages["JSM"], heading)]
        r = m(model, store)
        assert r.country == "Norway" and codes(r.operators) == {"NOR"}
    assert designer(model, ASM, "JSM", "JSM LAND").date_basis.endswith("; the JSM's land-attack mode, not a separate variant")
    g = next(g for g in model.books[ASM].glossary if g.sheet_name == "JSM")
    assert g.designer == "Norway" and "USA" not in codes(g.operators)
    kh = designer(model, ASM, "Kh-31", "Kh-31M")
    assert dates(kh)[:2] + (kh.confidence, kh.operator, kh.local_designation) == (2015, 2017, "Low", "RUS", "Kh-31AD")
    assert kh.date_basis.startswith("Kh-31M = Kh-31AD: series production from 2013")
    rows = model.books[ASM].pages["Kh-31"]
    assert "DZA" not in [p.operator for p in block(rows, "Kh-31M")]
    assert "DZA" in [p.operator for p in block(rows, "Kh-31 (variant not stated)")]


def test_ruling_28_the_combined_entry_notes_are_back_under_the_page_sources(r4, after_round2):
    """Exactly the text the pages had before round 3, on its own line; the master keeps it in its notes."""
    model, _ = r4
    for sheet, heading in (("LAU-3", "LAU-3/A"), ("SPS-141", "SPS-141")):
        old = next(p for p in block(after_round2.books["Pods and racks"].pages[sheet], heading) if p.designer)
        text = old.sources.rsplit("\n", 1)[1]
        d = designer(model, "Pods and racks", sheet, heading)
        r = m(model, d.stores)
        assert text.startswith("Combined entry: ") and d.sources.endswith("\n" + text) and r.notes == text
        assert "Combined entry" not in (r.date_sources or "")


R26 = {("BBM2", "BBM2"): "CS/BBM2 (YL-14)", ("GB-1000", "GB-1000"): "TG1000 / GB5", ("GB-250", "GB-250"): "TG250 / GB3",
       ("GB-3", "GB-3"): "TG250 / GB250", ("OFAB-250", "OFAB-250-270"): "ОФАБ-250-270", ("RBK-250", "RBK-250"): "РБК-250",
       ("OFAB-100", "OFAB-100-120"): "ОФАБ-100-120", ("STABO", "STABO"): "Startbahnbombe"}


def test_ruling_26_alternate_names(r4):
    model, _ = r4
    for (sheet, heading), local in R26.items():
        assert designer(model, BOMBS, sheet, heading).local_designation == local, heading
    assert designer(model, AAM, "AIM-26", "AIM-26B").local_designation == "GAR-11A"
    assert designer(model, AAM, "Aspide", "Aspide Mk. 1A").local_designation == ""  # dropped
    for sheet, other in (("GB-3", "GB-250"), ("GB-250", "GB-3")):
        d = designer(model, BOMBS, sheet, sheet)
        assert d.date_basis.endswith(f"; the same bomb as {other} (TG250)") and m(model, d.stores).date_basis == d.date_basis


def _read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def test_the_reports_are_the_model_s(r4):
    from famref.round3 import EARLY_COLUMNS, NEXT_QUEUE_COLUMNS, OWN_USE_COLUMNS, early_ioc, next_queue3, own_use_candidates

    model, _ = r4
    for path, columns, rows in ((R4 / "early_ioc.tsv", EARLY_COLUMNS, early_ioc(model)),
                                (R4 / "own_use_candidates.tsv", OWN_USE_COLUMNS, own_use_candidates(model)),
                                (R4 / "queue_next.tsv", NEXT_QUEUE_COLUMNS,  # round 4's queue as built
                                 next_queue3(model, R4 / "queue_notes.tsv"))):
        assert _read(path) == [{c: str(r[c]) for c in columns} for r in rows], path.name
    queue = _read(R4 / "queue_next.tsv")  # research/queue_next.tsv moves on with round 5
    notes = [q for q in queue if q["kind"] in ("check", "designer_dates", "operators")]
    assert [q["designation"] for q in notes] == ["HQS-7", "SKF-1", "AN/SSQ-50A", "SSQ-955B", "hpsrak m/49B", "A.244/S",
                                                  "A.244", "KSB-2", "JSM"]
    assert all("Not written in round 4." in q["question"] for q in queue if q["kind"] == "local_designation")


def test_summary_lists_each_ruling(r4):
    from famref.round3_summary import summary_markdown
    from famref.round4 import SPEC

    model, out = r4
    md = summary_markdown(model, out, SPEC)
    for n in range(1, 31):
        assert f"### Ruling {n}:" in md
    assert "- USA out of the G of usn_jsm (corrections.tsv line 5)" in md
    assert "- CAN out of the G of swe_rb27" not in md  # round 3's changes carry over, not listed again


def test_each_file_names_its_base_revision(r4):
    from famref.round4 import LIVE_REVISIONS

    _model, out = r4
    names = list(out.files)
    assert sorted(names) == ["01.base26.json", "02.base27.json", "03.base23.json", "04.base7.json", "05.base11.json",
                             "07.base12.json", "08.base23.json", "09.base5.json", "glossary_master.base234.json",
                             "master.base231.json"]
    master = "master.base231.json"
    assert f"glossary_master.base{LIVE_REVISIONS['master'] + len(out.files[master])}.json" in names
    for n in names:
        stem, base = re.fullmatch(r"(\w+)\.base(\d+)\.json", n).groups()
        if stem.isdigit():
            assert int(base) == LIVE_REVISIONS[stem]


def _command():
    md = (OUT / "SUMMARY.md").read_text(encoding="utf-8")
    found = re.search(r"Built with: `python3 -m famref\.round4 (build[^`]*)`", md)
    assert found, "SUMMARY.md names the build command"
    return shlex.split(found.group(1))


def test_a_rebuild_equals_the_committed_out_round4(tmp_path):
    from famref.round4 import main

    assert main(_command(), out=tmp_path) == 0
    built = sorted(p.name for p in tmp_path.iterdir())
    assert built == sorted(p.name for p in OUT.iterdir())
    for name in built:
        assert (tmp_path / name).read_bytes() == (OUT / name).read_bytes(), name


_BANNED4 = re.compile(r"PHASE-B|\bdefence\b|programme|organis\w*|labelled|modelling|licence|catalogue|armour\w*|"
                      r"colour\w*|\bcentre\w*|final message|operators line|\bchunk\w*|\br[34]_0\d\b|controller|"
                      r"master list|sheet FOC|\bround [1234]\b|applied_lines|corrections\.tsv|drop\.tsv", re.I)


def test_written_text_is_us_english_with_no_workflow_notes():
    from tests.test_round2_outputs import written_problems

    assert written_problems(sorted(OUT.glob("*.json")), _BANNED4) == []


def test_no_heading_repeats_a_code_with_the_same_or_blank_stores_after_the_build(r4):
    model, _ = r4
    assert duplicates(model, ROUND4_WORKBOOKS) == KNOWN_DUPLICATES
