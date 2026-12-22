"""TASK_370: ALM's own rack models (payload alm_rk_* containers, alm2/almracks.py) in the count tables - the rack records, the
signature element (only aircraft whose research / charts name a modelled rack), and the rebuilt sheets (own racks instead of the
TER / MER stand-in, the rack itself must reach the airframe)."""
import json
import os
import unittest

from alm2 import almracks, config, counts

ST = os.path.join(config.BUILD, "stations")
HAVE_SHEETS = os.path.isfile(os.path.join(ST, "ara_dagger.json"))


class RackRecordTests(unittest.TestCase):
    def test_records(self):
        rec = almracks.records()
        self.assertEqual(len(rec), 28)                     # TASK_371: + the B-52 I-beam front / rear halves; TASK_372: - the unused single-pylon I-beam;
        #                                                    2026-12-12 (FORMAT.md 3n): + the whole I-beam again, for the B-52G's one station per pylon
        #                                                    TASK_373: + 3 J-11 pylons (alm_pyl_*) + 3 pylon + MBD3-U6-68 (alm_rk_*_pyl_mbd3)
        for name, r in rec.items():
            self.assertTrue(name.startswith(("alm_rk_", "alm_pyl_")), name)
            self.assertTrue(r.get("alm_rack"), name)
            self.assertGreaterEqual(len(r["attachments"]), 0 if r.get("pylon_single") else 2, name)   # TASK_373: a single-store pylon's ini has none
            self.assertGreater(float(r["mass"]), 0, name)
        self.assertEqual(almracks.container_for("SU_MBD3_U6_68"), "alm_rk_mbd3_u6_68")
        self.assertEqual(almracks.container_for("IL_NAFGAN"), "alm_rk_nafgan")
        self.assertIsNone(almracks.container_for("US_TER"))

    def test_signature_element_only_with_a_modeled_rack(self):
        self.assertEqual(almracks.signature_element(set()), [])
        self.assertEqual(almracks.signature_element({"US_TER", "US_MER"}), [])
        self.assertEqual(almracks.signature_element({"IL_NAFGAN"})[0][0], "alm_racks")


