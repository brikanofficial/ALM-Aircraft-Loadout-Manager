import unittest

import numpy as np

from alm2 import check, geo, mesh


def box(lo, hi):
    """Closed box as (12,3,3) triangles."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    c = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    quads = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    tris = []
    for a, b, cc, d in quads:
        tris += [[c[a], c[b], c[cc]], [c[a], c[cc], c[d]]]
    return np.asarray(tris, np.float32)


def instance(tris, step=0.02):
    pts = geo.sample(tris, step)
    return {"pieces": [{"store": "t", "tris": tris, "pts": pts, "step": step}], "up": np.array([0.0, 1.0, 0.0]),
            "station_up": np.array([0.0, 1.0, 0.0]), "axis": np.array([0.0, 0.0, 1.0]),
            "pos": np.array([0.0, 0.0, 0.0]),
            "box": (tris.reshape(-1, 3).min(axis=0), tris.reshape(-1, 3).max(axis=0))}


class EulerTests(unittest.TestCase):
    def test_unity_order_z_then_x_then_y(self):
        R = mesh.euler((0, 0, 90))                 # roll: x axis goes to y
        np.testing.assert_allclose(R @ [1, 0, 0], [0, 1, 0], atol=1e-9)
        R = mesh.euler((0, 90, 0))                 # yaw: z (forward) goes to x (right)
        np.testing.assert_allclose(R @ [0, 0, 1], [1, 0, 0], atol=1e-9)
        R = mesh.euler((90, 0, 0))                 # pitch: y goes to z
        np.testing.assert_allclose(R @ [0, 1, 0], [0, 0, 1], atol=1e-9)
        R = mesh.euler((0, 90, 90))                # z first, then y
        np.testing.assert_allclose(R @ [1, 0, 0], [0, 1, 0], atol=1e-9)

    def test_obj_parser(self):
        m = mesh.parse_obj("o A\nv 0 0 0\nv 1 0 0\nv 1 1 0\nv 0 1 0\nf 1 2 3 4\no B\nf -4//1 -3//1 -2//1\n".splitlines())
        self.assertEqual(sorted(m), ["a", "b"])
        self.assertEqual(len(m["a"].f), 2)
        mm = mesh.parse_obj("v 1 0 0\nv 2 0 0\nv 2 1 0\nf 1 2 3\n".splitlines(), mirror_x=True)
        self.assertEqual(mm["_"].v[:, 0].tolist(), [-1.0, -2.0, -2.0])


class PlacementTests(unittest.TestCase):
    AC = {"weapon_systems": [{"index": 1, "stations": [
        {"index": 1, "position": [-0.05, -0.01, 0.0], "rotation": [0.0, 0.0, -90.0]}],
        "groups": [{"name": "Twin", "positions": [[0.0, -0.002, 0.0], [0.0, 0.002, 0.01]],
                    "rotations": [[0.0, 0.0, 45.0]], "offset": [0.0, -0.001, 0.0]}]}]}

    def test_plain_station(self):
        (pos, rot), = geo.placements(self.AC, 1, 1, "")
        np.testing.assert_allclose(pos, [-0.05, -0.01, 0.0])
        np.testing.assert_allclose(rot, [0, 0, -90])

    def test_group(self):
        p = geo.placements(self.AC, 1, 1, "twin")
        self.assertEqual(len(p), 2)
        # base = station + offset (unrotated); positions rotated by the station rotation (roll -90: y -> -x... (0,-0.002,0) -> (-0.002,0,0))
        np.testing.assert_allclose(p[0][0], [-0.05 - 0.002, -0.011, 0.0], atol=1e-9)
        np.testing.assert_allclose(p[1][0], [-0.05 + 0.002, -0.011, 0.01], atol=1e-9)
        np.testing.assert_allclose(p[0][1], [0, 0, -45])
        np.testing.assert_allclose(p[1][1], [0, 0, -45])        # last rotation reused

    def test_missing_group_places_nothing(self):
        self.assertEqual(geo.placements(self.AC, 1, 1, "Nope"), [])


class DistanceTests(unittest.TestCase):
    def test_sampling_density(self):
        t = box((0, 0, 0), (1, 0.2, 0.2))
        pts = geo.sample(t, 0.02)
        self.assertGreater(len(pts), 1000)
        g = geo.PointGrid(pts, 0.1)
        q = np.random.default_rng(1).uniform((0, 0, 0), (1, 0.2, 0.2), (200, 3)).astype(np.float32)
        q[:, 1] = 0.2                                             # on the top face
        self.assertLess(float(g.nearest(q).max()), 0.03)

    def test_grid_matches_brute_force(self):
        rng = np.random.default_rng(2)
        a = rng.uniform(0, 1, (400, 3)).astype(np.float32)
        b = rng.uniform(0, 1, (3000, 3)).astype(np.float32)
        d1 = geo.PointGrid(b, 0.1).nearest(a)
        d2 = geo.brute_min(a, b)
        near = d2 < 0.1
        np.testing.assert_allclose(d1[near], d2[near], atol=1e-5)

    def test_parity_inside(self):
        t = box((0, 0, 0), (1, 1, 1))
        p = np.array([[0.4, 0.3, 0.6], [1.5, 0.3, 0.6], [0.4, -0.2, 0.6], [0.97, 0.98, 0.99]])
        self.assertEqual(geo.parity_inside(p, t).tolist(), [True, False, False, True])


class CheckRuleTests(unittest.TestCase):
    """Synthetic airframe: a wing slab above, a wall beside."""

    def airframe(self, extra=None):
        parts = [{"name": "(main)", "cls": "body", "optional": False, "tris": box((-2, 0.0, -2), (2, 0.2, 2))}]
        if extra is not None:
            parts.append(extra)
        af = check.Airframe(parts, 0.02)
        af.set_region((-1, -1, -1), (1, 0.2, 1))
        return af

    def run_store(self, lo, hi, extra=None, hidden=()):
        af = self.airframe(extra)
        inst = instance(box(lo, hi))
        return check.check_instance(af, inst, af.select("body", set(hidden)), [], 0.05, np.random.default_rng(0))

    def test_store_hanging_under_the_wing_is_ok(self):
        r = self.run_store((-0.1, -0.2, -0.5), (0.1, 0.0, 0.5))          # touches the underside with its top
        self.assertEqual(r["status"], "ok")
        self.assertEqual(r["direction"], "up")
        self.assertLess(r["gap_m"], 0.02)

    def test_store_sunk_a_quarter_into_the_wing_is_ok(self):
        r = self.run_store((-0.1, -0.15, -0.5), (0.1, 0.05, 0.5))        # top 5 cm of 20 embedded
        self.assertEqual(r["status"], "ok")

    def test_half_embedded_store_needs_a_recessed_station(self):
        af = self.airframe()
        inst = instance(box((-0.1, -0.1, -0.5), (0.1, 0.1, 0.5)))        # embedded to its axis
        idx = af.select("body", set())
        r = check.check_instance(af, inst, idx, [], 0.05, np.random.default_rng(0))
        self.assertEqual(r["status"], "hit")
        r = check.check_instance(af, inst, idx, [], 0.05, np.random.default_rng(0), sector_cos=0.0)
        self.assertNotEqual(r["status"], "hit")

    def test_store_buried_in_the_wing_is_a_hit(self):
        r = self.run_store((-0.05, 0.03, -0.5), (0.05, 0.17, 0.5))       # wholly inside the slab
        self.assertEqual(r["status"], "hit")
        self.assertGreaterEqual(r["depth_m"], 0.02)

    def test_wall_beside_the_store_is_close_then_hit(self):
        wall = {"name": "Wall", "cls": "body", "optional": False, "tris": box((0.13, -0.6, -1), (0.4, 0.0, 1))}
        r = self.run_store((-0.1, -0.2, -0.5), (0.1, 0.0, 0.5), wall)    # 3 cm beside the store
        self.assertEqual(r["status"], "close")
        self.assertLess(r["clearance_m"], 0.05)
        wall["tris"] = box((0.02, -0.6, -1), (0.4, 0.0, 1))              # 8 cm into the store, from the side
        r = self.run_store((-0.1, -0.2, -0.5), (0.1, 0.0, 0.5), wall)
        self.assertEqual(r["status"], "hit")

    def test_far_store_is_ok_without_contact(self):
        r = self.run_store((-0.1, -0.6, -0.5), (0.1, -0.4, 0.5))
        self.assertEqual((r["status"], r["direction"]), ("ok", ""))

    def test_optional_launcher_around_the_store_is_its_carrier(self):
        tube = {"name": "Launcher", "cls": "body", "optional": True, "tris": box((-0.15, -0.45, -0.4), (0.15, -0.15, 0.4))}
        r = self.run_store((-0.05, -0.35, -0.5), (0.05, -0.25, 0.5), tube)   # missile inside a launcher sub-model
        self.assertEqual((r["status"], r["carrier_part"]), ("ok", "Launcher"))
        tube["optional"] = False                                             # the same box as fixed airframe: hit
        r = self.run_store((-0.05, -0.35, -0.5), (0.05, -0.25, 0.5), tube)
        self.assertEqual(r["status"], "hit")

    def test_pairs(self):
        rng = np.random.default_rng(0)
        a = instance(box((0, 0, 0), (0.2, 0.2, 1)))
        self.assertIsNone(check.pair_distance(a, instance(box((0.3, 0, 0), (0.5, 0.2, 1))), 0.05, rng))
        k = check.pair_distance(a, instance(box((0.23, 0, 0), (0.43, 0.2, 1))), 0.05, rng)
        self.assertEqual(k[0], "clearance")
        self.assertAlmostEqual(k[1], 0.03, delta=0.015)
        k = check.pair_distance(a, instance(box((0.1, 0.05, 0.1), (0.3, 0.15, 0.9))), 0.05, rng)
        self.assertEqual(k[0], "overlap")
        self.assertGreaterEqual(k[2], 0.03)


if __name__ == "__main__":
    unittest.main()
