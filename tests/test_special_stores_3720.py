"""ALM 3.7.20 (FORMAT.md 16): launcher stations that are only NEAR their main (rule B'), part stores whatever the part-rule mode,
side halves and parts that go with a part store (rule A'), the sensors that follow a pod which is no part store (rule C,
`part_sensors`), `brought_over_from`, build/stations_special and `alm2 special`."""
import copy
import hashlib
import json
import os
import unittest

from alm2 import build, config, launchers, partstores, scan
from tests import test_special_stores_3719 as T

opt, station, preset, sens, entry, fam = T.opt, T.station, T.preset, T.sens, T.entry, T.fam


# ---------------------------------------------------------------------------------------------------- rule B'
class NearLauncher(unittest.TestCase):
    def setUp(self):
        self.sheet, self.ac = T.lsheet()

    def move(self, dy_m, only=(11, 12)):
        for w in self.ac["weapon_systems"]:
            for s in w["stations"]:
                if s["index"] in only:
                    s["position"][1] -= dy_m / config.UNIT_M

    def test_fold_and_note(self):
        self.move(0.53)
        plan = launchers.detect(self.sheet, self.ac, T.STORES)
        self.assertEqual([(x["launcher"], x["main"], x["distance_m"]) for x in plan["folds"]], [("W2S11", "W2S5", 0.53), ("W2S12", "W2S6", 0.53)])
        rep = launchers.fold(self.sheet, self.ac, T.STORES, plan)
        self.assertEqual(rep["gone"], ["W2S11", "W2S12"])
        m = self.sheet["stations"][1]
        self.assertEqual(m["members"], [{"system": 2, "station": 5}, {"system": 2, "station": 11}])
        self.assertEqual([(o["id"], (o.get("companion") or {}).get("station")) for o in m["options"][1:]],
                         [("2.5:tank", None), ("2.5:as11", 11), ("2.5:as13", 11), ("2.5:as14", None)])
        self.assertIn("(was sheet station W2S11, 0.530 m from this station's point)", self.sheet["notes"][0]["detail"])

    def test_beyond_the_radius_is_no_launcher_station(self):
        self.move(0.61)
        plan = launchers.detect(self.sheet, self.ac, T.STORES)
        self.assertEqual((plan["folds"], plan["skipped"]), ([], []))

    def test_two_stations_near_it(self):
        # the outer station 2.1 moved next to the left pair: two stations within 0.60 m of the left launcher - whose is it?
        self.move(0.30)
        st = self.ac["weapon_systems"][0]["stations"]
        st[0]["position"] = [st[1]["position"][0] - 0.3 / config.UNIT_M, st[1]["position"][1], st[1]["position"][2]]
        plan = launchers.detect(self.sheet, self.ac, T.STORES)
        why = {x["station"]: x["reason"] for x in plan["skipped"]}
        self.assertEqual(plan["folds"], [])
        self.assertIn("2 stations within 0.60 m of it (W2S5 0.300 m, W2S1 0.424 m): no single main", why["W2S11"])
        self.assertIn("its mirror station W2S11 is no launcher station", why["W2S12"])

    def test_the_stock_conditions_stay(self):
        self.move(0.255)
        self.sheet["presets"].append(preset("Odd", [("W2S5", "2.5:as13"), ("W2S6", "2.6:as13")]))      # AS-13 also without it
        plan = launchers.detect(self.sheet, self.ac, T.STORES)
        self.assertEqual(plan["folds"], [])
        self.assertIn("stock loads 2.5:as13 with the launcher and without it", [x["reason"] for x in plan["skipped"]])


# ---------------------------------------------------------------------------------------------------- rule A'
def rule(name, mode="shown_when", default="hidden", shown=(), hidden=(), **kw):
    c = lambda s: {"station": s, "option": "", "group": "*", "rack": "", "member": ""}
    return dict({"name": name, "mode": mode, "default": default, "shown_when": [c(s) for s in shown], "hidden_when": [c(s) for s in hidden],
                 "basis": "old", "exact": True, "differs": [], "default_hidden": default == "hidden", "show_with": list(shown)}, **kw)


MESH = {"part": "ECM", "mesh": "ECM", "resource": "a/b.obj", "readable": None, "donor": None,
        "lods": [{"lod": 0, "mesh": "ECM", "triangles": 8, "halves": [
            {"side": "L", "centre": [-1, 0, 0], "size": [1, 1, 1], "triangles": 4, "pieces": 1},
            {"side": "R", "centre": [1, 0, 0], "size": [1, 1, 1], "triangles": 4, "pieces": 1}]}]}


