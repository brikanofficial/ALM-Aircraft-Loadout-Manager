"""Count tables (FORMAT.md 3c, revision 5): rack families, rack by count, candidate order, the base-game TER,
mirroring, and the rack-keyed part conditions.  Synthetic aircraft, no game data or meshes needed."""
import unittest

from alm2 import counts as C
from alm2 import parts

U = 67.2


def group(name, positions, rotations=None, offset=None):
    return {"name": name, "positions": positions, "rotations": rotations or [], "offset": offset}


MER6 = [[0, -0.0078, -0.0159], [0, -0.0078, 0.0174], [-0.0045, -0.0038, -0.0159],
        [-0.0045, -0.0038, 0.0174], [0.0045, -0.0038, -0.0159], [0.0045, -0.0038, 0.0174]]


def stores():
    s = {"mk82": {"name": "mk82", "type": "bomb", "mass": 227.0, "fuel": 0.0, "round": "", "attachments": [], "layer": "base",
                  "model": {"ResourcesMesh": "mk82"}},
         "usn_ter_mk82_3": {"name": "usn_ter_mk82_3", "type": "container", "mass": 50.0, "fuel": 0.0, "round": "mk82",
                            "layer": "base", "model": {"ResourcesMesh": "usn_ter"},
                            "attachments": [{"position": [0, -0.0076, 0.0004], "rotation": [0, 0, 0]},
                                            {"position": [0.0045, -0.0036, 0.0004], "rotation": [0, 0, 45]},
                                            {"position": [-0.0045, -0.0036, 0.0004], "rotation": [0, 0, -45]}]},
         "lau10": {"name": "lau10", "type": "container", "mass": 60.0, "fuel": 0.0, "round": "zuni", "layer": "base",
                   "model": {"ResourcesMesh": "usn_lau-10a"}, "attachments": [{"position": [0, 0, 0], "rotation": [0, 0, 0]}] * 4},
         "zuni": {"name": "zuni", "type": "aerialrocket", "mass": 50.0, "round": "", "attachments": [], "layer": "base"}}
    return s


def option(k, j, value, group_, count, store, loadouts=1, family="mk-82", rack="MER"):
    return {"id": "%d.%d:%s" % (k, j, value), "system": k, "station": j, "value": value, "group": group_, "count": count,
            "variants": [{"from": 0, "store": store}], "loadouts": ["L%d" % i for i in range(loadouts)],
            "family": family, "family_count": count, "rack": rack, "rack_label": rack}


def a6e_like():
    """Two wing stations (left 1.1 at x=-3.4 m, right 1.2 mirrored) with the aircraft's own MER groups."""
    x = -3.4 / U
    groups = [group("MER6", MER6), group("MER4L", [MER6[i] for i in (0, 1, 2, 3)]),
              group("MER4R", [MER6[i] for i in (0, 1, 4, 5)]), group("AGM84", [[0, -0.004, 0]])]
    ac = {"name": "t", "weapon_systems": [{"index": 1, "hardpoint": True, "groups": groups, "stations": [
        {"index": 1, "position": [x, -0.01, 0], "rotation": [0, 0, 0], "parent": ""},
        {"index": 2, "position": [-x, -0.01, 0], "rotation": [0, 0, 0], "parent": ""}]}]}
    left = [option(1, 1, "mk82|MER6", "MER6", 6, "mk82", 3), option(1, 1, "mk82|MER4L", "MER4L", 4, "mk82", 1),
            option(1, 1, "agm84|AGM84", "AGM84", 1, "agm84", 2, family="agm-84", rack="")]
    right = [option(1, 2, "mk82|MER6", "MER6", 6, "mk82", 3), option(1, 2, "mk82|MER4R", "MER4R", 4, "mk82", 1)]
    fam = lambda sid, opts: [{"family": "mk-82", "default": "mk82", "versions": ["mk82"], "stepper": True, "cap": 6,
                              "options": [o["id"] for o in opts if o["family"] == "mk-82"], "counts": []}]
    empty = {"id": "empty"}
    sheet = {"stations": [
        {"id": "W1S1", "side": "L", "pair": "W1S2", "bay": False, "kind": "pylon", "carriage": "External", "order": 1,
         "pos_m": [-3.4, -0.672, 0], "members": [{"system": 1, "station": 1}], "options": [empty] + left, "families": fam("W1S1", left)},
        {"id": "W1S2", "side": "R", "pair": "W1S1", "bay": False, "kind": "pylon", "carriage": "External", "order": 2,
         "pos_m": [3.4, -0.672, 0], "members": [{"system": 1, "station": 2}], "options": [empty] + right, "families": fam("W1S2", right)}],
        "parts": [], "geometry": {"airframe": []}}
    s = stores()
    s["agm84"] = {"name": "agm84", "type": "missile", "mass": 500.0, "round": "", "attachments": [], "layer": "base"}
    solver = C.Solver(None, None, ac, sheet, s, C.base_rack_records(s))
    return solver, sheet


