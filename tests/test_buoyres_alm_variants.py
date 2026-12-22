"""ALM's own sonobuoy copies (Brikan 2026-12-11): every carried stock or Euromod buoy store has an ALM copy that replaces it
in the Custom editor (the stock type is withdrawn without same_as, so stock premade loadouts keep loading the original), and an
aircraft that carries a buoy family gets the family's variants its nation used, from the variant in use when the aircraft
started using the family, each from its own year (IOC, else FOC). No end of life."""
import copy
import unittest

from alm2 import buoyres

C = {
    "SSQ-53": {"designation": "AN/SSQ-53", "nation": "US", "game_store": "alm_ssq-53", "alm_copy": "alm_ssq-53",
               "family": "SSQ-53", "order": 1, "service_year": 1968},
    "SSQ-53A": {"designation": "AN/SSQ-53A", "nation": "US", "game_store": "alm_ssq-53a", "alm_copy": "alm_ssq-53a",
                "replaces": ["usn_ssq-53"], "family": "SSQ-53", "order": 2, "service_year": 1974},
    "SSQ-53B": {"designation": "AN/SSQ-53B", "nation": "US", "game_store": "alm_ssq-53b", "alm_copy": "alm_ssq-53b",
                "replaces": ["usn_ssq-53b"], "family": "SSQ-53", "order": 3, "service_year": 1981,
                "operators": [{"nation": "Canada", "from": 1984}]},
    "SSQ-53D": {"designation": "AN/SSQ-53D", "nation": "US", "game_store": "alm_ssq-53d", "alm_copy": "alm_ssq-53d",
                "replaces": ["usn_ssq-53d"], "family": "SSQ-53", "order": 4, "service_year": 1989},
    "RGB-1": {"designation": "RGB-1", "nation": "USSR", "game_store": "alm_rgb-1", "alm_copy": "alm_rgb-1",
              "replaces": ["wp_rgb-1"], "family": "RGB-1", "order": 1, "service_year": 1969},
    "RGB-1A": {"designation": "RGB-1A", "nation": "USSR", "game_store": "alm_rgb-1a", "alm_copy": "alm_rgb-1a",
               "family": "RGB-1", "order": 2, "service_year": 1980},
}
C.update({
    "SSQ-62E": {"designation": "AN/SSQ-62E", "nation": "US", "game_store": "alm_ssq-62e", "alm_copy": "alm_ssq-62e",
                "replaces": ["usn_ssq-62e"], "family": "SSQ-62", "order": 6, "service_year": 1999},
    "HQS-12": {"designation": "HQS-12", "nation": "Japan", "game_store": "alm_hqs-12", "alm_copy": "alm_hqs-12",
               "family": "HQS-12", "order": 1, "service_year": 1982}})
for i, (k, y) in enumerate((("HQS-33", 1985), ("HQS-33B", 1999), ("HQS-33C", 2003), ("HQS-33D", 2009)), 1):
    C[k] = {"designation": k, "nation": "Japan", "game_store": "alm_" + k.lower(), "alm_copy": "alm_" + k.lower(),
            "family": "HQS-33", "order": i, "service_year": y}
RESEARCH = {"catalog": C, "airframes": {
    "jmsdf_k": {"buoys": [], "own_equivalents": [{"buoys": {"SSQ-62E": "HQS-33C"}, "from": 2005, "status": "user_ai",
                                                   "source": "Brikan"}]},
    "jmsdf_h": {"buoys": [], "own_equivalents": [{"buoys": {"SSQ-53A": "HQS-12"}, "hand_over": True, "from": 1983,
                                                   "status": "user_ai", "source": "Brikan"}]},
    "usn_y": {"buoys": [{"key": "SSQ-53", "from": 1985, "status": "sourced", "source": "s"}]},
    "usn_z": {"service_from": 1990, "buoys": []},
    "wp_tu3": {"buoys": [{"key": "RGB-1A", "from": 1980, "status": "user_ai", "source": "airwar"},
                         {"key": "RGB-1", "from": 1980, "status": "sourced", "source": "old"}],
               "ruled_out": [{"buoys": ["RGB-1"], "why": "no source", "status": "user_ai", "source": "Brikan"}]},
    "wp_tu2": {"buoys": [{"key": "RGB-1A", "from": 1980, "status": "user_ai", "source": "airwar"}],
               "ruled_out": [{"buoys": ["RGB-1"], "why": "no source", "status": "user_ai", "source": "Brikan"}]},
    "rcaf_x": {"operator": "RCAF", "buoys": []},
    "wp_tu": {"operator": "Soviet Naval Aviation", "buoys": [],
              "ruled_out": [{"buoys": ["RGB-1"], "why": "no source", "status": "user_ai", "source": "Brikan"}]}}}
