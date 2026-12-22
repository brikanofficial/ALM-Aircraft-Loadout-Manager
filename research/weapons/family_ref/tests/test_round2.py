"""Round 2: phase-A decisions, round-2 results and corrections, as edits from the live state
after the fix wave."""
import copy
import dataclasses
import json
from pathlib import Path

import pytest

from famref.families import FIXWAVE
from famref.pages import PENDING, PageRow, page_cells

ROOT = Path(__file__).resolve().parent.parent
AAM, ASM, BOMBS, PODS = "Air-to-air missiles", "Air-to-surface missiles", "Bombs", "Pods and racks"
HELD_R37M = ROOT / "research" / "round2" / "held_r37m.tsv"
RESULT_COLUMNS = ["kind", "family", "designation", "stores", "operator_code", "operator_country",
                  "local_designation", "ioc", "foc", "first_test", "confidence", "date_basis", "sources"]
CORRECTION_COLUMNS = ["action", "workbook", "sheet", "heading", "operator_code", "field", "value", "source", "note"]


@pytest.fixture(scope="module")
def r2(after_fixwave):
    """Phase A only: the decisions in the data, no results, no corrections, no drops."""
    from famref.round2 import build_round2

    return build_round2(fw=after_fixwave, corrections_path=None, drops_path=None)


@pytest.fixture(scope="module")
def r2_out(r2):
    from famref.round2 import round2_outputs

    return round2_outputs(r2)


def block(rows, heading):
    i = next(i for i, p in enumerate(rows) if p.heading and p.designation == heading)
    out = []
    for p in rows[i + 1:]:
        if p.heading:
            break
        out.append(p)
    return out


def master_row(rows, store):
    return next(r for r in rows if r.store == store)


def edits_of(out, name):
    return [e for u in out.files.get(name, []) for e in u]


def written(edits, sheet, ref):
    """The value a list of edits writes to one cell (KeyError if none)."""
    import re

    from openpyxl.utils import column_index_from_string as ci

    col, row = re.fullmatch(r"([A-Z]+)(\d+)", ref).groups()
    for e in edits:
        if e["kind"] != "writeCells" or e["sheet"] != sheet:
            continue
        c0, r0 = re.fullmatch(r"([A-Z]+)(\d+)", e["topLeft"]).groups()
        for dy, vals in enumerate(e["rows"]):
            for dx, v in enumerate(vals):
                if (ci(c0) + dx, int(r0) + dy) == (ci(col), int(row)):
                    return v
    raise KeyError(ref)


def write_tsv(path, columns, lines):
    path.write_text("\t".join(columns) + "\n" + "".join(
        "\t".join(str(line.get(c, "")) for c in columns) + "\n" for line in lines), encoding="utf-8")
    return path


# --- the base: nothing changes on the fix wave's own data -------------------------------------
def test_on_the_fix_wave_data_the_model_is_the_live_state(after_fixwave):
    from famref.round2 import build_round2, round2_outputs

    model = build_round2(fw=after_fixwave, stage=FIXWAVE, corrections_path=None)
    out = round2_outputs(model)
    assert out.problems == [] and out.files == {}
    assert model.master == after_fixwave.live


# --- decision a: AS.11 and AS.12 go to France --------------------------------------------------
@pytest.mark.parametrize("sheet,copy_store,store,dates", [
    ("AS.11", "fr_as11", "gre_as11", (1956, 1956, 1958)), ("AS.12", "fr_as12", "gre_as12", (1957, 1960, 1962))])
