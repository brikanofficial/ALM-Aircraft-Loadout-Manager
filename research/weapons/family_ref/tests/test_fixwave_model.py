"""The corrected model of the final fix wave (current rules, its frozen data), on the real data."""
from pathlib import Path

import pytest

from famref.families import FIXWAVE
from famref.operators import GROUP_SUFFIX
from famref.pages import PENDING, build_all

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def built():
    return build_all(stage=FIXWAVE)


def page(books, tab, sheet):
    return books[tab].pages[sheet]


def block(rows, heading):
    i = next(i for i, p in enumerate(rows) if p.heading and p.designation == heading)
    out = []
    for p in rows[i + 1:]:
        if p.heading:
            break
        out.append(p)
    return out


def headings(rows):
    return [p.designation for p in rows if p.heading]


# --- fix 1 ----------------------------------------------------------------------------------
def test_group_sipri_strings_get_their_own_heading(built):
    _rows, books = built
    aim120 = page(books, "Air-to-air missiles", "AIM-120")
    assert not [p for p in block(aim120, "AIM-120C-5") if p.sources.startswith("SIPRI")]
    group = block(aim120, "AIM-120C" + GROUP_SUFFIX)
    assert len(group) >= 30 and all(p.sources.startswith("SIPRI") and p.from_row is None for p in group)
    agm88 = page(books, "Air-to-surface missiles", "AGM-88")
    for h in ("AGM-88B Block II", "AGM-88B Block IIIA"):
        assert not [p for p in block(agm88, h) if p.sources.startswith("SIPRI")]
    assert block(agm88, "AGM-88B" + GROUP_SUFFIX)
    agm158 = page(books, "Air-to-surface missiles", "AGM-158")
    assert {"AGM-158B" + GROUP_SUFFIX, "AGM-158C" + GROUP_SUFFIX} <= set(headings(agm158))
    assert not [p for p in block(agm158, "AGM-158B-2") if p.sources.startswith("SIPRI")]


def test_no_pending_designer_row_under_a_group_heading(built):
    _rows, books = built
    for book in books.values():
        for rows in book.pages.values():
            for i, p in enumerate(rows):
                if p.heading and p.designation.endswith(GROUP_SUFFIX):
                    assert not [q for q in block(rows[i:], p.designation) if q.sources == PENDING]


def test_gbu12_hidden_row_is_on_the_gbu12b_heading(built):
    _rows, books = built
    gbu12 = page(books, "Bombs", "GBU-12")
    assert any(p.sources.startswith("hidden sheet") for p in block(gbu12, "GBU-12/B"))
    assert "GBU-12" not in headings(gbu12)


# --- fix 2 ----------------------------------------------------------------------------------
def sipri_codes(rows):
    return {p.operator for p in rows if not p.heading and p.sources.startswith("SIPRI")}


def test_surface_launched_sipri_deliveries_are_gone(built):
    _rows, books = built
    derby = sipri_codes(page(books, "Air-to-air missiles", "Derby"))
    assert not derby & {"SGP", "VNM", "ARE", "KEN"}
    kh35 = sipri_codes(page(books, "Air-to-surface missiles", "Kh-35"))
    assert not kh35 & {"VNM", "DZA"}  # TKM stays: its 2013 line states no launcher
    penguin = page(books, "Air-to-surface missiles", "Penguin")
    assert "Penguin-1" not in headings(penguin)  # its one SIPRI line was for Turkish missile boats
    aspide = sipri_codes(page(books, "Air-to-air missiles", "Aspide"))
    assert not aspide & {"ARG", "PER", "VEN", "NGA", "ECU"}
    aim7 = page(books, "Air-to-air missiles", "AIM-7")
    assert "BEL" not in {p.operator for p in block(aim7, "AIM-7E")}  # Wielingen frigates only
    assert "JPN" in {p.operator for p in block(aim7, "AIM-7E")}  # "Incl RIM-7H": aircraft too


# --- fix 3 ----------------------------------------------------------------------------------
def test_glossary_operators_are_the_page_union(built):
    _rows, books = built
    for book in books.values():
        for g in book.glossary:
            codes = {p.operator for p in book.pages[g.sheet_name]
                     if not p.heading and p.operator and p.sources != PENDING}
            assert g.operators == ", ".join(sorted(codes)), g.family


