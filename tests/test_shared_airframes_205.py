"""2.0.5: sheets of one airframe lend each other their operators' weapons (tools/shared_airframes.py, refdata.apply's shared
pass), as versions only for the lending operator's nations: hidden while the nation rules are on, offered with the settings
page's "Weapons of every operator" (Brikan 2026-12-20: an Iranian and a US F-14A can use the weapons available to both)."""
import glob, json, os, unittest

from alm2 import config, refdata

HERE = os.path.dirname(os.path.abspath(__file__))
STATIONS = os.path.join(os.path.dirname(HERE), "build", "stations")


class SheetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sheets = {}
        for p in glob.glob(os.path.join(STATIONS, "*.json")):
            with open(p, encoding="utf-8") as fh:
                s = json.load(fh)
            cls.sheets[s["aircraft"]] = s

    def setUp(self):
        if not self.sheets:
            self.skipTest("no built sheets")

    def fam(self, ac, sid, fid):
        st = next(x for x in self.sheets[ac]["stations"] if x["id"] == sid)
        return next(f for f in st["families"] if f["family"] == fid)

    def test_iranian_f14a_holds_the_us_versions_for_the_us_only(self):
        f = self.fam("iriaf_f-14a", "W1S3", "aim-54")
        self.assertIn("usn_aim-54c", f["versions"])
        vn = {x["store"]: x for x in f["version_nations"]}
        self.assertTrue(vn["usn_aim-54c"]["only"])
        self.assertEqual([n["nation"] for n in vn["usn_aim-54c"]["nations"]], ["US"])
        self.assertFalse(vn.get("usn_aim-54a", {}).get("only", False))     # its own Phoenix stays its own
        self.assertIn("usn_aim-7m", self.fam("iriaf_f-14a", "W1S5", "aim-7")["versions"])
        self.assertIn("usn_aim-9m", self.fam("iriaf_f-14a", "W1S1", "aim-9")["versions"])

    def test_totals_and_every_shared_version_is_another_operators(self):
        total = sum((s.get("reference") or {}).get("shared", 0) for s in self.sheets.values())
        self.assertEqual(total, 638)
        data = refdata.load()["shared"]
        for ac, fams in data.items():
            for fid, rows in fams.items():
                for r in rows:
                    self.assertTrue(r["nations"], (ac, fid, r["store"]))
        # an added version has a count entry to hang on and a sheet family record (year, mass)
        for ac in data:
            s = self.sheets[ac]
            known = {v["store"] for f in s["families"] for v in f["versions"]}
            for st in s["stations"]:
                for f in st["families"]:
                    for x in f.get("version_nations", []):
                        self.assertIn(x["store"], f["versions"], (ac, st["id"]))
                        self.assertIn(x["store"], known, (ac, x["store"]))

    def test_the_file_is_what_the_tool_writes_from_these_sheets(self):
        import subprocess, sys
        p = os.path.join(config.PKG, "data", "reference", "shared_airframes.json")
        with open(p, encoding="utf-8") as fh:
            before = fh.read()
        subprocess.run([sys.executable, os.path.join("tools", "shared_airframes.py"), STATIONS], cwd=os.path.dirname(HERE),
                       check=True, capture_output=True)
        with open(p, encoding="utf-8") as fh:
            after = fh.read()
        if after != before:
            with open(p, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(before)
        self.assertEqual(after, before, "run tools/shared_airframes.py and build again")


class ApplyTests(unittest.TestCase):
    def test_shared_versions_come_after_the_removals_and_only_for_the_lender(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            for name, doc in (("removals_x.json", {"aircraft": {"test_jet": {"aim-9": [{"store": "usn_aim-9g", "stations": ["W1S1"]}]}}}),
                              ("shared_airframes.json", {"aircraft": {"test_jet": {"aim-9": [
                                  {"store": "usn_aim-9g", "nations": {"US": 0}, "stations": ["W1S1"]},
                                  {"store": "usn_aim-9h", "nations": {"US": 1972}, "stations": ["W1S1"]}]}}})):
                with open(os.path.join(tmp, name), "w", encoding="utf-8") as fh:
                    json.dump(doc, fh)
            old = os.environ.get("ALM2_REFERENCE")
            os.environ["ALM2_REFERENCE"] = tmp
            try:
                stores = {s: {"type": "missile"} for s in ("usn_aim-9b", "usn_aim-9g", "usn_aim-9h")}
                st = [{"id": "W1S1", "families": [{"family": "aim-9", "type": "missile", "versions": ["usn_aim-9b", "usn_aim-9g"],
                                                    "default": "usn_aim-9b", "options": []}]}]
                log = refdata.apply({"name": "test_jet"}, st, stores, set(), lambda s: {"usn_aim-9b": 1956, "usn_aim-9g": 1970, "usn_aim-9h": 1972}[s])
                f = st[0]["families"][0]
                self.assertEqual(f["versions"], ["usn_aim-9b", "usn_aim-9g", "usn_aim-9h"])     # the removed 9G is back, as the lender's
                self.assertEqual(f["version_nations"], [
                    {"store": "usn_aim-9g", "only": True, "nations": [{"nation": "US", "year": 0}]},
                    {"store": "usn_aim-9h", "only": True, "nations": [{"nation": "US", "year": 1972}]}])
                self.assertEqual(len(log["removed"]), 1); self.assertEqual(len(log["shared"]), 2)
                os.environ["ALM2_SHARED"] = "none"
                st[0]["families"][0].update(versions=["usn_aim-9b", "usn_aim-9g"]); st[0]["families"][0].pop("version_nations", None)
                refdata.apply({"name": "test_jet"}, st, stores, set(), lambda s: 1970)
                self.assertEqual(st[0]["families"][0]["versions"], ["usn_aim-9b"])
            finally:
                os.environ.pop("ALM2_SHARED", None)
                if old is None: os.environ.pop("ALM2_REFERENCE", None)
                else: os.environ["ALM2_REFERENCE"] = old


if __name__ == "__main__":
    unittest.main()
