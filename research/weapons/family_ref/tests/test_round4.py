"""Round 4 machinery: the live state after round 3 (out/round3 as sent, rebuilt and checked file for
file), an empty build, the round-3 state carried over, file names, merge_pairs and the duplicate check."""
import copy
from pathlib import Path

import pytest

from famref.pages import PENDING

ROOT = Path(__file__).resolve().parent.parent
AAM, ASM, BOMBS, PODS = "Air-to-air missiles", "Air-to-surface missiles", "Bombs", "Pods and racks"
# Operator rows that repeat another operator row (not the designer row), from before round 3 (PLAN.md notes).
KNOWN_DUPLICATES = {("01", "AIM-26", "AIM-26B", "SWE"), ("01", "AIM-4", "AIM-4C", "SWE"),
                    ("02", "AGM-158", "AGM-158A", "AUS"), ("02", "Penguin", "Penguin Mk 2 Mod 7", "ESP"),
                    ("08", "BRU-61", "BRU-61/A", "SWE")}


def m(model, store):
    return next(r for r in model.master if r.store == store)


def corr(action, workbook, sheet, heading, code, field="", value="", source="https://example.org/c", note=""):
    return dict(action=action, workbook=workbook, sheet=sheet, heading=heading, operator_code=code, field=field,
                value=value, source=source, note=note)


def apply(model, *lines):
    from famref.round2 import apply_corrections, refresh
    from famref.round3 import correct3

    out = apply_corrections(model, [dict(line, line=n) for n, line in enumerate(lines, 2)], correct3)
    refresh(model)
    return out


@pytest.fixture(scope="module")
def empty4(after_round3):
    from famref.round4 import build_round4

    return build_round4(live=after_round3, results=(), corrections_path=None, drops_path=None, decisions_path=None)


@pytest.fixture()
def fresh4(empty4):
    return copy.deepcopy(empty4)


def test_the_live_state_is_round_3_as_sent(after_round3):
    """live_after_round3 checked the round-3 model's files against out/round3 file for file; round 3
    sent no sorts, so its master rows keep the row numbers round 2 left."""
    base = after_round3.base
    by_store = {r.store: r for r in base.master if r.store}
    for r in after_round3.live:
        if r.store:
            assert r == by_store[r.store]
    assert "FRA" in set((m(after_round3.base, "usn_aim-9b").operators or "").split(", "))


def test_an_empty_round4_build_makes_no_edits(empty4):
    from famref.round4 import round4_outputs

    out = round4_outputs(empty4)
    assert out.problems == [] and out.files == {}


def test_round_3_state_carries_over(empty4, after_round3):
    assert empty4.round == 4
    assert empty4.code_changes == after_round3.base.code_changes and len(empty4.code_changes) == 5
    assert empty4.splits == after_round3.base.splits and len(empty4.splits) == 3
    assert empty4.by_design.get("KB 44") == "Germany"
    assert m(empty4, "usaf_aim-9e").operators == m(after_round3.base, "usaf_aim-9e").operators


def test_files_name_the_round4_base_revisions(fresh4):
    from famref.round4 import LIVE_REVISIONS, round4_outputs

    assert LIVE_REVISIONS == {"master": 231, "01": 26, "02": 27, "03": 23, "04": 7, "05": 11, "06": 4, "07": 12,
                              "08": 23, "09": 5, "10": 5}
    out = apply(fresh4, corr("set", "02", "Penguin", "Penguin Mk 2 Mod 7", "NOR|designer", "confidence", "Low"),
                corr("set", "07", "SSQ-53", "AN/SSQ-53", "USA|designer", "confidence", "Low"))
    assert [o for o, _ in out] == ["applied", "applied"], out
    wave = round4_outputs(fresh4)
    assert wave.problems == [] and sorted(wave.files) == ["02.base27.json", "07.base12.json"]


def test_merge_pairs_leaves_the_sonobuoy_pairs_with_different_stores(fresh4):
    out = apply(fresh4, corr("merge_pairs", "07", "", "", ""))
    assert out[0][0] == "applied", out
    text = out[0][1]
    assert ": 0 merged into their designer rows. Left (29): " in text and text.count("different stores") == 29


def duplicates(model, workbooks):
    """(workbook, sheet, heading, code) of headings with two rows of one code and the same or blank stores."""
    from famref.research import workbook_numbers

    nums = workbook_numbers(model.books)
    found = set()
    for tab, b in model.books.items():
        if nums[tab] not in workbooks:
            continue
        for sheet, prows in b.pages.items():
            heading, rows = None, []
            for p in prows + [None]:
                if p is None or p.heading:
                    for a in range(len(rows)):
                        for c in range(a + 1, len(rows)):
                            x, y = rows[a], rows[c]
                            sx, sy = (set(filter(None, (q.stores or "").split(", "))) for q in (x, y))
                            if x.operator == y.operator and (not sx or not sy or sx == sy):
                                found.add((nums[tab], sheet, heading, x.operator))
                    if p is not None:
                        heading, rows = p.designation, []
                elif p.operator and p.sources != PENDING:
                    rows.append(p)
    return found