@unittest.skipUnless(HAVE_SHEETS, "no generated sheets")
class Generated370Tests(unittest.TestCase):
    def load(self, name):
        with open(os.path.join(ST, name + ".json"), encoding="utf-8") as fh:
            return json.load(fh)

    def entries(self, name, sid, fid):
        st = next(x for x in self.load(name)["stations"] if x["id"] == sid)
        fa = next(f for f in st["families"] if f["family"] == fid)
        return {e["count"]: e for e in fa["counts"] if e["offered"]}

    def test_own_racks_replace_the_stand_in(self):
        self.assertEqual(self.entries("ara_dagger", "W1S5", "mk-82")[2]["container"], "alm_rk_nafgan")   # TASK_372b: Nafgan units 2.23 m apart
        self.assertEqual(self.entries("wp_su-27", "W1S1", "fab-250~1990")[3]["container"], "alm_rk_mbd3_u6_68")   # TASK_371: x3 max (M-62)
        self.assertEqual(self.entries("raaf_f-111c", "W2S3", "mk-82")[4]["container"], "alm_rk_bru3a")
        e = self.entries("usaf_f-5e", "W1S7", "mk-82")[3]
        self.assertEqual((e["container"], e["rack_label"]), ("alm_rk_mer5e", "MER-5E"))

    def test_the_rack_itself_reaches_the_airframe(self):
        # Mirage 2000D centerline AUF 2: the rack hung free under the belly while a GBU-12 touched the nose gear (TASK_370 step 6); TASK_370b
        # raises it to its pylon - offered only with the rack on the pylon (container_place) and the pylon shown
        e = self.entries("fr_m2kd", "W1S5", "gbu-12~1993").get(2)
        if e is not None and e.get("container") == "alm_rk_auf2":
            self.assertIn("pyl_bomb_center", e["parts"])
        self.assertEqual(self.entries("fr_m2kd", "W1S8", "mk-82")[2]["container"], "alm_rk_auf2")       # the wing pylons keep it
        n = 0
        for f in os.listdir(ST):
            if not f.endswith(".json"):
                continue
            for st in self.load(f[:-5])["stations"]:
                for fa in st.get("families", []):
                    for e in fa["counts"]:
                        if e["offered"] and (e.get("container") or "").startswith("alm_rk_"):
                            n += 1
                            self.assertLessEqual(e["geometry"]["gap_m"], counts.FLOAT_M, (f, st["id"], fa["family"], e["count"]))
                            self.assertGreater(e["rack_mass_kg"], 0)
        self.assertGreater(n, 500)

    # -- TASK_370b
    def test_racks_hang_on_their_pylons(self):
        n = placed = 0
        for f in os.listdir(ST):
            if not f.endswith(".json"):
                continue
            for st in self.load(f[:-5])["stations"]:
                for fa in st.get("families", []):
                    for e in fa["counts"]:
                        p = e.get("container_place")
                        if p is not None:
                            self.assertTrue((e.get("container") or "").startswith(("alm_rk_", "alm_pyl_")), (f, st["id"]))   # TASK_373: ALM pylons
                            self.assertEqual((p[0], p[2]), (0.0, 0.0), (f, st["id"]))
                            self.assertTrue(-counts.LIFT_UNDER_M - 1e-6 <= p[1] * counts.U <= counts.LIFT_UP_M + 1e-6, (f, st["id"], p))
                            placed += 1
                        if e["offered"] and e.get("container") == "alm_rk_rpk":
                            self.assertEqual((e["rack_mass_kg"], e.get("rack_fuel_kg")), (100.0, 390.0))
                            n += 1
        self.assertGreater(placed, 500)
        self.assertGreater(n, 0)

    def test_recovered_loads(self):
        # Hornet C outer pylon: the BRU-33 hangs from the A/G pylon's bomb station 1.13 (not the AIM-120 rail 1.3), the pylon shows
        e = self.entries("usn_fa-18c(n)", "W1S3", "mk-83")[2]
        self.assertEqual((e["container"], e["system"], e["station"]), ("alm_rk_bru33", 1, 13))
        self.assertIn("pyl_ag_outer", e["parts"])
        # Su-24M fuselage MBD3 (rack top was 0.13 m under the fuselage) and J-11B MBD3 now offered
        # TASK_374: FAB-250 is x1 on the centerline points (loading chart); the fuselage MBD3 placement is checked with FAB-100
        self.assertEqual(self.entries("wp_su-24m", "W1S5", "fab-100~1983")[2]["container"], "alm_rk_mbd3_u6_68")
        self.assertNotIn(3, self.entries("wp_su-24m", "W1S2", "fab-250"))   # TASK_372b: 2 FAB-250M-62 per fuselage holder (ru.wikipedia Su-24)
        self.assertIn(3, self.entries("wp_su-24m", "W1S1", "fab-250"))      # 3 per center-section holder
        self.assertNotIn(4, self.entries("wp_su-24m", "W1S1", "fab-250"))   # TASK_371: FAB-250 M-62 three per MBD3-U6-68 (locks 1, 4, 6)
        # TASK_373: the J-11B MBD3 hangs on the ALM wing pylon (combined container alm_rk_j11b_pyl_mbd3)
        self.assertTrue(any(e.get("container", "").endswith("_pyl_mbd3") for e in self.entries("plaaf_j-11b", "W1S6", "fab-250~2007").values()))

    def test_stock_carriage_parts_are_replaced(self):
        # F-5E centerline: the model's MER is hidden under the MER-5E, the pylon stays
        e = self.entries("usaf_f-5e", "W1S7", "mk-82")[3]
        self.assertIn("MER_Rack_Center", e.get("parts_hide") or [])
        self.assertNotIn("MER_Rack_Center", e["parts"])
        self.assertIn("Centerline_Pylon", e["parts"])

    def test_j16_x6_on_the_chinese_rack(self):
        for name, sid in (("plaaf_j-16", "W1S5"), ("plan_j-15t", "W1S7"), ("plan_sh-5", "W3S2")):
            ents = self.entries(name, sid, "type-3-250")
            self.assertEqual({ents[n]["container"] for n in range(2, 7) if n in ents}, {"alm_rk_cn_mer6"}, (name, sid))


if __name__ == "__main__":
    unittest.main()
