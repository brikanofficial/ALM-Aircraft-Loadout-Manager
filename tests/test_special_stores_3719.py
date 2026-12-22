"""ALM 3.7.19 (FORMAT.md 15): part stores (alm2/partstores.py) and launcher stations (alm2/launchers.py).
A small game tree with one aircraft that has both (three jammer pods as sub-models with their sensors and AdditionalMass, and a
launcher on an extra station at the point of the inner pylon), the rules' refusals on synthetic data, and the generated sheets."""
import copy
import hashlib
import json
import os
import shutil
import tempfile
import unittest

import numpy as np

from alm2 import config, ini as I, launchers, partstores, scan
from tests import fixture

AIRCRAFT = """
[General]
UnitType=Aircraft
[Performance]
EmptyMass=10000
MaxFuel=5000
[SensorSystems]
NumberOfSensorSystems=5
[SensorSystem1]
Type=Radar
SystemName=NoseRadar
Mount=Dummy
[SensorSystem2]
Type=ECM
SystemName=AN/TST-9
Mount=Pod_C
[SensorSystem3]
Type=ECM
SystemName=AN/TST-9
Mount=Pod_L
[SensorSystem4]
Type=ECM
SystemName=AN/TST-9
Mount=Pod_R
[SensorSystem5_Spain]
Type=ESM
SystemName=Local
Mount=Dummy
[WeaponSystems]
NumberOfWeaponSystems=1
AvailableLoadouts=Sead,Strike,Empty
Sead_SubModelsToHide=Pod_L,Pod_R
Sead_SensorsToRemove=3,4
Strike_SubModelsToHide=Pod_L,Pod_R,Pod_C
Strike_SensorsToRemove=2,3,4
Empty_SubModelsToHide=Pod_L,Pod_R,Pod_C
Empty_SensorsToRemove=2,3,4
[WeaponSystem1]
Type=Hardpoint
NumberOfStations=7
Station1=-0.05,-0.01,0      // left outer
Station2=-0.03,-0.01,0      // left inner
Station3=0,-0.015,0         // centre
Station4=0.03,-0.01,0       // right inner
Station5=0.05,-0.01,0       // right outer
Station6=-0.03,-0.01,0      // left inner launcher
Station7=0.03,-0.01,0       // right inner launcher
[WeaponSystem1Default]
AdditionalMass=1250
Station2=t_tank
Station4=t_tank
[WeaponSystem1Sead]
AdditionalMass=450
Station1=t_arm
Station5=t_arm
Station2=t_asm
Station4=t_asm
Station6=t_launcher
Station7=t_launcher
[WeaponSystem1Strike]
AdditionalMass=50
Station1=t_tank
Station3=t_tank
Station5=t_tank
Station2=t_bombx
Station4=t_bombx
[WeaponSystem1Empty]
AdditionalMass=50
[Models]
ResourcesFolder=aircraft/t/
ResourcesRoot=t
ResourcesMesh=t
[Submodels]
SubModel1=Pod_C
SubModel2=Pod_L
SubModel3=Pod_R
[Pod_C]
Mesh=t_pod_c
[Pod_L]
Mesh=t_pod_l
[Pod_R]
Mesh=t_pod_r
"""
AMMO = {
    "t_arm": "[General]\nType=Missile\nMass=360\nFOCDate=1983\n[Guidance]\nGuidanceType=4\n",
    "t_asm": "[General]\nType=Missile\nMass=600\nFOCDate=1980\n[Guidance]\nGuidanceType=3\n",
    "t_tank": "[General]\nType=Fueltank\nMass=100\nFuel=900\n",
    "t_bombx": "[General]\nType=Bomb\nMass=500\n",
    "t_launcher": "[General]\nType=Container\nMass=150\n",
}
NEAR = {"Pod_C": ["W1S3"], "Pod_L": ["W1S1"], "Pod_R": ["W1S5"]}


def make():
    tmp = tempfile.mkdtemp(prefix="alm2test3719_")
    base = os.path.join(tmp, "game", "Sea Power_Data", "StreamingAssets", "original")
    fixture.write(base, "aircraft/t_jam.ini", AIRCRAFT)
    for n, t in AMMO.items():
        fixture.write(base, "ammunition/%s.ini" % n, t)
    with open(os.path.join(tmp, "usersettings.ini"), "w") as fh:
        fh.write("[LoadOrder]\nNumberOfModFiles=0\n")
    return tmp


