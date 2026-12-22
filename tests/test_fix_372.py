"""TASK_372 (ALM 3.7.2 data): CLB 4 ejector spacing, stock counts on the ALM rack (F-111C, F-5E, Mirage III / 5, B-52D), clears for
other stations' sub-models in the way (research/part_clears_372.json), the unused single-pylon I-beam removed.  Sheet checks run
against $ALM2_BUILD (skipped without built sheets)."""
import json
import os
import unittest

from alm2 import build, config

ST = os.path.join(config.BUILD, "stations")
HAVE = os.path.isfile(os.path.join(ST, "fr_f1a.json")) and os.path.isfile(os.path.join(ST, "rcaf_cf-18.json"))
PAY = os.path.join(config.ROOT, "payload")


class Unit372Tests(unittest.TestCase):
    def test_part_clears_rows_are_classified(self):
        with open(os.path.join(config.ROOT, "research", "part_clears_372.json"), encoding="utf-8") as fh:
            d = json.load(fh)
        self.assertTrue(d["_doc"])
        self.assertTrue(set(r["class"] for r in d["rows"]) <= {"own_pylon", "own_hardware", "clash", "unclear"})
        self.assertTrue(all(r["owners"] for r in d["rows"] if r["class"] == "clash"))
        self.assertTrue(all(not r["owners"] for r in d["rows"] if r["class"] != "clash"))

    def test_apply_part_clears(self):
        sheet = {"stations": [
            {"id": "A", "options": [{"id": "empty"}], "families": [{"family": "mk-82", "counts": [
                {"count": 2, "offered": True, "container": "alm_rk_bru33", "stock_options": [], "clears": []}]}]},
            {"id": "B", "options": [{"id": "empty"}, {"id": "1.2:x|RAIL", "group": "RAIL"}, {"id": "1.2:y|OTHER", "group": "OTHER"}],
             "families": []}],
            "parts": [{"name": "rail", "mode": "rule", "default": "hidden", "hidden_when": [],
                       "shown_when": [{"station": "B", "option": "", "group": "RAIL", "rack": "", "member": ""}]}],
            "presets": []}
        rows = [{"station": "A", "family": "mk-82", "count": 2, "container": "alm_rk_bru33", "part": "rail", "owners": ["B"], "class": "clash"}]
        self.assertEqual(build.apply_part_clears(sheet, rows), (1, 1, 0))
        self.assertEqual(sheet["stations"][0]["families"][0]["counts"][0]["clears"],
                         [{"station": "B", "option": "1.2:x|RAIL", "family": "", "count": 0}])

    def test_single_pylon_ibeam_back_for_the_b52g(self):
        # TASK_372 removed the 12-station single-pylon I-beam (no sheet used it); 2026-12-12 (Brikan, B-52G card "Build the I-beam",
        # FORMAT.md 3n) brought it back for the B-52G, whose game file has one station per pylon (research US_IBEAM2MER)
        with open(os.path.join(PAY, "racks.json"), encoding="utf-8") as fh:
            racks = json.load(fh)
        with open(os.path.join(PAY, "meshes.json"), encoding="utf-8") as fh:
            meshes = json.load(fh)
        self.assertEqual(racks["alm_rk_b52_ibeam"]["rack_ids"], ["US_IBEAM2MER"])
        self.assertEqual(racks["alm_rk_b52_ibeam"]["attachments"], 12)
        self.assertEqual(meshes["alm_rk_b52_ibeam"]["mesh"], "weapons/alm_racks/b52_ibeam.obj")
        with open(os.path.join(PAY, "ammunition", "alm_rk_b52_ibeam.ini"), encoding="utf-8") as fh:
            self.assertEqual(sum(1 for l in fh if l.startswith("AttachmentPosition")), 12)
        self.assertTrue(os.path.isfile(os.path.join(PAY, "weapons", "alm_racks", "b52_ibeam.mtl")))   # the halves' mtllib too

    def test_clb4_wider(self):
        with open(os.path.join(PAY, "ammunition", "alm_rk_clb4.ini"), encoding="utf-8") as fh:
            xs = [abs(float(l.split("=")[1].split(",")[0])) for l in fh if l.startswith("AttachmentPosition")]
        self.assertEqual(len(xs), 4)
        self.assertTrue(all(abs(x * 67.2 - 0.216) < 0.002 for x in xs), xs)


