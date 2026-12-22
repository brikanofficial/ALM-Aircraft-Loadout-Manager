"""2026-12-12 (Brikan, B-52G cards: "ALM's HSAB for x1-6", "Build the I-beam", "Correct them"; FORMAT.md 3n): the base game's B-52G wing
pylon part ("Pylons", mesh usaf_b-52g_hsab) is a stub pylon and an HSAB beam in one mesh. ALM hides that wing's beam where its own rack
replaces it - Mk 84 x1-6 on ALM's HSAB, M117 / Mk 82 x10-12 on ALM's 12-place I-beam - and corrects two typos of the stock M117 points
in its own count tables (alm2/data/group_fixes.json, alm2/data/beam_swaps.json)."""
import json
import os
import unittest

from alm2 import beamswap, charts, config, counts, rackrules, scan, split

AC = "usaf_b-52g"


def _sheet(name):
    p = scan.step_sheet_path(name)
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def _group(ac, name):
    return next(g for w in ac["weapon_systems"] for g in (w.get("groups") or []) if g["name"] == name)


class GroupFixTests(unittest.TestCase):
    def test_load_corrects_the_m117_points(self):
        aircraft, _ = scan.load()
        g = _group(next(a for a in aircraft if a["name"] == AC), "M117_Pylon")
        self.assertTrue(g.get("fixed"))
        self.assertEqual(g["positions"][5], [0.0081, 0.0008, -0.0462])
        self.assertEqual(g["game_positions"][5], [0.0081, -0.0008, -0.0462])        # the file's own value is kept
        self.assertEqual(len(g["rotations"]), 9)
        self.assertEqual([r[2] for r in g["rotations"]], [0, 0, 0, 45, 45, 45, -45, -45, -45])
        self.assertEqual(len(g["game_rotations"]), 8)

    def test_other_aircraft_untouched(self):
        aircraft, _ = scan.load()
        d = next(a for a in aircraft if a["name"] == "usaf_b-52d")
        self.assertFalse(any(g.get("fixed") for w in d["weapon_systems"] for g in (w.get("groups") or [])))

    def test_fixed_group_is_written_in_memory(self):
        w = {"groups": [{"name": "G", "positions": [[0, 0, 0], [1, 0, 0]], "rotations": [[0, 0, 0], [0, 0, 5]], "offset": None,
                         "fixed": True}]}
        a = counts.group_arrangement(w, "G", [0, 1], "stock_group", True)
        self.assertTrue(a["in_memory"])
        self.assertEqual(a["group"], "")
        self.assertEqual(a["unit_rotations"][1], [0.0, 0.0, 5.0])


class BeamRuleTests(unittest.TestCase):
    def test_rule(self):
        r = beamswap.rule(AC)
        self.assertEqual((r["part"], r["top"]), ("Pylons", 0.005))
        self.assertIn("alm_rk_b52_ibeam", r["racks"])
        self.assertEqual(r["rack_first"], {"mk-84": "alm_rk_b52_hsab"})
        self.assertIsNone(beamswap.rule("usaf_b-52d"))

    def test_split_parts(self):
        import numpy as np
        # two islands: a pylon box (top 0.5 m) and a beam box (top 0.1 m) on the left of the centerline
        def box(y0, y1, x0=-1.0):
            return np.array([[[x0, y0, 0], [x0 + 0.2, y0, 0], [x0, y1, 0]], [[x0, y1, 0], [x0 + 0.2, y1, 0], [x0 + 0.2, y0, 0]]])
        parts = [{"name": "Pylons", "cls": "body", "optional": True, "tris": np.concatenate([box(0.3, 0.5), box(-0.2, 0.1)])},
                 {"name": "Wing", "cls": "body", "optional": False, "tris": box(1.0, 2.0)}]
        out = beamswap.split_parts(parts, {"part": "Pylons", "top": 0.2 / config.UNIT_M})
        names = [p["name"] for p in out]
        self.assertEqual(names, ["Pylons", "Pylons:beam", "Wing"])
        self.assertEqual((len(out[0]["tris"]), len(out[1]["tris"])), (2, 2))
        self.assertTrue(out[1]["optional"])

    def test_signature_element(self):
        self.assertTrue(beamswap.signature_element(AC))
        self.assertEqual(beamswap.signature_element("usaf_b-52d"), [])

    def test_side_mesh_record_counts_the_beam(self):
        from alm2 import layers as layers_mod, mesh
        aircraft, _ = scan.load()
        ac = next(a for a in aircraft if a["name"] == AC)
        rec = split.side_mesh_record(mesh.Models(layers_mod.open_layers()), ac, "Pylons")
        self.assertNotIn("error", rec)
        self.assertEqual(rec["beam"], {"top": 0.005})
        h = {x["side"]: x for x in rec["lods"][0]["halves"]}
        self.assertEqual((h["L"]["pieces"], h["L"]["beam_pieces"], h["R"]["beam_pieces"]), (30, 28, 28))
        self.assertAlmostEqual(h["L"]["pylon_bottom"] * config.UNIT_M, -0.0071 * config.UNIT_M + 0.27, delta=0.03)

    def test_split_block_carries_the_beam(self):
        sheet = {"parts": [{"name": "Pylons", "mode": "shown_when", "default": "hidden", "shown_when": [
                     {"station": "W2S1", "option": "", "group": "*", "rack": "", "member": ""},
                     {"station": "W2S2", "option": "", "group": "*", "rack": "", "member": ""}], "hidden_when": []}],
                 "stations": [{"id": "W2S1", "side": "L", "bay": False}, {"id": "W2S2", "side": "R", "bay": False}], "notes": [],
                 "parts_check": {}}
        half = lambda sd: {"side": sd, "centre": [0, 0, 0], "size": [1, 1, 1], "triangles": 10, "pieces": 3, "beam_pieces": 2,
                           "pylon_bottom": -0.003}
        facts = {"side_split": [{"part": "Pylons"}],
                 "side_split_mesh": [{"part": "Pylons", "mesh": "m", "resource": "r", "readable": True, "donor": None, "beam": {"top": 0.005},
                                      "lods": [{"lod": 0, "mesh": "m", "triangles": 20, "halves": [half("L"), half("R")]}]}]}
        rep = {"side_split": [{"part": "Pylons", "sides": [{"side": "L", "stations": ["W2S1"], "not_carried": [], "other_side_touching": []},
                                                           {"side": "R", "stations": ["W2S2"], "not_carried": [], "other_side_touching": []}]}]}
        from alm2 import build
        build._side_split_into_sheet(sheet, facts, rep)
        sp = sheet["parts"][0].get("split")
        self.assertIsNotNone(sp, sheet["notes"])
        self.assertEqual(sp["beam"], {"top": 0.005})
        self.assertEqual([h["beam_pieces"] for h in sp["lods"][0]["halves"]], [2, 2])


