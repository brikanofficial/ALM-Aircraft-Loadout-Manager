"""2.0.4: researched sonobuoy lists (alm2/buoyres.py, research/buoys/buoy_research.json). Buoys are tied to the airframe with
no end of life: an airframe may use the buoys certified, tested, designed or proposed for it (modernization programs
included) from the year it could first use them, never before the buoy existed. Only sourced / user_ai links apply: they add
and date buoys. A stock buoy stays offered unless a sourced `ruled_out` entry rules it out (Brikan, 2026-12-11: keep). A
nation's own version of a buoy is used for its aircraft; a straight copy (same buoy fields) gives way to the producing
nation's store (Brikan: "just use the primary nation that built it version, keep it simple")."""
import copy
import unittest

from alm2 import buoyres

RESEARCH = {"catalog": {
    "SSQ-28": {"designation": "AN/SSQ-28", "game_store": None},
    "SSQ-41": {"designation": "AN/SSQ-41", "game_store": "usn_ssq-41"},
    "SSQ-47": {"designation": "AN/SSQ-47", "game_store": "usn_ssq-47"},
    "SSQ-53": {"designation": "AN/SSQ-53", "game_store": "usn_ssq-53"},
    "SSQ-801": {"designation": "SSQ-801", "game_store": "ran_ssq-801"},
    "SSQ-75": {"designation": "AN/SSQ-75", "game_store": "usn_ssq-75", "first_test_year": 1993, "service_year": None},
    "SSQ-801A": {"designation": "SSQ-801A", "game_store": "ran_ssq-801a", "alm_store": "alm_ssq-801"}},
    "airframes": {
    "x": {"buoys": [
        {"key": "SSQ-28", "designation": "AN/SSQ-28", "basis": "certified", "from": 1962, "status": "sourced", "source": "u1"},
        {"key": "SSQ-41", "designation": "AN/SSQ-41", "basis": "certified", "from": 1962, "status": "sourced", "source": "u2"},
        {"key": "SSQ-47", "designation": "AN/SSQ-47", "basis": "modernization", "from": 1972, "status": "ai_lead", "source": "u3"},
        {"key": "SSQ-53", "designation": "AN/SSQ-53", "basis": "modernization", "from": 1970, "status": "user_ai", "source": "u4"},
        {"key": "SSQ-801", "designation": "SSQ-801", "basis": "tested", "from": 1985, "status": "sourced", "source": "u5"}]},
    "only_leads": {"buoys": [{"key": "SSQ-41", "from": 1965, "status": "ai_lead", "source": "u6"}]},
    "late": {"buoys": [{"key": "SSQ-75", "designation": "AN/SSQ-75", "basis": "proposed", "from": 1985, "status": "sourced", "source": "u9"}]},
    "ruled": {"buoys": [], "ruled_out": [{"buoys": ["SSQ-47"], "why": "no active processor", "status": "sourced", "source": "u7"}]},
    "ruled_all": {"buoys": [], "ruled_out": [{"buoys": "all", "why": "transport version: no sensor station", "status": "sourced", "source": "u8"}]},
    "ruled_lead": {"buoys": [], "ruled_out": [{"buoys": "all", "why": "a guess", "status": "ai_lead", "source": "u10"}]},
    "uk": {"buoys": [{"key": "SSQ-801A", "designation": "SSQ-801A", "basis": "certified", "from": 1985, "status": "sourced", "source": "u12"}]},
    "es": {"buoys": [{"key": "SSQ-53", "designation": "AN/SSQ-53", "basis": "certified", "from": 1988, "status": "sourced", "source": "u11"}]}}}
