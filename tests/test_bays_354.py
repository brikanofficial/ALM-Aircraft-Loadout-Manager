"""TASK_354: clash checks between internal-bay positions (alm2/bays.py), substitutes for store files a mod names but does not ship
(alm2/substitute.py) and mirror-completion exclusions from overrides.json.  Synthetic, except the J-35 checks, which read the
generated sheet and are skipped when it is not there."""
import json
import os
import unittest

from alm2 import bays, config, mirror, substitute
from tests.test_mirror_completion import STORES as MSTORES, use, ws

U = 67.2


def bay_ac():
    """Three bay stations in a row (x -0.5, 0, +0.5 m), one more at the back; a two-position group on station 4."""
    w = ws([(1, -0.5, -0.5, 0.0, (0, 0, 0), ""), (2, 0.0, -0.5, 0.0, (0, 0, 0), ""), (3, 0.5, -0.5, 0.0, (0, 0, 0), ""),
            (4, 0.0, -0.5, -2.0, (0, 0, 0), "")],
           [("PAIR", [(-0.003, 0, 0), (0.003, 0, 0)], [])])
    return {"name": "bayac", "model": {}, "submodels": [], "weapon_systems": [w]}


STORES = {"mis": {"type": "missile", "round": "", "attachments": [], "model": {"m": 1}, "layer": "base"},
          "bmb": {"type": "bomb", "round": "", "attachments": [], "model": {"m": 2}, "layer": "base"}}


def opt(k, j, store, group="", family=None, loadouts=()):
    return {"id": "%d.%d:%s%s" % (k, j, store, "|" + group if group else ""), "system": k, "station": j, "group": group,
            "value": store + ("|" + group if group else ""), "family": family or store, "family_count": 2 if group else 1, "count": 2 if group else 1,
            "variants": [{"store": store}], "loadouts": list(loadouts)}


def station(sid, order, opts, families=()):
    empty = {"id": "empty", "system": 0, "station": 0, "group": "", "value": "", "variants": [], "loadouts": []}
    return {"id": sid, "order": order, "name": "Bay %d" % order, "bay": True, "kind": "bay", "side": "C", "pos_m": [0, 0, 0],
            "members": [{"system": 1, "station": int(sid[3:])}], "options": [empty] + list(opts), "families": list(families)}


def sheet(presets=()):
    s1 = station("W1S1", 1, [opt(1, 1, "mis")])
    s2 = station("W1S2", 2, [opt(1, 2, "bmb"), opt(1, 2, "mis")])
    s3 = station("W1S3", 3, [opt(1, 3, "bmb")])
    entry = {"count": 1, "offered": True, "system": 1, "station": 4, "mount": "group", "group": "", "source_group": "PAIR",
             "unit_positions": [[-0.003, 0, 0]], "unit_rotations": [], "unit_offset": [0, 0, 0], "container": "", "attachments": [],
             "source": "bay_subset", "option": "", "parts_option": "", "clears": []}
    s4 = station("W1S4", 4, [opt(1, 4, "bmb", "PAIR")],
                 [{"family": "bmb", "versions": ["bmb"], "default": "bmb", "options": ["1.4:bmb|PAIR"],
                   "counts": [entry, {"count": 2, "offered": True, "source": "stock", "option": "1.4:bmb|PAIR", "clears": []}]}])
    return {"aircraft": "bayac", "stations": [s1, s2, s3, s4], "conflicts": [], "parts": [], "presets": list(presets),
            "layout": {"bay": {"positions": []}}}