class ResearchTests(unittest.TestCase):
    def test_ibeam_research_and_chart_text(self):
        rr = rackrules.load()
        self.assertEqual(rr["racks"]["US_IBEAM2MER"]["capacity"], 12)
        for sid in ("W2S1", "W2S2"):
            self.assertEqual(rr["aircraft"][AC]["pylons"][sid]["racks"], ["US_HSAB", "US_IBEAM2MER"])
        self.assertEqual(charts.rack_id("I-beam + 2 MER-10", rr["racks"]), "US_IBEAM2MER")

    def test_payload_rack(self):
        from alm2 import almracks
        rec = almracks.records().get("alm_rk_b52_ibeam")
        self.assertIsNotNone(rec)
        self.assertEqual(len(rec["attachments"]), 12)
        self.assertEqual(almracks.by_rack_id().get("US_IBEAM2MER"), "alm_rk_b52_ibeam")


class SolverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from alm2 import geo, layers as layers_mod, mesh
        cls.aircraft, cls.stores = scan.load()
        cls.base = counts.base_rack_records(cls.stores)
        cls.models = mesh.Models(layers_mod.open_layers())
        cls.lib = geo.StoreLibrary(cls.models, cls.stores, config.SAMPLE_M)
        sheet = _sheet(AC)
        cls.S = None if sheet is None else counts.Solver(cls.models, cls.lib, next(a for a in cls.aircraft if a["name"] == AC), sheet,
                                                         cls.stores, cls.base)
        cls._res = {}

    def solve(self, sid, fid):
        if self.S is None:
            self.skipTest("no step sheet for " + AC)
        if (sid, fid) not in self._res:
            st = self.S.by_id[sid]
            fam = next(f for f in st["families"] if f["family"] == fid)
            res = self.S.solve(st, fam)
            ents = res if isinstance(res, list) else res.get("counts", res)
            self._res[(sid, fid)] = {e["count"]: dict(e.get("_arr") or {}, offered=e["offered"]) for e in ents}
        return self._res[(sid, fid)]

    def test_solver_parts_split_the_beam(self):
        if self.S is None:
            self.skipTest("no step sheet")
        names = [p["name"] for p in self.S.parts if p["name"].startswith("Pylons")]
        self.assertEqual(sorted(names), ["Pylons", "Pylons:beam"])

    def test_mk84_on_alm_hsab_with_the_beam_hidden(self):
        for sid in ("W2S1", "W2S2"):
            r = self.solve(sid, "mk-84")
            self.assertEqual(sorted(n for n, a in r.items() if a["offered"]), [1, 2, 3, 4, 5, 6], sid)
            for n, a in r.items():
                self.assertEqual(a["container"], "alm_rk_b52_hsab", (sid, n))
                self.assertIn("Pylons:beam", a.get("parts_hide") or [], (sid, n))
                self.assertGreater(a["container_place"][1], 0.0, (sid, n))        # hung from the stub pylon, above the station point

    def test_m117_up_to_twelve(self):
        r = self.solve("W2S1", "m-117")
        self.assertEqual(sorted(n for n, a in r.items() if a["offered"]), list(range(1, 13)))
        for n in range(1, 10):
            self.assertEqual((r[n]["source_group"], r[n]["in_memory"]), ("M117_Pylon", True), n)   # the corrected points
            self.assertNotIn("Pylons:beam", r[n].get("parts_hide") or [])
        for n in (10, 11, 12):
            self.assertEqual(r[n]["container"], "alm_rk_b52_ibeam", n)
            self.assertIn("Pylons:beam", r[n].get("parts_hide") or [], n)

    def test_mk82_up_to_twelve(self):
        r = self.solve("W2S2", "mk-82~1990")
        self.assertEqual(sorted(n for n, a in r.items() if a["offered"]), list(range(1, 13)))
        self.assertEqual(r[12]["container"], "alm_rk_b52_ibeam")

    def test_mk83_stays_on_the_stock_beam(self):
        r = self.solve("W2S1", "mk-83~1990")
        self.assertEqual(sorted(n for n, a in r.items() if a["offered"]), list(range(1, 10)))
        self.assertTrue(all(a["source_group"] == "M117_Pylon" and a["in_memory"] for a in r.values()))


if __name__ == "__main__":
    unittest.main()
