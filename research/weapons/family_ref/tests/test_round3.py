"""Round 3 machinery: the live state after round 2, split_own (designer's-own rows), own-row result
lines, check lines with a local designation, out_of_scope (door guns), delete_row and move_row with
their master Operators links, the master note kept under a sources set, and the drop file's ioc."""
import copy
from pathlib import Path

import pytest

from famref.pages import PENDING, PageRow

AAM, ASM, BOMBS, PODS = "Air-to-air missiles", "Air-to-surface missiles", "Bombs", "Pods and racks"
RESULT_COLUMNS = ["kind", "family", "designation", "stores", "operator_code", "operator_country",
                  "local_designation", "ioc", "foc", "first_test", "confidence", "date_basis", "sources"]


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


def m(model, store):
    return next(r for r in model.master if r.store == store)


def codes(text):
    return set(filter(None, (text or "").split(", ")))


def glossary(model, tab, sheet):
    return codes(next(g for g in model.books[tab].glossary if g.sheet_name == sheet).operators)


def corr(action, workbook, sheet, heading, code, field="", value="", source="https://example.org/c", note=""):
    return dict(action=action, workbook=workbook, sheet=sheet, heading=heading, operator_code=code, field=field,
                value=value, source=source, note=note)


def apply(model, *lines):
    from famref.round2 import apply_corrections, refresh
    from famref.round3 import correct3

    out = apply_corrections(model, [dict(line, line=n) for n, line in enumerate(lines, 2)], correct3)
    refresh(model)
    return out


def results(model, tmp_path, *lines, drops=()):
    from famref.round3 import apply_results3

    path = write_tsv(tmp_path / "r3_test.tsv", RESULT_COLUMNS, lines)
    n = len(model.accepted)
    apply_results3(model, [path], list(drops))
    return model.accepted[n:], model.rejected


@pytest.fixture(scope="module")
def live2(after_round2):
    return after_round2


@pytest.fixture(scope="module")
def empty(live2):
    from famref.round3 import build_round3

    return build_round3(live=live2, results=(), corrections_path=None, drops_path=None, decisions_path=None)


@pytest.fixture()
def fresh(empty):
    return copy.deepcopy(empty)


def test_with_no_inputs_the_build_makes_no_edits(empty):
    from famref.round3 import round3_outputs

    out = round3_outputs(empty)
    assert out.problems == [] and out.files == {}


def test_the_live_state_is_round_2_as_sent(live2):
    """The round-2 model's outputs equal out/round2 file for file (checked by live_after_round2); the
    live master is the round-2 master in the row order the sent block sorts left."""
    base = live2.base
    by_store = {r.store: r for r in base.master if r.store}
    assert len(live2.live) == len(base.master)
    for r in live2.live:
        if r.store:
            assert r == type(r)(**{**by_store[r.store].__dict__, "row": r.row})
    moved = [r.store for r in live2.live if r.store and r.row != by_store[r.store].row]
    assert moved and {r.tab for r in live2.live if r.store in moved} <= {ASM, PODS}  # the two round-2 sorts


def test_split_own_moves_the_code_to_an_own_row_in_code_order(fresh):
    from famref.round3 import round3_outputs

    before = block(fresh.books[AAM].pages["AIM-9"], "AIM-9P-3")
    des = before[0]
    assert (des.operator, des.designer, des.ioc) == ("USA", True, 1983)
    out = apply(fresh, corr("split_own", "01", "AIM-9", "AIM-9P-3", "USA", note="decision 1"))
    assert out[0][0] == "applied", out
    rows = block(fresh.books[AAM].pages["AIM-9"], "AIM-9P-3")
    assert [p.operator for p in rows] == ["", "SWE", "TUR", "USA", "VEN"]
    d, own = rows[0], rows[3]
    assert (d.designer, d.operator_country, d.ioc, d.foc, d.sources, d.from_row) == (
        True, "United States", 1983, 1985, des.sources, des.from_row)
    assert (own.designer, own.from_row, own.operator_country, own.stores) == (False, None, "United States", des.stores)
    assert (own.ioc, own.foc, own.first_test, own.confidence, own.date_basis, own.sources) == (
        des.ioc, des.foc, des.first_test, des.confidence, des.date_basis, des.sources)
    assert "USA" in codes(m(fresh, "usaf_aim-9p-3").operators) and "USA" in glossary(fresh, AAM, "AIM-9")
    assert round3_outputs(fresh).problems == []


