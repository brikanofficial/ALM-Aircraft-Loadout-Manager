"""TASK_367: ALM station overlays (overlays/<aircraft>.json) - the plugin's hash and Apply decision, the scan record (weapon
systems stay stock so every cached step stays valid), and the generated sin_hunter_fga74 sheet: added rows, option specs on
stock rows, station / version years, the stations_hash covering the overlay stations, added_stations and build/overlays."""
import copy
import hashlib
import json
import os
import unittest

from alm2 import config, overlays, ini as I

ST = os.path.join(config.BUILD, "stations", "sin_hunter_fga74.json")
PRE = os.path.join(config.BUILD, "stations_merge", "sin_hunter_fga74.json")
HUNTER = os.path.join(config.WORKSHOP, "3850089912", "aircraft", "sin_hunter_fga74.ini")

TEXT = """[WeaponSystems]
NumberOfWeaponSystems=1
[WeaponSystem1]
Type=Hardpoint
NumberOfStations=2
Station1=-0.05,-0.008,-0.02      // left
Station2=0.05,-0.008,-0.02       // right
"""
OV = {"format": 1, "aircraft": "test_ac", "target": "aircraft/test_ac.ini", "year": 1980,
      "expect": [{"section": "WeaponSystem1", "key": "NumberOfStations", "value": "2"},
                 {"section": "WeaponSystem1", "key": "Station1", "value": "-0.05000,-0.0080,-0.020"}],
      "absent": [{"section": "WeaponSystem1", "key": "Station3"}],
      "keys": [{"section": "WeaponSystem1", "key": "NumberOfStations", "value": "3"},
               {"section": "WeaponSystem1", "key": "Station3", "value": "0,-0.01,0.01"}]}


class Decision(unittest.TestCase):
    def test_hash_is_the_plugins(self):
        s = "aircraft/test_ac.ini\nWeaponSystem1\nNumberOfStations\n3\nWeaponSystem1\nStation3\n0,-0.01,0.01\n"
        self.assertEqual(hashlib.sha256(s.encode()).hexdigest()[:16], overlays.ohash(" \\Aircraft\\Test_AC.ini", OV["keys"]))

    def test_check_like_the_plugin(self):
        ov = copy.deepcopy(OV)
        self.assertEqual(overlays.problems(ov, "test_ac"), [])
        self.assertEqual(overlays.check(ov, I.parse_text(TEXT))[0], "applied")
        moved = I.parse_text(TEXT.replace("Station1=-0.05", "Station1=-0.06"))
        st, why = overlays.check(ov, moved)
        self.assertEqual(st, "skipped"); self.assertIn("Station1", why)
        foreign = I.parse_text(TEXT + "Station3=0,0,0\n")
        st, why = overlays.check(ov, foreign)
        self.assertEqual(st, "skipped"); self.assertIn("another file", why)
        done = I.parse_text(TEXT.replace("NumberOfStations=2", "NumberOfStations=3") + "Station3=0,-0.010,0.0100\n")
        self.assertEqual(overlays.check(ov, done)[0], "already")

    def test_problems(self):
        self.assertIn("no expectations", overlays.problems(dict(OV, expect=[]), "test_ac"))
        self.assertIn("file name is not the aircraft", overlays.problems(copy.deepcopy(OV), "other"))
        self.assertIn("bad target", overlays.problems(dict(OV, target="../x.ini"), "test_ac"))

    def test_hash_systems_adds_overlay_stations_without_touching_the_record(self):
        ac = {"weapon_systems": [{"index": 1, "hardpoint": True, "stations": [{"index": 1, "position": [0, 0, 0], "rotation": [0, 0, 0], "parent": ""}]}],
              "overlay": {"state": "applied", "stations": [{"system": 1, "index": 2, "position": [1, 0, 0], "rotation": [0, 0, 0], "parent": ""}]}}
        before = json.dumps(ac, sort_keys=True)
        ws = overlays.hash_systems(ac)
        self.assertEqual([s["index"] for s in ws[0]["stations"]], [1, 2])
        self.assertEqual(before, json.dumps(ac, sort_keys=True))
        ac["overlay"]["state"] = "skipped"
        self.assertEqual(len(overlays.hash_systems(ac)[0]["stations"]), 1)

    def test_renumber_names_sides_from_the_fuselage_and_pairs_new_rows(self):
        def row(i, x, z=0.0, pair=""):
            return {"id": i, "pos_m": [x, -0.5, z], "side": "C" if abs(x) < 0.02 else ("L" if x < 0 else "R"), "bay": False, "kind": "pylon",
                    "pair": pair, "members": [{"system": 1, "station": int(i[-1])}], "name": ""}
        sh = {"stations": [row("W1S1", -3.4, pair="W1S4"), row("W1S4", 3.4, pair="W1S1"), row("W1S5", -1.8), row("W1S6", 1.8), row("W1S7", 0.0)]}
        overlays.renumber(sh)
        names = {s["id"]: (s["name"], s["pair"], s["order"]) for s in sh["stations"]}
        self.assertEqual(names["W1S5"][:2], ("Left 1", "W1S6"))
        self.assertEqual(names["W1S1"][:2], ("Left 2", "W1S4"))
        self.assertEqual(names["W1S7"][0], "Center")
        self.assertEqual([s["id"] for s in sh["stations"]], ["W1S1", "W1S5", "W1S7", "W1S6", "W1S4"])


