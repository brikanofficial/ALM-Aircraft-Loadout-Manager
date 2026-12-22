"""TASK_344b section 5 (3.4.4): the F-14 Phoenix pallets split per station - islands, ownership, colliders."""
import json
import os
import unittest

import numpy as np

from alm2 import config, mesh, split

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def box(cx, cy, cz, s):
    """A box as Unity stores it: 4 vertices per face (split at the hard edges), 12 triangles."""
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    v, f = [], []
    for fc in faces:
        b = len(v)
        for c in fc:
            v.append((cx + (s if c & 4 else -s), cy + (s if c & 2 else -s), cz + (s if c & 1 else -s)))
        f += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    return np.array(v), np.array(f)


def boxes(*specs):
    vs, fs, off = [], [], 0
    for sp in specs:
        v, f = box(*sp)
        vs.append(v)
        fs.append(f + off)
        off += len(v)
    return np.concatenate(vs), np.concatenate(fs)


class IslandTests(unittest.TestCase):
    def test_islands_across_seams_and_ownership(self):
        v, f = boxes((-0.0062, -0.011, 0.0499, 0.004), (-0.0068, -0.011, -0.0262, 0.003), (0.0062, -0.011, 0.0499, 0.004),
                     (0.0068, -0.011, -0.0262, 0.003))
        g = split.islands(v, f, 1e-6)
        self.assertEqual([len(x) for x in g], [12, 12, 12, 12])
        pts = {"2.1": np.array([-0.0068, -0.014, 0.0425]), "2.2": np.array([0.0068, -0.014, 0.0425]),
               "2.3": np.array([-0.0063, -0.014, -0.0225]), "2.4": np.array([0.0063, -0.014, -0.0225])}
        centers = [split.box_center(v[f[x].reshape(-1)]) for x in g]
        self.assertEqual(split.assign(centers, pts, ("2.1", "2.2", "2.3", "2.4")), ["2.1", "2.3", "2.2", "2.4"])
        self.assertIsNone(split.assign(centers[:3], pts, ("2.1", "2.2", "2.3", "2.4")))      # not one island per station
        v2, f2 = boxes((0, 0, 0, 1), (2, 0, 0, 1))
        self.assertEqual(len(split.islands(v2, f2, 1e-6)), 1)                                 # touching boxes: one island

    def test_split_parts_replaces_or_keeps_the_whole_part(self):
        v, f = boxes((-0.42, -0.77, 3.35, 0.2), (-0.46, -0.67, -1.76, 0.1), (0.42, -0.77, 3.35, 0.2), (0.46, -0.67, -1.76, 0.1))
        U = config.UNIT_M
        ac = {"name": "usn_f-14a", "weapon_systems": [{"index": 2, "hardpoint": True, "stations": [
            {"index": 1, "position": [-0.457 / U, -0.941 / U, 2.856 / U]}, {"index": 2, "position": [0.457 / U, -0.941 / U, 2.856 / U]},
            {"index": 3, "position": [-0.423 / U, -0.941 / U, -1.512 / U]}, {"index": 4, "position": [0.423 / U, -0.941 / U, -1.512 / U]}]}]}
        parts = [{"name": "(main)", "cls": "body", "optional": False, "tris": np.zeros((0, 3, 3))},
                 {"name": "Phoenix_Pallets", "cls": "other", "optional": True, "tris": v[f]}]
        out, info = split.split_parts(parts, ac)
        self.assertEqual(sorted(p["name"] for p in out), ["(main)", "Phoenix_Pallets#2.1", "Phoenix_Pallets#2.2", "Phoenix_Pallets#2.3",
                                                          "Phoenix_Pallets#2.4"])
        self.assertTrue(all(p["optional"] for p in out if p.get("split_of")))
        out2, _ = split.split_parts(parts, ac, keep_whole=True)
        self.assertIn("Phoenix_Pallets", [p["name"] for p in out2])
        self.assertEqual(split.split_parts(parts, dict(ac, name="usn_fa-18e")), (parts, None))     # F-14 only
        self.assertEqual(split.island_station("Phoenix_Pallets#2.3"), ("Phoenix_Pallets", "2.3"))