ALM = "local:ALM additions"
STORES = {"usn_ssq-53": {"layer": "base", "mass": 9.5}, "usn_ssq-53b": {"layer": "workshop:3629144864", "mass": 9.5},
          "alm_ssq-53": {"layer": ALM, "mass": 9.5}, "alm_ssq-53a": {"layer": ALM, "mass": 9.5},
          "alm_ssq-53b": {"layer": ALM, "mass": 9.5}, "alm_ssq-53d": {"layer": ALM, "mass": 9.5},
          "wp_rgb-1": {"layer": "base", "mass": 14}, "alm_rgb-1": {"layer": ALM, "mass": 14},
          "alm_rgb-1a": {"layer": ALM, "mass": 15}, "usn_ssq-62e": {"layer": "workshop:3629144864", "mass": 16.3},
          "alm_ssq-62e": {"layer": ALM, "mass": 16.3}, "alm_hqs-12": {"layer": ALM, "mass": 10},
          "alm_hqs-33": {"layer": ALM, "mass": 16.3}, "alm_hqs-33b": {"layer": ALM, "mass": 16.3},
          "alm_hqs-33c": {"layer": ALM, "mass": 16.3}, "alm_hqs-33d": {"layer": ALM, "mass": 16.3}}
YEARS = {"usn_ssq-53": 1980, "usn_ssq-53b": 0, "alm_ssq-53": 1968, "alm_ssq-53a": 1974, "alm_ssq-53b": 1981,
         "alm_ssq-53d": 1989, "wp_rgb-1": 1969, "alm_rgb-1": 1969, "alm_rgb-1a": 1980, "usn_ssq-62e": 0,
         "alm_ssq-62e": 1999, "alm_hqs-12": 1982, "alm_hqs-33": 1985, "alm_hqs-33b": 1999, "alm_hqs-33c": 2003,
         "alm_hqs-33d": 2009}


def stock(*types):
    return {"capacity": 32, "types": [{"store": s, "from": f, "until": 0, "unit_mass_kg": STORES[s]["mass"],
                                        "store_year": YEARS[s], "icon": "i"} for s, f in types]}


def run(name, b):
    b, notes = copy.deepcopy(b), []
    buoyres.apply(name, "base", b, STORES, lambda s: YEARS.get(s, 0), lambda s, y: "icon:" + s, notes, research=RESEARCH)
    return {t["store"]: t for t in b["types"]}, notes