class EndToEnd(unittest.TestCase):
    """scan -> build on the small tree: without parts facts (launcher fold only), with them (part stores too), with clash rows."""

    @classmethod
    def setUpClass(cls):
        from alm2 import build, layers, parts
        from alm2.dates import Dates
        from alm2.icons import Icons
        cls.tmp = make()
        cls.restore = staticmethod(fixture.configure(cls.tmp))
        lay = layers.open_layers()
        cls.ac = scan.scan_aircraft(lay, "t_jam")
        cls.stores = {n: scan.scan_store(lay, n) for n in AMMO}
        dates, icons = Dates(stores=cls.stores), Icons(cls.stores)
        ac = lambda: json.loads(json.dumps(cls.ac))
        build.merge_sheets.pop("t_jam", None)
        cls.first = build.build_sheet(ac(), cls.stores, dates, icons)
        cls.pre = build.merge_sheets.pop("t_jam")              # the sheet as the steps measure it (before the two rules)
        cls.facts = {"signature": parts._signature(cls.ac, cls.pre, cls.stores), "model": "ok", "options": {}, "near": NEAR,
                     "part_touch": [], "part_mesh": ["Pod_C", "Pod_L", "Pod_R"], "part_sides": {}}
        cls.second = build.build_sheet(ac(), cls.stores, dates, icons, facts=copy.deepcopy(cls.facts))
        cls.pre2 = build.merge_sheets.pop("t_jam")
        rename = launchers.detect(cls.pre2, cls.ac, cls.stores)["rename"]
        cands, _ = partstores.candidates(cls.ac, cls.pre2, cls.facts, rename)
        res = {"aircraft": "t_jam", "version": partstores.VERSION, "signature": partstores.signature(cls.ac, cls.pre2, cls.stores, cands, rename),
               "rows": [{"part": "Pod_L", "station": "W1S2", "option": "1.2:t_bombx", "family": "", "count": 0, "kind": "overlap",
                         "distance_m": 0.0, "depth_m": 0.06, "store": "t_bombx"},
                        {"part": "Pod_L", "station": "W1S2", "option": "1.2:t_tank", "family": "", "count": 0, "kind": "overlap",
                         "distance_m": 0.0, "depth_m": 0.04, "store": "t_tank"},
                        {"part": "Pod_C", "station": "W1S6", "option": "1.6:t_launcher", "family": "", "count": 0, "kind": "clearance",
                         "distance_m": 0.03, "depth_m": 0.0, "store": "t_launcher"}]}
        os.makedirs(os.path.join(config.BUILD, "partstores"))
        scan.dump(os.path.join(config.BUILD, "partstores", "t_jam.json"), res)
        cls.third = build.build_sheet(ac(), cls.stores, dates, icons, facts=copy.deepcopy(cls.facts))
        build.merge_sheets.pop("t_jam", None)
        cls.reports = (build.part_reports.pop("t_jam", None), build.launcher_reports.pop("t_jam", None))

    @classmethod
    def tearDownClass(cls):
        cls.restore()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def st(self, sheet, sid):
        return next(s for s in sheet["stations"] if s["id"] == sid)

    def test_scan_records_what_each_sensor_is_mounted_on(self):
        s = self.ac["sensors"]
        self.assertEqual([(x["index"], x["type"], x["system_name"], x["mount"]) for x in s],
                         [(1, "Radar", "NoseRadar", "Dummy"), (2, "ECM", "AN/TST-9", "Pod_C"), (3, "ECM", "AN/TST-9", "Pod_L"),
                          (4, "ECM", "AN/TST-9", "Pod_R")])                 # 5 has only a nation section: no [SensorSystem5]
        self.assertTrue(all(x["nations"] == [] for x in s))
        ini = I.parse_text("[SensorSystems]\nNumberOfSensorSystems=2\n[SensorSystem1]\nType=ECM\nMount=A\n[SensorSystem1_Spain]\nMount=B\n"
                           "[SensorSystem2]\nType=MAD\nSystemName=M\nMount=Dummy\n[SensorSystem3]\nMount=Never\n")
        got = scan.scan_sensors(ini)
        self.assertEqual([x["index"] for x in got], [1, 2])                 # NumberOfSensorSystems decides, as in the game
        self.assertEqual(got[0]["nations"], [{"nation": "Spain", "system_name": "", "mount": "B"}])
        self.assertEqual(scan.scan_sensors(I.parse_text("[General]\nUnitType=Aircraft\n")), [])

    def test_an_existing_scan_gets_the_sensors_without_a_rescan(self):
        from alm2 import layers
        lay = layers.open_layers()
        full = json.loads(json.dumps(self.ac))
        old = {k: v for k, v in full.items() if k != "sensors"}
        drift = dict(json.loads(json.dumps(old)), loadouts=[])              # its file changed since the scan
        gone = dict(json.loads(json.dumps(old)), name="t_gone")
        has = json.loads(json.dumps(full))
        self.assertEqual(scan.add_sensors(lay, [old, drift, gone, has], verbose=False), (["t_jam"], ["t_jam"], ["t_jam"], ["t_gone"]))
        self.assertEqual(old, full)
        self.assertNotIn("sensors", drift)
        self.assertNotIn("sensors", gone)
        self.assertEqual(scan.add_sensors(lay, [old], verbose=False), ([], ["t_jam"], [], []))

    def test_the_steps_keep_the_sheet_as_it_was(self):
        ids = [s["id"] for s in self.pre2["stations"]]
        self.assertIn("W1S6", ids)
        self.assertNotIn("part_stores", self.pre2)
        self.assertEqual({r["mode"] for r in self.pre2["parts"]}, {"preset"})
        self.assertTrue(all(o["kind"] != "part" for s in self.pre2["stations"] for o in s["options"]))
        self.assertEqual(self.st(self.pre2, "W1S6")["kind"], "pod")
        self.assertEqual((self.st(self.pre2, "W1S6")["row"], self.st(self.pre2, "W1S6")["slot_of"]), ("slot", "W1S2"))

    def test_without_parts_facts_only_the_launcher_is_folded(self):
        s = self.first
        self.assertNotIn("part_stores", s)
        self.assertEqual([x["id"] for x in s["stations"]], ["W1S1", "W1S2", "W1S3", "W1S4", "W1S5"])
        self.assertTrue(all(o["kind"] != "part" for st in s["stations"] for o in st["options"]))

    def test_launcher_station_is_folded_into_its_main(self):
        s = self.second
        self.assertEqual([(x["id"], x["name"], x["short"], x["row"]) for x in s["stations"]],
                         [("W1S1", "Left 2", "L2", "main"), ("W1S2", "Left 1", "L1", "main"), ("W1S3", "Center", "C", "main"),
                          ("W1S4", "Right 1", "R1", "main"), ("W1S5", "Right 2", "R2", "main")])
        self.assertEqual([x["order"] for x in s["stations"]], [1, 2, 3, 4, 5])
        m = self.st(s, "W1S2")
        self.assertEqual(m["members"], [{"system": 1, "station": 2}, {"system": 1, "station": 6}])
        comp = {o["id"]: o.get("companion") for o in m["options"][1:]}
        self.assertEqual(comp, {"1.2:t_bombx": None, "1.2:t_tank": None,
                                "1.2:t_asm": {"system": 1, "station": 6, "value": "t_launcher", "store": "t_launcher", "mass_kg": 150.0}})
        self.assertEqual({o["id"]: (o.get("companion") or {}).get("station") for o in self.st(s, "W1S4")["options"][1:]},
                         {"1.4:t_bombx": None, "1.4:t_tank": None, "1.4:t_asm": 7})
        self.assertEqual([o["rack_label"] for o in m["options"][1:]], ["", "", ""])        # the launcher has no label of its own here
        # (the count entries of a station come from step `counts`, which this small tree does not run: LauncherRule.test_fold)
        sead = next(p for p in s["presets"] if p["name"] == "Sead")
        self.assertEqual([(k["station"], k["option"]) for k in sead["picks"]],
                         [("W1S1", "1.1:t_arm"), ("W1S2", "1.2:t_asm"), ("W1S3", "part:Pod_C"), ("W1S4", "1.4:t_asm"), ("W1S5", "1.5:t_arm")])
        self.assertEqual([r["station"] for r in s["layout"]["row"]], ["W1S1", "W1S2", "W1S3", "W1S4", "W1S5"])
        self.assertTrue(all(r["slots"] == [] for r in s["layout"]["row"]))
        self.assertNotIn("t_launcher", [f["id"] for f in s["families"]])
        notes = [n for n in s["notes"] if n["kind"] == "launcher_station"]
        self.assertEqual([n["station"] for n in notes], ["W1S2", "W1S4"])
        self.assertNotEqual(s["stations_hash"], self.pre2["stations_hash"])
        self.assertNotIn("W1S6", json.dumps({k: v for k, v in s.items() if k != "notes"}))

    def test_part_stores_become_options_of_their_station(self):
        s = self.second
        o = next(x for x in self.st(s, "W1S1")["options"] if x["id"] == "part:Pod_L")
        self.assertEqual((o["kind"], o["value"], o["system"], o["station"], o["variants"], o["count"], o["family"], o["loadouts"]),
                         ("part", "", 1, 1, [], 1, "part:an/tst-9", ["Default"]))
        self.assertEqual(o["part"], {"submodel": "Pod_L", "label": "AN/TST-9", "sensors": [3], "mass_kg": 400.0, "icon": "pod_jamming_3",
                                     "mirror": "part:Pod_R"})
        c = next(x for x in self.st(s, "W1S3")["options"] if x["id"] == "part:Pod_C")
        self.assertEqual((c["part"]["sensors"], c["part"]["mass_kg"], c["part"]["mirror"], c["loadouts"]), ([2], 400.0, "", ["Default", "Sead"]))
        self.assertEqual([x["id"] for x in self.st(s, "W1S1")["options"]], ["empty", "part:Pod_L", "1.1:t_tank", "1.1:t_arm"])
        self.assertEqual(self.st(s, "W1S3")["kind"], "pylon")               # was a tank-only station
        f = self.st(s, "W1S1")["families"][0]
        self.assertEqual((f["family"], f["name"], f["type"], f["stepper"], f["default"], f["versions"], f["options"], f["cap"]),
                         ("part:an/tst-9", "AN/TST-9", "part", False, "part:Pod_L", ["part:Pod_L"], ["part:Pod_L"], 1))
        e = f["counts"][0]
        self.assertEqual((e["count"], e["mount"], e["carriage"], e["offered"], e["option"], e["parts_option"], e["parts"], e["ready"], e["system"], e["station"]),
                         (1, "part", "part", True, "part:Pod_L", "part:Pod_L", ["Pod_L"], [], 1, 1))
        sf = next(x for x in s["families"] if x["id"] == "part:an/tst-9")
        self.assertEqual((sf["type"], sf["category"], [(v["store"], v["label"], v["unit_mass_kg"], v["icon"]) for v in sf["versions"]]),
                         ("part", "Pod", [("part:Pod_C", "AN/TST-9", 400.0, "pod_jamming_3"), ("part:Pod_L", "AN/TST-9", 400.0, "pod_jamming_3"),
                                          ("part:Pod_R", "AN/TST-9", 400.0, "pod_jamming_3")]))
        self.assertEqual([x["id"] for x in s["families"]], sorted(x["id"] for x in s["families"]))
        r = next(x for x in s["parts"] if x["name"] == "Pod_R")
        self.assertEqual((r["mode"], r["default"], r["shown_when"], r["hidden_when"], r["exact"]),
                         ("shown_when", "hidden", [{"station": "W1S5", "option": "part:Pod_R", "group": "", "rack": "", "member": ""}], [], True))
        self.maxDiff = None
        self.assertEqual(s["part_stores"], {"sensors": [2, 3, 4], "base_mass_kg": 50.0, "mass_system": 1,
                                            "options": [{"station": "W1S1", "option": "part:Pod_L"}, {"station": "W1S3", "option": "part:Pod_C"},
                                                        {"station": "W1S5", "option": "part:Pod_R"}], "presets": 4, "presets_reproduced": 4})
        picks = {p["name"]: [k["option"] for k in p["picks"] if k["option"].startswith("part:")] for p in s["presets"]}
        self.assertEqual(picks, {"Default": ["part:Pod_L", "part:Pod_C", "part:Pod_R"], "Sead": ["part:Pod_C"], "Strike": [], "Empty": []})
        for p, q in zip(s["presets"], self.pre2["presets"]):                # everything but the picks stays verbatim
            self.assertEqual({k: v for k, v in p.items() if k != "picks"}, {k: v for k, v in q.items() if k != "picks"})
        self.assertEqual(s["parts_check"]["presets_reproduced"], 4)
        self.assertIn("part_stores_not_measured", [n["kind"] for n in s["notes"]])

    def test_every_stock_preset_is_reproduced_by_the_picks(self):
        from alm2 import parts
        s = self.second
        opt = {(st["id"], o["id"]): o for st in s["stations"] for o in st["options"]}
        ps = [o["part"] for st in s["stations"] for o in st["options"] if o["kind"] == "part"]
        for pr in s["presets"]:
            picks = {k["station"]: opt[(k["station"], k["option"])] for k in pr["picks"]}
            for r in s["parts"]:
                self.assertEqual(parts.part_visible(r, picks), r["name"] not in pr["hide"], (pr["name"], r["name"]))
            picked = {o["part"]["submodel"] for o in picks.values() if o["kind"] == "part"}
            removed = sorted(i for p in ps if p["submodel"] not in picked for i in p["sensors"])
            self.assertEqual(",".join(map(str, removed)), pr["sensors_to_remove"])
            mass = s["part_stores"]["base_mass_kg"] + sum(p["mass_kg"] for p in ps if p["submodel"] in picked)
            self.assertEqual(mass, sum(float(e["value"]) for e in pr["extras"] if e["key"] == "AdditionalMass"))

    def test_clash_rows_of_the_part_stores(self):
        s = self.third
        self.assertNotIn("part_stores_not_measured", [n["kind"] for n in s["notes"]])
        rows = {(c["a"], c["a_option"], c["b"], c["b_option"]): c for c in s["conflicts"]}
        bomb = rows[("W1S1", "part:Pod_L", "W1S2", "1.2:t_bombx")]
        self.assertEqual((bomb["kind"], bomb["depth_m"], bomb["enforce"], bomb["in_stock"], bomb["b_store"]), ("overlap", 0.06, True, [], "t_bombx"))
        tank = rows[("W1S1", "part:Pod_L", "W1S2", "1.2:t_tank")]            # Default carries both: stock is the baseline
        self.assertEqual((tank["enforce"], tank["in_stock"]), (False, ["Default"]))
        # the launcher's row moved to the option that carries it, in station order
        asm = rows[("W1S2", "1.2:t_asm", "W1S3", "part:Pod_C")]
        self.assertEqual((asm["kind"], asm["distance_m"], asm["in_stock"], asm["enforce"]), ("clearance", 0.03, ["Sead"], False))
        self.assertEqual(len(rows), 3)
        ent = self.st(s, "W1S1")["families"][0]["counts"][0]
        self.assertEqual(ent["clears"], [{"count": 0, "family": "", "option": "1.2:t_bombx", "station": "W1S2"}])
        # (the clears on the other station's count entries: PartStoreRule.test_apply_writes_the_clash_rows_both_ways)

    def test_reports(self):
        prep, lrep = self.reports
        self.assertEqual([x["submodel"] for x in prep["applied"]], ["Pod_L", "Pod_C", "Pod_R"])
        self.assertEqual((prep["measured"], prep["clash_rows"], prep["presets_reproduced"]), (True, 3, 4))
        self.assertEqual([(x["launcher"], x["main"], x["game"]) for x in lrep["folded"]], [("W1S6", "W1S2", "1.6"), ("W1S7", "W1S4", "1.7")])
        self.assertEqual(lrep["folded"][0]["without"], ["1.2:t_bombx", "1.2:t_tank"])


