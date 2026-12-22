"""TASK_353: the side split is automatic (every clean wing-spanning part) and one-sided parts lose the other wing's show entries."""
import copy
import json
import os
import unittest

import numpy as np

from alm2 import build, config, split


def quad(cx, cy=0.0, cz=0.0, s=0.05):
    """two triangles (one island) centred on x = cx, metres"""
    v = np.array([[cx - s, cy, cz - s], [cx + s, cy, cz - s], [cx + s, cy, cz + s], [cx - s, cy, cz + s]])
    return np.array([v[[0, 1, 2]], v[[0, 2, 3]]])


def sub(name, **kw):
    d = {"name": name, "mesh": name, "position": [0, 0, 0], "rotation": [0, 0, 0], "parent": "", "scale_given": False}
    d.update(kw)
    return d


class ClassTests(unittest.TestCase):
    def setUp(self):
        self.ac = {"name": "test_ac", "submodels": [sub("pyl"), sub("left_rack"), sub("placed", position=[0, 0.01, 0]), sub("mid"),
                                                    sub("Phoenix_Pallets")]}
        self.parts = [{"name": "(main)", "optional": False, "tris": quad(0.0)},
                      {"name": "pyl", "optional": True, "tris": np.concatenate([quad(-2.0), quad(-1.5), quad(1.5), quad(2.0)])},
                      {"name": "left_rack", "optional": True, "tris": quad(-2.0)},
                      {"name": "placed", "optional": True, "tris": np.concatenate([quad(-2.0), quad(2.0)])},
                      {"name": "mid", "optional": True, "tris": np.concatenate([quad(-2.0), quad(0.0), quad(2.0)])}]

    def test_side_classes(self):
        sides = split.part_sides(self.parts, self.ac)
        self.assertEqual({k: split.side_class(v) for k, v in sides.items()},
                         {"pyl": "clean", "left_rack": "one_sided", "placed": "placed_both", "mid": "placed_both"})
        self.assertEqual((sides["pyl"]["L"], sides["pyl"]["R"], sides["pyl"]["C"]), (2, 2, 0))
        self.assertEqual(split.side_class({"tris": 0}), "no_geometry")

    def test_every_clean_part_is_measured_per_half(self):
        out, info = split.split_sides(self.parts, self.ac, keep_whole=True)
        self.assertEqual([i["part"] for i in info], ["pyl"])
        names = [p["name"] for p in out]
        self.assertIn("pyl", names)
        self.assertEqual([n for n in names if "#" in n], ["pyl#L", "pyl#R"])
        self.assertEqual([s["pieces"] for s in info[0]["sides"]], [2, 2])
        # a sheet's own list: only those parts (the check / contacts path)
        out2, info2 = split.split_sides(self.parts, self.ac, names=[])
        self.assertIsNone(info2)
        self.assertEqual(out2, self.parts)

    def test_a_part_split_per_station_is_never_split_per_side(self):
        ac = dict(self.ac, name="usn_f-14a")
        parts = self.parts + [{"name": "Phoenix_Pallets", "optional": True, "tris": np.concatenate([quad(-0.4), quad(0.4)])}]
        _, info = split.split_sides(parts, ac)
        self.assertEqual([i["part"] for i in info], ["pyl"])

    def test_wing_sides(self):
        st = [{"id": "A", "side": "L"}, {"id": "B", "side": "R"}, {"id": "C", "side": "C"}]
        r = {"shown_when": [{"station": "A"}, {"station": "C"}]}
        self.assertEqual(split.wing_sides(r, st), {"L"})
        r["shown_when"].append({"station": "B"})
        self.assertEqual(split.wing_sides(r, st), {"L", "R"})


def cond(sid):
    return {"station": sid, "option": "", "group": "*", "rack": "", "member": ""}


