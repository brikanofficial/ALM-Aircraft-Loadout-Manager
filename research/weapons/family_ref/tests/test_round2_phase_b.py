"""Round 2, phase B machinery: drops and compares, 'designer used: no', designer-row moves with
a master Name, the Designer dates sentence, pending moved rows swept, decision tags."""
import copy
from pathlib import Path

import pytest

from famref.pages import PENDING, PageRow

ROOT = Path(__file__).resolve().parent.parent
AAM, ASM, BOMBS, PODS = "Air-to-air missiles", "Air-to-surface missiles", "Bombs", "Pods and racks"
RESULT_COLUMNS = ["kind", "family", "designation", "stores", "operator_code", "operator_country",
                  "local_designation", "ioc", "foc", "first_test", "confidence", "date_basis", "sources"]
DROP_COLUMNS = ["file", "designation", "operator_code", "mode", "reason"]


def write_tsv(path, columns, lines):
    path.write_text("\t".join(columns) + "\n" + "".join(
        "\t".join(str(line.get(c, "")) for c in columns) + "\n" for line in lines), encoding="utf-8")
    return path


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


def corr(action, workbook, sheet, heading, code, field="", value="", source="https://example.org/c", note=""):
    return dict(action=action, workbook=workbook, sheet=sheet, heading=heading, operator_code=code, field=field,
                value=value, source=source, note=note)


@pytest.fixture(scope="module")
def base(after_fixwave):
    from famref.round2 import build_round2

    return build_round2(fw=after_fixwave, corrections_path=None, drops_path=None)


@pytest.fixture()
def fresh(base):
    return copy.deepcopy(base)


def apply(model, *lines):
    from famref.round2 import apply_corrections, refresh

    out = apply_corrections(model, [dict(line, line=n) for n, line in enumerate(lines, 2)])
    refresh(model)
    return out


MARTE_ER = dict(kind="designer_dates", family="Marte", designation="MBDA Marte ER", stores="it_marte_mk2",
                operator_code="ITA", operator_country="Italy", ioc="2022", foc="2024", first_test="2018",
                confidence="Medium", date_basis="first delivery to anyone: Qatar 2022; designer used: no",
                sources="https://example.org/marte-er")
LITENING_ONE_STORE = dict(kind="designer_dates", family="Litening", designation="AN/AAQ-28 Litening",
                          stores="usaf_aaq-28_litening, usn_aaq-28_litening", operator_code="ISR",
                          operator_country="Israel", ioc="1994", foc="1996", confidence="Medium",
                          date_basis="designer used: yes; IAF from early 1994", sources="https://example.org/lit")
KH31A1 = dict(kind="designer_dates", family="Kh-31", designation="Kh-31A1", stores="", operator_code="RUS",
              operator_country="Russia", ioc="2000", foc="2002", confidence="Low", date_basis="designer used: no",
              sources="https://example.org/kh31a1")
RB75T = dict(kind="designer_dates", family="AGM-65", designation="RB 75T", stores="mr_viggen_rb75t",
             operator_code="SWE", operator_country="Sweden", ioc="1989", foc="1991", confidence="High",
             date_basis="designer used: yes", sources="https://example.org/rb75t")


@pytest.fixture(scope="module")
def built(after_fixwave, tmp_path_factory):
    from famref.round2 import build_round2

    d = tmp_path_factory.mktemp("pb")
    results = write_tsv(d / "r.tsv", RESULT_COLUMNS + ["decision"],
                        [dict(MARTE_ER, decision="6"), LITENING_ONE_STORE, KH31A1, RB75T])
    drops = write_tsv(d / "drop.tsv", DROP_COLUMNS, [
        dict(file="r.tsv", designation="Kh-31A1", operator_code="RUS", mode="drop", reason="SIPRI label only"),
        dict(file="r.tsv", designation="RB 75T", operator_code="SWE", mode="compare", reason="already live")])
    return build_round2(fw=after_fixwave, results=[results], corrections_path=None, drops_path=drops)


