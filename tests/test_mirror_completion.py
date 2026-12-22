"""TASK_350: mirror completion of unused game stations, the per-side split of wing-spanning parts, and the carrier choice that
prefers a part over another rack's own model.  Synthetic, no game data needed."""
import unittest

from alm2 import ini, layout, mirror, parts, split
from tests.test_parts import FAR, aircraft, facts, opt, rule

U = 67.2


def ws(stations, groups=()):
    """stations: [(index, x, y, z, rotation, parent)] metres / degrees -> one hardpoint weapon system."""
    return {"index": 1, "hardpoint": True, "open_animation": "", "hide_weapons_key": "", "carriage": "",
            "stations": [{"index": i, "defined": True, "position": [x / U, y / U, z / U], "rotation": list(r), "parent": p,
                          "comment": "", "carriage": "External", "carriage_key": ""} for i, x, y, z, r, p in stations],
            "groups": [{"name": n, "positions": [list(q) for q in pos], "rotations": [list(q) for q in rot], "offset": None,
                        "raw_positions": "", "raw_rotations": "", "raw_offset": ""} for n, pos, rot in groups]}


def use(store, nations=(), dates=(1990,)):
    return {"loadouts": ["AirToAir"], "dates": list(dates), "nations": set(nations), "all_nations": not nations,
            "table": [(0, store)]}


STORES = {"aim9": {"type": "missile", "round": "", "attachments": []},
          "pod": {"type": "container", "round": "", "attachments": []},
          "rack3": {"type": "container", "round": "bomb",
                    "attachments": [{"position": [0, -0.005, 0], "rotation": [0, 0, 0]}, {"position": [0.1, -0.005, 0], "rotation": [0, 0, 0]}]},
          "bomb": {"type": "bomb", "round": "", "attachments": []}}


