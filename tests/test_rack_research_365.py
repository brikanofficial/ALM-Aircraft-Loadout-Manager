"""TASK_365: Mirage III / 5 / 50 / Dagger station caps = the highest of the upper bound of the user's AI range, the heaviest stock load and the
heaviest documented store (5 % tolerance); shoulders single-store, outboard missiles only; totals recorded, not enforced; no stock load over a cap."""
import json
import os
import unittest

from alm2 import config, rackrules

ST = os.path.join(config.BUILD, "stations")
MIRAGES = ("fr_mirage_iii", "spa_mirage_iii", "ch_mirage_v_pantera", "ch_mirage_vc", "ch_mirage_vfc", "ara_dagger")


@unittest.skipUnless(os.path.isfile(rackrules.PATH), "no research/rack_research.json")
class Caps365Tests(unittest.TestCase):
    def setUp(self):
        self.A = rackrules.load()["aircraft"]

    def test_cap_is_the_highest_component(self):
        for ac in MIRAGES:
            for sid, p in self.A[ac]["pylons"].items():
                b = p.get("max_kg_basis")
                if not b:
                    continue                                   # RPK-10 position stations of spa_mirage_iii: no cap
                self.assertEqual(p["max_kg"], max(b["upper_bound_user_ai"], b["stock_max_kg"], b["documented_kg"]), (ac, sid))
                self.assertIn(p["max_kg_status"], ("user_ai", "stock", "documented"), (ac, sid))

    def test_shoulders_and_outboard_take_no_rack(self):
        for ac in MIRAGES:
            for sid, p in self.A[ac]["pylons"].items():
                if "shoulder station" in p["fit"].get("weight", "") or "outboard station" in p["fit"].get("weight", ""):
                    self.assertEqual(p["racks"], [], (ac, sid))

    def test_totals_recorded_with_the_user_reading(self):
        for ac in MIRAGES:
            t = self.A[ac]["total_external_kg"]
            self.assertIn("not enforced", t["note"])
            self.assertIn("User reading", t["note"])


@unittest.skipUnless(os.path.isfile(os.path.join(ST, "ara_dagger.json")), "no generated sheets")
class Generated365Tests(unittest.TestCase):
    def test_no_stock_load_over_a_cap(self):
        for ac in MIRAGES:
            with open(os.path.join(ST, ac + ".json")) as fh:
                s = json.load(fh)
            self.assertFalse([n for n in s["notes"] if n["kind"] == "stock_over_max_kg"], ac)


if __name__ == "__main__":
    unittest.main()