def test_as11_as12_france_is_the_designer_row(r2, after_fixwave, sheet, copy_store, store, dates):
    rows = [p for p in r2.books[ASM].pages[sheet] if not p.heading]
    assert [(p.operator, p.designer) for p in rows] == [("FRA", True), ("GRC", False)]
    fr, gr = rows
    assert fr.stores == copy_store and (fr.first_test, fr.ioc, fr.foc) == dates
    old_gr = next(p for p in after_fixwave.books[ASM].pages[sheet] if p.from_row)
    assert gr == dataclasses.replace(old_gr, designer=False)  # Greece keeps its own dates and sources
    new, old = master_row(r2.master, store), master_row(after_fixwave.live, store)
    assert new.country == "France" and (new.first_test, new.ioc, new.foc) == dates
    assert fr.sources.startswith("hidden sheet, from ")
    assert new.date_sources == fr.sources.split("; ", 1)[1]  # the French row's sources, not the provenance
    assert new.date_basis == fr.date_basis
    assert new.notes == old.notes + (" Moved to France 2026-12-14 (designer: Nord Aviation); "
                                     "Greece's dates are on its operator row.")
    assert new.operators == old.operators == "FRA, GRC" and new.row == old.row
    assert {g.family: g.designer for g in r2.books[ASM].glossary}[sheet] == "France"


# --- decision b: CLDP goes to France ----------------------------------------------------------
def test_cldp_france_from_the_hidden_row_italy_keeps_its_sourced_row(r2, after_fixwave):
    fr, it = block(r2.books[PODS].pages["CLDP"], "CLDP")
    assert (fr.operator, fr.designer, fr.stores, fr.first_test, fr.ioc, fr.foc) == (
        "FRA", True, "fr_tv-ct_cldp", 1988, 1993, 1995)
    old_it = next(p for p in after_fixwave.books[PODS].pages["CLDP"] if p.from_row)
    assert it == dataclasses.replace(old_it, designer=False) and it.sources.startswith("http")  # sourced: it stays
    m = master_row(r2.master, "am_cldp")
    assert (m.country, m.first_test, m.ioc, m.foc, m.operators) == ("France", 1988, 1993, 1995, "FRA, ITA")
    assert m.notes.endswith("Moved to France 2026-12-14 (designer: Thomson-CSF); Italy's dates are on its operator row.")
    g = next(g for g in r2.books[PODS].glossary if g.family == "CLDP")
    assert (g.designer, g.operators) == ("France", "FRA, ITA")
    assert "fr_tv-ct_cldp" not in (ROOT / "data" / "hidden_no_page.tsv").read_text(encoding="utf-8")


# --- decision c: AIM-9L/I's designer is Germany ------------------------------------------------
def test_aim9li_designer_row_is_germany(r2, after_fixwave):
    old = block(after_fixwave.books[AAM].pages["AIM-9"], "AIM-9L/I")
    assert old[0].sources == PENDING and old[0].operator == "USA"
    new = block(r2.books[AAM].pages["AIM-9"], "AIM-9L/I")
    assert new[0].designer and new[0].from_row and new[0].operator_country == "Germany"
    assert not any(p.sources == PENDING for p in new)
    assert new[0] == dataclasses.replace(next(p for p in old if p.from_row), designer=True)
    assert new[1:] == [p for p in old if not p.from_row and p.sources != PENDING]  # the SIPRI rows stay


# --- the phase-A edits -----------------------------------------------------------------------
def test_phase_a_edits_resort_the_blocks_and_write_the_glossary_designers(r2, r2_out, after_fixwave):
    from famref.replay import apply_master_edits
    from famref.research import workbook_numbers

    master = edits_of(r2_out, "master.json")
    sorts = [(e["sheet"], e["rows"], e["byColumn"]) for e in master if e["kind"] == "sortRows"]
    assert sorts == [(ASM, "18:24", "C"), (ASM, "18:24", "B"), (PODS, "3:108", "C"), (PODS, "3:108", "B")]
    assert [e["kind"] for e in r2_out.files["master.json"][-1]] == ["sortRows"] * 4
    after = apply_master_edits(after_fixwave.live, master)
    assert master_row(after, "am_cldp").row == 25 and master_row(after, "fr_type155_sneb").row == 26
    assert master_row(after, "gre_as11").row == 18
    nums = workbook_numbers(r2.books)
    for tab, fam, designer in ((ASM, "AS.11", "France"), (ASM, "AS.12", "France"), (PODS, "CLDP", "France")):
        i = next(i for i, g in enumerate(r2.books[tab].glossary) if g.family == fam)
        assert written(edits_of(r2_out, f"{nums[tab]}.json"), "Glossary", f"B{i + 2}") == designer
    i = next(i for i, g in enumerate(r2.books[PODS].glossary) if g.family == "CLDP")
    assert written(edits_of(r2_out, f"{nums[PODS]}.json"), "Glossary", f"E{i + 2}") == "FRA, ITA"
    gm = edits_of(r2_out, "glossary_master.json")
    assert sorted(v for e in gm if e["topLeft"][0] == "C" for (v,) in e["rows"]) == ["France"] * 3
    assert [v for e in gm if e["topLeft"][0] == "D" for (v,) in e["rows"]] == ["FRA, ITA"]
    assert set(r2_out.files) == {"master.json", "glossary_master.json", "01.json", "02.json", "08.json"}
    assert r2_out.problems == []


