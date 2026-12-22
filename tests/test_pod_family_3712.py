"""ALM 3.7.12: a chart row may add a rocket / missile pod family (store type container) to a charted pylon only with the row flag
`pod_family` (counts.add_chart_families); such a pod hangs on the station's stock pod group where a sub-model is shown only for that
group (counts.Solver._candidates).  No G1-G3 row carries the flag, so no earlier sheet gains a pod family."""
import glob
import json
import os
import unittest

from alm2 import config
from alm2 import counts as C
from tests.test_charts_366 import ChartDir, entry, row

ST = os.path.join(config.BUILD, "stations")
CHARTS = os.path.join(config.ROOT, "research", "charts")


def pod_row(family, flags=None):
    r = dict(row(family, 1, "wing station"), kind="rocket_pod")
    if flags:
        r["flags"] = flags
    return r


class PodFamilyTests(ChartDir):
    def _run(self, flags):
        self.write("G4_test.json", {"t": entry({"W1S1": {"cleared": [pod_row("usn_lau-68", flags)]}})})
        st = {"id": "W1S1", "members": [{"system": 1, "station": 1}], "pair": "", "bay": False, "kind": "pylon",
              "options": [{"id": "empty"}, {"id": "o", "family": "usn_lau-3a", "variants": [{"store": "usn_lau-3a", "store_year": 0}], "year": 0}],
              "families": [{"family": "usn_lau-3a", "options": ["o"], "versions": ["usn_lau-3a"], "default": "usn_lau-3a", "type": "container", "cap": 1}]}
        fam = {"families": {"usn_lau-68": {"versions": [{"store": "usn_lau-68", "label": "LAU-68", "type": "container", "year": 0, "layer": "base"},
                                                        {"store": "adf_lau-68", "label": "LAU-68", "type": "container", "year": 0, "layer": "x"}]}}}
        old = os.environ.get("ALM2_CHART_NEW_FAMILY")
        os.environ["ALM2_CHART_NEW_FAMILY"] = "game"
        try:
            C.add_chart_families({"name": "t", "layer": "base"}, [st], {}, fam, {"usn_lau-3a": {"usn_lau-3a"}}, set(), set(), {}, {})
        finally:
            if old is None:
                os.environ.pop("ALM2_CHART_NEW_FAMILY", None)
            else:
                os.environ["ALM2_CHART_NEW_FAMILY"] = old
        return {f["family"]: f for f in st["families"]}

    def test_pod_needs_the_flag(self):
        self.assertEqual(sorted(self._run(None)), ["usn_lau-3a"])                     # as before 3.7.12: weapons only
        got = self._run(["pod_family"])
        self.assertIn("usn_lau-68", got)
        f = got["usn_lau-68"]
        self.assertEqual((f["type"], f["cap"], f["stepper"], f["options"]), ("container", 1, False, []))
        self.assertEqual(f["versions"], ["usn_lau-68"])                                # nation gate: the aircraft's own prefix only


class ResearchTests(unittest.TestCase):
    def test_no_earlier_chart_row_carries_the_flag(self):
        for p in glob.glob(os.path.join(CHARTS, "G[123]_*.json")):
            with open(p, encoding="utf-8") as fh:
                self.assertNotIn("pod_family", fh.read(), os.path.basename(p))


class NewSheetTests(unittest.TestCase):
    """The 3.7.12 AH-1Z sheet (skipped when the build folder has no such sheet)."""
    def setUp(self):
        p = os.path.join(ST, "usmc_ah-1z.json")
        if not os.path.exists(p):
            self.skipTest("no usmc_ah-1z sheet in " + ST)
        with open(p, encoding="utf-8") as fh:
            self.sheet = json.load(fh)

    def test_pods_on_all_four_universal_stations(self):
        want = {"W1S1": ("LAU-3", "Rails_1"), "W1S2": ("LAU-3", "Rails_2"), "W1S3": ("", "Pylons"), "W1S4": ("", "Pylons")}
        by = {s["id"]: s for s in self.sheet["stations"]}
        for sid, (group, part) in want.items():
            fams = {f["family"]: f for f in by[sid]["families"]}
            for fid in ("usn_lau-68~2011", "usn_lau-3a_apkws"):
                self.assertIn(fid, fams, sid)
                es = [e for e in fams[fid]["counts"] if e["offered"]]
                self.assertEqual([e["count"] for e in es], [1], (sid, fid))
                self.assertEqual(es[0]["group"], group, (sid, fid))
                self.assertIn(part, es[0]["parts"], (sid, fid))
        self.assertNotIn("usn_lau-68~2011", {f["family"] for f in by["W1S6"]["families"]})   # wingtips: AIM-9 / AGM-122 only


if __name__ == "__main__":
    unittest.main()