def tips():
    """Wingtip stations W2S1 / W2S2 (a missile each) with the jammer pods `ECM` (ONE sub-model, sensor 4) and an inner pair."""
    a, b = opt(2, 1, "r73"), opt(2, 2, "r73")
    c, d = opt(2, 3, "r27"), opt(2, 4, "r27")
    L = dict(station("W2S1", 2, 1, -7.0, [a], "W2S2", 1), families=[fam(a)])
    Li = dict(station("W2S3", 2, 3, -4.0, [c], "W2S4", 2), families=[fam(c)])
    Ri = dict(station("W2S4", 2, 4, 4.0, [d], "W2S3", 3), families=[fam(d)])
    R = dict(station("W2S2", 2, 2, 7.0, [b], "W2S1", 4), families=[fam(b)])
    L["families"][0]["counts"][0]["parts"] = ["ECM", "rail"]
    R["families"][0]["counts"][0]["parts"] = ["ECM", "rail"]
    both = [("W2S1", a["id"]), ("W2S2", b["id"])]
    sheet = {"aircraft": "t", "stations": [L, Li, Ri, R],
             "parts": [rule("ECM", shown=("W2S1", "W2S2")), rule("rail", shown=("W2S1", "W2S2"))],
             "presets": [preset("Default", both, [], "4"),                       # pods shown beside the tip missiles, jammer removed
                         preset("Long", [], ["rail"], ""),                        # tips free: pods, jammer on
                         preset("Left", [both[0]], [], ""),                       # only the left tip carries a missile
                         preset("Ferry", [], ["ECM", "rail"], "")],               # no pods, the jammer stays
             "parts_check": {"geometry": True, "presets": 4, "presets_reproduced": 1, "differences": 5, "floating": []},
             "families": [{"id": "r27"}, {"id": "r73"}], "conflicts": [], "notes": []}
    ac = {"name": "t", "layer": "base", "sensors": [sens(1, "Dummy", "Radar"), sens(4, "ECM", "ECM", "L004")],
          "submodels": [{"name": "ECM", "visible": True, "parent": ""}, {"name": "rail", "visible": True, "parent": ""}]}
    facts = {"model": "ok", "near": {"ECM": ["W2S1", "W2S2"], "ECM#L": ["W2S1"], "ECM#R": ["W2S2"], "rail": ["W2S1", "W2S2"]},
             "part_touch": [["ECM", "rail"]], "side_split": [{"part": "ECM", "error": "", "sides": []}],
             "side_split_mesh": [copy.deepcopy(MESH)]}
    return sheet, ac, facts


def apply(sheet, ac, facts, res=None):
    cands, rep = partstores.candidates(ac, sheet, facts)
    old = partstores.signature
    partstores.signature = lambda *a, **k: "S"
    try:
        return cands, partstores.apply(sheet, ac, {}, None, cands, rep, res)
    finally:
        partstores.signature = old


