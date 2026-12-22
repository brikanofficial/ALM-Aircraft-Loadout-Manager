"""Strip layout (FORMAT.md 12, revision 5): columns left -> right, split / bay / buoys columns, points.  Synthetic."""
import unittest

from alm2 import strip


def st(sid, x, y, z, kind="pylon", order=0):
    return {"id": sid, "pos_m": [x, y, z], "kind": kind, "order": order}


class StripLayoutTests(unittest.TestCase):
    def test_columns(self):
        sts = [st("L2", -3.0, -0.5, 0.0, order=1), st("L1f", -0.5, -0.9, 2.8, order=2), st("L1a", -0.45, -0.9, -1.5, order=3),
               st("C", 0.0, -1.0, 0.0, order=4), st("R1", 0.5, -0.9, 0.0, order=5), st("R2", 3.0, -0.5, 0.0, order=6),
               st("B1", 0.0, -0.6, 1.0, "bay", 7), st("B2", 0.2, -0.6, 0.0, "bay", 8),
               st("S1", 0.0, -0.4, -3.0, "buoy", 9)]
        sts += [st("K%d" % i, 1.5, -1.1, i * 0.1, order=20 + i) for i in range(6)]       # 6 at one spot -> bay
        cols = strip.columns_of(sts)
        kinds = [(c["kind"], [s["id"] for s in c["stations"]]) for c in cols]
        self.assertEqual(kinds[0], ("station", ["L2"]))
        self.assertEqual(kinds[1], ("split", ["L1f", "L1a"]))
        self.assertEqual(cols[1]["positions"], ["fwd", "aft"])
        self.assertEqual(kinds[2][0], "bay")
        self.assertEqual(sorted(kinds[2][1]), ["B1", "B2"] + ["K%d" % i for i in range(6)])
        self.assertEqual(kinds[3], ("buoys", ["S1"]))
        self.assertEqual([k for k, _ in kinds[4:]], ["station", "station", "station"])  # C, R1, R2

    def test_layout_points(self):
        sheet = {"stations": [st("L", -3.0, -0.5, 0.0, order=1), st("R", 3.0, -0.5, 0.0, order=2)]}
        lay = strip.layout(sheet, {"xmax_abs": 5.0, "ymin": -1.5, "ymax": 1.5})
        pts = {p["station"]: (p["x"], p["y"]) for p in lay["points"]}
        self.assertAlmostEqual(pts["L"][0] + pts["R"][0], strip.W, places=0)          # mirrored about the center
        self.assertLess(pts["L"][0], strip.W / 2)                                       # left wing on the left (rear view)
        self.assertTrue(0 <= pts["L"][1] <= strip.H)
        self.assertEqual(lay["square"]["top"], strip.H + strip.ROW_GAP)
        self.assertLess(lay["columns"][0]["x"], lay["columns"][1]["x"])


if __name__ == "__main__":
    unittest.main()
