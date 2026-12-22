"""TASK_375 (ALM 3.7.5, user decision 2026-12-07 "whatever is closer to real life"): the Su-24 side fuselage points W1S2 / W1S3 hang
FAB-250M-62 x2 on the ALM MBD3-U6-68 on the point's holder (airwar.ru per-station chart: 2 x M-62 on the MBD3-U6 per side point) instead
of the game's FAB250Twin - the MiG-25RB twin bomb pylon mesh. payload/racks.json `stock_counts_on_rack` takes "<sheet>:<station>" entries
(only those stations; the glove points keep the model's own MBD3), research/rack_research.json store_limits rows `rack_locks_unusable`
(the MBD3's inner side frame faces the centreline holder's bomb: ALM locks 3 / 4 on the left point, 1 / 2 on the right) - the generator's
own order then gives locks 1 / 6, mirror 3 / 6. Stock presets keep their stock option. Sheet checks run against $ALM2_BUILD."""
import json
import os
import types
import unittest

from alm2 import almracks, config, counts, payload, rackrules
from alm2.parts import part_visible

ST = os.path.join(config.BUILD, "stations")
SU24 = ("wp_su-24a", "wp_su-24m", "wp_su-24km")
HAVE = all(os.path.isfile(os.path.join(ST, n + ".json")) for n in SU24)
MBD3 = "alm_rk_mbd3_u6_68"
LOCKS = {"W1S2": [1, 6], "W1S3": [3, 6]}


class Unit375Tests(unittest.TestCase):
    def test_stock_counts_station_entries(self):
        for ac in SU24:
            self.assertTrue(almracks.stock_counts_listed(ac, MBD3, "W1S2"), ac)
            self.assertTrue(almracks.stock_counts_listed(ac, MBD3, "W1S3"), ac)
            for sid in ("W1S1", "W1S4", "W1S5", "W1S6", None):                 # glove: the model's own MBD3; centerline: x1
                self.assertFalse(almracks.stock_counts_listed(ac, MBD3, sid), (ac, sid))
        self.assertFalse(almracks.stock_counts_listed("wp_su-27", MBD3, "W1S2"))
        self.assertTrue(almracks.stock_counts_listed("plaaf_j-16", "alm_rk_cn_mer6", "W1S7"))   # whole-aircraft entries as before
        self.assertTrue(almracks.stock_counts_listed("plaaf_j-16", "alm_rk_cn_mer6"))

    def test_signature_elements(self):
        self.assertEqual(almracks.stock_counts_element("wp_su-24m", ["SU_MBD3_U6_68"]),
                         [["alm_stock_counts_on_rack", 3, [], [MBD3 + "|W1S2", MBD3 + "|W1S3"]]])
        self.assertEqual(almracks.stock_counts_element("plaaf_j-16", ["CN_MER6"]), [["alm_stock_counts_on_rack", 1, ["alm_rk_cn_mer6"]]])
        self.assertEqual(almracks.stock_counts_element("wp_su-27", ["SU_MBD3_U6_68"]), [])     # other MBD3 users keep their signature
        self.assertEqual(almracks.stock_counts_element("wp_su-24", ["SU_MBD3_U6_68"]), [])     # a name prefix is not a match

    def test_station_entries_are_strict(self):
        self.assertTrue(almracks.station_listed("wp_su-24km", MBD3, "W1S3"))
        self.assertFalse(almracks.station_listed("wp_su-24km", MBD3, "W1S1"))
        self.assertFalse(almracks.station_listed("plaaf_j-16", "alm_rk_cn_mer6", "W1S7"))   # whole-aircraft entries keep the sampled clears
        self.assertFalse(almracks.station_listed("wp_su-24m", MBD3, None))

    def test_side_point_lock_research(self):
        for ac in SU24:
            lims = rackrules.aircraft_entry(ac)["store_limits"]
            for sid, bad in (("W1S2", [3, 4]), ("W1S3", [1, 2])):
                r = next(r for r in lims[sid] if r["family"] == "fab-250")
                self.assertEqual((r["count"], r["rack"], r["rack_locks_unusable"]), (2, "SU_MBD3_U6_68", bad), (ac, sid))
                self.assertIn("M-54", r["locks_note"])
                self.assertIn("FAB250Twin", r["note"])
            for sid in ("W1S5", "W1S6"):
                self.assertFalse([r for r in lims[sid] if r.get("rack_locks_unusable")], (ac, sid))

    def test_unusable_locks_rule(self):
        for ac in SU24:
            stub = types.SimpleNamespace(ac={"name": ac}, sheet={"stations": [{"id": "W1S2", "members": [], "pair": "W1S3"},
                                                                             {"id": "W1S3", "members": [], "pair": "W1S2"}]})
            ul = lambda sid, fam, rid: counts.Solver.unusable_locks(stub, {"id": sid, "members": [], "pair": {"W1S2": "W1S3", "W1S3": "W1S2"}.get(sid, "")},
                                                                    {"family": fam}, rid)
            self.assertEqual(ul("W1S2", "fab-250", "SU_MBD3_U6_68"), {2, 3}, ac)            # 0-based: locks 3 / 4
            self.assertEqual(ul("W1S3", "fab-250", "SU_MBD3_U6_68"), {0, 1}, ac)            # locks 1 / 2
            self.assertEqual(ul("W1S2", "fab-250~1983", "SU_MBD3_U6_68"), {2, 3}, ac)       # the alias family follows its row
            self.assertEqual(ul("W1S2", "fab-100", "SU_MBD3_U6_68"), set(), ac)            # other families: the generator's own choice
            self.assertEqual(ul("W1S2", "fab-250", "SU_MBD3_U2T"), set(), ac)
            self.assertEqual(ul("W1S2", "fab-250", ""), set(), ac)
            self.assertEqual(ul("W1S1", "fab-250", "SU_MBD3_U6_68"), set(), ac)
        stub = types.SimpleNamespace(ac={"name": "wp_su-27"}, sheet={"stations": []})
        self.assertEqual(counts.Solver.unusable_locks(stub, {"id": "W1S2", "members": []}, {"family": "fab-250"}, "SU_MBD3_U6_68"), set())

    def test_generator_order_after_the_inner_frame(self):
        c = payload.container(MBD3)
        seq = [[i + 1 for i in idx] for idx in almracks.order(c, 2) if not {2, 3} & set(idx)]
        self.assertEqual(seq[:2], [[5, 6], [1, 6]])          # bottom tandem first (rack-overlap for two M-62), then locks 1 / 6
        seq_r = [[i + 1 for i in idx] for idx in almracks.order(c, 2) if not {0, 1} & set(idx)]
        self.assertIn([3, 6], seq_r[:3])