# ---------------------------------------------------------------------------------------------------- part stores, synthetic
def opt(k, j, store, kind="weapon"):
    return {"id": "%d.%d:%s" % (k, j, store), "system": k, "station": j, "value": store, "datebased": "", "group": "", "count": 1, "kind": kind,
            "variants": [{"store": store, "mass_kg": 100.0}], "nations": [], "loadouts": [], "family": store, "family_count": 1,
            "rack": "", "rack_label": ""}


def station(sid, k, j, x, options, pair="", order=0):
    return {"id": sid, "order": order, "name": sid, "kind": "pylon", "side": "C" if abs(x) < 0.02 else ("L" if x < 0 else "R"), "pair": pair,
            "bay": False, "capacity": 1, "pos_m": [x, -0.5, 0.0], "members": [{"system": k, "station": j}], "stock_name": "",
            "options": [{"id": "empty", "system": 0, "station": 0, "value": "", "kind": "", "variants": [], "group": ""}] + options,
            "families": []}


def preset(name, picks, hide=(), remove="", mass=None):
    return {"name": name, "nation": "", "picks": [{"station": s, "option": o} for s, o in picks], "hide": list(hide), "sensors_to_remove": remove,
            "extras": [] if mass is None else [{"system": 1, "key": "AdditionalMass", "value": str(mass)}]}


def prule(name):
    return {"name": name, "mode": "preset", "default": "visible", "shown_when": [], "hidden_when": [], "basis": "", "exact": True, "differs": []}


def sens(i, mount, typ="ECM", name="J"):
    return {"index": i, "type": typ, "system_name": name, "mount": mount, "nations": []}


