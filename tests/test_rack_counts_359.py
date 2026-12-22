"""TASK_359: every bomb rack offers its full count; research/rack_research.json rules (allowed racks, single-store rule, weight
limits with the 5 % tolerance, adapter_with_aim9) - alm2/rackrules.py, counts, racks, build."""
import json
import os
import tempfile
import unittest

from alm2 import config, rackrules
from alm2 import charts

ST = os.path.join(config.BUILD, "stations")
HAVE_RESEARCH = os.path.isfile(rackrules.PATH)


def opt(k, j, store, group="", count=1, rack="", family="mk-82", fcount=None):
    return {"id": "%d.%d:%s" % (k, j, store + ("|" + group if group else "")), "system": k, "station": j, "group": group,
            "count": count, "rack": rack, "family": family, "family_count": fcount or count,
            "variants": [{"store": store}]}


def station(sid, options, side="L", pair="", bay=False, kind="pylon", members=(1,)):
    return {"id": sid, "side": side, "pair": pair, "bay": bay, "kind": kind, "options": [{"id": "empty"}] + options,
            "members": [{"system": 1, "station": m} for m in members]}


STORES = {"usn_mk-82": {"type": "bomb"}, "usn_mk-83": {"type": "bomb"}, "usn_aim-9m": {"type": "missile"},
          "usa_agm-114k": {"type": "missile"},
          "usn_ter_mk82_3": {"type": "container", "round": "usn_mk-82", "attachments": [{}, {}, {}]}}
AC = {"name": "x", "weapon_systems": [{"index": 1, "groups": [{"name": "TWIN", "positions": [[0, 0, 0], [0, 0, 1]]},
                                                              {"name": "MBD", "positions": [[0, 0, i] for i in range(4)]}]}]}


class StationRackTests(unittest.TestCase):
    def test_racks_and_capacity(self):
        ter = station("W1S1", [opt(1, 1, "usn_mk-82", "TER", 3, "TER"), opt(1, 1, "usn_mk-83", family="mk-83")])
        self.assertEqual(rackrules.station_racks(AC, ter, None, STORES), {"TER": 3})
        # a TER of 2 (TERBL755) is still a TER: 3
        ter2 = station("W1S1", [opt(1, 1, "usn_mk-82", "TERBL755", 2, "TER")])
        self.assertEqual(rackrules.capacity(rackrules.station_racks(AC, ter2, None, STORES)), 3)
        mer_pair = station("W1S2", [opt(1, 2, "usn_mk-82", "MER", 6, "MER")], side="R")
        self.assertEqual(rackrules.station_racks(AC, ter, mer_pair, STORES), {"TER": 3, "MER": 6})   # the mirror's racks too
        other = station("W1S1", [opt(1, 1, "usn_mk-82", "TWIN", 2, "other"), opt(1, 1, "usn_mk-82", "MBD", 3, "other")])
        self.assertEqual(rackrules.station_racks(AC, other, None, STORES), {"other": 4})              # the MBD group holds 4
        cont = station("W1S1", [opt(1, 1, "usn_ter_mk82_3", "", 1, "TER")])
        self.assertEqual(rackrules.station_racks(AC, cont, None, STORES), {"TER": 3})
        # missile launchers are no bomb racks (helicopter TERAGM114, AIM-9 twin); bays and buoys have none
        heli = station("W1S1", [opt(1, 1, "usa_agm-114k", "TERAGM114", 2, "TER", "agm-114"), opt(1, 1, "usn_aim-9m", "TWIN", 2, "other", "aim-9")])
        self.assertEqual(rackrules.station_racks(AC, heli, None, STORES), {})
        self.assertEqual(rackrules.station_racks(AC, dict(ter, bay=True), None, STORES), {})
        self.assertEqual(rackrules.capacity({}), 0)


class ResearchRuleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="alm359_")
        self.path = os.path.join(self.tmp, "rack_research.json")
        data = {"racks": {"US_TER": {"name": "TER-9/A triple ejector rack", "capacity": 3, "max_store_kg": 454},
                          "US_MER": {"name": "MER-10", "capacity": 6, "max_store_kg": 454},
                          "US_BRU3A": {"name": "BRU-3A/A (F-111 multiple ejector rack)", "capacity": 6, "max_store_kg": 340},
                          "US_BRU33": {"name": "BRU-33/A twin ejector rack", "capacity": 2, "max_store_kg": 454},
                          "SU_MBD": {"name": "MBD3-U6-68 multiple bomb beam", "capacity": 6},
                          "X_KIND": {"name": "anything", "kind": "MER", "capacity": 4}},
                "_excluded": {"tornado": "MW-1 dispenser positions, not bomb racks"},
                "aircraft": {"ac1": {"pylons": {
                    "W1S1": {"single": "direct", "racks": ["US_TER"], "max_kg": 907, "adapter_with_aim9": True},
                    "1.3": {"single": "rack", "racks": ["US_MER", "US_TER"], "max_kg": None},
                    "W1S5": {"single": "direct", "racks": []},
                    "W1S6": {"single": "rack", "racks": ["SU_MBD", "US_BRU33"]},
                    "W1S7": {"single": "direct"}}}}}
        with open(self.path, "w") as fh:
            json.dump(data, fh)

    def test_kinds(self):
        recs = rackrules.load(self.path)["racks"]
        self.assertEqual({k: rackrules.rack_kind(k, v) for k, v in recs.items()},
                         {"US_TER": "TER", "US_MER": "MER", "US_BRU3A": "MER", "US_BRU33": "other", "SU_MBD": "other", "X_KIND": "MER"})
        self.assertEqual(rackrules.rack_kind("BRU-42/A"), "TER")
        self.assertEqual(rackrules.rack_kind("BRU-41"), "MER")

    def test_rule_lookup_allowed_single(self):
        p = self.path
        s1 = station("W1S1", [])
        r1 = rackrules.rule("ac1", s1, path=p)
        self.assertEqual(rackrules.allowed(r1, p), {"TER": {"capacity": 3, "max_store_kg": 454.0, "racks": ["US_TER"],
                                                    "by_rack": [[3, 454.0, None]]}})       # TASK_361: by_rack
        self.assertEqual((rackrules.single(r1, path=p), rackrules.max_kg(r1), rackrules.adapter_with_aim9(r1)), ("direct", 907.0, True))
        # by game station k.j; `rack` = the first listed rack kind the pylon has
        s3 = station("W1S9", [], members=(3,))
        r3 = rackrules.rule("ac1", s3, path=p)
        self.assertEqual(rackrules.single(r3, {"MER", "TER"}, p), "MER")
        self.assertEqual(rackrules.single(r3, {"TER"}, p), "TER")
        self.assertIsNone(rackrules.max_kg(r3))
        self.assertIsNone(rackrules.adapter_with_aim9(r3))
        # no rack at all; no racks key = no restriction
        self.assertEqual(rackrules.allowed(rackrules.rule("ac1", station("W1S5", []), path=p), p), {})
        self.assertIsNone(rackrules.allowed(rackrules.rule("ac1", station("W1S7", []), path=p), p))
        # a station without an entry uses its mirror's
        right = station("W1S2", [], side="R", pair="W1S1")
        self.assertIs(rackrules.rule("ac1", right, [s1, right], p), r1)
        self.assertIsNone(rackrules.rule("ac1", dict(s1, bay=True), path=p))
        self.assertIsNone(rackrules.rule("ac2", s1, path=p))
        self.assertEqual((rackrules.status("ac1", p), rackrules.status("ac2", p), rackrules.status("ac1", p + ".none")), ("ok", "absent", "missing"))
        self.assertEqual(rackrules.status("tornado", p), "excluded")
        r6 = rackrules.rule("ac1", station("W1S6", []), path=p)
        self.assertEqual(rackrules.single(r6, {"other", "TER", "MER"}, p), "other")
        self.assertEqual(rackrules.allowed(r6, p)["other"]["max_store_kg"], None)      # one of the other racks has no limit

    def test_research_cap(self):
        al = {"TER": {"capacity": 3}, "other": {"capacity": 6}}
        self.assertEqual(rackrules.research_cap(al, {"MER": 6}), 3)                 # no other rack on the airframe: TER only
        self.assertEqual(rackrules.research_cap(al, {"other": 4}), 4)               # the airframe's other rack, at most its size
        self.assertEqual(rackrules.research_cap({"MER": {"capacity": 5}}, {}), 5)   # F-5E MER-5E
        self.assertEqual(rackrules.research_cap({}, {"TER": 3}), 0)

    def test_weigh_tolerance(self):
        m = {"usn_mk-83": 459.0, "usn_mk-82": 241.0, "usn_mk-82_air": 340.0}
        self.assertEqual(rackrules.weigh(2, ["usn_mk-83"], m, 907), ([], ["usn_mk-83"]))     # 918 kg: within 5 % of 907
        self.assertEqual(rackrules.weigh(3, ["usn_mk-83"], m, 907), (["usn_mk-83"], []))
        self.assertEqual(rackrules.weigh(3, ["usn_mk-82", "usn_mk-82_air"], m, 907), (["usn_mk-82_air"], []))
        self.assertEqual(rackrules.weigh(1, ["usn_mk-83", "usn_mk-82"], m, None, 454), ([], ["usn_mk-83"]))   # per rack station
        self.assertEqual(rackrules.weigh(1, ["usn_mk-82"], m, None, None), ([], []))
        self.assertEqual(rackrules.limit_text(907, 454), "907 kg pylon limit and 454 kg per rack station")