STORES = {"usn_ssq-41": {"layer": "base", "mass": 9.5}, "usn_ssq-47": {"layer": "base", "mass": 16.3},
          "usn_ssq-53": {"layer": "workshop:3629144864", "mass": 9.5, "buoy": {"sonar": "s53", "transmitter_range": "30"}},
          "ran_ssq-801": {"layer": "workshop:999", "mass": 5.0}, "usn_ssq-75": {"layer": "workshop:3629144864", "mass": 12.0},
          "spa_ssq-53": {"layer": "workshop:777", "mass": 9.5, "buoy": {"sonar": "s53es", "transmitter_range": "100"}},
          "rng_ssq-53": {"layer": "workshop:779", "mass": 9.5, "buoy": {"sonar": "s53", "transmitter_range": "100"}},
          "cpy_ssq-53": {"layer": "workshop:778", "mass": 9.5, "buoy": {"sonar": "s53", "transmitter_range": "30"}},
          "ran_ssq-801a": {"layer": "workshop:999", "mass": 5.0}, "alm_ssq-801": {"layer": "local:ALM additions", "mass": 12.6}}
YEARS = {"usn_ssq-41": 1965, "usn_ssq-47": 1968, "usn_ssq-53": 1972, "ran_ssq-801": 0, "usn_ssq-75": 0, "spa_ssq-53": 1972,
         "cpy_ssq-53": 1972, "rng_ssq-53": 1972, "ran_ssq-801a": 0, "alm_ssq-801": 1980}
STOCK = {"capacity": 32, "types": [
    {"store": "usn_ssq-41", "from": 0, "until": 0, "unit_mass_kg": 9.5, "store_year": 1965, "icon": "i41"},
    {"store": "usn_ssq-47", "from": 0, "until": 1979, "unit_mass_kg": 16.3, "store_year": 1968, "icon": "i47"}]}


def run(name, layer="base", stock=None):
    b, notes = copy.deepcopy(stock or STOCK), []
    buoyres.apply(name, layer, b, STORES, lambda s: YEARS.get(s, 0), lambda s, y: "icon:" + s, notes, research=RESEARCH)
    return {t["store"]: t for t in b["types"]}, notes, b


