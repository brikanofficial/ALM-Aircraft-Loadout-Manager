"""A trials year never sets a buoy's year when a service link to the same buoy exists (Brikan 2026-12-12; his date rule
keeps test dates for equipment that never got past testing). A trial link alone still counts."""
import unittest

from alm2 import buoyres
from tests.test_buoyres_alm_variants import C, STORES, YEARS

RESEARCH = {"catalog": C, "airframes": {
    "wp_mi": {"buoys": [{"key": "RGB-1A", "from": 1981, "basis": "certified", "status": "sourced", "source": "s1"},
                        {"key": "RGB-1A", "from": 1980, "basis": "tested", "status": "sourced", "source": "s2"}]},
    "wp_tr": {"buoys": [{"key": "RGB-1A", "from": 1980, "basis": "tested", "status": "sourced", "source": "s2"}]}}}


def run(name):
    b, notes = {"capacity": 32, "types": []}, []
    buoyres.apply(name, "base", b, STORES, lambda s: YEARS.get(s, 0), lambda s, y: "icon:" + s, notes, research=RESEARCH)
    return {t["store"]: t for t in b["types"]}, notes


class TrialLinkTests(unittest.TestCase):
    def test_service_link_sets_the_year_over_an_earlier_trial(self):
        types, notes = run("wp_mi")
        self.assertEqual(types["alm_rgb-1a"]["from"], 1981)
        self.assertTrue(any(n["kind"] == "buoy_trial_link" for n in notes))

    def test_trial_link_alone_still_counts(self):
        types, notes = run("wp_tr")
        self.assertEqual(types["alm_rgb-1a"]["from"], 1980)
        self.assertFalse(any(n["kind"] == "buoy_trial_link" for n in notes))


if __name__ == "__main__":
    unittest.main()
