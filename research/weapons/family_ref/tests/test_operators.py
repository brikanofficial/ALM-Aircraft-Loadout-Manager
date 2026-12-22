from pathlib import Path

import pytest

from famref.families import load_designers, load_local, load_overrides
from famref.load import load_moved
from famref.model import MasterRow
from famref.operators import (
    Evidence, designer_evidence, final_codes, link_evidence, load_aliases, moved_evidence,
    note_candidates, row_codes, sipri_records,
)

ROOT = Path(__file__).resolve().parent.parent
INPUT = ROOT / "input"
HEADER = ("Recipient,Supplier,Year of order, ,Number ordered, ,Weapon designation,"
          "Weapon description,Deliveries in the Year Range, ,Year(s) of delivery,status,"
          "Comments,SIPRI TIV per unit,SIPRI TIV for total order,SIPRI TIV of delivered weapons")


def mk(name="X-1", country="United States", tab="Bombs", row=2, ioc=1980, store="s_x1", **kw):
    base = dict(tab=tab, row=row, guidance=None, country=country, name=name, native=None,
                nato=None, nickname=None, store=store, source=None, first_test=None,
                ioc=ioc, foc=None, date_sources="https://example.org/x [ioc]", date_basis=None, notes=None,
                game_dates=None)
    base.update(kw)
    return MasterRow(**base)


def write_csv(tmp_path, *lines):
    path = tmp_path / "sipri.csv"
    pre = [f"preamble line {i}" for i in range(11)]
    path.write_text("\n".join(pre + [HEADER, *lines]) + "\n", encoding="utf-8")
    return path


def test_sipri_uncertain_rows_parse(tmp_path):
    path = write_csv(
        tmp_path,
        "Afghanistan,Soviet Union,1956,?,8,?,An-2,light transport aircraft,8,?,1957,New,,1,8,8",
    )
    ev = sipri_records(path, {"An-2": r"^An-2$"})
    assert [(e.family, e.code, e.kind, e.confidence, e.ioc) for e in ev] == [
        ("An-2", "AFG", "sipri", "High", 1957)]


def test_sipri_variant_match(tmp_path):
    path = write_csv(
        tmp_path,
        "Sweden,United States,1970,,50,,AIM-9L Sidewinder,short-range air-to-air missile,50,,1980; 1981,New,,1,50,50",
        "Egypt,Soviet Union,1970,,10,,R-27,long-range air-to-air missile,10,,1990,New,,1,10,10",
    )
    ev = sipri_records(path, {"AIM-9": r"^AIM-9", "R-27": r"^R-27"})
    by = {e.family: e for e in ev}
    assert (by["AIM-9"].designation, by["AIM-9"].code, by["AIM-9"].ioc) == ("AIM-9L", "SWE", 1980)
    assert by["R-27"].designation is None  # family-level only: never sets a master cell


def test_sipri_undelivered_and_non_state_skipped(tmp_path):
    path = write_csv(
        tmp_path,
        "Sweden,United States,1970,,50,,AIM-9L Sidewinder,x,0,,,New,,1,50,0",
        "Hezbollah (Lebanon)*,Iran,1970,,5,,AIM-9L Sidewinder,x,5,,1990,New,,1,5,5",
    )
    assert sipri_records(path, {"AIM-9": r"^AIM-9"}) == []


@pytest.fixture(scope="module")
def moved():
    return load_moved(INPUT / "hidden.xlsx")


@pytest.fixture(scope="module")
def ctx():
    return (load_local(ROOT / "data" / "local_designations.tsv"),
            load_designers(ROOT / "data" / "designers.tsv"),
            load_overrides(ROOT / "data" / "family_overrides.tsv"))


def test_moved_no_record_not_counted(moved, ctx):
    local, designers, over = ctx
    ev = moved_evidence(moved, local, designers, over)
    assert not [e for e in ev if e.code == "NLD" and "rnn_mk_11" in (e.stores or "")]
    assert any(e.code == "FRA" for e in ev)  # the rest still count


def test_moved_photo_counts_low(moved, ctx):
    local, designers, over = ctx
    ev = [e for e in moved_evidence(moved, local, designers, over)
          if "rnzaf_crv7" in (e.stores or "")]
    assert [(e.code, e.confidence, e.kind) for e in ev] == [("NZL", "Low", "moved")]


def test_designer_needs_ioc():
    designers = {"X-1": "United States"}
    assert designer_evidence([mk(ioc=None)], designers) == []
    ev = designer_evidence([mk(ioc=1980)], designers)
    assert [(e.code, e.kind, e.from_row) for e in ev] == [("USA", "designer", ("Bombs", 2))]


