"""famref.specs: Specifications rows and option lists."""
from pathlib import Path

from famref.pages import PageRow
from famref.specs import (SpecData, SpecRow, block_stores, cell_value, load_spec_data,
                          option_list, spec_rows)

ROOT = Path(__file__).resolve().parent.parent
ALM = "3853685923"


def F(src, name, groups, alias=None):
    d = {"source_id": src, "source_name": name,
         "groups": [[g, [list(kv) for kv in kvs]] for g, kvs in groups]}
    if alias:
        d["alias"] = alias
    return d


def data(configs, usage=None, order=None, rule=None, active=1, extra_lists=None):
    order = order if order is not None else [("m1", True)]
    lst = [{"position": i + 1, "id": m, "enabled": e} for i, (m, e) in enumerate(order)]
    lst.append({"position": len(lst) + 1, "id": ALM, "enabled": True})
    lists = [lst] + (extra_lists or [])
    return SpecData(configs=configs, usage={ALM: usage or {}},
                    precedence={"active_list": active, "rule": rule}, load_order=lists)


def test_cell_value_number_or_quoted_text():
    assert cell_value("45.0") == 45.0 and isinstance(cell_value("45.0"), float)
    assert cell_value("85") == 85 and isinstance(cell_value("85"), int)
    assert cell_value("0.10") == 0.1
    assert cell_value("65,900") == "'65,900"
    assert cell_value("True") == "'True"
    assert cell_value("VeryTiny") == "'VeryTiny"
    assert cell_value(None) is None
    assert cell_value("") is None   # an empty value is a blank cell, not a lone apostrophe


def test_block_stores_split_strip_dedupe():
    rows = [PageRow(True, "A", stores="a, b"), PageRow(False, "A", stores="b,c ,"),
            PageRow(False, "A", stores="")]
    assert block_stores(rows) == ["a", "b", "c"]


def test_option_list_is_first_seen_by_group_and_skips_excluded():
    cfg = {"s1": [F("base", "Sea Power (base game)", [
               ("General", [("Mass", "1"), ("Volume", "9"), ("MinCameraDistance2", "3")]),
               ("Warhead", [("Power", "5")]),
               ("Seeker", [("Range", "2")])])],
           "s2": [F("m1", "M one", [
               ("General", [("Type", "T"), ("Mass", "2"), ("DecalClass", "x")]),
               ("Sensor data", [("RCS", "Small")])])]}
    d = data(cfg)
    assert option_list(["s1", "s2"], d) == [
        ("General", "Mass"), ("General", "Type"), ("Sensor data", "RCS"),
        ("Warhead", "Power"), ("Seeker", "Range")]


def test_option_list_includes_alias_target_keys_and_disabled_sources():
    cfg = {"t": [F("base", "Sea Power (base game)", [("General", [("Mass", "1")])])],
           "a": [F("m1", "M one", [("General", [("Type", "T")])], alias="t")],
           "x": [F("m2", "M two", [("General", [("Extra", "1")])])]}
    d = data(cfg, order=[("m1", True), ("m2", False)])
    assert option_list(["a", "x"], d) == [("General", "Mass"), ("General", "Type"),
                                          ("General", "Extra")]


def test_disabled_and_inactive_list_mods_are_left_out():
    cfg = {"s": [F("m1", "One", [("General", [("Mass", "1")])]),
                 F("m2", "Two", [("General", [("Mass", "2")])]),
                 F("m3", "Three", [("General", [("Mass", "3")])]),
                 F("base", "Sea Power (base game)", [("General", [("Mass", "4")])])]}
    d = data(cfg, order=[("m2", False), ("m1", True)],
             extra_lists=[[{"position": 1, "id": "m3", "enabled": True}]])
    opts = option_list(["s"], d)
    rows = spec_rows(["s"], opts, d)
    assert [r.source for r in rows] == ["One", "Sea Power (base game)"]
    assert [r.values for r in rows] == [("'1" if False else 1,), (4,)]


def test_mod_listed_twice_counts_once_at_first_enabled_position():
    cfg = {"s": [F("m1", "One", [("General", [("Mass", "1")])]),
                 F("m2", "Two", [("General", [("Mass", "2")])])]}
    d = data(cfg, order=[("m2", False), ("m1", True), ("m2", True), ("m1", True)])
    assert [r.source for r in spec_rows(["s"], option_list(["s"], d), d)] == ["One", "Two"]


def test_active_list_null_uses_list_where_alm_enabled():
    cfg = {"s": [F("m1", "One", [("General", [("Mass", "1")])]),
                 F("m2", "Two", [("General", [("Mass", "2")])])]}
    l1 = [{"position": 1, "id": "m1", "enabled": True}, {"position": 2, "id": ALM, "enabled": False}]
    l2 = [{"position": 1, "id": "m2", "enabled": True}, {"position": 2, "id": ALM, "enabled": True}]
    d = SpecData(configs=cfg, usage={ALM: {"s": 3}},
                 precedence={"active_list": None, "rule": None}, load_order=[l1, l2])
    rows = spec_rows(["s"], option_list(["s"], d), d)
    assert [r.source for r in rows] == ["Two"] and rows[0].marker == "✓ 3 aircraft"


