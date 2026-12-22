"""2.0.3: the game reads only the [LoadOrder] section of usersettings.ini (FileManager.LOAD_ORDER_SECTION); a saved
load-order profile ([LoadOrderProfile_<name>]) is not the active list. ALM's own Workshop copy is excluded like the
local one: its folder is the Workshop id, so the match is by the title in its _info.ini.
Workshop items not in [LoadOrder] yet (just subscribed) are read too, after the listed mods: the game lists them last.
ALM2/additions (ALM's own game files, e.g. the weight fixes) is a layer just above the base game."""
import os
import shutil
import tempfile
import unittest

from alm2 import config, layers

KEYS = ("SA", "WORKSHOP", "MNT", "CACHE", "USERSETTINGS", "ADDITIONS")


class LoadOrderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.saved = {k: getattr(config, k) for k in KEYS}
        config.ADDITIONS = os.path.join(self.tmp, "additions")

    def tearDown(self):
        for k, v in self.saved.items():
            setattr(config, k, v)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _write(self, rel, text):
        p = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)
        return p

    def test_profile_sections_are_not_the_load_order(self):
        p = self._write("usersettings.ini",
                        "[LoadOrder]\nMod1Directory=ModA,True,0\nMod2Directory=ModB,False,0\nNumberOfModFiles=2\n"
                        "[LoadOrderProfile_Main]\nMod1Directory=ModB,True,0\nMod2Directory=ModC,True,0\n")
        self.assertEqual(layers.read_load_order(p), [("ModA", True, 0), ("ModB", False, 0)])

    def test_alm_workshop_copy_is_excluded_by_title(self):
        os.makedirs(os.path.join(self.tmp, "SA", "original"))
        self._write("workshop/999/_info.ini", "[Language_en]\nName=Aircraft Loadout Manager\n")
        self._write("workshop/888/_info.ini", "[Language_en]\nName=Other Mod\n")
        config.SA, config.WORKSHOP = os.path.join(self.tmp, "SA"), os.path.join(self.tmp, "workshop")
        config.MNT, config.CACHE = os.path.join(self.tmp, "mnt"), os.path.join(self.tmp, "cache")
        config.USERSETTINGS = self._write("usersettings.ini",
                                          "[LoadOrder]\nMod1Directory=999,True,999\nMod2Directory=888,True,888\n")
        lay = layers.open_layers()
        self.assertEqual([l.ident() for l in lay.layers], ["workshop:888", "base"])
        self.assertIn(("Aircraft Loadout Manager", "excluded (ALM Workshop copy)"), lay.skipped)

    def _game(self, order):
        os.makedirs(os.path.join(self.tmp, "SA", "original"), exist_ok=True)
        config.SA, config.WORKSHOP = os.path.join(self.tmp, "SA"), os.path.join(self.tmp, "workshop")
        config.MNT, config.CACHE = os.path.join(self.tmp, "mnt"), os.path.join(self.tmp, "cache")
        config.USERSETTINGS = self._write("usersettings.ini", "[LoadOrder]\n" + order)

    def test_unlisted_workshop_items_join_after_the_listed_mods(self):
        for i in ("888", "777", "999"):
            self._write("workshop/%s/_info.ini" % i, "[Language_en]\nName=Mod %s\n" % i)
        self._game("Mod1Directory=888,True,888\nMod2Directory=777,False,777\n")
        lay = layers.open_layers()
        self.assertEqual([l.ident() for l in lay.layers], ["workshop:888", "workshop:999", "base"])

    def test_alm_additions_extend_wins_over_a_mods_whole_file(self):
        self._write("SA/original/aircraft/x.ini", "[Performance]\nEmptyMass=100\nMaxFuel=50\n")
        self._write("workshop/888/aircraft/x.ini", "[Performance]\nEmptyMass=999\nMaxFuel=777\n")
        self._write("additions/aircraft_weights/x.ini", "#!extend aircraft/x.ini\n[Performance]\nEmptyMass=100\n")
        self._game("Mod1Directory=888,True,888\n")
        lay = layers.open_layers()
        self.assertEqual([l.ident() for l in lay.layers], ["workshop:888", "local:ALM additions", "base"])
        ini = lay.open("aircraft/x.ini")
        self.assertEqual((ini.get_float("Performance", "EmptyMass"), ini.get_float("Performance", "MaxFuel")), (100.0, 777.0))


if __name__ == "__main__":
    unittest.main()