class AlmVariantTests(unittest.TestCase):
    def test_stock_store_withdrawn_without_same_as_and_copy_offered(self):
        types, notes = run("ara_x", stock(("usn_ssq-53", 0)))
        self.assertTrue(types["usn_ssq-53"]["withdrawn"])
        self.assertNotIn("same_as", types["usn_ssq-53"])
        self.assertEqual(types["alm_ssq-53a"]["from"], 1974)
        self.assertEqual(types["alm_ssq-53a"].get("copy_of"), "usn_ssq-53")
        self.assertTrue(any(n.get("kind") == "buoy_alm_copy" for n in notes if isinstance(n, dict)) or
                        any("buoy_alm_copy" in str(n) for n in notes))

    def test_foreign_nation_gets_only_the_like_for_like_copy(self):
        types, _ = run("ara_x", stock(("usn_ssq-53", 0)))
        self.assertEqual(sorted(k for k, t in types.items() if not t.get("withdrawn")), ["alm_ssq-53a"])

    def test_producer_nation_gets_the_family_from_the_variant_in_use_when_it_started(self):
        types, _ = run("usn_x", stock(("usn_ssq-53", 1972)))
        got = {k: t["from"] for k, t in types.items() if not t.get("withdrawn")}
        self.assertEqual(got, {"alm_ssq-53": 1972, "alm_ssq-53a": 1974, "alm_ssq-53b": 1981, "alm_ssq-53d": 1989})

    def test_whole_timeline_starts_at_the_first_variant(self):
        types, _ = run("usn_x", stock(("usn_ssq-53", 0)))
        got = {k: t["from"] for k, t in types.items() if not t.get("withdrawn")}
        self.assertEqual(got, {"alm_ssq-53": 1968, "alm_ssq-53a": 1974, "alm_ssq-53b": 1981, "alm_ssq-53d": 1989})

    def test_late_starter_skips_variants_already_superseded(self):
        types, _ = run("usn_x", stock(("usn_ssq-53b", 1990)))
        got = {k: t["from"] for k, t in types.items() if not t.get("withdrawn")}
        self.assertEqual(got, {"alm_ssq-53b": 1990, "alm_ssq-53d": 1990})

    def test_operator_nation_gets_only_the_variants_it_used(self):
        types, _ = run("rcaf_x", stock(("usn_ssq-53b", 1985)))
        got = {k: t["from"] for k, t in types.items() if not t.get("withdrawn")}
        self.assertEqual(got, {"alm_ssq-53b": 1985})

    def test_ruled_out_stock_store_is_not_brought_back(self):
        types, _ = run("wp_tu", stock(("wp_rgb-1", 1980)))
        self.assertTrue(types["wp_rgb-1"]["withdrawn"])
        self.assertFalse(any(k.startswith("alm_rgb-1") and not t.get("withdrawn") for k, t in types.items()))

    def test_family_line_skips_a_ruled_out_variant(self):
        types, _ = run("wp_tu2", stock(("wp_rgb-1", 1980)))
        live = {k: t["from"] for k, t in types.items() if not t.get("withdrawn")}
        self.assertEqual(live, {"alm_rgb-1a": 1980})

    def test_own_equivalent_with_its_own_year_starts_the_line_there(self):
        types, _ = run("jmsdf_k", stock(("usn_ssq-62e", 0)))
        self.assertEqual(types["usn_ssq-62e"].get("same_as"), "alm_hqs-33c")
        live = {k: t["from"] for k, t in types.items() if not t.get("withdrawn")}
        self.assertEqual(live, {"alm_hqs-33c": 2005, "alm_hqs-33d": 2009})

    def test_hand_over_moves_to_the_copy(self):
        types, _ = run("jmsdf_h", stock(("usn_ssq-53", 0)))
        c = types["alm_ssq-53a"]
        self.assertEqual((c.get("replaced_from"), c.get("replaced_by"), c.get("copy_of")), (1983, "alm_hqs-12", "usn_ssq-53"))
        self.assertEqual(types["alm_hqs-12"]["from"], 1983)

    def test_ruled_out_key_beats_a_link_and_the_family_line(self):
        types, notes = run("wp_tu3", stock())
        live = {k: t["from"] for k, t in types.items() if not t.get("withdrawn")}
        self.assertEqual(live, {"alm_rgb-1a": 1980})
        self.assertTrue(any("link not applied" in str(n) for n in notes))

    def test_operator_gets_a_variant_from_its_own_first_year(self):
        types, _ = run("rcaf_x", stock(("usn_ssq-53", 1980)))
        live = {k: t["from"] for k, t in types.items() if not t.get("withdrawn")}
        self.assertEqual(live, {"alm_ssq-53a": 1980, "alm_ssq-53b": 1984})

    def test_linked_only_variant_is_not_added_by_the_family_line(self):
        C["SSQ-53D"]["linked_only"] = True
        try:
            types, _ = run("usn_x", stock(("usn_ssq-53", 0)))
        finally:
            del C["SSQ-53D"]["linked_only"]
        self.assertNotIn("alm_ssq-53d", types)

    def test_link_to_the_family_name_takes_the_variant_of_its_year(self):
        types, notes = run("usn_y", stock())
        live = {k: t["from"] for k, t in types.items() if not t.get("withdrawn")}
        self.assertEqual(live, {"alm_ssq-53b": 1985, "alm_ssq-53d": 1989})
        self.assertTrue(any("names the family" in str(n) for n in notes))

    def test_generic_stock_store_becomes_the_variant_of_the_service_start(self):
        types, _ = run("usn_z", stock(("usn_ssq-53", 0)))
        live = {k: t["from"] for k, t in types.items() if not t.get("withdrawn")}
        self.assertEqual(live, {"alm_ssq-53d": 1990})
        self.assertEqual(types["alm_ssq-53d"].get("copy_of"), "usn_ssq-53")

    def test_special_variant_is_never_the_stand_in(self):
        C["SSQ-53D"]["special"] = True
        try:
            types, _ = run("usn_z", stock(("usn_ssq-53", 0)))
        finally:
            del C["SSQ-53D"]["special"]
        self.assertEqual(types["alm_ssq-53b"].get("copy_of"), "usn_ssq-53")

    def test_no_end_of_life(self):
        types, _ = run("usn_x", stock(("usn_ssq-53", 1972)))
        self.assertTrue(all(t["until"] == 0 for t in types.values()))


if __name__ == "__main__":
    unittest.main()
