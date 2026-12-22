"""TASK_366: per-station loading charts (research/charts/*.json, FORMAT.md 3f) - schema, same_as, missing / partial group files, ai_lead
ignored, the station capacity C (a heavier certified load raises it), chart first (a chart count beats the weight-based count), no US
rack standing in for a national 'other' chart rack, and the generated sheets against their charts."""
import json
import os
import shutil
import tempfile
import unittest

from alm2 import charts, config, rackrules
from alm2 import counts as C
from tests import test_counts as T

ST = os.path.join(config.BUILD, "stations")


def row(family, count, rack="", mass=None, status="sourced", source="https://example.org/chart", store="", rack_mass=None):
    return {"store": store or family, "family": family, "kind": "bomb", "count": count, "rack": rack, "mass_each_kg": mass,
            "rack_mass_kg": rack_mass, "operator_scope": "", "status": status, "source": source, "language": "en", "quote": "",
            "translation": "", "note": ""}


def entry(stations, same_as=None):
    return {"airframe": "", "operator": "", "same_as": same_as, "station_map": {k: k for k in stations}, "stations": stations,
            "searched": [], "summary": ""}


class ChartDir(unittest.TestCase):
    """A temporary research/charts directory (and, where a test needs one, a temporary rack research file)."""
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self._dir, self._path = charts.DIR, rackrules.PATH
        charts.DIR = self.tmp
        charts._cache.clear()

    def tearDown(self):
        charts.DIR, rackrules.PATH = self._dir, self._path
        charts._cache.clear()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, name, data):
        with open(os.path.join(self.tmp, name), "w", encoding="utf-8") as fh:
            fh.write(data if isinstance(data, str) else json.dumps(data))

    def research(self, pylons):
        p = os.path.join(self.tmp, "rack_research.json")
        with open(p, "w", encoding="utf-8") as fh:
            json.dump({"racks": {"SU_MBD3_U2T": {"name": "MBD3-U2T twin bomb beam", "capacity": 2, "max_store_kg": 500}},
                       "aircraft": {"t": {"pylons": pylons}}}, fh)
        rackrules.PATH = p