class PartStoreRule(unittest.TestCase):
    def setUp(self):
        self.sheet = {"stations": [station("W1S1", 1, 1, -3.0, [opt(1, 1, "arm")], "W1S2", 1), station("W1S2", 1, 2, 3.0, [opt(1, 2, "arm")], "W1S1", 2)],
                      "parts": [prule("PL"), prule("PR")],
                      "presets": [preset("Default", [], [], "", 800), preset("Sead", [("W1S1", "1.1:arm"), ("W1S2", "1.2:arm")], ["PL", "PR"], "2,3"),
                                  preset("Empty", [], ["PL", "PR"], "2,3")]}
        self.ac = {"name": "t", "sensors": [sens(1, "Dummy", "Radar"), sens(2, "PL"), sens(3, "PR")]}
        self.facts = {"model": "ok", "near": {"PL": ["W1S1"], "PR": ["W1S2"]}}
        self._plain = copy.deepcopy(self.sheet)

    def cands(self):
        return partstores.candidates(self.ac, self.sheet, self.facts)

    @property
    def sheet_before(self):
        s = copy.deepcopy(self._plain)
        s.update(families=[{"id": "arm"}], conflicts=[], notes=[])
        return s

    @property
    def cands_before(self):
        return partstores.candidates(self.ac, self._plain, self.facts)

    def test_two_pods_that_always_go_together_share_their_mass(self):
        c, rep = self.cands()
        self.assertEqual([(x["submodel"], x["station"], x["sensors"], x["mass_kg"], x["mirror"], x["family"]) for x in c],
                         [("PL", "W1S1", [2], 400.0, "part:PR", "part:j"), ("PR", "W1S2", [3], 400.0, "part:PL", "part:j")])
        self.assertEqual((rep["base_mass_kg"], rep["sensors"], rep["mass_system"], rep["reason"]), (0.0, [2, 3], 1, ""))

    def test_a_constant_base_mass_is_kept_apart(self):
        for pr, v in zip(self.sheet["presets"], (600, -200, -200)):
            pr["extras"] = [{"system": 1, "key": "AdditionalMass", "value": str(v)}]
        c, rep = self.cands()
        self.assertEqual(([x["mass_kg"] for x in c], rep["base_mass_kg"]), ([400.0, 400.0], -200.0))

    def test_sensors_not_removed_with_their_part_no_longer_stop_the_rule(self):
        # 3.7.20: stock that contradicts itself is listed (apply: stock_differs), the pods are stores all the same
        self.sheet["presets"][1]["sensors_to_remove"] = "2"
        c, rep = self.cands()
        self.assertEqual(([x["submodel"] for x in c], rep["reason"]), (["PL", "PR"], ""))

    def test_additional_mass_that_no_constant_explains_stops_the_rule(self):
        self.sheet["presets"][2]["extras"] = [{"system": 1, "key": "AdditionalMass", "value": "70"}]
        c, rep = self.cands()
        self.assertEqual(c, [])
        self.assertIn("AdditionalMass is not one base value", rep["reason"])

    def test_mass_that_cannot_be_told_from_the_base_stops_the_rule(self):
        self.sheet["presets"] = [preset("Default", [], [], "", 800)]          # the parts are never hidden: base or pods?
        c, rep = self.cands()
        self.assertEqual(c, [])
        self.assertIn("cannot be split", rep["reason"])

    def test_different_equipment_that_always_goes_together(self):
        self.ac["sensors"][2] = sens(3, "PR", "Radar", "Other")
        c, rep = self.cands()
        self.assertEqual(c, [])
        self.assertIn("different equipment", rep["reason"])

    def test_parts_that_are_left_as_they_are(self):
        self.sheet["parts"] += [prule("Far"), prule("Two"), prule("Door"), prule("Shown"), prule("Dip"), prule("Plain")]
        self.sheet["stations"].append(dict(station("W1S8", 1, 8, 0.0, [opt(1, 8, "buoy", "buoy")], "", 4), kind="buoy", bay=True))
        self.facts["near"]["Dip"] = ["W1S8"]
        self.sheet["parts"].append(dict(prule("Rack"), mode="shown_when"))
        self.sheet["stations"].append(station("W1S3", 1, 3, 0.0, [opt(1, 3, "tank", "tank")], "", 3))
        self.facts["near"].update({"Two": ["W1S1", "W1S2"], "Door": ["W1S3"], "Shown": ["W1S3"], "Rack": ["W1S3"], "Plain": ["W1S3"]})
        self.ac["sensors"] += [sens(4, "Shown"), sens(5, "Rack")]
        self.sheet["presets"].append(preset("Ferry", [("W1S3", "1.3:tank")], ["PL", "PR", "Door", "Far", "Two", "Dip"], "2,3"))     # Shown stays on with the tank
        c, rep = self.cands()
        self.assertEqual([x["submodel"] for x in c], ["PL", "PR"])
        why = {x["part"]: x["reason"] for x in rep["skipped"]}
        self.assertIn("sits at no hardpoint station", why["Far"])
        self.assertIn("only bay / buoy stations within 0.30 m of its mesh (W1S8)", why["Dip"])
        self.assertIn("within 0.30 m of 2 stations", why["Two"])
        self.assertIn("no sensor is mounted on it", why["Door"])
        self.assertIn("stock shows it with a store on W1S3 (Ferry)", why["Plain"])     # no sensor: the strict rule of 3.7.19
        # 3.7.20: a sensor makes a part a store whatever its rule mode and whatever stock shows beside it - but two at one station?
        self.assertIn("2 parts with sensors at W1S3 (Rack, Shown): not one store", why["Shown"])
        self.assertIn("2 parts with sensors at W1S3", why["Rack"])

    def test_no_sensor_field_or_no_geometry(self):
        ac = {"name": "t"}
        c, rep = partstores.candidates(ac, self.sheet, self.facts)
        self.assertEqual(c, [])
        self.assertIn("no `sensors` field", rep["reason"])
        c, rep = partstores.candidates(self.ac, self.sheet, None)
        self.assertEqual(c, [])
        self.assertTrue(all("no parts geometry" in x["reason"] for x in rep["skipped"]))
        self.assertEqual(partstores.candidates(self.ac, dict(self.sheet, parts=[]), self.facts)[0], [])

    def test_a_nation_section_that_moves_a_sensor(self):
        self.ac["sensors"][1]["nations"] = [{"nation": "Spain", "system_name": "J", "mount": "Dummy"}]
        c, rep = self.cands()
        self.assertEqual([x["submodel"] for x in c], ["PR"])                  # PL is left; PR alone: 800 kg in Default
        self.assertEqual(c[0]["mass_kg"], 800.0)

    def test_a_launcher_station_counts_as_its_main(self):
        self.facts["near"]["PL"] = ["W1S1", "W1S9"]
        c, _ = partstores.candidates(self.ac, self.sheet, self.facts, {"W1S9": "W1S1"})
        self.assertEqual([x["station"] for x in c], ["W1S1", "W1S2"])

    def test_apply_writes_the_clash_rows_both_ways(self):
        bomb, tank = opt(1, 3, "bomb"), opt(1, 3, "tank", "tank")
        C = station("W1S3", 1, 3, 0.0, [tank, bomb], "", 2)
        C["families"] = [fam(tank), dict(fam(bomb), versions=["bomb"])]
        C["families"][1]["counts"].append(entry(bomb, count=2, option="", source="derived"))
        C["families"][1]["counts"].append(entry(bomb, count=3, option="", source="derived", offered=False))
        self.sheet["stations"].insert(1, C)
        self.sheet["stations"][2]["order"] = 3
        self.sheet["presets"][0]["picks"] = [{"station": "W1S3", "option": "1.3:tank"}]          # Default: both pods and the tank
        self.sheet.update(families=[{"id": "arm"}, {"id": "bomb"}, {"id": "tank"}], conflicts=[], notes=[])
        cands, rep = self.cands()
        row = lambda part, sid, kind, **kw: dict({"part": part, "station": sid, "option": "", "family": "", "count": 0, "kind": kind,
                                                  "distance_m": 0.0 if kind == "overlap" else 0.03, "depth_m": 0.07 if kind == "overlap" else 0.0,
                                                  "store": "bomb"}, **kw)
        res = {"signature": "S", "rows": [row("PL", "W1S3", "overlap", option="1.3:bomb"), row("PL", "W1S3", "overlap", family="bomb", count=2),
                                          row("PL", "W1S3", "overlap", family="bomb", count=3),          # not offered: nothing to clear
                                          row("PL", "W1S3", "clearance", family="bomb", count=2),        # only an overlap blocks an entry
                                          row("PR", "W1S3", "overlap", option="1.3:tank", store="tank"), # Default carries both
                                          row("PR", "W1S3", "clearance", option="1.3:bomb"),
                                          row("PR", "W1S3", "overlap", option="1.3:gone"), row("PX", "W1S3", "overlap", option="1.3:bomb"),
                                          row("PL", "W1S1", "overlap", option="1.1:arm")]}
        old = partstores.signature
        partstores.signature = lambda *a, **k: "S"
        try:
            out = partstores.apply(self.sheet, dict(self.ac, layer="base"), {}, None, cands, rep, res)
            stale = partstores.apply(copy.deepcopy(self.sheet_before), dict(self.ac, layer="base"), {}, None, *self.cands_before, dict(res, signature="old"))
        finally:
            partstores.signature = old
        self.assertEqual((out["measured"], out["clash_rows"], stale["measured"], stale["clash_rows"]), (True, 4, False, 0))
        rows = [(c["a"], c["a_option"], c["b"], c["b_option"], c["kind"], c["enforce"], c["in_stock"], c["a_store"], c["b_store"]) for c in self.sheet["conflicts"]]
        self.assertEqual(rows, [("W1S1", "part:PL", "W1S3", "1.3:bomb", "overlap", True, [], "", "bomb"),
                                ("W1S3", "1.3:tank", "W1S2", "part:PR", "overlap", False, ["Default"], "tank", ""),
                                ("W1S3", "1.3:bomb", "W1S2", "part:PR", "clearance", True, [], "bomb", "")])
        mine = self.sheet["stations"][0]["families"][0]["counts"][0]
        self.assertEqual(mine["clears"], [{"count": 0, "family": "", "option": "1.3:bomb", "station": "W1S3"},
                                          {"count": 2, "family": "bomb", "option": "", "station": "W1S3"}])
        back = {"count": 0, "family": "", "option": "part:PL", "station": "W1S1"}
        b1, b2, b3 = C["families"][1]["counts"]
        self.assertEqual((b1["clears"], b2["clears"], b3["clears"]), ([back], [back], []))
        self.assertEqual(C["families"][0]["counts"][0]["clears"], [])                    # the tank and pod R: stock carries them together
        self.assertEqual(self.sheet["stations"][2]["families"][0]["counts"][0]["clears"], [])
        self.assertEqual([p["picks"] for p in self.sheet["presets"]],
                         [[{"station": "W1S1", "option": "part:PL"}, {"station": "W1S3", "option": "1.3:tank"}, {"station": "W1S2", "option": "part:PR"}],
                          [{"station": "W1S1", "option": "1.1:arm"}, {"station": "W1S2", "option": "1.2:arm"}], []])
        self.assertEqual([n["kind"] for n in self.sheet["notes"]], ["part_stores"])
        self.assertEqual([f["id"] for f in self.sheet["families"]], ["arm", "bomb", "part:j", "tank"])

    def test_names(self):
        self.assertEqual(partstores.family_id("AN/ALQ-99"), "part:an/alq-99")
        self.assertEqual(partstores.family_id("Type 195 | M"), "part:type-195-/-m")
        self.assertEqual(partstores.option_id("ALQ-99_Pod_L"), "part:ALQ-99_Pod_L")
        self.assertEqual(partstores._plain_name("ALQ-99_Pod_L"), "ALQ-99 Pod")
        self.assertEqual(partstores._plain_name("Pod"), "Pod")

    def test_icons_follow_the_container_rule(self):
        from alm2 import icons
        ic = icons.Icons({})
        self.assertEqual([ic.part_icon(t) for t in (["ECM"], ["MAD"], [], ["Radar"], ["LaserDesignator", "Infrared"], ["ESM"])],
                         ["pod_jamming_3", "pod_generic_3", "pod_generic_3", "pod_datalink_3", "pod_targeting_advanced_3", "pod_elint_3"])
        self.assertEqual(ic.part_icon(["ECM"], 1960), "pod_jamming_1")
        self.assertEqual(icons.sensor_base(["infrared", "infrared"]), "pod_recon")
        self.assertIsNone(icons.sensor_base(["mad"]))


