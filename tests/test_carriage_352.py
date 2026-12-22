"""TASK_352: carriage of one store per pylon (research / stock), the USAF F-4 adapter alternative, AV-8B+ rack positions merged into
their pylon (alm2/carriage.py, alm2/racks.py, counts n == 1)."""
import json
import os
import unittest

from alm2 import carriage, config, parts, racks

ST = os.path.join(config.BUILD, "stations")


def opt(k, j, store, group="", count=1, rack="", family="mk-82", fcount=None, loadouts=("Strike",), kind="weapon", typ="bomb"):
    return {"id": "%d.%d:%s" % (k, j, store + ("|" + group if group else "")), "system": k, "station": j,
            "value": store + ("|" + group if group else ""), "group": group, "count": count, "rack": rack, "family": family,
            "family_count": fcount or count, "loadouts": list(loadouts), "kind": kind,
            "variants": [{"store": store, "type": typ, "round": ""}]}


def fam(fid, options, typ="bomb", cap=1):
    return {"family": fid, "name": fid.upper(), "type": typ, "stepper": typ in ("bomb", "airdepthcharge"), "default": "usn_" + fid,
            "versions": ["usn_" + fid], "options": options, "cap": cap, "counts": []}


def station(sid, side, x, members, options, families, kind="pylon"):
    return {"id": sid, "order": 0, "name": sid, "side": side, "pair": "", "bay": False, "kind": kind, "pos_m": [x, -0.8, 0.0],
            "members": [{"system": 1, "station": m} for m in members], "options": [{"id": "empty"}] + options, "families": families,
            "stock_name": "", "capacity": 1}


class SingleModeTests(unittest.TestCase):
    def test_stock_rules(self):
        direct = station("W1S1", "L", -2.0, [1], [opt(1, 1, "usn_mk-82"), opt(1, 1, "usn_mk-82", "TER", 3, "TER")], [fam("mk-82", [], cap=3)])
        self.assertEqual(carriage.single_mode("x", direct)["basis"], "stock:direct")
        ter = station("W1S1", "L", -2.0, [1], [opt(1, 1, "usn_mk-82", "TER", 3, "TER")], [fam("mk-82", [], cap=3)])
        self.assertEqual(carriage.single_mode("x", ter)["mode"], "TER")
        mer = station("W1S1", "L", -2.0, [1], [opt(1, 1, "usn_mk-82", "MER", 6, "MER")], [fam("mk-82", [], cap=6)])
        self.assertEqual(carriage.single_mode("x", mer)["mode"], "MER")
        # a missile launcher named like a TER is no bomb rack (helicopter "TERAGM114"): direct
        heli = station("W1S1", "L", -1.0, [1], [opt(1, 1, "usa_agm-114k", "TERAGM114", 2, "TER", "agm-114", typ="missile"),
                                               opt(1, 1, "usn_mk-54_dc", family="mk-54", typ="airdepthcharge")],
                       [fam("agm-114", [], "missile"), fam("mk-54", [], "airdepthcharge")])
        self.assertEqual(carriage.single_mode("x", heli)["mode"], "direct")
        bay = dict(ter, bay=True)
        self.assertEqual(carriage.single_mode("x", bay)["mode"], "direct")

    def test_research_rules(self):
        inb = station("W1S3", "L", -2.07, [3], [opt(1, 3, "usn_mk-82", "TER", 3, "TER")], [fam("mk-82", [], cap=3)])
        self.assertEqual(carriage.single_mode("usaf_f-4e", inb), {"mode": "direct", "basis": "research", "rule": "usaf_f4_mau12", "max_count": 0})
        m = carriage.single_mode("usn_f-4j", inb)
        self.assertEqual((m["mode"], m["rule"], m["max_count"]), ("TER", "usn_f4_lau17", 3))
        outb = station("W1S1", "L", -3.3, [1], [opt(1, 1, "usn_mk-82", "MER", 6, "MER")], [fam("mk-82", [], cap=6)])
        self.assertEqual(carriage.single_mode("usn_f-4j", outb)["basis"], "stock:rack")      # only the inboard pylons are named
        self.assertEqual(carriage.single_mode("usmc_av-8b+", outb)["rule"], "av8b_bru36")    # every wing pylon of the AV-8B family
        center = dict(outb, side="C")
        self.assertEqual(carriage.single_mode("usmc_av-8b+", center)["basis"], "stock:rack")

    def test_adapter_spec_and_direct_part(self):
        inb = station("W1S3", "L", -2.07, [3], [opt(1, 3, "usn_gbu-10", "GBU10", family="gbu-10"), opt(1, 3, "usn_agm-45", "LAU-34", family="agm-45", typ="missile"),
                                                opt(1, 3, "usn_mk-82", "TER", 3, "TER")], [fam("mk-82", [], cap=3)])
        rail = station("W1S10", "L", -2.37, [10], [opt(1, 10, "usn_aim-9m", family="aim-9", typ="missile")], [])
        far = station("W1S15", "L", -3.31, [15], [opt(1, 15, "usaf_tank", family="tank", typ="fueltank")], [])
        c = lambda sid, g="*", rack="": {"station": sid, "option": "", "group": g, "rack": rack, "member": ""}
        sheet = {"stations": [rail, inb, far], "parts": [
            {"name": "MAU-12", "shown_when": [c("W1S3", "LAU-34")], "hidden_when": []},
            {"name": "MAU-12_Adapter", "shown_when": [c("W1S3", "GBU10"), c("W1S3", "TER"), c("W1S3", "", "TER")], "hidden_when": []},
            {"name": "MAU-12_LAU-7", "shown_when": [c("W1S10"), c("W1S15")], "hidden_when": []}]}
        spec = carriage.adapter_spec("usaf_f-4e", sheet, inb)
        self.assertEqual((spec["group"], spec["when"]), ("GBU10", ["W1S10"]))       # the tank station 1.2 m out is no rail
        self.assertIsNone(carriage.adapter_spec("usn_f-4j", sheet, inb))
        added = carriage.add_part_conditions("usaf_f-4e", [inb], sheet["parts"])
        self.assertEqual(added, [("W1S3", "MAU-12")])
        mau = sheet["parts"][0]
        self.assertTrue(parts.cond_holds(mau["shown_when"][-1], {"W1S3": {"mount": "group", "group": "", "in_memory": False, "option": "", "parts_option": ""}}))
        self.assertFalse(any(parts.cond_holds(x, {"W1S3": inb["options"][3]}) for x in mau["shown_when"]))   # stock TER as before

    def test_label(self):
        self.assertEqual([carriage.label({"rack": r}) for r in ("", "TER", "MER", "other")], ["pylon", "TER", "MER", "rack"])
        self.assertEqual(carriage.label({"rack": "TER"}, bay=True), "bay")