class LoadTests(ChartDir):
    def test_missing_and_partial_groups(self):
        self.assertEqual(charts.load()["sheets"], {})                      # no group file yet = no data
        self.write("G1_us_built.json", {"t": entry({"W1S1": {"cleared": [row("mk-82", 3, "TER-9/A", 241)]}})})
        self.write("G3_eastern.json", '{"wp_x": {"stations": {"W1S1": {"cleared": [')   # a file still being written
        d = charts.load()
        self.assertEqual(sorted(d["sheets"]), ["t"])
        self.assertTrue(any("G3_eastern.json: unreadable" in p for p in d["problems"]))
        self.assertIsNone(charts.entry("wp_x"))

    def test_schema_rows(self):
        bad = [row("mk-82", None), row("mk-82", 2.5), dict(row("mk-82", 2), status="guess"), row("", 2, store=""),
               row("mk-83", 2, source=""), row("mk-84", 1, mass="heavy")]
        self.write("G1_us_built.json", {"t": entry({"W1S1": {"cleared": bad, "heaviest": {"load_kg": 900, "status": "sourced",
                                                                                         "source": ""}}})})
        d = charts.load()
        rows = d["sheets"]["t"]["stations"]["W1S1"]["cleared"]
        self.assertEqual([(r["family"], r["usable"]) for r in rows], [("mk-83", False), ("mk-84", True)])
        self.assertIsNone(rows[1]["mass_each_kg"])
        self.assertFalse(d["sheets"]["t"]["stations"]["W1S1"]["heaviest"]["usable"])    # sourced without a source: recorded only
        self.assertEqual(len(d["problems"]), 7)

    def test_same_as(self):
        base = {"W1S1": {"cleared": [row("mk-82", 6, "MER-10", 241)]}, "W1S2": {"cleared": [row("mk-82", 6, "MER-10", 241)]}}
        self.write("G1_us_built.json", {"a": entry(base), "b": entry({}, same_as="a"), "c": entry({}, same_as="b"),
                                        "d": entry({"W1S2": {"cleared": [row("mk-83", 2, "TER", 447)]}}, same_as="a"),
                                        "e": entry({}, same_as="nope"), "f": entry({}, same_as="g"), "g": entry({}, same_as="f")})
        d = charts.load()["sheets"]
        self.assertEqual(d["b"]["stations"], d["a"]["stations"])
        self.assertEqual(d["c"]["stations"]["W1S1"]["cleared"][0]["count"], 6)            # chained
        self.assertEqual(d["d"]["stations"]["W1S2"]["cleared"][0]["family"], "mk-83")      # the variant's own station replaces one
        self.assertEqual(d["d"]["stations"]["W1S1"]["cleared"][0]["family"], "mk-82")
        for k in ("e", "f", "g"):
            self.assertEqual(d[k]["stations"], {}, k)                                       # missing target / cycle: no data
        p = charts.load()["problems"]
        self.assertTrue(any("same_as nope" in x for x in p) and any("cycle" in x for x in p))

    def test_ai_lead_is_ignored(self):
        st = {"id": "W1S1", "members": [{"system": 1, "station": 1}], "pair": "", "bay": False, "kind": "pylon",
              "options": [{"id": "empty"}]}
        self.write("G2_european_other.json", {"t": entry({"W1S1": {"cleared": [row("mk-82", 6, "MER", 241, status="ai_lead")],
                                                                    "heaviest": {"load_kg": 3000, "status": "ai_lead", "source": "x"}}})})
        self.assertIsNone(charts.station("t", st))                                         # nothing usable: no chart, no C
        sc = charts.load()["sheets"]["t"]["stations"]["W1S1"]
        self.assertIsNone(charts.family_plan(sc, "mk-82"))
        self.assertIsNone(charts.capacity(sc, st))

    def test_station_lookup_by_game_station_and_mirror(self):
        L = {"id": "W1S1", "members": [{"system": 1, "station": 3}], "pair": "W1S2", "bay": False, "kind": "pylon", "options": []}
        R = {"id": "W1S2", "members": [{"system": 1, "station": 4}], "pair": "W1S1", "bay": False, "kind": "pylon", "options": []}
        B = dict(L, id="W1S9", bay=True, pair="")
        self.write("G1_us_built.json", {"t": entry({"1.3": {"cleared": [row("mk-82", 3, "TER", 241)]}})})
        self.assertIsNotNone(charts.station("t", L, [L, R]))
        self.assertIsNotNone(charts.station("t", R, [L, R]))                               # the mirror's chart
        self.assertIsNone(charts.station("t", B, [B]))                                     # bays are not charted