class Measure(unittest.TestCase):
    """partstores.measure: the part's mesh against the other stations' stores, as two stores are measured."""

    def box(self, lo, hi):
        x0, y0, z0 = lo
        x1, y1, z1 = hi
        v = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], np.float32)
        f = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6), (1, 2, 6), (1, 6, 5), (0, 4, 7), (0, 7, 3)]
        return v[np.array(f)]

    def test_rows(self):
        from alm2 import geo
        part = self.box((-0.2, -0.2, -1.0), (0.2, 0.2, 1.0))
        where = {"near": (0.23, 0.63), "deep": (0.10, 0.50), "far": (0.80, 1.20), "own": (-0.1, 0.1)}
        ac = {"name": "t", "model": {}, "submodels": [], "weapon_systems": [], "optional_parts": ["P"]}
        sts = [station("W1S1", 1, 1, 0.0, [opt(1, 1, "own")], order=1), station("W1S2", 1, 2, 0.4, [opt(1, 2, "near"), opt(1, 2, "deep"), opt(1, 2, "far")], order=2)]
        sheet = {"stations": sts}
        outer = self

        class Lib:
            def instances(self, ac_, o):
                x0, x1 = where[o["store"]]
                t = outer.box((x0, -0.2, -1.0), (x1, 0.2, 1.0))
                return [{"pieces": [{"store": o["store"], "tris": t, "pts": geo.sample(t, 0.02), "step": 0.02}]}]

            def get(self, name):
                return None

        old = geo.assemble
        geo.assemble = lambda models, ac_, keep_optional=False: [{"name": "P", "cls": "body", "optional": True, "tris": part}]
        try:
            rows = partstores.measure(None, Lib(), ac, sheet, {}, [{"submodel": "P", "station": "W1S1"}])
        finally:
            geo.assemble = old
        got = {r["option"]: (r["kind"], r["station"], r["store"]) for r in rows}
        self.assertEqual(got, {"1.2:near": ("clearance", "W1S2", "near"), "1.2:deep": ("overlap", "W1S2", "deep")})
        near = next(r for r in rows if r["option"] == "1.2:near")
        self.assertTrue(0.0 <= near["distance_m"] <= 0.04 and near["depth_m"] == 0.0, near)
        self.assertGreaterEqual(next(r for r in rows if r["option"] == "1.2:deep")["depth_m"], 0.05)


# ---------------------------------------------------------------------------------------------------- launcher stations, synthetic
def lopt(k, j, store="aku"):
    return dict(opt(k, j, store, "pod"), rack_label="AKU")


def entry(o, **kw):
    e = {"count": 1, "offered": True, "option": o["id"], "parts_option": o["id"], "source": "stock", "system": o["system"], "station": o["station"],
         "clears": [], "parts": [], "rack_label": "", "rack_mass_kg": 0.0}
    e.update(kw)
    return e


def fam(*options, **kw):
    return dict({"family": options[0]["family"], "options": [o["id"] for o in options], "counts": [entry(o) for o in options[:1]]}, **kw)


STORES = {"aku": {"type": "container", "round": "", "container_sensors": [], "container_weapons": [], "supply": False},
          "pod": {"type": "container", "round": "", "container_sensors": ["ecm"], "container_weapons": [], "supply": False}}