def test_generic_and_unknown_designers_carry_no_code():
    rows = [mk("Pilot", country="Generic", tab="Other")]
    assert designer_evidence(rows, {}) == []


def test_soviet_code_by_year():
    designers = {"R-3": "Soviet Union / Russia"}
    old = designer_evidence([mk("R-3S", country="Soviet Union / Russia", ioc=1962)], designers)
    new = designer_evidence([mk("R-3S", country="Soviet Union / Russia", ioc=1995)], designers)
    assert (old[0].code, new[0].code) == ("SUN", "RUS")


def ev(code, tab="Bombs", row=2, kind="designer"):
    return Evidence(family="X-1", designation="X-1", code=code, kind=kind,
                    confidence="High", from_row=(tab, row))


def test_row_codes_format():
    evidence = [ev("USA"), ev("SWE"), ev("ESP"), ev("FRA", row=3), ev("NOR", kind="note")]
    assert row_codes(evidence, "Bombs", 2) == "ESP, SWE, USA"
    assert row_codes(evidence, "Bombs", 9) == ""


def test_sipri_utf8_and_latin1_recipient(tmp_path):
    line = "C\u00f4te d'Ivoire,France,1990,,5,,AIM-9L Sidewinder,x,5,,1995,New,,1,5,5"
    path = write_csv(tmp_path, line)
    assert [e.code for e in sipri_records(path, {"AIM-9": r"^AIM-9"})] == ["CIV"]
    path.write_bytes(path.read_text(encoding="utf-8").encode("latin-1"))
    assert [e.code for e in sipri_records(path, {"AIM-9": r"^AIM-9"})] == ["CIV"]


def test_skipped_country_names_are_collected(tmp_path):
    path = write_csv(
        tmp_path,
        "Biafra,France,1967,,5,,AIM-9L Sidewinder,x,5,,1968,New,,1,5,5")
    skipped = set()
    assert sipri_records(path, {"AIM-9": r"^AIM-9"}, skipped) == []
    assert skipped == {"Biafra"}


def test_aliases_do_not_match_longer_numbers():
    import re
    aliases = load_aliases(ROOT / "data" / "sipri_aliases.tsv")
    assert re.search(aliases["YJ-9"], "YJ-9E") and not re.search(aliases["YJ-9"], "YJ-91")
    assert not re.search(aliases["AIM-4"], "AIM-47")


def fam_rows():
    return [mk("Mk 46", tab="Torpedoes", row=2), mk("Mk 4", tab="Torpedoes", row=3),
            mk("Mk 46 Mod 5", tab="Torpedoes", row=4)]


def sip(designation, family="MK 46"):
    return Evidence(family=family, designation=designation, code="SWE", kind="sipri",
                    confidence="High", ioc=1980)


def test_variant_less_sipri_never_sets_a_master_cell():
    out = link_evidence([sip(None)], fam_rows())
    assert [e.from_row for e in out] == [None]
    assert row_codes(out, "Torpedoes", 2) == ""


def test_prefix_boundaries():
    rows = [mk("YJ-91", tab="ASM", row=2), mk("YJ-9E", tab="ASM", row=3)]
    out = link_evidence([sip("YJ-9", "YJ-9")], rows)
    assert [e.from_row for e in out] == [None]  # YJ-9 is not YJ-91 or YJ-9E
    out = link_evidence([sip("Mk 4")], fam_rows())
    assert [e.from_row for e in out] == [None]  # "Mk 4" does not match "Mk 46"
    out = link_evidence([sip("Mk 46")], fam_rows())
    assert [e.from_row for e in out] == [("Torpedoes", 2)]  # exact beats prefix
    out = link_evidence([sip("CRV7", "CRV7")], [mk("CRV7 (HE)", tab="Rockets", row=5)])
    assert [e.from_row for e in out] == [("Rockets", 5)]


def test_unresolvable_designer_raises():
    rows = [mk("Zed-1", country="France"), mk("Zed-1", country="Italy", row=3, store="s2")]
    with pytest.raises(ValueError, match="Zed-1"):
        designer_evidence(rows, {})


def test_fuel_tanks_take_their_own_country():
    rows = [mk("800 l. Droptank", tab="Fuel tanks", country="China"),
            mk("800 l. Droptank", tab="Fuel tanks", country="Soviet Union / Russia", row=3,
               store="s2", ioc=1975),
            mk("800 l. Droptank", tab="Fuel tanks", country="France", row=4, store="s3", ioc=None)]
    ev = designer_evidence(rows, {})
    assert [(e.code, e.kind) for e in ev] == [("CHN", "designer"), ("SUN", "designer")]


