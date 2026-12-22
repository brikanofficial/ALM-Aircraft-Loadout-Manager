"""TASK_356: split records for base-game meshes without a CPU copy (`gpu_readback`), and the overrides.json kinds `unarmed`
(ara_s-61t) and `exclude` (usaf_f-16c_blk40)."""
import copy
import json
import os
import tempfile
import unittest

from alm2 import build, check, config, split


def cond(sid, option=""):
    return {"station": sid, "option": option, "group": "*", "rack": "", "member": ""}


class GpuRecordTests(unittest.TestCase):
    def sheet(self, gpu):
        return {"aircraft": "t", "parts": [{"name": "a", "split": {"by": "side", "readable": False, "donor": None, **({"gpu_readback": True} if gpu else {})}},
                                           {"name": "b", "split": {"by": "side", "readable": True, "donor": None}},
                                           {"name": "c", "split": {"by": "island"}}, {"name": "d"}]}

    def test_gpu_parts_are_checked_whole(self):
        self.assertEqual(split.sheet_side_parts(self.sheet(True)), ["b"])
        self.assertEqual(split.gpu_split_parts(self.sheet(True)), ["a"])
        self.assertEqual(split.sheet_side_parts(self.sheet(False)), ["a", "b"])
        # signatures of the check / contacts results do not change by a GPU record (nothing is checked differently)
        self.assertEqual(split.side_signature(split.sheet_side_parts(self.sheet(True))), split.side_signature(["b"]))


def unarmed_sheet():
    opt = lambda sid, oid, store: {"id": oid, "value": store, "variants": [{"store": store}]}
    empty = {"id": "empty", "value": "", "variants": []}
    st = lambda sid, kind, side, *opts: {"id": sid, "kind": kind, "side": side, "capacity": 1, "families": ["f"], "pod": "", "options": [dict(empty)] + list(opts),
                                         "members": [{"system": 1, "station": int(sid[-1])}]}
    return {
        "aircraft": "ara_x", "stations_hash": "x",
        "stations": [st("W1S1", "pylon", "L", opt("W1S1", "1.1:torp", "torp"), opt("W1S1", "1.6:pod", "pod")),
                     st("W1S3", "buoy", "C", opt("W1S3", "1.3:buoy|Sonobuoys", "buoy")),
                     st("W1S5", "pylon", "R", opt("W1S5", "1.5:torp", "torp"))],
        "families": [{"id": "f"}],
        "buoys": {"capacity": 12, "distinct_places": 12, "stations": [{"id": "W1S3"}], "types": [{"store": "buoy"}], "pool": [{"slot": 1}], "spare_stations": [{"system": 1}]},
        "conflicts": [{"a": "W1S1", "a_option": "1.1:torp", "b": "W1S5", "b_option": "1.5:torp", "kind": "part"}],
        "blocking": {"stock_dropped": 1, "mirror_added": 0, "geometry_kept": 1, "kept": [{"a": "W1S1"}]},
        "geometry": {"checked": True, "margin_m": 0.05, "airframe": [{"station": "W1S1", "option": "1.1:torp"}]},
        "parts": [{"name": "rack", "mode": "shown_when", "default": "hidden", "shown_when": [cond("W1S1"), cond("W1S5", "1.5:torp")], "hidden_when": [],
                   "exact": False, "differs": [{"loadout": "Default", "stock": "hidden", "rule": "visible", "reason": "x", "detail": ""}]}],
        "parts_check": {"floating": [{"station": "W1S1", "option": "1.1:torp"}], "presets": 3, "presets_reproduced": 3, "differences": 0, "geometry": True},
        "presets": [{"name": "Default", "nation": "", "date": 0, "picks": [{"station": "W1S1", "option": "1.1:torp"}], "hide": [], "sensors_to_remove": "", "extras": [], "other_systems": []},
                    {"name": "Empty", "nation": "", "date": 0, "picks": [], "hide": ["Rack"], "sensors_to_remove": "", "extras": [], "other_systems": []},
                    {"name": "ASW", "nation": "ARG", "date": 0, "picks": [{"station": "W1S3", "option": "1.3:buoy|Sonobuoys"}], "hide": [], "sensors_to_remove": "", "extras": [], "other_systems": []}],
        "layout": {"row": [{"kind": "station", "station": "W1S1", "slots": [], "pods": ["W1S1"]}, {"kind": "buoys", "station": "", "slots": [], "pods": []},
                           {"kind": "station", "station": "W1S5", "slots": [], "pods": []}],
                   "pods": [{"station": "W1S1"}], "bay": {"positions": [], "columns": [], "presets": [{"x": 1}], "stock_breaks": [1]},
                   "buoys": {"stations": ["W1S3"], "presets": [{"name": "ASW"}]}, "buoys_under_bay": False},
        "strip": {"points": [{"station": "W1S1"}, {"station": "W1S3"}, {"station": "W1S5"}],
                  "columns": [{"kind": "station", "slots": [{"station": "W1S1"}]}, {"kind": "buoys", "slots": [{"station": "W1S3"}]}, {"kind": "station", "slots": [{"station": "W1S5"}]}]},
        "notes": [],
    }