class DecisionTests(unittest.TestCase):
    """build._side_split_into_sheet: split only when every condition of FORMAT 5 holds, else a split_not_applied note."""

    def setUp(self):
        self.sheet = {"aircraft": "test_ac", "notes": [], "parts_check": {},
                      "stations": [{"id": "L1", "side": "L"}, {"id": "R1", "side": "R"}, {"id": "C1", "side": "C"}],
                      "parts": [{"name": "pyl", "mode": "shown_when", "default": "hidden", "shown_when": [cond("L1"), cond("R1")]},
                                {"name": "one", "mode": "shown_when", "default": "hidden", "shown_when": [cond("L1")]}]}
        halves = [{"side": "L", "centre": [-0.03, 0, 0], "size": [0.01, 0.01, 0.01], "triangles": 2, "pieces": 1},
                  {"side": "R", "centre": [0.03, 0, 0], "size": [0.01, 0.01, 0.01], "triangles": 2, "pieces": 1}]
        rec = {"part": "pyl", "mesh": "pyl", "resource": "a/b.obj", "readable": None, "donor": None,
               "lods": [{"lod": 0, "mesh": "pyl", "triangles": 4, "halves": halves}]}
        self.facts = {"side_split": [{"part": "pyl", "sides": [], "error": ""}, {"part": "one", "sides": [], "error": ""}],
                      "side_split_mesh": [rec, dict(rec, part="one", mesh="one")]}
        sides = [{"side": sd, "stations": [sid], "own": [], "not_carried": [], "other_side_touching": []} for sd, sid in (("L", "L1"), ("R", "R1"))]
        self.report = {"side_split": [{"part": "pyl", "error": "", "sides": sides}, {"part": "one", "error": "", "sides": copy.deepcopy(sides)}]}

    def run_it(self):
        sheet = copy.deepcopy(self.sheet)
        build._side_split_into_sheet(sheet, self.facts, self.report)
        return sheet

    def test_split_and_halves(self):
        s = self.run_it()
        sp = s["parts"][0]["split"]
        self.assertEqual(sp["by"], "side")
        self.assertEqual([(h["side"], h["stations"]) for h in sp["lods"][0]["halves"]], [("L", ["L1"]), ("R", ["R1"])])
        self.assertNotIn("split", s["parts"][1])            # shown by one wing only: whole, no note
        self.assertEqual(s["notes"], [])
        self.assertEqual([x["part"] for x in s["parts_check"]["split_sides"]], ["pyl"])

    def test_refusals_leave_the_part_whole_with_a_reason(self):
        cases = []
        self.sheet["parts"][0]["mode"] = "hidden_when"
        cases.append(("rule mode", self.run_it()))
        self.sheet["parts"][0]["mode"] = "shown_when"
        self.facts["side_split_mesh"][0]["readable"] = False
        gpu = self.run_it()                                # TASK_356: not CPU-readable, no donor -> split by the GPU read-back
        self.assertTrue(gpu["parts"][0]["split"]["gpu_readback"])
        self.assertEqual(gpu["notes"], [])
        self.facts["side_split_mesh"][0]["donor"] = {"aircraft": "x", "resource": "r", "mesh": "pyl"}
        self.assertIn("split", self.run_it()["parts"][0])  # a donor is enough
        self.assertNotIn("gpu_readback", self.run_it()["parts"][0]["split"])
        self.report["side_split"][0]["sides"][1]["not_carried"] = [{"station": "R1", "option": "o", "half_m": 0.2, "carried": False}]
        cases.append(("not carried", self.run_it()))
        self.report["side_split"][0]["sides"][1]["not_carried"] = []
        self.report["side_split"][0]["sides"][0]["other_side_touching"] = [{"station": "R1", "option": "o", "half_m": 0.0}]
        cases.append(("other side", self.run_it()))
        for why, s in cases:
            self.assertNotIn("split", s["parts"][0], why)
            self.assertEqual([n["kind"] for n in s["notes"]], ["split_not_applied"], why)
            self.assertTrue(s["notes"][0]["detail"].startswith("pyl: "), why)


def _sheets():
    d = os.path.join(config.BUILD, "stations")
    if not os.path.isdir(d):
        return []
    out = []
    for f in sorted(os.listdir(d)):
        with open(os.path.join(d, f), encoding="utf-8") as fh:
            out.append(json.load(fh))
    return out