def test_yemen_codes():
    from famref.codes import code_for
    assert (code_for("North Yemen"), code_for("South Yemen")) == ("YEM", "YMD")


def test_an_ioc_year_counts_only_with_a_date_source():
    designers = {"X-1": "United States"}
    assert designer_evidence([mk(date_sources=None)], designers) == []
    assert designer_evidence([mk(date_sources="  ")], designers) == []
    assert designer_evidence([mk()], designers)[0].ioc == 1980
    # a hidden-sheet row may still count by a stated use
    used = hidden(ioc=1985, date_sources=None, date_basis="in Italian use by 1985 (photo)")
    assert [e.ioc for e in moved_evidence([used], {}, {})] == [1985]


@pytest.mark.parametrize("basis", ["first delivery 1980; no record of receipt by the Italian Air Force",
                                   "service entry 1980; no record of its delivery found"])
def test_a_row_saying_no_record_of_receipt_does_not_count(basis):
    assert designer_evidence([mk(country="Italy", date_basis=basis)], {"X-1": "United States"}) == []


def test_non_designer_row_needs_ioc():
    designers = {"X-1": "United States"}
    assert designer_evidence([mk(country="Sweden", ioc=None)], designers) == []
    assert designer_evidence([mk(country="Sweden", ioc=1990)], designers)[0].kind == "moved"


def hidden(**kw):
    from famref.model import MovedRow
    row = mk(**{"country": "Italy", "ioc": None, "tab": "Bombs", **kw})
    return MovedRow(**{**row.__dict__, "from_tab": "Bombs"})


@pytest.mark.parametrize("basis,notes,counted", [
    ("n/a; never in service in Italy; confidence low", None, False),
    ("n/a; no record of delivery; confidence low", None, False),
    ("n/a; in Italian use by 1985 (photo); confidence low", None, True),
    ("n/a; unknown", None, False),
    ("first delivery 1990", "fictional / what-if store", False),
])
def test_moved_requires_positive_use(basis, notes, counted):
    ev = moved_evidence([hidden(date_basis=basis, notes=notes)], {}, {})
    assert bool(ev) is counted


def test_confidence_read_from_notes_too():
    ev = designer_evidence([mk(date_basis=None, notes="x; confidence low")], {"X-1": "United States"})
    assert ev[0].confidence == "Low"


def test_note_candidates_find_other_countries():
    rows = [mk(notes="Also bought by Norway in 1990. Built in the United States.")]
    out = note_candidates(rows)
    assert [(e.code, e.kind, name) for e, name, _ in out] == [("NOR", "note", "Norway")]


def test_final_codes_union(tmp_path):
    kept = tmp_path / "kept.tsv"
    kept.write_text("tab\trow\tstore\tcode\nBombs\t2\ts_x1\tNOR\nBombs\t7\ts_new\tFIN\n")
    out = final_codes([("Bombs", 2, "s_x1", "USA"), ("Bombs", 3, "s_y", "")], kept)
    assert out == [("Bombs", 2, "s_x1", "NOR, USA"), ("Bombs", 3, "s_y", ""),
                   ("Bombs", 7, "s_new", "FIN")]


# --- fix wave, fix 1: group-level SIPRI strings never land on a more specific row ------------
def aim120_rows():
    return [mk("AIM-120C-5", tab="Air-to-air missiles", row=10, store="c5"),
            mk("AIM-120C-7", tab="Air-to-air missiles", row=11, store="c7"),
            mk("AIM-120B", tab="Air-to-air missiles", row=12, store="b")]


def test_group_string_is_not_credited_to_a_sub_variant():
    out = link_evidence([sip("AIM-120C", "AIM-120")], aim120_rows())
    assert [e.from_row for e in out] == [None]
    assert out[0].designation == "AIM-120C (variant not stated)"
    assert row_codes(out, "Air-to-air missiles", 10) == ""


def test_as_sent_rule_still_credits_the_sub_variant():
    out = link_evidence([sip("AIM-120C", "AIM-120")], aim120_rows(), strict=False)
    assert [e.from_row for e in out] == [("Air-to-air missiles", 10), ("Air-to-air missiles", 11)]


def test_block_suffix_is_not_a_prefix_match():
    rows = [mk("AGM-88B Block II", tab="ASM", row=4), mk("AGM-88B Block IIIA", tab="ASM", row=5)]
    out = link_evidence([sip("AGM-88B", "AGM-88")], rows)
    assert [(e.from_row, e.designation) for e in out] == [(None, "AGM-88B (variant not stated)")]