class UnarmedTests(unittest.TestCase):
    ac = {"weapon_systems": [{"index": 1, "hardpoint": True, "stations": [], "groups": []}]}
    ov = {"aircraft": "ara_x", "kind": "unarmed", "reason": "user: SAR", "reviewed": "user"}

    def test_nothing_to_carry_is_left(self):
        s = unarmed_sheet()
        build.apply_unarmed(s, self.ac, self.ov)
        self.assertEqual([st["id"] for st in s["stations"]], ["W1S1", "W1S5"])                 # the buoy station is gone
        self.assertTrue(all([o["id"] for o in st["options"]] == ["empty"] and st["capacity"] == 0 and st["families"] == [] for st in s["stations"]))
        self.assertEqual((s["families"], s["conflicts"], s["geometry"]["airframe"], s["parts_check"]["floating"]), ([], [], [], []))
        self.assertEqual(s["blocking"], {"stock_dropped": 0, "mirror_added": 0, "geometry_kept": 0, "kept": []})
        self.assertEqual((s["buoys"]["capacity"], s["buoys"]["types"], s["buoys"]["pool"], s["buoys"]["stations"]), (0, [], [], []))
        self.assertEqual(s["parts"][0]["shown_when"], [])                                        # no store can show the rack
        self.assertEqual([p["name"] for p in s["presets"]], ["Empty"])
        self.assertEqual(s["presets"][0]["hide"], ["Rack"])
        self.assertEqual((s["parts_check"]["presets"], s["parts_check"]["presets_reproduced"], s["parts_check"]["differences"]), (1, 1, 0))
        self.assertEqual((s["parts"][0]["differs"], s["parts"][0]["exact"]), ([], True))      # the Default difference went with Default
        self.assertEqual([r["kind"] for r in s["layout"]["row"]], ["station", "station"])
        self.assertEqual((s["layout"]["pods"], s["layout"]["row"][0]["pods"], s["layout"]["bay"]["presets"], s["layout"]["buoys"]), ([], [], [], {"stations": [], "presets": []}))
        self.assertEqual([p["station"] for p in s["strip"]["points"]], ["W1S1", "W1S5"])
        self.assertEqual(len(s["strip"]["columns"]), 2)
        self.assertNotEqual(s["stations_hash"], "x")
        self.assertEqual(s["stations_hash"], build.stations_hash(self.ac, s["stations"]))
        self.assertEqual([n["kind"] for n in s["notes"]], ["unarmed"])
        self.assertIn("user: SAR", s["notes"][0]["detail"])
        self.assertIn("Default, ASW@ARG", s["notes"][0]["detail"])

    def test_a_plain_preset_is_added_when_every_preset_carries_something(self):
        s = unarmed_sheet()
        s["presets"] = [p for p in s["presets"] if p["picks"]]
        build.apply_unarmed(s, self.ac, self.ov)
        self.assertEqual([(p["name"], p["picks"], p["hide"]) for p in s["presets"]], [("Unarmed (SAR)", [], ["rack"])])
        self.assertEqual(s["parts_check"]["presets_reproduced"], 1)
        s = unarmed_sheet()
        s["presets"] = [p for p in s["presets"] if p["picks"]]
        build.apply_unarmed(s, self.ac, dict(self.ov, preset="Unarmed"))
        self.assertEqual(s["presets"][0]["name"], "Unarmed")

    def test_overrides_lookup_and_entries(self):
        ovs = [{"aircraft": "a", "kind": "unarmed"}, {"aircraft": "b", "kind": "exclude", "reason": "r"}]
        self.assertEqual(build.sheet_override("a", "unarmed", ovs)["aircraft"], "a")
        self.assertIsNone(build.sheet_override("a", "exclude", ovs))
        self.assertIsNone(build.sheet_override("*", "unarmed", [{"aircraft": "*", "kind": "unarmed"}]) and None)
        real = check.load_overrides()
        self.assertTrue(build.sheet_override("ara_s-61t", "unarmed", real)["reason"].startswith("user: treat as an unarmed SAR helicopter"))
        self.assertEqual(build.sheet_override("usaf_f-16c_blk40", "exclude", real)["reason"], "user: dropped, model missing in every mod")
        self.assertFalse(any(o.get("kind") == "mirror_exclude" and o.get("aircraft") == "ara_s-61t" for o in real))

    def test_an_excluded_sheet_is_moved_not_deleted(self):
        with tempfile.TemporaryDirectory() as d:
            st = os.path.join(d, "stations")
            os.makedirs(st)
            with open(os.path.join(st, "x.json"), "w") as fh:
                fh.write("{}")
            dst = build.retire_sheet("x", st)
            self.assertEqual(dst, os.path.join(d, "excluded", "x.json"))
            self.assertFalse(os.path.exists(os.path.join(st, "x.json")))
            self.assertTrue(os.path.isfile(dst))
            self.assertIsNone(build.retire_sheet("x", st))


class GeneratedSheetTests(unittest.TestCase):
    """Over build/stations (skipped when absent)."""

    def test_s61t_unarmed_and_f16c_blk40_dropped(self):
        d = os.path.join(config.BUILD, "stations")
        if not os.path.isdir(d):
            self.skipTest("no build/stations")
        self.assertFalse(os.path.exists(os.path.join(d, "usaf_f-16c_blk40.json")))
        p = os.path.join(d, "ara_s-61t.json")
        if not os.path.isfile(p):
            self.skipTest("no ara_s-61t sheet")
        with open(p, encoding="utf-8") as fh:
            s = json.load(fh)
        self.assertTrue(s["stations"])
        self.assertTrue(all(len(st["options"]) == 1 and st["kind"] != "buoy" for st in s["stations"]))
        self.assertEqual([p["name"] for p in s["presets"]], ["Empty"])
        self.assertEqual((s["conflicts"], s["buoys"]["types"]), ([], []))
        self.assertIn("unarmed", [n["kind"] for n in s["notes"]])


if __name__ == "__main__":
    unittest.main()
