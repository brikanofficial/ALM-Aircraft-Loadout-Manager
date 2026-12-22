"""Compact row / internal-stores data (FORMAT.md 13, revision 7, TASK_34).  Synthetic sheets + the generated reference aircraft."""
import json
import os
import unittest

from alm2 import config, layout


def st(sid, name, x, y=-0.5, z=0.0, kind="pylon", fams=1, opts=1, order=0):
    side = "C" if abs(x) < 0.02 else ("L" if x < 0 else "R")
    return {"id": sid, "name": name, "pos_m": [x, y, z], "kind": kind, "side": side, "order": order, "capacity": 1,
            "families": [{"family": "f%d" % i, "counts": [], "options": ["o%d" % i]} for i in range(fams)],   # stock families have options (TASK_366: options [] = chart-added)
            "options": [{"id": "empty", "variants": []}] + [{"id": "o%d" % i, "variants": [{"mass_kg": 100.0}]} for i in range(opts)]}


def conflict(a, b, enforce=True):
    return {"a": a, "a_option": "o0", "b": b, "b_option": "o0", "kind": "overlap", "enforce": enforce}


def sheet(stations, conflicts=(), presets=()):
    for i, s in enumerate(sorted(stations, key=lambda s: (s["pos_m"][0], -s["pos_m"][2])), 1):
        s["order"] = i
    return {"stations": stations, "conflicts": list(conflicts), "presets": list(presets), "families": [],
            "buoys": {"types": []}}


def row_text(sh):
    by = {s["id"]: s for s in sh["stations"]}
    out = []
    for r in sh["layout"]["row"]:
        if r["kind"] == "station":
            out.append(r["short"] + ("[" + "|".join(by[i]["short"] for i in r["slots"]) + "]" if r["slots"] else "")
                       + ("{" + ",".join(r["pods"]) + "}" if r.get("pods") else ""))
        else:
            out.append(r["kind"])
    return " ".join(out)


