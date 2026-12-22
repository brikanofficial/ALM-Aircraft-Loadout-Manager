"""TASK_372b (ALM 3.7.2, user decisions 2026-12-07): AUF 2 / Nafgan option B (rack layouts from item 1), research store limits
(rack_research.json `store_limits`: Su-24 fuselage MBD3-U6-68 FAB-250M-62 x2; TASK_374: centreline x1), MiG-27 centreline without the MBD3-U2T-1, the
payload's mtllib files.  Sheet checks run against $ALM2_BUILD (skipped without built sheets)."""
import json
import os
import tempfile
import unittest

from alm2 import config, payload, rackrules

ST = os.path.join(config.BUILD, "stations")
HAVE = all(os.path.isfile(os.path.join(ST, n + ".json")) for n in ("fr_m2kd", "ara_dagger", "wp_su-24m", "wp_mig-27"))
PAY = os.path.join(config.ROOT, "payload")
U = 67.2


def atts(name):
    with open(os.path.join(PAY, "ammunition", name + ".ini"), encoding="utf-8") as fh:
        return [[float(x) * U for x in l.split("=")[1].split(",")] for l in fh if l.startswith("AttachmentPosition")]


def obj_extent(name, axis, lod="", side=1):
    """the largest |coordinate| (m) along axis of the vertices of one LOD object on one side (side +1 / -1)"""
    cur, best = None, 0.0
    with open(os.path.join(PAY, "weapons", "alm_racks", name + ".obj"), encoding="utf-8") as fh:
        for l in fh:
            if l.startswith("o "):
                cur = l.split()[1]
            elif l.startswith("v ") and cur == name + lod:
                v = float(l.split()[1 + axis]) * U
                if v * side > best:
                    best = v * side
    return best


class Unit372bTests(unittest.TestCase):
    def test_auf2_store_axes_398_mm(self):
        a = atts("alm_rk_auf2")
        self.assertEqual(len(a), 2)
        self.assertAlmostEqual(a[1][0] - a[0][0], 0.398, delta=0.0015)

    def test_nafgan_release_units_2_23_m(self):
        a = atts("alm_rk_nafgan")
        self.assertEqual(len(a), 2)
        self.assertAlmostEqual(a[0][2] - a[1][2], 2.23, delta=0.002)

    def test_rack_meshes_moved_alike_in_every_lod(self):
        # every object the rack file has: LOD0 and whatever LOD objects it carries (3.7.16: the payload files hold LOD0 only)
        lods = {}
        for name in ("nafgan", "auf2"):
            with open(os.path.join(PAY, "weapons", "alm_racks", name + ".obj"), encoding="utf-8") as fh:
                lods[name] = [l.split()[1][len(name):] for l in fh if l.startswith("o " + name)]
            self.assertIn("", lods[name])                                                     # the main object is there
        for lod in lods["nafgan"]:
            self.assertAlmostEqual(obj_extent("nafgan", 2, lod, 1), 2.045, delta=0.002)       # the beam ends did not move
        auf2 = {"": (1, 0.294), "_lod1": (1, 0.263), "_lod2": (-1, 0.263)}                     # outer pads 588 mm (were 558)
        for lod in lods["auf2"]:
            self.assertAlmostEqual(obj_extent("auf2", 0, lod, auf2[lod][0]), auf2[lod][1], delta=0.002)

    def test_store_limit_rule(self):
        d = {"aircraft": {"x": {"pylons": {}, "store_limits": {
            "W1S2": [{"family": "fab-250", "count": 2, "status": "sourced", "source": "s"}],
            "W1S5": [{"family": "fab-250", "count": 1, "status": "assumed", "source": "s"}]}}}}
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "_t372b_rr.json")
            with open(p, "w", encoding="utf-8") as fh:
                json.dump(d, fh)
            st = lambda i, pair="": {"id": i, "members": [], "pair": pair}
            self.assertEqual(rackrules.store_limit("x", st("W1S2"), "fab-250", path=p)["count"], 2)
            self.assertEqual(rackrules.store_limit("x", st("W1S2"), "fab-250~1983", path=p)["count"], 2)    # the clearance-dated alias
            self.assertIsNone(rackrules.store_limit("x", st("W1S2"), "fab-500", path=p))
            self.assertIsNone(rackrules.store_limit("x", st("W1S5"), "fab-250", path=p))                  # not sourced: no limit
            self.assertEqual(rackrules.store_limit("x", st("W1S3", "W1S2"), "fab-250", [st("W1S2", "W1S3")], path=p)["count"], 2)   # mirror

    def test_su24_research(self):
        # TASK_374 (user decision 2026-12-07): the airwar.ru loading chart - centerline x1, side fuselage x2, Su-24M / Su-24KM outer pylons x2
        for ac in ("wp_su-24a", "wp_su-24m", "wp_su-24km"):
            lim = rackrules.aircraft_entry(ac)["store_limits"]
            want = {"W1S2": 2, "W1S3": 2, "W1S5": 1, "W1S6": 1}
            if ac != "wp_su-24a":
                want.update({"W1S7": 2, "W1S8": 2})
            self.assertEqual({k: v[0]["count"] for k, v in lim.items()}, want, ac)
            self.assertTrue(all(r[0]["store"] == "FAB-250M-62" and "airwar.ru" in r[0]["source"] for r in lim.values()), ac)

    def test_mig27_centerline_without_mbd3_u2t(self):
        p = rackrules.aircraft_entry("wp_mig-27")["pylons"]
        self.assertEqual(p["W1S5"]["racks"], ["SU_MBD2_67U"])
        self.assertIn("SU_MBD3_U2T", p["W1S1"]["racks"])                     # the glove pylons keep it

    def test_payload_copies_the_mtllib(self):
        self.assertIn("weapons/alm_racks/b52_ibeam.mtl", payload.files_of(payload.meshes()["alm_rk_b52_ibeam_f"]))
        self.assertIn("weapons/alm_racks/b52_ibeam.mtl", payload.files_of(payload.meshes()["alm_rk_b52_ibeam_a"]))


