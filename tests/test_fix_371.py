"""TASK_371 (ALM 3.7.1): S-2 masses, F-14 fuselage AIM-7, B-52D I-beam halves, Chinese 6-bomb rack, same-rack store check, origin,
~year aliases, symmetric stock exemptions.  Sheet checks run against $ALM2_BUILD (skipped without built sheets)."""
import csv
import json
import os
import unittest

from alm2 import build, config

ST = os.path.join(config.BUILD, "stations")
HAVE = os.path.isfile(os.path.join(ST, "usn_f-14a.json")) and os.path.isfile(os.path.join(ST, "plaaf_j-16.json"))


class Unit371Tests(unittest.TestCase):
    def test_origin_rules(self):
        self.assertEqual(build.origin_for("plaaf_j-11b"), "China")
        self.assertEqual(build.origin_for("plaaf_j-11"), "Soviet")
        self.assertEqual(build.origin_for("wp_su-27"), "Soviet")
        self.assertEqual(build.origin_for("ara_dagger"), "France")
        self.assertEqual(build.origin_for("usn_f-14a"), "US")
        self.assertEqual(build.origin_for("am_tornado_ids"), "UK/Germany/Italy")
        self.assertEqual(build.origin_for("rn_sea_king_has5"), "UK")
        self.assertEqual(build.origin_for("pla_h-6k_late"), "China")
        self.assertEqual(build.origin_for("pla_h-6a"), "Soviet")

    def test_mass_override_only_for_the_recorded_file(self):
        ovr = build.load_mass_overrides()["mm_s-2f_tracker"]
        sheet = {"mass": {"empty_kg": 18234.0, "max_fuel_kg": 5700.0, "empty_key": "[Performance] EmptyMass", "fuel_key": "[Performance] MaxFuel"},
                 "notes": []}
        build.apply_mass_override(sheet, {"layer": "workshop:3505420313"}, ovr)
        self.assertEqual((sheet["mass"]["empty_kg"], sheet["mass"]["max_fuel_kg"], sheet["mass"]["game_empty_kg"]), (8308.0, 1415.0, 18234.0))
        other = {"mass": {"empty_kg": 18234.0, "max_fuel_kg": 5700.0, "empty_key": "", "fuel_key": ""}, "notes": []}
        build.apply_mass_override(other, {"layer": "base"}, ovr)              # another file of that aircraft: untouched
        self.assertEqual(other["mass"]["empty_kg"], 18234.0)
        fixed = {"mass": {"empty_kg": 8300.0, "max_fuel_kg": 1400.0, "empty_key": "", "fuel_key": ""}, "notes": []}
        build.apply_mass_override(fixed, {"layer": "workshop:3505420313"}, ovr)   # the mod fixed its file: the override ends
        self.assertEqual(fixed["mass"]["empty_kg"], 8300.0)
        self.assertEqual(fixed["notes"][0]["kind"], "mass_override_skipped")

    def test_shared_station_clears_both_ways(self):
        st = lambda sid, opts, fams: {"id": sid, "options": [{"id": "empty"}] + [{"id": o} for o in opts], "families": fams}
        sheet = {"stations": [st("A", ["a1"], [{"family": "mk-82", "counts": [{"count": 2, "offered": True, "source": "derived", "clears": []}]}]),
                              st("B", ["b1"], [{"family": "aim-7", "counts": [{"count": 1, "offered": True, "source": "stock", "option": "b1", "clears": []}]}])],
                 "conflicts": [], "presets": []}
        self.assertEqual(build.apply_shared_stations(sheet, [["A", "B"]]), 1)
        self.assertEqual([(c["a"], c["b"], c["kind"], c["enforce"]) for c in sheet["conflicts"]], [("A", "B", "shared_station", True)])
        self.assertIn({"station": "B", "option": "b1", "family": "", "count": 0}, sheet["stations"][0]["families"][0]["counts"][0]["clears"])
        self.assertIn({"station": "A", "option": "", "family": "mk-82", "count": 2}, sheet["stations"][1]["families"][0]["counts"][0]["clears"])