def ter_aircraft():
    """A TER modelled as three game stations 2-4 under the pylon 1, and a rail 5 next to it."""
    pos = {1: [-0.0293, -0.0095, -0.0024], 2: [-0.0293, -0.0160, -0.0058], 3: [-0.0339, -0.0121, -0.0058], 4: [-0.0247, -0.0121, -0.0058],
           5: [-0.0200, -0.0100, 0.0050]}
    return {"name": "test_jet", "weapon_systems": [{"index": 1, "hardpoint": True, "groups": [],
                                                    "stations": [{"index": j, "position": p, "rotation": [0.0, 0.0, 0.0]} for j, p in pos.items()]}]}


def ter_sheet():
    mk = lambda j: opt(1, j, "usn_mk-82")
    pyl = station("W1S1", "L", -1.97, [1, 2], [opt(1, 1, "usn_pod", family="pod", typ="container", kind="pod"), mk(2)],
                  [fam("pod", ["1.1:usn_pod"], "container"), fam("mk-82", ["1.2:usn_mk-82"])])
    s3 = station("W1S3", "L", -2.28, [3], [mk(3)], [fam("mk-82", ["1.3:usn_mk-82"])])
    s4 = station("W1S4", "L", -1.66, [4], [mk(4)], [fam("mk-82", ["1.4:usn_mk-82"])])
    rail = station("W1S5", "L", -1.34, [5], [opt(1, 5, "usn_aim-9m", family="aim-9", typ="missile")], [fam("aim-9", ["1.5:usn_aim-9m"], "missile")])
    for st, sid in ((pyl, "W1S1"), (s3, "W1S3"), (s4, "W1S4")):
        for f in st["families"]:
            f["counts"] = [{"count": 1, "offered": True, "system": 1, "station": int(sid[3:]) if f["family"] == "pod" or sid != "W1S1" else 1,
                            "rack": "", "group": "", "source": "station_point", "option": "", "clears": [], "carriage": "pylon"}]
    return {"aircraft": "test_jet", "stations": [s3, pyl, s4, rail],
            "presets": [{"name": "Strike", "nation": "", "picks": [{"station": "W1S3", "option": "1.3:usn_mk-82"},
                                                                   {"station": "W1S1", "option": "1.2:usn_mk-82"},
                                                                   {"station": "W1S4", "option": "1.4:usn_mk-82"}], "hide": []},
                        {"name": "Pod", "nation": "", "picks": [{"station": "W1S1", "option": "1.1:usn_pod"}, {"station": "W1S5", "option": "1.5:usn_aim-9m"}], "hide": ["Ter"]}],
            "conflicts": [{"a": "W1S4", "a_option": "1.4:usn_mk-82", "b": "W1S5", "b_option": "1.5:usn_aim-9m", "kind": "overlap", "enforce": True},
                          {"a": "W1S3", "a_option": "1.3:usn_mk-82", "b": "W1S1", "b_option": "1.1:usn_pod", "kind": "overlap", "enforce": True}],
            "parts": [{"name": "Ter", "shown_when": [{"station": "W1S3", "option": "", "group": "*", "rack": "", "member": ""},
                                                     {"station": "W1S1", "option": "1.2:usn_mk-82", "group": "", "rack": "", "member": ""}], "hidden_when": []}],
            "geometry": {"airframe": []}, "notes": [], "strip": {"points": [{"station": "W1S3"}, {"station": "W1S1"}, {"station": "W1S4"}]}}