ROUND4_WORKBOOKS = ("01", "02", "03", "04", "05", "06", "07", "08", "09")


def test_no_heading_repeats_a_code_with_the_same_or_blank_stores(empty4):
    """Every workbook round 4 may touch (its chunks reach 01-09); only the known older pairs remain."""
    assert duplicates(empty4, ROUND4_WORKBOOKS) == KNOWN_DUPLICATES


RESULT_COLUMNS = ["kind", "family", "designation", "stores", "operator_code", "operator_country",
                  "local_designation", "ioc", "foc", "first_test", "confidence", "date_basis", "sources"]


def results4(model, tmp_path, *lines):
    from famref.round3 import apply_results3

    path = tmp_path / "r4_test.tsv"
    path.write_text("\t".join(RESULT_COLUMNS) + "\n" + "".join(
        "\t".join(str(x.get(c, "")) for c in RESULT_COLUMNS) + "\n" for x in lines), encoding="utf-8")
    n = len(model.accepted)
    apply_results3(model, [path], [])
    return model.accepted[n:], model.rejected


def test_a_derived_foc_leaves_a_sourced_foc_where_the_ioc_was_blank(fresh4, tmp_path):
    """Round 4's ruling 10: a line whose FOC is only "IOC + 2" fills the IOC of a row that had an
    FOC but no IOC, and keeps that FOC when the row's basis did not derive it."""
    ssq = dict(kind="designer_dates", family="SSQ-2", designation="AN/SSQ-2B", stores="alm_ssq-2", operator_code="USA",
               operator_country="United States", ioc="1951", foc="1953", confidence="Low",
               date_basis="in service by 1951 (upper bound): RCN manual; FOC = IOC + 2; designer used: yes",
               sources="https://example.org/ssq2")
    acc, rej = results4(fresh4, tmp_path, ssq)
    assert len(acc) == 1, rej
    d = next(p for p in fresh4.books["Sonobuoys"].pages["SSQ-2"] if p.designer and p.designation == "AN/SSQ-2B")
    assert (d.ioc, d.foc) == (1951, 1956) and (m(fresh4, "alm_ssq-2").ioc, m(fresh4, "alm_ssq-2").foc) == (1951, 1956)
    agm = dict(kind="designer_dates", family="AGM-45", designation="AGM-45B", stores="usn_agm-45", operator_code="USA",
               operator_country="United States", ioc="1973", foc="1975", confidence="Low",
               date_basis="in service by 1973 (upper bound): early 1970s; FOC = IOC + 2; designer used: yes",
               sources="https://example.org/agm45")
    acc, rej = results4(fresh4, tmp_path, agm)
    assert len(acc) == 1, rej
    assert (m(fresh4, "usn_agm-45").ioc, m(fresh4, "usn_agm-45").foc) == (1973, 1975)  # its old 1972 was derived


SHEET = "Sonobuoy research sheet https://claude.ai/artifact/H5npcbeURtJqd46srGqC3b (Sonobuoys tab, row {})"


def sono(model, sheet, heading):
    return next(p for p in model.books["Sonobuoys"].pages[sheet] if p.designer and p.designation == heading)


def test_a_kept_foc_keeps_its_source_and_the_basis_says_where_it_comes_from(fresh4, tmp_path):
    """The kept FOC stays sourced: the line's FOC clause names the sonobuoy research sheet row, and the
    sheet's source follows the line's sources, on the page and in the master; an FOC the line derives
    to the same year counts as kept too."""
    from famref.verify import check_books

    ssq = dict(kind="designer_dates", family="SSQ-41", designation="AN/SSQ-41A", stores="alm_ssq-41a",
               operator_code="USA", operator_country="United States", ioc="1971", foc="1973", confidence="Low",
               date_basis="in service by 1971 (upper bound): MIL-S-22793C(AS) dated 1971; FOC = IOC + 2; designer used: yes",
               sources="https://example.org/a ; https://example.org/b")
    acc, rej = results4(fresh4, tmp_path, ssq)
    assert len(acc) == 1, rej
    d, r = sono(fresh4, "SSQ-41", "AN/SSQ-41A"), m(fresh4, "alm_ssq-41a")
    basis = ("in service by 1971 (upper bound): MIL-S-22793C(AS) dated 1971; FOC 1973 kept from the sonobuoy research "
             "sheet (Sonobuoys tab, row 144); designer used: yes")
    sources = "https://example.org/a ; https://example.org/b ; " + SHEET.format(144)
    assert (d.ioc, d.foc, d.date_basis, d.sources) == (1971, 1973, basis, sources)
    assert (r.ioc, r.foc, r.date_basis, r.date_sources) == (1971, 1973, basis, sources)
    assert check_books(fresh4.check_rows, fresh4.books) == []