def sheet_with():
    def st(sid, order, opts, sys_, stn):
        return {"id": sid, "order": order, "bay": False, "members": [{"system": sys_, "station": stn}],
                "options": [{"id": "empty", "variants": []}] + [{"id": o, "variants": [{"store": o.split(":")[1]}]} for o in opts],
                "families": [{"family": o.split(":")[1], "counts": [{"count": 1, "source": "stock", "option": o, "stock_options": [o],
                                                                     "clears": []}]} for o in opts]}
    return {"aircraft": "usn_f-14b",
            "stations": [st("W2S1", 1, ["2.1:usn_aim-54c", "2.1:usn_rockeye"], 2, 1), st("W1S7", 2, ["1.7:usn_aim-7m"], 1, 7),
                         st("W2S3", 3, ["2.3:usn_aim-54c"], 2, 3)],
            "conflicts": [{"a": "W2S1", "a_option": "2.1:usn_aim-54c", "b": "W1S7", "b_option": "1.7:usn_aim-7m", "kind": "clearance",
                           "distance_m": 0.03, "depth_m": 0.0, "in_stock": [], "enforce": False, "override": ""}],
            "presets": [{"name": "Mixed", "nation": "", "picks": [{"station": "W1S7", "option": "1.7:usn_aim-7m"},
                                                                {"station": "W2S3", "option": "2.3:usn_aim-54c"}]}]}


class BlockTests(unittest.TestCase):
    def test_a_store_next_to_an_island_conflicts_with_every_option_of_its_station(self):
        sh = sheet_with()
        facts = {"split": {"part": "Phoenix_Pallets", "islands": [{"station": "2.1"}, {"station": "2.3"}]},
                 "options": {"W1S7|1.7:usn_aim-7m": {"fixed": 0.0, "parts": {"Phoenix_Pallets#2.1": 0.008, "Phoenix_Pallets#2.3": 0.007}},
                             "W2S1|2.1:usn_aim-54c": {"fixed": 0.1, "parts": {"Phoenix_Pallets#2.1": 0.002}}}}
        rows = split.add_blocks(sh, facts)
        got = {(c["a"], c["a_option"], c["b"], c["b_option"]): c for c in sh["conflicts"]}
        up = got[("W2S1", "2.1:usn_aim-54c", "W1S7", "1.7:usn_aim-7m")]        # the clearance row becomes an enforced `part` row
        self.assertEqual((up["kind"], up["enforce"], up["island"]), ("part", True, "W2S1"))
        new = got[("W2S1", "2.1:usn_rockeye", "W1S7", "1.7:usn_aim-7m")]       # ANY store of the island's station
        self.assertEqual((new["kind"], new["enforce"], new["distance_m"]), ("part", True, 0.008))
        rear = got[("W1S7", "1.7:usn_aim-7m", "W2S3", "2.3:usn_aim-54c")]     # a stock loadout carries both: not enforced
        self.assertEqual((rear["enforce"], rear["override"], rear["in_stock"]), (False, "a stock loadout carries both", ["Mixed"]))
        self.assertEqual(len(rows), 3)
        c7 = sh["stations"][1]["families"][0]["counts"][0]["clears"]
        self.assertEqual(sorted((c["station"], c["option"]) for c in c7), [("W2S1", "2.1:usn_aim-54c"), ("W2S1", "2.1:usn_rockeye")])
        self.assertEqual(split.add_blocks(dict(sh, aircraft="usn_fa-18e"), facts), [])          # F-14 only

    def test_generated_f14_sheets(self):
        for name in ("usn_f-14a", "usn_f-14b", "iriaf_f-14a"):
            p = os.path.join(HERE, "build", "stations", name + ".json")
            if not os.path.isfile(p):
                self.skipTest("no generated sheets")
            with open(p, encoding="utf-8") as fh:
                sh = json.load(fh)
            part = next(x for x in sh["parts"] if x["name"] == "Phoenix_Pallets")
            if "split" not in part:
                self.skipTest("sheets built before 3.4.4")
            self.assertEqual([[i["station"] for i in l["islands"]] for l in part["split"]["lods"]], [["W2S1", "W2S2", "W2S3", "W2S4"]] * 2)
            self.assertTrue(sh["parts_check"]["split"]["own_stores_carried"])
            short = {s["id"]: s["short"] for s in sh["stations"]}
            opts = {s["short"]: [o["id"] for o in s["options"][1:]] for s in sh["stations"]}
            blocked = {}
            for c in sh["conflicts"]:
                if c["enforce"] and c["kind"] != "clearance":
                    a, b = short[c["a"]], short[c["b"]]
                    blocked.setdefault(frozenset((a, b)), set()).add(frozenset((c["a_option"], c["b_option"])))
            for sp, pallets in (("C1", ("L1", "L2", "R1", "R2")), ("C2", ("L1", "R1")), ("L3", ("L2",)), ("R3", ("R2",))):
                for pal in pallets:
                    want = {frozenset((o, x)) for o in opts[sp] for x in opts[pal]}
                    self.assertEqual(blocked.get(frozenset((sp, pal)), set()) & want, want, "%s %s / %s" % (name, sp, pal))
            self.assertNotIn(frozenset(("C2", "L2")), blocked)                    # Center 2 is 0.87 m from the forward pallets


if __name__ == "__main__":
    unittest.main()