@unittest.skipUnless(HAVE, "built sheets not available")
class Sheets371Tests(unittest.TestCase):
    _c = {}

    def load(self, name):
        if name not in self._c:
            with open(os.path.join(ST, name + ".json"), encoding="utf-8") as fh:
                self._c[name] = json.load(fh)
        return self._c[name]

    def fam(self, name, sid, fid):
        st = next(x for x in self.load(name)["stations"] if x["id"] == sid)
        return next((f for f in st["families"] if f["family"] == fid), None)

    def offered(self, name, sid, fid):
        f = self.fam(name, sid, fid)
        return {e["count"]: e for e in (f["counts"] if f else []) if e["offered"]}

    def test_s2_weights(self):
        e, f = self.load("usn_s-2e"), self.load("mm_s-2f_tracker")
        self.assertEqual((e["max_takeoff_weight_kg"], e["mass"]["empty_kg"]), (13222.0, 8505.0))
        self.assertEqual((f["max_takeoff_weight_kg"], f["mass"]["empty_kg"], f["mass"]["max_fuel_kg"]), (11860.0, 8308.0, 1415.0))
        self.assertEqual(f["mass"]["game_empty_kg"], 18234.0)

    def test_f14_fuselage_takes_four_sparrows(self):
        for ac in ("usn_f-14a", "usn_f-14b", "iriaf_f-14a"):
            sp = [st["id"] for st in self.load(ac)["stations"] if any(f["family"].split("~")[0] == "aim-7" for f in st["families"])]
            self.assertEqual(sorted(sp), ["W1S3", "W1S4", "W1S5", "W1S6", "W1S7", "W1S8"], ac)   # glove 1B / 8B + the four wells
            self.assertTrue(self.offered(ac, "W2S1", "aim-54"))
            # station 4: a bomb on the rear pallet clears the Sparrow in its well
            mk = [f for f in next(s for s in self.load(ac)["stations"] if s["id"] == "W2S3")["families"] if f["family"].startswith("mk-8")]
            for f in mk:
                for e in f["counts"]:
                    if e["offered"]:
                        self.assertTrue(any(c["station"] == "W1S7" for c in e["clears"]), (ac, f["family"], e["count"]))

    def test_b52d_ibeam_halves(self):
        self.assertEqual(self.offered("usaf_b-52d", "W2S1", "m-117")[6]["container"], "alm_rk_b52_ibeam_f")
        self.assertEqual(self.offered("usaf_b-52d", "W2S2", "m-117")[6]["container"], "alm_rk_b52_ibeam_a")
        self.assertEqual(len(self.offered("usaf_b-52d", "W2S1", "m-117")[6]["attachments"]), 6)

    def test_chinese_rack_holds_six_type3(self):
        self.assertEqual(self.offered("plaaf_j-16", "W1S7", "type-3-250")[6]["container"], "alm_rk_cn_mer6")
        self.assertNotIn(4, self.offered("plaaf_j-16", "W1S7", "gb-250"))       # 2.71 m GB-250: no four on any rack there

    def test_same_rack_check_limits_mbd3(self):
        off = self.offered("wp_su-27", "W1S1", "fab-250~1990")
        self.assertEqual(off[3]["container"], "alm_rk_mbd3_u6_68")
        self.assertFalse(any(n in off for n in (4, 5, 6)))                      # FAB-250 M-62: three per rack, no US MER stand-in

    def test_origin_and_aliases(self):
        self.assertEqual(self.load("plaaf_j-11b").get("origin"), "China")
        self.assertIsNone(self.fam("usmc_av-8b+", "W1S5", "mk-82~1993"))       # repeated the TER positions' stock counts
        self.assertIsNone(self.fam("usmc_av-8b+", "W1S5", "mk-83~1993"))

    def test_symmetric_stock_exemption(self):
        ids = {x["id"] for x in self.load("usn_fa-18d")["stations"]} if hasattr(self, "load") else None
        for sid, fus in (("W1S15", "W1S7"), ("W1S16", "W1S8")):
            if ids is not None and sid not in ids:
                continue                                # 2026-12-19: the mod update removed the F/A-18D's W1S15 / W1S16
            e = self.offered("usn_fa-18d", sid, "mk-82")[2]
            self.assertFalse(any(c["station"] == fus for c in e["clears"]), sid)


if __name__ == "__main__":
    unittest.main()
