"""ALM 3.7.20c (FORMAT.md 17): rule D - stores a sourced research table clears for a station, added as ordinary options
(alm2/addopts.py, alm2/data/added_options.json; AN/ALQ-167 on 8 sheets)."""
import copy
import json
import os
import shutil
import tempfile
import unittest

from alm2 import addopts, build, config, partstores
from tests import test_special_stores_3719 as T

opt, station, preset, entry, fam = T.opt, T.station, T.preset, T.entry, T.fam
ROW = {"store": "AN/ALQ-167(V) ECM pod", "family": "pod167", "kind": "pod", "count": 1, "rack": "BRU-32", "mass_each_kg": None,
       "rack_mass_kg": None, "operator_scope": "test", "status": "inferred", "source": "https://example.invalid/a", "language": "en",
       "quote": "", "translation": "", "note": "", "source_kind": "secondary"}


def sheet3():
    """W1S1 (left: a bomb) / W1S2 (right: a missile and a generated count entry), W2S1 (a Sparrow, shared with W1S1); part P is shown
    by any store of W1S1 and the missile of W1S2 cuts it (contact row of the bomb)."""
    b1, m2, s3 = opt(1, 1, "bomb"), opt(1, 2, "aim"), opt(2, 1, "sparrow")
    A = dict(station("W1S1", 1, 1, -2.0, [b1], "W1S2", 1), families=[fam(b1)])
    gen = {"count": 1, "offered": True, "option": "", "parts_option": "", "source": "station_point", "system": 1, "station": 2,
           "clears": [], "parts": [], "rack_label": "", "rack_mass_kg": 0.0}
    B = dict(station("W1S2", 1, 2, 2.0, [m2], "W1S1", 2), families=[fam(m2), {"family": "mk", "options": [], "counts": [gen]}])
    C = dict(station("W2S1", 2, 1, -2.0, [s3], "", 3), families=[fam(s3)])
    C["pos_m"] = [-2.0, -0.9, 0.0]
    rule = {"name": "P", "mode": "shown_when", "default": "hidden", "hidden_when": [], "basis": "", "exact": True, "differs": [],
            "shown_when": [{"station": "W1S1", "option": "", "group": "*", "rack": "", "member": ""}], "default_hidden": True, "show_with": []}
    sheet = {"aircraft": "t", "stations_hash": "0123456789abcdef", "stations": [A, B, C], "parts": [rule],
             "presets": [preset("Default", [("W1S1", b1["id"]), ("W1S2", m2["id"])])],
             "conflicts": [{"a": "W1S1", "a_option": b1["id"], "b": "W1S2", "b_option": m2["id"], "kind": "part", "part": "P", "island": "",
                            "distance_m": 0.0, "depth_m": 0.0, "in_stock": [], "a_store": "", "b_store": "", "enforce": True, "override": ""}],
             "families": [{"id": "aim"}, {"id": "bomb"}, {"id": "sparrow"}], "geometry": {"airframe": []}, "notes": [], "layout": {"row": []}}
    return sheet


def result(**kw):
    """A measured result of one option `1.1:pod167` on W1S1 (what `alm2 addopts` writes), overridable per key."""
    o = dict(opt(1, 1, "pod167", "pod"), year=1982, year_source="research", loadouts=[], family="pod167")
    ent = {"attachments": [], "clears": [], "container": "", "count": 1, "geometry": {"status": "ok", "airframe": "ok", "gear_m": -999.0,
           "gap_m": 0.002, "self_m": -999.0, "tried": 1, "failed": []}, "group": "", "in_memory": False, "mount": "group", "offered": True,
           "option": o["id"], "parts": ["P"], "parts_option": o["id"], "positions": [], "rack": "", "rack_label": "", "rack_mass_kg": 0.0,
           "rack_own": False, "ready": [{"store": "pod167", "value": "pod167"}], "source": "stock", "source_group": "", "station": 1,
           "stock_options": [o["id"]], "system": 1, "unit_offset": [0.0, 0.0, 0.0], "unit_positions": [], "unit_rotations": []}
    x = {"station": "W1S1", "row": ROW, "option": o, "entry": ent,
         "station_family": {"family": "pod167", "name": "POD167", "type": "container", "stepper": False, "default": "pod167",
                            "versions": ["pod167"], "options": [o["id"]], "cap": 1, "counts": []},
         "sheet_family": {"id": "pod167", "designation": "", "type": "container", "tables": [], "versions": [
             {"store": "pod167", "label": "POD167", "type": "container", "year": 1982, "year_source": "research", "unit_mass_kg": 200.0,
              "icon": "pod_jamming_3", "layer": "workshop:1"}], "category": "Pod"},
         "arrangement": {"source": "station_point", "member": "1.1", "group": "", "rejected": []},
         "geometry": {"station": "W1S1", "option": o["id"], "store": "pod167", "status": "ok", "clearance_m": -999.0, "depth_m": 0.0,
                      "gap_m": 0.002, "direction": "", "carrier_part": "P", "gear_m": -999.0, "ground_m": 0.9, "group_m": -999.0,
                      "context": "", "instances": 1, "override": ""},
         "conflicts": [{"a": "W1S1", "a_option": o["id"], "b": "W1S2", "b_option": "1.2:aim", "kind": "overlap", "distance_m": 0.0,
                        "depth_m": 0.05, "in_stock": [], "a_store": "pod167", "b_store": "aim", "enforce": True, "override": ""}],
         "entry_clears": [{"station": "W1S2", "family": "mk", "count": 1}], "islands": {}, "contacts": []}
    x.update(kw)
    return {"options": [x], "skipped": []}