class CompletionTests(unittest.TestCase):
    def ac(self, extra=(), groups=None, unparsed=()):
        # F/A-18D: composite rack 9 / 11 (left, unused) and 10 / 12 (right, used with AIM-9_r)
        sts = [(9, -3.695, -0.737, -2.337, (0, 0, -90), ""), (10, 3.695, -0.737, -2.337, (0, 0, 90), ""),
               (11, -2.945, -0.716, -2.337, (0, 0, 90), ""), (12, 2.945, -0.716, -2.337, (0, 0, -90), "")] + list(extra)
        g = groups if groups is not None else [("AIM-9_l", [(0, 0, 0.007)], []), ("AIM-9_r", [(0, 0, 0.007)], [])]
        return {"name": "t", "weapon_systems": [ws(sts, g)], "submodels": [], "unparsed_stations": [{"system": 1, "station": j, "text": ""} for j in unparsed]}

    def test_the_left_composite_rack_takes_the_right_ones_options(self):
        uses = {(1, 10): {("aim9", "AIM-9_r"): use("aim9", nations=("USA",))}, (1, 12): {("aim9", "AIM-9_r"): use("aim9")}}
        rep = mirror.complete(self.ac(), uses, STORES)
        self.assertEqual([(a["target"], a["source"], a["options"]) for a in rep["added"]],
                         [("1.9", "1.10", ["1.9:aim9|AIM-9_l"]), ("1.11", "1.12", ["1.11:aim9|AIM-9_l"])])
        u = uses[(1, 9)][("aim9", "AIM-9_l")]
        self.assertEqual((u["loadouts"], u["nations"], u["dates"], u["mirrored_from"], u["mirror_option"]),
                         ([], {"USA"}, [1990], "1.10", "1.10:aim9|AIM-9_r"))

    def test_what_is_not_copied(self):
        # a pod, an unreadable position, rotations that do not mirror, an alternative station at a used station's spot,
        # a container whose rounds sit asymmetrically, a group that is not mirror-symmetric and has no twin
        extra = [(20, -1.0, -0.5, 0.0, (0, 0, 0), ""), (21, 1.0, -0.5, 0.0, (0, 0, 0), ""),
                 (22, -1.5, -0.5, 0.0, (0, 0, 0), ""), (23, 1.5, -0.5, 0.0, (0, 0, 0), ""),
                 (24, -2.0, -0.5, 0.0, (0, 10, 0), ""), (25, 2.0, -0.5, 0.0, (0, 0, 0), ""),
                 (26, -4.5, -0.5, 0.0, (0, 0, 0), ""), (27, 4.5, -0.5, 0.0, (0, 0, 0), ""), (28, 4.5, -0.5, 0.0, (0, 0, 0), ""),
                 (29, -5.0, -0.5, 0.0, (0, 0, 0), ""), (30, 5.0, -0.5, 0.0, (0, 0, 0), ""),
                 (31, -5.5, -0.5, 0.0, (0, 0, 0), ""), (32, 5.5, -0.5, 0.0, (0, 0, 0), "")]
        groups = [("AIM-9_l", [(0, 0, 0.007)], []), ("AIM-9_r", [(0, 0, 0.007)], []), ("SIDE", [(0.004, 0, 0)], [])]
        uses = {(1, 21): {("pod", ""): use("pod")}, (1, 23): {("aim9", ""): use("aim9")}, (1, 25): {("aim9", ""): use("aim9")},
                (1, 27): {("aim9", ""): use("aim9")}, (1, 28): {("aim9", ""): use("aim9")}, (1, 26): {("bomb", ""): use("bomb")},
                (1, 30): {("rack3", ""): use("rack3")}, (1, 32): {("aim9", "SIDE"): use("aim9")}}
        rep = mirror.complete(self.ac(extra, groups, unparsed=[22]), uses, STORES)
        self.assertEqual(rep["added"], [])
        why = {s["target"]: s["reason"] for s in rep["skipped"]}
        self.assertIn("pod store", why["1.20"])
        self.assertIn("not readable", why["1.22"])
        self.assertIn("rotations do not mirror", why["1.24"])
        self.assertIn("container rack3", why["1.29"])
        self.assertIn("not mirror-symmetric", why["1.31"])
        self.assertNotIn("1.26", [a["target"] for a in rep["added"]])        # 26 is used itself; 27 / 28 have no unused mirror
        self.assertEqual(set(uses), {(1, 21), (1, 23), (1, 25), (1, 27), (1, 28), (1, 26), (1, 30), (1, 32)})

    def test_an_alternative_station_at_a_used_spot_is_not_a_missing_mirror(self):
        # Taifun: 2.7 sits exactly on used 2.1; its mirror image 2.2 is used - 2.7 must stay empty
        extra = [(1, -3.696, -0.672, 0.087, (1, 0, 0), ""), (2, 3.696, -0.672, 0.087, (1, 0, 0), ""), (7, -3.696, -0.672, 0.087, (1, 0, 0), "")]
        uses = {(1, 1): {("aim9", ""): use("aim9")}, (1, 2): {("aim9", ""): use("aim9")}}
        rep = mirror.complete(self.ac(extra), uses, STORES)
        self.assertEqual(rep["added"], [])
        self.assertIn("same spot as used 1.1", rep["skipped"][0]["reason"])

    def test_side_names_and_the_game_s_vector_parse(self):
        self.assertEqual(mirror.side_variants("AIM-9_r"), ["AIM-9_l"])
        self.assertEqual(mirror.side_variants("BRU_55_Right_Inner"), ["BRU_55_Left_Inner"])
        self.assertEqual(mirror.side_variants("HARM_Inner"), [])
        self.assertEqual(mirror.mirror_name("pyl_aa_2_r", ["pyl_aa_1", "pyl_aa_2_l", "pyl_aa_2_r"]), "pyl_aa_2_l")
        self.assertEqual(mirror.mirror_name("pyl_aa_1", ["pyl_aa_1"]), "pyl_aa_1")         # one mesh for both wings
        self.assertTrue(ini.game_vec3_ok("-0.059926,-0.010603,-0.018061     \t"))
        self.assertFalse(ini.game_vec3_ok("-0.04898,-0.010416,-0.010386      \t/Left Wing Station Mid"))
        self.assertFalse(ini.game_vec3_ok("1,2"))