class RuleTests(unittest.TestCase):
    def test_family_match(self):
        r = lambda f, s="": {"family": f, "store": s}
        self.assertTrue(charts.matches(r("Mk 82"), "mk-82"))
        self.assertTrue(charts.matches(r("FAB-250M-54"), "fab-250"))
        self.assertTrue(charts.matches(r("lau-10"), "usn_lau-10a"))
        self.assertTrue(charts.matches(r("", "Mk 83 LDGP"), "mk-83"))
        self.assertFalse(charts.matches(r("mk-83"), "mk-82"))
        self.assertFalse(charts.matches(r("boz"), "usn_tank_300_a-6"))

    def test_rack_kind(self):
        recs = {"SU_MBD3_U6_68": {"name": "MBD3-U6-68 multiple bomb beam"}, "US_BRU33": {"name": "BRU-33/A VER"},
                "FR_RPK4": {"name": "RPK"}, "US_TER": {"name": "TER"}}
        self.assertEqual(charts.rack_kind("MBD3-U6-68", 6, None, recs), "other")
        self.assertEqual(charts.rack_kind("BRU-33A/A CVER", 2, None, recs), "other")
        self.assertEqual(charts.rack_kind("TER-9/A", 3, None, recs), "TER")
        self.assertEqual(charts.rack_kind("MER-10", 6, None, recs), "MER")
        self.assertEqual(charts.rack_kind("BRU-32 with adapter", 2, None, recs), "other")  # 'adapTER' is no TER
        self.assertEqual(charts.rack_kind("anything", 1, None, recs), "")
        # TASK_370: FR_RPK4 has ALM's own rack model, so the pylon's draw_as stand-in no longer applies; a rack without a model keeps it
        self.assertEqual(charts.rack_kind("RPK4 kangourou", 4, {"draw_as": {"FR_RPK4": "TER"}}, recs), "other")
        recs2 = dict(recs, XX_KANGOUROU={"name": "kangourou (no ALM model)"})
        self.assertEqual(charts.rack_kind("Kangourou", 4, {"draw_as": {"XX_KANGOUROU": "TER"}}, recs2), "TER")

    def test_sourced_rating(self):
        self.assertEqual(charts.sourced_rating({"max_kg": 1134, "status": "sourced"}), 1134)
        self.assertIsNone(charts.sourced_rating({"max_kg": 1500, "max_kg_status": "user_ai"}))  # TASK_365 formula caps: superseded
        self.assertIsNone(charts.sourced_rating({"max_kg": 1300, "max_kg_status": "stock"}))
        self.assertIsNone(charts.sourced_rating({"max_kg": 900, "status": "assumed"}))

    def test_heavier_certified_load_raises_c(self):
        st = {"options": [{"id": "empty"}, {"id": "o", "count": 1, "variants": [{"store": "tank", "mass_kg": 0.0, "fuel_kg": 908.0}]}]}
        sc = {"cleared": [dict(charts._row(row("mk-84", 1, "", 925), "x", []))],
              "heaviest": {"load_kg": 1250.0, "what": "full 370 gal tank", "status": "sourced", "source": "s", "usable": True}}
        cap = charts.capacity(sc, st, None, {"max_kg": 1134, "status": "sourced"})
        self.assertEqual((cap["C"], cap["basis"], cap["stock_kg"], cap["rating_kg"]), (1250.0, "chart", 908.0, 1134))
        sc["heaviest"]["load_kg"] = 1000.0
        self.assertEqual(charts.capacity(sc, st, None, {"max_kg": 1134})["basis"], "rating")
        self.assertEqual(charts.stores_limit(charts.capacity(sc, st, None, None), 100.0), 908.0)   # stock tank (no rack) beats 1000 - 100


def one_station_sheet(chart_rack, single_pair=True):
    """A pylon with ONE stock Mk 82 (no rack) and a mirror without bombs: without the chart only x1 exists here."""
    ac = {"name": "t", "weapon_systems": [{"index": 1, "hardpoint": True, "groups": [], "stations": [
        {"index": 1, "position": [-0.05, -0.01, 0], "rotation": [0, 0, 0], "parent": ""},
        {"index": 2, "position": [0.05, -0.01, 0], "rotation": [0, 0, 0], "parent": ""}]}]}
    left = [T.option(1, 1, "mk82", "", 1, "mk82", 2, rack="")]
    right = [T.option(1, 2, "agm84", "", 1, "agm84", 2, family="agm-84", rack="")]
    fam = [{"family": "mk-82", "default": "mk82", "versions": ["mk82"], "stepper": True, "cap": 2, "options": [left[0]["id"]], "counts": []}]
    sheet = {"stations": [
        {"id": "W1S1", "side": "L", "pair": "W1S2", "bay": False, "kind": "pylon", "carriage": "External", "order": 1,
         "pos_m": [-3.4, -0.672, 0], "members": [{"system": 1, "station": 1}], "options": [{"id": "empty"}] + left, "families": fam},
        {"id": "W1S2", "side": "R", "pair": "W1S1", "bay": False, "kind": "pylon", "carriage": "External", "order": 2,
         "pos_m": [3.4, -0.672, 0], "members": [{"system": 1, "station": 2}], "options": [{"id": "empty"}] + right, "families": []}],
        "parts": [], "geometry": {"airframe": []}, "families": [{"id": "mk-82", "versions": [{"store": "mk82", "unit_mass_kg": 241.0}]}]}
    s = T.stores()
    s["agm84"] = {"name": "agm84", "type": "missile", "mass": 500.0, "round": "", "attachments": [], "layer": "base"}
    return ac, sheet, s


