import pytest

from famref.codes import code_for, format_codes


def test_soviet_code_by_year():
    assert code_for("Soviet Union / Russia", 1985) == "SUN"
    assert code_for("Soviet Union / Russia", 1991) == "SUN"
    assert code_for("Soviet Union / Russia", 1993) == "RUS"
    assert code_for("Soviet Union / Russia", None) == "SUN"
    assert code_for("United Kingdom") == "GBR"


def test_soviet_code_with_an_unusable_year_is_sun():
    """A year that is not a number ("?", "c. 1985") counts as unknown: SUN, never a TypeError."""
    assert code_for("Soviet Union / Russia", "?") == "SUN"
    assert code_for("Soviet Union / Russia", "c. 1995") == "SUN"
    assert code_for("Soviet Union / Russia", 1992.0) == "RUS"


def test_fixed_soviet_spellings():
    assert code_for("Soviet Union", 2000) == "SUN"
    assert code_for("Russia", 1980) == "RUS"


def test_sipri_aliases():
    assert code_for("Korea South") == code_for("South Korea") == "KOR"
    assert code_for("UAE") == code_for("United Arab Emirates") == "ARE"
    assert code_for("East Germany (GDR)") == "DDR"
    assert code_for("Czechoslovakia") == "CSK"
    assert code_for("Yugoslavia") == "YUG"
    assert code_for("Viet Nam") == "VNM"
    assert code_for("Taiwan") == "TWN"


def test_format_codes_sorted_unique():
    assert format_codes({"USA", "ESP", "SWE", "ESP"}) == "ESP, SWE, USA"
    assert format_codes([]) == ""


def test_unknown_country_raises():
    with pytest.raises(KeyError):
        code_for("Atlantis")


def test_every_loaded_country_has_a_code():
    from pathlib import Path

    from famref.load import load_master, load_moved

    inp = Path(__file__).resolve().parent.parent / "input"
    names = {r.country for r in load_master(inp / "master.xlsx") + load_moved(inp / "hidden.xlsx")}
    names.discard(None)
    # Placeholders that are not countries get no code.
    not_countries = {n for n in names if n == "Generic" or n.startswith(("Unmapped", "NATO", "Europe"))}
    for n in names - not_countries:
        code_for(n)
    for n in not_countries:
        with pytest.raises(KeyError):
            code_for(n)


def test_comment_matches_codes_for_the_yemens_and_non_iso_entities():
    """Fix wave, minor 9: North and South Yemen have codes; Biafra and the like do not."""
    import pytest

    from famref.codes import code_for

    assert code_for("North Yemen") == "YEM" and code_for("South Yemen") == "YMD"
    for name in ("Biafra", "Katanga", "South Vietnam", "Northern Cyprus", "Western Sahara"):
        with pytest.raises(KeyError):
            code_for(name)