TABLE = {"t": {"stations": {"W1S1": {"cleared": [ROW]}}}}


class Table(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def load(self, rows_, station_="W1S1"):
        p = os.path.join(self.tmp, "t%d.json" % len(os.listdir(self.tmp)))
        with open(p, "w", encoding="utf-8") as fh:
            json.dump({"about": "", "aircraft": {"t": {"stations": {station_: {"cleared": rows_}}}}}, fh)
        return addopts.load_table(p)

    def test_the_shipped_table(self):
        t = addopts.load_table(os.path.join(config.PKG, "data", "added_options.json"))
        rows_ = [(a, sid, r) for a, e in t.items() for sid, sc in e["stations"].items() for r in sc["cleared"]]
        self.assertEqual((len(t), len(rows_)), (9, 20))                   # 3.7.20d: + EA-6B W1S1 (NARA, 1982)
        self.assertEqual({r["family"] for _, _, r in rows_}, {"usn_alq-167"})
        self.assertEqual({r["status"] for _, _, r in rows_}, {"sourced", "inferred"})
        self.assertTrue(all(r["source"].strip() and r["count"] == 1 for _, _, r in rows_))
        self.assertEqual(sorted((a, sid) for a, sid, _ in rows_ if a in ("usn_f-14b", "rn_sea_lynx_has3")),
                         [("rn_sea_lynx_has3", "W1S5"), ("usn_f-14b", "W2S1"), ("usn_f-14b", "W2S2"), ("usn_f-14b", "W2S3"), ("usn_f-14b", "W2S4")])
        scanned = os.path.join(config.BUILD, "scan", "aircraft.json")
        if os.path.isfile(scanned):
            from alm2 import scan
            aircraft, stores = scan.load()
            addopts.check_table(t, {a["name"]: a for a in aircraft}, stores)

    def test_form_errors(self):
        self.assertEqual(self.load([ROW])["t"]["stations"]["W1S1"]["cleared"][0]["family"], "pod167")
        for rows_, why in (([dict(ROW, colour="blue")], "unknown key colour"), ([dict(ROW, count=2)], "count must be 1"),
                           ([dict(ROW, source="")], "needs its source and status"), ([dict(ROW, family="")], "family (the store file) missing"),
                           ([ROW, ROW], "pod167 twice on one station"), ([], "no cleared row")):
            with self.assertRaises(ValueError) as e:
                self.load(rows_)
            self.assertIn(why, str(e.exception))
        self.assertEqual(addopts.load_table(os.path.join(self.tmp, "none.json")), {})

    def test_names(self):
        addopts.check_table(TABLE, {"t": {}}, {"pod167": {}})
        for table, why in (({"t_none": TABLE["t"]}, "unknown aircraft t_none"), (TABLE, "pod167 is no store file")):
            with self.assertRaises(ValueError) as e:
                addopts.check_table(table, {"t": {}}, {} if table is TABLE else {"pod167": {}})
            self.assertIn(why, str(e.exception))
        with self.assertRaises(ValueError) as e:
            addopts.rows("t", sheet3(), {"t": {"stations": {"W9S9": {"cleared": [ROW]}}}})
        self.assertIn("t has no station W9S9", str(e.exception))
        self.assertEqual([s for s, _ in addopts.rows("t", sheet3(), {"t": {"stations": {"W2S1": {"cleared": [ROW]}, "W1S1": {"cleared": [ROW]}}}})],
                         ["W1S1", "W2S1"])

    def test_the_member_that_carries_bombs(self):
        aa, bomb, tank = dict(opt(1, 3, "aim7"), loadouts=["A", "B"]), dict(opt(1, 13, "mk84"), loadouts=["S"]), opt(1, 13, "tank", "tank")
        bomb["variants"][0]["type"] = "bomb"
        st = station("W1S3", 1, 3, -3.0, [aa, bomb, tank])
        st["members"] = [{"system": 1, "station": 3}, {"system": 1, "station": 13}]
        self.assertEqual(addopts.member_for(st), {"system": 1, "station": 13})
        st["options"] = st["options"][:2]
        self.assertEqual(addopts.member_for(st), {"system": 1, "station": 3})              # nothing carried: the first member

    def test_stock_text_only(self):
        a = {"mount": "group", "container": "", "in_memory": False, "group": "", "unit_positions": []}
        self.assertTrue(addopts.expressible(a))                                            # the station point
        self.assertTrue(addopts.expressible(dict(a, group="HARM", unit_positions=[[0, -0.0005, 0]])))     # a whole one-position group
        self.assertFalse(addopts.expressible(dict(a, in_memory=True, unit_positions=[[0, 1, 0]])))         # a subset: in memory
        self.assertFalse(addopts.expressible(dict(a, mount="container", container="ter")))


class Apply(unittest.TestCase):
    def run_rule(self, sheet, res, table=TABLE, shared=None):
        old = build.load_shared_stations
        build.load_shared_stations = lambda path=None: {"t": shared} if shared else {}
        try:
            return addopts.apply(sheet, {"name": "t"}, {}, res, table)
        finally:
            build.load_shared_stations = old

    def test_an_ordinary_option(self):
        s = sheet3()
        rep = self.run_rule(s, result())
        A, B, C = s["stations"]
        self.assertEqual([o["id"] for o in A["options"]], ["empty", "1.1:pod167", "1.1:bomb"])         # a pod before the weapons
        self.assertEqual([f["family"] for f in A["families"]], ["pod167", "bomb"])
        e = A["families"][0]["counts"][0]
        self.assertEqual(list(e)[-1], "carriage")
        self.assertEqual((e["carriage"], e["source"], e["option"], e["stock_options"]), ("pylon", "stock", "1.1:pod167", ["1.1:pod167"]))
        self.assertEqual(e["clears"], [{"station": "W1S2", "option": "1.2:aim", "family": "", "count": 0}])
        self.assertEqual(B["families"][0]["counts"][0]["clears"], [{"station": "W1S1", "option": "1.1:pod167", "family": "", "count": 0}])
        self.assertEqual(B["families"][1]["counts"][0]["clears"], [{"station": "W1S1", "option": "1.1:pod167", "family": "", "count": 0}])
        self.assertEqual([f["id"] for f in s["families"]], ["aim", "bomb", "pod167", "sparrow"])
        self.assertEqual([r["option"] for r in s["geometry"]["airframe"]], ["1.1:pod167"])
        self.assertEqual([(c["a_option"], c["b_option"], c["kind"]) for c in s["conflicts"]][1:], [("1.1:pod167", "1.2:aim", "overlap")])
        self.assertEqual((s["notes"][-1]["kind"], s["notes"][-1]["station"]), ("added_options", "W1S1"))
        self.assertIn("https://example.invalid/a", s["notes"][-1]["detail"])
        self.assertEqual([(a["station"], a["option"], a["row_status"]) for a in rep["added"]], [("W1S1", "1.1:pod167", "inferred")])
        self.assertEqual(s["stations_hash"], "0123456789abcdef")              # build rehashes (special_stores)
        self.assertEqual(s["layout"], {"row": []})

    def test_the_part_its_station_shows(self):
        # the missile of W1S2 cuts part P, which every store of W1S1 shows: the new pod gets the same contact row as the bomb
        s = sheet3()
        self.run_rule(s, result(conflicts=[], entry_clears=[]))
        rows_ = [(c["a"], c["a_option"], c["b"], c["b_option"], c["kind"], c["part"], c["enforce"]) for c in s["conflicts"]]
        self.assertEqual(rows_, [("W1S1", "1.1:bomb", "W1S2", "1.2:aim", "part", "P", True),
                                 ("W1S1", "1.1:pod167", "W1S2", "1.2:aim", "part", "P", True)])

    def test_shared_stations(self):
        s = sheet3()
        self.run_rule(s, result(conflicts=[], entry_clears=[]), shared=[["W1S1", "W2S1"]])
        row = [c for c in s["conflicts"] if c["kind"] == "shared_station"]
        self.assertEqual([(c["a"], c["a_option"], c["b"], c["b_option"], c["enforce"]) for c in row], [("W1S1", "1.1:pod167", "W2S1", "2.1:sparrow", True)])
        e = s["stations"][0]["families"][0]["counts"][0]
        self.assertIn({"station": "W2S1", "option": "2.1:sparrow", "family": "", "count": 0}, e["clears"])
        self.assertIn({"station": "W1S1", "option": "1.1:pod167", "family": "", "count": 0}, s["stations"][2]["families"][0]["counts"][0]["clears"])
        s = sheet3()                                                          # a stock loadout carries both stations: no rows
        s["presets"].append(preset("Both", [("W1S1", "1.1:bomb"), ("W2S1", "2.1:sparrow")]))
        self.run_rule(s, result(conflicts=[], entry_clears=[]), shared=[["W1S1", "W2S1"]])
        self.assertFalse([c for c in s["conflicts"] if c["kind"] == "shared_station"])

    def test_pallet_islands(self):
        # F-14 rule (split.add_blocks): a store near an island blocks every option of the island's station, both ways with clears
        from alm2 import split
        old = split.spec
        split.spec = lambda n: ("Pal",) if n == "t" else old(n)
        try:
            s = sheet3()
            res = result(conflicts=[], entry_clears=[], island_near=[{"station": "W1S2", "option": "1.2:aim", "distance_m": 0.01}],
                         islands={"Pal#2.1": 0.02, "Pal#1.1": 0.004})
            self.run_rule(s, res)
        finally:
            split.spec = old
        rows_ = sorted((c["a"], c["a_option"], c["b"], c["b_option"], c["kind"], c["island"], c["distance_m"]) for c in s["conflicts"] if c.get("island"))
        self.assertEqual(rows_, [("W1S1", "1.1:pod167", "W1S2", "1.2:aim", "part", "W1S1", 0.01),       # the missile near the pod's own island
                                 ("W1S1", "1.1:pod167", "W2S1", "2.1:sparrow", "part", "W2S1", 0.02)])  # the pod near W2S1's island
        e = s["stations"][0]["families"][0]["counts"][0]
        self.assertEqual(e["clears"], [{"station": "W1S2", "option": "1.2:aim", "family": "", "count": 0},
                                       {"station": "W2S1", "option": "2.1:sparrow", "family": "", "count": 0}])
        self.assertIn({"station": "W1S1", "option": "1.1:pod167", "family": "", "count": 0}, s["stations"][2]["families"][0]["counts"][0]["clears"])

    def test_nothing_without_a_result_of_this_sheet(self):
        s = sheet3()
        before = copy.deepcopy(s)
        self.assertIsNone(addopts.apply(s, {"name": "other"}, {}, result(), TABLE))          # no row for this aircraft
        rep = self.run_rule(s, {"options": [], "skipped": [], "error": "boom"})
        self.assertEqual((rep["added"], rep["not_measured"]), ([], True))
        self.assertEqual(s, before)
        rep = self.run_rule(s, {"options": [], "skipped": [{"station": "W1S1", "store": "pod167", "reason": "the station offers it already (stock option)"}]})
        self.assertEqual((rep["added"], rep["skipped"][0]["reason"]), ([], "the station offers it already (stock option)"))
        self.assertEqual(s, before)


class BuildSide(unittest.TestCase):
    def test_special_stores_adds_rehashes_and_brings_over(self):
        sheet, ac = T.lsheet()
        for w in ac["weapon_systems"]:                                          # the launchers far from their mains: no fold
            w.setdefault("groups", [])
            for st in w["stations"]:
                if st["index"] in (11, 12):
                    st["position"][1] -= 0.61 / config.UNIT_M
        sheet.update(stations_hash="0123456789abcdef", layout={"row": ["kept"]})
        res = result(station="W2S1", option=dict(opt(2, 1, "pod167", "pod"), family="pod167"), conflicts=[], entry_clears=[])
        res["options"][0]["entry"].update(option="2.1:pod167", parts_option="2.1:pod167", stock_options=["2.1:pod167"], system=2, station=1)
        res["options"][0]["geometry"].update(station="W2S1", option="2.1:pod167")
        old = addopts.apply
        addopts.apply = lambda sh, a, st_, res_=None, table=None: old(sh, a, st_, res, {"t": {"stations": {"W2S1": {"cleared": [ROW]}}}})
        try:
            pre = copy.deepcopy(sheet)
            build.special_stores(sheet, ac, T.STORES, None, {"model": "ok", "near": {}, "part_touch": []})
            self.assertEqual([o["id"] for o in sheet["stations"][0]["options"]], ["empty", "2.1:pod167", "2.1:bomb"])
            self.assertNotEqual(sheet["stations_hash"], pre["stations_hash"])
            self.assertEqual(sheet["stations_hash"], build.stations_hash(ac, sheet["stations"]))
            self.assertEqual(sheet["brought_over_from"], ["0123456789abcdef"])
            self.assertEqual(sheet["layout"], {"row": ["kept"]})                 # rule D alone keeps the stations' grouping
            self.assertEqual((build.merge_sheets["t"], build.special_sheets["t"]), (pre, pre))
            self.assertEqual(build.added_reports["t"]["added"][0]["option"], "2.1:pod167")
        finally:
            addopts.apply = old
            for d in (build.merge_sheets, build.special_sheets, build.part_reports, build.launcher_reports, build.added_reports):
                d.pop("t", None)

    def test_a_sheet_the_rule_changed_needs_its_sheet_before(self):
        s = sheet3()
        s["notes"].append({"kind": "added_options", "station": "W1S1", "loadout": "", "detail": ""})
        tmp = tempfile.mkdtemp()
        old = config.BUILD
        try:
            config.BUILD = tmp
            build.write_sheet(dict(s, aircraft="t_d"))
            self.assertIsNone(partstores.pre_rule_sheet("t_d"))
        finally:
            config.BUILD = old
            shutil.rmtree(tmp, ignore_errors=True)


class GeneratedSheets(unittest.TestCase):
    def test_the_sheets_carry_the_table(self):
        folder = os.path.join(config.BUILD, "stations")
        table = addopts.load_table()
        names = [a for a in table if os.path.isfile(os.path.join(folder, a + ".json"))]
        if not names:
            self.skipTest("no sheet of the table in build/stations")
        n_added = 0
        for a in names:
            with open(os.path.join(folder, a + ".json"), encoding="utf-8") as fh:
                s = json.load(fh)
            note = [x for x in s["notes"] if x["kind"] == "added_options"]
            if not note:
                self.skipTest("%s: rule D not applied in build/stations yet" % a)
            by = {st["id"]: st for st in s["stations"]}
            rows_af = {(r["station"], r["option"]): r for r in s["geometry"]["airframe"]}
            fams = {f["id"]: f for f in s["families"]}
            for sid, sc in table[a]["stations"].items():
                for r in sc["cleared"]:
                    mine = [o for o in by[sid]["options"][1:] if any(v["store"] == r["family"] for v in o["variants"])]
                    self.assertEqual(len(mine), 1, (a, sid))
                    o = mine[0]
                    if not o["loadouts"]:                                          # added by rule D (else: the stock option)
                        n_added += 1
                        self.assertIn(o["id"], note[0]["detail"], (a, sid))
                        self.assertEqual(o["value"].split("|")[0], r["family"], (a, sid))
                        f = next(f for f in by[sid]["families"] if o["id"] in f["options"])
                        e = f["counts"][0]
                        self.assertEqual((len(f["counts"]), e["source"], e["option"], e["offered"]), (1, "stock", o["id"], True), (a, sid))
                        self.assertEqual(e["geometry"]["status"], rows_af[(sid, o["id"])]["status"], (a, sid))
                        self.assertIn(o["family"], fams, (a, sid))
            with open(os.path.join(config.BUILD, "stations_special", a + ".json"), encoding="utf-8") as fh:
                pre = json.load(fh)
            # a sheet the 3.7.19 plugin table covers (EA-6B) names the hash 3.7.19 shipped; its 3.7.18 hash stays in that table
            want = [build.SHIPPED_3719[a]] if a in build.BROUGHT_OVER_BY_PLUGIN else (pre.get("brought_over_from") or [pre["stations_hash"]])
            self.assertEqual(s.get("brought_over_from"), want, a)
        self.assertEqual(n_added, 19)


if __name__ == "__main__":
    unittest.main()