class SolverTests(ChartDir):
    def solver(self, chart_stations, pylons=None):
        self.write("G1_us_built.json", {"t": entry(chart_stations)})
        if pylons is not None:
            self.research(pylons)
        S, sheet = T.a6e_like()
        S.masses = {"mk82": 241.0}
        return S

    def ent(self, rack="MER", rm=0.0):
        return {"_arr": {"rack": rack, "rack_mass_kg": rm}, "offered": True, "geometry": {"status": "ok", "failed": []}}

    def weigh(self, S, n):
        st = S.by_id["W1S1"]
        fam = st["families"][0]
        e = self.ent()
        S._weight(st, fam, n, e, False, S.allowed_for(st, fam))
        return e

    def test_chart_beats_weight(self):
        S = self.solver({"W1S1": {"cleared": [row("mk-82", 4, "MER-10", 241)]}}, {"W1S1": {"racks": None, "max_kg": 500}})
        self.assertTrue(self.weigh(S, 4)["offered"])                    # 4 x 241 kg over the 500 kg rating: the chart count wins
        self.assertIn({"station": "W1S1", "family": "mk-82", "count": 4, "rack": "MER-10"}, S.chart_report["chart_counts"])
        e = self.weigh(S, 5)                                           # above the chart count: weight-based from C (964 kg chart load)
        self.assertFalse(e["offered"])
        self.assertEqual(e["geometry"]["failed"][-1]["source"], "chart")

    def test_heavier_certified_load_raises_the_count(self):
        pyl = {"W1S1": {"racks": None, "max_kg": 1000}}
        S = self.solver({"W1S1": {"cleared": [row("mk-84", 1, "", 925)],
                                  "heaviest": {"load_kg": 1500, "what": "6 x Mk 82 on MER", "status": "sourced", "source": "s"}}}, pyl)
        self.assertTrue(self.weigh(S, 6)["offered"])                    # 1,446 kg: over the 1,000 kg rating, under C = 1,500
        S.cap_c = {}                                                    # without the chart: the rating decides
        self.assertFalse(self.weigh(S, 6)["offered"])

    def test_ai_lead_drives_nothing(self):
        S = self.solver({"W1S1": {"cleared": [row("mk-82", 6, "MER", 241, status="ai_lead")],
                                  "heaviest": {"load_kg": 3000, "status": "ai_lead", "source": "x"}}}, {"W1S1": {"racks": None, "max_kg": 500}})
        self.assertIsNone(S.charts["W1S1"])
        self.assertFalse(self.weigh(S, 4)["offered"])                   # the rating alone

    def test_chart_rack_is_allowed_and_drawn(self):
        S = self.solver({"W1S1": {"cleared": [row("mk-82", 3, "TER-9/A", 241)]}}, {"W1S1": {"racks": [], "max_kg": None}})
        st, fam = S.by_id["W1S1"], S.by_id["W1S1"]["families"][0]
        self.assertEqual(S.allowed.get("W1S1"), {})                    # research: one store only
        self.assertEqual(S.allowed_for(st, fam)["TER"]["capacity"], 3)  # the chart's TER for this family
        c3 = S.candidates(st, fam, 3)
        self.assertTrue(c3 and c3[0]["rack"] == "TER", [a["rack"] for a in c3])

    def test_national_rack_gets_no_us_stand_in(self):
        ac, sheet, s = one_station_sheet("MBD3-U2T")
        self.write("G3_eastern.json", {"t": entry({"W1S1": {"cleared": [row("mk-82", 2, "MBD3-U2T", 241)]}})})
        S = C.Solver(None, None, ac, sheet, s, C.base_rack_records(s))
        st, fam = S.by_id["W1S1"], S.by_id["W1S1"]["families"][0]
        self.assertEqual(S.base_cap(st, fam), 1)
        self.assertEqual(S.plan(st, fam)["kind"], "other")
        self.assertEqual(S.candidates(st, fam, 2), [])                 # the model has no MBD3: not drawn (noted), no base-game TER
        self.write("G3_eastern.json", {"t": entry({"W1S1": {"cleared": [row("mk-82", 2, "TER-9/A", 241)]}})})
        S = C.Solver(None, None, ac, sheet, s, C.base_rack_records(s))
        c2 = S.candidates(st, fam, 2)
        self.assertTrue(c2 and all(a["rack"] == "TER" for a in c2))    # a chart TER is the base-game TER

    def test_signature_only_for_charted_aircraft(self):
        self.write("G1_us_built.json", {"t": entry({"W1S1": {"cleared": [row("mk-82", 3, "TER", 241)]}})})
        self.assertEqual(charts.signature_element("other_aircraft"), [])
        self.assertEqual(charts.signature_element("t")[0][0], "charts")


