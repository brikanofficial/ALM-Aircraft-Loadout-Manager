"""2.0.5: the reference research on station families (alm2/refdata.py; Brikan 2026-12-19, "make build 2.0.5 using all the new
research"): versions added for the nations that had them, versions removed, per-nation later years - and nothing of it on what a
stock loadout carries being removed.  Sheet checks run against $ALM2_BUILD (skipped without built sheets)."""
import glob
import json
import os
import tempfile
import unittest

from alm2 import config, refdata

ST = os.path.join(config.BUILD, "stations")
HAVE = os.path.isfile(os.path.join(ST, "ara_s-61d.json")) and os.path.isfile(os.path.join(ST, "rn_wasp_has1.json"))
DATA = os.path.join(config.PKG, "data", "reference")


def fam(fid, versions, options=(), type_="missile", default=None):
    return {"family": fid, "name": fid.upper(), "type": type_, "stepper": False, "default": default or versions[0],
            "versions": versions, "options": list(options), "cap": 1, "counts": []}


class ApplyTests(unittest.TestCase):
    YEARS = {"aim-9b": 1956, "aim-9d": 1965, "aim-9g": 1970, "aim-9l": 1978, "aim-9p": 1978, "r550": 1975, "mk-82": 0}
    STORES = dict({n: {"type": "missile"} for n in YEARS}, **{"mk-82": {"type": "bomb"}})

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = os.environ.get("ALM2_REFERENCE")
        os.environ["ALM2_REFERENCE"] = self.tmp.name

    def tearDown(self):
        if self.old is None:
            os.environ.pop("ALM2_REFERENCE", None)
        else:
            os.environ["ALM2_REFERENCE"] = self.old
        self.tmp.cleanup()

    def write(self, name, doc):
        with open(os.path.join(self.tmp.name, name), "w", encoding="utf-8") as fh:
            json.dump(doc, fh)

    def run_apply(self, stations, stock=()):
        return refdata.apply({"name": "Test_Jet"}, stations, self.STORES, set(stock), lambda n: self.YEARS.get(n, 0))

    def test_no_research_for_the_aircraft(self):
        self.write("versions.json", {"aircraft": {"other_jet": {"aim-9": [{"store": "aim-9l", "nations": {"US": 1978}, "stations": ["W1S1"]}]}}})
        st = [{"id": "W1S1", "families": [fam("aim-9", ["aim-9b"])]}]
        self.assertIsNone(self.run_apply(st))
        self.assertEqual(st[0]["families"][0]["versions"], ["aim-9b"])
        self.assertIsNone(refdata.summary(None))

    def test_added_version_goes_on_its_stations_for_its_nations(self):
        self.write("versions.json", {"aircraft": {"test_jet": {"aim-9": [
            {"store": "AIM-9G", "nations": {"UK": 1973, "US": 1970}, "stations": ["W1S1"]},
            {"store": "aim-9l", "nations": {}, "stations": ["W1S1"]},              # no nation listed: for everyone
            {"store": "mk-82", "nations": {"US": 1960}, "stations": ["W1S1"]},     # a bomb on a missile family
            {"store": "aim-9x", "nations": {"US": 2003}, "stations": ["W1S1"]},    # not in the scan
            {"store": "aim-9d", "nations": {"US": 1965}, "stations": ["W1S9"]}]}}})  # no such station
        st = [{"id": "W1S1", "families": [fam("aim-9", ["aim-9b", "aim-9p"])]}, {"id": "W1S2", "families": [fam("aim-9", ["aim-9b", "aim-9p"])]}]
        log = self.run_apply(st)
        f = st[0]["families"][0]
        self.assertEqual(f["versions"], ["aim-9b", "aim-9g", "aim-9p", "aim-9l"])       # in year order, after its equals
        self.assertEqual(f["version_nations"], [{"store": "aim-9g", "only": True, "nations": [{"nation": "UK", "year": 1973}, {"nation": "US", "year": 1970}]}])
        self.assertEqual(f["version_years"], [{"store": "aim-9g", "year": 1970}])        # the earliest nation year
        self.assertEqual(st[1]["families"][0]["versions"], ["aim-9b", "aim-9p"])         # the other station: untouched
        self.assertNotIn("version_nations", st[1]["families"][0])
        self.assertEqual(sorted((x["store"], x["why"]) for x in log["skipped"]),
                         [("aim-9d", "no such station family"), ("aim-9x", "not in the scan"), ("mk-82", "type bomb on a missile family")])
        self.assertEqual(refdata.summary(log)["added"], 2)

    def test_removal_never_takes_a_stock_store_and_drops_an_emptied_added_family(self):
        self.write("removals_a.json", {"aircraft": {"test_jet": {"aim-9": [{"store": "aim-9g", "stations": ["W1S1", "W1S2"]}, {"store": "aim-9b", "stations": ["W1S1"]}],
                                                                 "r-550~1980": [{"store": "r550", "stations": ["W1S2"]}]}}})
        self.write("removals_b.json", {"aircraft": {"test_jet": {"aim-9": [{"store": "aim-9d", "stations": ["W1S1"]}]}}})   # every removals*.json is read
        shared = ["r550"]                                                         # a cleared-counts alias shares its family's list
        st = [{"id": "W1S1", "families": [fam("aim-9", ["aim-9b", "aim-9d", "aim-9g", "aim-9l"], options=["1.1:aim-9b"], default="aim-9g")]},
              {"id": "W1S2", "families": [fam("aim-9", ["aim-9g", "aim-9l"], default="aim-9g"), fam("r-550~1980", shared)]},
              {"id": "W1S3", "families": [fam("r-550~1980", shared)]}]
        log = self.run_apply(st, stock={"aim-9b"})
        f = st[0]["families"][0]
        self.assertEqual(f["versions"], ["aim-9b", "aim-9l"])                     # 9D and 9G gone, the stock 9B stays
        self.assertEqual(log["stock_kept"], [{"station": "W1S1", "family": "aim-9", "store": "aim-9b"}])
        self.assertEqual(f["default"], "aim-9b")                                  # the removed default is replaced
        self.assertEqual([x["family"] for x in st[1]["families"]], ["aim-9"])     # the emptied ALM-added family left W1S2 ...
        self.assertEqual(log["families_dropped"], [{"station": "W1S2", "family": "r-550~1980"}])
        self.assertEqual(st[2]["families"][0]["versions"], ["r550"])              # ... and stays on W1S3, where no row names it
        self.assertEqual(shared, ["r550"])
        self.assertEqual(len(log["removed"]), 4)

    def test_same_weapon_under_another_file_name_is_not_added(self):
        self.write("versions.json", {"aircraft": {"test_jet": {"aim-9": [{"store": "usaf_aim-9l", "nations": {"US": 1978}, "stations": ["W1S1"]}]}}})
        stores = dict(self.STORES, **{"usn_aim-9l": {"type": "missile"}, "usaf_aim-9l": {"type": "missile"}})
        st = [{"id": "W1S1", "families": [fam("aim-9", ["usn_aim-9l"])]}]
        log = refdata.apply({"name": "Test_Jet"}, st, stores, set(), lambda n: 1978)
        self.assertEqual(st[0]["families"][0]["versions"], ["usn_aim-9l"])
        self.assertEqual(log["skipped"][0]["why"], "same weapon already offered as usn_aim-9l")

    def test_removal_keeps_the_copy_preferred_to_one_that_stays(self):
        names = os.path.join(self.tmp.name, "names.ini")
        with open(names, "w", encoding="utf-8") as fh:
            fh.write("[Names]\nx = y\n[Prefer]\nold_hf = new_hf ; why\n")
        self.write("removals.json", {"aircraft": {"test_jet": {"agm-114": [{"store": "new_hf", "stations": ["W1S1", "W1S2"]}]}}})
        st = [{"id": "W1S1", "families": [fam("agm-114", ["old_hf", "new_hf"], options=["1.1:old_hf"])]},
              {"id": "W1S2", "families": [fam("agm-114", ["new_hf", "other"])]}]
        old, config.STORE_NAMES = config.STORE_NAMES, names
        try:
            log = refdata.apply({"name": "Test_Jet"}, st, {}, {"old_hf"}, lambda n: 0)
        finally:
            config.STORE_NAMES = old
        self.assertEqual(st[0]["families"][0]["versions"], ["old_hf", "new_hf"])     # the stock copy stays, so its preferred copy does
        self.assertEqual(st[1]["families"][0]["versions"], ["other"])               # no lower-ranked copy here: removed
        self.assertEqual([(x["station"], x["store"]) for x in log["removed"]], [("W1S2", "new_hf")])
        self.assertEqual(log["skipped"][0]["why"], "removal: preferred to old_hf, which stays")

    def test_a_family_with_a_stock_option_is_never_dropped(self):
        self.write("removals.json", {"aircraft": {"test_jet": {"aim-9": [{"store": "aim-9b", "stations": ["W1S1"]}]}}})
        st = [{"id": "W1S1", "families": [fam("aim-9", ["aim-9b"], options=["1.1:aim-9b"])]}]
        log = self.run_apply(st)                                                   # (the stock set lacks it: the option still protects)
        self.assertEqual(st[0]["families"][0]["versions"], ["aim-9b"])
        self.assertEqual(log["families_dropped"], [])

    def test_nation_years_only_where_later_than_the_store(self):
        self.write("nation_years.json", {"years": {"Test_Jet": {"aim-9l": {"Japan": 1983, "US": 1978, "UK": 1977}, "aim-9b": {"Japan": 1960}, "r550": {"Japan": 1990}}}})
        st = [{"id": "W1S1", "families": [fam("aim-9", ["aim-9b", "aim-9l"], options=["1.1:aim-9b"])]}]
        log = self.run_apply(st, stock={"aim-9b"})
        self.assertEqual(st[0]["families"][0]["version_nations"],
                         [{"store": "aim-9b", "only": False, "nations": [{"nation": "Japan", "year": 1960}]},     # what stock carries too: ALM's own picks only
                          {"store": "aim-9l", "only": False, "nations": [{"nation": "Japan", "year": 1983}]}])
        self.assertNotIn("version_years", st[0]["families"][0])
        self.assertEqual(refdata.summary(log)["nation_years"], 2)

    def test_switched_off(self):
        self.write("versions.json", {"aircraft": {"test_jet": {"aim-9": [{"store": "aim-9l", "nations": {"US": 1978}, "stations": ["W1S1"]}]}}})
        os.environ["ALM2_REFERENCE"] = "none"
        st = [{"id": "W1S1", "families": [fam("aim-9", ["aim-9b"])]}]
        self.assertIsNone(self.run_apply(st))