class GeneratedSheetTests(unittest.TestCase):
    """Over build/stations and build/parts (skipped when absent)."""

    @classmethod
    def setUpClass(cls):
        cls.sheets = _sheets()
        if not cls.sheets:
            raise unittest.SkipTest("no build/stations")

    def facts(self, name):
        p = os.path.join(config.BUILD, "parts", name + ".json")
        if not os.path.isfile(p):
            return None
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)

    def test_side_split_parts_are_consistent(self):
        bad, n = [], 0
        for s in self.sheets:
            side = {st["id"]: st.get("side", "C") for st in s["stations"]}
            checks = {x["part"]: x for x in s["parts_check"].get("split_sides", [])}
            for r in s["parts"]:
                sp = r.get("split")
                if not sp or sp.get("by") != "side":
                    continue
                n += 1
                where = "%s %s" % (s["aircraft"], r["name"])
                if r["mode"] != "shown_when" or r["default"] != "hidden":
                    bad.append(where + ": rule not shown_when / hidden")
                if split.wing_sides(r, s["stations"]) != {"L", "R"}:
                    bad.append(where + ": not shown by both wings")
                if sp["readable"] is False and not sp.get("donor") and not sp.get("gpu_readback"):
                    bad.append(where + ": not readable, no donor, no GPU read-back flag")
                if sp.get("gpu_readback") and (sp["readable"] is not False or sp.get("donor") or r["name"] in split.sheet_side_parts(s)):
                    bad.append(where + ": GPU read-back flag on a readable / donor mesh, or checked per half")
                for lod in sp["lods"]:
                    if [h["side"] for h in lod["halves"]] != ["L", "R"]:
                        bad.append(where + ": halves")
                    for h in lod["halves"]:
                        if any(side.get(x, "C") not in (h["side"], "C") for x in h["stations"]):
                            bad.append(where + ": a station of the other wing shows the %s half" % h["side"])
                        if h["stations"] != split.side_stations(r, s["stations"])[h["side"]]:
                            bad.append(where + ": station set")
                c = checks.get(r["name"])
                if c is None or any(x["not_carried"] or x["other_side_touching"] for x in c["sides"]):
                    bad.append(where + ": parts_check.split_sides")
        self.assertEqual(bad, [])
        self.assertGreater(n, 600)

    def test_av8b_parts_are_split_as_before(self):
        want = {"usmc_av-8b+": ["ADU299A", "Rail", "Rail2", "Rail_117_1", "Rail_117_2", "Ter", "Ter2"],
                "mm_av-8b_plus": ["Rail", "Rail2", "Rail_117_1", "Rail_117_2", "Ter", "Ter2"]}
        for s in self.sheets:
            if s["aircraft"] in want:
                self.assertEqual(split.sheet_side_parts(s), want[s["aircraft"]])

    def test_one_sided_parts_are_not_shown_by_the_other_wing(self):
        bad, n = [], 0
        for s in self.sheets:
            f = self.facts(s["aircraft"])
            if not f or not f.get("part_sides"):
                continue
            side = {st["id"]: st.get("side", "C") for st in s["stations"]}
            for r in s["parts"]:
                ps = f["part_sides"].get(r["name"])
                if split.side_class(ps) != "one_sided":
                    continue
                own = "L" if ps["L"] else "R"
                other = [c for c in r["shown_when"] if side.get(c["station"], "C") not in (own, "C")]
                mine = [c for c in r["shown_when"] if side.get(c["station"], "C") == own]
                if other and mine:
                    near = (f["options"] or {})
                    for c in other:
                        hang = [k for k, row in near.items() if k.startswith(c["station"] + "|") and row["parts"].get(r["name"], 9) <= 0.10]
                        if not hang:
                            bad.append("%s %s shown by %s" % (s["aircraft"], r["name"], c["station"]))
                n += 1
        self.assertEqual(bad, [])
        self.assertGreater(n, 0)

    def test_hornet_bru55_example(self):
        s = next((x for x in self.sheets if x["aircraft"] == "usn_fa-18c(n)"), None)
        if s is None:
            self.skipTest("no usn_fa-18c(n)")
        r = next(x for x in s["parts"] if x["name"] == "BRU_55_Left")
        side = {st["id"]: st["side"] for st in s["stations"]}
        self.assertEqual({side[c["station"]] for c in r["shown_when"]}, {"L"})


if __name__ == "__main__":
    unittest.main()