def test_rows_in_store_order_then_priority_with_not_found_row():
    cfg = {"a": [F("base", "Sea Power (base game)", [("General", [("Mass", "1")])]),
                 F("m1", "One", [("General", [("Mass", "2")])])],
           "b": [F("m1", "One", [("General", [("Mass", "3")])])]}
    d = data(cfg, usage={"missing": 4})
    rows = spec_rows(["a", "missing", "b"], option_list(["a", "b"], d), d)
    assert [(r.store, r.source) for r in rows] == [
        ("a", "One"), ("a", "Sea Power (base game)"), ("missing", "not found"), ("b", "One")]
    assert rows[2].values == (None,) and rows[2].marker == "✓ 4 aircraft"


def test_values_are_laid_out_by_option_and_duplicate_key_last_wins():
    cfg = {"s": [F("m1", "One", [("General", [("Mass", "1"), ("Type", "True"), ("Mass", "65,900")]),
                                 ("Warhead", [("Power", "0.10")])])]}
    d = data(cfg)
    opts = option_list(["s"], d)
    assert opts == [("General", "Mass"), ("General", "Type"), ("Warhead", "Power")]
    assert spec_rows(["s"], opts, d)[0].values == ("'65,900", "'True", 0.1)


def test_missing_option_is_none():
    cfg = {"a": [F("m1", "One", [("General", [("Mass", "1")])])],
           "b": [F("m1", "One", [("General", [("Type", "T")])])]}
    d = data(cfg)
    rows = spec_rows(["a", "b"], option_list(["a", "b"], d), d)
    assert rows[0].values == (1, None) and rows[1].values == (None, "'T")


def test_empty_file_gets_row_with_no_gameplay_values():
    cfg = {"s": [F("base", "Sea Power (base game)", [])]}
    d = data(cfg)
    rows = spec_rows(["s"], option_list(["s"], d), d)
    assert rows[0].source == "Sea Power (base game) (no gameplay values)"
    assert rows[0].values == ()


def test_alias_layers_own_keys_over_target():
    cfg = {"t": [F("base", "Sea Power (base game)", [("General", [("Mass", "1"), ("Type", "T")])])],
           "a": [F("m1", "One", [("General", [("Mass", "9"), ("New", "5")])], alias="t")]}
    d = data(cfg)
    opts = option_list(["a"], d)
    r = spec_rows(["a"], opts, d)[0]
    assert opts == [("General", "Mass"), ("General", "Type"), ("General", "New")]
    assert r.values == (9, "'T", 5)
    assert r.source == "One (alias of t)"


def test_alias_target_unconfirmed_when_several_sources_and_no_rule():
    cfg = {"t": [F("m2", "Two", [("General", [("Mass", "2")])]),
                 F("base", "Sea Power (base game)", [("General", [("Mass", "1")])])],
           "a": [F("m1", "One", [], alias="t")]}
    d = data(cfg, order=[("m1", True), ("m2", True)])
    r = spec_rows(["a"], option_list(["a"], d), d)[0]
    assert r.source == "One (alias of t); target copy unconfirmed" and r.values == (2,)
    d2 = data(cfg, order=[("m1", True), ("m2", True)], rule="first_enabled_wins")
    assert spec_rows(["a"], option_list(["a"], d2), d2)[0].source == "One (alias of t)"


def test_alias_target_not_found_and_loop_and_depth():
    cfg = {"a": [F("m1", "One", [("General", [("Mass", "1")])], alias="gone")],
           "l1": [F("m1", "One", [], alias="l2")], "l2": [F("m1", "One", [], alias="l1")]}
    d = data(cfg)
    ra = spec_rows(["a"], option_list(["a"], d), d)[0]
    assert ra.source.endswith(" (alias target not found)") and ra.values == (1,)
    assert spec_rows(["l1"], [], d)[0].source.endswith(" (alias target not found)")
    chain = {f"c{i}": [F("m1", "One", [], alias=f"c{i+1}")] for i in range(7)}
    chain["c7"] = [F("m1", "One", [("General", [("Mass", "1")])])]
    d3 = data(chain)
    assert spec_rows(["c0"], option_list(["c0"], d3), d3)[0].source.endswith("(alias target not found)")


def test_alias_resolves_through_chain():
    cfg = {"c0": [F("m1", "One", [], alias="c1")], "c1": [F("m1", "One", [], alias="c2")],
           "c2": [F("m1", "One", [("General", [("Mass", "1")])])]}
    d = data(cfg)
    assert spec_rows(["c0"], option_list(["c0"], d), d)[0].values == (1,)