def test_dropped_lines_are_skipped_and_compared_lines_change_nothing(built, base):
    assert [(d["designation"], d["mode"]) for d in built.dropped] == [("Kh-31A1", "drop"), ("RB 75T", "compare")]
    assert block(built.books[ASM].pages["Kh-31"], "Kh-31A1")[0].sources == PENDING
    rb, rb0 = block(built.books[ASM].pages["AGM-65"], "RB 75T")[0], block(base.books[ASM].pages["AGM-65"], "RB 75T")[0]
    assert rb == rb0
    cmp = next(d for d in built.dropped if d["mode"] == "compare")
    assert "confidence" in cmp["differences"] and "IOC" not in cmp["differences"]  # 1989/1991 equal, Medium vs High


def test_designer_used_no_takes_the_designer_code_out_of_g_and_the_page(built, base, after_fixwave):
    from famref.round2 import round2_outputs

    er = block(built.books[ASM].pages["Marte"], "MBDA Marte ER")
    assert (er[0].operator, er[0].operator_country, er[0].ioc, er[0].foc, er[0].first_test) == ("", "Italy", 2022, 2024, 2018)
    m = master_row(built.master, "it_marte_mk2")
    assert (m.first_test, m.ioc, m.foc) == (2018, 2022, 2024)
    assert m.operators == "QAT"  # ITA out: no other ITA row under MBDA Marte ER
    assert ("it_marte_mk2", "ITA") in {(r["store"], r["code"]) for r in built.removed_codes}
    gl = next(g for g in built.books[ASM].glossary if g.family == "Marte")
    assert "ITA" in gl.operators.split(", ")  # Marte MK 2/S and Marte-1 are Italian rows on the page
    assert round2_outputs(built).problems == []


def test_a_designer_line_fills_every_pending_moved_row_under_its_heading(built, after_fixwave):
    for store in ("spa_litening", "mr_gripen_litening", "usaf_aaq-28_litening, usn_aaq-28_litening"):
        m = master_row(built.master, store)
        assert m.ioc == 1994 and m.notes.endswith(" Designer dates: example.org."), store
        assert "ISR" in m.operators.split(", ")


def test_decision_tags_group_the_steps(built):
    tags = [s["decision"] for s in built.steps if s["kind"] == "result"]
    assert "6" in tags


def test_set_designer_used_no_on_a_master_designer_row(fresh):
    from famref.round2 import round2_outputs

    out = apply(fresh, corr("set", "08", "2 in rocket pack", "2 in rocket pack (22)", "GBR", "designer_used", "no",
                            note="decision 13"))
    assert out[0][0] == "applied", out
    row = block(fresh.books[PODS].pages["2 in rocket pack"], "2 in rocket pack (22)")[0]
    assert (row.operator, row.operator_country, row.designer) == ("", "United Kingdom", True)
    assert master_row(fresh.master, "lgt_rocket_pack").operators is None
    assert next(g for g in fresh.books[PODS].glossary if g.family == "2 in rocket pack").operators == ""
    assert round2_outputs(fresh).problems == []