class GroupingTests(unittest.TestCase):
    def test_clash_within_0_7_makes_a_side_slot_under_the_bigger_pylon(self):
        sh = sheet([st("a", "Left 3", -3.3, fams=1), st("b", "Left 2", -3.0, fams=6, opts=8), st("c", "Left 1", -2.7, fams=1),
                    st("d", "Right 1", 2.7, fams=1), st("e", "Right 2", 3.0, fams=6, opts=8), st("f", "Right 3", 3.3, fams=1)],
                   [conflict("a", "b"), conflict("b", "c"), conflict("d", "e"), conflict("e", "f")])
        layout.apply(sh, {})
        self.assertEqual(row_text(sh), "L2[L3|L1] R2[R1|R3]")
        a = next(s for s in sh["stations"] if s["id"] == "a")
        self.assertEqual((a["row"], a["slot_of"], a["slot_order"]), ("slot", "b", 1))

    def test_no_clash_or_too_far_or_not_bigger_stays_a_main(self):
        sh = sheet([st("a", "Left 3", -3.6, fams=1), st("b", "Left 2", -3.0, fams=6), st("c", "Left 1", -2.2, fams=1),
                    st("g", "Left 4", -4.5, fams=6)],
                   [conflict("b", "c"), conflict("b", "g")])           # a: no clash; c: 0.8 m; g: same size as b
        layout.apply(sh, {})
        self.assertEqual(row_text(sh), "L4 L3 L2 L1")

    def test_a_clash_stock_loads_does_not_group(self):
        # A-7E: tank on the inner pylon + AIM-9 on the fuselage rail overlap, but stock loads both (enforce false)
        sh = sheet([st("w", "Left 2", -1.5, fams=3, opts=3), st("r", "Left 1", -1.0, z=2.0, fams=1)], [conflict("w", "r", False)])
        layout.apply(sh, {})
        self.assertEqual(row_text(sh), "L2 L1")

    def test_same_spot_fwd_aft_mounts_share_a_main_without_clash(self):
        # F-14: Phoenix fwd / aft and Sparrow fwd at the same lateral spot; the front Phoenix is the main
        sh = sheet([st("pf", "Left 2", -0.46, -0.94, 2.9, fams=1), st("pa", "Left 1", -0.42, -0.94, -1.5, fams=1),
                    st("sf", "Left 3", -0.50, -0.71, 4.1, fams=1)])
        sh["stations"][0]["options"][1]["variants"][0]["mass_kg"] = 443.0
        sh["stations"][1]["options"][1]["variants"][0]["mass_kg"] = 443.0
        layout.apply(sh, {})
        self.assertEqual(row_text(sh), "L3 L2[L1]")       # TASK_348: the Sparrow 1.2 m in front of the pylon is its own top-row station

    def test_forward_mounts_go_to_the_top_row_by_lateral_position(self):
        # TASK_348: a slot more than 0.5 m in front of its pylon is a main; on an x tie it goes on the pylon's outboard side
        # (left for L, right for R, before it for a center station); a slot level with or behind its pylon stays a slot
        sh = sheet([st("lp", "Left 2", -1.0, -0.9, 0.0, fams=3), st("lf", "Left 1", -1.0, -0.8, 1.3, fams=1),
                    st("lr", "Left 3", -1.0, -0.8, -1.0, fams=1), st("ln", "Left 4", -1.05, -0.8, 0.4, fams=1),
                    st("cp", "Center 2", 0.0, -0.9, -1.0, fams=3), st("cf", "Center 1", 0.0, -0.8, 1.0, fams=1),
                    st("rp", "Right 2", 1.0, -0.9, 0.0, fams=3), st("rf", "Right 1", 1.0, -0.8, 1.3, fams=1),
                    st("rr", "Right 3", 1.0, -0.8, -1.0, fams=1), st("rn", "Right 4", 1.05, -0.8, 0.4, fams=1)])
        layout.apply(sh, {})
        by = {s["id"]: s for s in sh["stations"]}
        self.assertEqual(row_text(sh), "L1 L2[L4|L3] C1 C2 R2[R3|R4] R1")
        self.assertEqual((by["lf"]["row"], by["lf"]["slot_of"]), ("main", ""))
        self.assertEqual((by["ln"]["row"], by["ln"]["slot_of"]), ("slot", "lp"))      # 0.4 m forward: still a slot

    def test_sides_never_mix_and_bay_goes_to_the_center(self):
        sh = sheet([st("l", "Left 1", -0.3, fams=1), st("c", "Center", 0.0, fams=5), st("r", "Right 1", 0.3, fams=1),
                    st("b1", "Bay 1", -0.2, kind="bay"), st("b2", "Bay 2", 0.2, kind="bay"), st("s", "Buoys passive", 0.0, kind="buoy")],
                   [conflict("l", "c"), conflict("c", "r")])
        layout.apply(sh, {})
        self.assertEqual(row_text(sh), "L1 bay C R1")
        self.assertTrue(sh["layout"]["buoys_under_bay"])
        self.assertEqual(sorted(p["station"] for p in sh["layout"]["bay"]["positions"]), ["b1", "b2"])

    def test_buoys_without_bay_get_their_own_square(self):
        sh = sheet([st("l", "Left 1", -1.0), st("r", "Right 1", 1.0), st("s", "Buoys passive", 0.0, kind="buoy")])
        layout.apply(sh, {})
        self.assertEqual(row_text(sh), "L1 buoys R1")
        self.assertFalse(sh["layout"]["buoys_under_bay"])

    def test_crowded_spot_goes_to_the_internal_stores(self):
        sts = [st("k%d" % i, "Left %d" % (i + 1), -0.6, z=i * 0.3) for i in range(6)] + [st("r", "Right 1", 1.0)]
        sh = sheet(sts)
        layout.apply(sh, {})
        self.assertEqual(row_text(sh), "bay R1")


