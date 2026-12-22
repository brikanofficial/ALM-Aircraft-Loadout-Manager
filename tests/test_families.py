"""Weapon families (FORMAT.md 3b, revision 5): designation keys, DateBased_ joins, rejected joins.  Synthetic data."""
import unittest

from alm2 import families as F


def store(name, typ, ioc=0, layer="base", mass=100.0):
    return {"name": name, "type": typ, "ioc": ioc, "foc": 0, "service_entry": 0, "mass": mass, "fuel": 0.0,
            "round": "", "attachments": [], "layer": layer}


def aircraft(name, stores_used, tables):
    return {"name": name, "layer": "base",
            "loadouts": [{"systems": [{"stations": [{"alternatives": [[0, s] for s in stores_used]}]}]}],
            "datebased": [{"name": n, "alternatives": [[y, s] for y, s in alts]} for n, alts in tables.items()]}


class Dates0:
    def year(self, name):
        return 1970, "file"


class DesignationTests(unittest.TestCase):
    def test_keys(self):
        d = F.designation
        self.assertEqual(d("usn_aim-7e2", "missile"), "aim-7")
        self.assertEqual(d("usn_aim-7m", "missile"), "aim-7")
        self.assertEqual(d("usn_mk-82_snakeye", "bomb"), "mk-82")
        self.assertEqual(d("usn_mk46_mod5_air", "torpedo"), "mk-46")
        self.assertEqual(d("wp_fab-500_m54", "bomb"), "fab-500")
        self.assertEqual(d("pla_type-3-250", "bomb"), "type-3-250")
        self.assertEqual(d("plaaf_ls-6_250", "missile"), "ls-6-250")
        self.assertEqual(d("sov_il102_fab250", "bomb", {"sov_il102"}), "fab-250")
        self.assertEqual(d("usn_rockeye", "bomb"), "")              # no number in the first token
        self.assertEqual(d("rn_stingray_mod0_air", "torpedo"), "")
        self.assertEqual(d("usn_tank_300", "fueltank"), "")          # not a weapon type

    def test_same_weapon(self):
        self.assertTrue(F.same_weapon("br-250", "brp-250"))
        self.assertTrue(F.same_weapon("aim-7", "aim-7"))
        self.assertFalse(F.same_weapon("aim-7", "aim-120"))
        self.assertFalse(F.same_weapon("mk-82", "mk-83"))


class FamilyTests(unittest.TestCase):
    def setUp(self):
        self.stores = {n: store(n, t) for n, t in [
            ("usn_aim-7e2", "missile"), ("usn_aim-7f", "missile"), ("usn_aim-7m", "missile"), ("usn_aim-120b", "missile"),
            ("usn_aim-54a", "missile"), ("usn_aim-54c", "missile"), ("am_aspide", "missile"), ("usn_rockeye", "bomb"),
            ("usn_mk-82", "bomb"), ("usn_mk-82_snakeye", "bomb"), ("usn_gbu-12", "bomb")]}
        self.ac = [
            aircraft("a1", ["usn_aim-54a", "usn_aim-7f"], {"DateBased_Sparrow": [(0, "usn_aim-7f"), (1982, "usn_aim-7m")]}),
            aircraft("a2", ["usn_aim-54c", "usn_aim-7e2"], {"DateBased_MRM": [(0, "usn_aim-7m"), (1994, "usn_aim-120b")],
                                                             "DateBased_X": [(0, "am_aspide"), (1990, "usn_aim-7m")]}),
            aircraft("a3", ["usn_mk-82", "usn_mk-82_snakeye", "usn_rockeye"],
                     {"DateBased_Bomb": [(0, "usn_mk-82"), (1977, "usn_gbu-12")]}),
        ]

    def test_families(self):
        r = F.build_families(self.ac, self.stores, Dates0())
        of = r["of"]
        self.assertEqual(of["usn_aim-7e2"], of["usn_aim-7m"])          # same designation
        self.assertEqual(of["usn_aim-54a"], of["usn_aim-54c"])
        self.assertEqual(of["am_aspide"], of["usn_aim-7m"])            # no designation, one table partner family
        self.assertNotEqual(of["usn_aim-120b"], of["usn_aim-7m"])      # table joins two designations: rejected
        self.assertNotEqual(of["usn_gbu-12"], of["usn_mk-82"])
        self.assertEqual(of["usn_mk-82"], of["usn_mk-82_snakeye"])
        self.assertEqual(of["usn_rockeye"], "usn_rockeye")
        rej = {(x["a"], x["b"]) for x in r["rejected"]}
        self.assertIn(("usn_aim-120b", "usn_aim-7m"), rej)
        self.assertIn(("usn_gbu-12", "usn_mk-82"), rej)
        fam = r["families"][of["usn_aim-7m"]]
        self.assertEqual(fam["designation"], "aim-7")
        self.assertEqual(sorted(v["store"] for v in fam["versions"]), ["am_aspide", "usn_aim-7e2", "usn_aim-7f", "usn_aim-7m"])
        self.assertTrue(all(v["year"] == 1970 for v in fam["versions"]))


if __name__ == "__main__":
    unittest.main()