class SwitchTests(ChartDir):
    """TASK_366 phase 2: CHART_SECONDARY, H6_BAY_TU16, CHART_NEW_FAMILY, flagged null counts."""
    def setUp(self):
        super().setUp()
        self._env = {k: os.environ.get("ALM2_" + k) for k in charts.SWITCHES}

    def tearDown(self):
        for k, v in self._env.items():
            if v is None:
                os.environ.pop("ALM2_" + k, None)
            else:
                os.environ["ALM2_" + k] = v
        super().tearDown()

    def test_secondary_counts_by_default_record_on_request(self):
        r = dict(row("mk-82", 3, "TER-9/A", 241), source_kind="secondary")
        self.write("G1_us_built.json", {"t": entry({"W1S1": {"cleared": [r]}})})
        os.environ.pop("ALM2_CHART_SECONDARY", None)
        self.assertTrue(charts.load()["sheets"]["t"]["stations"]["W1S1"]["cleared"][0]["usable"])
        os.environ["ALM2_CHART_SECONDARY"] = "record"
        self.assertFalse(charts.load()["sheets"]["t"]["stations"]["W1S1"]["cleared"][0]["usable"])
        self.assertEqual(charts.signature_element("t")[0][3]["CHART_SECONDARY"], "record")

    def test_h6_bay_tu16_switch(self):
        bay = {"id": "W2S1", "members": [{"system": 2, "station": 1}], "pair": "", "bay": True, "kind": "pylon", "options": []}
        rows = [dict(row("fab-250", 24, "6 x KD3-488", 250), airframe_baseline="Tu-16"), row("fab-500", 12, "bay", 500)]
        self.write("G3_eastern.json", {"t": entry({"W2S1": {"cleared": rows}})})
        os.environ["ALM2_H6_BAY_TU16"] = "off"
        self.assertIsNone(charts.station("t", bay))                         # off: the bay stays stock only
        os.environ.pop("ALM2_H6_BAY_TU16", None)                            # default on (user 2026-12-06)
        sc = charts.station("t", bay)
        self.assertEqual([r["family"] for r in sc["cleared"]], ["fab-250"])  # only the Tu-16 baseline rows chart a bay

    def test_superseded_by_the_user_is_recorded_only(self):
        r = dict(row("rb-27", 1, "Balk F5K", 120), flags=["superseded_user_ai"])
        u = dict(row("rb-28", 1, "fuselage pylon", 60, status="user_ai", source="user, 2026-12-06"), source_kind="user")
        self.write("G2_european_other.json", {"t": entry({"W1S3": {"cleared": [r, u]}})})
        rows = charts.load()["sheets"]["t"]["stations"]["W1S3"]["cleared"]
        self.assertEqual([(x["family"], x["usable"]) for x in rows], [("rb-27", False), ("rb-28", True)])

    def test_null_count_flagged_is_recorded_quietly(self):
        r = dict(row("durandal", None), flags=["count_null"])
        self.write("G2_european_other.json", {"t": entry({"W1S3": {"cleared": [r]}})})
        d = charts.load()
        self.assertEqual(d["problems"], [])
        self.assertFalse(d["sheets"]["t"]["stations"]["W1S3"]["cleared"][0]["usable"])

    def test_new_family_switch(self):
        self.write("G1_us_built.json", {"t": entry({"W1S1": {"cleared": [row("mk-82", 2, "TER-9/A", 241), row("gbu-12", 1, "", 230)]}})})
        st = {"id": "W1S1", "members": [{"system": 1, "station": 1}], "pair": "", "bay": False, "kind": "pylon", "options": [{"id": "empty"}],
              "families": [{"family": "usn_tank", "options": ["o"], "versions": ["usn_tank"], "default": "usn_tank", "type": "fueltank", "cap": 1}]}
        other = {"id": "W1S2", "members": [{"system": 1, "station": 2}], "pair": "", "bay": False, "kind": "pylon", "options": [{"id": "empty"}],
                 "families": [{"family": "mk-82", "options": ["x"], "versions": ["usn_mk-82"], "default": "usn_mk-82", "type": "bomb"}]}
        fam = {"families": {"gbu-12": {"versions": [{"store": "usn_gbu-12", "label": "GBU-12", "type": "bomb", "year": 1976, "layer": "base"},
                                                    {"store": "wp_gbu-x", "label": "X", "type": "bomb", "year": 1976, "layer": "base"}]}}}
        ac = {"name": "t", "layer": "base"}
        def run(mode):
            os.environ["ALM2_CHART_NEW_FAMILY"] = mode
            sts = json.loads(json.dumps([st, other]))
            used = {}
            C.add_chart_families(ac, sts, {}, fam, {"mk-82": {"usn_mk-82"}}, set(), set(), used)
            return {f["family"]: (f["cap"], f["versions"], f["options"]) for f in sts[0]["families"]}
        self.assertEqual(sorted(run("none")), ["usn_tank"])
        self.assertEqual(run("aircraft_stock")["mk-82"], (2, ["usn_mk-82"], []))   # carried elsewhere in stock: added, cap = chart count
        self.assertNotIn("gbu-12", run("aircraft_stock"))
        g = run("game")
        self.assertEqual(g["gbu-12"][1], ["usn_gbu-12"])                            # nation gate: the aircraft's own prefixes only


