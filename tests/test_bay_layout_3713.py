"""ALM 3.7.13: researched bay layouts (chart rows flagged bay_layout with a `layout`) and research-backed withdrawals (entry `withdrawn`)."""
import json
import os
import unittest

from alm2 import charts, config
from alm2 import counts as C
from tests.test_charts_366 import ChartDir, entry, row

ST = os.path.join(config.BUILD, "stations")


def bay_row(family, n, layout=True):
    r = dict(row(family, n, "KD4-248"), flags=["bay_layout"] if layout else [])
    if layout:
        r["layout"] = {"rack": "KD4-248", "positions": [[-0.4, 0.0, 0.0], [0.4, 0.0, 0.0]][:n]}
    return r


class ChartTests(ChartDir):
    BAY = {"id": "W1S1", "bay": True, "kind": "bay", "members": [{"system": 1, "station": 1}]}

    def test_a_bay_takes_only_layout_rows(self):
        self.write("G4_t.json", {"t": entry({"W1S1": {"cleared": [bay_row("fab-3000", 2), bay_row("fab-500", 6, layout=False)]}})})
        c = charts.station("t", self.BAY)
        self.assertEqual([(r["family"], len(r["layout"]["positions"])) for r in c["cleared"]], [("fab-3000", 2)])
        self.write("G4_t.json", {"t": entry({"W1S1": {"cleared": [bay_row("fab-500", 6, layout=False)]}})})
        self.assertIsNone(charts.station("t", self.BAY))                    # as before 3.7.13: no layout, no bay chart

    def test_withdrawn_needs_a_sourced_record(self):
        e = entry({})
        e["withdrawn"] = [{"family": "bgm-71", "status": "sourced", "source": "https://example.org", "why": "never carried"},
                          {"family": "agm-65", "status": "ai_lead", "source": "https://example.org"},
                          {"family": "mk-82", "status": "sourced", "source": ""}]
        self.write("G4_t.json", {"t": e})
        w = charts.withdrawn("t")
        self.assertEqual([x["family"] for x in w], ["bgm-71"])
        self.assertIn("never carried", w[0]["reason"])

    def test_a_bay_gets_a_new_family_from_a_layout_only(self):
        self.write("G4_t.json", {"t": entry({"W1S1": {"cleared": [bay_row("fab-3000", 2)]}})})
        st = dict(self.BAY, pair="", options=[{"id": "empty"}], families=[])
        fam = {"families": {"fab-3000": {"versions": [{"store": "wp_fab-3000_m54", "label": "FAB-3000_M54", "type": "bomb", "year": 0, "layer": "base"}]}}}
        old = os.environ.get("ALM2_CHART_NEW_FAMILY")
        os.environ["ALM2_CHART_NEW_FAMILY"] = "game"
        try:
            C.add_chart_families({"name": "t", "layer": "base"}, [st], {}, fam, {"fab-500": {"wp_fab-500_m54"}}, set(), set(), {}, {})
        finally:
            if old is None:
                os.environ.pop("ALM2_CHART_NEW_FAMILY", None)
            else:
                os.environ["ALM2_CHART_NEW_FAMILY"] = old
        self.assertEqual([(f["family"], f["cap"], f["stepper"]) for f in st["families"]], [("fab-3000", 2, True)])


class SheetTests(unittest.TestCase):
    """The 3.7.13 sheets (skipped without them in config.BUILD)."""
    def load(self, ac):
        p = os.path.join(ST, ac + ".json")
        if not os.path.exists(p):
            self.skipTest("no " + ac)
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)

    def test_tu4_bays_and_ah1z_tow(self):
        s = self.load("sov_tu4")
        for st in (x for x in s["stations"] if x["bay"]):
            got = {f["family"]: max(c["count"] for c in f["counts"] if c["offered"]) for f in st["families"]}
            self.assertEqual(got, {"fab-250": 24, "fab-500": 8, "fab-1500": 4, "fab-3000": 2})
        a = self.load("usmc_ah-1z")
        wd = {(st["id"], f["family"]) for st in a["stations"] for f in st["families"] if f.get("withdrawn")}
        # 2026-12-19: the US Naval Aviation update changed the AH-1Z loadouts: no withdrawn TOW family left, new stations hash
        self.assertEqual(wd, set())
        self.assertEqual(a["stations_hash"], "15020599c05aab00")                 # saved custom loadouts keep their stations

    def test_no_other_sheet_carries_the_new_fields(self):
        for f in sorted(os.listdir(ST)):
            if f[:-5] in ("usmc_ah-1z", "sov_tu4", "sov_tu4ks"):
                continue
            with open(os.path.join(ST, f), encoding="utf-8") as fh:
                t = fh.read()
            if '"withdrawn"' in t:          # 2.0.4: a buoy type a source rules out is `withdrawn` (alm2/buoyres.py), not 3.7.13
                d = json.loads(t)
                for bt in (d.get("buoys") or {}).get("types", []):
                    bt.pop("withdrawn", None)
                t = json.dumps(d)
            self.assertNotIn('"withdrawn"', t, f)
            self.assertNotIn('"research_layout"', t, f)


if __name__ == "__main__":
    unittest.main()