class PruneTests(unittest.TestCase):
    def test_clears_naming_an_entry_that_is_not_offered_are_dropped(self):
        from alm2 import build
        e = lambda n, off, clears: {"count": n, "offered": off, "clears": clears}
        sheet = {"stations": [
            {"id": "A", "families": [{"family": "f", "counts": [e(2, True, [{"station": "B", "option": "", "family": "g", "count": 2},
                                                                       {"station": "B", "option": "", "family": "g", "count": 3},
                                                                       {"station": "B", "option": "1.2:x", "family": "", "count": 0}])]}]},
            {"id": "B", "families": [{"family": "g", "counts": [e(2, True, []), e(3, False, [])]}]}]}
        self.assertEqual(build.prune_dead_clears(sheet), 1)
        self.assertEqual([(c["family"], c["count"]) for c in sheet["stations"][0]["families"][0]["counts"][0]["clears"]], [("g", 2), ("", 0)])


class ResearchPartConditionTests(unittest.TestCase):
    def test_ter_rack_condition_dropped_on_adapter_pylons(self):
        from alm2 import carriage, parts
        from tests.test_carriage_352 import opt as o2, station as st2, fam as fam2
        tmp = tempfile.mkdtemp(prefix="alm359_")
        path = os.path.join(tmp, "rr.json")
        with open(path, "w") as fh:
            json.dump({"racks": {"US_TER": {"name": "TER", "capacity": 3}},
                       "aircraft": {"usaf_f-4e": {"pylons": {"W1S3": {"single": "direct", "racks": ["US_TER"], "adapter_with_aim9": False}}}}}, fh)
        inb = st2("W1S3", "L", -2.07, [3], [o2(1, 3, "usn_gbu-10", "GBU10", family="gbu-10"), o2(1, 3, "usn_mk-82", "TER", 3, "TER")],
                  [fam2("mk-82", [], cap=3)])
        rail = st2("W1S10", "L", -2.37, [10], [o2(1, 10, "usn_aim-9m", family="aim-9", typ="missile")], [])
        c = lambda sid, g="*", rack="": {"station": sid, "option": "", "group": g, "rack": rack, "member": ""}
        prts = [{"name": "MAU-12", "shown_when": [c("W1S3", "")], "hidden_when": [], "mode": "rule", "default": "hidden"},
                {"name": "MAU-12_Adapter", "shown_when": [c("W1S3", "GBU10"), c("W1S3", "TER"), c("W1S3", "", "TER")], "hidden_when": [], "mode": "rule", "default": "hidden"},
                {"name": "TER_Rack_Left", "shown_when": [c("W1S3", "TER"), c("W1S3", "", "TER")], "hidden_when": [], "mode": "rule", "default": "hidden"},
                {"name": "MAU-12_LAU-7", "shown_when": [c("W1S10")], "hidden_when": [], "mode": "rule", "default": "hidden"}]
        before = {(o["id"], r["name"]): parts.part_visible(r, {"W1S3": o}) for o in inb["options"][1:] for r in prts}
        changed = carriage.research_part_conditions("usaf_f-4e", [rail, inb], prts, research_path=path)
        self.assertEqual(sorted(changed), [("W1S3", "MAU-12_Adapter"), ("W1S3", "TER_Rack_Left")])
        after = {(o["id"], r["name"]): parts.part_visible(r, {"W1S3": o}) for o in inb["options"][1:] for r in prts}
        self.assertEqual(before, after)                                            # stock options show the same parts
        ter_box = {"mount": "container", "group": "", "in_memory": True, "rack": "TER", "option": "", "parts_option": "", "source_group": ""}
        self.assertEqual([r["name"] for r in prts if parts.part_visible(r, {"W1S3": ter_box})], ["MAU-12"])   # base TER on the MAU-12
        self.assertEqual(carriage.research_part_conditions("usn_f-4j", [rail, inb], prts, research_path=path), [])