class BayClashTests(unittest.TestCase):
    def keys(self, sh, sid, ref):
        arrs, _ = bays.arrangements(bay_ac(), STORES, sh)
        return next(p for k, r, p in arrs[sid] if r == ref)

    def test_pieces_and_keys_are_stable(self):
        sh = sheet()
        arrs, pieces = bays.arrangements(bay_ac(), STORES, sh)
        self.assertEqual(sorted(arrs), ["W1S1", "W1S2", "W1S3", "W1S4"])
        self.assertEqual(len(arrs["W1S2"]), 2)
        # the bay subset (first position of PAIR) is one of the stock option's two pieces
        sub = next(p for k, r, p in arrs["W1S4"] if k == "e")
        full = next(p for k, r, p in arrs["W1S4"] if k == "o")
        self.assertEqual(len(full), 2)
        self.assertEqual(len(sub), 1)
        self.assertTrue(set(sub) <= set(full))
        self.assertEqual(bays.signature(bay_ac(), sh, STORES), bays.signature(bay_ac(), sheet(), STORES))

    def test_touching_stores_of_two_positions_become_enforced_conflicts(self):
        sh = sheet()
        a = self.keys(sh, "W1S1", "1.1:mis")[0]
        b = self.keys(sh, "W1S2", "1.2:bmb")[0]
        rep = bays.into_sheet(sh, {"contacts": [[a, b, 12]], "parts": []}, bay_ac(), STORES)
        self.assertEqual(rep["pairs"], 1)
        self.assertEqual([(c["a"], c["a_option"], c["b"], c["b_option"], c["kind"], c["enforce"]) for c in sh["conflicts"]],
                         [("W1S1", "1.1:mis", "W1S2", "1.2:bmb", "overlap", True)])
        # the other option of W1S2 (a missile at the same point, other geometry) does not touch
        self.assertFalse(any(c["b_option"] == "1.2:mis" for c in sh["conflicts"]))

    def test_a_pair_a_stock_loadout_carries_is_written_unenforced(self):
        pr = [{"name": "Strike", "nation": "", "picks": [{"station": "W1S1", "option": "1.1:mis"}, {"station": "W1S2", "option": "1.2:bmb"}]}]
        sh = sheet(pr)
        a, b = self.keys(sh, "W1S1", "1.1:mis")[0], self.keys(sh, "W1S2", "1.2:bmb")[0]
        bays.into_sheet(sh, {"contacts": [[a, b, 3]], "parts": []}, bay_ac(), STORES)
        c = sh["conflicts"][0]
        self.assertEqual((c["enforce"], c["in_stock"], c["override"]), (False, ["Strike"], "a stock loadout carries both"))

    def test_a_subset_of_a_stock_carried_load_is_no_relation_and_entries_get_clears(self):
        # W1S3 bmb touches the first piece of W1S4's PAIR; stock carries W1S3 + the whole PAIR: the x1 subset (that same piece) is
        # covered; a touch of a piece stock never carries next to it makes the entry clear the option
        pr = [{"name": "Heavy", "nation": "", "picks": [{"station": "W1S3", "option": "1.3:bmb"}, {"station": "W1S4", "option": "1.4:bmb|PAIR"}]}]
        sh = sheet(pr)
        k3 = self.keys(sh, "W1S3", "1.3:bmb")[0]
        full = self.keys(sh, "W1S4", "1.4:bmb|PAIR")
        sub = next(p for k, r, p in bays.arrangements(bay_ac(), STORES, sh)[0]["W1S4"] if k == "e")
        rep = bays.into_sheet(sh, {"contacts": [[k3, sub[0], 5]], "parts": []}, bay_ac(), STORES)
        self.assertEqual(rep["covered_by_stock"], 1)
        e = sh["stations"][3]["families"][0]["counts"][0]
        self.assertEqual(e["clears"], [])
        sh2 = sheet()                                    # no stock preset: the subset entry clears W1S3's option
        bays.into_sheet(sh2, {"contacts": [[k3, sub[0], 5]], "parts": []}, bay_ac(), STORES)
        e2 = sh2["stations"][3]["families"][0]["counts"][0]
        self.assertEqual(e2["clears"], [{"count": 0, "family": "", "option": "1.3:bmb", "station": "W1S3"}])
        self.assertTrue(any(c["a"] == "W1S3" and c["b"] == "W1S4" and c["enforce"] for c in sh2["conflicts"]))
        self.assertNotIn(full[1], sub)

    def test_nothing_without_two_positions_or_results(self):
        sh = sheet()
        sh["stations"] = sh["stations"][:1]
        self.assertIsNone(bays.into_sheet(sh, {"contacts": [], "parts": []}, bay_ac(), STORES))
        self.assertFalse(bays.into_sheet(sheet(), None, bay_ac(), STORES)["measured"])


