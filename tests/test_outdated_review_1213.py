"""2026-12-13 (Brikan: "lets review them one by one"): the 47 stores of the two outdated mods (French Air Force, French Helicopter
Package) that had no straight replacement, reviewed one by one by card. Every one is carried only by those mods' own aircraft. 11 get
a close replacement from a current mod or the base game (alm2/substitute.py OUTDATED_SWAPS, FORMAT.md 10c); the other 36 stay the
outdated mods' stores."""
import unittest

from alm2 import scan, substitute

USNA, ITN, SWE, RAAF = "workshop:3737267013", "workshop:3505420313", "workshop:3836992660", "workshop:3820759806"
CHOSEN = {
    "fr_super-530d": ("fr_super-530f", substitute.BASE),
    "uav_agm-114k": ("usa_agm-114k_hh", USNA),
    "iaf_agm-142_tv": ("raaf_agm-142e", RAAF),
    "fr_am-39_b2": ("fr_am-39_blk2_mod1", substitute.MAIN_PACK),
    "uav_gbu-12d": ("usn_gbu-12d", ITN),
    "fr_gbu-24": ("usn_gbu-24", USNA),
    "fr_gbu-49": ("mr_gripen_gbu49", SWE),
    "uav_gbu-49": ("mr_gripen_gbu49", SWE),
    "fr_tv-ct_cldp": ("am_cldp", ITN),
    "iaf_litening": ("usn_aaq-28_litening", USNA),
    "iaf_radio_guide_pod": ("idaf_radio_guide_pod", RAAF),
}
KEPT = ["fr_mica-em", "fr_mica-ng-em", "fr_mica-ir", "fr_mica-ng-ir", "fr_as-30l", "fr_asmp-a", "uae_black_shaheen", "fr_hot_3",
        "eu_pars_3_lr", "fr_pgm2000_tv", "fr_pgm500_tv", "fr_sbu-38", "fr_sbu-54", "fr_sbu-64", "fr_scalp-eg", "nato_paratrooper",
        "nato_paratrooper2", "fr_m2k_tank_1200", "fr_tank_1200", "fr_m2k_tank_1200_camo", "fr_m2k_tank_1700", "fr_m2k_tank_1700_camo",
        "para", "fs", "fs2", "supply", "vehicle", "fr_damoncles", "fr_ec725_gun_pod", "fr_fz-225", "fr_gun_pod_central",
        "fr_radio_guide_pod", "fr_sa342_gun_pod", "fr_talios", "fr_gun_pod", "uae_shehab"]


class OutdatedReviewTests(unittest.TestCase):
    def test_chosen_replacements(self):
        for old, want in CHOSEN.items():
            self.assertEqual(substitute.OUTDATED_SWAPS.get(old), want, old)

    def test_kept_stores_have_no_swap(self):
        self.assertEqual(len(KEPT) + len(CHOSEN), 47)
        for old in KEPT:
            self.assertNotIn(old, substitute.OUTDATED_SWAPS, old)

    def test_replacements_resolve(self):
        _, stores = scan.load()
        for old, (new, layer) in CHOSEN.items():
            od = substitute.outdated_for(old, stores)
            self.assertIsNotNone(od, old)
            self.assertEqual((od["substitute"], od["layer"]), (new, layer), old)
            self.assertEqual(stores[new]["layer"], layer, new)

    def test_titles_of_the_new_layers(self):
        for layer, title in ((USNA, "US Naval Aviation"), (ITN, "Italian Navy mod"), (SWE, "Swedish Armed Forces"),
                             (RAAF, "Euromod - Modern Royal Australian Navy Mod")):
            self.assertEqual(substitute.POOL_TITLE.get(layer), title)


if __name__ == "__main__":
    unittest.main()