def test_a_set_after_split_own_moves_the_designer_row_and_its_master_rows(fresh):
    apply(fresh, corr("split_own", "01", "AIM-9", "AIM-9P-3", "USA"))
    out = apply(fresh, corr("set", "01", "AIM-9", "AIM-9P-3", "USA|designer", "ioc", "1977"),
                corr("set", "01", "AIM-9", "AIM-9P-3", "USA|designer", "foc", "1979"))
    assert [o for o, _ in out] == ["applied", "applied"], out
    rows = block(fresh.books[AAM].pages["AIM-9"], "AIM-9P-3")
    assert (rows[0].ioc, rows[0].foc) == (1977, 1979)
    assert next(p for p in rows if p.operator == "USA").ioc == 1983  # the own row keeps its dates
    for store in ("usaf_aim-9p-3", "swe_rb24j, mr_viggen_rb24j"):  # the designer's row and the moved Rb 24J row
        assert (m(fresh, store).ioc, m(fresh, store).foc) == (1977, 1979), store


def test_split_own_pending_gives_the_own_row_no_dates(fresh):
    from famref.round3 import OWN_PENDING, round3_outputs

    out = apply(fresh, corr("split_own", "03", "GBU-49", "GBU-49", "USA", value="pending"))
    assert out[0][0] == "applied", out
    rows = block(fresh.books[BOMBS].pages["GBU-49"], "GBU-49")
    assert (rows[0].operator, rows[0].ioc, rows[0].designer) == ("", 2007, True)
    own = next(p for p in rows if p.operator == "USA")
    assert (own.designer, own.ioc, own.foc, own.confidence, own.date_basis, own.sources) == (
        False, None, None, "Low", "", OWN_PENDING)
    assert OWN_PENDING != PENDING and "USA" in glossary(fresh, BOMBS, "GBU-49")
    assert "USA" in codes(m(fresh, "mr_gripen_gbu49").operators)
    assert round3_outputs(fresh).problems == []


def test_split_own_needs_the_code_on_the_designer_row(fresh):
    out = apply(fresh, corr("split_own", "02", "Marte", "MBDA Marte ER", "ITA"))
    assert out[0][0] == "rejected" and "does not carry" in out[0][1], out


def test_an_own_operators_line_fills_the_own_row_never_the_designer_row(fresh, tmp_path):
    line = dict(kind="operators", family="GBU-49", designation="GBU-49", operator_code="USA",
                operator_country="United States", ioc="2018", foc="2020", confidence="Medium",
                date_basis="first kits to the USAF 2018", sources="https://example.org/gbu49")
    acc, rej = results(fresh, tmp_path, line)
    assert acc == [] and "split_own" in rej[-1][2]  # the designer row still carries USA
    apply(fresh, corr("split_own", "03", "GBU-49", "GBU-49", "USA", value="pending"))
    acc, _ = results(fresh, tmp_path, line)
    assert len(acc) == 1
    rows = block(fresh.books[BOMBS].pages["GBU-49"], "GBU-49")
    own = next(p for p in rows if p.operator == "USA")
    assert (own.ioc, own.foc, own.confidence, own.sources) == (2018, 2020, "Medium", "https://example.org/gbu49")
    assert (rows[0].ioc, rows[0].operator) == (2007, "")


def test_a_check_line_with_a_local_designation_writes_column_d_of_the_designer_row_only(fresh, tmp_path, empty):
    from famref.round3 import round3_outputs

    line = dict(kind="check", family="AIM-7", designation="AIM-7C", operator_code="USA",
                operator_country="United States", local_designation="AAM-N-6", confidence="High",
                date_basis="Keep 'AAM-N-6'", sources="http://www.designation-systems.net/dusrm/m-7.html")
    acc, _ = results(fresh, tmp_path, line)
    assert len(acc) == 1
    rows = block(fresh.books[AAM].pages["AIM-7"], "AIM-7C")
    before = block(empty.books[AAM].pages["AIM-7"], "AIM-7C")
    assert rows[0].designer and rows[0].local_designation == "AAM-N-6"
    assert [p.__class__(**{**p.__dict__, "local_designation": ""}) for p in rows[:1]] == [
        before[0].__class__(**{**before[0].__dict__, "local_designation": ""})]
    assert rows[1:] == before[1:] and fresh.master == empty.master  # the master's Native column is never written
    out = round3_outputs(fresh)
    assert out.problems == [] and list(out.files) == ["01.base25.json"]
    no_d = dict(line, local_designation="")
    _acc, rej = results(fresh, tmp_path, no_d)
    assert "controller" in rej[-1][2]