def lsheet():
    """Left / right inner pylons (2.5 / 2.6) with their launcher stations 2.11 / 2.12 and an outer station (2.1) next to the left one."""
    a11, a13, a14, tank = opt(2, 5, "as11"), opt(2, 5, "as13"), opt(2, 5, "as14"), opt(2, 5, "tank", "tank")
    b11, b13, b14, btank = opt(2, 6, "as11"), opt(2, 6, "as13"), opt(2, 6, "as14"), opt(2, 6, "tank", "tank")
    la, lb, out = lopt(2, 11), lopt(2, 12), opt(2, 1, "bomb")
    M5 = dict(station("W2S5", 2, 5, -1.4, [tank, a11, a13, a14], "W2S6", 2), name="Left 1", families=[fam(tank), fam(a11), fam(a13), fam(a14)])
    M6 = dict(station("W2S6", 2, 6, 1.4, [btank, b11, b13, b14], "W2S5", 4), name="Right 1", families=[fam(btank), fam(b11), fam(b13), fam(b14)])
    L11 = dict(station("W2S11", 2, 11, -1.4, [la], "W2S12", 3), name="Left 2", kind="pod", families=[fam(la)])
    L12 = dict(station("W2S12", 2, 12, 1.4, [lb], "W2S11", 5), name="Right 2", kind="pod", families=[fam(lb)])
    O1 = dict(station("W2S1", 2, 1, -3.7, [out], "", 1), name="Left 3", families=[fam(out)])
    both = [("W2S11", la["id"]), ("W2S12", lb["id"])]
    sheet = {"aircraft": "t", "stations": [O1, M5, L11, M6, L12],
             "presets": [preset("Default", [("W2S5", a13["id"]), ("W2S6", b13["id"])] + both, ["Rack"]),
                         preset("Sead", [("W2S1", out["id"]), ("W2S5", a11["id"]), ("W2S6", b11["id"])] + both),
                         preset("Strike", [("W2S5", a14["id"]), ("W2S6", b14["id"])], ["Rack"]),
                         preset("Ferry", [("W2S5", tank["id"]), ("W2S6", btank["id"])], ["Rack"])],
             "conflicts": [], "parts": [], "parts_check": {"presets": 4, "presets_reproduced": 4, "differences": 0},
             "families": [{"id": x} for x in ("aku", "as11", "as13", "as14", "bomb", "tank")], "geometry": {"airframe": []}, "notes": [],
             "strip": {"points": [{"station": s} for s in ("W2S1", "W2S5", "W2S11", "W2S6", "W2S12")],
                       "columns": [{"kind": "station", "slots": [{"station": "W2S1", "position": ""}]},
                                   {"kind": "split", "slots": [{"station": "W2S5", "position": "upper"}, {"station": "W2S11", "position": "lower"}]}]}}
    pos = {1: (-0.055, -0.01, 0.0), 5: (-0.0214, -0.0068, 0.02), 6: (0.0214, -0.0068, 0.02), 11: (-0.0214, -0.0068, 0.02), 12: (0.0214, -0.0068, 0.02)}
    ac = {"name": "t", "weapon_systems": [{"index": 2, "hardpoint": True,
                                           "stations": [{"index": j, "position": list(p), "rotation": [1.0, 0.0, 0.0]} for j, p in sorted(pos.items())]}]}
    return sheet, ac


