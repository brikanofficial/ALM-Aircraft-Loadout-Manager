"""[BaseCopy] (Brikan 2026-12-12, FORMAT.md 10d): a base-game store whose file a mod overrides with a broken copy (the French
Helicopter Package's fr_sneb, fr_l3, fr_f17_mod1). The plugin loads the base game's own file under a plugin name while a mod's
copy wins, so the builder reads that store's record from the base layer: the sheet's masses match what ALM loads."""
import os
import shutil
import unittest

from tests import fixture

BASE_RK = "[General]\nType=AerialRocket\nMass=910\n"
MOD_RK = "[General]\nType=AerialRocket\n"                    # the broken copy: no Mass at all


class BaseCopyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = fixture.make()
        cls.restore = staticmethod(fixture.configure(cls.tmp))
        from alm2 import config, layers
        cls.old_names = getattr(config, "STORE_NAMES", None)
        config.STORE_NAMES = os.path.join(cls.tmp, "store_names_alm.ini")
        with open(config.STORE_NAMES, "w", encoding="utf-8") as f:
            f.write("[StoreNames]\nt_rk = Test rocket\n[BaseCopy]\nt_rk = base ; broken copy\nT_MODONLY = base ; the base game has none\n"
                    "[Prefer]\nt_x = t_y\n")
        base = os.path.join(config.SA, "original")
        moda = os.path.join(config.SA, "ModA")
        fixture.write(base, "ammunition/t_rk.ini", BASE_RK)
        fixture.write(moda, "ammunition/t_rk.ini", MOD_RK)
        fixture.write(base, "ammunition/t_other.ini", BASE_RK)
        fixture.write(moda, "ammunition/t_other.ini", MOD_RK)    # overridden too, but not listed
        fixture.write(moda, "ammunition/t_modonly.ini", MOD_RK)
        cls.L = layers.open_layers(rescan=True)

    @classmethod
    def tearDownClass(cls):
        from alm2 import config
        config.STORE_NAMES = cls.old_names
        cls.restore()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_names_file_lists_the_base_copies(self):
        from alm2 import scan
        self.assertEqual(scan.base_copies(), {"t_rk", "t_modonly"})

    def test_find_and_open_can_be_held_to_one_layer(self):
        won, wl = self.L.find("ammunition/t_rk.ini")
        base, bl = self.L.find("ammunition/t_rk.ini", only="base")
        self.assertNotEqual(wl.ident(), "base")
        self.assertEqual(bl.ident(), "base")
        self.assertNotEqual(won, base)
        self.assertEqual(self.L.find("ammunition/t_modonly.ini", only="base"), (None, None))
        self.assertEqual(self.L.open("ammunition/t_rk.ini", only="base").get("General", "Mass", ""), "910")
        self.assertEqual(self.L.open("ammunition/t_rk.ini").get("General", "Mass", ""), "")   # separate cache entries

    def test_listed_store_is_read_from_the_base_layer(self):
        from alm2 import scan
        rec = scan.scan_store(self.L, "t_rk")
        self.assertEqual(rec["mass"], 910.0)
        self.assertEqual(rec["layer"], "base")
        self.assertEqual(rec["base_copy"], self.L.find("ammunition/t_rk.ini")[1].ident())

    def test_unlisted_or_mod_only_stores_are_read_as_the_game_resolves_them(self):
        from alm2 import scan
        for name in ("t_other", "t_modonly"):
            rec = scan.scan_store(self.L, name)
            self.assertEqual(rec["mass"], 0.0, name)
            self.assertNotEqual(rec["layer"], "base", name)
            self.assertNotIn("base_copy", rec, name)


if __name__ == "__main__":
    unittest.main()