class BuoyResearchTests(unittest.TestCase):
    def test_no_end_of_life_for_every_airframe(self):
        for name in ("x", "only_leads", "not_researched"):
            types, _, _ = run(name)
            self.assertTrue(all(t["until"] == 0 for t in types.values()), name)

    def test_applied_link_dates_the_type_never_before_the_buoy(self):
        types, _, _ = run("x")
        self.assertEqual((types["usn_ssq-41"]["from"], types["usn_ssq-41"].get("withdrawn", False)), (1965, False))
        self.assertTrue(types["usn_ssq-41"]["researched"])

    def test_researched_store_not_in_stock_is_added(self):
        types, _, b = run("x")
        t = types["usn_ssq-53"]
        self.assertEqual((t["from"], t["unit_mass_kg"], t["store_year"], t["icon"], t["until"]), (1972, 9.5, 1972, "icon:usn_ssq-53", 0))
        self.assertEqual([t["store"] for t in b["types"]], sorted(types))

    def test_stock_type_off_the_list_stays_offered(self):
        types, _, _ = run("x")
        self.assertEqual((types["usn_ssq-47"].get("withdrawn", False), types["usn_ssq-47"]["from"]), (False, 0))

    def test_ruled_out_buoy_is_withdrawn(self):
        types, notes, _ = run("ruled")
        self.assertEqual((types["usn_ssq-47"].get("withdrawn"), types["usn_ssq-41"].get("withdrawn", False)), (True, False))
        self.assertTrue(any(n["kind"] == "buoy_ruled_out" and "no active processor" in n["detail"] for n in notes))

    def test_ruled_out_all_withdraws_every_stock_buoy(self):
        types, _, _ = run("ruled_all")
        self.assertTrue(all(t.get("withdrawn") for t in types.values()))

    def test_ruled_out_lead_is_recorded_only(self):
        types, notes, _ = run("ruled_lead")
        self.assertFalse(any(t.get("withdrawn") for t in types.values()))
        self.assertTrue(any(n["kind"] == "buoy_research_recorded" and "a guess" in n["detail"] for n in notes))

    def test_nation_version_that_differs_is_used(self):
        stock = {"capacity": 32, "types": [{"store": "spa_ssq-53", "from": 0, "until": 0, "unit_mass_kg": 9.5, "store_year": 1972, "icon": "i"}]}
        types, _, _ = run("es", layer="workshop:777", stock=stock)
        self.assertEqual(sorted(types), ["spa_ssq-53"])
        self.assertEqual((types["spa_ssq-53"]["from"], types["spa_ssq-53"]["researched"]), (1988, True))

    def test_straight_copy_gives_way_to_the_primary_store(self):
        stock = {"capacity": 32, "types": [{"store": "cpy_ssq-53", "from": 0, "until": 0, "unit_mass_kg": 9.5, "store_year": 1972, "icon": "i"}]}
        types, notes, _ = run("es", layer="workshop:778", stock=stock)
        self.assertEqual((types["usn_ssq-53"]["from"], types["cpy_ssq-53"].get("withdrawn"), types["cpy_ssq-53"].get("same_as")),
                         (1988, True, "usn_ssq-53"))
        self.assertTrue(any(n["kind"] == "buoy_straight_copy" and "cpy_ssq-53" in n["detail"] for n in notes))

    def test_alm_store_stands_in_when_the_primary_store_is_not_available(self):
        types, notes, _ = run("uk")                         # ran_ssq-801a is in a mod this aircraft does not require
        self.assertEqual((types["alm_ssq-801"]["from"], types["alm_ssq-801"]["researched"]), (1985, True))
        self.assertFalse(any(n["kind"] == "buoy_no_store" for n in notes))
        types, _, _ = run("uk", layer="workshop:999")       # the mod's own aircraft keep the primary store
        self.assertEqual(sorted(t for t in types if "801" in t), ["ran_ssq-801a"])

    def test_transmitter_range_alone_does_not_make_an_own_version(self):
        # Brikan 2026-12-11: the Spanish SSQ-53/62 differ from the US files only by a 100 nmi range - "just reuse the US files"
        stock = {"capacity": 32, "types": [{"store": "rng_ssq-53", "from": 0, "until": 0, "unit_mass_kg": 9.5, "store_year": 1972, "icon": "i"}]}
        types, notes, _ = run("es", layer="workshop:779", stock=stock)
        self.assertEqual((types["usn_ssq-53"]["from"], types["rng_ssq-53"].get("withdrawn"), types["rng_ssq-53"].get("same_as")),
                         (1988, True, "usn_ssq-53"))
        self.assertTrue(any(n["kind"] == "buoy_straight_copy" for n in notes))

    def test_straight_copy_is_swapped_without_research_too(self):
        stock = {"capacity": 32, "types": [{"store": "cpy_ssq-53", "from": 0, "until": 0, "unit_mass_kg": 9.5, "store_year": 1972, "icon": "i"}]}
        types, _, _ = run("not_researched", layer="workshop:778", stock=stock)
        self.assertEqual((types["cpy_ssq-53"].get("withdrawn"), types["cpy_ssq-53"].get("same_as")), (True, "usn_ssq-53"))
        t = types["usn_ssq-53"]
        self.assertEqual((t["from"], t["store_year"], t["unit_mass_kg"], t.get("withdrawn", False), t.get("researched", False)),
                         (0, 1972, 9.5, False, False))

    def test_buoy_is_never_dated_before_it_existed(self):
        types, _, _ = run("late")
        self.assertEqual(types["usn_ssq-75"]["from"], 1993)

    def test_missing_or_foreign_store_is_a_note(self):
        _, notes, _ = run("x")
        nostore = [n["detail"] for n in notes if n["kind"] == "buoy_no_store"]
        self.assertEqual(len(nostore), 2)
        self.assertTrue(any("AN/SSQ-28" in d for d in nostore) and any("SSQ-801" in d for d in nostore))
        self.assertTrue(any(n["kind"] == "buoy_research_recorded" and "AN/SSQ-47" in n["detail"] for n in notes))

    def test_own_layer_store_is_usable(self):
        types, notes, _ = run("x", layer="workshop:999")
        self.assertIn("ran_ssq-801", types)
        self.assertEqual(types["ran_ssq-801"]["from"], 1985)

    def test_year_of_may_return_year_and_source(self):
        b, notes = copy.deepcopy(STOCK), []                  # alm2.dates.Dates.year -> (year, source)
        buoyres.apply("x", "base", b, STORES, lambda s: (YEARS.get(s, 0), "base"), lambda s, y: "icon:" + s, notes, research=RESEARCH)
        types = {t["store"]: t for t in b["types"]}
        self.assertEqual((types["usn_ssq-41"]["from"], types["usn_ssq-53"]["store_year"]), (1965, 1972))

    def test_airframe_with_only_leads_keeps_stock(self):
        types, notes, _ = run("only_leads")
        self.assertFalse(any(t.get("withdrawn") for t in types.values()))
        self.assertEqual(types["usn_ssq-41"]["from"], 0)
        self.assertTrue(any(n["kind"] == "buoy_research_recorded" for n in notes))



