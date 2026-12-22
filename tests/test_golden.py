"""Golden checks on eleven reference aircraft of the installed game (skipped when the game is not there)."""
import json
import os
import unittest

from alm2 import config
from tests import golden_tools

HAVE_GAME = os.path.isdir(os.path.join(config.SA, "original", "aircraft")) and os.path.isfile(config.USERSETTINGS)


@unittest.skipUnless(HAVE_GAME and os.path.isfile(golden_tools.GOLDEN), "game data or golden.json not available")
class GoldenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.now = golden_tools.current()
        with open(golden_tools.GOLDEN, encoding="utf-8") as fh:
            cls.gold = json.load(fh)

    def test_all_reference_aircraft_present(self):
        self.assertEqual(sorted(self.now), sorted(golden_tools.REFERENCE))

    def test_sheets_match_golden(self):
        for name in golden_tools.REFERENCE:
            with self.subTest(aircraft=name):
                self.assertEqual(json.loads(json.dumps(self.now[name])), self.gold[name])

    # ---- facts checked by hand against the ini files ---------------------------
    def st(self, ac, sid):
        return next(s for s in self.now[ac]["stations"] if s["id"] == sid)

    def test_q5_hidden_bomb_bay(self):
        bay = self.st("pla_q-5", "W1S1")
        self.assertTrue(bay["bay"])
        self.assertEqual(bay["name"], "Bay")
        self.assertEqual(bay["kind"], "bay")
        ids = [o[0] for o in bay["options"]]
        # [WeaponSystem1Default] has two Station1 lines; the first one wins (6 x Type 2 on group 6x100-2)
        self.assertIn("1.1:pla_type-2|6x100-2", ids)
        self.assertNotIn("1.1:pla_type-3-250", ids)
        six = next(o for o in bay["options"] if o[0] == "1.1:pla_type-2|6x100-2")
        self.assertEqual(six[1], 6)
        self.assertEqual([s["id"] for s in self.now["pla_q-5"]["stations"]], ["W2S2", "W2S1", "W1S1", "W2S3", "W2S4"])
        self.assertEqual(self.st("pla_q-5", "W2S1")["pair"], "W2S3")
        self.assertEqual(self.now["pla_q-5"]["unused_game_stations"], 6)     # NumberOfStations=10, four defined

    def test_f14_datebased_sidewinders(self):
        s = self.st("usn_f-14a", "W1S1")
        self.assertEqual((s["side"], s["pair"], s["kind"]), ("L", "W1S2", "pylon"))
        self.assertEqual([o[0] for o in s["options"]], ["empty", "1.1:DateBased_Sidewinder"])
        table = s["options"][1][4]
        self.assertEqual([(v[0], v[1]) for v in table], [(0, "usn_aim-9h"), (1977, "usn_aim-9l"), (1985, "usn_aim-9m")])
        self.assertEqual(table[1][3], 1978)                      # the base game's own IOCDate of the AIM-9L
        self.assertEqual(len(self.now["usn_f-14a"]["stations"]), 14)

    def test_p3c_buoys_and_bay(self):
        p3 = self.now["usn_p-3c"]["stations"]
        buoys = {s["role"]: s for s in p3 if s["kind"] == "buoy"}
        self.assertEqual(sorted(buoys), ["VLAD", "active", "passive"])
        self.assertEqual((buoys["passive"]["id"], buoys["active"]["id"], buoys["VLAD"]["id"]), ("W2S5", "W2S6", "W2S11"))
        self.assertEqual(sum(1 for s in p3 if s["kind"] == "bay"), 8)
        self.assertTrue(all(s["bay"] for s in buoys.values()))
        self.assertEqual(buoys["passive"]["capacity"], max(o[1] for o in buoys["passive"]["options"]))

    def test_s3a_datebased_buoys_and_torpedo(self):
        s3 = self.now["usn_s-3a"]["stations"]
        b = next(s for s in s3 if s["id"] == "W2S3")
        self.assertEqual((b["kind"], b["role"], b["name"]), ("buoy", "passive", "Buoys passive"))
        self.assertEqual(b["options"][1][0], "2.3:DateBased_Buoy1|Sonobuoys")
        bay = next(s for s in s3 if s["id"] == "W1S1")
        torp = next(o for o in bay["options"] if o[0] == "1.1:DateBased_Torpedo|MK46")
        self.assertEqual([(v[0], v[1]) for v in torp[4]], [(0, "usn_mk44_air"), (1970, "usn_mk46_air"), (1980, "usn_mk46_mod5_air")])

    def test_mod_aircraft_come_from_their_mods(self):
        self.assertEqual(self.now["plaaf_j-10a"]["layer"], "workshop:3812111085")
        self.assertEqual(self.now["fr_ec_725"]["layer"], "workshop:3567228449")
        self.assertEqual(self.now["exp_rafale_m"]["layer"], "workshop:3758943352")

    def test_every_option_is_a_stock_station_value(self):
        from alm2 import layers
        lay = layers.open_layers()
        for name in ("usn_a-6e", "wp_mig-23mla", "usn_sh-60b", "usn_s-3a"):
            ini = lay.open("aircraft/%s.ini" % name)
            stock = set()
            for sec in ini.sections():
                for k, v in ini.items(sec):
                    if sec.lower().startswith("weaponsystem") and k.lower().startswith("station") and k[7:].isdigit() and v:
                        stock.add((k[7:], v.lower()))
            for s in self.now[name]["stations"]:
                for o in s["options"][1:]:
                    j, value = o[0].split(":", 1)
                    with self.subTest(aircraft=name, option=o[0]):
                        self.assertIn((j.split(".")[1], value.lower()), stock)


if __name__ == "__main__":
    unittest.main()
