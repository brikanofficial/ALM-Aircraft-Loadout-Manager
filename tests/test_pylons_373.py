"""TASK_373 (ALM 3.7.3, FORMAT.md 3j): J-11 family wing pylons - each variant gets the pylon it carried (research/pylons_373.json); single
bombs on the pylon's own lock (per-store heights), the MBD3-U6-68 on the pylon (combined container), container_place from MESH_INFO; the
MiG-27 fuselage points without the MBD3-U2T-1. Sheet checks run against $ALM2_BUILD (skipped without built sheets)."""
import json
import os
import unittest

from alm2 import config, payload, pylons, rackrules, almracks

ST = os.path.join(config.BUILD, "stations")
J11 = ("plaaf_j-11", "plaaf_j-11a", "plaaf_j-11b", "plaaf_j-11bh", "plaaf_j-11bg", "plaaf_j-11bgh")
HAVE = all(os.path.isfile(os.path.join(ST, n + ".json")) for n in J11 + ("wp_mig-27", "plaaf_j-16"))


class Unit373Tests(unittest.TestCase):
    def test_each_variant_has_its_pylon(self):
        types = {a: pylons.spec(a, "W1S5")["pylon"] for a in J11}
        self.assertEqual(types["plaaf_j-11b"], types["plaaf_j-11bh"])
        self.assertEqual(types["plaaf_j-11bg"], types["plaaf_j-11bgh"])
        self.assertEqual(types["plaaf_j-11"], types["plaaf_j-11a"])
        self.assertEqual(len(set(types.values())), 3)
        self.assertIsNone(pylons.spec("plaaf_j-11b", "W1S3"))
        self.assertIsNone(pylons.spec("plaaf_j-16", "W1S5"))
        self.assertEqual(pylons.signature_element("plaaf_j-16"), [])

    def test_payload_files_and_inis(self):
        ms = payload.meshes()
        for t in pylons.load()["types"].values():
            single, combo = payload.container(t["pylon"]), payload.container(t["combo"])
            self.assertEqual(single["attachments"], [])                  # the sheet gives the store's position
            self.assertEqual(len(combo["attachments"]), 6)
            self.assertAlmostEqual(combo["mass"], t["mass_kg"] + 148, places=3)
            for n in (t["pylon"], t["combo"]):
                self.assertTrue(payload.files_of(ms[n]))                 # obj, mtl, mat.ini, textures exist
            self.assertGreater(t["container_place"][1] * 67.2, 0.4)
            self.assertLess(t["container_place"][1] * 67.2, 0.61)
            # combo racks draw no research rack id (the MBD3-U6-68 keeps alm_rk_mbd3_u6_68 everywhere else)
        self.assertEqual(almracks.container_for("SU_MBD3_U6_68"), "alm_rk_mbd3_u6_68")

    def test_mig27_fuselage_points_without_mbd3_u2t(self):
        p = rackrules.aircraft_entry("wp_mig-27")["pylons"]
        for sid in ("W1S3", "W1S4", "W1S5"):
            self.assertEqual(p[sid]["racks"], ["SU_MBD2_67U"])
        self.assertIn("SU_MBD3_U2T", p["W1S1"]["racks"])                 # the glove pylons (airwar points 3 / 4) keep it


@unittest.skipUnless(HAVE, "built sheets needed")
class Sheet373Tests(unittest.TestCase):
    def entries(self, name, sid, fid):
        with open(os.path.join(ST, name + ".json")) as fh:
            s = json.load(fh)
        st = next(x for x in s["stations"] if x["id"] == sid)
        fa = next((f for f in st["families"] if f["family"] == fid or f["family"].startswith(fid + "~")), None)
        return {e["count"]: e for e in fa["counts"]} if fa else {}

    def test_singles_on_the_pylon(self):
        for a in J11:
            t = pylons.spec(a, "W1S6")
            for sid in ("W1S5", "W1S6"):
                for fid in ("fab-250", "fab-500"):
                    e = self.entries(a, sid, fid)[1]
                    self.assertTrue(e["offered"], (a, sid, fid))
                    self.assertEqual((e["container"], e["attachments"], e["in_memory"], e["carriage"], e["ready"]), (t["pylon"], [1], True, "pylon", []))
                    self.assertEqual(e["container_place"], t["container_place"])
                    self.assertGreaterEqual(e["geometry"]["rack_store_m"], -0.05)
                    self.assertEqual(e["geometry"]["status"], "ok")
                fab500 = self.entries(a, sid, "fab-500")[1]["unit_positions_by_store"]
                self.assertLess(fab500["wp_fab-500_m54"][0][0][1] if isinstance(fab500["wp_fab-500_m54"][0][0], list) else fab500["wp_fab-500_m54"][0][1],
                                fab500["wp_fab-500"][0][1])              # the fatter M-54 hangs lower

    def test_mbd3_on_the_pylon(self):
        for a in J11:
            t = pylons.spec(a, "W1S6")
            for sid in ("W1S5", "W1S6"):
                f = self.entries(a, sid, "fab-250")
                self.assertEqual(f[3]["container"], t["combo"])
                self.assertTrue(f[3]["offered"])
                self.assertIn("".join(map(str, f[3]["attachments"])), ("146", "236"))
                self.assertFalse(any(e["offered"] and e.get("container") == t["combo"] for n, e in f.items() if n > 3))   # FAB-250M-62: three per MBD3
                self.assertEqual(f[3]["container_place"], t["container_place"])
                self.assertGreater(f[3]["geometry"]["ground_m"], 1.5)
        for sid in ("W1S5", "W1S6"):                                     # J-11 / J-11A FAB-100 x3-x5 on the combined container too
            f = self.entries("plaaf_j-11", sid, "fab-100")
            self.assertEqual([n for n in (3, 4, 5) if f[n]["offered"] and f[n]["container"] == "alm_rk_j11_pyl_mbd3"], [3, 4, 5])
            # fab-100 x6 is the ALM rack now: Dec 12 ready-loaded rack clean-up (test_ready_loaded_1212.py:104)
            self.assertEqual(f[6]["container"], "alm_rk_j11_pyl_mbd3")

    def test_stock_options_and_missiles_unchanged(self):
        for a in ("plaaf_j-11b", "plaaf_j-11bg"):
            self.assertEqual(self.entries(a, "W1S6", "pl-12")[1]["source"], "stock")
        self.assertEqual(self.entries("plaaf_j-16", "W1S5", "type-3-250")[1].get("container", "")[:8] != "alm_pyl_", True)

    def test_mig27_fuselage_entries(self):
        for sid in ("W1S3", "W1S4"):
            for fid in ("fab-500", "rbk-250"):
                self.assertFalse(any(e.get("container") == "alm_rk_mbd3_u2t" for e in self.entries("wp_mig-27", sid, fid).values()))
        self.assertTrue(self.entries("wp_mig-27", "W1S1", "fab-500")[2]["offered"])


if __name__ == "__main__":
    unittest.main()