HAND = {"catalog": {
    "SSQ-53D": {"designation": "AN/SSQ-53D", "game_store": "usn_ssq-53d", "service_year": 1989},
    "KAN/SSQ-53D": {"designation": "KAN/SSQ-53D", "game_store": "alm_kan-ssq-53d", "service_year": 2015}},
    "airframes": {
    "kr_p3": {"buoys": [{"key": "SSQ-53D", "designation": "AN/SSQ-53D", "basis": "certified", "from": 1995, "status": "user_ai", "source": "h1"}],
              "own_equivalents": [{"buoys": {"SSQ-53D": "KAN/SSQ-53D"}, "hand_over": True, "why": "Korea's licence-built copy",
                                   "status": "user_ai", "source": "h2"}]}}}
HAND_STORES = {"usn_ssq-53d": {"layer": "workshop:3629144864", "mass": 9.5}, "alm_kan-ssq-53d": {"layer": "local:ALM additions", "mass": 9.5}}
HAND_YEARS = {"usn_ssq-53d": 0, "alm_kan-ssq-53d": 2015}


class HandOverTests(unittest.TestCase):
    """Brikan 2026-12-11: the ROK P-3C uses the US SSQ-53D from 1995 until Korea's own KAN/SSQ-53D takes over in 2015."""

    def run_hand(self):
        b, notes = {"capacity": 25, "types": []}, []
        buoyres.apply("kr_p3", "workshop:1", b, HAND_STORES, lambda s: HAND_YEARS.get(s, 0), lambda s, y: "icon:" + s, notes, research=HAND)
        return {t["store"]: t for t in b["types"]}, notes

    def test_foreign_buoy_stays_until_the_own_copy_takes_over(self):
        t, notes = self.run_hand()
        us = t["usn_ssq-53d"]
        self.assertFalse(us.get("withdrawn", False))
        self.assertEqual((us["from"], us["replaced_from"], us["replaced_by"]), (1995, 2015, "alm_kan-ssq-53d"))
        self.assertEqual(us["until"], 0)                                   # the 2.0.4 rule: no end of life, the hand-over is its own field
        self.assertEqual(t["alm_kan-ssq-53d"]["from"], 2015)
        self.assertTrue(any(n["kind"] == "buoy_own_equivalent" and "hands over" in n["detail"] for n in notes))

    def test_without_hand_over_the_foreign_buoy_is_withdrawn(self):
        r = copy.deepcopy(HAND); del r["airframes"]["kr_p3"]["own_equivalents"][0]["hand_over"]
        b, notes = {"capacity": 25, "types": []}, []
        buoyres.apply("kr_p3", "workshop:1", b, HAND_STORES, lambda s: HAND_YEARS.get(s, 0), lambda s, y: "icon:" + s, notes, research=r)
        t = {x["store"]: x for x in b["types"]}
        self.assertTrue(t["usn_ssq-53d"]["withdrawn"])
        self.assertNotIn("replaced_from", t["usn_ssq-53d"])

if __name__ == "__main__":
    unittest.main()

