"""2.0.4: the scan records a sonobuoy's gameplay fields (sonar, sonar depth, transmitter range, life), so buoy research
can tell a nation's straight copy of a buoy (same fields) from its own version (an alias that changes them: the Spanish
SSQ-53/62 alias the US files and raise the transmitter range from 30 to 100 nmi)."""
import os
import shutil
import unittest

from tests import fixture

BASE = "[General]\nType=Sonobuoy\nMass=9.5\nLifeTime=28800\n[OnBoardSystems]\nSonar=T_Sonar\nSonarDepth=60\nTransmitterRange=30\n"


class BuoyFieldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = fixture.make()
        cls.restore = staticmethod(fixture.configure(cls.tmp))
        from alm2 import config, layers
        fixture.write(os.path.join(config.SA, "original"), "ammunition/t_b.ini", BASE)
        moda = os.path.join(config.SA, "ModA")
        fixture.write(moda, "ammunition/t_b_own.ini", "#!alias ammunition/t_b.ini\n[OnBoardSystems]\nTransmitterRange=100\n")
        fixture.write(moda, "ammunition/t_b_copy.ini", "#!alias ammunition/t_b.ini\n")
        fixture.write(moda, "ammunition/t_bomb.ini", "[General]\nType=Bomb\nMass=1\n")
        cls.L = layers.open_layers()

    @classmethod
    def tearDownClass(cls):
        cls.restore()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def rec(self, name):
        from alm2 import scan
        return scan.scan_store(self.L, name)

    def test_buoy_fields_are_recorded(self):
        self.assertEqual(self.rec("t_b")["buoy"],
                         {"sonar": "T_Sonar", "sonar_depth": "60", "transmitter_range": "30", "lifetime": "28800"})

    def test_alias_that_changes_a_field_differs(self):
        own = self.rec("t_b_own")["buoy"]
        self.assertEqual((own["transmitter_range"], own["sonar"]), ("100", "T_Sonar"))

    def test_straight_alias_has_the_same_fields(self):
        self.assertEqual(self.rec("t_b_copy")["buoy"], self.rec("t_b")["buoy"])

    def test_other_stores_have_no_buoy_fields(self):
        self.assertIsNone(self.rec("t_bomb").get("buoy"))


if __name__ == "__main__":
    unittest.main()