def test_move_rows_leave_every_heading_with_a_designer_row(fresh, base):
    """Decision 18: a heading that move_row leaves (or makes) without a designer row gets the
    "research pending" designer row of its designer country, right under the heading; a heading
    left with only that placeholder goes."""
    from famref.pages import PENDING
    from famref.round2 import round2_outputs

    out = apply(fresh, corr("move_row", "08", "LAU-68", "usn_lau-68", "USA", value="LAU-68D/A"))
    assert out[0][0] == "applied", out
    rows = fresh.books[PODS].pages["LAU-68"]
    left = block(rows, "usn_lau-68")
    assert [(p.operator, p.operator_country, p.sources, p.designer, p.confidence) for p in left] == [
        ("USA", "United States", PENDING, True, "Low"), ("AUS", "Australia", left[1].sources, False, left[1].confidence)]
    out = apply(fresh, corr("move_row", "08", "LAU-68", "usn_lau-68", "AUS", value="LAU-68"))
    assert out[0][0] == "applied", out
    rows = fresh.books[PODS].pages["LAU-68"]
    assert [p.designation for p in rows if p.heading] == ["LAU-68", "LAU-68D/A"]  # usn_lau-68 went
    plain = block(rows, "LAU-68")
    assert [(p.operator, p.sources == PENDING, p.designer) for p in plain] == [("USA", True, True), ("AUS", False, False)]
    assert [(p.operator, p.designer, p.sources == PENDING) for p in block(rows, "LAU-68D/A")] == [("USA", True, False)]
    assert fresh.master == base.master  # nothing on the master: no Name change (decision 16)
    wave = round2_outputs(fresh)
    assert wave.problems == []
    edits = [e for u in wave.files["08.json"] for e in u if e["sheet"] == "LAU-68"]
    # row 2 (a heading already) is rewritten to LAU-68; the LAU-68D/A heading is new and takes row 2's format
    assert [e["toTopLeft"] for e in edits if e["kind"] == "copyCells"] == ["A5"]
    assert {"kind": "writeCells", "sheet": "LAU-68", "topLeft": "A2", "rows": [["LAU-68"]]} in edits


def test_master_name_is_not_a_set_field_any_more(fresh):
    out = apply(fresh, corr("set", "08", "LAU-68", "usn_lau-68", "USA", "master_name", "LAU-68D/A"))
    assert out[0][0] == "rejected" and "cannot be set" in out[0][1]


def test_set_refuses_a_row_whose_master_row_disagrees(fresh):
    """M5: a page row that IS a master row (or backs one) but whose dates no longer match it
    makes set refuse, instead of changing the page only."""
    import dataclasses

    k = next(i for i, r in enumerate(fresh.master) if r.store == "su_aa-13, su_aa-13_folding_fin")
    fresh.master[k] = dataclasses.replace(fresh.master[k], ioc=2013)
    out = apply(fresh, corr("set", "01", "R-37", "R-37M", "RUS", "foc", "2019"))
    assert out[0][0] == "rejected" and "master row" in out[0][1] and "disagree" in out[0][1]
    g = next(i for i, r in enumerate(fresh.master) if r.store == "gre_as11")
    fresh.master[g] = dataclasses.replace(fresh.master[g], ioc=1955)  # France's designer copy backs gre_as11
    out = apply(fresh, corr("set", "02", "AS.11", "AS.11", "FRA", "foc", "1959"))
    assert out[0][0] == "rejected" and "disagree" in out[0][1]
    out = apply(fresh, corr("set", "02", "AS.11", "AS.11", "GRC", "foc", "1972"))  # Greece's row: page only
    assert out[0][0] == "applied"


def test_move_row_refuses_a_designer_row_into_a_heading_with_a_designer(fresh):
    out = apply(fresh, corr("move_row", "01", "AIM-9", "AIM-9L/I", "DEU", value="AIM-9L"))
    assert out[0][0] == "rejected" and "designer row" in out[0][1]


def test_set_on_a_designer_row_rewrites_the_designer_dates_sentence(fresh, after_fixwave):
    old = master_row(after_fixwave.live, "mr_gripen_gbu49").notes
    assert " Designer dates: " in old
    out = apply(fresh, corr("set", "03", "GBU-49", "GBU-49", "USA", "ioc", "2007"),
                corr("set", "03", "GBU-49", "GBU-49", "USA", "foc", "2009"),
                corr("set", "03", "GBU-49", "GBU-49", "USA", "sources", "https://raytheon.example.org/x ; https://b.example.com/y"))
    assert [o for o, _ in out] == ["applied"] * 3, out
    m = master_row(fresh.master, "mr_gripen_gbu49")
    assert (m.ioc, m.foc, m.date_sources) == (2007, 2009, "https://raytheon.example.org/x ; https://b.example.com/y")
    assert m.notes == old[:old.rindex(" Designer dates: ")] + " Designer dates: raytheon.example.org; b.example.com."