def test_paren_remainder_still_links_and_unrelated_numbers_stay_apart():
    out = link_evidence([sip("CRV7", "CRV7")], [mk("CRV7 (HE)", tab="Rockets", row=5),
                                                 mk("CRV7 (SAP)", tab="Rockets", row=6)])
    assert [e.from_row for e in out] == [("Rockets", 5), ("Rockets", 6)]
    out = link_evidence([sip("Mk 4")], fam_rows())
    assert [(e.from_row, e.designation) for e in out] == [(None, "Mk 4")]  # not a group of Mk 46


def test_alias_table_links_a_differently_spelled_variant_or_names_a_group():
    rows = [mk("GBU-12/B", row=72, store="usn_gbu-12"), mk("GBU-12D", row=73, store="usn_gbu-12d")]
    aliases = {("GBU-12", "GBU12"): ("GBU-12/B", "variant")}
    out = link_evidence([sip("GBU-12", "GBU-12")], rows, aliases=aliases)
    assert [e.from_row for e in out] == [("Bombs", 72)]
    assert out[0].designation == "GBU-12/B"
    out = link_evidence([sip("GBU-12", "GBU-12")], rows)  # without the alias: GBU-12 names the group
    assert [(e.from_row, e.designation) for e in out] == [(None, "GBU-12 (variant not stated)")]
    group = {("R-27", "R27RT"): ("R-27R/T", "group")}
    out = link_evidence([sip("R-27R/T", "R-27")], [mk("R-27R", tab="AAM", row=3)], aliases=group)
    assert [(e.from_row, e.designation) for e in out] == [(None, "R-27R/T (variant not stated)")]


# --- fix wave, fix 2: SIPRI deliveries for surface launch do not count (aircraft use only) -----
from famref.operators import surface_only  # noqa: E402


@pytest.mark.parametrize("comment", [
    "Surface-to-air version; for Lupo (Carvajal) frigates",
    "Aspide-2000 SAM version; for Spada-2000 SAM systems",
    "For SPYDER-MR air-defence system",
    "S-2 (SS-C-2b Samlet) coast defence version",
    "For Marte coastal defence systems from France",
    "For Project-1241 (Tarantul) missile boats",
    "For modernized Project-1234 (Nanuchka or Hamidou) corvettes",
    "For Delhi (Project-15) and modernized Kashin-2 (Rajput) destroyers",
    "For 3 Daphne (Hangor) submarines",
    "Second-hand; aid after 2022 Russian invasion of Ukraine; for use from land-based launchers",
    "For Fearless patrol craft; A-244/S version",
    "Marte-2/N version; for 12 Ghannatha FAC",
    "For Wielingen frigates; RIM-7H Sea Sparrow (SAM) version",
    "$50 m deal; for use with Skyguard SAM systems",
    "AIM-120C-7 version for NASAMS SAM system from Norway",
    "For IRIS-T SAM launchers",
])
def test_surface_only_comments(comment):
    assert surface_only(comment)


@pytest.mark.parametrize("comment", [
    "",
    "For MiG-29 combat aircraft",
    "For MEKO-A200 frigates and Super Lynx helicopters",
    "Incl for P-3 ASW/MP aircraft and surface combat ships",
    "For Mirage-3S and modernized Hunter combat aicraft",
    "Aid after 2022 Russian invasion of Ukraine; for NASAMS-2 SAM systems and F-16 combat aircraft",
    "For MH-60R helicopters; for anti-ship role",
    "Chinese designation PL-8; possibly also for use as SAM; no. could be much lower or higher",
    "For Lynx anti-submarine helicopters",
    "Second-hand; for use against Argentine radars on Falklands in 1982 Falklands War",
    "Incl RIM-7F Sea Sparrow (SAM) version",  # includes the SAM version: not surface only
    "For SAM systems; also for F-16 combat aircraft",  # an aircraft in an "also" clause still counts
])
def test_air_or_unstated_comments_count(comment):
    assert not surface_only(comment)


def test_surface_lines_are_left_out_but_air_lines_of_the_same_recipient_count(tmp_path):
    path = write_csv(
        tmp_path,
        'Greece,Norway,1978,,50,,Penguin-2,anti-ship missile,50,,1980; 1981,New,For Combattante-3 (Kavaloudis) missile boats,1,50,50',
        'Greece,Norway,1998,,10,,Penguin-2,anti-ship missile,10,,2001,New,For S-70B helicopters,1,10,10',
        'Turkiye,Norway,1972,,30,,Penguin-1,anti-ship missile,30,,1975,New,For modernized Jaguar (Kartal) missile boats,1,30,30',
    )
    ev = sipri_records(path, {"Penguin": r"^Penguin-"})
    assert [(e.designation, e.code, e.ioc) for e in ev] == [("Penguin-2", "GRC", 2001)]
    every = sipri_records(path, {"Penguin": r"^Penguin-"}, exclude_surface=False)
    assert sorted((e.designation, e.code, e.ioc) for e in every) == [
        ("Penguin-1", "TUR", 1975), ("Penguin-2", "GRC", 1980)]