class RackMergeTests(unittest.TestCase):
    def test_detect_and_merge(self):
        ac, sh = ter_aircraft(), ter_sheet()
        found = racks.detect(ac, sh["stations"], sh["presets"])
        self.assertEqual(len(found), 1)
        r = found[0]
        self.assertEqual((r["pylon"], r["bottom"], r["shoulders"], r["station"]), ("1.1", "1.2", ["1.3", "1.4"], "W1S1"))
        racks.augment(ac, sh["stations"], sh["presets"], found)
        rep = racks.merge(sh, ac, found)
        self.assertEqual(rep["problems"], [])
        self.assertEqual([st["id"] for st in sh["stations"]], ["W1S1", "W1S5"])               # the positions are members, no squares
        pyl = sh["stations"][0]
        self.assertEqual([m["station"] for m in pyl["members"]], [1, 2, 3, 4])
        self.assertEqual([o["id"] for o in pyl["options"][1:]], ["1.1:usn_pod"])                # position options left the sheet
        mk = next(f for f in pyl["families"] if f["family"] == "mk-82")
        self.assertEqual([(e["count"], e.get("carriage")) for e in mk["counts"]], [(1, "pylon"), (2, "TER"), (3, "TER")])
        e2, e3 = mk["counts"][1], mk["counts"][2]
        self.assertEqual(e2["rack_positions"], ["1.3", "1.4"])                                    # 2 = the shoulders
        self.assertEqual((e3["source"], e3["rack_positions"], e3["station"], e3["in_memory"]), ("stock", ["1.2", "1.3", "1.4"], 1, True))
        self.assertAlmostEqual(e3["unit_positions"][0][1], -0.0065, places=4)                     # the bottom, relative to the pylon
        self.assertIn({"count": 0, "family": "", "option": "1.5:usn_aim-9m", "station": "W1S5"}, e2["clears"])   # shoulder 4 vs the rail
        self.assertEqual(sh["conflicts"], [])                                                     # inside the pylon / folded into clears
        self.assertEqual(sh["presets"][0]["picks"], [{"station": "W1S1", "option": "@mk-82|usn_mk-82|3"}])
        ter = sh["parts"][0]["shown_when"]
        self.assertIn({"station": "W1S1", "option": "", "group": "", "rack": "TER", "member": ""}, ter)
        self.assertTrue(parts.cond_holds(ter[0], {"W1S1": e2}) or parts.cond_holds(ter[1], {"W1S1": e2}))
        self.assertFalse(any(parts.cond_holds(c, {"W1S1": mk["counts"][0]}) for c in ter))       # one store: no TER
        self.assertEqual([p["station"] for p in sh["strip"]["points"]], ["W1S1"])


