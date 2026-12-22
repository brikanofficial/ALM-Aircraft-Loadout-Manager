"""TASK_361: native-language rack research - per-pylon `draw_as` (the rack part the game model draws for a researched rack),
TER / MER kinds capped at the part's positions, per-rack capacity by store mass and by stores family (alm2/rackrules.py,
counts.Solver.candidates), and the rebuilt sheets (JASDF F-1 FER / DER, Argentine C-130 MERs, Su-24 FAB-500, Mirage / Dagger TER)."""
import json
import os
import tempfile
import unittest

from alm2 import config, rackrules

ST = os.path.join(config.BUILD, "stations")
HAVE_RESEARCH = os.path.isfile(rackrules.PATH)


def station(sid, members=(1,)):
    return {"id": sid, "side": "L", "pair": "", "bay": False, "kind": "pylon", "options": [{"id": "empty"}],
            "members": [{"system": 1, "station": m} for m in members]}


class DrawAsAndCapacityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="alm361_")
        self.path = os.path.join(self.tmp, "rack_research.json")
        # TASK_370: draw_as applies to racks without an ALM model (XX_*); FR_RPK4 / IL_NAFGAN now have their own models
        data = {"racks": {"FR_RPK4": {"name": "RPK drop tank with 4 bombs", "capacity": 4, "max_store_kg": 250},
                          "XX_RPK4": {"name": "RPK stand-in without a model", "capacity": 4, "max_store_kg": 250},
                          "IL_NAFGAN": {"name": "Nafgan twin", "capacity": 2, "max_store_kg": 250},
                          "XX_NAFGAN": {"name": "Nafgan stand-in without a model", "capacity": 2, "max_store_kg": 250},
                          "SU_U6": {"name": "MBD3-U6-68", "capacity": 6, "max_store_kg": 250},
                          "SU_U2T": {"name": "MBD3-U2T", "capacity": 2, "max_store_kg": 500},
                          "JP_FER": {"name": "FER", "capacity": 4, "max_store_kg": 250, "kind": "other", "families": ["mk-82"]},
                          "US_MER": {"name": "MER-10", "capacity": 6, "max_store_kg": 454}},
                "aircraft": {"m5": {"pylons": {"W1S3": {"single": "direct", "racks": ["XX_RPK4"], "draw_as": {"XX_RPK4": "TER"}},
                                               "W1S5": {"single": "direct", "racks": ["XX_NAFGAN"], "draw_as": {"XX_NAFGAN": "ter"}},
                                               "W1S6": {"single": "direct", "racks": ["FR_RPK4"]},
                                               "W1S7": {"single": "direct", "racks": ["FR_RPK4"], "draw_as": {"FR_RPK4": "TER"}},
                                               "W1S8": {"single": "direct", "racks": ["IL_NAFGAN"], "draw_as": {"IL_NAFGAN": "ter"}}}},
                             "su": {"pylons": {"W1S1": {"single": "direct", "racks": ["SU_U6", "SU_U2T"]}}},
                             "f1": {"pylons": {"W1S4": {"single": "direct", "racks": ["JP_FER"]}}},
                             "c130": {"pylons": {"W1S1": {"single": "rack", "racks": ["US_MER"]}}}}}
        with open(self.path, "w") as fh:
            json.dump(data, fh)

    def rule(self, ac, sid):
        return rackrules.rule(ac, station(sid), path=self.path)

    def test_draw_as_maps_kind_and_caps_at_part_positions(self):
        p = self.path
        al = rackrules.allowed(self.rule("m5", "W1S3"), p)
        self.assertEqual(list(al), ["TER"])
        self.assertEqual(al["TER"]["capacity"], 3)                       # a 4-bomb RPK drawn by a TER part: 3 positions
        self.assertEqual(rackrules.allowed(self.rule("m5", "W1S5"), p)["TER"]["capacity"], 2)   # case-insensitive, twin stays 2
        self.assertEqual(list(rackrules.allowed(self.rule("m5", "W1S6"), p)), ["other"])          # no draw_as: kind from the name
        self.assertEqual(rackrules.drawn_kind(self.rule("m5", "W1S3"), "XX_RPK4"), "TER")
        self.assertEqual(rackrules.drawn_kind(self.rule("m5", "W1S6"), "FR_RPK4"), "other")
        self.assertEqual(rackrules.research_cap(al, {"TER": 3}), 3)
        # TASK_370: a rack with ALM's own model ignores draw_as - its own kind ('other') at its own capacity
        al7 = rackrules.allowed(self.rule("m5", "W1S7"), p)
        self.assertEqual((list(al7), al7["other"]["capacity"]), (["other"], 4))
        self.assertEqual(rackrules.drawn_kind(self.rule("m5", "W1S7"), "FR_RPK4"), "other")
        self.assertEqual(rackrules.drawn_kind(self.rule("m5", "W1S8"), "IL_NAFGAN"), "other")
        self.assertEqual(rackrules.single(self.rule("c130", "W1S1"), {"MER"}, p), "MER")

    def test_capacity_per_store_mass(self):
        p = self.path
        al = rackrules.allowed(self.rule("su", "W1S1"), p)["other"]
        self.assertEqual((al["capacity"], al["max_store_kg"]), (6, 500.0))
        self.assertEqual(rackrules.kind_cap(al, 250.0), 6)                # FAB-250 on the MBD3-U6-68
        self.assertEqual(rackrules.kind_cap(al, 262.0), 6)                # within the 5 % tolerance
        self.assertEqual(rackrules.kind_cap(al, 500.0), 2)                # FAB-500: only the twin MBD3-U2T
        self.assertEqual(rackrules.kind_cap(al, 600.0), 0)
        self.assertEqual(rackrules.kind_cap(None, 100.0), 0)

    def test_capacity_per_family(self):
        al = rackrules.allowed(self.rule("f1", "W1S4"), self.path)["other"]
        self.assertEqual(rackrules.kind_cap(al, 241.0, "mk-82"), 4)
        self.assertEqual(rackrules.kind_cap(al, 222.0, "cbu-24"), 0)      # the FER carries 500 lb bombs only
        self.assertEqual(rackrules.kind_cap(al, 241.0), 4)                # no family given: mass only