class DataTests(unittest.TestCase):
    def test_short_names(self):
        self.assertEqual([layout.short_name(n) for n in ("Left 7", "Right 1", "Center", "Center 2", "Bay", "Bay 12", "Buoys VLAD")],
                         ["L7", "R1", "C", "C2", "B", "B12", "SBV"])
        self.assertEqual(layout.short_name("Centre 2"), "C2")   # legacy name of sheets made before 2.0.3

    def test_categories(self):
        stores = {"usn_mk-46": {"type": "torpedo"}, "usn_mk54_dc": {"type": "airdepthcharge"}, "usn_mk-82": {"type": "bomb", "guidance": 0},
                  "usn_gbu-12": {"type": "bomb", "guidance": 5}, "usn_rockeye": {"type": "bomb", "warhead": 4},
                  "raf_bl755": {"type": "bomb", "guidance": 0, "warhead": 4}, "usn_lau-10a": {"type": "container", "round": "usn_zuni"},
                  "usn_zuni": {"type": "aerialrocket"}, "nato_paratrooper": {"type": "bomb", "warhead": -1}, "usn_aim-9m": {"type": "missile"}}
        got = {n: layout.store_category(n, stores) for n in stores}
        self.assertEqual(got, {"usn_mk-46": "Torpedo", "usn_mk54_dc": "Depth charge", "usn_mk-82": "Bomb", "usn_gbu-12": "Guided",
                               "usn_rockeye": "Cluster", "raf_bl755": "Cluster", "usn_lau-10a": "Rocket", "usn_zuni": "Rocket",
                               "nato_paratrooper": "Paratrooper", "usn_aim-9m": "Missile"})

    def test_stock_internal_presets_merge_duplicates(self):
        sts = [st("b1", "Bay 1", -0.2, kind="bay"), st("b2", "Bay 2", 0.2, kind="bay"), st("l", "Left 1", -2.0)]
        pre = [{"name": "ASW", "nation": "", "picks": [{"station": "b1", "option": "o0"}, {"station": "l", "option": "o0"}]},
               {"name": "Recon", "nation": "", "picks": [{"station": "b1", "option": "o0"}]},
               {"name": "Ferry", "nation": "", "picks": [{"station": "l", "option": "o0"}]},
               {"name": "Strike", "nation": "Canada", "picks": [{"station": "b1", "option": "o0"}, {"station": "b2", "option": "o0"}]}]
        sh = sheet(sts, presets=pre)
        layout.apply(sh, {})
        ps = sh["layout"]["bay"]["presets"]
        self.assertEqual([(p["name"], p["loadouts"]) for p in ps], [("ASW / Recon", ["ASW", "Recon"]), ("Strike", ["Strike@Canada"])])
        self.assertEqual(ps[0]["picks"], [{"station": "b1", "option": "o0"}])

    def test_buoy_roles(self):
        self.assertEqual(layout.buoy_role("a", ["passive"], True), "active")
        self.assertEqual(layout.buoy_role("b", ["active", "passive"], False), "passive")
        self.assertEqual(layout.buoy_role("c", ["VLAD"], False), "VLAD")
        self.assertEqual(layout.buoy_role("d", ["active", "active", "passive"], None), "active")


def rocket(sid, name, x, y=-0.2, z=0.36):
    s = st(sid, name, x, y, z)
    s["options"] = [{"id": "empty", "variants": []},
                    {"id": sid + ":sneb", "count": 1, "kind": "weapon", "variants": [{"store": "fr_sneb", "type": "aerialrocket", "mass_kg": 11.0}]}]
    return s