def test_out_of_scope_replaces_the_pending_text_on_the_door_guns(fresh):
    from famref.round3 import SCOPE_NOTE

    out = apply(fresh, corr("out_of_scope", "08", "2 × M2HB", "2 × M2HB", "GBR", value=SCOPE_NOTE),
                corr("out_of_scope", "08", "4 × M2HB", "4 × M2HB", "FRA", value=SCOPE_NOTE))
    assert [o for o, _ in out] == ["applied", "applied"], out
    two = block(fresh.books[PODS].pages["2 × M2HB"], "2 × M2HB")[0]
    assert two.date_basis.startswith(SCOPE_NOTE + "; Royal Navy Wessex") and "n/a" not in two.date_basis
    assert m(fresh, "rn_wessex_2xm2hb").date_basis == two.date_basis
    four = block(fresh.books[PODS].pages["4 × M2HB"], "4 × M2HB")[0]
    assert four.date_basis.startswith("fictional / what-if store; " + SCOPE_NOTE + "; No French")
    assert m(fresh, "fr_alouette_4xm2hb, fr_alouette_iii_4xm2hb").date_basis == four.date_basis
    assert (two.ioc, four.ioc, two.sources == block(fresh.books[PODS].pages["2 × M2HB"], "2 × M2HB")[0].sources) == (
        None, None, True)


def test_the_out_of_scope_note_also_ends_a_pending_master_note():
    from famref.round3 import SCOPE_NOTE, _scope_basis, _scope_notes

    assert _scope_basis("") == SCOPE_NOTE and _scope_basis("research notes") == SCOPE_NOTE + "; research notes"
    assert _scope_notes("Combined entry. Designer dates: research pending.", SCOPE_NOTE) == (
        "Combined entry. Designer dates: not researched (guns are out of scope).")


def test_delete_row_takes_its_code_out_of_g_and_the_glossary(fresh):
    assert "CAN" in codes(m(fresh, "swe_rb27").operators) and "CAN" in glossary(fresh, AAM, "AIM-26")
    out = apply(fresh, corr("delete_row", "01", "AIM-26", "AIM-26B", "CAN", note="decision 8"))
    assert out[0][0] == "applied", out
    assert [p.operator for p in block(fresh.books[AAM].pages["AIM-26"], "AIM-26B")][:2] == ["USA", "CHE"]
    assert "CAN" not in codes(m(fresh, "swe_rb27").operators) and "CAN" not in glossary(fresh, AAM, "AIM-26")
    out = apply(fresh, corr("delete_row", "01", "AIM-9", "AIM-9E", "USA"))
    assert out[0][0] == "rejected", out  # a master row's own row is never deleted


