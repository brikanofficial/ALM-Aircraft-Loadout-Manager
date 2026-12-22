from pathlib import Path

import pytest

from famref.families import (
    book_of, bc_candidates, designer_of, family_of, load_designers,
    load_local, load_overrides, page_name_source,
)
from famref.load import load_master
from famref.model import MasterRow

ROOT = Path(__file__).resolve().parent.parent


def mk(name=None, store="x_store", tab="Bombs", country="United States", **kw):
    base = dict(tab=tab, row=2, guidance=None, country=country, name=name, native=None,
                nato=None, nickname=None, store=store, source=None, first_test=None,
                ioc=None, foc=None, date_sources=None, date_basis=None, notes=None,
                game_dates=None)
    base.update(kw)
    return MasterRow(**base)


@pytest.mark.parametrize("name,family", [
    ("AIM-9P-4", "AIM-9"),
    ("AIM-120C-5", "AIM-120"),
    ("MK 82 Snakeye", "MK 82"),
    ("MK 82 AIR", "MK 82"),
    ("FAB-500 M-62", "FAB-500"),
    ("AN/SSQ-53H", "SSQ-53"),
    ("GBU-12/B", "GBU-12"),
    ("GBU-12D", "GBU-12"),
    ("R-27ET", "R-27"),
    ("Kh-22PSI", "Kh-22"),
    ("AGM-88B Block IIIA", "AGM-88"),
    ("PL-12A", "PL-12"),
    ("R-77-1", "R-77"),
    ("AM-39 B2M1", "AM-39"),
    ("HQS-13G-1", "HQS-13"),
    ("SSQ-963A", "SSQ-963"),
    ("MER", "MER (United States)"),  # generic names are split by country
])
def test_family_examples(name, family):
    assert family_of(mk(name), {}, {}) == family


def test_family_local_map_and_overrides():
    assert family_of(mk("RB24J"), {"RB24J": "AIM-9J"}, {}) == "AIM-9"
    assert family_of(mk("KAN/SSQ-53D"), {"KAN/SSQ-53D": "AN/SSQ-53D"}, {}) == "SSQ-53"
    assert family_of(mk("KH-31A"), {}, {}) == "Kh-31"
    assert family_of(mk("Y-7C"), {}, {"Y-7C": "Yu-7"}) == "Yu-7"


def test_unnamed_row_page_name():
    row = mk(None, store="raaf_aas-38")
    assert page_name_source(row) == "raaf_aas-38"
    assert family_of(row, {}, {}) == "AAS-38"


def test_page_name_prefers_name_native_nato():
    assert page_name_source(mk(None, native="Nat", nato="AA-1")) == "Nat"
    assert page_name_source(mk(None, nato="AA-1")) == "AA-1"
    assert page_name_source(mk("N", native="Nat")) == "N"


def test_fuel_tanks_excluded_but_d704():
    tank = mk("1400 l. Droptank", tab="Fuel tanks")
    d704 = mk("D-704 Refueling Pod", tab="Fuel tanks")
    assert book_of(tank) is None
    assert book_of(d704) == "Pods and racks"
    assert book_of(mk("MK 82", tab="Bombs")) == "Bombs"
    assert book_of(mk(None, tab="Bombs", guidance="1 = Foo", store=None, country=None,
                      heading=True)) is None
    assert family_of(tank, {}, {})  # fuel tanks still get a family


def test_designer_ambiguous_raises():
    rows = [mk("MER", country="United States"), mk("MER", country="China")]
    with pytest.raises(ValueError, match="MER"):
        designer_of("MER", rows, {})
    assert designer_of("MER", rows, {"MER": "United States"}) == "United States"
    mixed = [mk("RB24J", country="Sweden"), mk("AIM-9J", country="United States")]
    assert designer_of("AIM-9", mixed, {}, local={"RB24J"}) == "United States"


def test_designer_clear_and_non_countries():
    assert designer_of("X", [mk("X"), mk("X")], {}) == "United States"
    rows = [mk("X", country="Generic"), mk("X", country="Sweden")]
    assert designer_of("X", rows, {}) == "Sweden"
    assert designer_of("X", [mk("X", country="Generic")], {}) == "Generic"
    with pytest.raises(ValueError):
        designer_of("X", [mk("X", country="Unmapped (prefix idaf)")], {})
    both = [mk("X", country="Russia"), mk("X", country="Soviet Union / Russia")]
    assert designer_of("X", both, {}) == "Soviet Union / Russia"


def test_bc_candidates_flags_odd_country_and_local_names():
    rows = [mk("AIM-9L", country="United States"), mk("AIM-9M", country="United States"),
            mk("AIM-9L/I", country="Germany"), mk("RB24", country="Sweden"),
            mk("PL-2A", country="China")]
    got = {r[2]: r for r in bc_candidates(rows, designers={"AIM-9": "United States"})}
    assert set(got) == {"AIM-9L/I", "RB24", "PL-2A"}
    assert got["AIM-9L/I"][3:] == ("Germany", "AIM-9", "United States")