@unittest.skipUnless(HAVE_RESEARCH and os.path.isfile(os.path.join(ST, "jasdf_f-1.json")), "no research / generated sheets")
class GeneratedResearch361Tests(unittest.TestCase):
    def load(self, name):
        with open(os.path.join(ST, name + ".json"), encoding="utf-8") as fh:
            return json.load(fh)

    def offered(self, name, sid, fid):
        s = self.load(name)
        st = next(x for x in s["stations"] if x["id"] == sid)
        fa = next(f for f in st["families"] if f["family"] == fid)
        return [(e["count"], e["carriage"]) for e in fa["counts"] if e["offered"]]

    def test_research_file_language_fields(self):
        d = rackrules.load()
        f1 = d["aircraft"]["jasdf_f-1"]["pylons"]["W1S4"]
        self.assertEqual((f1["racks"], f1["language"]), (["JP_FER"], "ja"))
        self.assertIn("FER", f1["translation"])
        for a in d["aircraft"].values():
            for p in a["pylons"].values():
                if "language" in p:
                    self.assertTrue(p.get("translation"), p)
                for rid in (p.get("draw_as") or {}):
                    self.assertIn(rid, p["racks"])

    def test_jasdf_f1_fer_and_der(self):
        self.assertEqual(self.offered("jasdf_f-1", "W1S4", "mk-82"), [(1, "pylon"), (2, "rack"), (3, "rack"), (4, "rack")])
        self.assertEqual(self.offered("jasdf_f-1", "W1S3", "mk-82"), [(1, "pylon"), (2, "rack")])
        self.assertEqual(self.offered("jasdf_f-1", "W1S4", "cbu-24"), [(1, "pylon")])     # one cluster bomb per hardpoint
        self.assertEqual(self.offered("jasdf_f-1", "W1S4", "m-117"), [(1, "pylon")])

    def test_argentine_c130_mer(self):
        self.assertEqual(self.offered("usaf_c-130", "W1S1", "mk-82"), [(n, "MER") for n in range(1, 7)])

    def test_su24_fab500_two_per_holder(self):
        for n in ("wp_su-24a", "wp_su-24m", "wp_su-24km"):
            self.assertEqual(max(c for c, _ in self.offered(n, "W1S1", "fab-500")), 2, n)

    def container(self, name, sid, fid, n):
        st = next(x for x in self.load(name)["stations"] if x["id"] == sid)
        fa = next(f for f in st["families"] if f["family"] == fid)
        return next(e.get("container") for e in fa["counts"] if e["offered"] and e["count"] == n)

    def test_mirage_dagger_own_racks(self):
        # TASK_370 (was the TER stand-in of TASK_361 / 363): the nation's own rack models draw x2
        # TASK_371: x2 on the Nafgan failed the same-rack store check; TASK_372b (user: option B): release units 2.23 m apart - x2 on the Nafgan
        self.assertIn((2, "rack"), self.offered("ara_dagger", "W1S5", "mk-82"))
        self.assertEqual(self.container("ara_dagger", "W1S5", "mk-82", 2), "alm_rk_nafgan")
        self.assertIn((3, "MER"), self.offered("ara_dagger", "W1S5", "mk-82"))     # x3: the chart's MER-10 (the TER was Nafgan's stand-in)
        self.assertIn((2, "rack"), self.offered("fr_mirage_iii", "W1S3", "mk-82"))
        self.assertEqual(self.container("fr_mirage_iii", "W1S3", "mk-82", 2), "alm_rk_pm3")
        self.assertIn((2, "rack"), self.offered("fr_mirage_iii", "W1S2", "mk-82"))   # TASK_363: the nation's RPK fits the wing
        self.assertEqual(self.container("fr_mirage_iii", "W1S2", "mk-82", 2), "alm_rk_rpk")

    def test_argentine_a4_centerline_mer(self):
        self.assertIn((6, "MER"), self.offered("ara_a-4p", "W1S3", "mk-82"))
        self.assertIn((4, "MER"), self.offered("ara_a-4q", "W1S3", "mk-82"))


if __name__ == "__main__":
    unittest.main()