class DataTests(unittest.TestCase):
    """The files of alm2/data/reference as approved (research/airframe-config README, "APPLY FOR 2.0.5")."""

    def rows(self, name):
        with open(os.path.join(DATA, name), encoding="utf-8") as fh:
            d = json.load(fh)["aircraft"]
        return [(a, fid, r) for a, fams in d.items() for fid, rs in fams.items() for r in rs]

    def test_counts_as_approved(self):
        add = self.rows("versions.json")
        self.assertEqual((len(add), len({a for a, _, _ in add})), (412, 182))
        self.assertTrue(all(r["nations"] and r["stations"] for _, _, r in add))
        self.assertEqual((len(self.rows("removals_aim-9cgh.json")), len(self.rows("removals_ruled_out.json")), len(self.rows("removals_empties_family.json"))),
                         (230, 289, 23))
        self.assertEqual({r["store"] for _, _, r in self.rows("removals_aim-9cgh.json")}, {"usn_aim-9c", "usn_aim-9g", "usn_aim-9h"})

    def test_nothing_is_both_added_and_removed(self):
        add = {(a, fid, r["store"], s) for a, fid, r in self.rows("versions.json") for s in r["stations"]}
        for name in ("removals_aim-9cgh.json", "removals_ruled_out.json", "removals_empties_family.json"):
            rem = {(a, fid, r["store"], s) for a, fid, r in self.rows(name) for s in r["stations"]}
            self.assertEqual(add & rem, set(), name)


