import json
import shutil
import unittest

from tests import fixture


class FixtureCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = fixture.make()
        cls.restore = staticmethod(fixture.configure(cls.tmp))
        from alm2 import layers, scan
        cls.lay = layers.open_layers()
        cls.aircraft, cls.stores, cls.table = scan.run(cls.lay, verbose=False)

    @classmethod
    def tearDownClass(cls):
        cls.restore()
        shutil.rmtree(cls.tmp, ignore_errors=True)


class LayerTests(FixtureCase):
    def test_enabled_layers_in_priority_order(self):
        self.assertEqual([l.ident() for l in self.lay.layers], ["local:ModA", "workshop:111", "base"])
        self.assertIn(("Aircraft Loadout Manager", "excluded (ALM 1)"), self.lay.skipped)
        self.assertIn(("Gone", "folder not found"), self.lay.skipped)

    def test_highest_layer_wins_whole_file(self):
        a = self.lay.open("ammunition/t_shared.ini")
        self.assertEqual(a.get("General", "Mass"), "2")
        self.assertEqual(a.get("General", "FOCDate", "none"), "none")   # the base file is not merged in
        self.assertEqual(a.layer.ident(), "local:ModA")

    def test_extend_overrides_prepend_fills(self):
        a = self.lay.open("ammunition/t_bomb.ini")
        self.assertEqual(a.get("General", "Mass"), "250")       # #!extend wins over the file
        self.assertEqual(a.get("General", "FOCDate"), "1955")   # #!prepend only supplies the missing key
        self.assertEqual(a.layer.ident(), "base")
        self.assertEqual(sorted(m[0] for m in a.modified_by), ["extend", "prepend"])

    def test_copy_inherits(self):
        a = self.lay.open("ammunition/t_copy.ini")
        self.assertEqual((a.get("General", "Mass"), a.get("General", "Fuel")), ("50", "900"))

    def test_missing_file(self):
        self.assertIsNone(self.lay.open("ammunition/nope.ini"))


class ScanTests(FixtureCase):
    def plane(self):
        return next(a for a in self.aircraft if a["name"] == "t_plane")

    def test_aircraft_list_skips_companion_files(self):
        self.assertEqual(sorted(a["name"] for a in self.aircraft), ["t_modplane", "t_plane"])
        self.assertEqual(next(a for a in self.aircraft if a["name"] == "t_modplane")["layer"], "workshop:111")

    def test_weapon_systems(self):
        ws = self.plane()["weapon_systems"]
        self.assertEqual([w["hardpoint"] for w in ws], [True, True, False])
        st = ws[0]["stations"]
        self.assertEqual(len(st), 6)
        self.assertEqual(st[0]["comment"], "Left outer")
        self.assertEqual(st[0]["rotation"], [0.0, 0.0, -90.0] if isinstance(st[0]["rotation"], list) else (0.0, 0.0, -90.0))
        g = ws[0]["groups"][0]
        self.assertEqual((g["name"], len(g["positions"]), g["offset"][1]), ("Twin", 2, -0.001))
        self.assertEqual(ws[1]["stations"][0]["carriage"], "Internal")

    def test_loadouts_and_datebased(self):
        p = self.plane()
        self.assertEqual([l["name"] for l in p["loadouts"]], ["Default", "Strike", "AirToAir", "Recon", "Empty"])
        strike = p["loadouts"][1]
        self.assertEqual(strike["date"], 1972)
        s1 = strike["systems"][0]["stations"]
        self.assertEqual(s1[0]["alternatives"], [[0, "t_aim_a"], [1977, "t_aim_b"], [1990, None]])
        self.assertEqual((s1[2]["raw"], s1[2]["group"]), ("t_bomb|Twin", "Twin"))      # first Station3 key wins
        self.assertEqual(p["optional_parts"], ["Pylons", "Tank_Pylon"])

    def test_store_records(self):
        self.assertEqual(self.stores["t_pod"]["mass"], 0.0)           # container Mass read as int: 120.9 fails
        self.assertEqual(self.stores["t_pod"]["round"], "t_rocket")
        self.assertEqual(len(self.stores["t_pod"]["attachments"]), 7)
        self.assertIsNone(self.stores["t_missing"])
        self.assertEqual(self.stores["t_bomb"]["mass"], 250.0)


