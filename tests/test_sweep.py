"""2.0.3: swing wings - which stores keep the wings from sweeping (alm2/sweep.py)."""
import hashlib
import json
import os
import tempfile
import unittest

import numpy as np

from alm2 import config, mesh, scan, sweep
from tests.test_geo import box, instance

F111 = {"LeftWingModel": "Left_Wing", "RightWingModel": "Right_Wing",
        "LeftWingPylons": "Pylon_L1,Pylon_L2", "RightWingPylons": "Pylon_R1,Pylon_R2",
        "WingSweepDegreesPerSecond": "10", "NumberOfAngles": "4",
        "SweepAngle1": "0", "SweepSpeed1": "0.5", "SweepAngle2": "25", "SweepSpeed2": "0.9",
        "SweepAngle3": "55", "SweepSpeed3": "2.6"}


def sub(name, parent="", position=(0.0, 0.0, 0.0), rotation=(0.0, 0.0, 0.0)):
    return {"name": name, "parent": parent, "position": list(position), "rotation": list(rotation),
            "scale": [1.0, 1.0, 1.0], "scale_given": True, "mesh": ""}


def yaw_move(theta, origin):
    """Where a point at `origin` (m) goes when the right wing (pivot at 0) sweeps back by theta."""
    return mesh.euler((0.0, theta, 0.0)) @ np.asarray(origin, float)


class SpecTests(unittest.TestCase):
    def test_reads_the_section_as_the_game_does(self):
        sw = sweep.spec(F111)
        self.assertEqual((sw["left"], sw["right"]), ("Left_Wing", "Right_Wing"))
        self.assertEqual(sw["left_pylons"], ["Pylon_L1", "Pylon_L2"])
        self.assertEqual(sw["right_pylons"], ["Pylon_R1", "Pylon_R2"])
        # NumberOfAngles=4 with three angles given: the game reads the 4th as angle 0, speed 0 (the same step as the 1st)
        self.assertEqual(sw["steps"], [{"angle": 0.0, "mach": 0.5}, {"angle": 25.0, "mach": 0.9}, {"angle": 55.0, "mach": 2.6}])

    def test_keys_are_not_case_sensitive(self):
        sw = sweep.spec({k.lower(): v for k, v in F111.items()})
        self.assertEqual(len(sw["steps"]), 3)

    def test_no_sweep_without_wings_or_a_second_angle(self):
        self.assertIsNone(sweep.spec({}))
        self.assertIsNone(sweep.spec(dict(F111, RightWingModel="")))
        self.assertIsNone(sweep.spec(dict(F111, NumberOfAngles="1")))


class MotionTests(unittest.TestCase):
    AC = {"submodels": [sub("Right_Wing", position=(0.03, 0.0, 0.0)),
                        sub("Pylon_R1", "Right_Wing", position=(0.02, -0.002, 0.0)),
                        sub("Right_Flap", "Right_Wing", position=(0.03, 0.0, -0.01)),
                        sub("Left_Wing", position=(-0.03, 0.0, 0.0)),
                        sub("Body")]}

    def setUp(self):
        self.sw = sweep.spec(F111)
        self.mover = sweep.Mover(self.AC, self.sw)

    def test_parts_move_with_the_nearest_wing_or_listed_pylon(self):
        keys = sweep.motion_keys(self.AC, self.sw)
        self.assertEqual(keys["Pylon_R1"], "Pylon_R1")
        self.assertEqual(keys["Right_Flap"], "Right_Wing")
        self.assertEqual(keys["Right_Wing"], "Right_Wing")
        self.assertIsNone(keys["Body"])

    def test_wing_turns_back_about_its_pivot(self):
        M = self.mover.motion("Right_Wing", 30.0)
        pivot = np.array([0.03, 0.0, 0.0]) * sweep.U
        tip = pivot + [5.0, 0.0, 0.0]
        np.testing.assert_allclose(sweep.apply(M, [tip])[0], pivot + yaw_move(30.0, [5.0, 0.0, 0.0]), atol=1e-6)
        self.assertLess(sweep.apply(M, [tip])[0][2], 0.0)                      # swept back = aft

    def test_listed_pylon_moves_without_turning(self):
        M = self.mover.motion("Pylon_R1", 30.0)
        np.testing.assert_allclose(M[:3, :3], np.eye(3), atol=1e-9)
        arm = np.array([0.02, -0.002, 0.0]) * sweep.U          # the pylon's origin, seen from the wing pivot
        np.testing.assert_allclose(M[:3, 3], yaw_move(30.0, arm) - arm, atol=1e-6)
        self.assertAlmostEqual(sweep.yaw(M), 0.0, places=9)
        self.assertAlmostEqual(sweep.yaw(self.mover.motion("Right_Wing", 30.0)), 30.0, places=6)
        np.testing.assert_allclose(self.mover.motion("Pylon_R1", 0.0), np.eye(4), atol=1e-9)

    def test_left_wing_turns_the_other_way(self):
        M = self.mover.motion("Left_Wing", 30.0)
        p = sweep.apply(M, [np.array([-0.03, 0.0, 0.0]) * sweep.U + [-5.0, 0.0, 0.0]])[0]
        self.assertLess(p[2], 0.0)