@unittest.skipUnless(HAVE, "no built sheets in $ALM2_BUILD")
class Sheets372bTests(unittest.TestCase):
    _c = {}

    def load(self, name):
        if name not in self._c:
            with open(os.path.join(ST, name + ".json"), encoding="utf-8") as fh:
                self._c[name] = json.load(fh)
        return self._c[name]

    def entries(self, name, sid, fid):
        st = next(x for x in self.load(name)["stations"] if x["id"] == sid)
        f = next((f for f in st["families"] if f["family"] == fid), None)
        return {e["count"]: e for e in (f["counts"] if f else [])}

    def test_auf2_gbu12_pair(self):
        for ac, sid, fid in (("fr_m2kd", "W1S5", "gbu-12~1993"), ("fr_m2kd", "W1S3", "gbu-12~1993"), ("fr_m2kd", "W1S4", "gbu-12~1993"),
                             ("fr_m2kd_rmv", "W1S5", "gbu-12~1993"), ("fr_m2kd_rmv", "W1S3", "gbu-12")):
            e = self.entries(ac, sid, fid)[2]
            self.assertTrue(e["offered"], (ac, sid))
            self.assertEqual(e["container"], "alm_rk_auf2")
            self.assertFalse(e.get("over_max_kg"))
        st = next(x for x in self.load("fr_m2kd")["stations"] if x["id"] == "W1S5")
        self.assertEqual(sorted(next(f for f in st["families"] if f["family"] == "gbu-12~1993")["versions"]), ["usn_gbu-12", "usn_gbu-12d"])

    def test_nafgan_mk82_pair(self):
        e = self.entries("ara_dagger", "W1S5", "mk-82")
        self.assertTrue(e[2]["offered"])
        self.assertEqual(e[2]["container"], "alm_rk_nafgan")
        self.assertTrue(all(e[n]["offered"] for n in (3, 4, 5, 6)))          # x3-x6 stay on the MER

    def test_su24_fuselage_two_center_section_three(self):
        # TASK_374: side fuselage holders x2 (as 3.7.2), centerline points x1 (loading chart; was x2), center-section holders x3
        for ac in ("wp_su-24a", "wp_su-24m", "wp_su-24km"):
            for sid, most in (("W1S2", 2), ("W1S3", 2), ("W1S5", 1), ("W1S6", 1)):
                for fid in ("fab-250", "fab-250~1983"):
                    e = self.entries(ac, sid, fid)
                    if not e:
                        continue
                    self.assertTrue(e[most]["offered"], (ac, sid, fid))
                    if most + 1 in e:
                        self.assertFalse(e[most + 1]["offered"], (ac, sid, fid))
                        if fid == "fab-250":                # TASK_375: side points x3 = rack-overlap (no inner side frame) or the limit
                            self.assertIn(e[most + 1]["geometry"]["status"], ("store_limit", "rack-overlap") if sid in ("W1S2", "W1S3")
                                          else ("store_limit",), (ac, sid))
            for sid in ("W1S1", "W1S4"):
                self.assertTrue(self.entries(ac, sid, "fab-250")[3]["offered"], (ac, sid))

    def test_mig27_centerline_single_500(self):
        for fid in ("fab-500", "rbk-250"):
            self.assertNotIn(2, self.entries("wp_mig-27", "W1S5", fid))
        self.assertTrue(self.entries("wp_mig-27", "W1S1", "fab-500")[2]["offered"])          # glove pylon twin kept


if __name__ == "__main__":
    unittest.main()