class RackTests(unittest.TestCase):
    def test_rack_of_group(self):
        self.assertEqual(C.rack_of_group("MER6", 6), ("MER", "MER"))
        self.assertEqual(C.rack_of_group("TER_L", 2), ("TER", "TER"))
        self.assertEqual(C.rack_of_group("ZuniTER_L", 2), ("TER", "TER"))
        self.assertEqual(C.rack_of_group("BRU-33", 2), ("other", "BRU-33"))
        self.assertEqual(C.rack_of_group("LAU-118", 1), ("none", "LAU-118"))
        self.assertEqual(C.rack_of_group("SingleMK82", 1), ("none", ""))
        self.assertEqual(C.rack_of_group("", 1), ("none", ""))
        self.assertEqual(C.RACK_BY_COUNT, {1: "none", 2: "TER", 3: "TER", 4: "MER", 5: "MER", 6: "MER"})

    def test_units(self):
        s = stores()
        self.assertEqual(C.unit_of("usn_ter_mk82_3", s), ("mk82", 3, "TER", "TER"))     # a bomb rack counts its rounds
        self.assertEqual(C.unit_of("lau10", s)[:2], ("lau10", 1))                     # a rocket pod is the store
        o = {"variants": [{"store": "usn_ter_mk82_3"}], "group": "", "count": 1}
        self.assertEqual(C.classify_option(o, s, {"mk82": "mk-82"}),
                         {"family": "mk-82", "family_count": 3, "rack": "TER", "rack_label": "TER"})

    def test_ter_keeps_outboard_shoulder(self):
        atts = stores()["usn_ter_mk82_3"]["attachments"]
        self.assertEqual(sorted(C.ter_drop_order(atts, "L")[:2]), [0, 2])   # left wing: inboard (+x) shoulder empty
        self.assertEqual(sorted(C.ter_drop_order(atts, "R")[:2]), [0, 1])   # right wing: inboard (-x) shoulder empty
        self.assertEqual(sorted(C.ter_drop_order(atts, "C")[:2]), [1, 2])   # centerline: both shoulders