# 2.0.4 (Brikan, 2026-12-11): a nation with its own copy of a foreign buoy uses it - "no need to have those particular US
# buoys available to the Japanese when they have their own". `own_equivalents` maps a foreign catalog key to the own one.
OWN = {"catalog": {
    "SSQ-53": {"designation": "AN/SSQ-53", "game_store": "usn_ssq-53"},
    "SSQ-53F": {"designation": "AN/SSQ-53F", "game_store": "usn_ssq-53f"},
    "HQS-13B": {"designation": "HQS-13B", "game_store": "alm_hqs-13b", "service_year": 1986},
    "HQS-13F": {"designation": "HQS-13F", "game_store": "alm_hqs-13f", "service_year": 2006}},
    "airframes": {
    "jp_k": {"buoys": [], "own_equivalents": [{"buoys": {"SSQ-53F": "HQS-13F"}, "why": "Japan has its own HQS-13F", "status": "user_ai", "source": "o1"}]},
    "jp_j": {"buoys": [{"key": "SSQ-53", "designation": "AN/SSQ-53", "basis": "certified", "from": 1991, "status": "sourced", "source": "o2"}],
             "own_equivalents": [{"buoys": {"SSQ-53": "HQS-13B"}, "why": "Japan has its own HQS-13B", "status": "user_ai", "source": "o3"}]},
    "jp_both": {"buoys": [{"key": "HQS-13F", "designation": "HQS-13F", "basis": "certified", "from": 2010, "status": "sourced", "source": "o4"}],
                "own_equivalents": [{"buoys": {"SSQ-53F": "HQS-13F"}, "why": "own copy", "status": "user_ai", "source": "o5"}]},
    "jp_lead": {"buoys": [], "own_equivalents": [{"buoys": {"SSQ-53F": "HQS-13F"}, "why": "a guess", "status": "ai_lead", "source": "o6"}]}}}
OWN_STORES = {"usn_ssq-53": {"layer": "base", "mass": 9.5}, "usn_ssq-53f": {"layer": "workshop:3629144864", "mass": 9.5},
              "alm_hqs-13b": {"layer": "local:ALM additions", "mass": 9.5}, "alm_hqs-13f": {"layer": "local:ALM additions", "mass": 9.5}}
OWN_YEARS = {"usn_ssq-53": 1972, "usn_ssq-53f": 0, "alm_hqs-13b": 1986, "alm_hqs-13f": 2006}
OWN_STOCK = {"capacity": 25, "types": [{"store": "usn_ssq-53f", "from": 0, "until": 0, "unit_mass_kg": 9.5, "store_year": 0, "icon": "i53f"}]}


def run_own(name):
    b, notes = copy.deepcopy(OWN_STOCK), []
    buoyres.apply(name, "workshop:1", b, OWN_STORES, lambda s: OWN_YEARS.get(s, 0), lambda s, y: "icon:" + s, notes, research=OWN)
    return {t["store"]: t for t in b["types"]}, notes


class OwnEquivalentTests(unittest.TestCase):
    def test_stock_foreign_buoy_gives_way_to_the_nations_own_copy(self):
        t, notes = run_own("jp_k")
        self.assertTrue(t["usn_ssq-53f"]["withdrawn"])
        self.assertEqual(t["usn_ssq-53f"]["same_as"], "alm_hqs-13f")      # stock presets load as the own copy
        self.assertEqual(t["alm_hqs-13f"]["from"], 2006)                   # never before the own buoy existed
        self.assertTrue(any(n["kind"] == "buoy_own_equivalent" and "alm_hqs-13f" in n["detail"] for n in notes))

    def test_researched_foreign_buoy_gives_way_with_the_links_date(self):
        t, _ = run_own("jp_j")
        self.assertTrue(t["usn_ssq-53"]["withdrawn"])
        self.assertEqual(t["usn_ssq-53"]["same_as"], "alm_hqs-13b")
        self.assertEqual(t["alm_hqs-13b"]["from"], 1991)

    def test_own_copy_keeps_the_earlier_of_its_dates(self):
        t, _ = run_own("jp_both")
        self.assertEqual(t["alm_hqs-13f"]["from"], 2006)

    def test_own_equivalent_lead_is_recorded_only(self):
        t, notes = run_own("jp_lead")
        self.assertFalse(t["usn_ssq-53f"].get("withdrawn", False))
        self.assertNotIn("alm_hqs-13f", t)
        self.assertTrue(any(n["kind"] == "buoy_research_recorded" and "own equivalents" in n["detail"] for n in notes))
