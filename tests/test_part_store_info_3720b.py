"""ALM 3.7.20b (FORMAT.md 16f): alm2/data/part_store_info.json - the sourced designations, masses and per-half sensors of the part
stores the rule finds (labels, family ids, masses, the Su-30SM's receiver / jammer halves, estimates flagged, unknown names = error)."""
import json
import os
import shutil
import tempfile
import unittest

from alm2 import build, config, partstores, scan
from alm2.icons import Icons
from tests import test_special_stores_3720 as S

SM = {"label": "SAP-518SM", "mass_kg": 300.0, "mass_estimated": True, "mass_source": "estimate (sibling 300 kg)",
      "halves": {"L": {"label": "SAP-518SM receiver (RTU 518-LSM1)", "sensors": [], "icon_sensor_types": ["ESM"]},
                 "R": {"label": "SAP-518SM jammer (RTU 518-PSM)", "sensors": [4]}}}
LITENING = {"label": "AN/AAQ-28 LITENING", "mass_kg": 200.0, "mass_estimated": False, "mass_source": "440 lb: af.mil fact sheet"}
APPROVED = {"wp_su-27": ("L005-S Sorbtsiya", 200.0, False), "wp_su-27sm": ("L005-S Sorbtsiya", 200.0, False),
            "wp_su-30m": ("L005-S Sorbtsiya", 200.0, False), "wp_su-30mkk": ("L005-S Sorbtsiya", 200.0, False),
            "wp_su-30sm": ("SAP-518SM", 300.0, True), "wp_su-35s": ("L-265M10 Khibiny-M", 300.0, True),
            "plaaf_j-11": ("K/RKL-609", 200.0, True), "plaaf_j-11a": ("K/RKL-609", 200.0, True),
            "raaf_ea-18g": ("AN/ALQ-99", 431.0, False), "raaf_ea-18g_2026": ("AN/ALQ-249 NGJ-MB", 544.0, False),
            "raaf_fa-18f": ("AN/AAQ-28 LITENING", 200.0, False), "usn_fa-18f": ("AN/AAQ-28 LITENING", 200.0, False),
            "usn_fa-18e": ("AN/AAQ-28 LITENING", 200.0, False), "usn_fa-18c(n)": ("AN/AAS-38A NITE Hawk", 172.5, False)}


def run(sheet, ac, facts, info, icons=None):
    cands, rep = partstores.candidates(ac, sheet, facts, info=info)
    old = partstores.signature
    partstores.signature = lambda *a, **k: "S"
    try:
        return cands, rep, partstores.apply(sheet, ac, {}, icons, cands, rep, None)
    finally:
        partstores.signature = old


def note(sheet):
    return next(n["detail"] for n in sheet["notes"] if n["kind"] == "part_stores")


def opts(sheet):
    return {o["id"]: (st, o) for st in sheet["stations"] for o in st["options"] if o.get("kind") == "part"}