def test_move_row_takes_its_g_link_to_the_new_heading(fresh):
    from famref.round3 import round3_outputs

    assert "FRA" in codes(m(fresh, "usaf_aim-9e").operators) and "FRA" not in codes(m(fresh, "usn_aim-9b").operators)
    out = apply(fresh, corr("move_row", "01", "AIM-9", "AIM-9E", "FRA", value="AIM-9B"))
    assert out[0][0] == "applied", out
    fra = next(p for p in block(fresh.books[AAM].pages["AIM-9"], "AIM-9B") if p.operator == "FRA")
    assert fra.stores == "usn_aim-9b"
    assert "FRA" not in codes(m(fresh, "usaf_aim-9e").operators) and "FRA" in codes(m(fresh, "usn_aim-9b").operators)
    assert "FRA" not in codes(m(fresh, "swe_rb24").operators)  # Sweden's RB24 row under AIM-9B does not take it
    # a hidden-sheet row keeps its own store; the code still follows it
    out = apply(fresh, corr("move_row", "02", "AGM-65", "AGM-65F", "ESP", value="AGM-65G"))
    assert out[0][0] == "applied", out
    esp = next(p for p in block(fresh.books[ASM].pages["AGM-65"], "AGM-65G") if p.operator == "ESP")
    assert esp.stores == "spa_agm-65f"
    assert codes(m(fresh, "usn_agm-65f").operators) == {"USA"} and codes(m(fresh, "usaf_agm-65g").operators) == {"ESP", "USA"}
    # rows with no master link move alone; an emptied heading goes with its pending row
    out = apply(fresh, corr("move_row", "02", "Kh-58", "Kh-58A", "CSK", value="Kh-58"))
    assert out[0][0] == "applied", out
    assert not any(p.heading and p.designation == "Kh-58A" for p in fresh.books[ASM].pages["Kh-58"])
    assert codes(m(fresh, "wp_as-11").operators) == {"SUN"}
    assert round3_outputs(fresh).problems == []


def test_a_sources_set_keeps_the_master_note_under_the_sources(fresh):
    des = block(fresh.books[AAM].pages["Meteor"], "Meteor")[0]
    note = m(fresh, "mbda_meteor, eu_meteor").notes
    assert des.sources.endswith("\n" + note)
    out = apply(fresh, corr("set", "01", "Meteor", "Meteor", "GBR|designer", "sources", "https://example.org/es"))
    assert out[0][0] == "applied", out
    des = block(fresh.books[AAM].pages["Meteor"], "Meteor")[0]
    assert des.sources == "https://example.org/es\n" + note
    assert m(fresh, "mbda_meteor, eu_meteor").date_sources == "https://example.org/es"


def test_split_own_leaves_the_master_note_with_the_designer_row(fresh):
    des = block(fresh.books[AAM].pages["Meteor"], "Meteor")[0]
    note = m(fresh, "mbda_meteor, eu_meteor").notes
    apply(fresh, corr("split_own", "01", "Meteor", "Meteor", "GBR"))
    own = next(p for p in block(fresh.books[AAM].pages["Meteor"], "Meteor") if p.operator == "GBR" and not p.designer)
    assert own.sources == des.sources[:-len("\n" + note)] and note not in own.sources


def test_a_designer_line_on_a_split_heading_leaves_the_designer_row_codeless(fresh, tmp_path):
    apply(fresh, corr("split_own", "01", "Meteor", "Meteor", "GBR"))
    line = dict(kind="designer_dates", family="Meteor", designation="Meteor", operator_code="GBR",
                operator_country="United Kingdom", ioc="2014", foc="2020", confidence="Medium",
                date_basis="first delivery 2014; designer used: yes", sources="https://example.org/m")
    acc, rej = results(fresh, tmp_path, line)
    assert len(acc) == 1, rej
    rows = block(fresh.books[AAM].pages["Meteor"], "Meteor")
    assert (rows[0].operator, rows[0].ioc) == ("", 2014)
    assert [p.operator for p in rows].count("GBR") == 1 and "GBR" in glossary(fresh, AAM, "Meteor")


def test_the_drop_file_can_name_a_line_by_its_ioc(fresh, tmp_path):
    a = dict(kind="designer_dates", family="Kh-58", designation="Kh-58A", operator_code="SUN",
             operator_country="Soviet Union", ioc="1982", foc="1984", confidence="Medium",
             date_basis="x; designer used: yes", sources="https://example.org/a")
    b = dict(a, ioc="1983", foc="1985")
    drop = {"file": "r3_test.tsv", "designation": "Kh-58A", "operator_code": "SUN", "mode": "drop",
            "reason": "test", "ioc": "1982"}
    results(fresh, tmp_path, a, b, drops=[drop])
    assert [d["line"]["ioc"] for d in fresh.dropped] == ["1982"]