class SideHalves(unittest.TestCase):
    def setUp(self):
        self.sheet, self.ac, self.facts = tips()

    def test_one_option_per_half(self):
        c, rep = partstores.candidates(self.ac, self.sheet, self.facts)
        self.assertEqual([(x["option"], x["station"], x["half"], x["sensors"], x["mirror"], x["label"], x["family"], x["mode"]) for x in c],
                         [("part:ECM#L", "W2S1", "L", [4], "part:ECM#R", "L004", "part:l004", "shown_when"),
                          ("part:ECM#R", "W2S2", "R", [4], "part:ECM#L", "L004", "part:l004", "shown_when")])
        self.assertEqual((rep["sensors"], rep["parts"], rep["skipped"]), ([4], ["ECM#L", "ECM#R"], []))

    def test_the_sheet(self):
        s = self.sheet
        cands, rep = apply(s, self.ac, self.facts)
        L, R = s["stations"][0], s["stations"][3]
        o = L["options"][1]
        self.assertEqual((o["id"], o["kind"], o["value"], o["loadouts"]), ("part:ECM#L", "part", "", ["Long"]))
        self.assertEqual(o["part"], {"submodel": "ECM", "label": "L004", "sensors": [4], "mass_kg": 0.0, "icon": "", "mirror": "part:ECM#R", "half": "L"})
        self.assertEqual((R["options"][1]["id"], R["options"][1]["part"]["half"], R["options"][1]["loadouts"]), ("part:ECM#R", "R", ["Long", "Left"]))
        e = L["families"][0]["counts"][0]
        self.assertEqual((L["families"][0]["family"], e["option"], e["parts"], e["mount"]), ("part:l004", "part:ECM#L", ["ECM"], "part"))
        self.assertEqual(L["families"][1]["counts"][0]["parts"], ["rail"])              # the missile no longer shows the pod
        r = s["parts"][0]
        self.assertEqual((r["mode"], r["default"], r["hidden_when"], r["show_with"]), ("shown_when", "hidden", [], []))
        self.assertEqual([(x["station"], x["option"]) for x in r["shown_when"]], [("W2S1", "part:ECM#L"), ("W2S2", "part:ECM#R")])
        self.assertEqual([(h["side"], h["stations"]) for h in r["split"]["lods"][0]["halves"]], [("L", ["W2S1"]), ("R", ["W2S2"])])
        self.assertEqual((r["split"]["by"], r["split"]["mesh"], r["split"]["resource"], "gpu_readback" in r["split"]), ("side", "ECM", "a/b.obj", False))
        self.assertIn("part store (3.7.20): shown when it is picked on W2S1 / W2S2; before (shown_when): old", r["basis"])
        self.assertEqual(s["parts"][1]["shown_when"][0]["group"], "*")                   # the rail is not the pod's: untouched
        # presets: stock shows the pods and the tip is free -> the half is picked; verbatim otherwise
        self.assertEqual([[k["option"] for k in p["picks"] if k["option"].startswith("part:")] for p in s["presets"]],
                         [[], ["part:ECM#L", "part:ECM#R"], ["part:ECM#R"], []])
        self.assertEqual([(p["hide"], p["sensors_to_remove"]) for p in s["presets"]], [([], "4"), (["rail"], ""), ([], ""), (["ECM", "rail"], "")])
        # stock beside the rule: Default shows the pods beside the missiles; Ferry keeps the jammer without pods
        self.assertEqual([(d["loadout"], d["stock"], d["rule"], d["reason"]) for d in r["differs"]], [("Default", "visible", "hidden", "stock_shows_with_store")])
        self.assertIn("although a store is on W2S1, W2S2", r["differs"][0]["detail"])
        self.assertEqual(sorted((d["loadout"], d["kind"]) for d in rep["stock_differs"]),
                         [("Default", "shown_with_store"), ("Ferry", "sensor_kept_without_part")])
        self.assertEqual(s["part_stores"], {"sensors": [4], "base_mass_kg": 0.0, "mass_system": 2,
                                            "options": [{"station": "W2S1", "option": "part:ECM#L"}, {"station": "W2S2", "option": "part:ECM#R"}],
                                            "presets": 4, "presets_reproduced": 2})
        self.assertEqual(s["parts_check"]["split_sides"], [{"part": "ECM", "sides": [
            {"side": "L", "stations": ["W2S1"], "own_stores_carried": True, "not_carried": [], "other_side_touching": []},
            {"side": "R", "stations": ["W2S2"], "own_stores_carried": True, "not_carried": [], "other_side_touching": []}]}])
        self.assertEqual((s["parts_check"]["presets_reproduced"], s["parts_check"]["differences"]), (3, 1))
        fm = next(f for f in s["families"] if f["id"] == "part:l004")
        self.assertEqual([v["store"] for v in fm["versions"]], ["part:ECM#L", "part:ECM#R"])
        self.assertIn("1 optional sub-model(s) are stores of their stations: ECM#L on W2S1 (L004, sensor 4), ECM#R on W2S2 (L004, sensor 4)",
                      s["notes"][0]["detail"])

    def test_one_sensor_two_options(self):
        """The plugin's rule (FORMAT.md 16a): a sensor is removed when NONE of the part options that list it is picked."""
        s = self.sheet
        apply(s, self.ac, self.facts)
        lists = {o["id"]: o["part"]["sensors"] for st in s["stations"] for o in st["options"] if o.get("kind") == "part"}
        self.assertEqual(lists, {"part:ECM#L": [4], "part:ECM#R": [4]})
        gone = lambda picked: sorted(i for i in s["part_stores"]["sensors"] if not any(i in lists[o] for o in picked))
        self.assertEqual((gone([]), gone(["part:ECM#R"]), gone(["part:ECM#L", "part:ECM#R"])), ([4], [], []))

    def test_an_existing_split_keeps_its_record(self):
        s = self.sheet
        s["parts"][0]["split"] = {"by": "side", "mesh": "ECM", "resource": "own.obj", "lods": [{"lod": 0, "halves": [
            {"side": "L", "stations": ["W2S1", "W2S3"], "pieces": 2}, {"side": "R", "stations": ["W2S2", "W2S4"], "pieces": 2}]}]}
        apply(s, self.ac, self.facts)
        sp = s["parts"][0]["split"]
        self.assertEqual((sp["resource"], [(h["stations"], h["pieces"]) for h in sp["lods"][0]["halves"]]), ("own.obj", [(["W2S1"], 2), (["W2S2"], 2)]))

    def test_clash_rows_per_half(self):
        s = self.sheet
        res = {"signature": "S", "rows": [{"part": "ECM#L", "station": "W2S3", "option": "2.3:r27", "family": "", "count": 0, "kind": "overlap",
                                           "distance_m": 0.0, "depth_m": 0.05, "store": "r27"},
                                          {"part": "ECM", "station": "W2S4", "option": "2.4:r27", "family": "", "count": 0, "kind": "overlap",
                                           "distance_m": 0.0, "depth_m": 0.05, "store": "r27"}]}
        _, rep = apply(s, self.ac, self.facts, res)
        self.assertEqual([(c["a"], c["a_option"], c["b"], c["b_option"], c["enforce"]) for c in s["conflicts"]],
                         [("W2S1", "part:ECM#L", "W2S3", "2.3:r27", True)])
        self.assertEqual((rep["measured"], rep["clash_rows"]), (True, 1))

    def test_left_as_it_is(self):
        def why(change):
            sheet, ac, facts = tips()
            change(sheet, ac, facts)
            c, rep = partstores.candidates(ac, sheet, facts)
            self.assertEqual(c, [])
            return rep["skipped"][0]["reason"]
        self.assertIn("its mesh does not split cleanly per side (an island on the centreline)",
                      why(lambda s, a, f: f["side_split"][0].update(error="an island on the centreline")))
        self.assertIn("its mesh has no clean side halves", why(lambda s, a, f: [f["near"].pop("ECM#L"), f["near"].pop("ECM#R")]))
        self.assertIn("its side halves sit at W2S1, W2S3 / W2S2: not one station each", why(lambda s, a, f: f["near"].update({"ECM#L": ["W2S1", "W2S3"]})))
        self.assertIn("(W2S1, W2S4) are not each other's mirror", why(lambda s, a, f: f["near"].update({"ECM#R": ["W2S4"]})))
        self.assertIn("its rule is split another way (island)", why(lambda s, a, f: s["parts"][0].update(split={"by": "island"})))
        self.assertIn("a nation's own sensor section moves a sensor",
                      why(lambda s, a, f: a["sensors"][1].update(nations=[{"nation": "Spain", "system_name": "x", "mount": "Dummy"}])))

        def glass(s, a, f):                           # a second part that always goes with the split pod: which half is it on?
            s["parts"].append(rule("lens", shown=("W2S1", "W2S2")))
            s["presets"][3]["hide"].append("lens")
            f["part_touch"].append(["ECM", "lens"])
        self.assertIn("split per side, and lens goes with it: left as it is", why(glass))

    def test_a_sheet_the_rule_made_is_left_alone(self):
        s = self.sheet
        apply(s, self.ac, self.facts)
        before = json.dumps(s, sort_keys=True)
        self.assertEqual(partstores.candidates(self.ac, s, self.facts)[0], [])
        self.assertEqual(json.dumps(s, sort_keys=True), before)