def test_outputs_fit_the_limits(r2_out):
    from famref.edits import MAX_CELLS, MAX_EDITS, cells, weight

    for name, updates in r2_out.files.items():
        for u in updates:
            assert u and sum(map(weight, u)) <= MAX_EDITS and sum(map(cells, u)) <= MAX_CELLS, name


# --- decision d: the held R-37 findings belong to R-37M ----------------------------------------
def test_held_r37_lines_go_under_r37m_only_when_passed(r2, after_fixwave):
    from famref.research import load_results
    from famref.round2 import build_round2, round2_outputs

    lines = load_results([HELD_R37M])
    assert [(x["kind"], x["designation"], x["stores"], x["operator_code"]) for x in lines] == [
        ("operators", "R-37M", "su_aa-13, su_aa-13_folding_fin", "RUS"),
        ("operators", "R-37M", "su_aa-13, su_aa-13_folding_fin", "DZA")]
    assert [p.operator for p in block(r2.books[AAM].pages["R-37"], "R-37M")] == ["RUS"]  # not by default
    model = build_round2(fw=after_fixwave, results=[HELD_R37M], corrections_path=None, drops_path=None)
    assert [p.operator for p in block(model.books[AAM].pages["R-37"], "R-37M")] == ["RUS", "DZA"]
    assert block(model.books[AAM].pages["R-37"], "R-37") == block(after_fixwave.books[AAM].pages["R-37"], "R-37")
    assert master_row(model.master, "su_aa-13, su_aa-13_folding_fin").operators == "DZA, RUS"
    assert round2_outputs(model).problems == []


# --- round-2 designer results ------------------------------------------------------------------
DESIGNER_LINES = [
    dict(kind="designer_dates", family="AIM-7", designation="AIM-7C", stores="", operator_code="USA",
         operator_country="United States", ioc="1958", foc="1960", confidence="Medium",
         date_basis="first delivery to the US Navy 1958; designer used: yes", sources="https://example.org/aim7c"),
    dict(kind="designer_dates", family="PL-15", designation="PL-15E", stores="", operator_code="CHN",
         operator_country="China", ioc="2022", foc="2024", confidence="Low",
         date_basis="export version: first delivery 2022 (Pakistan); designer used: no", sources="https://example.org/pl15e"),
    dict(kind="designer_dates", family="AIM-9", designation="AIM-9L/I", stores="ger_aim-9l-i", operator_code="DEU",
         operator_country="Germany", ioc="1987", foc="1989", confidence="Medium",
         date_basis="BGT deliveries to the Luftwaffe from 1987; designer used: yes", sources="https://example.org/9li"),
    dict(kind="designer_dates", family="Kh-29", designation="Kh-29TE", stores="plaaf_kh-29te", operator_code="RUS",
         operator_country="Russia", ioc="1998", foc="2000", confidence="Medium",
         date_basis="re-check: first export delivery 1998; designer used: no", sources="https://example.org/kh29te"),
    dict(kind="designer_dates", family="Litening", designation="AN/AAQ-28 Litening", operator_code="ISR",
         stores="spa_litening | mr_gripen_litening | usaf_aaq-28_litening, usn_aaq-28_litening",
         operator_country="Israel", ioc="1994", foc="1996", confidence="Low",
         date_basis="IAF use from early 1994 (Rafael); designer used: yes", sources="https://example.org/litening"),
    dict(kind="check", family="Meteor", designation="Meteor", stores="spa_meteor", operator_code="ESP",
         operator_country="Spain", ioc="2016", confidence="Medium", date_basis="Spain took Meteor 2016",
         sources="https://example.org/meteor"),
    dict(kind="designer_dates", family="AIM-7", designation="AIM-7Z", stores="", operator_code="USA",
         operator_country="United States", ioc="1990", foc="1992", confidence="Low",
         date_basis="designer used: yes", sources="https://example.org/x"),
]