def blocked(sheet, picks):
    """count entries not offered, clears both ways, enforced conflicts (as tests/test_su24_374.blocked)"""
    from tests.test_su24_374 import blocked as b374
    return b374(sheet, picks)


@unittest.skipUnless(HAVE, "no built Su-24 sheets in $ALM2_BUILD")
class Sheets375Tests(unittest.TestCase):
    _c = {}

    def load(self, name):
        if name not in self._c:
            with open(os.path.join(ST, name + ".json"), encoding="utf-8") as fh:
                self._c[name] = json.load(fh)
        return self._c[name]

    def station(self, name, sid):
        return next(x for x in self.load(name)["stations"] if x["id"] == sid)

    def entries(self, name, sid, fid):
        f = next((f for f in self.station(name, sid)["families"] if f["family"] == fid), None)
        return {e["count"]: e for e in (f["counts"] if f else [])}

    def test_side_points_x2_on_the_alm_mbd3(self):
        for ac in SU24:
            for sid, locks in LOCKS.items():
                e = self.entries(ac, sid, "fab-250")[2]
                k = sid[-1]
                self.assertTrue(e["offered"], (ac, sid))
                self.assertEqual((e["container"], e["attachments"], e["mount"], e["option"]), (MBD3, locks, "container", ""), (ac, sid))
                self.assertEqual(e["stock_options"], ["1.%s:wp_fab-250|FAB250Twin" % k], (ac, sid))     # presets keep the stock option
                self.assertEqual(e["parts_option"], "1.%s:wp_fab-250" % k)                       # the point's own holder (single store)
                self.assertFalse({"TwinRackLeft", "TwinRackRight"} & set(e["parts"] + (e.get("parts_hide") or [])), (ac, sid))
                g = e["geometry"]
                self.assertEqual((g["status"], g["airframe"]), ("ok", "ok"), (ac, sid))
                self.assertGreaterEqual(g["ground_m"], 0.40, (ac, sid))
                self.assertGreater(g["gear_m"], 0.10, (ac, sid))
                self.assertGreater(e["container_place"][1], 0.0)                                 # raised to the holder
                self.assertFalse(self.entries(ac, sid, "fab-250")[3]["offered"])               # x3: chart limit

    def test_twin_mesh_not_drawn_on_the_side_points(self):
        for ac in SU24:
            rules = {r["name"]: r for r in self.load(ac)["parts"]}
            for sid, part in (("W1S2", "TwinRackLeft"), ("W1S3", "TwinRackRight")):
                for f in self.station(ac, sid)["families"]:
                    for e in f["counts"]:
                        if not e["offered"]:
                            continue
                        self.assertNotIn("FAB250Twin", (e["group"], e["source_group"]), (ac, sid, f["family"], e["count"]))
                        self.assertNotIn(part, e["parts"], (ac, sid, f["family"], e["count"]))
                        self.assertFalse(part_visible(rules[part], {sid: dict(e)}), (ac, sid, f["family"], e["count"]))

    def test_side_x2_beside_the_centerline_singles(self):
        for ac in SU24:
            load = {"W1S2": ("fab-250", 2), "W1S3": ("fab-250", 2), "W1S5": ("fab-250", 1), "W1S6": ("fab-250", 1)}
            self.assertEqual(blocked(self.load(ac), load), [], ac)
            for sid in LOCKS:
                cl = self.entries(ac, sid, "fab-250")[2]["clears"]
                self.assertFalse([c for c in cl if c["option"] in ("1.5:wp_fab-250", "1.6:wp_fab-250")], (ac, sid))
                self.assertFalse([c for c in cl if c["station"] in LOCKS and c["family"] == "fab-250"], (ac, sid))

    def test_exact_clears_against_the_centerline_stores(self):
        # TASK_375: the side-point MBD3's clears use the exact triangle test (notes/s375/w1s6_depth.json): W1S6 FAB-500 (M-54 52 / M-62 36
        # intersecting triangle pairs) and KAB-500L (10), W1S5 Kh-31 (20-26) are cleared; RBK-500 (3 mm) and the chart's FAB-250 (27 mm) are not
        for ac in SU24:
            for sid in LOCKS:
                e = self.entries(ac, sid, "fab-250")[2]
                opts = {(c["station"], c["option"]) for c in e["clears"] if c["option"]}
                fams = {(c["station"], c["family"], c["count"]) for c in e["clears"] if not c["option"]}
                self.assertIn(("W1S6", "1.6:wp_fab-500|FAB500"), opts, (ac, sid))
                self.assertNotIn(("W1S6", "1.6:wp_rbk-500|RBK500"), opts, (ac, sid))
                if self.entries(ac, "W1S6", "kab-500"):
                    self.assertIn(("W1S6", "1.6:wp_kab-500l|FAB500"), opts, (ac, sid))
                if self.entries(ac, "W1S5", "as-17"):
                    self.assertIn(("W1S5", "as-17", 1), fams, (ac, sid))
                    back = self.entries(ac, "W1S5", "as-17")[1]["clears"]
                    self.assertTrue([c for c in back if c["station"] == sid and c["family"] == "fab-250" and c["count"] == 2], (ac, sid))

    def test_singles_on_the_points_own_holder(self):
        for ac in SU24:
            for sid in LOCKS:
                for fid in ("fab-250", "fab-500", "kab-500", "rbk-250", "rbk-500"):
                    e = self.entries(ac, sid, fid).get(1)
                    if e is None:
                        continue
                    self.assertTrue(e["offered"] and e["source"] == "stock", (ac, sid, fid))
                    self.assertEqual(e["parts"], [], (ac, sid, fid))                            # no twin carrier, no rack part
                    self.assertIn(e["group"], ("", "FAB500", "RBK500"), (ac, sid, fid))          # station point or one-position group

    def test_fab100_x2_on_the_mbd3(self):
        for ac, fid in (("wp_su-24a", "fab-100~1975"), ("wp_su-24m", "fab-100~1983"), ("wp_su-24km", "fab-100~1983")):
            for sid in LOCKS:
                e = self.entries(ac, sid, fid)[2]
                self.assertEqual((e["offered"], e["container"], e["attachments"]), (True, MBD3, [5, 6]), (ac, sid))

    def test_stock_presets_keep_the_twin(self):
        for ac in SU24:
            p = next(p for p in self.load(ac)["presets"] if p["name"] == "Strike")
            picks = {k["station"]: k["option"] for k in p["picks"]}
            self.assertEqual((picks["W1S2"], picks["W1S3"]), ("1.2:wp_fab-250|FAB250Twin", "1.3:wp_fab-250|FAB250Twin"), ac)
            self.assertNotIn("TwinRackLeft", p["hide"])

    def test_glove_points_unchanged(self):
        for ac in SU24:
            for sid in ("W1S1", "W1S4"):
                self.assertEqual(self.entries(ac, sid, "fab-250")[3]["group"], "FAB250MBD3Wing", (ac, sid))
                self.assertEqual(self.entries(ac, sid, "fab-500")[2]["group"], "FAB500TwinWing", (ac, sid))
                self.assertFalse(almracks.stock_counts_listed(ac, MBD3, sid))


if __name__ == "__main__":
    unittest.main()