def test_a_blank_foc_line_fills_the_ioc_and_keeps_the_sourced_foc(fresh4, tmp_path):
    """Round 4's ruling 13: a line with no FOC fills the IOC of a row whose FOC is sourced and leaves
    that FOC; a line with no FOC for a row with nothing to keep is rejected, as before."""
    ssq = dict(kind="designer_dates", family="SSQ-48", designation="AN/SSQ-48", stores="alm_ssq-48",
               operator_code="USA", operator_country="United States", ioc="1965", foc="", confidence="Low",
               date_basis="in service by 1965 (upper bound): NAVWEPS handbook dated 1965; no delivery date found; "
                          "FOC left blank (sheet FOC stays); designer used: yes",
               sources="https://example.org/ssq48")
    acc, rej = results4(fresh4, tmp_path, ssq)
    assert len(acc) == 1, rej
    d, r = sono(fresh4, "SSQ-48", "AN/SSQ-48"), m(fresh4, "alm_ssq-48")
    assert (d.ioc, d.foc, r.ioc, r.foc) == (1965, 1967, 1965, 1967)
    assert d.date_basis == ("in service by 1965 (upper bound): NAVWEPS handbook dated 1965; no delivery date found; "
                            "FOC 1967 kept from the sonobuoy research sheet (Sonobuoys tab, row 145); designer used: yes")
    assert d.sources == "https://example.org/ssq48 ; " + SHEET.format(145) == r.date_sources
    brm = dict(kind="designer_dates", family="BRM-90", designation="BRM-90A", stores="plaaf_hs-90a",
               operator_code="CHN", operator_country="China", ioc="2012", foc="", confidence="Low",
               date_basis="announcement 2012; designer used: no", sources="https://example.org/brm")
    acc, rej = results4(fresh4, tmp_path, brm)
    assert acc == [] and "designer dates need both IOC and FOC" in rej[-1][2]
    assert m(fresh4, "plaaf_hs-90a").ioc is None


def test_a_designer_line_keeps_the_master_note_shown_under_the_page_sources(fresh4, tmp_path):
    """A designer line's sources replace the designer row's, but a master note the page showed under
    them (a combined entry) stays under the new sources; the master note itself is unchanged."""
    note = m(fresh4, "mm_a244s_air, it_a-244s_air").notes
    assert note.startswith("Combined entry: ")
    line = dict(kind="designer_dates", family="A.244", designation="A.244/S", stores="mm_a244s_air, it_a-244s_air",
                operator_code="ITA", operator_country="Italy", ioc="1982", foc="1984", confidence="Medium",
                date_basis="first delivery to anyone 1982 (SIPRI); FOC = IOC + 2; designer used: no",
                sources="SIPRI ; https://example.org/a244")
    acc, rej = results4(fresh4, tmp_path, line)
    assert len(acc) == 1, rej
    d = next(p for p in fresh4.books["Torpedoes"].pages["A.244"] if p.designer and p.designation == "A.244/S")
    assert (d.ioc, d.foc, d.operator) == (1982, 1984, "")
    assert d.sources == "SIPRI ; https://example.org/a244\n" + note
    r = m(fresh4, "mm_a244s_air, it_a-244s_air")
    assert r.notes == note and r.date_sources == "SIPRI ; https://example.org/a244"


def test_rename_heading_renames_the_page_heading_only(fresh4):
    """Round 4's ruling 18: the US chaff heading becomes RR-144 on its page (the heading, the rows under
    it and the Glossary's Designations); the master's name stays Chaff and the Soviet heading stays."""
    from famref.round4 import round4_outputs

    sheet = "Chaff (United States)"
    out = apply(fresh4, corr("rename_heading", "09", sheet, "Chaff", "", value="RR-144"))
    assert out[0][0] == "applied", out
    prows = fresh4.books["Countermeasures"].pages[sheet]
    assert {p.designation for p in prows} == {"RR-144"} and prows[0].heading
    g = next(g for g in fresh4.books["Countermeasures"].glossary if g.sheet_name == sheet)
    assert g.designations == "RR-144"
    assert m(fresh4, "usn_rr144_chaff").name == "Chaff"
    assert {p.designation for p in fresh4.books["Countermeasures"].pages["Chaff (Soviet Union - Russia)"]} == {"Chaff"}
    wave = round4_outputs(fresh4)
    assert wave.problems == [] and sorted(wave.files) == ["09.base5.json"]
    again = apply(fresh4, corr("rename_heading", "09", sheet, "Chaff", "", value="RR-144"))
    assert again[0][0] == "rejected" and "no heading 'Chaff'" in again[0][1]