class StepTests(unittest.TestCase):
    def test_first_step_the_wings_cannot_reach(self):
        angles = [0.0, 25.0, 40.0, 55.0]
        self.assertEqual(sweep.first_step(angles, 31.0), 2)
        self.assertEqual(sweep.first_step(angles, 25.0), 1)
        self.assertEqual(sweep.first_step(angles, 0.5), 1)
        self.assertIsNone(sweep.first_step(angles, None))

    def test_samples_every_degree_and_every_step(self):
        th = sweep.thetas([0.0, 25.5, 40.0])
        self.assertEqual(th[0], 0.0)
        self.assertIn(25.5, th)
        self.assertEqual(th[-1], 40.0)
        self.assertLessEqual(max(np.diff(th)), 1.0 + 1e-9)


def pylon_motion(origins):
    """Motion of keys: 'R' turns about the origin, pylon keys move with their origin without turning."""
    def motion(key, theta):
        M = np.eye(4)
        if key == "R":
            M[:3, :3] = mesh.euler((0.0, theta, 0.0))
        elif key is not None:
            o = np.asarray(origins[key], float)
            M[:3, 3] = yaw_move(theta, o) - o
        return M
    return motion


class EvaluateTests(unittest.TestCase):
    ANGLES = [0.0, 25.0, 40.0, 55.0]

    def run_case(self, parts, items, origins, spawn=None):
        return sweep.evaluate(parts, items, pylon_motion(origins), sweep.thetas(self.ANGLES), spawn=spawn)

    def test_stores_on_two_pylons_of_one_wing_touch_late_in_the_sweep(self):
        # side by side, 0.4 m apart at the forward sweep; the outer one swings in front of / behind the inner one
        items = [{"station": "S1", "option": "o1", "key": "P1", "insts": [instance(box((0.7, -1.0, -1.5), (1.3, -0.4, 1.5)))]},
                 {"station": "S2", "option": "o2", "key": "P2", "insts": [instance(box((1.7, -1.0, -1.5), (2.3, -0.4, 1.5)))]}]
        res = self.run_case([], items, {"P1": (1.0, 0.0, 0.0), "P2": (2.0, 0.0, 0.0)})
        (pair, theta), = res["pairs"].items()
        self.assertEqual(pair, (("S1", "o1"), ("S2", "o2")))
        self.assertTrue(54.0 <= theta <= 55.0, theta)              # cos(t) - 0.6 = 2 cm into each other
        self.assertEqual(sweep.first_step(self.ANGLES, theta), 3)
        self.assertEqual(res["solo"], {})

    def test_inner_store_reaches_the_fuselage(self):
        parts = [{"name": "(main)", "key": None, "tris": box((-1.0, -0.5, -5.0), (0.5, 0.5, 5.0))}]
        items = [{"station": "S1", "option": "o1", "key": "P1", "insts": [instance(box((0.7, -1.0, -1.5), (1.3, -0.4, 1.5)))]}]
        res = self.run_case(parts, items, {"P1": (1.0, 0.0, 0.0)})
        theta, kind, part = res["solo"][("S1", "o1")]
        self.assertEqual((kind, part), ("touch", "(main)"))
        self.assertTrue(38.0 <= theta <= 41.0, theta)              # cos(t) - 0.8 = the store 2 cm into the fuselage
        self.assertEqual(sweep.first_step(self.ANGLES, theta), 2)

    def test_coming_close_without_touching_is_no_clash(self):
        # 0.66 m at the forward sweep, 4 cm at full sweep (1.4645 cos 55 - 0.3 - 0.5): a near miss is not a collision
        parts = [{"name": "(main)", "key": None, "tris": box((-1.0, -0.5, -5.0), (0.5, 0.5, 5.0))}]
        items = [{"station": "S1", "option": "o1", "key": "P1", "insts": [instance(box((1.1645, -1.0, -1.5), (1.7645, -0.4, 1.5)))]}]
        res = self.run_case(parts, items, {"P1": (1.4645, 0.0, 0.0)})
        self.assertEqual(res["solo"], {})

    def test_already_close_at_the_spawn_pose_is_the_base_check_s_business(self):
        # the model places the store 3 cm into the fuselage with the wings at 55 (its spawn pose, which alm2 check
        # measures); sweeping forward and back to that pose is no clash
        parts = [{"name": "(main)", "key": None, "tris": box((-1.0, -0.5, -5.0), (0.3036, 0.5, 5.0))}]
        items = [{"station": "S1", "option": "o1", "key": "P1", "insts": [instance(box((0.2736, -1.0, -1.5), (0.8736, -0.4, 1.5)))]}]
        def motion(key, theta):                        # the store sits at its 55 degree place in the spawn pose
            M = np.eye(4)
            if key == "P1":
                M[:3, 3] = yaw_move(theta, (1.0, 0.0, 0.0)) - yaw_move(55.0, (1.0, 0.0, 0.0))
            return M
        res = sweep.evaluate(parts, items, motion, sweep.thetas(self.ANGLES), spawn=55.0)
        self.assertEqual(res["solo"], {})

    def test_store_hanging_under_a_swinging_wing_without_touching_it(self):
        # a wing tank with its own pylon 12 cm below the wing, no station parent: the wing sweeps away above it
        parts = [{"name": "Left_Wing", "key": "R", "tris": box((0.0, 0.0, -1.0), (4.0, 0.2, 1.0))}]
        items = [{"station": "S5", "option": "tank", "key": None, "insts": [instance(box((2.8, -0.8, -1.5), (3.2, -0.12, 1.0)))]}]
        res = self.run_case(parts, items, {})
        theta, kind, part = res["solo"][("S5", "tank")]
        self.assertEqual((kind, part), ("fixed", "Left_Wing"))
        self.assertEqual(sweep.first_step(self.ANGLES, theta), 1)

    def test_store_under_a_fixed_glove_with_the_wing_above_it(self):
        # the first thing above the store is the fixed glove, the swinging wing slides above that: the store stays
        parts = [{"name": "(main)", "key": None, "tris": box((2.0, 0.0, -1.0), (4.0, 0.1, 1.0))},
                 {"name": "Left_Wing", "key": "R", "tris": box((2.5, 0.15, -1.0), (6.0, 0.3, 1.0))}]
        items = [{"station": "S2", "option": "o2", "key": None, "insts": [instance(box((2.8, -0.8, -1.5), (3.2, -0.05, 1.0)))]}]
        res = self.run_case(parts, items, {})
        self.assertEqual(res["solo"], {})

    def test_store_carried_by_its_own_fixed_rack_stays_with_it(self):
        # a rack the rules show only with this option carries the store; without it the first thing above is the wing
        parts = [{"name": "Left_Wing", "key": "R", "tris": box((0.0, 0.3, -1.0), (4.0, 0.5, 1.0))},
                 {"name": "Rack", "key": None, "tris": box((2.9, 0.0, -0.5), (3.1, 0.3, 0.5)), "only_with": True}]
        tank = box((2.8, -0.6, -1.5), (3.2, 0.0, 1.0))
        items = [{"station": "S1", "option": "racked", "key": None, "with": ["Rack"], "insts": [instance(tank)]},
                 {"station": "S2", "option": "bare", "key": None, "insts": [instance(tank.copy())]}]
        res = self.run_case(parts, items, {})
        self.assertNotIn(("S1", "racked"), res["solo"])
        self.assertEqual(res["solo"][("S2", "bare")][1:], ("fixed", "Left_Wing"))

    def test_grazing_a_part_is_no_clash(self):
        # a fairing under the wing passes 5 mm above a store on a fixed pylon late in the sweep (as the wing root over the
        # Su-24M glove station with Kh-59): coming within 1 cm without sinking in is no clash
        wing = np.concatenate([box((0.5, 0.03, -1.0), (4.0, 0.2, 1.0)), box((2.5, 0.005, 0.5), (3.0, 0.03, 1.0))])
        parts = [{"name": "Left_Wing", "key": "R", "tris": wing},
                 {"name": "(main)", "key": None, "tris": box((1.4, 0.0, -0.3), (1.6, 0.03, 0.3))}]
        items = [{"station": "S1", "option": "o1", "key": None, "insts": [instance(box((1.0, -0.5, -2.0), (2.0, 0.0, 2.0)))]}]
        res = self.run_case(parts, items, {})
        self.assertEqual(res["solo"], {})

    def test_store_already_touching_the_fuselage_may_not_sink_into_it(self):
        parts = [{"name": "(main)", "key": None, "tris": box((-1.0, -0.5, -5.0), (0.7, 0.5, 5.0))}]
        items = [{"station": "S1", "option": "o1", "key": "P1", "insts": [instance(box((0.7, -1.0, -1.5), (1.3, -0.4, 1.5)))]}]
        res = self.run_case(parts, items, {"P1": (1.0, 0.0, 0.0)})
        theta, kind, part = res["solo"][("S1", "o1")]
        self.assertEqual((kind, part), ("touch", "(main)"))
        self.assertTrue(10.0 <= theta <= 16.0, theta)              # 1 - cos(t) = 2 cm inside, then 1 cm more than at 0
        self.assertEqual(sweep.first_step(self.ANGLES, theta), 1)

    def test_store_that_stays_put_under_a_swinging_wing(self):
        # the pylon is part of the wing; the store has no station parent, so the wing sweeps away from it
        parts = [{"name": "Right_Wing", "key": "R", "tris": np.concatenate([box((0.0, 0.0, -1.0), (4.0, 0.2, 1.0)),
                                                                         box((2.9, -0.3, -0.5), (3.1, 0.0, 0.5))])}]
        items = [{"station": "S3", "option": "tank", "key": None,
                  "insts": [instance(box((2.85, -0.7, -1.5), (3.15, -0.3, 1.0)))]}]
        res = self.run_case(parts, items, {})
        theta, kind, part = res["solo"][("S3", "tank")]
        self.assertEqual((kind, part), ("fixed", "Right_Wing"))
        self.assertEqual(sweep.first_step(self.ANGLES, theta), 1)

    def test_store_on_a_swiveling_pylon_may_slide_under_its_wing(self):
        # the store touches the wing's lower surface; the wing turns above it, the store only moves - no clash
        parts = [{"name": "Right_Wing", "key": "R", "tris": box((0.0, 0.0, -2.0), (6.0, 0.2, 2.0))},
                 {"name": "Pylon_R1", "key": "P1", "tris": box((2.95, -0.2, -0.3), (3.05, 0.0, 0.3))}]
        items = [{"station": "S1", "option": "o1", "key": "P1", "insts": [instance(box((2.85, -0.5, -1.0), (3.15, -0.2, 1.0)))]},
                 {"station": "S2", "option": "o2", "key": "P1", "insts": [instance(box((2.8, -0.2, -1.2), (3.2, 0.0, 1.0)))]}]
        res = self.run_case(parts, items, {"P1": (3.0, 0.0, 0.0)})
        self.assertEqual(res["solo"], {})
        self.assertEqual(res["pairs"], {})                         # same pylon: no relative motion

    def test_store_turning_with_its_wing_is_on_a_fixed_pylon(self):
        items = [{"station": "S4", "option": "o4", "key": "R", "insts": [instance(box((2.85, -0.7, -1.5), (3.15, -0.3, 1.0)))]}]
        res = self.run_case([], items, {})
        theta, kind, _ = res["solo"][("S4", "o4")]
        self.assertEqual(kind, "fixed")
        self.assertEqual(sweep.first_step(self.ANGLES, theta), 1)