class J35Tests(unittest.TestCase):
    P = os.path.join(config.BUILD, "stations", "plan_j-35.json")

    @unittest.skipUnless(os.path.isfile(P), "generated J-35 sheet not there")
    def test_j35_bay_halves(self):
        with open(self.P, encoding="utf-8") as fh:
            s = json.load(fh)
        short = {st["id"]: st["short"] for st in s["stations"]}
        bay = {st["id"] for st in s["stations"] if st["bay"]}
        rows = [c for c in s["conflicts"] if c["a"] in bay and c["b"] in bay]
        self.assertEqual(len(rows), 32)
        self.assertTrue(all(c["kind"] == "overlap" for c in rows))
        # TASK_352 step 0: the user lifted group G5 (front LS-6 250 x middle PL-15, fin tips) - overrides.json `bay_conflict`
        lifted = {frozenset(((short[c["a"]], c["a_option"]), (short[c["b"]], c["b_option"]))) for c in rows if not c["enforce"]}
        self.assertEqual(lifted, {frozenset((("B1", "1.9:plaaf_ls-6_250"), ("B9", "1.2:plaaf_pl-15_s"))),
                                  frozenset((("B2", "1.7:plaaf_ls-6_250"), ("B9", "1.2:plaaf_pl-15_s"))),
                                  frozenset((("B3", "1.11:plaaf_ls-6_250"), ("B10", "1.5:plaaf_pl-15_s"))),
                                  frozenset((("B4", "1.13:plaaf_ls-6_250"), ("B10", "1.5:plaaf_pl-15_s")))})
        self.assertTrue(all(c["override"].startswith("user: lifted") for c in rows if not c["enforce"]))
        rows = [c for c in rows if c["enforce"]]
        pairs = {frozenset(((short[c["a"]], c["a_option"]), (short[c["b"]], c["b_option"]))) for c in rows}
        self.assertIn(frozenset((("B10", "1.5:plaaf_pl-15_s"), ("B8", "1.18:plaaf_ls-6_500_zc"))), pairs)
        self.assertNotIn(frozenset((("B10", "1.5:plaaf_pl-15_s"), ("B3", "1.11:plaaf_ls-6_250"))), pairs)   # lifted
        for o in ("1.18:plaaf_ls-6_500_zc", "1.20:plaaf_4xgj", "1.4:plaaf_pl-10|PL-10", "1.4:plaaf_pl-15_s"):
            self.assertIn(frozenset((("B4", "1.13:plaaf_ls-6_250"), ("B8", o))), pairs)
        self.assertNotIn(frozenset((("B4", "1.13:plaaf_ls-6_250"), ("B8", "1.14:plaaf_ls-6_250"))), pairs)   # stock Strike
        enf = {(c["a"], c["a_option"], c["b"], c["b_option"]) for c in rows}
        for pr in s["presets"]:
            ids = [(p["station"], p["option"]) for p in pr["picks"]]
            self.assertFalse([1 for a in ids for b in ids if a + b in enf], pr["name"])


