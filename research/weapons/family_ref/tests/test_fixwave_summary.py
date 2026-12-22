"""SUMMARY.md: every change of the fix wave is attributed to one fix."""
from pathlib import Path

import pytest

from famref.families import FIXWAVE
from famref.fixwave import corrected_model, wave_outputs
from famref.fixwave_summary import master_changes, page_changes, summary_markdown
from famref.replay import replay

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def ctx():
    rep = replay()
    model = corrected_model(rep=rep, stage=FIXWAVE)
    return rep, model


def fixes_of(changes, **match):
    return {c.fix for c in changes if all(getattr(c, k) == v for k, v in match.items())}


def test_every_page_change_has_a_fix(ctx):
    rep, model = ctx
    ch = page_changes(rep, model)
    assert ch and all(c.fix in range(1, 9) for c in ch)
    assert fixes_of(ch, sheet="AIM-120") == {1, 2}  # group move; AIM-120A/D NASAMS lines
    assert fixes_of(ch, sheet="AIM-120", designation="AIM-120C-5", operator="ARE") == {1}
    assert fixes_of(ch, sheet="AIM-120", designation="AIM-120C-5", operator="LTU") == {2}  # NASAMS only
    assert fixes_of(ch, sheet="Aspide", sign="-", operator="ARG") == {2}
    assert fixes_of(ch, sheet="GBU-49") == {5}
    assert fixes_of(ch, sheet="Kh-29") == {5}
    assert fixes_of(ch, sheet="AGM-65") == {6}
    assert fixes_of(ch, sheet="MU90", operator="ITA") == {8}
    assert fixes_of(ch, sheet="R-27") == {4}
    assert fixes_of(ch, sheet="Penguin", designation="Penguin-2") == {2, 4}  # SWE: missile boats only
    assert fixes_of(ch, sheet="Penguin", designation="Penguin-2", operator="SWE") == {2}
    assert fixes_of(ch, sheet="Penguin", designation="Penguin-1") == {2}
    assert fixes_of(ch, sheet="Penguin", designation="Penguin Mk 2 Mod 7", operator="") == {5}
    assert fixes_of(ch, sheet="Penguin", designation="Penguin Mk 2 Mod 7", operator="USA") == {4}  # Mod-7 lines
    assert fixes_of(ch, sheet="LAU-68") == {4}


def test_every_master_change_has_a_fix(ctx):
    rep, model = ctx
    ch = master_changes(rep, model, ROOT)
    assert ch and all(c.fix in range(1, 9) for c in ch)
    assert fixes_of(ch, store="usn_aim-120c5") == {1}
    assert fixes_of(ch, store="usn_aim-7p") == {2}
    assert fixes_of(ch, store="swe_rb24") == {7}
    assert fixes_of(ch, store="knm_penguin_mk2") == {4}
    assert fixes_of(ch, store="am_aspide_1_air") == {8}
    assert fixes_of(ch, store="usn_gbu-39") == {4}
    assert fixes_of(ch, store="spa_agm-119b", field="ioc") == {5}
    assert fixes_of(ch, store="spa_agm-119b", field="G +") == {4}  # SIPRI Mod-7 deliveries (ruling 1)
    assert fixes_of(ch, store="mr_viggen_rb75t") == {6}


def test_summary_names_every_fix_and_the_counts(ctx):
    rep, model = ctx
    wave = wave_outputs(rep, model, stage=FIXWAVE)
    md = summary_markdown(rep, model, wave, ROOT)
    for n in range(1, 10):
        assert f"## Fix {n}" in md
    assert "Designer rows with an earlier operator row" in md and "GBU-49" in md
    for name in wave.files:
        assert f"`{name}`" in md


def test_summary_lists_fix2_family_counts_and_the_owner_items(ctx):
    rep, model = ctx
    md = summary_markdown(rep, model, wave_outputs(rep, model, stage=FIXWAVE), ROOT)
    for family, lines in (("Aspide", 25), ("Kh-35", 9), ("Derby", 5), ("Penguin", 3), ("AIM-7", 43),
                          ("AIM-120", 15)):
        assert f"| {family} | {lines} |" in md
    assert "AIM-9L/I" in md and "fr_tv-ct_cldp" in md