@unittest.skipUnless(HAVE, "no built sheets in $ALM2_BUILD")
class Sheets372Tests(unittest.TestCase):
    _c = {}

    def load(self, name):
        if name not in self._c:
            with open(os.path.join(ST, name + ".json"), encoding="utf-8") as fh:
                self._c[name] = json.load(fh)
        return self._c[name]

    def offered(self, name, sid, fid):
        st = next(x for x in self.load(name)["stations"] if x["id"] == sid)
        f = next((f for f in st["families"] if f["family"] == fid), None)
        return {e["count"]: e for e in (f["counts"] if f else []) if e["offered"]}

    def test_clb4_four_samp(self):
        for ac in ("fr_f1a", "fr_f1c", "fr_f1e"):
            for sid in ("W1S3", "W1S5"):
                off = self.offered(ac, sid, "fr_samp_t25")
                self.assertEqual(off[4]["container"], "alm_rk_clb4", (ac, sid))
                self.assertEqual(off[3]["container"], "alm_rk_clb4", (ac, sid))

    def test_stock_counts_on_alm_rack(self):
        for ac, sid, fid, n, rack in (("raaf_f-111c", "W2S3", "mk-82", 6, "alm_rk_bru3a"), ("raaf_f-111c_aup", "W2S4", "mk-82", 6, "alm_rk_bru3a"),
                                      ("usaf_f-5e", "W1S7", "mk-82", 5, "alm_rk_mer5e"), ("rok_f5e", "W1S7", "mk-82", 5, "alm_rk_mer5e"),
                                      ("ch_f-5e", "W1S7", "mk-82", 5, "alm_rk_mer5e"), ("fr_mirage_iii", "W1S2", "mk-82", 3, "alm_rk_rpk"),
                                      ("ch_mirage_vc", "W1S3", "mk-82", 3, "alm_rk_rpk"), ("usaf_b-52d", "W2S1", "m-117", 4, "alm_rk_b52_ibeam_f"),
                                      ("usaf_b-52d", "W2S2", "mk-82", 6, "alm_rk_b52_ibeam_a")):
            e = self.offered(ac, sid, fid)[n]
            self.assertEqual(e["container"], rack, (ac, sid, fid, n))
            self.assertIn(e["geometry"]["status"], ("ok", "close"), (ac, sid, fid, n))
            self.assertTrue(e["stock_options"], (ac, sid, fid, n))          # the stock preset keeps the stock option

    def test_mirage_iii_center_keeps_ter(self):
        self.assertEqual(self.offered("fr_mirage_iii", "W1S3", "mk-82")[3]["rack"], "TER")          # PM-3 holds two

    def test_part_clears_in_sheets(self):
        e = self.offered("rcaf_cf-18", "W1S4", "mk-82")[2]
        self.assertEqual(e["container"], "alm_rk_bru33")
        self.assertIn("1.2:DateBased_Sparrow|AIM7", {c["option"] for c in e["clears"] if c["station"] == "W1S2"})
        # TASK_374: Su-24 centerline FAB-250 x1 per point (loading chart) - the W1S6 MBD3 x2, whose rack hit the W1S2 / W1S3 twin racks
        # (part clears), is no longer offered
        self.assertNotIn(2, self.offered("wp_su-24m", "W1S6", "fab-250"))
        notes = [n for n in self.load("rcaf_cf-18")["notes"] if n["kind"] == "part_clears"]
        self.assertEqual(len(notes), 1)
        self.assertFalse([n for n in self.load("plaaf_h-6k_late")["notes"] if n["kind"] == "part_clears"])   # own pylons: benign

    def test_documented_limits_kept(self):
        self.assertNotIn(4, self.offered("wp_su-27", "W1S1", "fab-250~1990"))       # FAB-250M-62: 3 per MBD3-U6-68 (locks 1, 4, 6)
        self.assertIn(2, self.offered("fr_m2kd", "W1S5", "gbu-12~1993"))             # TASK_372b: item 1 option B applied (AUF 2 +15 mm / side)
        self.assertNotIn(4, self.offered("plaaf_j-16", "W1S7", "gb-250"))
        self.assertNotIn(2, self.offered("raaf_fa-18f", "W1S3", "gbu-16"))


if __name__ == "__main__":
    unittest.main()
