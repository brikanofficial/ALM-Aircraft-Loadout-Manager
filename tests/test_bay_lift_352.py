"""TASK_352 step 0: overrides.json kind `bay_conflict` - bay clash rows a person lifted (bays.apply_lifts, layout.fix_blocking)."""
import json
import os
import unittest

from alm2 import bays, config, layout

REASON = "user: lifted in the bomb bay clash review, 2026-12-05"


def opt(k, j, store):
    return {"id": "%d.%d:%s" % (k, j, store), "system": k, "station": j, "value": store, "count": 1, "variants": []}


def sheet():
    sts = []
    for j, x in ((1, 0.5), (2, -0.5), (3, 0.5), (4, -0.5)):
        sts.append({"id": "W1S%d" % j, "name": "Bay %d" % j, "bay": True, "kind": "bay", "pos_m": [x, -1.0, float(j > 2)],
                    "members": [{"system": 1, "station": j}],
                    "options": [{"id": "empty"}, opt(1, j, "bomb"), opt(1, j, "aam")], "families": []})
    return {"aircraft": "t_ac", "stations": sts, "presets": [], "conflicts": []}


def row(a, ao, b, bo, enforce=True):
    return {"a": a, "a_option": ao, "b": b, "b_option": bo, "kind": "overlap", "distance_m": 0.0, "depth_m": 0.0, "in_stock": [],
            "a_store": "", "b_store": "", "enforce": enforce, "override": ""}


def lift(a, ao, b, bo):
    return {"aircraft": "t_ac", "kind": "bay_conflict", "a": a, "a_option": ao, "b": b, "b_option": bo, "reason": REASON}


class LiftTests(unittest.TestCase):
    def test_lift_unenforces_either_order(self):
        sh = sheet()
        sh["conflicts"] = [row("W1S1", "1.1:bomb", "W1S3", "1.3:aam"), row("W1S2", "1.2:bomb", "W1S4", "1.4:aam")]
        n = bays.apply_lifts(sh, [lift("W1S3", "1.3:aam", "W1S1", "1.1:bomb")])
        self.assertEqual(n, 1)
        self.assertFalse(sh["conflicts"][0]["enforce"])
        self.assertEqual(sh["conflicts"][0]["override"], REASON)
        self.assertTrue(sh["conflicts"][1]["enforce"])
        self.assertEqual(bays.apply_lifts(sheet(), [lift("W1S3", "1.3:aam", "W1S1", "1.1:bomb")]), 0)   # no row, nothing
        other = sheet()
        other["aircraft"] = "x"
        other["conflicts"] = [row("W1S1", "1.1:bomb", "W1S3", "1.3:aam")]
        self.assertEqual(bays.apply_lifts(other, [lift("W1S1", "1.1:bomb", "W1S3", "1.3:aam")]), 0)  # other aircraft

    def test_mirror_completion_does_not_add_a_lifted_row_back(self):
        gpos = {"1.1": [0.5, -1.0, 0.0], "1.2": [-0.5, -1.0, 0.0], "1.3": [0.5, -1.0, 1.0], "1.4": [-0.5, -1.0, 1.0]}
        # one side enforced, its mirror lifted: the lifted row stays unenforced and no mirror row is added
        sh = sheet()
        sh["conflicts"] = [row("W1S1", "1.1:bomb", "W1S3", "1.3:aam"), row("W1S2", "1.2:bomb", "W1S4", "1.4:aam")]
        bays.apply_lifts(sh, [lift("W1S2", "1.2:bomb", "W1S4", "1.4:aam")])
        st = layout.fix_blocking(sh, gpos)
        self.assertEqual(st["mirror_added"], 0)
        self.assertEqual(len(sh["conflicts"]), 2)
        self.assertFalse(sh["conflicts"][1]["enforce"])
        self.assertFalse(any("_lifted" in c for c in sh["conflicts"]))
        # without the lift the mirror row is added (the old behavior)
        sh2 = sheet()
        sh2["conflicts"] = [row("W1S1", "1.1:bomb", "W1S3", "1.3:aam")]
        st2 = layout.fix_blocking(sh2, gpos)
        self.assertEqual(st2["mirror_added"], 1)
        self.assertTrue(sh2["conflicts"][1]["enforce"])

    def test_overrides_file_entries(self):
        with open(config.OVERRIDES, encoding="utf-8") as fh:
            ovs = [o for o in json.load(fh)["overrides"] if o["kind"] == "bay_conflict"]
        by = {}
        for o in ovs:
            by.setdefault(o["aircraft"], []).append(o)
            self.assertEqual(o["reason"], REASON)
        self.assertEqual({k: len(v) for k, v in by.items()},
                         {"plan_j-35": 4, "rcaf_cp-140_late": 6, "wp_su-27km": 4, "usn_f-35c": 1, "usn_p-8a": 2, "raaf_p8": 2})

    @unittest.skipUnless(os.path.isfile(os.path.join(config.BUILD, "stations", "usn_p-8a.json")), "generated sheets not there")
    def test_generated_rows_lifted(self):
        with open(config.OVERRIDES, encoding="utf-8") as fh:
            ovs = [o for o in json.load(fh)["overrides"] if o["kind"] == "bay_conflict"]
        for o in ovs:
            with open(os.path.join(config.BUILD, "stations", o["aircraft"] + ".json"), encoding="utf-8") as fh:
                s = json.load(fh)
            want = {(o["a"], o["a_option"]), (o["b"], o["b_option"])}
            rows = [c for c in s["conflicts"] if {(c["a"], c["a_option"]), (c["b"], c["b_option"])} == want]
            self.assertEqual(len(rows), 1, o)
            self.assertFalse(rows[0]["enforce"])
            # 2026-12-19: the US Naval Aviation update gave the F-35C a stock loadout carrying both, which lifts the row without the override
            self.assertIn(rows[0]["override"], (REASON, "a stock loadout carries both"))


if __name__ == "__main__":
    unittest.main()