def test_designer_use_not_established_keeps_the_designer_rows_code(fresh4, tmp_path):
    """Round 4's ruling 21: "designer use not established" is no evidence of no use: the line fills
    the dates and the designer row keeps its code as it stands (USA stays on AIM-9P-4 and in its G);
    a designer row with no code gets none."""
    line = dict(kind="designer_dates", family="AIM-9", designation="AIM-9P-4", stores="usaf_aim-9p-4",
                operator_code="USA", operator_country="United States", ioc="1986", foc="1988", confidence="Low",
                date_basis="first delivery 1986 (SIPRI: Egypt); FOC = IOC + 2; designer use not established "
                           "(USAF adoption date not found)", sources="https://example.org/p4")
    acc, rej = results4(fresh4, tmp_path, line)
    assert len(acc) == 1 and acc[0]["kind"] == "designer_dates", rej
    from famref.round2 import refresh

    refresh(fresh4)
    d = next(p for p in fresh4.books[AAM].pages["AIM-9"] if p.designer and p.designation == "AIM-9P-4")
    assert (d.operator, d.ioc, d.foc, d.confidence) == ("USA", 1986, 1988, "Low")
    assert "USA" in m(fresh4, "usaf_aim-9p-4").operators.split(", ")
    brm = dict(kind="designer_dates", family="BRM-90", designation="BRM-90A", stores="plaaf_hs-90a",
               operator_code="CHN", operator_country="China", ioc="2012", foc="2014", confidence="Low",
               date_basis="announcement 2012; FOC = announcement + 2; designer use not established",
               sources="https://example.org/brm")
    acc, rej = results4(fresh4, tmp_path, brm)
    assert len(acc) == 1 and acc[0]["kind"] == "designer_export", rej
    d = next(p for p in fresh4.books[ASM].pages["BRM-90"] if p.designer and p.designation == "BRM-90A")
    assert (d.operator, d.ioc) == ("", 2012)


def test_a_designer_move_takes_the_old_code_out_of_g_where_no_row_keeps_it(fresh4):
    """Round 4's ruling 24: JSM moves to Norway and USA leaves its G (no row under the heading carries
    USA any more); Kormoran 1 keeps ITA in G, because the ITA row split off the designer row keeps it."""
    out = apply(fresh4, corr("move_designer", "02", "JSM", "JSM", "USA|designer", value="Norway"),
                corr("split_own", "02", "AS.34", "AS.34 Kormoran", "ITA"),
                corr("move_designer", "02", "AS.34", "AS.34 Kormoran", "ITA|designer", value="Germany"))
    assert [o for o, _ in out] == ["applied"] * 3, out
    assert "USA out of master G of usn_jsm" in out[0][1]
    assert "USA" not in (m(fresh4, "usn_jsm").operators or "").split(", ")
    assert "NOR" in m(fresh4, "usn_jsm").operators.split(", ")
    assert m(fresh4, "usn_jsm").country == "Norway"
    assert "ITA" in m(fresh4, "am_as34").operators.split(", ") and "out of master G" not in out[2][1]


def test_add_source_of_the_master_note_puts_it_back_under_the_page_sources(fresh4):
    """Round 4's ruling 28: an add_source whose value is the row's own master note (a combined entry
    the page showed under its sources) puts it back there, on its own line, on the page only; the
    master's Date sources do not take it. Any other add_source works as before."""
    store = "usn_lau-3a, usn_lau-3a_apache, usa_lau-3a_apache"
    note, before = m(fresh4, store).notes, m(fresh4, store).date_sources
    assert note.startswith("Combined entry: ")
    out = apply(fresh4, corr("set", "08", "LAU-3", "LAU-3/A", "USA|designer", "add_source", note))
    assert out[0][0] == "applied" and "page only" in out[0][1], out
    d = next(p for p in fresh4.books[PODS].pages["LAU-3"] if p.designer and p.designation == "LAU-3/A")
    assert d.sources.endswith(" ; https://man.fas.org/dod-101/sys/ac/equip/lau-hydra-7.htm\n" + note)
    assert m(fresh4, store).date_sources == before and m(fresh4, store).notes == note
    again = apply(fresh4, corr("set", "08", "LAU-3", "LAU-3/A", "USA|designer", "add_source", note))
    assert again[0][0] == "applied" and "already" in again[0][1]
    assert d == next(p for p in fresh4.books[PODS].pages["LAU-3"] if p.designer and p.designation == "LAU-3/A")