class LauncherRule(unittest.TestCase):
    def setUp(self):
        self.sheet, self.ac = lsheet()

    def detect(self):
        return launchers.detect(self.sheet, self.ac, STORES)

    def test_detects_the_pair_and_what_stock_loads_with_it(self):
        p = self.detect()
        self.assertEqual(p["rename"], {"W2S11": "W2S5", "W2S12": "W2S6"})
        self.assertEqual(p["folds"][0], {"launcher": "W2S11", "main": "W2S5", "game": [2, 11], "distance_m": 0.0,
                                         "paired": {"2.5:as13": "2.11:aku", "2.5:as11": "2.11:aku"}})
        self.assertEqual(p["skipped"], [])

    def test_a_pod_with_a_sensor_or_a_dated_or_national_launcher_is_no_launcher(self):
        for change in (lambda o: o["variants"][0].update(store="pod"), lambda o: o.update(datebased="DateBased_X"), lambda o: o.update(nations=["Spain"])):
            sheet, ac = lsheet()
            change(sheet["stations"][2]["options"][1])
            p = launchers.detect(sheet, ac, STORES)
            self.assertEqual(p["folds"], [])
            self.assertIn("its mirror station W2S11 is no launcher station", [x["reason"] for x in p["skipped"]])

    def test_stock_evidence_that_is_not_clear_cut(self):
        self.sheet["presets"].append(preset("Odd", [("W2S5", "2.5:as13"), ("W2S6", "2.6:as13")]))      # AS-13 also without it
        why = [x["reason"] for x in self.detect()["skipped"]]
        self.assertEqual(self.detect()["folds"], [])
        self.assertIn("stock loads 2.5:as13 with the launcher and without it", why)
        sheet, ac = lsheet()
        sheet["presets"].append(preset("Alone", [("W2S11", "2.11:aku"), ("W2S12", "2.12:aku")]))
        self.assertIn("stock loads it without a store on W2S5 (Alone)", [x["reason"] for x in launchers.detect(sheet, ac, STORES)["skipped"]])
        sheet, ac = lsheet()
        sheet["stations"][1]["families"][1]["options"].append("2.5:as14")                                 # one family, half of it paired
        self.assertTrue(any("by some stock options only" in x["reason"] for x in launchers.detect(sheet, ac, STORES)["skipped"]))

    def test_a_launcher_near_its_main_is_folded_too(self):
        # 3.7.20 (rule B'): not at the main's point, but the main is the only station within 0.60 m (tests/test_special_stores_3720)
        for w in self.ac["weapon_systems"]:
            for s in w["stations"]:
                if s["index"] in (11, 12):
                    s["position"][1] -= 0.0038                              # 0.255 m lower
        p = self.detect()
        self.assertEqual([(x["launcher"], x["main"], x["distance_m"]) for x in p["folds"]], [("W2S11", "W2S5", 0.255), ("W2S12", "W2S6", 0.255)])
        self.assertEqual(p["skipped"], [])

    def test_another_rotation_at_the_same_point(self):
        # not "the same spot" for the rule of 3.7.19, but the only station within 0.60 m: its main by the rule of 3.7.20
        self.ac["weapon_systems"][0]["stations"][3]["rotation"] = [10.0, 0.0, 0.0]                     # 2.11
        self.assertEqual([(x["launcher"], x["main"]) for x in self.detect()["folds"]], [("W2S11", "W2S5"), ("W2S12", "W2S6")])

    def test_fold(self):
        s = self.sheet
        # the launcher also clashes with the outer station's bomb, a generated entry of the outer station clears it, a part is
        # shown with it, and it passes through the rack that the AS-11 shows
        s["conflicts"] = [
            {"a": "W2S5", "a_option": "2.5:as14", "b": "W2S11", "b_option": "2.11:aku", "kind": "overlap", "enforce": True, "a_store": "as14", "b_store": "aku"},
            {"a": "W2S5", "a_option": "2.5:as11", "b": "W2S11", "b_option": "2.11:aku", "kind": "part", "part": "Rack", "enforce": False, "a_store": "", "b_store": ""},
            {"a": "W2S1", "a_option": "2.1:bomb", "b": "W2S11", "b_option": "2.11:aku", "kind": "overlap", "enforce": True, "a_store": "bomb", "b_store": "aku"},
            {"a": "W2S1", "a_option": "2.1:bomb", "b": "W2S5", "b_option": "2.5:tank", "kind": "clearance", "enforce": False, "a_store": "bomb", "b_store": "tank"}]
        s["stations"][0]["families"][0]["counts"].append(entry(s["stations"][0]["options"][1], count=2, source="derived", option="",
                                                               clears=[{"count": 0, "family": "", "option": "2.11:aku", "station": "W2S11"}]))
        s["stations"][1]["families"][3]["counts"][0]["clears"] = [{"count": 0, "family": "", "option": "2.11:aku", "station": "W2S11"}]
        # an arrangement of the AS-13 on ALM's own rack, and one that has a companion already: both keep what they have
        a13 = s["stations"][1]["options"][3]
        s["stations"][1]["families"][2]["counts"] += [entry(a13, count=2, option="", source="derived", rack_own=True, rack_mass_kg=40.0),
                                                      entry(a13, count=3, option="", source="overlay", rack_mass_kg=55.0,
                                                            companion={"system": 2, "station": 9, "value": "shell"})]
        s["stations"][2]["families"][0]["counts"][0]["clears"] = [{"count": 2, "family": "bomb", "option": "", "station": "W2S1"},
                                                                 {"count": 0, "family": "", "option": "2.5:as14", "station": "W2S5"}]
        s["parts"] = [{"name": "Rack", "mode": "shown_when", "default": "hidden", "basis": "b", "exact": True, "differs": [], "hidden_when": [],
                       "shown_when": [{"station": "W2S5", "option": "2.5:as11", "group": "", "rack": "", "member": ""}], "show_with": []},
                      {"name": "Shoe", "mode": "shown_when", "default": "hidden", "basis": "", "exact": True, "differs": [], "hidden_when": [],
                       "shown_when": [{"station": "W2S11", "option": "", "group": "*", "rack": "", "member": ""}], "show_with": ["W2S11"]}]
        s["presets"][1]["hide"] = []                                        # Sead shows the rack with the AS-11
        s["stations"][1]["families"][1]["counts"][0]["parts"] = ["Rack"]
        s["geometry"]["airframe"] = [{"station": "W2S11", "option": "2.11:aku"}, {"station": "W2S5", "option": "2.5:as11"}]
        rep = launchers.fold(s, self.ac, STORES, self.detect())
        self.assertEqual(rep["gone"], ["W2S11", "W2S12"])
        self.assertEqual([(x["id"], x["name"], x["order"], x["pair"]) for x in s["stations"]],
                         [("W2S1", "Left 2", 1, ""), ("W2S5", "Left 1", 2, "W2S6"), ("W2S6", "Right 1", 3, "W2S5")])
        m = s["stations"][1]
        self.assertEqual(m["members"], [{"system": 2, "station": 5}, {"system": 2, "station": 11}])
        self.assertEqual([(o["id"], (o.get("companion") or {}).get("value"), o["rack_label"]) for o in m["options"][1:]],
                         [("2.5:tank", None, ""), ("2.5:as11", "aku", "AKU"), ("2.5:as13", "aku", "AKU"), ("2.5:as14", None, "")])
        e11 = m["families"][1]["counts"][0]
        self.assertEqual((e11["companion"], e11["rack_mass_kg"], e11["rack_label"], e11["parts"]),
                         ({"system": 2, "station": 11, "value": "aku", "store": "aku", "mass_kg": 100.0}, 100.0, "AKU", []))
        self.assertNotIn("companion", m["families"][3]["counts"][0])
        e13, own, shell = m["families"][2]["counts"]
        self.assertEqual((e13["companion"]["station"], e13["rack_mass_kg"]), (11, 100.0))
        self.assertEqual(("companion" in own, own["rack_mass_kg"], shell["companion"], shell["rack_mass_kg"]),
                         (False, 40.0, {"system": 2, "station": 9, "value": "shell"}, 55.0))
        self.assertEqual(rep["own_rack_entries"], ["W2S5 as13 x2", "W2S5 as13 x3"])
        self.assertEqual((e13["clears"], own["clears"], shell["clears"]), ([{"count": 2, "family": "bomb", "option": "", "station": "W2S1"}], [], []))
        # the launcher's clear of the outer station's entry now belongs to the entries that carry it; the one inside the pair is gone
        self.assertEqual(e11["clears"], [{"count": 2, "family": "bomb", "option": "", "station": "W2S1"}])
        self.assertEqual(m["families"][3]["counts"][0]["clears"], [])
        self.assertEqual(s["stations"][0]["families"][0]["counts"][1]["clears"],
                         [{"count": 0, "family": "", "option": "2.5:as13", "station": "W2S5"}, {"count": 0, "family": "", "option": "2.5:as11", "station": "W2S5"}])
        rows = [(c["a"], c["a_option"], c["b"], c["b_option"], c["kind"], c["enforce"]) for c in s["conflicts"]]
        self.assertEqual(rows, [("W2S1", "2.1:bomb", "W2S5", "2.5:tank", "clearance", False),
                                ("W2S1", "2.1:bomb", "W2S5", "2.5:as13", "overlap", True), ("W2S1", "2.1:bomb", "W2S5", "2.5:as11", "overlap", True)])
        self.assertEqual([(k["station"], k["option"]) for k in s["presets"][0]["picks"]], [("W2S5", "2.5:as13"), ("W2S6", "2.6:as13")])
        rack, shoe = s["parts"]
        self.assertEqual(rack["shown_when"], [])                            # the AS-11 rides on the launcher that passes through it
        self.assertEqual([(d["loadout"], d["stock"], d["rule"], d["reason"]) for d in rack["differs"]], [("Sead", "visible", "hidden", "stock_shows_unused")])
        self.assertFalse(rack["exact"])
        self.assertIn("launcher station folded", rack["basis"])
        self.assertEqual(shoe["shown_when"], [{"station": "W2S5", "option": "2.5:as13", "group": "", "rack": "", "member": ""},
                                              {"station": "W2S5", "option": "2.5:as11", "group": "", "rack": "", "member": ""}])
        self.assertEqual(s["parts_check"], {"presets": 4, "presets_reproduced": 3, "differences": 1})
        self.assertEqual(s["geometry"]["airframe"], [{"station": "W2S5", "option": "2.5:as11"}])
        self.assertEqual(s["strip"]["points"], [{"station": "W2S1"}, {"station": "W2S5"}, {"station": "W2S6"}])
        self.assertEqual(s["strip"]["columns"][1], {"kind": "station", "slots": [{"station": "W2S5", "position": ""}]})
        self.assertEqual([f["id"] for f in s["families"]], ["as11", "as13", "as14", "bomb", "tank"])
        self.assertEqual([n["station"] for n in s["notes"]], ["W2S5", "W2S6"])
        self.assertEqual(rep["parts_changed"], [{"part": "Rack", "dropped": ["W2S5=2.5:as11"]}])
        self.assertNotIn("W2S11", json.dumps({k: v for k, v in s.items() if k != "notes"}))

    def test_nothing_to_fold_changes_nothing(self):
        sheet, ac = lsheet()
        sheet["stations"] = [x for x in sheet["stations"] if x["id"] not in ("W2S11", "W2S12")]
        for p in sheet["presets"]:
            p["picks"] = [k for k in p["picks"] if k["station"] not in ("W2S11", "W2S12")]
        before = json.dumps(sheet, sort_keys=True)
        plan = launchers.detect(sheet, ac, STORES)
        self.assertEqual((plan["folds"], plan["skipped"]), ([], []))
        launchers.fold(sheet, ac, STORES, plan)
        self.assertEqual(json.dumps(sheet, sort_keys=True), before)


# ---------------------------------------------------------------------------------------------------- the generated sheets
def _sheet(name, folder="stations"):
    p = os.path.join(config.BUILD, folder, name + ".json")
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