class WholeParts(unittest.TestCase):
    """A pod that is one sub-model at one station, whatever its rule was: hidden_when (F/A-18), fixed (Alouette MAD)."""

    def make(self, mode, default, name="AN/AAQ-28", typ="LaserDesignator"):
        a, b = opt(1, 12, "amraam"), opt(1, 11, "amraam")
        L = dict(station("W1S12", 1, 12, -1.0, [a], "W1S11", 1), families=[fam(a)])
        R = dict(station("W1S11", 1, 11, 1.0, [b], "W1S12", 2), families=[fam(b)])
        pod = rule("Pod", mode, default, hidden=("W1S12",) if mode == "hidden_when" else ())
        glass = rule("Pod_glass", mode, default, hidden=("W1S12",) if mode == "hidden_when" else ())
        sheet = {"aircraft": "t", "stations": [L, R], "parts": [pod, glass, rule("Door", "fixed", "visible")],
                 "presets": [preset("AirToAir", [("W1S12", a["id"]), ("W1S11", b["id"])], ["Pod", "Pod_glass"], ""),
                             preset("Strike", [("W1S11", b["id"])], [], ""),
                             preset("Odd", [("W1S12", a["id"])], [], "5"),              # pod beside the missile, sensor removed
                             preset("Empty", [], ["Pod", "Pod_glass"], "5")],
                 "parts_check": {"presets": 4, "presets_reproduced": 0, "differences": 0},
                 "families": [{"id": "amraam"}], "conflicts": [{"a": "W1S11", "a_option": b["id"], "b": "W1S12", "b_option": a["id"], "kind": "part",
                                                                 "part": "Pod", "enforce": True}], "notes": []}
        ac = {"name": "t", "layer": "base", "sensors": [sens(5, "Pod", typ, name)], "submodels": []}
        facts = {"model": "ok", "near": {"Pod": ["W1S12"], "Door": ["W1S12"]}, "part_touch": [["Pod", "Pod_glass"], ["Pod", "Door"]]}
        return sheet, ac, facts

    def test_hidden_when_and_fixed_parts_become_options(self):
        for mode, default in (("hidden_when", "visible"), ("fixed", "hidden"), ("shown_when", "hidden"), ("preset", "visible")):
            s, ac, facts = self.make(mode, default)
            cands, rep = apply(s, ac, facts)
            self.assertEqual([(c["option"], c["station"], c["attached"], c["mode"], c["mirror"]) for c in cands],
                             [("part:Pod", "W1S12", ["Pod_glass"], mode, "")], mode)
            pod, glass, door = s["parts"]
            cond = [{"station": "W1S12", "option": "part:Pod", "group": "", "rack": "", "member": ""}]
            for r in (pod, glass):
                self.assertEqual((r["mode"], r["default"], r["shown_when"], r["hidden_when"], r["default_hidden"]), ("shown_when", "hidden", cond, [], True))
            self.assertEqual((door["mode"], door["default"]), ("fixed", "visible"))                # touches the pod, other stock pattern
            self.assertIn("goes with the part store Pod (3.7.20)", glass["basis"])
            e = s["stations"][0]["families"][0]["counts"][0]
            self.assertEqual((e["option"], e["parts"]), ("part:Pod", ["Pod", "Pod_glass"]))
            self.assertEqual([[k["option"] for k in p["picks"]] for p in s["presets"]],
                             [["1.12:amraam", "1.11:amraam"], ["part:Pod", "1.11:amraam"], ["1.12:amraam"], []])
            self.assertEqual(s["conflicts"], [])                                                   # the row rested on the old rule
            self.assertEqual([(d["loadout"], d["reason"]) for d in pod["differs"]], [("Odd", "stock_shows_with_store")])
            self.assertEqual(sorted((d["loadout"], d["kind"]) for d in rep["stock_differs"]),
                             [("AirToAir", "sensor_kept_without_part"), ("Odd", "shown_with_store")])
            self.assertEqual(s["part_stores"]["presets_reproduced"], 2)
            self.assertIn("Pod on W1S12 (AN/AAQ-28, sensor 5, with Pod_glass)", s["notes"][0]["detail"])
            self.assertEqual(s["stations"][0]["options"][1]["part"]["label"], "AN/AAQ-28")
            self.assertNotIn("half", s["stations"][0]["options"][1]["part"])

    def test_labels(self):
        for name, want in (("AircraftDECM_Med", "Pod pod"), ("eu_DHAX-3", "DHAX-3"), ("AN/ALQ-99", "AN/ALQ-99"), ("", "Pod")):
            s, ac, facts = self.make("fixed", "hidden", name, "ECM")
            self.assertEqual(partstores.candidates(ac, s, facts)[0][0]["label"], want, name)

    def test_a_part_without_a_sensor_keeps_the_strict_rule(self):
        s, ac, facts = self.make("hidden_when", "visible")
        ac["sensors"] = []
        self.assertEqual(partstores.candidates(ac, s, facts), ([], {"parts": [], "skipped": [], "reason": "", "base_mass_kg": 0.0, "mass_system": 0, "sensors": []}))

    def test_true_stock_visibility(self):
        ac = {"submodels": [{"name": "A", "visible": True, "parent": ""}, {"name": "B", "visible": True, "parent": "A"},
                            {"name": "C", "visible": False, "parent": ""}, {"name": "D", "visible": True, "parent": "C"}]}
        pr = {"hide": ["A"]}
        self.assertEqual([partstores.stock_shows(ac, {"hide": []}, p) for p in "ABCDE"], [True, True, False, False, True])
        self.assertEqual([partstores.stock_shows(ac, pr, p) for p in "AB"], [False, False])     # hidden with what it is parented to


