"""TASK_363: 'what the nation could muster' - a pylon may carry any rack the operating nation had (inventory) that physically fits
(rating with the 5 % tolerance, suspension, model geometry, rack store limits): research `inventory`, pylon `basis` / `fit`, the
re-evaluated pylons, the H-6N = H-6K wing rule, the stock 'other' rack first at its stock count (Hornet BRU-33 twin keeps x2), and
the generated sheets (stock counts kept, Canada unchanged without TER / MER evidence)."""
import json
import os
import unittest

from alm2 import config, rackrules

ST = os.path.join(config.BUILD, "stations")
HAVE_RESEARCH = os.path.isfile(rackrules.PATH)


@unittest.skipUnless(HAVE_RESEARCH, "no research/rack_research.json")
class Inventory363Tests(unittest.TestCase):
    def setUp(self):
        self.d = rackrules.load()

    def test_inventory_entries_have_evidence(self):
        inv = self.d["inventory"]
        for nat, racks in inv.items():
            for rid, e in racks.items():
                self.assertIn(rid, self.d["racks"], (nat, rid))
                self.assertIn(e["status"], ("sourced", "assumed", "user_ai"), (nat, rid))
                self.assertTrue(e["evidence"], (nat, rid))
                if e["status"] == "sourced":
                    self.assertTrue(e["sources"] or "sourced pylon entry" in " ".join(e["evidence"]), (nat, rid))
        self.assertEqual(inv["Canada"]["US_MER"]["status"], "user_ai")          # TASK_364: user-approved AI answer (no public Canadian source)
        self.assertEqual(inv["Australia"]["US_BRU33"]["status"], "sourced")
        self.assertEqual(inv["Argentina"]["US_TER"]["status"], "sourced")

    def test_every_inventory_basis_rack_is_in_the_nations_inventory(self):
        op = {"USA": "USA", "Argentina": "Argentina", "France": "France", "Spain": "Spain", "Australia": "Australia", "China": "China"}
        for ac, a in self.d["aircraft"].items():
            nat = next((v for k, v in op.items() if a.get("operator", "").startswith(k)), None)
            for sid, p in a["pylons"].items():
                if p.get("basis") != "inventory" or nat is None:
                    continue
                if p.get("status") == "sourced":
                    inv = self.d["inventory"].get(nat, {})
                    for rid in p["racks"]:
                        self.assertIn(rid, inv, (ac, sid, rid))
                    self.assertTrue(any(inv[r]["status"] == "sourced" for r in p["racks"]), (ac, sid))

    def test_reevaluated_pylons(self):
        A = self.d["aircraft"]
        self.assertEqual(A["ara_dagger"]["pylons"]["W1S3"]["racks"], ["US_TER"])
        self.assertEqual(A["fr_mirage_iii"]["pylons"]["W1S2"]["draw_as"], {"FR_RPK4": "TER"})
        self.assertEqual(A["fr_f1c"]["pylons"]["W1S3"]["max_kg"], 1300)
        self.assertEqual(A["usn_a-7e"]["pylons"]["W1S3"]["max_kg"], 1134)
        for ac in ("usn_fa-18a", "raaf_fa-18a", "spa_f-18a"):
            self.assertEqual(A[ac]["pylons"]["W1S3"]["racks"][-2:], ["US_TER", "US_MER"], ac)
            pass
        for sid, p in A["rcaf_cf-18"]["pylons"].items():                        # TASK_364: Canada TER / MER restored (user_ai)
            self.assertEqual(p["racks"], ["US_BRU33"] + (["US_TER", "US_MER"] if sid in ("W1S1", "W1S2", "W1S5", "W1S6") else []), sid)
        for sid, p in A["rcaf_cp-140_late"]["pylons"].items():
            self.assertEqual(p["racks"], ["US_TER"], sid)

    def test_h6n_takes_the_h6k_wing_rule(self):
        A = self.d["aircraft"]
        for sid, p in A["plaaf_h-6n"]["pylons"].items():
            k = A["plaaf_h-6k_late"]["pylons"][sid]
            self.assertEqual((p["racks"], p["single"], p["status"]), (k["racks"], k["single"], "sourced"), sid)
            self.assertEqual(p["language"], "zh")

    def test_hornet_mer_capped_by_rating(self):
        al = rackrules.allowed(self.d["aircraft"]["usn_fa-18a"]["pylons"]["W1S3"])
        self.assertEqual(sorted(al), ["MER", "TER", "other"])
        mk = rackrules.max_kg(self.d["aircraft"]["usn_fa-18a"]["pylons"]["W1S3"])
        over5, _ = rackrules.weigh(5, ["m"], {"m": 241.0}, mk)
        over6, _ = rackrules.weigh(6, ["m"], {"m": 241.0}, mk)
        self.assertEqual((over5, over6), ([], ["m"]))


@unittest.skipUnless(HAVE_RESEARCH and os.path.isfile(os.path.join(ST, "usn_fa-18a.json")), "no research / generated sheets")
class Generated363Tests(unittest.TestCase):
    def offered(self, name, sid, fid):
        with open(os.path.join(ST, name + ".json")) as fh:
            s = json.load(fh)
        st = next(x for x in s["stations"] if x["id"] == sid)
        fa = next(f for f in st["families"] if f["family"] == fid)
        return [(e["count"], e["carriage"]) for e in fa["counts"] if e["offered"]]

    def test_hornet_bru33_keeps_two_and_rack_takes_more(self):
        self.assertEqual(self.offered("usn_fa-18a", "W1S3", "mk-82"), [(1, "pylon"), (2, "rack"), (3, "TER"), (4, "MER"), (5, "MER")])
        self.assertEqual(self.offered("usn_fa-18a", "W1S1", "mk-83"), [(1, "pylon"), (2, "rack")])     # 3 x Mk 83 over 2,600 lb

    def test_reevaluated_wing_racks_offered(self):
        self.assertIn((2, "TER"), self.offered("ara_dagger", "W1S3", "mk-82"))
        self.assertIn((2, "TER"), self.offered("spa_mirage_iii", "W1S2", "mk-82"))
        self.assertEqual([c for c, _ in self.offered("usn_a-7e", "W1S3", "mk-82")], [1, 2, 3, 4, 5])
        # TASK_370: the French racks now have their own models (AUF 2 twin, CLB 4 at its own capacity of four)
        # TASK_371: CLB 4 x3 / x4 - the SAMP T25 fins intersected on the rack as modeled; TASK_372: the side-by-side ejectors 25 mm further
        # out each side (SAAF load table: CLB4 with 4 x 450 kg bombs) - all four again
        self.assertEqual(self.offered("fr_f1a", "W1S3", "fr_samp_t25"), [(1, "pylon"), (2, "rack"), (3, "rack"), (4, "rack")])

    def test_canada_restored_task364(self):
        self.assertEqual(self.offered("rcaf_cf-18", "W1S2", "mk-82"), [(1, "pylon"), (2, "rack"), (3, "MER"), (4, "MER"), (5, "MER"), (6, "MER")])
        self.assertEqual([c for c, _ in self.offered("rcaf_cp-140_late", "W2S6", "gbu-12")], [1, 2, 3])


if __name__ == "__main__":
    unittest.main()
