"""TASK_362: Google AI pass on the assumed racks - research file fields (`status` sourced / assumed / user_ai, `ai_lead`,
`single_holder`), the documentation racks SU_BD3_USK (single beam holder) and SU_MBD2_67U (100 kg class: capped at 120 kg per
station, used by no pylon), the confirmed MBD3-U2T twin, and the generated J-11 / J-16 sheets (no option changed)."""
import json
import os
import tempfile
import unittest

from alm2 import config, rackrules

ST = os.path.join(config.BUILD, "stations")
HAVE_RESEARCH = os.path.isfile(rackrules.PATH)
FLANKERS = ("plaaf_j-11", "plaaf_j-11a", "plaaf_j-11b", "plaaf_j-11bg", "plaaf_j-11bh", "plaaf_j-11bgh", "plaaf_j-16", "plan_j-15t")
USER_AI = {("plaaf_j-16", s) for s in ("W1S7", "W1S8")}     # TASK_363: the rest are sourced by the nation's inventory


def station(sid):
    return {"id": sid, "side": "L", "pair": "", "bay": False, "kind": "pylon", "options": [{"id": "empty"}],
            "members": [{"system": 1, "station": 1}]}


class Mbd267uCapTests(unittest.TestCase):
    def test_mbd2_67u_takes_100_kg_class_only(self):
        tmp = tempfile.mkdtemp(prefix="alm362_")
        p = os.path.join(tmp, "rack_research.json")
        with open(p, "w") as fh:
            json.dump({"racks": {"SU_MBD2_67U": {"name": "MBD2-67U", "capacity": 4, "max_store_kg": 120, "kind": "other"}},
                       "aircraft": {"x": {"pylons": {"W1S1": {"single": "direct", "racks": ["SU_MBD2_67U"]}}}}}, fh)
        al = rackrules.allowed(rackrules.rule("x", station("W1S1"), path=p), p)["other"]
        self.assertEqual([rackrules.kind_cap(al, m) for m in (100.0, 120.0, 250.0, 500.0)], [4, 4, 0, 0])


@unittest.skipUnless(HAVE_RESEARCH, "no research/rack_research.json")
class ResearchFile362Tests(unittest.TestCase):
    def setUp(self):
        self.d = rackrules.load()

    def test_status_and_ai_lead_fields(self):
        for ac, a in self.d["aircraft"].items():
            for sid, p in a["pylons"].items():
                if str(p.get("notes", "")).startswith("TASK_370"):   # TASK_370 single-store entries (research/rack_inventory_370.json):
                    self.assertEqual((p.get("basis"), p.get("max_kg_status")), ("inventory", "stock_baseline"), (ac, sid))
                    self.assertTrue(p.get("fit"), (ac, sid))           # inventory rule + documented fit instead of a status
                    continue
                self.assertIn(p.get("status"), ("sourced", "assumed", "user_ai"), (ac, sid))
                if "TASK_364" not in p.get("notes", ""):          # TASK_364: user-approved user_ai racks / ratings (Canada, Mirage / Dagger)
                    self.assertEqual(p["status"] == "user_ai", (ac, sid) in USER_AI, (ac, sid))
                for lead in p.get("ai_lead", []):
                    self.assertEqual(sorted(lead), ["answer", "date", "language", "query"], (ac, sid))
        # an AI answer alone never sources an entry
        self.assertEqual(self.d["aircraft"]["ch_f-5e"]["pylons"]["W1S7"]["status"], "assumed")      # TASK_363: RAAF now sourced
        self.assertTrue(self.d["aircraft"]["ch_f-5e"]["pylons"]["W1S7"]["ai_lead"])
        self.assertEqual(self.d["aircraft"]["plaaf_h-6k_late"]["pylons"]["W1S1"]["status"], "sourced")
        self.assertEqual(self.d["aircraft"]["plaaf_h-6k_late"]["pylons"]["W1S1"]["language"], "zh")

    def test_documentation_racks(self):
        R = self.d["racks"]
        used = {rid for a in self.d["aircraft"].values() for p in a["pylons"].values() for rid in p["racks"]
                if not str(p.get("notes", "")).startswith("TASK_370")}
        self.assertNotIn("SU_BD3_USK", used)
        self.assertNotIn("SU_MBD2_67U", used)
        # TASK_370: MBD2-67U has an ALM model now; only the USSR inventory entries of the single-store sheets use it (MiG-27)
        u370 = {ac for ac, a in self.d["aircraft"].items() for p in a["pylons"].values() if "SU_MBD2_67U" in p["racks"]}
        self.assertEqual(u370, {"wp_mig-27"})
        self.assertEqual((R["SU_MBD2_67U"]["max_store_kg"], R["SU_BD3_USK"]["capacity"]), (120, 1))
        self.assertEqual((R["SU_MBD3_U2T"]["capacity"], R["SU_MBD3_U2T"]["max_store_kg"]), (2, 500))
        for ac in FLANKERS:
            for sid, p in self.d["aircraft"][ac]["pylons"].items():
                self.assertEqual(p.get("single_holder"), "SU_BD3_USK", (ac, sid))

    def test_j16_inner_twin_drawn_by_the_mer(self):
        p = self.d["aircraft"]["plaaf_j-16"]["pylons"]["W1S7"]
        self.assertEqual((p["racks"], p["draw_as"]), (["CN_MER6", "CN_TWIN500"], {"CN_TWIN500": "MER"}))


@unittest.skipUnless(HAVE_RESEARCH and os.path.isfile(os.path.join(ST, "plaaf_j-16.json")), "no research / generated sheets")
class Generated362Tests(unittest.TestCase):
    def offered(self, name, sid, fid):
        with open(os.path.join(ST, name + ".json")) as fh:
            s = json.load(fh)
        st = next(x for x in s["stations"] if x["id"] == sid)
        fa = next(f for f in st["families"] if f["family"] == fid)
        return [(e["count"], e["carriage"]) for e in fa["counts"] if e["offered"]]

    def test_j11_fab500_single_stays_on_the_twin(self):
        for sid in ("W1S5", "W1S6"):   # TASK_373 (user 2026-12-07): one FAB-500 on the ALM Su-27SK-type pylon, x2 on the stock twin carrier
            self.assertEqual(self.offered("plaaf_j-11", sid, "fab-500"), [(1, "pylon"), (2, "rack")])
        self.assertEqual(self.offered("plaaf_j-11", "W1S3", "fab-500"), [(1, "pylon")])

    def test_j16_twin_changes_no_option(self):
        # LS-6 is a bomb since the 2026-12-12 store_types decision, so the twin rack draws x2
        self.assertEqual(self.offered("plaaf_j-16", "W1S7", "ls-6-500"), [(1, "pylon"), (2, "rack")])
        self.assertEqual([c for c, _ in self.offered("plaaf_j-16", "W1S7", "type-3-250")], [1, 2, 3, 4, 5, 6])


if __name__ == "__main__":
    unittest.main()
