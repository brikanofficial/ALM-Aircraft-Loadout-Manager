"""TASK_374 (ALM 3.7.4, user decision 2026-12-07): the Su-24 sheets follow the airwar.ru per-station loading chart - 16 x FAB-250M-62 =
3 + 3 on the centre-section (glove) holders, 2 + 2 on the side fuselage holders, 1 + 1 on the centreline points, 2 + 2 on the swivelling outer
pylons (MBD3-U6-68); the MBD3-U2T(-1) is no longer a Su-24 rack (FAB-500 single on the side fuselage points). The game's Su-24 (wp_su-24a) has
six stations, so its chart load is 12. Sheet checks run against $ALM2_BUILD (skipped without built sheets)."""
import json
import os
import unittest

from alm2 import config, rackrules

ST = os.path.join(config.BUILD, "stations")
SU24 = ("wp_su-24a", "wp_su-24m", "wp_su-24km")
HAVE = all(os.path.isfile(os.path.join(ST, n + ".json")) for n in SU24)
CHART_16 = {"W1S1": ("fab-250", 3), "W1S4": ("fab-250", 3), "W1S2": ("fab-250", 2), "W1S3": ("fab-250", 2),
            "W1S5": ("fab-250", 1), "W1S6": ("fab-250", 1), "W1S7": ("fab-250~1983", 2), "W1S8": ("fab-250~1983", 2)}
CHART_12 = {k: v for k, v in CHART_16.items() if k not in ("W1S7", "W1S8")}


def blocked(sheet, picks):
    """the sheet's blocking for a load {station: (family, count)}: entries not offered, count entries' clears (both ways: either side's list
    names the other's pick) and enforced conflicts between stock options (as the plugin's Picking.Clears / Blocks) -> list of problems"""
    ent = {}
    for st in sheet["stations"]:
        if st["id"] in picks:
            fam, n = picks[st["id"]]
            f = next(f for f in st["families"] if f["family"] == fam)
            ent[st["id"]] = next(e for e in f["counts"] if e["count"] == n)
    opts = lambda e: set([e.get("option") or ""] + list(e.get("stock_options") or [])) - {""}
    bad = [(s, "missing") for s in picks if s not in ent]
    for sa, ea in ent.items():
        if not ea["offered"]:
            bad.append((sa, "not offered", ea["geometry"]["status"]))
        for c in ea.get("clears", []):
            sb = c["station"]
            if sb in ent and ((c.get("option") and c["option"] in opts(ent[sb])) or
                              (not c.get("option") and c["family"] == picks[sb][0] and c["count"] == picks[sb][1])):
                bad.append((sa, "clears", sb))
    for cf in sheet.get("conflicts", []):
        if cf.get("enforce") and cf.get("kind") != "clearance" and cf["a"] in ent and cf["b"] in ent \
                and cf["a_option"] in opts(ent[cf["a"]]) and cf["b_option"] in opts(ent[cf["b"]]):
            bad.append(("conflict", cf["kind"], cf["a"], cf["b"]))
    return bad


class Unit374Tests(unittest.TestCase):
    def test_no_twin_beam_on_su24(self):
        for ac in SU24:
            a = rackrules.aircraft_entry(ac)
            for sid, p in a["pylons"].items():
                self.assertEqual(p["racks"], ["SU_MBD3_U6_68"], (ac, sid))
            st = {"id": "W1S2", "members": [], "pair": "W1S3"}
            spec = rackrules.allowed(rackrules.rule(ac, st))
            self.assertEqual(sorted(spec), ["other"])
            self.assertEqual(rackrules.kind_cap(spec["other"], 500.0), 0, ac)       # no Su-24 rack takes two 500 kg bombs any more
            self.assertEqual(rackrules.kind_cap(spec["other"], 273.0), 0, ac)       # nor the 273 kg RBK-250 (MBD3-U6-68: 250 kg per lock)
            self.assertEqual(rackrules.kind_cap(spec["other"], 227.0), 6, ac)

    def test_store_limits_follow_the_chart(self):
        for ac in SU24:
            want = {"W1S2": 2, "W1S3": 2, "W1S5": 1, "W1S6": 1}
            if ac != "wp_su-24a":
                want.update({"W1S7": 2, "W1S8": 2})
            for sid, n in want.items():
                for fam in ("fab-250", "fab-250~1983"):                            # the clearance-dated alias follows the row
                    lim = rackrules.store_limit(ac, {"id": sid, "members": []}, fam)
                    self.assertEqual(lim["count"], n, (ac, sid, fam))
                    self.assertEqual(lim["store"], "FAB-250M-62")
                    self.assertIn("airwar.ru", lim["source"])
            self.assertIsNone(rackrules.store_limit(ac, {"id": "W1S1", "members": []}, "fab-250"))   # glove: x3 by geometry, unchanged

    def test_outer_pylons_are_chart_driven(self):
        with open(os.path.join(config.ROOT, "research", "charts", "G3_eastern.json"), encoding="utf-8") as fh:
            g3 = json.load(fh)
        for ac in ("wp_su-24m", "wp_su-24km"):
            self.assertFalse({"W1S7", "W1S8"} & set(rackrules.aircraft_entry(ac)["pylons"]), ac)   # a pylon entry would let APU-60-2 take bombs
        for sid in ("W1S7", "W1S8"):
            rows = [r for r in g3["wp_su-24m"]["stations"][sid]["cleared"] if r.get("store") == "FAB-250M-62"]
            self.assertEqual([(r["count"], r["rack"]) for r in rows], [(2, "MBD3-U6-68")])

    def test_ussr_inventory_keeps_the_twin_beam_for_other_types(self):
        d = rackrules.load()
        inv = d["inventory"]["USSR"]["SU_MBD3_U2T"]
        self.assertFalse([e for e in inv["evidence"] if e.startswith("wp_su-24")])
        self.assertIn("SU_MBD3_U2T", rackrules.aircraft_entry("wp_mig-27")["pylons"]["W1S1"]["racks"])