class Hunter(unittest.TestCase):
    """The real overlay and the sheet a normal build made (skipped when the build has no Hunter sheet)."""
    def setUp(self):
        self.ov = overlays.find("sin_hunter_fga74")
        if self.ov is None or not os.path.isfile(ST):
            self.skipTest("no overlay or no built sheet")
        with open(ST, encoding="utf-8") as fh:
            self.sh = json.load(fh)

    def test_overlay_file(self):
        self.assertEqual(self.ov["problems"], [])
        self.assertEqual(self.ov["year"], 1979)
        keys = {k["key"]: k["value"] for k in self.ov["keys"]}
        self.assertEqual(keys["NumberOfStations"], "9")
        self.assertEqual(sorted(self.ov["helper"]), ["1.8", "1.9"])
        if os.path.isfile(HUNTER):
            st, why = overlays.check(self.ov, I.parse_file(HUNTER))
            self.assertIn(st, ("applied", "already"), why)

    def test_sheet_rows_and_hash(self):
        a = self.sh["added_stations"]
        self.assertEqual(a["overlay_hash"], self.ov["hash"])
        self.assertEqual(a["stations"], ["W1S5", "W1S6", "W1S7"])
        ids = [s["id"] for s in self.sh["stations"]]
        self.assertEqual(ids, ["W1S1", "W1S2", "W1S5", "W1S7", "W1S6", "W1S3", "W1S4"])
        by = {s["id"]: s for s in self.sh["stations"]}
        self.assertEqual((by["W1S5"]["name"], by["W1S5"]["pair"], by["W1S7"]["name"]), ("Left 1", "W1S6", "Center"))
        self.assertEqual([r["station"] for r in self.sh["layout"]["row"]], ids)
        if os.path.isfile(PRE):
            with open(PRE, encoding="utf-8") as fh:
                pre = json.load(fh)
            self.assertNotEqual(pre["stations_hash"], self.sh["stations_hash"])     # the overlay stations are part of the hash
            self.assertEqual([s["id"] for s in pre["stations"]], ["W1S1", "W1S2", "W1S3", "W1S4"])   # the steps measure the stock rows
            for s in pre["stations"]:                                                # stock options and stock counts unchanged
                self.assertEqual(s["options"], by[s["id"]]["options"])
                for f in s["families"]:
                    self.assertEqual(f, next(x for x in by[s["id"]]["families"] if x["family"] == f["family"]))
            self.assertEqual(pre["presets"], self.sh["presets"])

    def test_options_and_years(self):
        by = {s["id"]: s for s in self.sh["stations"]}
        aim = by["W1S5"]["families"][0]
        self.assertEqual((aim["family"], aim["versions"], aim["from_year"]), ("aim-9", ["usn_aim-9g", "usaf_aim-9j", "usaf_aim-9p"], 1979))
        self.assertNotIn("usn_aim-9b", aim["versions"])
        c = aim["counts"][0]
        self.assertEqual((c["container"], c["mount"], c["rack_mass_kg"], c["attachments"]), ("alm_pyl_hun74s_root", "container", 60.0, [1]))
        center = {f["family"]: [e["count"] for e in f["counts"]] for f in by["W1S7"]["families"]}
        self.assertEqual(center, {"mk-82": [1, 2, 3], "bl-755": [1, 2], "mk-13:bomb": [1]})
        mk3 = next(e for f in by["W1S7"]["families"] if f["family"] == "mk-82" for e in f["counts"] if e["count"] == 3)
        self.assertEqual(mk3["ready"], [{"store": "usn_mk-82", "value": "alm_ter_hun74s_centre"}])      # H2: the ALM center TER
        self.assertEqual((mk3["container"], mk3["rack_mass_kg"], mk3["attachments"]), ("alm_ter_hun74s_centre", 50.0, [1, 2, 3]))
        for sid, helper in (("W1S1", 8), ("W1S4", 9)):
            fams = {f["family"]: f for f in by[sid]["families"]}
            self.assertEqual([e["count"] for e in fams["bl-755"]["counts"]], [1, 2])       # overlay: the chart's new-family rule cannot take raf_bl755
            self.assertEqual((fams["bl-755"]["counts"][0]["group"], fams["bl-755"]["counts"][1]["rack"]), ("MK83", "TER"))
            self.assertEqual(fams["bl-755"]["from_year"], 1979)
            lau = fams["usn_lau-10a"]["counts"][0]
            self.assertEqual((lau["mount"], lau["in_memory"], lau["companion"]), ("group", True, {"system": 1, "station": helper, "value": "alm_ter_shell_usn"}))
            self.assertEqual(len(lau["unit_positions"]), 2)
            self.assertNotIn("from_year", fams["aim-9"])             # the stock AIM-9 / AGM-65 options keep no station year
            self.assertNotIn("from_year", fams["agm-65"])
            mk = fams["mk-82~1979"]                                  # the outboard Mk 82 pair comes from the loading chart (cleared_from 1979)
            self.assertIn(2, [e["count"] for e in mk["counts"] if e["offered"]])
        sfam = {f["id"]: f for f in self.sh["families"]}
        self.assertTrue(all(v["year"] >= 1979 for v in sfam["mk-82~1979"]["versions"]))
        for sid in ("W1S2", "W1S3"):                                 # AGM-65 inboard: refused by the main-gear check, so not charted (limits text)
            self.assertFalse([f for f in by[sid]["families"] if f["family"].startswith("agm-65")])
        sf = {f["id"]: f for f in self.sh["families"]}
        self.assertIn("usaf_aim-9j", [v["store"] for v in sf["aim-9"]["versions"]])
        self.assertIn("usn_lau-10a", sf)
        self.assertEqual({(x["station"], x["family"]) for x in self.sh["added_stations"]["families"]},
                         {(s, f) for s in ("W1S1", "W1S4") for f in ("bl-755", "usn_lau-10a")})

    def test_limit_and_install_copy(self):
        self.assertEqual(self.sh["max_takeoff_weight_kg"], 12428)
        self.assertTrue(self.sh["max_takeoff_weight_source"])
        p = os.path.join(config.BUILD, "overlays", "sin_hunter_fga74.json")
        with open(p, encoding="utf-8") as fh:
            inst = json.load(fh)
        self.assertEqual(overlays.ohash(inst["target"], inst["keys"]), self.sh["added_stations"]["overlay_hash"])
        self.assertNotIn("problems", inst)