@pytest.fixture(scope="module")
def real():
    rows = [r for r in load_master(ROOT / "input" / "master.xlsx") if not r.heading]
    local = load_local(ROOT / "data" / "local_designations.tsv")
    over = load_overrides(ROOT / "data" / "family_overrides.tsv")
    designers = load_designers(ROOT / "data" / "designers.tsv")
    return rows, local, over, designers


def test_real_data_all_designers_resolve(real):
    rows, local, over, designers = real
    groups = {}
    for r in rows:
        groups.setdefault(family_of(r, local, over), []).append(r)
    resolved = {}
    for fam, g in groups.items():
        if any(book_of(r) for r in g):
            resolved[fam] = designer_of(fam, g, designers, set(local))
    assert resolved["AIM-9"] == "United States"
    assert resolved["MER (China)"] == "China"
    assert resolved["Suicide bomb"] == "Generic"
    assert resolved["Radio guidance pod"] == "Unknown"
    assert all(resolved.values())


def test_real_data_families_per_book_max_199(real):
    rows, local, over, _ = real
    books = {}
    for r in rows:
        if book_of(r):
            books.setdefault(book_of(r), set()).add(family_of(r, local, over))
    assert books
    assert all(len(f) <= 199 for f in books.values())


def test_bc_moves_file():
    lines = [ln for ln in (ROOT / "data" / "bc_moves.tsv").read_text(encoding="utf-8").splitlines()[1:] if ln]
    cols = [ln.split("\t") for ln in lines]
    assert len(cols) == 31
    assert not any(c[0] == "Air-to-air missiles" and c[1] == "5" for c in cols)
    assert not any(c[0] == "Pods and racks" and c[1] == "69" for c in cols)
    rb24j = [c for c in cols if c[2].startswith("swe_rb24j")]
    assert len(rb24j) == 1 and rb24j[0][5].startswith("AIM-9P-3")


def test_designation_designers_file():
    lines = (ROOT / "data" / "designation_designers.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0] == "designation\tcountry"
    assert dict(ln.split("\t") for ln in lines[1:])["AIM-9JULI"] == "Germany"


def test_generic_name_without_real_country():
    gen = mk("Chaff", country="Generic", tab="Countermeasures")
    unk = mk("Chaff", country=None, tab="Countermeasures")
    assert family_of(gen, {}, {}) == "Chaff (Generic)"
    assert family_of(unk, {}, {}) == "Chaff (Unknown)"


def test_generic_names_split_by_country():
    cn = mk("MER", country="China", tab="Pods and racks")
    us = mk("MER", country="United States", tab="Pods and racks")
    assert family_of(cn, {}, {}) == "MER (China)"
    assert family_of(us, {}, {}) == "MER (United States)"
    assert designer_of("MER (China)", [cn], {}) == "China"
    assert family_of(mk("usn_ter", None, country="United States"), {}, {"usn_ter": "TER"}) == "TER (United States)"


def test_flag_reasons_name_local_designations_and_prefix_hints():
    from famref.families import bc_flagged

    rows = [mk("KAN/SSQ-53D", country="Japan", tab="Sonobuoys"), mk("AN/SSQ-53D", country="United States", tab="Sonobuoys"),
            mk("Kh-29T", country="China", tab="Air-to-surface missiles"),
            mk("Kh-29L", country="Soviet Union / Russia", tab="Air-to-surface missiles"),
            mk("AIM-9JULI", country="Spain", tab="Air-to-air missiles"),
            mk("LAU-68", country="Canada", tab="Pods and racks"), mk("LAU-68", country="Canada", tab="Pods and racks"),
            mk("MK 82", country="Spain", tab="Other")]
    why = {r[2]: r[6] for r in bc_flagged(rows, designers={"SSQ-53": "United States", "Kh-29": "Soviet Union / Russia",
                                                          "AIM-9": "United States", "LAU-68": "Canada"})}
    assert why["KAN/SSQ-53D"].startswith("known local designation (KAN/ licensed buoy)")
    assert "designation looks United States, row is Japan" in why["KAN/SSQ-53D"]
    assert "designation looks Soviet Union / Russia, row is China" in why["Kh-29T"]
    assert why["AIM-9JULI"].startswith("known local designation (AIM-9JULI)")
    assert "LAU-68" not in why  # Pods and racks: a US prefix on a pod says nothing about its maker
    assert "MK 82" not in why and "AN/SSQ-53D" not in why and "Kh-29L" not in why  # Other: never flagged


def test_store_id_fallback_keeps_the_series_casing():
    assert family_of(mk(None, store="wp_kh-29"), {}, {}) == "Kh-29"
    assert family_of(mk(None, store="usn_lau-68"), {}, {}) == "LAU-68"
    assert family_of(mk(None, store="fr_tv-ct_cldp"), {}, {}) == "fr_tv-ct_cldp"  # no series: the id as is


def test_scan_resolves_designers_from_the_paged_rows_like_the_flags():
    """A family's designer comes from the rows that get a page (fuel tanks aside), in the scan
    tables as in the B/C flags."""
    from famref.families import family_table

    rows = [mk("X-1", country="United States", tab="Bombs"), mk("X-1", country="United Kingdom", tab="Fuel tanks")]
    fam_rows, unresolved = family_table(rows, {}, {}, {})
    assert unresolved == []
    assert [(f[0], f[2]) for f in fam_rows] == [("X-1", "United States")]