class MirrorStockTests(unittest.TestCase):
    def test_the_mirror_image_of_a_stock_combination_is_not_blocked(self):
        def station(sid, x, oid, pair, mirror_option=""):
            o = {"id": oid, "system": 1, "station": int(sid[3:]), "value": "aim9|AIM-9_" + ("l" if x < 0 else "r"), "count": 1,
                 "family": "aim-9", "family_count": 1, "variants": []}
            if mirror_option:
                o.update(mirrored_from="1.%d" % (int(sid[3:]) + 1), mirror_option=mirror_option)
            return {"id": sid, "pos_m": [x, -0.7, -2.3], "side": "L" if x < 0 else "R", "pair": pair, "members": [{"system": 1, "station": int(sid[3:])}],
                    "families": [], "options": [{"id": "empty"}, o]}
        sts = [station("W1S9", -3.695, "1.9:aim9|AIM-9_l", "W1S10", "1.10:aim9|AIM-9_r"),
               station("W1S11", -2.945, "1.11:aim9|AIM-9_l", "W1S12", "1.12:aim9|AIM-9_r"),
               station("W1S12", 2.945, "1.12:aim9|AIM-9_r", "W1S11"), station("W1S10", 3.695, "1.10:aim9|AIM-9_r", "W1S9")]
        sheet = {"stations": sts, "presets": [{"picks": [{"station": "W1S10", "option": "1.10:aim9|AIM-9_r"},
                                                         {"station": "W1S12", "option": "1.12:aim9|AIM-9_r"}]}],
                 "conflicts": [{"a": "W1S9", "a_option": "1.9:aim9|AIM-9_l", "b": "W1S11", "b_option": "1.11:aim9|AIM-9_l", "kind": "overlap",
                                "enforce": True, "override": ""}]}
        self.assertEqual(mirror.stock_mirror_pairs(sheet), {frozenset({("W1S9", "1.9:aim9|AIM-9_l"), ("W1S11", "1.11:aim9|AIM-9_l")})})
        stats = layout.fix_blocking(sheet)
        self.assertFalse(sheet["conflicts"][0]["enforce"])
        self.assertEqual(sheet["conflicts"][0]["override"], "the mirror image of a stock loadout carries both")
        self.assertEqual(stats["stock_dropped"], 1)


class CarrierTests(unittest.TestCase):
    def test_a_store_hangs_on_a_part_before_another_rack_s_own_model(self):
        # F/A-18D: the AIM-9 on composite station 1.12 is 1 mm from BRU_55_Right and 3 mm from the composite rack pyl_aa_2_r; the
        # left composite stations come from mirror completion and take the right side's stock evidence
        a10, a12 = opt("W1S10", 1, 10, "aim9|AIM-9_r", "AIM-9_r"), opt("W1S12", 1, 12, "aim9|AIM-9_r", "AIM-9_r")
        a9, a11 = opt("W1S9", 1, 9, "aim9|AIM-9_l", "AIM-9_l"), opt("W1S11", 1, 11, "aim9|AIM-9_l", "AIM-9_l")
        a9.update(mirror_option=a10["id"], mirrored_from="1.10")
        a11.update(mirror_option=a12["id"], mirrored_from="1.12")
        bl, br = opt("W1S3", 1, 13, "mk83|BRU-55", "BRU-55"), opt("W1S4", 1, 14, "mk83|BRU-55", "BRU-55")
        for o in (a10, a12, a9, a11, bl, br):
            o["variants"] = [{"store": o["value"].split("|")[0]}]
        names = ["pyl_aa_2_l", "pyl_aa_2_r", "BRU_55_Left", "BRU_55_Right"]
        ac, sts, pre = aircraft([("W1S9", [a9]), ("W1S11", [a11]), ("W1S3", [bl]), ("W1S4", [br]), ("W1S12", [a12]), ("W1S10", [a10])], [
            ("AirToAir", {"W1S10": a10["id"], "W1S12": a12["id"]}, names, []),
            ("Strike", {"W1S3": bl["id"], "W1S4": br["id"]}, ["pyl_aa_2_l", "pyl_aa_2_r"], []),
            ("Empty", {}, names, [])], names)
        f = facts({("W1S10", a10["id"]): (FAR, {"pyl_aa_2_r": 0.002, "BRU_55_Right": 0.003}),
                   ("W1S12", a12["id"]): (FAR, {"pyl_aa_2_r": 0.003, "BRU_55_Right": 0.001}),
                   ("W1S9", a9["id"]): (FAR, {"pyl_aa_2_l": 0.002, "BRU_55_Left": 0.003}),
                   ("W1S11", a11["id"]): (FAR, {"pyl_aa_2_l": 0.003, "BRU_55_Left": 0.001}),
                   ("W1S3", bl["id"]): (0.2, {"BRU_55_Left": 0.0}), ("W1S4", br["id"]): (0.2, {"BRU_55_Right": 0.0})},
                  names, near={"BRU_55_Left": ["W1S3"], "BRU_55_Right": ["W1S4"]})
        rules, rep = parts.derive(ac, sts, pre, f)
        shown = lambda n: sorted(c["station"] for c in rule(rules, n)["shown_when"])
        self.assertEqual(shown("pyl_aa_2_r"), ["W1S10", "W1S12"])
        self.assertEqual(shown("pyl_aa_2_l"), ["W1S11", "W1S9"])
        self.assertEqual(shown("BRU_55_Right"), ["W1S4"])
        self.assertEqual(shown("BRU_55_Left"), ["W1S3"])
        self.assertEqual(rep["floating"], [])