class Revision8Tests(unittest.TestCase):
    def test_rocket_tubes_at_one_spot_make_one_pod_under_the_nearest_pylon(self):
        # Gazelle: 5 SNEB tubes per side next to the HOT / Mistral pylons; 6 stations at one spot would be crowded, the pod keeps the row
        sts = [st("l3", "Left 3", -1.60, 0.07, 0.0, fams=3), st("l1", "Left 1", -1.38, 0.07, 0.0, fams=3),
               st("r2", "Right 2", 1.42, 0.07, 0.0, fams=3), st("r3", "Right 3", 1.64, 0.07, 0.0, fams=3)]
        sts += [rocket("lt%d" % i, "Left %d" % (4 + i), -1.76 + i * 0.05) for i in range(5)]
        sts += [rocket("rt%d" % i, "Right %d" % (4 + i), 1.68 + i * 0.05) for i in range(5)]
        sh = sheet(sts)
        layout.apply(sh, {})
        self.assertEqual(row_text(sh), "L3{PODL1} L1 R2 R3{PODR1}")
        pod = sh["layout"]["pods"][0]
        self.assertEqual((pod["short"], pod["main"], len(pod["stations"])), ("LP", "l3", 5))
        self.assertEqual([c["name"] for c in pod["choices"]], ["SNEB pod ×5"])
        self.assertEqual(len(pod["choices"][0]["picks"]), 5)
        tube = next(s for s in sh["stations"] if s["id"] == "lt0")
        self.assertEqual((tube["row"], tube["slot_of"], tube["pod"]), ("pod", "l3", "PODL1"))
        self.assertEqual(sh["layout"]["bay"]["positions"], [])

    def test_a_single_rocket_station_is_not_a_pod(self):
        sh = sheet([st("p", "Left 2", -2.0, fams=2), rocket("t", "Left 1", -1.0)])
        layout.apply(sh, {})
        self.assertEqual(row_text(sh), "L2 L1")
        self.assertEqual(sh["layout"]["pods"], [])

    def test_bay_and_rack_labels(self):
        sh = sheet([st("b1", "Bay 1", -0.2, kind="bay"), st("r", "Right 1", 1.0)])
        layout.apply(sh, {})
        self.assertEqual((sh["layout"]["bay_label"], sh["layout"]["bay"]["positions"][0]["kind"]), ("Bomb bay", "bay"))
        sts = [st("k%d" % i, "Center %d" % (i + 1), 0.0, z=i * 0.3) for i in range(6)] + [st("r", "Right 1", 1.0)]
        sh = sheet(sts)
        layout.apply(sh, {})
        self.assertEqual((sh["layout"]["bay_label"], sh["layout"]["row"][0]["short"]), ("Bomb rack", "Rack"))

    def test_bay_subsets_from_the_groups_own_positions(self):
        b = st("b1", "Bay 1", -0.2, kind="bay")
        pos = [[-0.0025, 0.0, 0.0], [0.0025, 0.0, 0.0], [0.0, 0.01, 0.0]]
        b["families"] = [{"family": "mk-46", "options": ["o0"], "counts": [
            {"count": 3, "offered": True, "mount": "group", "group": "MK46", "source_group": "MK46", "unit_positions": pos, "unit_rotations": [],
             "positions": [1, 2, 3], "in_memory": False, "source": "stock", "option": "1.1:x|MK46", "parts_option": "1.1:x|MK46",
             "ready": [{"store": "x", "value": "x|MK46"}], "attachments": [], "clears": [], "stock_options": ["1.1:x|MK46"], "geometry": {"status": "exempt-bay"}}]},
            {"family": "quad", "options": ["o1"], "counts": [
            {"count": 4, "offered": True, "mount": "container", "group": "", "container": "rack4", "attachments": [1, 2, 3, 4], "unit_positions": [],
             "unit_rotations": [], "positions": [], "in_memory": False, "source": "stock", "option": "1.1:rack4", "parts_option": "", "ready": [],
             "clears": [], "stock_options": [], "geometry": {"status": "exempt-bay"}}]}]
        sh = sheet([b])
        layout.apply(sh, {})
        mk = sh["stations"][0]["families"][0]["counts"]
        self.assertEqual([e["count"] for e in mk], [1, 2, 3])
        self.assertEqual(mk[0]["unit_positions"], pos[:1])
        self.assertEqual((mk[1]["source"], mk[1]["in_memory"], mk[1]["group"], mk[1]["source_group"], mk[1]["ready"], mk[1]["parts_option"]),
                         ("bay_subset", True, "", "MK46", [], "1.1:x|MK46"))
        quad = sh["stations"][0]["families"][1]["counts"]
        self.assertEqual([(e["count"], e["attachments"]) for e in quad], [(1, [1]), (2, [1, 2]), (3, [1, 2, 3]), (4, [1, 2, 3, 4])])
        self.assertEqual(sh["layout"]["bay"]["positions"][0]["accepts"][0]["counts"], [1, 2, 3])