@unittest.skipUnless(HAVE, "no built Su-24 sheets in $ALM2_BUILD")
class Sheets374Tests(unittest.TestCase):
    _c = {}

    def load(self, name):
        if name not in self._c:
            with open(os.path.join(ST, name + ".json"), encoding="utf-8") as fh:
                self._c[name] = json.load(fh)
        return self._c[name]

    def entries(self, name, sid, fid):
        st = next((x for x in self.load(name)["stations"] if x["id"] == sid), None)
        f = next((f for f in st["families"] if f["family"] == fid), None) if st else None
        return {e["count"]: e for e in (f["counts"] if f else [])}

    def offered(self, name, sid, fid):
        return sorted(n for n, e in self.entries(name, sid, fid).items() if e["offered"])

    def test_fab250_counts_per_station(self):
        for ac in SU24:
            for sid in ("W1S1", "W1S4"):
                self.assertEqual(max(self.offered(ac, sid, "fab-250")), 3, (ac, sid))
                self.assertEqual(self.entries(ac, sid, "fab-250")[3]["group"], "FAB250MBD3Wing")      # the game's own glove MBD3
            for sid in ("W1S2", "W1S3"):
                self.assertEqual(self.offered(ac, sid, "fab-250"), [1, 2], (ac, sid))
                # TASK_375: x3 on the side-point MBD3 without its inner side frame is rack-overlap before the chart limit
                self.assertIn(self.entries(ac, sid, "fab-250")[3]["geometry"]["status"], ("store_limit", "rack-overlap"))
            for sid in ("W1S5", "W1S6"):
                self.assertEqual(self.offered(ac, sid, "fab-250"), [1], (ac, sid))
                self.assertEqual(self.entries(ac, sid, "fab-250")[2]["geometry"]["status"], "store_limit")
                self.assertFalse(self.offered(ac, sid, "fab-250~1983") + self.offered(ac, sid, "fab-250~1975"), (ac, sid))
        for ac in ("wp_su-24m", "wp_su-24km"):
            for sid in ("W1S7", "W1S8"):
                e = self.entries(ac, sid, "fab-250~1983")
                self.assertEqual(self.offered(ac, sid, "fab-250~1983"), [1, 2], (ac, sid))
                self.assertEqual(e[2]["container"], "alm_rk_mbd3_u6_68")
                self.assertEqual(e[2]["geometry"]["status"], "ok")
                self.assertGreaterEqual(e[2]["geometry"]["ground_m"], 0.15)
                self.assertEqual(e[2]["clears"], [])
            fam = next(f for f in self.load(ac)["families"] if f["id"] == "fab-250~1983")
            self.assertEqual({v["year"] for v in fam["versions"]}, {1983})
        self.assertFalse({"W1S7", "W1S8"} & {s["id"] for s in self.load("wp_su-24a")["stations"]})    # the game's Su-24: 6 stations

    def test_500kg_class_single_on_the_side_points(self):
        for ac in SU24:
            sheet = json.dumps(self.load(ac))
            self.assertNotIn("alm_rk_mbd3_u2t", sheet, ac)
            for sid in ("W1S2", "W1S3"):
                for fid in ("fab-500", "rbk-500", "kab-500", "rbk-250"):
                    if self.entries(ac, sid, fid):
                        self.assertEqual(self.offered(ac, sid, fid), [1], (ac, sid, fid))
            for sid in ("W1S1", "W1S4"):                                            # glove: the game's own twin stays
                self.assertEqual(self.entries(ac, sid, "fab-500")[2]["group"], "FAB500TwinWing")
                self.assertTrue(self.entries(ac, sid, "fab-500")[2]["offered"])

    def test_chart_load_builds(self):
        for ac, load, total in (("wp_su-24m", CHART_16, 16), ("wp_su-24km", CHART_16, 16), ("wp_su-24a", CHART_12, 12)):
            self.assertEqual(sum(n for _, n in load.values()), total)
            self.assertEqual(blocked(self.load(ac), load), [], ac)
            for sid, (fam, n) in load.items():
                g = self.entries(ac, sid, fam)[n]["geometry"]
                self.assertIn(g["status"], ("ok", "close"), (ac, sid))
                self.assertIn(g.get("airframe", "ok"), ("ok", "close"), (ac, sid))

    def test_old_fuselage_loads_not_offered(self):
        for ac in SU24:
            for sid in ("W1S5", "W1S6"):
                load = dict(CHART_12, **{sid: ("fab-250", 2)})
                self.assertIn((sid, "not offered", "store_limit"), blocked(self.load(ac), load), (ac, sid))


if __name__ == "__main__":
    unittest.main()