@unittest.skipUnless(os.path.isfile(os.path.join(ST, "usn_f-4j.json")), "no generated sheets")
class GeneratedRackTests(unittest.TestCase):
    def load(self, name):
        with open(os.path.join(ST, name + ".json"), encoding="utf-8") as fh:
            return json.load(fh)

    def fam(self, s, sid, fid):
        st = next(x for x in s["stations"] if x["id"] == sid)
        return st, next(f for f in st["families"] if f["family"] == fid)

    def test_every_stock_count_still_offered(self):
        for f in sorted(os.listdir(ST)):
            s = self.load(f[:-5])
            for st in s["stations"]:
                for fa in st["families"]:
                    if not fa["counts"]:
                        continue
                    # a stock count rack_research store_limits drops on purpose (drop_stock: true; the H-6 LS-6 x4) is not a loss
                    offered = {e["count"] for e in fa["counts"] if e["offered"] or e["geometry"].get("status") == "store_limit"}
                    stock = {o["family_count"] for o in st["options"][1:] if o["id"] in fa["options"]}
                    self.assertFalse(stock - offered, (f, st["id"], fa["family"]))

    def test_f4j_inboard_full_ter(self):
        _, fa = self.fam(self.load("usn_f-4j"), "W1S3", "mk-83")
        # TER pylon: every count the TER holds (stock had x1 only); research: one store direct (NATOPS), 2-3 on the TER
        self.assertEqual([(e["count"], e["carriage"]) for e in fa["counts"]], [(1, "pylon"), (2, "TER"), (3, "TER")])
        self.assertTrue(fa["counts"][0]["offered"] and fa["counts"][1]["offered"])
        x3 = fa["counts"][2]                                   # TASK_366: x3 Mk 83 (1,377 kg) is over the charted capacity when the chart's
        self.assertTrue(x3["offered"] or (x3["geometry"]["status"] == "max_kg" and x3["geometry"]["failed"][-1]["source"] == "chart"))

    def test_av8b_rack_positions_full_count(self):
        s = self.load("usmc_av-8b+")
        _, fa = self.fam(s, "W1S25", "bme-330")
        self.assertEqual([e["count"] for e in fa["counts"] if e["offered"]], [1, 2, 3])
        e2 = next(e for e in fa["counts"] if e["count"] == 2)
        self.assertEqual((e2["carriage"], len(e2["rack_positions"]), len(e2["unit_positions"])), ("TER", 2, 2))

    @classmethod
    def setUpClass(cls):
        cm = charts.frozen()                      # the station loops below look up charts many times: check the folder once
        cm.__enter__()
        cls.addClassCleanup(cm.__exit__, None, None, None)

    @unittest.skipUnless(HAVE_RESEARCH, "no research/rack_research.json")
    def test_research_racks_and_weights(self):
        d = rackrules.load()
        tol = 1.0 + rackrules.TOLERANCE
        checked = 0
        for name, a in sorted(d["aircraft"].items()):
            p = os.path.join(ST, name + ".json")
            if not os.path.isfile(p):
                continue
            s = self.load(name)
            masses = {v["store"]: v["unit_mass_kg"] for f in s["families"] for v in f["versions"]}
            for st in s["stations"]:
                if charts.station(name, st, s["stations"]) is not None:
                    continue                                   # TASK_366: a charted station follows its chart (test_charts_366)
                r = rackrules.rule(name, st, s["stations"])
                al = rackrules.allowed(r)
                mk = rackrules.max_kg(r)
                for fa in st["families"]:
                    if not fa["stepper"]:
                        continue
                    for e in fa["counts"]:
                        if not e["offered"] or e["source"] == "stock" or e["stock_options"]:
                            continue
                        checked += 1
                        if al is not None and e["rack"]:
                            self.assertIn(e["rack"], al, (name, st["id"], fa["family"], e["count"]))    # rule 4
                        ok = [v for v in fa["versions"] if v not in e.get("over_max_kg", [])]
                        self.assertTrue(ok, (name, st["id"], fa["family"], e["count"]))
                        if mk:
                            self.assertTrue(all(e["count"] * masses[v] <= mk * tol + 1e-6 for v in ok), (name, st["id"], fa["family"], e["count"]))
        self.assertGreater(checked, 50)
        self.assertFalse(any(n["kind"] == "rack_research_missing" for n in self.load("usn_f-4j")["notes"]))

    @unittest.skipUnless(HAVE_RESEARCH, "no research/rack_research.json")
    def test_research_examples(self):
        # Chilean Mirage 5 / 50: TASK_361 - the French 4-bomb RPK was drawn by the model's TER (draw_as); TASK_370 - the RPK has its own
        # model: x2 and x4 on the RPK (its own capacity); TASK_372 (user 2026-12-07, stock_counts_on_rack): the stock TER x3 is drawn on the
        # RPK too (the stock preset keeps its TER option)
        _, fa = self.fam(self.load("ch_mirage_vc"), "W1S3", "mk-82")
        self.assertEqual([(e["count"], e["carriage"], e.get("container")) for e in fa["counts"] if e["offered"]],
                         [(1, "pylon", ""), (2, "rack", "alm_rk_rpk"), (3, "rack", "alm_rk_rpk"), (4, "rack", "alm_rk_rpk")])
        self.assertTrue(next(e for e in fa["counts"] if e["count"] == 3)["stock_options"])
        # CF-18: TASK_364 - Canada's MER restored (user_ai): generated MER x4 / x5 between the stock MER x3 and x6; the stock loads stay
        s = self.load("rcaf_cf-18")
        _, fa = self.fam(s, "W1S2", "mk-82")
        self.assertEqual([e["count"] for e in fa["counts"] if e["rack"] == "MER" and e["offered"]], [3, 4, 5, 6])
        self.assertTrue(all(e["offered"] for e in fa["counts"] if e["stock_options"]))
        # TASK_366: on a charted station C includes the heaviest stock load, so no stock option is over it
        self.assertTrue(any(n["kind"] == "stock_over_max_kg" for n in s["notes"]) or charts.station("rcaf_cf-18", self.fam(s, "W1S2", "mk-82")[0], s["stations"]))
        # USAF F-4E (adapter_with_aim9 true): one store with the adapter alternative; Greek F-4E (false): none
        _, fa = self.fam(self.load("usaf_f-4e"), "W1S3", "mk-82")
        self.assertIn("adapter", fa["counts"][0])
        _, fa = self.fam(self.load("gre_f-4e"), "W1S3", "mk-82")
        self.assertNotIn("adapter", fa["counts"][0])
        # AV-8B+: 2 x Mk 83 (918 kg) passes the 907 kg pylon only with the tolerance (noted)
        s = self.load("usmc_av-8b+")
        self.assertTrue(any(n["kind"] == "rack_cap_tolerance" and "mk-83 x2" in n["detail"] for n in s["notes"]))


if __name__ == "__main__":
    unittest.main()