class GeneratedSheets(unittest.TestCase):
    def need(self, name):
        s = _sheet(name)
        if s is None:
            self.skipTest("no sheet build/stations/%s.json" % name)
        return s

    def test_usn_ea6b_pods(self):
        s = self.need("usn_ea-6b")
        if "part_stores" not in s:
            self.skipTest("sheet built before 3.7.19")
        got = {st["id"]: [(o["id"], o["part"]["sensors"], o["part"]["mass_kg"], o["part"]["label"], o["part"]["mirror"])
                          for o in st["options"] if o.get("kind") == "part"] for st in s["stations"]}
        self.assertEqual(got, {"W1S1": [("part:ALQ-99_Pod_L", [6], 435.0, "AN/ALQ-99", "part:ALQ-99_Pod_R")], "W1S2": [],
                               "W1S3": [("part:ALQ-99_Pod_C", [5], 435.0, "AN/ALQ-99", "")], "W1S4": [],
                               "W1S5": [("part:ALQ-99_Pod_R", [7], 435.0, "AN/ALQ-99", "part:ALQ-99_Pod_L")]})
        self.assertEqual((s["part_stores"]["sensors"], s["part_stores"]["base_mass_kg"], s["part_stores"]["presets_reproduced"]), ([5, 6, 7], 0.0, 5))
        picks = {p["name"]: sorted(k["option"] for k in p["picks"] if k["option"].startswith("part:")) for p in s["presets"]}
        self.assertEqual(picks, {"Default": ["part:ALQ-99_Pod_C", "part:ALQ-99_Pod_L", "part:ALQ-99_Pod_R"],
                                 "EW": ["part:ALQ-99_Pod_C", "part:ALQ-99_Pod_L", "part:ALQ-99_Pod_R"],
                                 "SEADAdvanced": ["part:ALQ-99_Pod_C"], "Empty": [], "Ferry": []})
        self.assertEqual({r["name"]: (r["mode"], r["default"]) for r in s["parts"]},
                         {n: ("shown_when", "hidden") for n in ("ALQ-99_Pod_C", "ALQ-99_Pod_L", "ALQ-99_Pod_R")})

    def test_wp_taifun_launchers(self):
        for name, k, twin in (("wp_taifun", 2, True), ("wp_taifun_ew", 1, False)):
            s = _sheet(name)
            if s is None or any(st["id"] == "W%dS11" % k for st in s["stations"]):
                continue                                                    # not there, or built before 3.7.19
            by = {st["id"]: st for st in s["stations"]}
            for main, lj in (("W%dS5" % k, 11), ("W%dS6" % k, 12)):
                st = by[main]
                self.assertIn({"system": k, "station": lj}, st["members"])
                self.assertEqual((st["row"], st["short"]), ("main", "L1" if lj == 11 else "R1"))
                for o in st["options"][1:]:
                    want = o["group"] in ("AS11", "AS12", "AS13")
                    self.assertEqual("companion" in o, want, o["id"])
                    if want:
                        self.assertEqual(o["companion"], {"system": k, "station": lj, "value": "wp_aku-58|AKU58", "store": "wp_aku-58", "mass_kg": 186.0})
                for f in st["families"]:
                    for e in f["counts"]:
                        if (e.get("parts_option") or e.get("option") or "").split("|")[-1] in ("AS11", "AS12", "AS13"):
                            self.assertEqual((e["companion"]["value"], e["rack_mass_kg"]), ("wp_aku-58|AKU58", 186.0), (main, f["family"]))
                        else:
                            self.assertNotIn("companion", e)
            self.assertEqual([r["slots"] for r in s["layout"]["row"]], [[] for _ in s["layout"]["row"]])
            self.assertTrue(all(c["a"] in by and c["b"] in by for c in s["conflicts"]))
            if twin:
                # the twin bomb beam: with the two FAB-500 that hang on it, never with a missile that rides on the launcher (stock
                # SEAD / SEADLongRange show both, through each other) and never with the B-8M1 pod, which sits on the pylon
                # (overrides.json `part_rule`: only the key-less CAS loadout shows the beam inside the pod)
                for r in s["parts"]:
                    self.assertEqual({c["group"] for c in r["shown_when"]}, {"FAB500Twin"}, r["name"])
                    self.assertEqual({d["loadout"] for d in r["differs"]}, {"SEAD", "SEADLongRange", "CAS", "Recon"}, r["name"])
            pre = _sheet(name, "stations_merge")
            self.assertIsNotNone(pre, "the sheet as the steps measure it (build/stations_merge)")
            self.assertIn("W%dS11" % k, [st["id"] for st in pre["stations"]])
            with open(os.path.join(config.BUILD, "stations", name + ".json"), "rb") as fh:
                self.assertEqual(pre["final_sha1"], hashlib.sha1(fh.read()).hexdigest())

    def test_every_sheet_is_consistent(self):
        """Every preset pick, conflict row, clear and part condition names an option that exists; a part option has its rule and
        its family; a companion's game station is a member of its station."""
        folder = os.path.join(config.BUILD, "stations")
        if not os.path.isdir(folder):
            self.skipTest("no build/stations")
        n = 0
        for fn in sorted(os.listdir(folder)):
            if not fn.endswith(".json"):
                continue
            with open(os.path.join(folder, fn), encoding="utf-8") as fh:
                text = fh.read()
            if '"companion"' not in text and '"part_stores"' not in text:
                continue
            n += 1
            s = json.loads(text)
            opts = {(st["id"], o["id"]) for st in s["stations"] for o in st["options"]}
            ents = {(st["id"], f["family"], e["count"]) for st in s["stations"] for f in st["families"] for e in f["counts"]}
            for p in s["presets"]:
                for k in p["picks"]:
                    self.assertTrue((k["station"], k["option"]) in opts or k["option"].startswith("@"), (fn, p["name"], k))
            for c in s["conflicts"]:
                self.assertIn((c["a"], c["a_option"]), opts, fn)
                self.assertIn((c["b"], c["b_option"]), opts, fn)
            for st in s["stations"]:
                mem = {(m["system"], m["station"]) for m in st["members"]}
                for o in st["options"][1:]:
                    if "companion" in o:
                        self.assertIn((o["companion"]["system"], o["companion"]["station"]), mem, (fn, o["id"]))
                    if o.get("kind") == "part":
                        self.assertEqual((o["value"], o["variants"]), ("", []), (fn, o["id"]))
                        rule = next(r for r in s["parts"] if r["name"] == o["part"]["submodel"])
                        self.assertIn({"station": st["id"], "option": o["id"], "group": "", "rack": "", "member": ""}, rule["shown_when"])
                        self.assertTrue(all(c["option"].startswith("part:") for c in rule["shown_when"]), (fn, rule["name"]))
                        self.assertIn(o["family"], [f["id"] for f in s["families"]])
                        self.assertIn(o["family"], [f["family"] for f in st["families"]])
                        self.assertIn({"station": st["id"], "option": o["id"]}, s["part_stores"]["options"])
                folded = any("companion" in o for o in st["options"][1:])          # a launcher station was folded into this one
                for f in st["families"]:
                    for e in f["counts"]:
                        if "companion" in e and folded:
                            self.assertIn((e["companion"]["system"], e["companion"]["station"]), mem, (fn, f["family"]))
                        for c in e.get("clears") or []:
                            self.assertTrue((c["station"], c["option"]) in opts if c.get("option") else (c["station"], c["family"], c["count"]) in ents, (fn, c))
            for r in s["parts"]:
                for c in r["shown_when"] + r["hidden_when"]:
                    self.assertIn(c["station"], {st["id"] for st in s["stations"]}, (fn, r["name"]))
                    if c["option"]:
                        self.assertIn((c["station"], c["option"]), opts, (fn, r["name"]))
        if not n:
            self.skipTest("no sheet of 3.7.19 in build/stations yet")


if __name__ == "__main__":
    unittest.main()