@pytest.fixture(scope="module")
def with_results(after_fixwave, tmp_path_factory):
    from famref.round2 import build_round2

    path = write_tsv(tmp_path_factory.mktemp("r2") / "r.tsv", RESULT_COLUMNS, DESIGNER_LINES)
    return build_round2(fw=after_fixwave, results=[path], corrections_path=None, drops_path=None)


def test_designer_used_decides_the_code_and_a_heading_finds_a_storeless_row(with_results):
    aim7c = block(with_results.books[AAM].pages["AIM-7"], "AIM-7C")[0]
    assert (aim7c.operator, aim7c.operator_country, aim7c.ioc, aim7c.foc, aim7c.designer) == (
        "USA", "United States", 1958, 1960, True)
    pl15e = block(with_results.books[AAM].pages["PL-15"], "PL-15E")[0]
    assert (pl15e.operator, pl15e.operator_country, pl15e.ioc, pl15e.sources) == ("", "China", 2022, "https://example.org/pl15e")
    kinds = {(r["designation"], r["kind"]) for r in with_results.accepted}
    assert ("PL-15E", "designer_export") in kinds and ("AIM-7C", "designer_dates") in kinds


def test_a_designer_row_that_is_a_master_row_takes_the_dates_on_both(with_results, after_fixwave):
    from famref.verify import check_books

    row = block(with_results.books[AAM].pages["AIM-9"], "AIM-9L/I")[0]
    assert (row.operator, row.operator_country, row.ioc, row.foc, row.from_row) == (
        "DEU", "Germany", 1987, 1989, (AAM, 12))
    m = master_row(with_results.master, "ger_aim-9l-i")
    old = master_row(after_fixwave.live, "ger_aim-9l-i")
    assert (m.ioc, m.foc, m.date_sources, m.notes) == (1987, 1989, "https://example.org/9li", old.notes)
    assert "DEU" in m.operators.split(", ")
    assert check_books(with_results.check_rows, with_results.books) == []


def test_a_storeless_line_for_a_master_backed_designer_row_writes_its_master_row_and_g(r2):
    from famref.round2 import apply_results

    model = copy.deepcopy(r2)
    line = dict(DESIGNER_LINES[2], stores="")
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        apply_results(model, [write_tsv(Path(d) / "r.tsv", RESULT_COLUMNS, [line])])
    assert [r["stores"] for r in model.accepted] == ["ger_aim-9l-i"]  # the row it wrote, for G
    assert master_row(model.master, "ger_aim-9l-i").ioc == 1987


def test_a_filled_designer_row_is_updated_by_a_recheck(with_results, after_fixwave):
    row = block(with_results.books[ASM].pages["Kh-29"], "Kh-29TE")[0]
    assert (row.operator, row.operator_country, row.ioc, row.foc, row.sources) == (
        "", "Russia", 1998, 2000, "https://example.org/kh29te")
    m = master_row(with_results.master, "plaaf_kh-29te")
    assert (m.ioc, m.foc, m.date_sources) == (1998, 2000, "https://example.org/kh29te")
    old = master_row(after_fixwave.live, "plaaf_kh-29te").notes
    assert old.endswith(" Designer dates: bigenc.ru.")  # the sentence follows the new sources (phase B)
    assert m.notes == old[:-len("bigenc.ru.")] + "example.org."
    assert m.operators == master_row(after_fixwave.live, "plaaf_kh-29te").operators


