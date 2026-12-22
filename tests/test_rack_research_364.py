"""TASK_364: the user's answers to TASK_363 - Canada's BRU-41 IMER / BRU-42 ITER (inventory user_ai; CF-18 TER / MER on the outboard and
inboard wing stations, not on the MER's rear-trio game stations; CP-140 / EP-140B TER), the Mirage III / 5 / 50 / Dagger pylon ratings (user_ai lower bounds,
`max_kg_status`, aircraft `total_external_kg`), and the stock rack kept at its stock count where the nation's racks were added (CF-18 MER x3)."""
import json
import os
import unittest

from alm2 import config, rackrules

ST = os.path.join(config.BUILD, "stations")
HAVE_RESEARCH = os.path.isfile(rackrules.PATH)
MIRAGES = ("fr_mirage_iii", "spa_mirage_iii", "ch_mirage_v_pantera", "ch_mirage_vc", "ch_mirage_vfc", "ara_dagger")


@unittest.skipUnless(HAVE_RESEARCH, "no research/rack_research.json")
class Research364Tests(unittest.TestCase):
    def setUp(self):
        self.d = rackrules.load()
        self.A = self.d["aircraft"]

    def test_canada_inventory_user_ai(self):
        inv = self.d["inventory"]["Canada"]
        for rid in ("US_TER", "US_MER"):
            self.assertEqual(inv[rid]["status"], "user_ai")
            self.assertIn("research/user_ai_cf18_racks_20261206.txt", inv[rid]["sources"])
        cf = self.A["rcaf_cf-18"]["pylons"]
        for sid in ("W1S3", "W1S4"):                     # the stock MER's rear trio: same pylon as W1S1 / W1S2
            self.assertNotIn("US_MER", cf[sid]["racks"], sid)
        self.assertEqual(cf["W1S1"]["status"], "user_ai")

    def test_mirage_dagger_ratings(self):
        # TASK_365: cap = max(upper bound of the user's range, heaviest stock load, heaviest documented store)
        caps = {"fr_mirage_iii": {"W1S1": (250, "user_ai"), "W1S2": (1500, "user_ai"), "W1S3": (1300, "user_ai")},
                "ara_dagger": {"W1S1": (250, "user_ai"), "W1S3": (1500, "user_ai"), "W1S5": (1546, "stock"), "W1S6": (500, "user_ai")},
                "ch_mirage_vc": {"W1S5": (1150, "documented")}}
        for ac, m in caps.items():
            for sid, (kg, stt) in m.items():
                p = self.A[ac]["pylons"][sid]
                self.assertEqual((p["max_kg"], p["max_kg_status"]), (kg, stt), (ac, sid))
                self.assertIn("never published", p["max_kg_source"])
        for ac in MIRAGES:
            t = self.A[ac]["total_external_kg"]
            self.assertEqual((t["value"], t["status"]), (4000 if ac.endswith("mirage_iii") else 4200, "user_ai"), ac)
            for sid, p in self.A[ac]["pylons"].items():
                self.assertNotIn("stock baseline", p.get("max_kg_source") or "", (ac, sid))
        self.assertNotIn("kfir", " ".join(self.A))

    def test_shoulder_cap_blocks_racks(self):
        al = rackrules.allowed(self.A["ara_dagger"]["pylons"]["W1S6"])
        self.assertEqual(al, {})                          # no multiple rack on the 250 kg shoulder station


@unittest.skipUnless(HAVE_RESEARCH and os.path.isfile(os.path.join(ST, "rcaf_cf-18.json")), "no research / generated sheets")
class Generated364Tests(unittest.TestCase):
    def offered(self, name, sid, fid):
        with open(os.path.join(ST, name + ".json")) as fh:
            s = json.load(fh)
        st = next(x for x in s["stations"] if x["id"] == sid)
        fa = next(f for f in st["families"] if f["family"] == fid)
        return [(e["count"], e["carriage"]) for e in fa["counts"] if e["offered"]]

    def test_cf18_stock_mer_keeps_three_and_inboard_gets_racks(self):
        self.assertIn((3, "MER"), self.offered("rcaf_cf-18", "W1S1", "mk-82"))
        # TASK_371: x4 GBU-12 (2.73 m) on a MER (2.24 m tandem pitch) intersect - the same-rack store check takes it out
        self.assertEqual([c for c, _ in self.offered("rcaf_cf-18", "W1S6", "gbu-12")][:4], [1, 2, 3])

    def test_ep140_ter(self):
        self.assertEqual([c for c, _ in self.offered("rcaf_ep-140b", "W2S10", "bl-755")], [1, 2, 3])

    def test_dagger_shoulder_stock_single_stays(self):
        self.assertEqual(self.offered("ara_dagger", "W1S6", "mk-13:bomb"), [(1, "pylon")])


if __name__ == "__main__":
    unittest.main()