# ---------------------------------------------------------------------------------------------------- rule C
COINCIDENCE = "stock: shown exactly when this store is loaded"


def pods(mode="preset", default="visible", **kw):
    """A jammer pod `ECM_Pod` (sensor 4) and a FLIR ball `FLIR` (laser designator 7) that sit at no station; W1S3 carries a missile
    that stock loads in exactly the loadouts that show the pod."""
    a, b = opt(1, 3, "pl10"), opt(1, 4, "pl10")
    L = dict(station("W1S3", 1, 3, -5.0, [a], "W1S4", 1), families=[fam(a)])
    R = dict(station("W1S4", 1, 4, 5.0, [b], "W1S3", 2), families=[fam(b)])
    L["families"][0]["counts"][0]["parts"] = ["ECM_Pod", "Pylon"]
    pod = rule("ECM_Pod", mode, default, shown=("W1S3",) if mode == "shown_when" else (), hidden=("W1S3",) if mode == "hidden_when" else (), **kw)
    sheet = {"aircraft": "t_c", "stations_hash": "0123456789abcdef", "stations": [L, R],
             "parts": [pod, rule("FLIR", "preset", "visible"), rule("Pylon", shown=("W1S3",), basis=COINCIDENCE), rule("Radome", "preset", "visible"),
                       rule("Dome", "fixed", "visible")],
             "presets": [preset("Default", [("W1S3", a["id"]), ("W1S4", b["id"])], [], ""),
                         preset("Strike", [("W1S3", a["id"])], ["FLIR"], "7"),                # no FLIR ball: no laser
                         preset("Ferry", [], ["ECM_Pod", "Pylon"], "5,6")],                   # no pod - and stock keeps its jammer
             "parts_check": {"presets": 3, "presets_reproduced": 3, "differences": 0},
             "families": [{"id": "pl10"}], "conflicts": [{"a": "W1S3", "a_option": a["id"], "b": "W1S4", "b_option": b["id"], "kind": "part",
                                                           "part": "ECM_Pod", "enforce": True}], "notes": []}
    ac = {"name": "t_c", "layer": "base", "submodels": [],
          "sensors": [sens(1, "Dummy", "Radar"), sens(2, "Dummy", "ECM", "internal"), sens(3, "Radome", "Radar"), sens(4, "ECM_Pod", "ECM", "RKZ"),
                      sens(7, "FLIR", "LaserDesignator", "L"), sens(8, "Dome", "ECM", "always there")]}
    facts = {"model": "ok", "near": {"Pylon": ["W1S3"]}, "part_touch": []}
    return sheet, ac, facts