class LeadingEdgeTests(unittest.TestCase):
    def test_measures_the_leading_edge_sweep_of_a_trapezoid_wing(self):
        t = np.tan(np.radians(30.0))
        root_le, root_te, tip_le, tip_te = [0, 0, 1.0], [0, 0, -2.0], [4.0, 0, 1.0 - 4.0 * t], [4.0, 0, -2.5]
        tris = np.array([[root_le, tip_le, tip_te], [root_le, tip_te, root_te]], np.float32)
        self.assertAlmostEqual(sweep.le_sweep(tris, side=1), 30.0, delta=1.0)
        mirrored = tris * np.array([-1.0, 1.0, 1.0], np.float32)
        self.assertAlmostEqual(sweep.le_sweep(mirrored, side=-1), 30.0, delta=1.0)


class SheetDataTests(unittest.TestCase):
    def test_turns_clash_angles_into_steps(self):
        sw = {"steps": [{"angle": 0.0, "mach": 0.5}, {"angle": 25.0, "mach": 0.9}, {"angle": 55.0, "mach": 2.6}]}
        res = {"solo": {("W2S5", "2.5:b"): (31.0, "touch", "(main)")},
               "pairs": {(("W2S3", "2.3:a"), ("W2S5", "2.5:b")): 49.0}}
        data = sweep.sheet_data(sw, res, 15.6)
        self.assertEqual(data["steps"], [{"angle": 0.0, "deg": 16, "mach": 0.5}, {"angle": 25.0, "deg": 41, "mach": 0.9},
                                         {"angle": 55.0, "deg": 71, "mach": 2.6}])
        self.assertEqual(data["solo"], [{"station": "W2S5", "option": "2.5:b", "step": 2, "kind": "touch", "part": "(main)"}])
        self.assertEqual(data["pairs"], [{"a": "W2S3", "a_option": "2.3:a", "b": "W2S5", "b_option": "2.5:b", "step": 2}])

    def test_no_measured_leading_edge_gives_no_degrees(self):
        sw = {"steps": [{"angle": 0.0, "mach": 0.5}, {"angle": 25.0, "mach": 0.9}]}
        data = sweep.sheet_data(sw, {"solo": {}, "pairs": {}}, None)
        self.assertEqual([s["deg"] for s in data["steps"]], [None, None])