class SideSplitTests(unittest.TestCase):
    def test_islands_group_per_side_and_halves_follow_their_own_side(self):
        import numpy as np
        cube = np.array([[0, 1, 2], [0, 2, 3]])
        v, f = [], []
        for cx in (-3.0, -2.8, 2.8, 3.0):
            b = len(v)
            v += [[cx, 0, 0], [cx + 0.1, 0, 0], [cx + 0.1, 0.1, 0], [cx, 0.1, 0]]
            f += (cube + b).tolist()
        grp, pieces, err = split.side_groups(v, f, 1e-6, 0.02)
        self.assertEqual((pieces, err), ({"L": 2, "R": 2}, ""))
        self.assertEqual((sorted(grp["L"].tolist()), sorted(grp["R"].tolist())), ([0, 1, 2, 3], [4, 5, 6, 7]))
        self.assertIsNone(split.side_groups(v + [[-0.05, 0, 0], [0.05, 0, 0], [0, 0.1, 0]], f + [[16, 17, 18]], 1e-6, 0.02)[0])
        stations = [{"id": "W1S26", "side": "L"}, {"id": "W1S29", "side": "R"}, {"id": "W1S17", "side": "C"}]
        r = {"name": "Ter2", "shown_when": [{"station": "W1S26", "option": "", "group": "*", "rack": "", "member": ""},
                                           {"station": "W1S29", "option": "", "group": "*", "rack": "", "member": ""}]}
        self.assertEqual(split.side_stations(r, stations), {"L": ["W1S26"], "R": ["W1S29"]})
        self.assertTrue(split.side_present(r, stations, "L", {"W1S26": {"id": "x"}}))
        self.assertFalse(split.side_present(r, stations, "R", {"W1S26": {"id": "x"}}))
        self.assertEqual(split.signature_part("usn_fa-18d"), [])                     # other aircraft keep their cached results
        # TASK_353: no hand list any more - the side split is decided per part (tests/test_side_split_auto.py)
        self.assertFalse(hasattr(split, "SIDE_SPLITS"))


class GeneratedSheetTests(unittest.TestCase):
    """Over the generated sheets (build/stations; skipped when absent): every family a station lists can be loaded (some count is
    offered - the plugin refuses "xN not offered here" otherwise), and every option mirror completion added offers exactly the
    versions and counts of its source station's family."""

    def test_every_listed_version_is_offered_at_some_count(self):
        import json
        import os
        from alm2 import config
        d = os.path.join(config.BUILD, "stations")
        if not os.path.isdir(d):
            self.skipTest("no build/stations")
        bad = []
        for f in sorted(os.listdir(d)):
            with open(os.path.join(d, f), encoding="utf-8") as fh:
                s = json.load(fh)
            where = {o["id"]: st for st in s["stations"] for o in st["options"][1:]}
            for st in s["stations"]:
                if st["kind"] == "buoy":
                    continue
                fams = {x["family"]: (sorted(x["versions"]), sorted(e["count"] for e in x["counts"] if e.get("offered")))
                        for x in st.get("families", [])}
                for fam, (versions, counts) in fams.items():
                    if versions and not counts:
                        bad.append("%s %s %s: nothing offered" % (f, st["id"], fam))
                for o in st["options"][1:]:
                    if not o.get("mirrored_from"):
                        continue
                    src = where.get(o.get("mirror_option", ""))
                    if src is None:
                        bad.append("%s %s: source %s missing" % (f, o["id"], o.get("mirror_option")))
                        continue
                    theirs = {x["family"]: (sorted(x["versions"]), sorted(e["count"] for e in x["counts"] if e.get("offered")))
                              for x in src.get("families", [])}
                    if fams.get(o.get("family")) != theirs.get(o.get("family")):
                        bad.append("%s %s: %s vs source %s" % (f, o["id"], fams.get(o.get("family")), theirs.get(o.get("family"))))
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
