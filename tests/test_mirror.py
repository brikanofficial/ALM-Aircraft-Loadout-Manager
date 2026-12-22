"""Revision 10 (TASK_344): mirror-aware station grouping and symmetric blocking.  Synthetic."""
import unittest

from alm2 import build, layout

U = 67.2


def ac_with(stations):
    """stations: [(index, x_m, y_m, z_m)] on weapon system 1."""
    return {"weapon_systems": [{"index": 1, "hardpoint": True, "open_animation": "", "hide_weapons_key": "", "carriage": "",
                                "stations": [{"index": i, "position": [x / U, y / U, z / U], "carriage": "External", "carriage_key": ""}
                                             for i, x, y, z in stations]}]}


def uses_for(keys):
    return {(1, i): {("m", ""): {"table": [(0, "m")]}} for i in keys}


class MirrorGroupingTests(unittest.TestCase):
    def test_a_small_offset_on_one_side_no_longer_moves_a_store_to_another_row(self):
        # F/A-18E: AIM-120 stations 9 (+1.905) / 10 (-1.985), tank stations 27 / 28 (+-2.224), weapon pylons 15 / 16 (+-2.239)
        sts = [(9, 1.905, -0.194, -1.542), (10, -1.985, -0.194, -1.542), (15, 2.239, -0.172, -1.37), (16, -2.239, -0.172, -1.37),
               (27, -2.224, -0.269, -1.747), (28, 2.224, -0.269, -1.747)]
        ac = ac_with(sts)
        slots = build._slots(ac, uses_for([s[0] for s in sts]), [], {"m": {"type": "missile"}})
        rows = sorted(sorted(m[1] for m in sl["members"]) for sl in slots)
        self.assertEqual(rows, [[9], [10], [15, 28], [16, 27]])            # the tank joins the weapon pylon on BOTH sides
        build._names_and_pairs(slots)
        pairs = {sl["id"]: sl["pair"] for sl in slots}
        self.assertEqual(pairs["W1S10"], "W1S9")                          # 8 cm apart, still a mirror pair

    def test_truly_asymmetric_stations_keep_their_own_geometry(self):
        sts = [(1, -2.0, -0.2, 0.0), (2, 2.4, -0.2, 0.0), (3, -2.2, -0.2, 0.0)]
        slots = build._slots(ac_with(sts), uses_for([1, 2, 3]), [], {"m": {"type": "missile"}})
        build._names_and_pairs(slots)
        self.assertEqual(sorted(sorted(m[1] for m in sl["members"]) for sl in slots), [[1, 3], [2]])
        self.assertTrue(all(sl["pair"] == "" for sl in slots))             # 0.2 m and more off: no mirror pair


def st(sid, name, x, opts, pair="", members=None):
    side = "L" if x < 0 else "R" if x > 0 else "C"
    return {"id": sid, "name": name, "pos_m": [x, -0.2, 0.0], "kind": "pylon", "side": side, "pair": pair, "order": 0, "capacity": 1,
            "members": members or [{"system": 1, "station": int(sid[3:])}],
            "families": [{"family": f, "options": [], "counts": [{"count": 1, "offered": True, "system": 1, "station": int(sid[3:]), "source": "stock",
                                                                   "option": "%s:%s" % (sid, f), "clears": []}]} for f in opts],
            "options": [{"id": "empty", "variants": []}] + [{"id": "%s:%s" % (sid, f), "system": 1, "station": int(sid[3:]), "family": f,
                                                             "family_count": 1, "count": 1, "value": f, "variants": []} for f in opts]}


class BlockingTests(unittest.TestCase):
    def sheet(self, presets=()):
        sts = [st("W1S1", "Left 2", -3.0, ["tank"], "W1S2"), st("W1S2", "Right 2", 3.0, ["tank"], "W1S1"),
               st("W1S3", "Left 1", -2.5, ["aim"], "W1S4"), st("W1S4", "Right 1", 2.5, ["aim"], "W1S3")]
        for i, s in enumerate(sorted(sts, key=lambda s: s["pos_m"][0]), 1):
            s["order"] = i
        return {"stations": sts, "conflicts": [], "presets": list(presets), "families": [], "buoys": {"types": []}}

    def test_a_missing_mirror_block_is_added(self):
        sh = self.sheet()
        sh["stations"][2]["families"][0]["counts"][0]["clears"] = [{"count": 0, "family": "", "option": "W1S1:tank", "station": "W1S1"}]
        stats = layout.fix_blocking(sh)
        self.assertEqual(stats["mirror_added"], 1)
        aim_r = sh["stations"][3]["families"][0]["counts"][0]["clears"]
        tank_r = sh["stations"][1]["families"][0]["counts"][0]["clears"]
        self.assertTrue(aim_r == [{"count": 0, "family": "", "option": "W1S2:tank", "station": "W1S2"}] or
                        tank_r == [{"count": 0, "family": "", "option": "W1S4:aim", "station": "W1S4"}])

    def test_geometry_that_really_differs_is_kept_one_sided(self):
        sh = self.sheet()
        sh["stations"][3]["pos_m"][0] = 2.6                      # the right AAM station sits 0.1 m further out
        sh["stations"][2]["families"][0]["counts"][0]["clears"] = [{"count": 0, "family": "", "option": "W1S1:tank", "station": "W1S1"}]
        stats = layout.fix_blocking(sh)
        self.assertEqual((stats["mirror_added"], stats["geometry_kept"]), (0, 1))

    def test_never_a_block_between_picks_a_stock_loadout_carries(self):
        pre = [{"name": "Ferry", "nation": "", "picks": [{"station": "W1S1", "option": "W1S1:tank"}, {"station": "W1S3", "option": "W1S3:aim"}]}]
        sh = self.sheet(pre)
        sh["stations"][2]["families"][0]["counts"][0]["clears"] = [{"count": 0, "family": "", "option": "W1S1:tank", "station": "W1S1"}]
        sh["conflicts"] = [{"a": "W1S1", "a_option": "W1S1:tank", "b": "W1S3", "b_option": "W1S3:aim", "kind": "overlap", "enforce": True, "override": ""}]
        stats = layout.fix_blocking(sh)
        self.assertEqual(sh["stations"][2]["families"][0]["counts"][0]["clears"], [])
        self.assertFalse(sh["conflicts"][0]["enforce"])
        self.assertEqual(stats["stock_dropped"], 2)
        self.assertEqual(stats["mirror_added"], 0)                # nothing left to mirror on the left; the right gets none either


if __name__ == "__main__":
    unittest.main()