class Revision9Tests(unittest.TestCase):
    def p3c_like(self, presets=()):
        sts = []
        for i, x in enumerate((-0.672, -0.235, 0.235, 0.672)):
            for j, y in enumerate((-0.974, -0.605)):
                s = st("b%d%d" % (i, j), "Bay %d" % (2 * i + j + 1), x, y, 4.838, kind="bay", fams=2)
                s["families"] = [{"family": "mk-46", "counts": [], "options": []}, {"family": "mk-82" if j == 0 else "mk-83", "counts": [], "options": []}]
                s["options"] = [{"id": "empty", "variants": []}, {"id": "t", "family": "mk-46", "variants": []},
                                {"id": "b", "family": "mk-82" if j == 0 else "mk-83", "variants": []}]
                sts.append(s)
        return sheet(sts, presets=presets)

    def test_stack_columns_and_stock_breaks(self):
        pre = [{"name": "Full", "nation": "", "picks": [{"station": "b%d%d" % (i, j), "option": "t"} for i in range(4) for j in range(2)]},
               {"name": "Recon", "nation": "", "picks": [{"station": "b%d1" % i, "option": "t"} for i in range(4)]},
               {"name": "Mixed", "nation": "", "picks": [{"station": "b00", "option": "b"}, {"station": "b01", "option": "t"}]},
               {"name": "Upper bomb", "nation": "", "picks": [{"station": "b01", "option": "b"}]}]
        sh = self.p3c_like(pre)
        layout.apply(sh, {})
        cols = sh["layout"]["bay"]["columns"]
        self.assertEqual([c["stations"] for c in cols], [["b01", "b00"], ["b11", "b10"], ["b21", "b20"], ["b31", "b30"]])   # top first
        self.assertEqual({p["station"]: p["column"] for p in sh["layout"]["bay"]["positions"]}["b10"], "K2")
        br = [(b["loadout"], b["column"], b["kind"]) for b in sh["layout"]["bay"]["stock_breaks"]]
        self.assertEqual(br, [("Recon", "K1", "half"), ("Recon", "K2", "half"), ("Recon", "K3", "half"), ("Recon", "K4", "half"),
                              ("Mixed", "K1", "mixed")])     # "Upper bomb": Mk 83 only the upper level takes - allowed alone

    def test_bay_subsets_skip_vertically_stacked_groups(self):
        b = st("b1", "Bay 1", 0.0, kind="bay")
        b["families"] = [{"family": "at-2", "options": ["o0"], "counts": [
            {"count": 4, "offered": True, "mount": "group", "group": "AT2", "source_group": "AT2", "unit_rotations": [], "positions": [1, 2, 3, 4],
             "unit_positions": [[-0.005, -0.009, -0.005], [0.005, -0.009, -0.005], [-0.005, 0.0, -0.005], [0.005, 0.0, -0.005]],
             "in_memory": False, "source": "stock", "option": "o", "parts_option": "o", "ready": [], "attachments": [], "clears": [], "stock_options": [],
             "geometry": {"status": "exempt-bay"}}]}]
        sh = sheet([b])
        layout.apply(sh, {})
        self.assertEqual([e["count"] for e in sh["stations"][0]["families"][0]["counts"]], [4])


REF = {"usn_fa-18e": "L9 L8 L6[L7|L5] L3[L4|L2] L1 C R1 R3[R2|R4] R6[R5|R7] R8 R9",
       "usmc_av-8b+": "L3 L2 L1 C3 C2[C1] R1 R2 R3",   # 2026-12-19: the mod's new W1S11 Litening station (C3)      # TASK_352: the TER positions are members of their pylons (was L7 L5[L6|L4] L2[L3|L1] ...)
       "usn_f-14a": "L6 L5 L4 L2/3[L1] C1[C2] R2/3[R1] R4 R5 R6",     # TASK_349: Left 2 + Left 3 merged
       "usn_a-7e": "L4 L3 L2 L1 R1 R2 R3 R4",
       "usn_p-3c": "L4 L3 L2 L1 bay R1 R2 R3 R4",
       "usn_a-6e": "L2 L1 C R1 R2",
       "fr_sa_342_gazelle": "L3{PODL1} L1 R1 R2 R3{PODR1}"}


@unittest.skipUnless(all(os.path.isfile(os.path.join(config.BUILD, "stations", n + ".json")) for n in REF), "generated sheets not available")
class GeneratedRowTests(unittest.TestCase):
    def test_reference_rows(self):
        for name, want in REF.items():
            with self.subTest(aircraft=name):
                with open(os.path.join(config.BUILD, "stations", name + ".json"), encoding="utf-8") as fh:
                    sh = json.load(fh)
                if sh.get("revision", 0) < (8 if "{" in want else 7):
                    continue                                    # sheets older than the rule
                self.assertEqual(row_text(sh), want)

    def test_p3c_buoy_roles_and_presets(self):
        with open(os.path.join(config.BUILD, "stations", "usn_p-3c.json"), encoding="utf-8") as fh:
            sh = json.load(fh)
        if sh.get("revision", 0) < 7:
            self.skipTest("sheets older than revision 7")
        roles = {t["store"]: t["role"] for t in sh["buoys"]["types"]}
        self.assertEqual(roles.get("usn_ssq-62"), "active")
        self.assertEqual(roles.get("usn_ssq-53"), "passive")
        self.assertEqual(len(sh["layout"]["bay"]["positions"]), 8)
        self.assertTrue(sh["layout"]["bay"]["presets"])
        self.assertTrue(sh["layout"]["buoys"]["presets"])


if __name__ == "__main__":
    unittest.main()
