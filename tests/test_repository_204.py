"""2.0.4: Euromod - Main Pack (Workshop 3629144864) is a required mod and ALM's weapon repository. The scan reads EVERY
ammunition file of the repository layers (config.REPOSITORY_LAYERS), also those no aircraft names, so research can fill
gaps with them (families, charts, buoy lists). Other mods still give only the stores their aircraft name. A repository
file another enabled layer also ships is read through the layers as usual: the highest layer wins."""
import shutil
import unittest

from tests import fixture


class RepositoryScanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = fixture.make()
        cls.restore = staticmethod(fixture.configure(cls.tmp))
        import os
        from alm2 import config, layers, scan
        repo = os.path.join(cls.tmp, "workshop", "111")          # the fixture's Workshop mod stands in for the Main Pack
        fixture.write(repo, "ammunition/t_repo_buoy.ini", "[General]\nType=Sonobuoy\nMass=9.5\n")
        fixture.write(repo, "ammunition/t_repo_override.ini", "[General]\nType=Bomb\nMass=1\n")
        moda = os.path.join(config.SA, "ModA")
        fixture.write(moda, "ammunition/t_repo_override.ini", "[General]\nType=Bomb\nMass=7\n")
        fixture.write(moda, "ammunition/t_moda_extra.ini", "[General]\nType=Bomb\nMass=3\n")
        fixture.write(os.path.join(config.SA, "original"), "ammunition/t_base_unused.ini", "[General]\nType=Sonobuoy\nMass=14\n")
        cls.saved = config.REPOSITORY_LAYERS
        config.REPOSITORY_LAYERS = ("base", "workshop:111")
        cls.aircraft, cls.stores, cls.table = scan.run(layers.open_layers(), verbose=False)

    @classmethod
    def tearDownClass(cls):
        from alm2 import config
        config.REPOSITORY_LAYERS = cls.saved
        cls.restore()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_default_repository_is_the_base_game_main_pack_and_alm_additions(self):
        # 2.0.4: ALM's own stores (ALM2/additions/ammunition, e.g. the older sonobuoys no mod ships) are read as well
        self.assertEqual(self.saved, ("base", "workshop:3629144864", "local:ALM additions"))

    def test_unreferenced_repository_store_is_scanned(self):
        s = self.stores.get("t_repo_buoy")
        self.assertIsNotNone(s)
        self.assertEqual((s["type"].lower(), s["mass"]), ("sonobuoy", 9.5))

    def test_unreferenced_base_game_store_is_scanned(self):
        self.assertEqual(self.stores["t_base_unused"]["layer"], "base")

    def test_other_mods_give_only_named_stores(self):
        self.assertNotIn("t_moda_extra", self.stores)

    def test_higher_layer_wins_for_a_repository_file(self):
        s = self.stores["t_repo_override"]
        self.assertEqual((s["mass"], s["layer"]), (7.0, "local:ModA"))


if __name__ == "__main__":
    unittest.main()