class SensorParts(unittest.TestCase):
    def test_a_pod_that_follows_the_base_loadout(self):
        s, ac, facts = pods()
        before = copy.deepcopy(s)
        plan = partstores.sensor_parts(s, ac, facts)
        self.assertEqual(plan, {"parts": [{"part": "ECM_Pod", "sensors": [4], "fallback": ""}, {"part": "FLIR", "sensors": [7], "fallback": ""}],
                                "skipped": []})                                   # a radar's part and an always-visible part: nothing
        self.assertEqual(s, before)
        rep = partstores.follow_sensors(s, plan)
        self.assertEqual(s.pop("part_sensors"), [{"part": "ECM_Pod", "sensors": [4]}, {"part": "FLIR", "sensors": [7]}])
        self.assertEqual(s, before)                                               # no rule, entry or row changes
        self.assertEqual([(x["part"], [(d["loadout"], d["kind"]) for d in x["stock_differs"]]) for x in rep],
                         [("ECM_Pod", [("Ferry", "sensor_kept_without_part")]), ("FLIR", [])])

    def test_a_coincidence_rule_falls_back_to_the_base_loadout(self):
        s, ac, facts = pods("shown_when", "hidden", basis=COINCIDENCE)
        s["parts"][0]["differs"] = [{"loadout": "Strike", "stock": "hidden", "rule": "visible", "reason": "x", "detail": ""}]
        s["parts_check"].update(presets_reproduced=2, differences=1)
        plan = partstores.sensor_parts(s, ac, facts)
        self.assertEqual(plan["parts"][0], {"part": "ECM_Pod", "sensors": [4], "fallback": "shown_when"})
        hash_before = s["stations_hash"]
        partstores.follow_sensors(s, plan)
        pod, _, pylon = s["parts"][:3]
        self.assertEqual((pod["mode"], pod["default"], pod["default_hidden"], pod["shown_when"], pod["hidden_when"], pod["show_with"], pod["differs"]),
                         ("preset", "visible", False, [], [], [], []))
        self.assertIn("before (shown_when): " + COINCIDENCE, pod["basis"])
        self.assertEqual(s["stations"][0]["families"][0]["counts"][0]["parts"], ["Pylon"])    # the missile no longer shows the pod
        self.assertEqual(s["conflicts"], [])
        self.assertEqual((pylon["mode"], pylon["show_with"]), ("shown_when", ["W1S3"]))       # no sensor on it: left as it is
        self.assertEqual((s["parts_check"]["presets_reproduced"], s["parts_check"]["differences"]), (3, 0))
        self.assertEqual((s["part_sensors"][0], s["stations_hash"]), ({"part": "ECM_Pod", "sensors": [4]}, hash_before))
        # hidden in the first stock loadout: a `preset` rule's default is that
        s, ac, facts = pods("hidden_when", "visible", basis="stock: hidden exactly when this station is loaded")
        s["presets"].reverse()
        partstores.follow_sensors(s, partstores.sensor_parts(s, ac, facts))
        self.assertEqual((s["parts"][0]["mode"], s["parts"][0]["default"], s["parts"][0]["default_hidden"]), ("preset", "hidden", True))

    def test_what_stays_as_it_is(self):
        def why(change, mode="shown_when", basis=COINCIDENCE):
            s, ac, facts = pods(mode, "hidden", basis=basis)
            facts = change(s, ac, facts) or facts
            plan = partstores.sensor_parts(s, ac, facts)
            self.assertEqual([x["part"] for x in plan["parts"]], ["FLIR"])
            return plan["skipped"][0]["reason"] if plan["skipped"] else ""
        self.assertIn("it sits at W1S3, a station its rule names", why(lambda s, a, f: f["near"].update(ECM_Pod=["W1S3"])))
        self.assertIn("it sits at W1S3", why(lambda s, a, f: f["near"].update({"ECM_Pod#L": ["W1S3"]})))
        self.assertIn("rests on the stores that use it", why(lambda s, a, f: None, basis="stock + geometry: shown for the stores that use it"))
        self.assertIn("no parts geometry", why(lambda s, a, f: {"model": "missing"}))
        self.assertIn("it is split per side", why(lambda s, a, f: s["parts"][0].update(split={"by": "side"})))
        self.assertIn("a nation's own sensor section", why(lambda s, a, f: a["sensors"][3].update(nations=[{"nation": "X", "system_name": "", "mount": "Dummy"}])))
        self.assertIn("its rule is `fixed` (hidden)", why(lambda s, a, f: s["parts"][0].update(mode="fixed", shown_when=[])))
        self.assertEqual(why(lambda s, a, f: s["parts"][0].update(mode="fixed", default="visible", shown_when=[])), "")
        # a part store, and what goes with one, is the other rule's
        s, ac, facts = pods()
        self.assertEqual([x["part"] for x in partstores.sensor_parts(s, ac, facts, {"ECM_Pod"})["parts"]], ["FLIR"])
        s["parts"][0].update(mode="shown_when", shown_when=[{"station": "W1S3", "option": "part:ECM_Pod", "group": "", "rack": "", "member": ""}])
        self.assertEqual([x["part"] for x in partstores.sensor_parts(s, ac, facts)["parts"]], ["FLIR"])
        # no scan of the sensors, no stock loadout: nothing
        self.assertEqual(partstores.sensor_parts(s, dict(ac, sensors=None), facts), {"parts": [], "skipped": []})
        self.assertEqual(partstores.sensor_parts(dict(s, presets=[]), ac, facts), {"parts": [], "skipped": []})

    def test_the_build_keeps_stations_and_hash(self):
        sheet, ac = T.lsheet()
        for w in ac["weapon_systems"]:                                            # the launchers far from their mains: no fold
            for st in w["stations"]:
                if st["index"] in (11, 12):
                    st["position"][1] -= 0.61 / config.UNIT_M
        sheet.update(stations_hash="0123456789abcdef", parts=[rule("ECM_Pod", "preset", "visible")])
        ac["sensors"] = [sens(4, "ECM_Pod", "ECM", "RKZ")]
        before = copy.deepcopy(sheet)
        try:
            build.special_stores(sheet, ac, T.STORES, None, {"model": "ok", "near": {}, "part_touch": []})
            self.assertEqual(sheet.pop("part_sensors"), [{"part": "ECM_Pod", "sensors": [4]}])
            self.assertEqual(sheet, before)                                       # stations, hash, layout: untouched; no brought_over_from
            self.assertEqual((build.merge_sheets["t"], build.special_sheets["t"]), (before, before))
            self.assertEqual(build.part_reports["t"]["part_sensors"][0]["part"], "ECM_Pod")
        finally:
            for d in (build.merge_sheets, build.special_sheets, build.part_reports, build.launcher_reports):
                d.pop("t", None)