@unittest.skipUnless(HAVE, "no built sheets")
class SheetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sheets = {}
        for p in glob.glob(os.path.join(ST, "*.json")):
            with open(p, encoding="utf-8") as fh:
                s = json.load(fh)
            cls.sheets[s["aircraft"]] = s

    def fam(self, ac, sid, fid):
        st = next(s for s in self.sheets[ac]["stations"] if s["id"] == sid)
        return next((f for f in st["families"] if f["family"] == fid), None)

    def test_everything_approved_is_applied(self):
        tot = {"added": 0, "removed": 0, "dropped": 0, "stock_kept": 0}
        skipped = []
        for s in self.sheets.values():
            r = s.get("reference") or {}
            tot["added"] += r.get("added", 0)
            tot["removed"] += r.get("removed", 0)
            tot["dropped"] += len(r.get("families_dropped", []))
            tot["stock_kept"] += len(r.get("stock_kept", []))
            skipped += [(s["aircraft"], x["station"], x["family"], x["store"]) for x in r.get("skipped", [])]
        # of the 1,327 station rows to add, 66 name a weapon the station already offers under another mod's file name
        # (usaf_aim-120a beside usn_aim-120a on 8 Hornets: 56; the two R-37 copies wp_aa-13 / su_aa-13: 10)
        # of the 1,655 to remove, 16 do not apply: the Wasp never offered the Kh-25MP on W1S3 / W1S4 (2), the Singapore Hunter's
        # wing-root Sidewinders are its overlay's own sourced list (TASK_367), added after the research is applied (10), and the
        # German and Spanish Tigers keep the US Naval Aviation AGM-114K beside the stock French copy it is preferred to (4)
        self.assertEqual(tot, {"added": 1261, "removed": 1639, "dropped": 36, "stock_kept": 0})
        why = {}
        for s in self.sheets.values():
            for x in (s.get("reference") or {}).get("skipped", []):
                k = x["why"].split(" as ")[0].split(" to ")[0]
                why[k] = why.get(k, 0) + 1
        self.assertEqual(why, {"same weapon already offered": 66, "removal: not offered here": 2, "removal: no such station family": 10,
                               "removal: preferred": 4})

    def test_no_stock_store_lost_its_version(self):
        """Every store a stock option loads is still a version of its station family (rack containers: their rounds)."""
        bad = []
        for s in self.sheets.values():
            if not s.get("reference"):
                continue
            for st in s["stations"]:
                fams = {f["family"]: f for f in st["families"]}
                for o in st["options"]:
                    f = fams.get(o.get("family") or "")
                    if o["id"] == "empty" or f is None or o["id"] not in f["options"]:
                        continue
                    for v in o["variants"]:
                        if v["store"] and v["store"] not in f["versions"] and (v.get("round") or "") not in f["versions"]:
                            bad.append((s["aircraft"], st["id"], o["id"], v["store"]))
        self.assertEqual(bad, [])

    def test_fields_are_consistent(self):
        for s in self.sheets.values():
            sheet_versions = {f["id"]: {v["store"] for v in f["versions"]} for f in s["families"]}
            for st in s["stations"]:
                for f in st["families"]:
                    self.assertTrue(f["versions"], (s["aircraft"], st["id"], f["family"]))
                    self.assertIn(f["default"], f["versions"], (s["aircraft"], st["id"], f["family"]))
                    for vn in f.get("version_nations", []):
                        self.assertIn(vn["store"], f["versions"], (s["aircraft"], st["id"]))
                        self.assertTrue(vn["nations"] and all(n["nation"] and n["year"] >= 0 for n in vn["nations"]))
                        if vn["only"] and min(n["year"] for n in vn["nations"]) > 0:
                            self.assertIn({"store": vn["store"], "year": min(n["year"] for n in vn["nations"])}, f.get("version_years", []))
                    for v in f["versions"]:                              # each version has its row in the sheet's family list
                        self.assertIn(v, sheet_versions.get(f["family"], ()), (s["aircraft"], st["id"], f["family"]))

    def test_argentine_sea_king_gets_the_a244_for_argentina(self):
        f = self.fam("ara_s-61d", "W1S1", "a-244")
        self.assertIn("mm_a244_air", f["versions"])
        self.assertIn({"store": "mm_a244_air", "only": True, "nations": [{"nation": "Argentina", "year": 1976}]}, f["version_nations"])
        row = next(v for g in self.sheets["ara_s-61d"]["families"] if g["id"] == "a-244" for v in g["versions"] if v["store"] == "mm_a244_air")
        self.assertGreater(row["unit_mass_kg"], 0)
        self.assertTrue(row["label"])

    def test_wasp_keeps_the_french_as12_apart_from_the_kh25mp(self):
        for sid in ("W1S3", "W1S4", "W1S5", "W1S6"):
            self.assertEqual(self.fam("rn_wasp_has1", sid, "as-12")["versions"], ["gre_as12"])

    def test_no_station_family_offers_one_weapon_under_two_file_names_because_of_the_research(self):
        from alm2.families import version_label
        for s in self.sheets.values():
            for st in s["stations"]:
                for f in st["families"]:
                    labels = [version_label(v) for v in f["versions"]]
                    for vn in f.get("version_nations", []):
                        if vn["only"]:
                            self.assertEqual(labels.count(version_label(vn["store"])), 1, (s["aircraft"], st["id"], vn["store"]))

    def test_tigers_keep_the_preferred_hellfire_copy(self):
        for ac in ("bw_ec_665_had-e", "sp_ec_665_had-e"):
            for sid in ("W1S3", "W1S4"):
                v = self.fam(ac, sid, "agm-114")["versions"]
                self.assertIn("usa_agm-114k", v)                # the stock loadout's copy (French Helicopter Package)
                self.assertIn("usa_agm-114k_hh", v)             # the copy [Prefer] offers instead

    def test_dropped_families_are_gone(self):
        self.assertIsNone(self.fam("fap_m2kp", "W1S3", "super-530~2000"))
        self.assertIsNone(self.fam("idn_a-4e", "W1S1", "agm-45~1971"))
        for s in self.sheets.values():
            for d in (s.get("reference") or {}).get("families_dropped", []):
                self.assertIsNone(self.fam(s["aircraft"], d["station"], d["family"]))
                self.assertIn("~", d["family"])                         # only families ALM added


if __name__ == "__main__":
    unittest.main()