def test_pending_moved_rows_still_fill_as_before(with_results, after_fixwave):
    row = block(with_results.books[PODS].pages["Litening"], "Litening")[0]
    assert (row.operator, row.ioc, row.sources) == ("ISR", 1994, "https://example.org/litening")
    for store in ("spa_litening", "mr_gripen_litening", "usaf_aaq-28_litening, usn_aaq-28_litening"):
        m, old = master_row(with_results.master, store), master_row(after_fixwave.live, store)
        assert old.notes.endswith(" Designer dates: research pending.")
        assert m.notes == old.notes[:-len(" Designer dates: research pending.")] + " Designer dates: example.org."
        assert m.ioc == 1994 and "ISR" in m.operators.split(", ")


def test_check_lines_and_unknown_headings_are_rejected(with_results):
    why = {r["designation"]: reason for _f, r, reason in with_results.rejected}
    assert "corrections" in why["Meteor"]
    assert "AIM-7Z" in why and "heading" in why["AIM-7Z"]
    from famref.round2 import round2_outputs

    assert round2_outputs(with_results).problems == []


# --- corrections ------------------------------------------------------------------------------
def corr(action, workbook, sheet, heading, code, field="", value="", source="https://example.org/c", note=""):
    return dict(action=action, workbook=workbook, sheet=sheet, heading=heading, operator_code=code, field=field,
                value=value, source=source, note=note)


@pytest.fixture()
def fresh(r2):
    return copy.deepcopy(r2)


def apply(model, *lines):
    from famref.round2 import apply_corrections

    return apply_corrections(model, [dict(line, line=n) for n, line in enumerate(lines, 2)])


def test_set_on_a_master_backed_row_changes_the_master_cell_too(fresh):
    out = apply(fresh, corr("set", "02", "AS.11", "AS.11", "FRA", "ioc", "1957"),
                corr("set", "01", "R-37", "R-37M", "RUS", "foc", "2019"),
                corr("set", "02", "Kh-29", "Kh-29TE", "RUS", "first_test", "1995"))
    assert [o for o, _ in out] == ["applied"] * 3
    assert block(fresh.books[ASM].pages["AS.11"], "AS.11")[0].ioc == 1957
    assert master_row(fresh.master, "gre_as11").ioc == 1957  # France's designer row backs the moved master row
    assert block(fresh.books[AAM].pages["R-37"], "R-37M")[0].foc == 2019
    assert master_row(fresh.master, "su_aa-13, su_aa-13_folding_fin").foc == 2019
    assert master_row(fresh.master, "plaaf_kh-29te").first_test == 1995  # a filled export row (no code): by its country


def test_set_on_an_operator_row_changes_only_the_page(fresh, r2):
    from famref.verify import check_books

    out = apply(fresh, corr("set", "02", "AS.11", "AS.11", "GRC", "ioc", "1970"),
                corr("set", "Air-to-surface missiles", "AS.11", "AS.11", "GRC", "confidence", "high"),
                corr("set", "02", "AS.11", "AS.11", "GRC", "local_designation", "SS.11"))
    assert [o for o, _ in out] == ["applied"] * 3
    gr = block(fresh.books[ASM].pages["AS.11"], "AS.11")[1]
    assert (gr.ioc, gr.confidence, gr.local_designation) == (1970, "High", "SS.11")
    assert fresh.master == r2.master  # Greece's row is no longer the master row's values
    assert check_books(fresh.check_rows, fresh.books) == []


def test_bad_corrections_are_rejected_and_change_nothing(fresh, r2):
    out = apply(fresh, corr("set", "02", "AS.11", "AS.11", "GRC", "operator", "ITA"),
                corr("set", "02", "AS.11", "AS.11", "GRC", "ioc", "1970", source=""),
                corr("set", "02", "AS.11", "AS.12", "GRC", "ioc", "1970"),
                corr("set", "02", "AS.11", "AS.11", "ITA", "ioc", "1970"),
                corr("set", "02", "AS.11", "AS.11", "GRC", "confidence", "sure"),
                corr("rename", "02", "AS.11", "AS.11", "GRC"),
                corr("merge", "02", "AS.11", "AS.11", "GRC", value="keep=1969"))
    assert [o for o, _ in out] == ["rejected"] * 7
    assert fresh.books == r2.books and fresh.master == r2.master