# ---------------------------------------------------------------------------------------------------- build: bring-over, special
class BuildSide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        T.EndToEnd.setUpClass()
        cls.E = T.EndToEnd

    @classmethod
    def tearDownClass(cls):
        T.EndToEnd.tearDownClass()

    def test_brought_over_from_names_the_sheet_before_the_rules(self):
        s = self.E.third
        self.assertEqual(s["brought_over_from"], [self.E.pre2["stations_hash"]])
        self.assertNotEqual(s["stations_hash"], self.E.pre2["stations_hash"])
        self.assertNotIn("brought_over_from", self.E.pre2)
        self.assertEqual(build.BROUGHT_OVER_BY_PLUGIN, ("usn_ea-6b", "wp_taifun", "wp_taifun_ew", "spa_md500"))

    def test_special_applies_the_rules_to_the_sheet_as_it_is(self):
        E = self.E
        for d in ("scan", "parts"):
            os.makedirs(os.path.join(config.BUILD, d), exist_ok=True)
        scan.dump(os.path.join(config.BUILD, "scan", "aircraft.json"), [E.ac])
        scan.dump(os.path.join(config.BUILD, "scan", "stores.json"), E.stores)
        scan.dump(os.path.join(config.BUILD, "parts", "t_jam.json"), E.facts)
        path = build.write_sheet(copy.deepcopy(E.pre2))
        def sha(p):
            with open(p, "rb") as fh:
                return hashlib.sha1(fh.read()).hexdigest()
        self.assertEqual(partstores.pre_rule_sheet("t_jam"), E.pre2)
        self.assertEqual(build.run_special({"t_jam"}, verbose=False), {"t_jam": "applied"})
        with open(path, encoding="utf-8") as fh:
            self.assertEqual(json.load(fh), json.loads(json.dumps(E.third)))                       # what build makes of it
        for folder in ("stations_special", "stations_merge"):
            with open(os.path.join(config.BUILD, folder, "t_jam.json"), encoding="utf-8") as fh:
                m = json.load(fh)
            self.assertEqual(m.pop("final_sha1"), sha(path), folder)
            self.assertEqual(m, E.pre2, folder)
        # again: the same sheet from the sheet before the rules; the partstores step reads that one too
        self.assertEqual(partstores.pre_rule_sheet("t_jam"), E.pre2)
        self.assertEqual(build.run_special({"t_jam"}, verbose=False), {"t_jam": "unchanged"})
        # an earlier merge sheet (a rack merge) stays what the steps measure
        earlier = dict(E.pre2, notes=[], final_sha1=sha(path))
        build.write_sheet(earlier, os.path.join(config.BUILD, "stations_merge"))
        build.run_special({"t_jam"}, verbose=False)
        with open(os.path.join(config.BUILD, "stations_merge", "t_jam.json"), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh)["notes"], [])
        # without its stations_special sheet a sheet the rules made is left alone
        os.replace(os.path.join(config.BUILD, "stations_special", "t_jam.json"), os.path.join(config.BUILD, "t_jam.kept"))
        self.assertIsNone(partstores.pre_rule_sheet("t_jam"))
        self.assertIn("left as it is", build.run_special({"t_jam"}, verbose=False)["t_jam"])
        # ... and so is one that only rule C changed
        build.write_sheet({"aircraft": "t_c", "stations": [], "notes": [], "part_sensors": [{"part": "ECM_Pod", "sensors": [4]}]})
        self.assertIsNone(partstores.pre_rule_sheet("t_c"))