if __name__ == "__main__":
    unittest.main()


class Payload369Tests(unittest.TestCase):
    """TASK_369: ALM-owned containers (payload/) - H2's attachment points equal the base game's usn_ter; meshes are one line each."""
    def test_h2_container_has_the_usn_ter_attachments(self):
        from alm2 import payload
        c = payload.container("alm_ter_hun74s_centre")
        self.assertEqual([a["position"] for a in c["attachments"]], [[0.0, -0.0076, 0.0004], [0.0045, -0.0036, 0.0004], [-0.0045, -0.0036, 0.0004]])
        self.assertEqual([a["rotation"][2] for a in c["attachments"]], [0.0, 45.0, -45.0])
        self.assertEqual((c["type"], c["mass"], c["round"]), ("container", 50.0, "usn_mk-82"))

    def test_mesh_swap_is_one_line(self):
        import tempfile, shutil
        from alm2 import payload
        ms = payload.meshes()
        for item in ("alm_pyl_hun74s_root", "alm_ter_hun74s_centre"):
            self.assertIn(item, ms)
        out = tempfile.mkdtemp()
        try:
            files = payload.write(out)
            self.assertIn("ammunition/alm_ter_hun74s_centre.ini", files)
            self.assertNotIn("weapons/alm_pylons/alm_placeholder_pylon.obj", files)              # TASK_369b: the real meshes
            for item in ("alm_pyl_hun74s_root", "alm_ter_hun74s_centre"):
                txt = open(os.path.join(out, "ammunition", item + ".ini")).read()
                for line in ("ResourcesFolder=weapons/alm_racks/", "ResourcesRoot=%s.obj" % item, "ResourcesMesh=%s" % item,
                             "ResourcesMaterialFolder=weapons/alm_racks/", "ResourcesMaterial=%s_mat.ini" % item):
                    self.assertIn(line, txt.splitlines())
                self.assertEqual(sum(1 for l in txt.splitlines() if l.strip().startswith("[Models]")), 1)
                mat = open(os.path.join(out, "weapons", "alm_racks", item + "_mat.ini")).read()
                self.assertNotIn("assets/alm_racks/", mat)
                for suf in ("_diff.png", "_spec.png", "_nrm.png"):
                    self.assertIn("weapons/alm_racks/" + item + suf, mat)
                    self.assertTrue(os.path.isfile(os.path.join(out, "weapons", "alm_racks", item + suf)))
                obj = open(os.path.join(out, "weapons", "alm_racks", item + ".obj"), errors="replace").read()
                self.assertIn("\no %s\n" % item, obj)                                         # ResourcesMesh = the LOD0 object
        finally:
            shutil.rmtree(out, ignore_errors=True)

    def test_h1_attachment_and_center_rack(self):
        from alm2 import payload
        ov = json.load(open(os.path.join(config.ROOT, "overlays", "sin_hunter_fga74.json"), encoding="utf-8"))
        by = {o["id"]: o for o in ov["options"]}
        pyl = payload.container("alm_pyl_hun74s_root")
        self.assertEqual([a["position"] for a in pyl["attachments"]], [[0.0, -0.004985, 0.0]])      # H1 MESH_INFO
        self.assertEqual(by["root_aim9"]["attach"], [a["position"] for a in pyl["attachments"]])
        self.assertEqual({k: by[k]["rack"] for k in ("centre_mk82", "centre_bl755", "centre_1000lb")},
                         dict.fromkeys(("centre_mk82", "centre_bl755", "centre_1000lb"), "alm_ter_hun74s_centre"))
        self.assertEqual(by["outboard_bl755"]["rack"], "usn_ter_mk82_3")                            # outboard TERs stay the base-game TER

    def test_overlay_rack_from_the_payload(self):
        from alm2 import overlays
        probs = []
        spec = {"id": "t", "mount": "ter", "rack": "alm_ter_hun74s_centre", "counts": {"3": [1, 2, 3]}}
        out = overlays._counts(spec, 1, 7, ["usn_mk-82"], {"name": "x"}, {}, probs)
        self.assertEqual(probs, [])
        self.assertEqual([(e["container"], e["attachments"]) for e in out], [("alm_ter_hun74s_centre", [1, 2, 3])])