def test_own_use_candidates_name_designer_rows_with_an_earlier_operator_or_another_first_country(fresh):
    from famref.round3 import own_use_candidates

    got = {(c["sheet"], c["designation"]) for c in own_use_candidates(fresh)}
    assert ("AIM-9", "AIM-9P-3") in got  # Sweden's 1977 is earlier than the USA designer row's 1983
    assert ("GBU-49", "GBU-49") in got  # its basis says the first delivery went to France
    apply(fresh, corr("split_own", "01", "AIM-9", "AIM-9P-3", "USA"),
          corr("split_own", "03", "GBU-49", "GBU-49", "USA", value="pending"))
    got = {(c["sheet"], c["designation"]) for c in own_use_candidates(fresh)}
    assert ("AIM-9", "AIM-9P-3") not in got and ("GBU-49", "GBU-49") not in got


def test_move_designer_files_the_master_row_and_the_page_under_the_designer(fresh):
    from famref.round3 import round3_outputs

    out = apply(fresh, corr("move_designer", "03", "KB 44", "KB 44", "ITA|designer", value="Germany", note="decision 25"))
    assert out[0][0] == "applied", out
    r = m(fresh, "am_kb44")
    assert r.country == "Germany" and r.notes.endswith("Moved to Germany 2026-12-14: the designer is Germany, not Italy "
                                                       "(owner, Dec 2026).")
    des = block(fresh.books[BOMBS].pages["KB 44"], "KB 44")[0]
    assert (des.designer, des.operator, des.operator_country) == (True, "", "Germany")
    assert next(g for g in fresh.books[BOMBS].glossary if g.sheet_name == "KB 44").designer == "Germany"
    wave = round3_outputs(fresh)
    assert wave.problems == []
    assert not any(e["kind"] == "sortRows" for e in wave.master)  # Germany sorts where Italy did: no re-sort needed
    master = next(v for k, v in wave.files.items() if k.startswith("master."))
    assert any(e["topLeft"] == "B14" for u in master for e in u)


def test_a_designer_line_keeps_its_code_where_no_own_row_was_split_off(fresh, tmp_path):
    apply(fresh, corr("move_designer", "03", "KB 44", "KB 44", "ITA|designer", value="Germany"))
    line = dict(kind="designer_dates", family="KB 44", designation="KB 44", stores="am_kb44", operator_code="DEU",
                operator_country="Germany", ioc="1984", foc="1986", confidence="Medium",
                date_basis="first production deliveries Nov 1984; designer used: yes", sources="https://example.org/kb")
    acc, rej = results(fresh, tmp_path, line)
    assert len(acc) == 1, rej
    rows = block(fresh.books[BOMBS].pages["KB 44"], "KB 44")
    assert (rows[0].operator, rows[0].ioc) == ("DEU", 1984)  # the DEU evidence row below is not a split own row
    assert m(fresh, "am_kb44").ioc == 1984


def test_the_first_country_test_reads_only_a_plain_first_delivery():
    from famref.round3 import _first_country

    us = {"USA"}
    assert _first_country("first delivery 1986 (SIPRI register: Egypt's 5,000 AIM-9P3 and AIM-9P4)", us)
    assert _first_country("first delivery to anyone: French Navy Super Etendard Modernise", us)
    assert _first_country("US deliveries 'will start in 2026'. No report found. Norway first delivery 28 Apr 2025", us)
    assert not _first_country("first delivery to anyone not shown earlier: SIPRI lists France 1966 as 'AIM-9E'", us)
    assert not _first_country("SIPRI's Iran 1971 delivery cannot be an AIM-9J, so USAF 1972 is the first delivery", us)
    assert not _first_country("China's 1987 rests on SIPRI alone, so it is not taken as the first delivery", {"ITA"})
    assert not _first_country("Italy ordered 100 MW-1 in mid-1986 with first deliveries expected 1989", {"DEU"})