class BuildTests(FixtureCase):
    def sheet(self):
        from alm2 import build
        from alm2.dates import Dates
        from alm2.icons import Icons
        ac = next(a for a in self.aircraft if a["name"] == "t_plane")
        return build.build_sheet(ac, self.stores, Dates(stores=self.stores), Icons(self.stores))

    def test_stations_order_pairs_bay(self):
        s = self.sheet()
        got = [(st["id"], st["name"], st["side"], st["pair"], st["bay"]) for st in s["stations"]]
        self.assertEqual(got, [("W1S1", "Left 2", "L", "W1S2", False), ("W1S3", "Left 1", "L", "W1S4", False),
                               ("W2S1", "Bay", "C", "", True), ("W1S5", "Center", "C", "", False),
                               ("W1S4", "Right 1", "R", "W1S3", False), ("W1S2", "Right 2", "R", "W1S1", False)])

    def test_alternative_stations_share_a_row(self):
        s = self.sheet()
        left_inner = next(st for st in s["stations"] if st["id"] == "W1S3")
        self.assertEqual(left_inner["members"], [{"system": 1, "station": 3}, {"system": 1, "station": 6}])
        self.assertEqual([o["id"] for o in left_inner["options"]], ["empty", "1.6:t_tank", "1.3:t_bomb|Twin"])

    def test_options_are_exactly_the_stock_station_values(self):
        s = self.sheet()
        opts = {st["id"]: [o["value"] for o in st["options"]] for st in s["stations"]}
        self.assertEqual(opts["W1S1"], ["", "DateBased_Winder"])      # one option, resolved by year at run time
        self.assertEqual(opts["W1S4"], ["", "t_aim_b", "t_bomb|Twin"])
        self.assertEqual(opts["W1S5"], ["", "t_pod"])                  # t_bomb|NoSuchGroup places nothing
        self.assertEqual(opts["W2S1"], ["", "t_bomb|Six"])

    def test_datebased_option_keeps_its_table(self):
        o = {o["id"]: o for st in self.sheet()["stations"] for o in st["options"]}
        d = o["1.1:DateBased_Winder"]
        self.assertEqual(d["datebased"], "DateBased_Winder")
        self.assertEqual([(v["from"], v["store"]) for v in d["variants"]], [(0, "t_aim_a"), (1977, "t_aim_b"), (1990, "")])
        self.assertEqual((d["year"], d["until"], d["year_source"]), (0, 1989, "datebased"))
        self.assertEqual([v["store_year"] for v in d["variants"]], [1965, 1978, 0])
        self.assertEqual(d["variants"][1]["mass_kg"], 85.0)

    def test_counts_mass_years(self):
        s = self.sheet()
        o = {o["id"]: o for st in s["stations"] for o in st["options"]}
        twin = o["1.3:t_bomb|Twin"]
        self.assertEqual((twin["count"], twin["variants"][0]["mass_kg"], twin["year"], twin["year_source"]), (2, 500.0, 1955, "file"))
        pod = o["1.5:t_pod"]
        v = pod["variants"][0]
        self.assertEqual((v["rounds"], v["mass_kg"], v["round"], pod["kind"]), (7, 28.0, "t_rocket", "rack"))
        self.assertEqual((pod["year"], pod["year_source"]), (1960, "round"))    # undated container: year of its rounds
        self.assertEqual(o["1.6:t_tank"]["variants"][0]["fuel_kg"], 900.0)
        self.assertEqual(o["1.3:t_bomb|Twin"]["loadouts"], ["Strike"])
        self.assertEqual(o["1.4:t_aim_b"]["variants"][0]["store_year"], 1978)   # IOC beats FOC
        # 2026-12-19 (Brikan: stock loadouts untouched): an undated stock loadout carries it, so the stock option is not year-gated
        self.assertEqual(o["1.4:t_aim_b"]["year"], 0)

    def test_station_kinds(self):
        st = {x["id"]: x for x in self.sheet()["stations"]}
        self.assertEqual((st["W2S1"]["kind"], st["W2S1"]["capacity"]), ("bay", 6))
        self.assertEqual(st["W1S1"]["kind"], "pylon")
        self.assertEqual(self.sheet()["fixed_systems"], [{"system": 3, "type": "CIWS", "name": "Gun", "kind": "gun"}])

    def test_notes_report_stock_problems(self):
        kinds = {n["kind"] for n in self.sheet()["notes"]}
        self.assertTrue({"group_without_positions", "missing_ammunition", "station_not_loaded"} <= kinds)

    def test_presets_reproduce_stock(self):
        s = self.sheet()
        strike = next(p for p in s["presets"] if p["name"] == "Strike")
        picks = {p["station"]: p["option"] for p in strike["picks"]}
        self.assertEqual(picks["W1S1"], "1.1:DateBased_Winder")
        self.assertEqual(picks["W2S1"], "2.1:t_bomb|Six")
        self.assertEqual(strike["date"], 1972)
        a2a = next(p for p in s["presets"] if p["name"] == "AirToAir")
        self.assertEqual([(p["station"], p["option"]) for p in a2a["picks"]],
                         [("W1S3", "1.6:t_tank"), ("W1S4", "1.4:t_aim_b")])
        recon = next(p for p in s["presets"] if p["name"] == "Recon")
        self.assertEqual(recon["picks"], [])                          # missing file on Station1 stops the system

    def test_parts(self):
        parts = {p["name"]: p for p in self.sheet()["parts"]}
        self.assertTrue(parts["Pylons"]["default_hidden"])
        self.assertTrue(parts["Tank_Pylon"]["default_hidden"])

    def test_take_off_limits(self):
        """Revision 6: short / rolling limit from limits.csv, vertical limit from vto_limits.csv (blank = 0)."""
        import os
        from alm2 import build
        from alm2.dates import Dates
        from alm2.icons import Icons
        lim_csv, vto_csv = os.path.join(self.tmp, "limits.csv"), os.path.join(self.tmp, "vto_limits.csv")
        with open(lim_csv, "w", encoding="utf-8") as fh:
            fh.write("aircraft_file,real_type_variant,mtow_kg,empty_weight_kg,max_external_load_kg,source_url,confidence,note\n"
                     "t_plane.ini,T,14061,,,https://a.example/t,medium,x\nt_modplane,T,9000,,,,low,\n")
        with open(vto_csv, "w", encoding="utf-8") as fh:
            fh.write("aircraft_file,vto_kg,source_url,confidence,note\n"
                     "T_Plane,9415,https://v.example/t,high,\"20,755 lb vertical\"\n"
                     "t_modplane,,,,no vertical takeoff weight found; short takeoff limit applies\n"
                     "t_other,abc,,,\n")
        limits, vto = build.load_limits(lim_csv), build.load_vto_limits(vto_csv)
        self.assertEqual(sorted(vto), ["t_plane"])                        # blank / unreadable vto_kg: no row
        self.assertEqual(vto["t_plane"], {"vto_kg": 9415.0, "source": "https://v.example/t", "confidence": "high"})
        self.assertEqual(build.load_vto_limits(os.path.join(self.tmp, "none.csv")), {})
        sheets = {}
        for name in ("t_plane", "t_modplane"):
            ac = next(a for a in self.aircraft if a["name"] == name)
            sheets[name] = build.build_sheet(ac, self.stores, Dates(stores=self.stores), Icons(self.stores),
                                             limits=limits, vto_limits=vto)
        got = lambda s: [s[k] for k in ("max_takeoff_weight_kg", "max_takeoff_weight_source", "max_takeoff_weight_confidence",
                                        "vertical_takeoff_weight_kg", "vertical_takeoff_weight_source",
                                        "vertical_takeoff_weight_confidence")]
        self.assertEqual(got(sheets["t_plane"]), [14061.0, "https://a.example/t", "medium", 9415.0, "https://v.example/t", "high"])
        self.assertEqual(got(sheets["t_modplane"]), [9000.0, "", "low", 0, "", ""])
        keys = list(sheets["t_plane"])                                    # field order: right after the short limit
        i = keys.index("max_takeoff_weight_confidence")
        self.assertEqual(keys[i + 1:i + 4], ["vertical_takeoff_weight_kg", "vertical_takeoff_weight_source",
                                             "vertical_takeoff_weight_confidence"])
        self.assertGreaterEqual(sheets["t_plane"]["revision"], 6)
        self.assertEqual(got(self.sheet())[3:], [0, "", ""])              # no csv rows given: 0 / "" / ""

    def test_deterministic(self):
        self.assertEqual(json.dumps(self.sheet()), json.dumps(self.sheet()))


if __name__ == "__main__":
    unittest.main()