@unittest.skipUnless(os.path.isfile(os.path.join(ST, "usmc_av-8b+.json")), "generated sheets not there")
class GeneratedTests(unittest.TestCase):
    def load(self, n):
        with open(os.path.join(ST, n + ".json"), encoding="utf-8") as fh:
            return json.load(fh)

    def test_av8b_one_station_per_pylon(self):
        for n in ("usmc_av-8b+", "mm_av-8b_plus"):
            s = self.load(n)
            if s["revision"] < 11:
                return
            members = [m["station"] for st in s["stations"] for m in st["members"]]
            for j in range(18, 30):
                self.assertEqual(members.count(j), 1, (n, j))
            inner = next(st for st in s["stations"] if st["id"] == "W1S5")
            mk = next(f for f in inner["families"] if f["family"] == "mk-82")
            self.assertEqual([(e["count"], e["carriage"], e["station"]) for e in mk["counts"]], [(1, "pylon", 5), (2, "TER", 5), (3, "TER", 5)])
            self.assertEqual(inner["rack_positions"], ["1.19", "1.18", "1.20"])
            self.assertFalse([x for x in s["notes"] if x["kind"] == "rack_merge_problem"])
            # stock presets: every pick resolves, and the part rules give each stock loadout's own hide list as before the merge
            with open(os.path.join(config.BUILD, "stations_merge", n + ".json"), encoding="utf-8") as fh:
                pre = json.load(fh)

            def ok(sheet):
                good = 0
                for pr in sheet["presets"]:
                    pk = {}
                    for p in pr["picks"]:
                        st = next(x for x in sheet["stations"] if x["id"] == p["station"])
                        if p["option"].startswith("@"):
                            f, _, c = p["option"][1:].split("|")[:3]
                            pk[p["station"]] = next(e for e in next(x for x in st["families"] if x["family"] == f)["counts"] if e["count"] == int(c))
                        else:
                            pk[p["station"]] = next(o for o in st["options"] if o["id"] == p["option"])
                    want = {h for h in pr["hide"] if any(r["name"] == h for r in sheet["parts"])}
                    got = {r["name"] for r in sheet["parts"] if not parts.part_visible(r, pk, set(pr["hide"]))}
                    good += want == got
                return good
            self.assertEqual(ok(s), ok(pre))

    def test_f4_carriage(self):
        s = self.load("usaf_f-4e")
        if s["revision"] < 11:
            return
        inb = next(st for st in s["stations"] if st["id"] == "W1S3")
        e1 = next(e for f in inb["families"] if f["family"] == "mk-82" for e in f["counts"] if e["count"] == 1)
        self.assertEqual((e1["carriage"], e1["group"], e1["source"]), ("pylon", "", "station_point"))
        self.assertEqual((e1["adapter"]["group"], e1["adapter"]["when"], e1["adapter"]["carriage"]), ("GBU10", ["W1S10", "W1S12"], "adapter"))
        n = self.load("usn_f-4j")
        inb = next(st for st in n["stations"] if st["id"] == "W1S3")
        mk = next(f for f in inb["families"] if f["family"] == "mk-82")
        if os.path.isfile(os.path.join(config.ROOT, "research", "rack_research.json")):
            # TASK_359: research (NATOPS chart) - one store direct on the multiple weapons adapter, 2-3 on the TER
            self.assertEqual([(e["count"], e["carriage"]) for e in mk["counts"]], [(1, "pylon"), (2, "TER"), (3, "TER")])
        else:
            self.assertEqual([(e["count"], e["carriage"]) for e in mk["counts"]], [(1, "TER"), (2, "TER"), (3, "TER")])
            self.assertEqual(len(mk["counts"][0]["unit_positions"]), 1)

    def test_every_entry_has_a_carriage(self):
        for f in sorted(os.listdir(ST))[:80]:
            s = self.load(f[:-5])
            if s["revision"] < 11:
                return
            for st in s["stations"]:
                for fa in st["families"]:
                    for e in fa["counts"]:
                        # "part": the one entry of a part store's family (ALM 3.7.19, FORMAT.md 15a)
                        self.assertIn(e.get("carriage"), ("pylon", "TER", "MER", "rack", "bay", "part"), (f, st["id"], fa["family"]))


if __name__ == "__main__":
    unittest.main()