def test_merge_can_pick_the_kept_row_by_its_sources_and_set_sources_on_a_hidden_row(fresh):
    from famref.round2 import round2_outputs

    out = apply(fresh, corr("merge", "02", "Penguin", "Penguin Mk 2 Mod 7", "USA", value="keep=1991;hidden sheet"),
                corr("set", "02", "Penguin", "Penguin Mk 2 Mod 7", "USA", "sources", "https://example.org/penguin"))
    assert [o for o, _ in out] == ["applied"] * 2, out
    usa = [p for p in block(fresh.books[ASM].pages["Penguin"], "Penguin Mk 2 Mod 7") if p.operator == "USA"]
    assert [(p.ioc, p.local_designation, p.sources) for p in usa] == [(1991, "AGM-119B", "https://example.org/penguin")]
    assert round2_outputs(fresh).problems == []  # the hidden row's sources changed on purpose: exempted


def test_drop_file_columns_are_checked(tmp_path):
    from famref.round2 import load_drops

    path = write_tsv(tmp_path / "d.tsv", ["file", "designation"], [{"file": "a", "designation": "b"}])
    with pytest.raises(ValueError, match="columns"):
        load_drops(path)


def test_master_date_basis_changes_only_the_master_cell(fresh, base):
    out = apply(fresh, corr("set", "01", "R-37", "R-37M", "RUS", "master_date_basis", "Dates are the R-37M's. x"))
    assert out[0][0] == "applied", out
    assert master_row(fresh.master, "su_aa-13, su_aa-13_folding_fin").date_basis == "Dates are the R-37M's. x"
    assert fresh.books == base.books  # the page row keeps its own basis


def test_designer_dates_sentence_names_a_non_url_source_by_its_title():
    from famref.round2 import _designer_note

    note = "Moved 2026-12-14: x. Designer dates: designation-systems.net."
    src = ("SIPRI Arms Transfers Database (USA from Norway, Penguin-2 Mod-7, AGM-119B) ; "
           "https://www.globalsecurity.org/military/systems/munitions/agm-119.htm ; http://www.designation-systems.net/x")
    assert _designer_note(note, src) == ("Moved 2026-12-14: x. Designer dates: SIPRI Arms Transfers Database; "
                                         "globalsecurity.org; designation-systems.net.")


def test_a_row_selector_picks_one_of_two_rows_with_a_code(fresh):
    """operator_code 'ESP|master' is the row that is a master row's; 'ESP|sources~text' the row
    whose sources contain the text; plain 'ESP' with two rows is refused."""
    out = apply(fresh, corr("set", "01", "AIM-9", "AIM-9JULI", "ESP", "ioc", "1996"))
    assert out[0][0] == "rejected" and "2 rows" in out[0][1]
    out = apply(fresh, corr("set", "01", "AIM-9", "AIM-9JULI", "ESP|master", "ioc", "1996"),
                corr("set", "01", "AIM-9", "AIM-9JULI", "ESP|sources~larazon.es", "confidence", "Low"),
                corr("set", "01", "AIM-9", "AIM-9JULI", "ESP|nonsense", "ioc", "1996"))
    assert [o for o, _ in out] == ["applied", "applied", "rejected"], out
    rows = block(fresh.books[AAM].pages["AIM-9"], "AIM-9JULI")
    assert [(p.ioc, p.confidence) for p in rows if p.operator_country == "Spain"] == [(1996, "Low"), (None, "Low")]