# --- fix 4 ----------------------------------------------------------------------------------
def test_bogus_headings_fold_into_real_or_group_headings(built):
    _rows, books = built
    asm, aam, bombs, pods = (books[t].pages for t in (
        "Air-to-surface missiles", "Air-to-air missiles", "Bombs", "Pods and racks"))
    assert "R-27R/T" not in headings(aam["R-27"]) and block(aam["R-27"], "R-27R/T" + GROUP_SUFFIX)
    assert "Kh-25M" not in headings(asm["Kh-25"]) and block(asm["Kh-25"], "Kh-25M" + GROUP_SUFFIX)
    assert "KAB-500/1500" not in headings(bombs["KAB-500"]) and block(bombs["KAB-500"], "KAB-500/1500" + GROUP_SUFFIX)
    assert "GBU-39/B" not in headings(bombs["GBU-39"])
    assert "SWE" in {p.operator for p in block(bombs["GBU-39"], "GBU-39")}
    assert "Penguin-2" not in headings(asm["Penguin"])
    # Controller ruling 1: SIPRI's Penguin-2 Mod-7 lines are the Mk 2 Mod 7 (AGM-119B); only the
    # lines that name no Mod go to plain Penguin Mk 2.
    mk2 = {p.operator for p in block(asm["Penguin"], "Penguin Mk 2") if p.sources.startswith("SIPRI")}
    mod7 = {p.operator for p in block(asm["Penguin"], "Penguin Mk 2 Mod 7") if p.sources.startswith("SIPRI")}
    assert mk2 == {"BRA"}
    assert mod7 == {"AUS", "ESP", "GRC", "NZL", "TUR", "USA"}
    assert "Marte-ER" not in headings(asm["Marte"])
    assert "adf_lau-68" not in headings(pods["LAU-68"])
    assert "AUS" in {p.operator for p in block(pods["LAU-68"], "usn_lau-68")}
    assert "rnzaf_lau-5003" not in headings(pods["LAU-5003"])
    assert "NZL" in {p.operator for p in block(pods["LAU-5003"], "LAU-5003" + GROUP_SUFFIX)}


# --- fix 8 ----------------------------------------------------------------------------------
def test_check_hidden_rows_reports_a_counted_hidden_row_on_no_page():
    from famref.operators import Evidence
    from famref.pages import PageRow
    from famref.verify import check_hidden_rows

    class Book:
        pages = {"X": [PageRow(True, "X-1"), PageRow(False, "X-1", "FRA", "France", sources="hidden sheet, from Bombs row 3; s")]}

    ok = Evidence("X", "X-1", "FRA", "moved", "Medium", sources="hidden sheet, from Bombs row 3; s", stores="a")
    lost = Evidence("Y", "Y 1", "ITA", "moved", "Medium", sources="hidden sheet, from Bombs row 4; s", stores="b")
    tank = Evidence("T", "T", "ITA", "moved", "Medium", sources="hidden sheet, from Fuel tanks row 5; s", stores="c")
    assert check_hidden_rows([ok, lost, tank], {"Bombs": Book()}, {}) == [
        "hidden row b (ITA, from Bombs row 4) is on no page"]
    assert check_hidden_rows([ok, lost], {"Bombs": Book()}, {"b": "no master row"}) == []


def test_every_counted_hidden_row_lands_on_a_page(built):
    from famref import operators
    from famref.verify import check_hidden_rows, load_hidden_no_page

    _rows, books = built
    _r, counted, _n, _s = operators.collect(ROOT, stage=FIXWAVE)
    assert check_hidden_rows(counted, books, load_hidden_no_page(ROOT / "data" / "as_fixwave" / "hidden_no_page.tsv")) == []
    asm, torp, aam = (books[t].pages for t in ("Air-to-surface missiles", "Torpedoes", "Air-to-air missiles"))
    mu90 = {p.operator for p in block(torp["MU90"], "MU90") if p.sources.startswith("hidden sheet")}
    assert {"ITA", "FRA"} <= mu90
    assert any(p.sources.startswith("hidden sheet, from Air-to-surface missiles row 23")
               for p in block(asm["AGM-114"], "AGM-114K"))
    assert "CHN" in {p.operator for p in block(aam["Aspide"], "Aspide Mk. 1A")}


# --- controller ruling 2: Marte ER is not the Marte Mk 2/S ----------------------------------------
def test_marte_er_stays_on_its_own_heading(built):
    from famref.load import load_master

    _rows, books = built
    marte = books["Air-to-surface missiles"].pages["Marte"]
    assert "Marte-ER" not in headings(marte)
    er = block(marte, "MBDA Marte ER")
    qat = [p for p in er if p.operator == "QAT"]
    assert len(qat) == 1 and qat[0].ioc == 2023 and qat[0].sources.startswith("SIPRI Arms Transfers Database: Marte-ER")
    mk2s = block(marte, "Marte MK 2/S")
    assert not [p for p in mk2s if "Marte-ER" in p.sources]
    r203 = {r.row: r for r in load_master(ROOT / "input" / "master.xlsx") if r.tab == "Air-to-surface missiles"}
    assert r203[66].name == "Marte MK 2/S" and r203[67].name == "MBDA Marte ER"
    own = [p for p in er if p.from_row]
    assert [p.from_row for p in own] == [("Air-to-surface missiles", 67)]
    assert (own[0].ioc, own[0].foc) == (r203[67].ioc, r203[67].foc)  # its own row, nothing from Mk 2/S
    assert all(p.ioc != r203[66].ioc for p in er if not p.from_row)