class SheetHookTests(unittest.TestCase):
    SHEET = {"stations": [{"id": "W2S3", "options": [{"id": "empty"}, {"id": "2.3:a"}]}]}
    DATA = {"steps": [{"angle": 0.0, "deg": 16, "mach": 0.5}, {"angle": 25.0, "deg": 41, "mach": 0.9}],
            "solo": [{"station": "W2S3", "option": "2.3:a", "step": 1, "kind": "touch", "part": "(main)"}], "pairs": []}

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old, config.BUILD = config.BUILD, self.tmp.name
        os.makedirs(os.path.join(self.tmp.name, "sweep"))

    def tearDown(self):
        config.BUILD = self.old
        self.tmp.cleanup()

    def store(self, data, sheet):
        scan.dump(os.path.join(self.tmp.name, "sweep", "x.json"), {"data": data, "sheet_signature": sweep.sheet_signature(sheet)})

    def test_build_takes_the_block_for_the_same_stations_and_options(self):
        self.store(self.DATA, self.SHEET)
        self.assertEqual(sweep.for_sheet("x", self.SHEET), self.DATA)
        other = {"stations": [{"id": "W2S3", "options": [{"id": "empty"}, {"id": "2.3:a"}, {"id": "2.3:b"}]}]}
        self.assertIsNone(sweep.for_sheet("x", other))
        self.assertIsNone(sweep.for_sheet("y", self.SHEET))

    def test_no_block_when_nothing_holds_the_wings(self):
        self.store(dict(self.DATA, solo=[]), self.SHEET)
        self.assertIsNone(sweep.for_sheet("x", self.SHEET))


    def test_sweep_step_puts_the_block_into_the_built_sheet_and_moves_its_pins(self):
        sheet = dict(self.SHEET, aircraft="x")
        for folder in ("stations", "stations_special"):
            os.makedirs(os.path.join(self.tmp.name, folder))
        path = os.path.join(self.tmp.name, "stations", "x.json")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(sheet, indent=1) + "\n")
        pin = os.path.join(self.tmp.name, "stations_special", "x.json")
        with open(pin, "w", encoding="utf-8") as fh:
            json.dump({"aircraft": "x", "stations": [], "final_sha1": "old"}, fh)
        self.store(self.DATA, self.SHEET)
        self.assertTrue(sweep.patch_sheet("x"))
        with open(path, "rb") as fh:
            raw = fh.read()
        got = json.loads(raw)
        self.assertEqual(got["wing_sweep"], self.DATA)
        self.assertEqual(list(got)[-1], "wing_sweep")                     # where build.run puts it
        with open(pin, encoding="utf-8") as fh:
            self.assertEqual(json.load(fh)["final_sha1"], hashlib.sha1(raw).hexdigest())
        self.assertFalse(sweep.patch_sheet("x"))                          # nothing to do the second time
        self.store(dict(self.DATA, solo=[]), self.SHEET)                   # nothing holds the wings any more: block goes
        self.assertTrue(sweep.patch_sheet("x"))
        with open(path, encoding="utf-8") as fh:
            self.assertNotIn("wing_sweep", json.load(fh))


if __name__ == "__main__":
    unittest.main()