def test_merge_carries_the_code_and_the_sources_to_the_kept_row(fresh):
    """Ruling 25: the kept row takes the merged code when it has none, and the deleted rows'
    sources it lacks (no duplicates); its basis stays. A designer row never takes a code."""
    from famref.round2 import round2_outputs

    out = apply(fresh, corr("set", "01", "AIM-9", "AIM-9JULI", "ESP|master", "ioc", "1996"),
                corr("merge", "01", "AIM-9", "AIM-9JULI", "ESP", value="keep=1996"))
    assert [o for o, _ in out] == ["applied", "applied"], out
    assert "deleted ESP, no IOC (" in out[1][1] and "None" not in out[1][1], out  # the deleted row had no IOC
    rows = [p for p in block(fresh.books[AAM].pages["AIM-9"], "AIM-9JULI") if p.operator_country == "Spain"]
    assert len(rows) == 1
    es = rows[0]
    assert (es.operator, es.ioc, es.from_row) == ("ESP", 1996, (AAM, 29))
    pieces = [x.strip() for x in es.sources.replace(" ; ", "\n").split("\n") if x.strip()]
    assert len(pieces) == len(set(pieces)) and any("larazon.es" in x for x in pieces)
    assert es.date_basis.startswith("approximate (source:")  # row 88's own basis
    assert "ESP" in next(g for g in fresh.books[AAM].glossary if g.family == "AIM-9").operators.split(", ")
    assert round2_outputs(fresh).problems == []


def test_merge_never_puts_a_code_on_a_designer_row(fresh):
    rows = fresh.books[ASM].pages["Kh-29"]
    i = next(i for i, p in enumerate(rows) if p.designation == "Kh-29TE" and not p.heading)
    assert rows[i].designer and rows[i].operator == ""
    rows.insert(i + 1, PageRow(False, "Kh-29TE", "RUS", "Russia", ioc=1999, sources="https://example.org/dup"))
    out = apply(fresh, corr("merge", "02", "Kh-29", "Kh-29TE", "RUS", value="keep=1997"))
    assert out[0][0] == "applied", out
    des = block(fresh.books[ASM].pages["Kh-29"], "Kh-29TE")[0]
    assert des.operator == "" and des.sources.endswith("https://example.org/dup")


def test_add_source_appends_a_source_in_the_cells_own_separator(fresh):
    """Ruling 24: set add_source appends a source the row's sources lack, in the cell's own
    separator (a newline list stays one); a backed row's master Date sources follow; a source
    already there is not added twice."""
    name = "1987 DoD milestone data base"
    old = master_row(fresh.master, "usn_aim-9b")
    assert "\n" in old.date_sources and " ; " not in old.date_sources
    line = corr("set", "01", "AIM-9", "AIM-9B", "USA|master", "add_source", name, note="decision 24")
    out = apply(fresh, line)
    assert out[0][0] == "applied", out
    new = master_row(fresh.master, "usn_aim-9b")
    assert new.date_sources == old.date_sources + "\n" + name and new.notes == old.notes
    page = next(p for p in block(fresh.books[AAM].pages["AIM-9"], "AIM-9B") if p.from_row and p.operator == "USA")
    assert page.sources == new.date_sources
    out = apply(fresh, line)
    assert out[0][0] == "applied" and "already" in out[0][1], out
    assert master_row(fresh.master, "usn_aim-9b").date_sources == new.date_sources
    out = apply(fresh, corr("set", "01", "AIM-9", "AIM-9JULI", "ESP|sources~larazon", "add_source",
                            "https://example.org/x"))
    assert out[0][0] == "applied", out
    esp = next(p for p in block(fresh.books[AAM].pages["AIM-9"], "AIM-9JULI") if "larazon" in (p.sources or ""))
    assert esp.sources.endswith(" ; https://example.org/x") and "\n" not in esp.sources
    out = apply(fresh, corr("set", "01", "AIM-9", "AIM-9B", "USA|master", "add_source", ""))
    assert out[0][0] == "rejected", out