def test_move_row_to_a_new_heading_and_merge(fresh, after_fixwave):
    from famref.round2 import round2_outputs

    out = apply(fresh, corr("move_row", "03", "GBU-49", "GBU-49", "SWE", value="GBU-49 (Swedish)"),
                corr("merge", "03", "GBU-49", "GBU-49", "FRA", value="keep=2005"))
    assert [o for o, _ in out] == ["applied"] * 2
    rows = fresh.books[BOMBS].pages["GBU-49"]
    assert [p.designation for p in rows if p.heading] == ["GBU-49", "GBU-49 (Swedish)"]
    assert [(p.operator, p.ioc) for p in block(rows, "GBU-49")] == [("USA", 2018), ("FRA", 2005)]
    pend, swe = block(rows, "GBU-49 (Swedish)")  # decision 18: the new heading gets its designer's pending row
    assert (pend.operator, pend.sources, pend.designer) == ("USA", PENDING, True)
    assert swe.operator == "SWE" and swe.designation == "GBU-49 (Swedish)" and swe.from_row == (BOMBS, 69)
    wave = round2_outputs(fresh)
    assert wave.problems == []
    bombs = edits_of(wave, "03.json")
    assert {"kind": "copyCells", "sheet": "GBU-49", "range": "A2:K2", "toSheet": "GBU-49", "toTopLeft": "A5"} in bombs


def test_move_row_to_an_existing_heading_goes_in_code_order(fresh):
    out = apply(fresh, corr("move_row", "01", "R-27", "R-27R/T (variant not stated)", "BGR", value="R-27R"))
    assert out[0][0] == "applied"
    rows = block(fresh.books[AAM].pages["R-27"], "R-27R")
    others = [p.operator for p in rows if not p.designer and p.sources != PENDING]
    assert "BGR" in others and others == sorted(others)
    assert not any(p.operator == "BGR" for p in block(fresh.books[AAM].pages["R-27"], "R-27R/T (variant not stated)"))


def test_merge_never_deletes_a_master_row(fresh):
    rows = fresh.books[AAM].pages["R-37"]
    i = next(i for i, p in enumerate(rows) if p.designation == "R-37M" and not p.heading)
    rows.insert(i + 1, PageRow(False, "R-37M", "RUS", "Russia", ioc=2015, sources="https://example.org/dup"))
    out = apply(fresh, corr("merge", "01", "R-37", "R-37M", "RUS", value="keep=2015"))
    assert out[0][0] == "rejected" and "master row" in out[0][1]


def test_corrections_file_goes_through_the_build(after_fixwave, tmp_path):
    from famref.round2 import build_round2, round2_outputs

    path = write_tsv(tmp_path / "corrections.tsv", CORRECTION_COLUMNS, [
        corr("merge", "03", "GBU-49", "GBU-49", "FRA", value="keep=2005", note="Brikan")])
    model = build_round2(fw=after_fixwave, corrections_path=path, drops_path=None)
    assert [o for o, _ in model.corrections] == ["applied"]
    out = round2_outputs(model)
    assert out.problems == [] and "03.json" in out.files


# --- CLI ---------------------------------------------------------------------------------------
def test_cli_build_writes_the_files_and_summary(tmp_path):
    from famref.round2 import main

    empty = write_tsv(tmp_path / "none.tsv", CORRECTION_COLUMNS, [])
    out_dir = tmp_path / "out"
    assert main(["build", "--corrections", str(empty)], out=out_dir) == 0
    tmp_path = out_dir
    names = sorted(p.name for p in tmp_path.iterdir())
    assert names == ["01.json", "02.json", "08.json", "SUMMARY.md", "glossary_master.json", "master.json"]
    md = (tmp_path / "SUMMARY.md").read_text(encoding="utf-8")
    for text in ("gre_as11", "am_cldp", "AIM-9L/I", "Nord Aviation", "Thomson-CSF", "| `master.json` |"):
        assert text in md
    master = json.loads((tmp_path / "master.json").read_text(encoding="utf-8"))
    assert all(e["kind"] == "sortRows" for e in master[-1])