class SubstituteTests(unittest.TestCase):
    def test_designation(self):
        d = substitute.designation
        self.assertEqual(d("gre_mk_54"), ("mk-54", ""))
        self.assertEqual(d("usn_mk54_air"), ("mk-54", ""))
        self.assertEqual(d("usn_mk54_2_air"), ("mk-54", "2"))
        self.assertEqual(d("rn_dc_mk11")[0], d("br_mk_11")[0])
        self.assertEqual(d("rn_as11")[0], d("wp_as-11")[0])
        self.assertEqual(d("usa_lau-3a"), ("lau-3", "a"))
        for n in ("usaf_litening", "fr_shehab_pod", "ods_ter_mk82_3", "pla_800l_ft_icm"):
            self.assertEqual(d(n), ("", ""), n)

    def pools(self):
        rec = lambda t, tt="asw", rnd="": {"type": t, "target_type": tt, "round": rnd, "attachments": []}
        return {substitute.BASE: {"usn_mk54_dc": rec("airdepthcharge"), "rn_dc_mk11": rec("airdepthcharge"),
                                  "fr_as11": rec("missile", "asuw"), "wp_as-11": rec("missile", "asuw"),
                                  "usn_aim-9m": rec("missile", "aaw")},
                substitute.MAIN_PACK: {"usn_mk54_air": rec("torpedo"), "usn_mk54_1_air": rec("torpedo"), "usn_mk54_ship": rec("torpedo"),
                                       "gre_as11": rec("missile", "asuw")}}

    def ref(self, loadout, siblings=(), context=()):
        return {"aircraft": "a", "layer": "workshop:1", "loadout": loadout, "nation": "", "system": 1, "station": 1,
                "siblings": list(siblings), "context": list(context)}

    def test_mk54_torpedo_is_never_the_depth_charge(self):
        stores = {"usn_mk44_air": {"type": "torpedo", "target_type": "asw"}, "usn_mk54_dc": {"type": "airdepthcharge", "target_type": "asw"}}
        refs = [self.ref("ASW", context=["usn_mk44_air"]), self.ref("ASWKiller", siblings=["usn_mk44_air"], context=["usn_mk54_dc"])]
        r = substitute.resolve("gre_mk_54", refs, self.pools(), stores)
        self.assertEqual((r["substitute"], r["layer"], r["type"]), ("usn_mk54_air", substitute.MAIN_PACK, "torpedo"))
        # references that do not agree on one type: nothing is substituted
        r2 = substitute.resolve("gre_mk_54", [self.ref("ASWBomb", context=["usn_mk54_dc"]), self.ref("ASW", context=["usn_mk44_air"])], self.pools(), stores)
        self.assertEqual(r2["substitute"], "")

    def test_one_type_needs_support_and_base_game_comes_first(self):
        stores = {"usn_mk46_air": {"type": "torpedo", "target_type": "asw"}}
        r = substitute.resolve("br_mk_11", [self.ref("ASWBomb", context=["usn_mk46_air"])], self.pools(), stores)
        self.assertEqual((r["substitute"], r["type"]), ("rn_dc_mk11", "airdepthcharge"))
        self.assertEqual(substitute.resolve("br_mk_11", [self.ref("Transport")], self.pools(), stores)["substitute"], "")
        r = substitute.resolve("rn_as11", [self.ref("CAS")], self.pools(), stores)
        self.assertEqual((r["substitute"], r["layer"]), ("fr_as11", substitute.BASE))          # same name after the prefix
        r = substitute.resolve("ods_aim-9m", [self.ref("SEAD")], self.pools(), stores)        # AIM- names an AAM
        self.assertEqual(r["substitute"], "usn_aim-9m")
        self.assertEqual(substitute.resolve("usaf_aim-120d", [self.ref("AirToAir")], self.pools(), stores)["substitute"], "")
        self.assertEqual(substitute.resolve("usaf_litening", [self.ref("Strike")], self.pools(), stores)["substitute"], "")


class MirrorExclusionTests(unittest.TestCase):
    def test_an_excluded_target_is_skipped_with_the_reason(self):
        ac = {"name": "ara_x", "weapon_systems": [ws([(1, -1.0, -0.5, 0.0, (0, 0, 0), ""), (2, 1.0, -0.5, 0.0, (0, 0, 0), "")])],
              "submodels": [], "unparsed_stations": []}
        uses = {(1, 1): {("aim9", ""): use("aim9")}}
        ov = [{"aircraft": "ara_x", "kind": "mirror_exclude", "target": "1.2", "reason": "user: on hold"}]
        rep = mirror.complete(ac, uses, MSTORES, overrides=ov)
        self.assertEqual(rep["added"], [])
        self.assertEqual(rep["skipped"], [{"target": "1.2", "source": "1.1", "reason": "excluded by overrides.json: user: on hold"}])
        self.assertNotIn((1, 2), uses)
        uses = {(1, 1): {("aim9", ""): use("aim9")}}
        self.assertEqual([a["target"] for a in mirror.complete(ac, uses, MSTORES, overrides=[])["added"]], ["1.2"])

    def test_the_s61t_entry_is_in_overrides(self):
        # TASK_356: the S-61T is unarmed (overrides.json kind `unarmed`), which superseded its mirror_exclude of 1.2
        ex = mirror.exclusions("ara_s-61t")
        self.assertEqual(list(ex), ["*"])
        self.assertTrue(ex["*"].startswith("unarmed: user: treat as an unarmed SAR helicopter"))

    def test_an_unarmed_aircraft_gets_no_mirror_options(self):
        ac = {"name": "ara_x", "weapon_systems": [ws([(1, -1.0, -0.5, 0.0, (0, 0, 0), ""), (2, 1.0, -0.5, 0.0, (0, 0, 0), "")])],
              "submodels": [], "unparsed_stations": []}
        uses = {(1, 1): {("aim9", ""): use("aim9")}}
        ov = [{"aircraft": "ara_x", "kind": "unarmed", "reason": "user: SAR"}]
        rep = mirror.complete(ac, uses, MSTORES, overrides=ov)
        self.assertEqual(rep["added"], [])
        self.assertEqual(rep["skipped"], [{"target": "1.2", "source": "1.1", "reason": "excluded by overrides.json: unarmed: user: SAR"}])


if __name__ == "__main__":
    unittest.main()