# --- controller ruling 1: a SIPRI comment that names the variant routes the line --------------
def test_comment_names_the_variant(tmp_path):
    from famref.operators import load_sipri_comment_variants

    rules = tmp_path / "rules.tsv"
    rules.write_text("family\tdesignation\tcomment_regex\ttarget\tkind\treason\n"
                     "Penguin\tPenguin-2\t\\bMod-?7\\b|AGM-119\tPenguin Mk 2 Mod 7\tvariant\tx\n"
                     "Penguin\tPenguin-2\t\\bMod-?\\d\tPenguin-2\tgroup\ty\n", encoding="utf-8")
    path = write_csv(
        tmp_path,
        'Greece,Norway,1994,,10,,Penguin-2,anti-ship missile,10,,1994; 1995,New,$21 m deal; Penguin-2 Mod-7 version for S-70B (SH-60B) helicopters,1,10,10',
        'United States,Norway,1990,,10,,Penguin-2,anti-ship missile,10,,1991,New,For SH-60B helicopters; designated AGM-119B by USA,1,10,10',
        'Brazil,Norway,2011,,10,,Penguin-2,anti-ship missile,10,,2012,New,NOK140 m ($20 m) deal; for SH-60 helicopters,1,10,10',
        'Chile,Norway,2011,,10,,Penguin-2,anti-ship missile,10,,2013,New,Penguin-2 Mod-3 version for helicopters,1,10,10',
    )
    ev = sipri_records(path, {"Penguin": r"^Penguin-"}, comment_variants=load_sipri_comment_variants(rules))
    assert sorted((e.code, e.designation) for e in ev) == [
        ("BRA", "Penguin-2"), ("CHL", "Penguin-2 (variant not stated)"),
        ("GRC", "Penguin Mk 2 Mod 7"), ("USA", "Penguin Mk 2 Mod 7")]
    assert [e.designation for e in sipri_records(path, {"Penguin": r"^Penguin-"})].count("Penguin-2") == 4


def test_build_writes_the_evidence_and_operator_files(tmp_path):
    """operators.build on a copy of the inputs: its files, and operators_final = auto + kept notes."""
    import csv
    import shutil

    from famref.load import load_master
    from famref.operators import SIPRI_CSV, build

    (tmp_path / "input").mkdir()
    for name in ("master.xlsx", "hidden.xlsx"):
        (tmp_path / "input" / name).symlink_to(INPUT / name)
    shutil.copytree(ROOT / "data", tmp_path / "data", ignore=shutil.ignore_patterns("as_*", "fragments"))
    kinds, with_codes, blank, n_notes, skipped = build(tmp_path, SIPRI_CSV)

    def read(path):
        with open(path, encoding="utf-8", newline="") as f:
            return list(csv.reader(f, delimiter="\t"))

    rows = [r for r in load_master(INPUT / "master.xlsx") if not r.heading]
    auto = read(tmp_path / "out" / "operators_auto.tsv")
    final = read(tmp_path / "data" / "operators_final.tsv")
    assert auto[0] == final[0] == ["tab", "row", "store", "codes"]
    assert [(t, int(n)) for t, n, *_ in auto[1:]] == [(r.tab, r.row) for r in rows]
    assert with_codes + blank == len(final) - 1 and with_codes > 400
    kept = {(t, n, c) for t, n, _s, c, *_ in read(ROOT / "data" / "note_kept.tsv")[1:]}
    final_codes_ = {(t, n): set(c.split(", ")) for t, n, _s, c in final[1:]}
    assert all(c in final_codes_[(t, n)] for t, n, c in kept)
    evidence = read(tmp_path / "out" / "evidence.tsv")
    assert evidence[0][:4] == ["family", "designation", "code", "kind"]
    assert {line[3] for line in evidence[1:]} == {"designer", "moved", "sipri", "note"}
    assert kinds["sipri"] > 0 and n_notes == len(read(tmp_path / "out" / "note_candidates.tsv")) - 1
    assert (ROOT / "data" / "operators_final.tsv").read_text(encoding="utf-8").count("\n") == 655  # untouched