def _dup(rule):
    cfg = {"s": [F("m1", "One", [("General", [("Mass", "1")])]),
                 F("m2", "Two", [("General", [("Mass", "2")])])]}
    return data(cfg, usage={"s": 5}, order=[("m1", True), ("m2", True)], rule=rule)


def test_marker_unique_file():
    cfg = {"s": [F("m1", "One", [("General", [("Mass", "1")])])]}
    d = data(cfg, usage={"s": 2})
    assert [r.marker for r in spec_rows(["s"], option_list(["s"], d), d)] == ["✓ 2 aircraft"]


def test_marker_duplicate_unconfirmed():
    d = _dup(None)
    assert [r.marker for r in spec_rows(["s"], option_list(["s"], d), d)] == \
        ["✓ 5 aircraft (copy unconfirmed)"] * 2


def test_marker_duplicate_with_rule():
    d = _dup("first_enabled_wins")
    assert [r.marker for r in spec_rows(["s"], option_list(["s"], d), d)] == ["✓ 5 aircraft", ""]
    d = _dup("last_enabled_wins")
    rows = spec_rows(["s"], option_list(["s"], d), d)
    assert [(r.source, r.marker) for r in rows] == [("Two", "✓ 5 aircraft"), ("One", "")]


def test_unused_store_has_blank_marker():
    cfg = {"s": [F("m1", "One", [("General", [("Mass", "1")])])]}
    d = data(cfg)
    assert spec_rows(["s"], option_list(["s"], d), d)[0].marker == ""


def test_alm_usage_from_copy_enabled_in_active_list():
    cfg = {"s": [F("m1", "One", [])]}
    lst = [{"position": 1, "id": "m1", "enabled": True},
           {"position": 2, "id": "copyB", "enabled": True}]
    d = SpecData(configs=cfg, usage={ALM: {"s": 1}, "copyB": {"s": 7}},
                 precedence={"active_list": 1, "rule": None}, load_order=[lst])
    assert spec_rows(["s"], [], d)[0].marker == "✓ 7 aircraft"


def test_real_data_duplicated_and_single_stores():
    d = load_spec_data(ROOT)
    rows = spec_rows(["usn_mk54_air"], option_list(["usn_mk54_air"], d), d)
    assert [r.source for r in rows] == ["Euromod - Main Pack", "US Naval Aviation",
                                        "Euromod-South Korea Navy"]
    assert {r.marker for r in rows} == {"✓ 15 aircraft (copy unconfirmed)"}
    for store, source in (("usn_mk46_5_air", "Euromod - Main Pack"),
                          ("usn_mk46_mod5_air", "Sea Power (base game)")):
        rows = spec_rows([store], option_list([store], d), d)
        assert [(r.source, r.marker) for r in rows] == [(source, "✓ 67 aircraft")]


def test_guidance_key_gets_one_column_wherever_the_comment_lines_put_it():
    cfg = {"s1": [F("m1", "One", [("Guidance", [("Type", "A")]), ("Seeker", [("SeekerFOV", "30")])])],
           "s2": [F("m1", "One", [("Guidance", [("Type", "B")]),
                                  ("Flight profile", [("SeekerFOV", "45"), ("Speed", "2")]),
                                  ("Seeker", [("Range", "9")])])]}
    d = data(cfg)
    opts = option_list(["s1", "s2"], d)
    assert opts == [("Guidance", "Type"), ("Flight profile", "Speed"), ("Seeker", "SeekerFOV"), ("Seeker", "Range")]
    rows = spec_rows(["s1", "s2"], opts, d)
    col = opts.index(("Seeker", "SeekerFOV"))
    assert [r.values[col] for r in rows] == [30, 45]
    assert [r.values[opts.index(("Seeker", "Range"))] for r in rows] == [None, 9]


def test_same_key_in_two_ini_sections_keeps_one_column_each():
    cfg = {"s": [F("m1", "One", [("General", [("Mass", "1")]), ("Warhead", [("Mass", "2")])])]}
    d = data(cfg)
    opts = option_list(["s"], d)
    assert opts == [("General", "Mass"), ("Warhead", "Mass")]
    assert spec_rows(["s"], opts, d)[0].values == (1, 2)


def test_alias_override_of_a_guidance_key_wins_across_comment_groups():
    cfg = {"t": [F("base", "Sea Power (base game)", [("Seeker", [("SeekerFOV", "30")])])],
           "a": [F("m1", "One", [("Flight profile", [("SeekerFOV", "45")])], alias="t")]}
    d = data(cfg)
    opts = option_list(["a"], d)
    assert [k for _g, k in opts] == ["SeekerFOV"]
    assert spec_rows(["a"], opts, d)[0].values == (45,)


def test_out_of_range_active_list_is_an_error():
    import pytest

    cfg = {"s": [F("m1", "One", [("General", [("Mass", "1")])])]}
    d = data(cfg, active=3)
    with pytest.raises(ValueError, match="active_list"):
        spec_rows(["s"], [("General", "Mass")], d)