# ---------------------------------------------------------------------------------------------------- the generated sheets
class GeneratedSheets(unittest.TestCase):
    def sheets(self):
        folder = os.path.join(config.BUILD, "stations")
        if not os.path.isdir(folder):
            self.skipTest("no build/stations")
        out = []
        for fn in sorted(os.listdir(folder)):
            with open(os.path.join(folder, fn), encoding="utf-8") as fh:
                text = fh.read()
            if '"brought_over_from"' in text:
                out.append((fn[:-5], json.loads(text), hashlib.sha1(text.encode("utf-8")).hexdigest()))
        if not out:
            self.skipTest("no sheet of 3.7.20 in build/stations yet")
        return out

    def test_sheets_of_this_batch(self):
        for name, s, sha in self.sheets():
            sp = os.path.join(config.BUILD, "stations_special", name + ".json")
            self.assertTrue(os.path.isfile(sp), name)
            with open(sp, encoding="utf-8") as fh:
                pre = json.load(fh)
            if name in build.BROUGHT_OVER_BY_PLUGIN:
                # 3.7.20d (EA-6B): the 3.7.19 plugin table keeps the 3.7.18 hash (the sheet before the rules); the sheet names the
                # hash 3.7.19 shipped, and a loadout of that hash keeps its own pod picks (EarlierStationsWithPods in PartStores.cs)
                self.assertEqual((pre["final_sha1"], [build.SHIPPED_3719[name]]), (sha, s["brought_over_from"]), name)
                with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugin", "src", "Core", "PartStores.cs"),
                          encoding="utf-8") as fh:
                    cs = fh.read()
                self.assertIn('["%s"] = "%s"' % (name, pre["stations_hash"]), cs, name)
                if s.get("part_stores"):
                    self.assertIn('["%s"] = "%s"' % (name, build.SHIPPED_3719[name]), cs, name)
            else:
                self.assertEqual((pre["final_sha1"], [pre["stations_hash"]]), (sha, s["brought_over_from"]), name)
            by = {st["id"]: st for st in s["stations"]}
            parts = [(st, o) for st in s["stations"] for o in st["options"] if o.get("kind") == "part"]
            rules = {r["name"]: r for r in s["parts"]}
            for st, o in parts:
                p = o["part"]
                r = rules[p["submodel"]]
                self.assertEqual((r["mode"], r["default"]), ("shown_when", "hidden"), (name, r["name"]))
                self.assertEqual(o["id"], "part:" + p["submodel"] + ("#" + p["half"] if p.get("half") else ""), name)
                if p.get("half"):
                    twin = next(x for x in by[st["pair"]]["options"] if x["id"] == p["mirror"])
                    self.assertEqual((twin["part"]["submodel"], twin["part"]["mirror"], {twin["part"]["half"], p["half"]}),
                                     (p["submodel"], o["id"], {"L", "R"}), name)
                    own = ((partstores.load_info().get(name) or {}).get(p["submodel"]) or {}).get("halves") or {}
                    if not any("sensors" in h for h in own.values()):          # 3.7.20b: the table may give a half its own
                        self.assertEqual(twin["part"]["sensors"], p["sensors"], name)
                    halves = {h["side"]: h["stations"] for h in r["split"]["lods"][0]["halves"]}
                    self.assertEqual(halves[p["half"]], [st["id"]], name)
                self.assertTrue(set(p["sensors"]) <= set(s["part_stores"]["sensors"]), name)
            if parts:
                self.assertEqual(sorted({i for _, o in parts for i in o["part"]["sensors"]}), s["part_stores"]["sensors"], name)
            for st in s["stations"]:
                mem = {(m["system"], m["station"]) for m in st["members"]}
                for o in st["options"][1:]:
                    if "companion" in o:
                        self.assertIn((o["companion"]["system"], o["companion"]["station"]), mem, (name, o["id"]))

    def test_part_sensors(self):
        folder = os.path.join(config.BUILD, "stations")
        scanned = os.path.join(config.BUILD, "scan", "aircraft.json")
        if not os.path.isdir(folder) or not os.path.isfile(scanned):
            self.skipTest("no build/stations or no scan")
        got = []
        for fn in sorted(os.listdir(folder)):
            with open(os.path.join(folder, fn), encoding="utf-8") as fh:
                text = fh.read()
            if '"part_sensors"' in text:
                got.append((fn[:-5], json.loads(text), hashlib.sha1(text.encode("utf-8")).hexdigest()))
        if not got:
            self.skipTest("no sheet with part_sensors in build/stations yet")
        with open(scanned, encoding="utf-8") as fh:
            acs = {a["name"]: a for a in json.load(fh)}
        for name, s, sha in got:
            with open(os.path.join(config.BUILD, "stations_special", name + ".json"), encoding="utf-8") as fh:
                pre = json.load(fh)
            self.assertEqual((pre["final_sha1"], pre["stations_hash"]), (sha, s["stations_hash"]), name)
            self.assertNotIn("part_sensors", pre)
            if "brought_over_from" not in s:                                      # rule C alone: stations and options as before
                self.assertEqual([[o["id"] for o in st["options"]] for st in s["stations"]], [[o["id"] for o in st["options"]] for st in pre["stations"]], name)
            rules = {r["name"]: r for r in s["parts"]}
            stores = {o["part"]["submodel"] for st in s["stations"] for o in st["options"] if o.get("kind") == "part"}
            for x in s["part_sensors"]:
                r = rules[x["part"]]
                self.assertEqual((r["mode"], partstores.is_part_store(r), x["part"] in stores), ("preset", False, False), (name, x["part"]))
                mounted = {i["index"]: i["type"] for i in acs[name]["sensors"] if i["mount"] == x["part"]}
                self.assertTrue(x["sensors"] and all(mounted.get(i) in partstores.FOLLOWED for i in x["sensors"]), (name, x))
                self.assertFalse(set(x["sensors"]) & set((s.get("part_stores") or {}).get("sensors", [])), name)

    def test_the_mig_adapters(self):
        got = {name: s for name, s, _ in self.sheets() if name.startswith("wp_mig-2")}
        if not got:
            self.skipTest("no MiG-23 / MiG-27 sheet of 3.7.20")
        for name, s in got.items():
            by = {st["id"]: st for st in s["stations"]}
            self.assertFalse({"W1S8", "W1S9", "W1S10"} & set(by), name)
            tank = next(o for o in by["W1S5"]["options"] if o["id"] == "1.5:wp_fueltank800_f")
            self.assertEqual(tank["companion"], {"system": 1, "station": 10, "value": "wp_ua", "store": "wp_ua", "mass_kg": 60.0}, name)
            self.assertNotIn("companion", next((o for o in by["W1S5"]["options"] if "delta" in o["id"]), {}), name)
        if "wp_mig-27" in got:
            by = {st["id"]: st for st in got["wp_mig-27"]["stations"]}
            self.assertEqual([by[i]["options"][1]["companion"]["station"] for i in ("W1S6", "W1S7")], [8, 9])


if __name__ == "__main__":
    unittest.main()