class CandidateTests(unittest.TestCase):
    def setUp(self):
        self.S, self.sheet = a6e_like()
        self.st = self.S.by_id["W1S1"]
        self.fam = self.st["families"][0]

    def test_rack_by_count(self):
        c1 = self.S.candidates(self.st, self.fam, 1)
        self.assertEqual(c1[0]["source"], "station_point")              # no stock single of the family: on the pylon
        self.assertEqual([a["group"] for a in c1 if a["source"] == "stock_group"][:1], ["AGM84"])
        c2 = self.S.candidates(self.st, self.fam, 2)
        self.assertEqual((c2[0]["mount"], c2[0]["container"], c2[0]["attachments"]), ("container", "usn_ter_mk82_3", [1, 3]))
        self.assertTrue(c2[0]["in_memory"])                             # TER x2: no base container -> in memory
        c3 = self.S.candidates(self.st, self.fam, 3)
        self.assertEqual((c3[0]["container"], c3[0]["attachments"], c3[0]["in_memory"]), ("usn_ter_mk82_3", [1, 2, 3], False))
        c4 = self.S.candidates(self.st, self.fam, 4)
        self.assertEqual((c4[0]["source"], c4[0]["group"], c4[0]["option"]), ("stock", "MER4L", "1.1:mk82|MER4L"))
        c5 = self.S.candidates(self.st, self.fam, 5)
        self.assertEqual((c5[0]["source"], c5[0]["source_group"], c5[0]["in_memory"]), ("derived", "MER6", True))
        self.assertEqual(len(c5[0]["positions"]), 5)
        self.assertEqual(c5[0]["parts_option"], "1.1:mk82|MER6")        # part rules: like the stock MER6 option
        c6 = self.S.candidates(self.st, self.fam, 6)
        self.assertEqual((c6[0]["source"], c6[0]["group"]), ("stock", "MER6"))

    def test_mirror(self):
        left = self.S.candidates(self.st, self.fam, 4)[0]
        m = self.S.mirror(self.st, left, self.S.by_id["W1S2"])
        self.assertEqual((m["group"], m["in_memory"]), ("MER4R", False))   # MER4L mirrored = the right's MER4R
        ter = self.S.candidates(self.st, self.fam, 2)[0]
        mt = self.S.mirror(self.st, ter, self.S.by_id["W1S2"])
        self.assertEqual(mt["attachments"], [1, 2])                     # the other shoulder


class RackConditionTests(unittest.TestCase):
    def test_rack_member_group_conditions(self):
        mer = {"id": "1.1:mk82|MER", "system": 1, "station": 1, "group": "MER", "rack": "MER"}
        sts = [{"id": "W1S1", "members": [{"system": 1, "station": 1}], "options": [{"id": "empty"}, mer]},
               {"id": "W1S2", "members": [{"system": 1, "station": 2}, {"system": 1, "station": 3}], "options": [
                   {"id": "empty"}, {"id": "1.2:aim", "system": 1, "station": 2, "group": "AIM", "rack": ""},
                   {"id": "1.3:mk83|BRU", "system": 1, "station": 3, "group": "BRU", "rack": "other"}]}]
        rules = [{"name": "MER_Rack", "mode": "shown_when", "default": "hidden", "shown_when": [{"station": "W1S1", "option": "", "group": "*", "rack": "", "member": ""}],
                  "hidden_when": []},
                 {"name": "Pylon_AG", "mode": "shown_when", "default": "hidden", "shown_when": [{"station": "W1S2", "option": "1.3:mk83|BRU", "group": "BRU", "rack": "", "member": ""}],
                  "hidden_when": []}]
        parts.add_rack_conditions(rules, sts)
        self.assertEqual(rules[0]["shown_when"][0]["rack"], "MER")       # the rack, keyed on its family
        added = rules[1]["shown_when"]
        self.assertNotIn("1.3:mk83|BRU", [c["option"] for c in added])  # replaced by the group condition
        self.assertIn({"station": "W1S2", "option": "", "group": "BRU", "rack": "", "member": ""}, added)
        self.assertIn({"station": "W1S2", "option": "", "group": "", "rack": "", "member": "1.3"}, added)
        # evaluation: stock picks as before; arrangements by rack / member / source group / parts_option
        ter = {"mount": "container", "count": 2, "rack": "TER", "group": "", "in_memory": True, "option": "", "parts_option": "",
               "system": 1, "station": 1}
        self.assertTrue(parts.part_visible(rules[0], {"W1S1": mer}))
        self.assertFalse(parts.part_visible(rules[0], {"W1S1": ter}))   # MER hidden with a TER (count <= 3)
        mer5 = dict(ter, mount="group", rack="MER", source_group="MER", parts_option="1.1:mk82|MER")
        self.assertTrue(parts.part_visible(rules[0], {"W1S1": mer5}))
        single = {"mount": "group", "count": 1, "rack": "", "group": "", "in_memory": False, "option": "", "parts_option": "",
                  "system": 1, "station": 3}
        self.assertTrue(parts.part_visible(rules[1], {"W1S2": single}))  # pylon of game station 1.3
        self.assertFalse(parts.part_visible(rules[1], {"W1S2": dict(single, station=2)}))


if __name__ == "__main__":
    unittest.main()