def test_a_blank_first_test_keeps_the_old_one_unless_it_is_later_than_the_new_ioc(fresh, tmp_path):
    """Ruling 27: a blank first test in a result line is unknown, not "no test"."""
    j = dict(kind="designer_dates", family="AIM-9", designation="AIM-9J", operator_code="USA",
             operator_country="United States", ioc="1972", foc="1974", confidence="Medium",
             date_basis="first AIM-9J delivered 1972; designer used: yes", sources="https://example.org/j")
    acc, rej = results(fresh, tmp_path, j)
    assert len(acc) == 1, rej
    assert block(fresh.books[AAM].pages["AIM-9"], "AIM-9J")[0].first_test == 1968
    assert m(fresh, "usaf_aim-9j").first_test == 1968
    rbk = dict(kind="designer_dates", family="RBK-250", designation="RBK-250", stores="wp_rbk-250", operator_code="SUN",
               operator_country="Soviet Union", ioc="1960", foc="1962", confidence="Low",
               date_basis="in service by 1960 (upper bound): adopted 1960; designer used: yes",
               sources="https://example.org/rbk")
    acc, rej = results(fresh, tmp_path, rbk)
    assert len(acc) == 1, rej
    d = block(fresh.books[BOMBS].pages["RBK-250"], "RBK-250")[0]
    note = "; earlier first test 1970 dropped: later than the 1960 upper bound"
    assert (d.first_test, d.date_basis) == (None, rbk["date_basis"] + note)
    assert (m(fresh, "wp_rbk-250").first_test, m(fresh, "wp_rbk-250").date_basis) == (None, rbk["date_basis"] + note)


def test_a_merge_into_a_designer_row_brings_its_master_row_the_sources(fresh, tmp_path):
    apply(fresh, corr("move_designer", "03", "KB 44", "KB 44", "ITA|designer", value="Germany"))
    line = dict(kind="designer_dates", family="KB 44", designation="KB 44", stores="am_kb44", operator_code="DEU",
                operator_country="Germany", ioc="1984", foc="1986", confidence="Medium",
                date_basis="first production deliveries Nov 1984; designer used: yes", sources="https://example.org/kb")
    results(fresh, tmp_path, line)
    ev = [p for p in block(fresh.books[BOMBS].pages["KB 44"], "KB 44") if p.operator == "DEU" and not p.designer][0]
    out = apply(fresh, corr("merge", "03", "KB 44", "KB 44", "DEU", value="keep=1984", note="decision 6 of the fix round"))
    assert out[0][0] == "applied", out
    rows = block(fresh.books[BOMBS].pages["KB 44"], "KB 44")
    assert [(p.operator, p.designer) for p in rows] == [("DEU", True)]
    assert rows[0].sources == "https://example.org/kb ; " + ev.sources
    assert m(fresh, "am_kb44").date_sources == rows[0].sources


def test_merge_pairs_folds_an_operator_row_with_the_designer_code_into_the_designer_row(fresh, tmp_path):
    """Ruling 32: under every heading, an operator row with the designer row's code merges into the
    designer row when its stores are blank or the same and its IOC is not earlier; the designer row
    keeps its dates, confidence and basis, adds the sources it lacks and takes the local designation
    it lacks; codes and G do not change. Other pairs are left and listed."""
    line = dict(kind="designer_dates", family="M117", designation="M117", stores="usaf_m117", operator_code="USA",
                operator_country="United States", ioc="1955", foc="1957", confidence="Low",
                date_basis="in service by 1955 (upper bound): OP 1280; designer used: yes", sources="https://example.org/m117")
    results(fresh, tmp_path, line)
    rows = block(fresh.books[BOMBS].pages["M117"], "M117")
    ops = [p for p in rows if p.operator == "USA" and not p.designer]
    assert len(ops) == 1 and rows[0].operator == "USA"
    op, g_before = ops[0], m(fresh, "usaf_m117").operators
    out = apply(fresh, corr("merge_pairs", "03", "", "", "", note="decision 32"))
    assert out[0][0] == "applied", out
    assert "GBU-12D USA: different stores" in out[0][1]  # left and listed
    rows = block(fresh.books[BOMBS].pages["M117"], "M117")
    assert [p.operator for p in rows].count("USA") == 1 and rows[0].designer
    assert (rows[0].ioc, rows[0].foc, rows[0].confidence, rows[0].date_basis) == (1955, 1957, "Low", line["date_basis"])
    for piece in op.sources.replace(" ; ", "\n").split("\n"):
        if piece.strip() and not piece.startswith("hidden sheet"):
            assert piece.strip().split(" [")[0] in rows[0].sources
    assert m(fresh, "usaf_m117").operators == g_before and m(fresh, "usaf_m117").date_sources == rows[0].sources
    gbu = block(fresh.books[BOMBS].pages["GBU-12"], "GBU-12D")
    assert [p.operator for p in gbu].count("USA") == 2  # different stores: not merged