class TableForm(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def load(self, entry, aircraft="t", part="ECM"):
        p = os.path.join(self.tmp, "info%d.json" % len(os.listdir(self.tmp)))
        with open(p, "w", encoding="utf-8") as fh:
            json.dump({"about": "", "aircraft": {aircraft: {part: entry}}}, fh)
        return partstores.load_info(p)

    def test_the_shipped_table(self):
        t = partstores.load_info(os.path.join(config.PKG, "data", "part_store_info.json"))
        self.assertEqual({a: (e["label"], e["mass_kg"], e["mass_estimated"]) for a, p in t.items() for e in p.values()}, APPROVED)
        for a, parts in t.items():
            for p, e in parts.items():
                self.assertTrue(e["mass_source"].strip() and e["mass_kg"] > 0, (a, p))
                self.assertEqual(e["mass_estimated"], e["mass_source"].startswith("ESTIMATE"), (a, p))
        self.assertEqual(t["wp_su-30sm"]["ECM"]["halves"]["L"]["sensors"], [])
        self.assertEqual(t["wp_su-30sm"]["ECM"]["halves"]["R"]["sensors"], [4])
        scanned = os.path.join(config.BUILD, "scan", "aircraft.json")
        if os.path.isfile(scanned):
            with open(scanned, encoding="utf-8") as fh:
                partstores.check_info(t, {a["name"]: a for a in json.load(fh)})

    def test_no_file_no_entries(self):
        self.assertEqual(partstores.load_info(os.path.join(self.tmp, "none.json")), {})

    def test_form_errors(self):
        self.assertEqual(self.load(dict(SM))["t"]["ECM"]["label"], "SAP-518SM")
        for entry, why in ((dict(SM, colour="red"), "unknown key colour"),
                           (dict(LITENING, mass_source=""), "a mass needs mass_source"),
                           (dict(LITENING, mass_estimated="no"), "a mass needs mass_source"),
                           (dict(LITENING, mass_kg=-1), "mass_kg must be a number >= 0"),
                           ({"label": "X", "mass_source": "s"}, "without a mass"),
                           ({"label": ""}, "label must be a text"),
                           (dict(SM, halves={"X": {}}), "halves must be {L: ..., R: ...}"),
                           (dict(SM, halves={"L": {"sensors": "4"}}), "sensors must be a list"),
                           (dict(SM, halves={"L": {"weight": 1}}), "unknown key weight")):
            with self.assertRaises(ValueError) as e:
                self.load(entry)
            self.assertIn(why, str(e.exception))

    def test_names_against_the_scan(self):
        _, ac, _ = S.tips()
        ac = dict(ac, optional_parts=["ECM", "rail"])
        partstores.check_info({"t": {"ECM": SM}}, {"t": ac})
        for table, why in (({"t_none": {"ECM": SM}}, "unknown aircraft t_none"),
                           ({"t": {"Wing": SM}}, "Wing is no optional sub-model"),
                           ({"t": {"ECM": dict(SM, halves={"L": {"sensors": [1]}})}}, "half L lists sensors [1], the part carries [4]"),
                           ({"t": {"ECM": dict(SM, halves={"L": {"sensors": []}, "R": {"sensors": []}})}}, "the two halves carry [] of its sensors [4]")):
            with self.assertRaises(ValueError) as e:
                partstores.check_info(table, {"t": ac})
            self.assertIn(why, str(e.exception))

    def test_the_build_stops_on_an_unknown_aircraft(self):
        old = scan.load, partstores.load_info
        scan.load = lambda: ([{"name": "t"}], {})
        partstores.load_info = lambda path=None: {"t_none": {"ECM": SM}}
        try:
            for call in (lambda: build.run_special({"t"}, verbose=False), lambda: build.run(only={"t"}, verbose=False)):
                with self.assertRaises(ValueError) as e:
                    call()
                self.assertIn("unknown aircraft t_none", str(e.exception))
        finally:
            scan.load, partstores.load_info = old


class Halves(unittest.TestCase):
    """The Su-30SM: one sub-model, the left pod the receiver (no sensor), the right one the jammer (sensor 4); one family."""

    def setUp(self):
        self.sheet, self.ac, self.facts = S.tips()
        self.sheet["presets"].append(S.preset("Right", [("W2S2", "2.2:r73")], [], ""))     # only the receiver pod is free
        self.cands, self.rep, self.out = run(self.sheet, self.ac, self.facts, {"t": {"ECM": SM}}, Icons({}))

    def test_options(self):
        o = opts(self.sheet)
        self.assertEqual([(i, p["part"]["label"], p["part"]["sensors"], p["part"]["mass_kg"], p["part"]["mass_estimated"], p["part"]["icon"],
                           p["part"]["mirror"], p["family"]) for i, (_, p) in sorted(o.items())],
                         [("part:ECM#L", "SAP-518SM receiver (RTU 518-LSM1)", [], 300.0, True, "pod_elint_3", "part:ECM#R", "part:sap-518sm"),
                          ("part:ECM#R", "SAP-518SM jammer (RTU 518-PSM)", [4], 300.0, True, "pod_jamming_3", "part:ECM#L", "part:sap-518sm")])
        self.assertEqual(list(o["part:ECM#L"][1]["part"]),
                         ["submodel", "label", "sensors", "mass_kg", "mass_source", "mass_estimated", "icon", "mirror", "half"])
        self.assertEqual([[f["name"] for f in st["families"] if f.get("type") == "part"] for st, _ in o.values()], [["SAP-518SM"], ["SAP-518SM"]])
        fam = next(f for f in self.sheet["families"] if f["id"] == "part:sap-518sm")
        self.assertEqual([(v["store"], v["label"], v["unit_mass_kg"], v["icon"]) for v in fam["versions"]],
                         [("part:ECM#R", "SAP-518SM jammer (RTU 518-PSM)", 300.0, "pod_jamming_3"),
                          ("part:ECM#L", "SAP-518SM receiver (RTU 518-LSM1)", 300.0, "pod_elint_3")])
        self.assertEqual(self.sheet["part_stores"]["sensors"], [4])
        self.assertIn("ECM#L on W2S1 (SAP-518SM receiver (RTU 518-LSM1), 300 kg), ECM#R on W2S2 (SAP-518SM jammer (RTU 518-PSM), "
                      "sensor 4, 300 kg)", note(self.sheet))

    def test_the_jammer_goes_with_its_own_pod(self):
        # Long: both pods, jammer on (as stock); Right: only the receiver pod can be shown - stock keeps the jammer, the rule not
        got = sorted((d["loadout"], d["kind"]) for d in self.out["stock_differs"])
        self.assertIn(("Right", "sensor_kept_without_part"), got)
        self.assertNotIn(("Long", "sensor_kept_without_part"), got)
        self.assertNotIn(("Long", "sensor_removed_with_part"), got)
        self.assertEqual([d["detail"] for d in self.out["stock_differs"] if d["kind"] == "mass_differs"],
                         ["stock AdditionalMass 0 kg, the picks give 600 kg", "stock AdditionalMass 0 kg, the picks give 300 kg",
                          "stock AdditionalMass 0 kg, the picks give 300 kg"])
        self.assertEqual(self.sheet["part_stores"]["presets_reproduced"], 0)
        self.assertEqual([a["family_label"] for a in self.out["applied"]], ["SAP-518SM", "SAP-518SM"])

    def test_without_an_entry_nothing_changes(self):
        sheet, ac, facts = S.tips()
        run(sheet, ac, facts, {}, Icons({}))
        o = opts(sheet)
        self.assertEqual([(p["part"]["label"], p["part"]["sensors"], p["part"]["mass_kg"], "mass_source" in p["part"]) for _, p in o.values()],
                         [("L004", [4], 0.0, False), ("L004", [4], 0.0, False)])


class WholePod(unittest.TestCase):
    def make(self, info):
        s, ac, facts = S.WholeParts.make(None, "hidden_when", "visible")
        return s, run(s, ac, facts, info, Icons({}))

    def test_label_and_mass(self):
        s, (cands, rep, out) = self.make({"t": {"Pod": LITENING}})
        st, o = opts(s)["part:Pod"]
        self.assertEqual((o["family"], o["part"]["label"], o["part"]["mass_kg"], o["part"]["mass_source"], o["part"]["mass_estimated"], o["part"]["icon"]),
                         ("part:an/aaq-28-litening", "AN/AAQ-28 LITENING", 200.0, "440 lb: af.mil fact sheet", False, "pod_targeting_basic_3"))
        self.assertNotIn("half", o["part"])
        self.assertEqual(st["families"][0]["name"], "AN/AAQ-28 LITENING")
        fam = next(f for f in s["families"] if f["id"] == "part:an/aaq-28-litening")
        self.assertEqual([(v["label"], v["unit_mass_kg"]) for v in fam["versions"]], [("AN/AAQ-28 LITENING", 200.0)])
        self.assertEqual(st["families"][0]["counts"][0]["rack_mass_kg"], 0.0)                      # the pod is no rack
        self.assertEqual(s["part_stores"]["presets_reproduced"], 1)                                # Strike picks it: stock adds no mass
        self.assertEqual([(d["loadout"], d["kind"], d["part"]) for d in out["stock_differs"] if d["kind"] == "mass_differs"],
                         [("Strike", "mass_differs", "Pod")])
        self.assertIn("(AN/AAQ-28 LITENING, sensor 5, 200 kg, with Pod_glass)", note(s))

    def test_an_entry_makes_no_part_store(self):
        s, (cands, rep, out) = self.make({"t": {"Door": {"label": "A door"}, "Pod": LITENING}})
        self.assertEqual([c["submodel"] for c in cands], ["Pod"])
        self.assertEqual(rep["info_not_applied"], [{"part": "Door", "reason": "no part store of this sheet (an entry makes none)"}])
        self.assertNotIn("part:Door", opts(s))


class GeneratedSheets(unittest.TestCase):
    def test_the_sheets_carry_the_table(self):
        table = partstores.load_info()
        folder = os.path.join(config.BUILD, "stations")
        names = [a for a in table if os.path.isfile(os.path.join(folder, a + ".json"))]
        if not names:
            self.skipTest("no sheet of the table in build/stations")
        for a in names:
            with open(os.path.join(folder, a + ".json"), encoding="utf-8") as fh:
                s = json.load(fh)
            for p, e in table[a].items():
                mine = [(st, o) for st in s["stations"] for o in st["options"] if o.get("kind") == "part" and o["part"]["submodel"] == p]
                self.assertTrue(mine, (a, p))
                for st, o in mine:
                    h = (e.get("halves") or {}).get(o["part"].get("half", ""), {})
                    self.assertEqual((o["part"]["label"], o["part"]["mass_kg"], o["part"]["mass_source"], o["part"]["mass_estimated"], o["family"]),
                                     (h.get("label", e["label"]), h.get("mass_kg", e["mass_kg"]), e["mass_source"], e["mass_estimated"],
                                      partstores.family_id(e["label"])), (a, p))
                    self.assertEqual(next(f["name"] for f in st["families"] if f["family"] == o["family"]), e["label"], (a, p))
                    if "sensors" in h:
                        self.assertEqual(o["part"]["sensors"], h["sensors"], (a, p))
                    fam = next(f for f in s["families"] if f["id"] == o["family"])
                    self.assertEqual(next(v["unit_mass_kg"] for v in fam["versions"] if v["store"] == o["id"]), o["part"]["mass_kg"], (a, p))
                self.assertEqual(s["part_stores"]["sensors"], sorted({i for _, o in mine for i in o["part"]["sensors"]}), a)
        for a in ("ch_sa-319", "fr_sa-319", "usn_ea-6b", "spa_md500"):                            # not in the table
            p = os.path.join(folder, a + ".json")
            if os.path.isfile(p):
                with open(p, encoding="utf-8") as fh:
                    self.assertNotIn('"mass_source"', fh.read(), a)


if __name__ == "__main__":
    unittest.main()