class ClearanceTests(ChartDir):
    """TASK_366 phase 4 (user 2026-12-06 10:39): CHART_NEW_FAMILY=game dated by the clearance year."""
    def test_year_order_and_floor(self):
        self.write("G1_us_built.json", {"t": dict(entry({"W1S1": {"cleared": [row("mk-82", 2, "TER", 241)]}}), airframe="T-1")})
        rows = charts.load()["sheets"]["t"]["stations"]["W1S1"]["cleared"]
        self.assertEqual(charts.cleared_year("t", "mk-82", rows, 1974, 1960), (1974, "first_in_service", "cleared_from_unknown"))
        self.assertEqual(charts.cleared_year("t", "mk-82", rows, 1950, 1960)[0], 1960)              # never before the store
        self.assertEqual(charts.cleared_year("t", "mk-82", rows, 1974, 1960, stock_year=1966), (1966, "aircraft_stock", ""))
        doc = [dict(rows[0], source="https://x.org/A-6E_SAC_NOV-1979.pdf")]
        self.assertEqual(charts.cleared_year("t", "mk-82", doc, 1974, 1960), (1979, "document", ""))
        own = [dict(rows[0], cleared_from=1991)]
        self.assertEqual(charts.cleared_year("t", "mk-82~1979", own, 1974, 1960, stock_year=1966), (1991, "row", ""))
        self.write("clearance_todo.json", {"T-1|mk-82": {"cleared_from": 2005, "status": "sourced", "source": "x"}})   # never read
        self.write("clearance_G1_us_built.json", {"T-1|mk-82": {"cleared_from": 1993, "status": "sourced", "source": "s"},
                                                  "T-1|gbu-12": {"cleared_from": 1995, "status": "ai_lead", "source": "s"}})
        self.write("clearance_G2_european_other.json", {"T-1|mk-82": {"cleared_from": 1996, "status": "user_ai", "source": "u"}})
        self.assertEqual(charts.clearance(), {"T-1|mk-82": {"year": 1996, "never": False, "until": None}})   # later year wins; ai_lead unused
        self.assertEqual(charts.cleared_year("t", "mk-82", own, 1974, 1960), (1996, "clearance", ""))
        self.assertEqual(charts.explicit_year("t", "mk-82", rows), 1996)
        self.assertEqual(sorted(charts.load()["sheets"]), ["t"])                                     # clearance files are no chart data
        self.assertEqual(charts.signature_element("t")[0][-1], [("T-1|mk-82", 1996, False, None)])
        # sheet keys override the airframe key; never (sourced) suppresses, an ai_lead never does not; until is carried
        self.write("clearance_G3_eastern.json", {"t|mk-82": {"cleared_from": 1980, "until": 1999, "status": "sourced", "source": "s"},
                                                 "t|gbu-12": {"never": True, "status": "sourced", "source": "s"},
                                                 "T-1|mk-84": {"never": True, "status": "ai_lead", "source": "s"}})
        g = charts.clearance_gate("t", "mk-82", rows, 1974, 1960)
        self.assertEqual((g["year"], g["basis"], g["until"], g["never"]), (1980, "clearance", 1999, False))
        self.assertEqual(charts.clearance_gate("t", "gbu-12", rows, 1974, 1960)["basis"], "never")
        self.assertEqual(charts.clearance_gate("t", "mk-84", rows, 1974, 1960)["basis"], "first_in_service")

    def test_clearance_unknown_withhold(self):
        self.write("G1_us_built.json", {"t": entry({"W1S1": {"cleared": [row("gbu-12", 1, "", 230)]}})})
        st = {"id": "W1S1", "members": [{"system": 1, "station": 1}], "pair": "", "bay": False, "kind": "pylon",
              "options": [{"id": "empty"}, {"id": "o", "family": "usn_tank", "variants": [{"store": "usn_tank", "store_year": 1972}], "year": 0}],
              "families": [{"family": "usn_tank", "options": ["o"], "versions": ["usn_tank"], "default": "usn_tank", "type": "fueltank", "cap": 1}]}
        fam = {"families": {"gbu-12": {"versions": [{"store": "usn_gbu-12", "label": "GBU-12", "type": "bomb", "year": 1976, "layer": "base"}]}}}
        old = os.environ.get("ALM2_CLEARANCE_UNKNOWN")
        try:
            for mode, want in (("offer", ["usn_tank", "gbu-12"]), ("withhold", ["usn_tank"])):
                os.environ["ALM2_CLEARANCE_UNKNOWN"] = mode
                sts = json.loads(json.dumps([st]))
                C.add_chart_families({"name": "t", "layer": "base"}, sts, {}, fam, {"usn_tank": {"usn_tank"}}, set(), set(), {}, {})
                self.assertEqual([f["family"] for f in sts[0]["families"]], want, mode)
            self.assertTrue(C.CLEARED["t"][-1]["withheld"])
            self.assertEqual(charts.signature_element("t")[0][3].get("CLEARANCE_UNKNOWN"), "withhold")
            os.environ["ALM2_CLEARANCE_UNKNOWN"] = "offer"
            self.assertNotIn("CLEARANCE_UNKNOWN", charts.signature_element("t")[0][3])   # the default keeps the cached tables
        finally:
            if old is None:
                os.environ.pop("ALM2_CLEARANCE_UNKNOWN", None)
            else:
                os.environ["ALM2_CLEARANCE_UNKNOWN"] = old

    def test_new_family_alias_is_dated(self):
        C.CLEARED.pop("t", None)
        self.write("G1_us_built.json", {"t": entry({"W1S1": {"cleared": [dict(row("gbu-12", 1, "", 230), cleared_from=1990)]}})})
        st = {"id": "W1S1", "members": [{"system": 1, "station": 1}], "pair": "", "bay": False, "kind": "pylon",
              "options": [{"id": "empty"}, {"id": "o", "family": "usn_tank", "variants": [{"store": "usn_tank", "store_year": 1972}], "year": 0}],
              "families": [{"family": "usn_tank", "options": ["o"], "versions": ["usn_tank"], "default": "usn_tank", "type": "fueltank", "cap": 1}]}
        fam = {"families": {"gbu-12": {"versions": [{"store": "usn_gbu-12", "label": "GBU-12", "type": "bomb", "year": 1976, "layer": "base"}]}}}
        used, aliases = {}, {}
        C.add_chart_families({"name": "t", "layer": "base"}, [st], {}, fam, {"usn_tank": {"usn_tank"}}, set(), set(), used, aliases)
        self.assertEqual([f["family"] for f in st["families"]], ["usn_tank", "gbu-12~1990"])
        self.assertEqual(aliases, {"gbu-12~1990": (1990, "row", None)})
        self.assertEqual(C.CLEARED["t"][0]["year"], 1990)
        self.assertEqual(charts.base_family("gbu-12~1990"), "gbu-12")
        self.assertTrue(charts.matches({"family": "gbu-12", "store": ""}, "gbu-12~1990"))

    def test_staged_solve_saves_and_resumes(self):
        S, sheet = T.a6e_like()
        stage = os.path.join(self.tmp, "t.stage.pkl")
        with self.assertRaises(C.TimeUp):
            C.solve_aircraft(None, None, S.ac, sheet, S.stores, S.base_racks, stage=stage, sig="sig1", deadline=0)
        import pickle
        with open(stage, "rb") as fh:
            saved = pickle.load(fh)
        self.assertEqual((saved["sig"], saved["results"]), ("sig1", {}))


