"""Brikan 2026-12-13: ALM's own Barra (alm_ssq-801: 9.1 kg, ALM's sonar, IOC 1980) replaces the RAN mod's Barra (ran_ssq-801:
5 kg, no dates) on the RAN mod's own aircraft too (raaf_ap-3c, ran_s-70b-2_seahawk, ran_sea_lynx_3), the way ALM's other buoy
copies replace the stock or Euromod store: the RAN store is withdrawn without same_as (stock premade loadouts keep loading it)
and ALM's store is offered in its place. Uses the real research catalog and the scanned stores."""
import json
import os
import unittest

from alm2 import buoyres, config

STORES_JSON = os.path.join(config.ROOT, "build", "scan", "stores.json")


@unittest.skipUnless(os.path.exists(STORES_JSON), "needs build/scan/stores.json")
class BarraReplacesTheRanModStore(unittest.TestCase):
    def setUp(self):
        with open(STORES_JSON, encoding="utf-8") as fh:
            self.stores = json.load(fh)

    def run_for(self, aircraft):
        s = self.stores
        year = lambda st: int((s.get(st) or {}).get("ioc") or (s.get(st) or {}).get("foc") or 0)
        b = {"capacity": 40, "types": [{"store": "ran_ssq-801", "from": 0, "until": 0, "unit_mass_kg": 5.0,
                                        "store_year": 0, "icon": "i"}]}
        notes = []
        buoyres.apply(aircraft, s["ran_ssq-801"]["layer"], b, s, year, lambda st, y: "i", notes)
        return {t["store"]: t for t in b["types"]}

    def test_the_catalog_names_the_ran_store_as_replaced(self):
        c = buoyres.load()["catalog"]
        self.assertIn("ran_ssq-801", c["SSQ-801"].get("replaces") or [])

    def test_ran_aircraft_get_alms_barra_in_place_of_the_mods(self):
        for ac in ("raaf_ap-3c", "ran_s-70b-2_seahawk", "ran_sea_lynx_3"):
            types = self.run_for(ac)
            self.assertTrue(types["ran_ssq-801"].get("withdrawn"), ac)
            self.assertNotIn("same_as", types["ran_ssq-801"], ac)     # stock presets keep loading the RAN store
            self.assertIn("alm_ssq-801", types, ac)
            self.assertFalse(types["alm_ssq-801"].get("withdrawn"), ac)
            self.assertEqual(types["alm_ssq-801"].get("copy_of"), "ran_ssq-801", ac)


if __name__ == "__main__":
    unittest.main()