@unittest.skipUnless(os.path.isdir(ST) and charts.load()["sheets"], "no generated sheets or no chart files")
class SheetTests(unittest.TestCase):
    """The sheets built with the chart files in force (set ALM2_CHARTS to the snapshot the build used)."""
    @classmethod
    def setUpClass(cls):
        """Read the charted sheets once for the class, and keep the chart folder frozen for its tests (no re-check per call)."""
        cm = charts.frozen()
        cm.__enter__()
        cls.addClassCleanup(cm.__exit__, None, None, None)
        cls._charted = []
        for name, e in sorted(charts.load()["sheets"].items()):
            p = os.path.join(ST, name + ".json")
            if e["stations"] and os.path.isfile(p):
                with open(p, encoding="utf-8") as fh:
                    cls._charted.append((name, json.load(fh)))

    def charted(self):
        return iter(self._charted)

    def test_chart_counts_offered_or_noted(self):
        checked = 0
        for name, s in self.charted():
            notes = {(n["station"], n["detail"].split(" ")[0]) for n in s["notes"] if n["kind"] == "chart_not_drawn"}
            for st in s["stations"]:
                sc = charts.station(name, st, s["stations"])
                for f in st["families"] if sc else []:
                    p = charts.family_plan(sc, f["family"], rackrules.rule(name, st, s["stations"]))
                    if not p or not f["stepper"]:
                        continue
                    smax = max([o["family_count"] for o in st["options"][1:] if o["id"] in f["options"]] or [0])
                    if f["options"] and p["count"] > smax and charts.explicit_year(name, f["family"], p["rows"]):
                        continue                               # TASK_366 phase 4: counts above stock dated by the research: an alias carries them
                    checked += 1
                    self.assertGreaterEqual(f["cap"], p["count"], (name, st["id"], f["family"]))
                    off = {e["count"] for e in f["counts"] if e["offered"]}
                    if not set(range(1, p["count"] + 1)) <= off:
                        self.assertIn((st["id"], f["family"]), notes, (name, st["id"], f["family"], p["count"], sorted(off)))
        self.assertGreater(checked, 0)

    def test_generated_loads_within_the_station_capacity(self):
        tol = 1.0 + rackrules.TOLERANCE
        checked = 0
        for name, s in self.charted():
            masses = {v["store"]: v["unit_mass_kg"] for f in s["families"] for v in f["versions"]}
            by_id = {st["id"]: st for st in s["stations"]}
            for st in s["stations"]:
                sc = charts.station(name, st, s["stations"])
                if sc is None:
                    continue
                rr = rackrules.rule(name, st, s["stations"])
                cap = charts.capacity(sc, st, by_id.get(st["pair"]), rr, masses)
                for f in st["families"]:
                    if not f["stepper"]:
                        continue
                    p = charts.family_plan(sc, f["family"], rr)
                    for e in f["counts"]:
                        if not e["offered"] or e["source"] == "stock" or e["stock_options"] or (p and e["count"] <= p["count"]):
                            continue
                        checked += 1
                        lim = charts.stores_limit(cap, charts.rack_mass(sc, e["rack"], rr) if e["rack"] else 0.0)
                        ok = [v for v in f["versions"] if v not in e.get("over_max_kg", [])]
                        self.assertTrue(ok and all(e["count"] * masses[v] <= lim * tol + 1e-6 for v in ok), (name, st["id"], f["family"], e["count"]))
        self.assertGreaterEqual(checked, 0)


if __name__ == "__main__":
    unittest.main()
