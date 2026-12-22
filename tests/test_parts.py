"""Part rules (FORMAT.md section 5, revision 4): derivation from stock evidence + geometry facts, evaluation order,
validation against the stock presets and the floating-store sweep.  Synthetic aircraft, no game data needed."""
import unittest

from alm2 import parts

FAR = parts.FAR


def opt(sid, k, j, value, group=""):
    return {"id": "%d.%d:%s" % (k, j, value), "system": k, "station": j, "value": value, "group": group}


def aircraft(stations, loadouts, optional, parents=None):
    """stations: [(sid, [options])]; loadouts: [(name, {sid: option id}, hide list, extras)]."""
    parents = parents or {}
    sts = [{"id": sid, "bay": False, "options": [{"id": "empty", "group": "", "system": 0, "station": 0}] + o}
           for sid, o in stations]
    hp = {}
    for sid, o in stations:
        for x in o:
            hp.setdefault(x["system"], set()).add(x["station"])
    ac = {"name": "test", "submodels": [{"name": p} for p in optional], "optional_parts": list(optional),
          "weapon_systems": [{"index": k, "hardpoint": True,
                              "stations": [{"index": j, "parent": parents.get((k, j), "")} for j in sorted(js)]}
                             for k, js in sorted(hp.items())],
          "loadouts": []}
    presets = []
    for name, picks, hide, extras in loadouts:
        ac["loadouts"].append({"name": name, "nation": "", "hide": list(hide), "other_sections": [],
                               "sensors_to_remove": "", "extras": [{"system": 1, "key": k, "value": v} for k, v in extras]})
        presets.append({"picks": [{"station": s, "option": o} for s, o in picks.items()]})
    return ac, sts, presets


def facts(rows, meshes, touch=(), near=None):
    """rows: {(sid, option id): (fixed distance, {part: distance})}."""
    return {"model": "ok", "part_mesh": list(meshes), "part_touch": [list(t) for t in touch], "near": near or {},
            "options": {"%s|%s" % k: {"fixed": f, "parts": p} for k, (f, p) in rows.items()}}


def rule(rules, name):
    return next(r for r in rules if r["name"] == name)


def visible(r, picks_by_station, base_hidden=None):
    return parts.part_visible(r, picks_by_station, base_hidden)


class PartRuleTests(unittest.TestCase):
    def setUp(self):
        # one wing pylon station: a single bomb (hangs on the pylon) and a TER (hangs on the TER rack, the rack on the pylon)
        self.bomb = opt("W1S1", 1, 1, "mk82")
        self.ter = opt("W1S1", 1, 1, "mk82|TER", "TER")
        self.aim = opt("W1S2", 1, 2, "aim9")
        self.stations = [("W1S1", [self.bomb, self.ter]), ("W1S2", [self.aim])]

    def test_pylon_shown_iff_station_loaded_and_rack_iff_group(self):
        ac, sts, pre = aircraft(self.stations, [
            ("Default", {"W1S1": self.bomb["id"]}, ["TER_Rack"], []),
            ("Strike", {"W1S1": self.ter["id"]}, [], []),
            ("AirToAir", {"W1S2": self.aim["id"]}, ["Pylon", "TER_Rack"], []),
            ("Empty", {}, ["Pylon", "TER_Rack"], [])], ["Pylon", "TER_Rack"])
        f = facts({("W1S1", self.bomb["id"]): (0.20, {"Pylon": 0.0, "TER_Rack": 0.0}),
                   ("W1S1", self.ter["id"]): (0.30, {"Pylon": 0.12, "TER_Rack": 0.0}),
                   ("W1S2", self.aim["id"]): (0.0, {"Pylon": FAR, "TER_Rack": FAR})},
                  ["Pylon", "TER_Rack"], touch=[("Pylon", "TER_Rack")], near={"Pylon": ["W1S1"], "TER_Rack": ["W1S1"]})
        rules, rep = parts.derive(ac, sts, pre, f)
        py, rack = rule(rules, "Pylon"), rule(rules, "TER_Rack")
        self.assertEqual((py["mode"], py["default"]), ("shown_when", "hidden"))
        self.assertEqual(py["shown_when"], [{"station": "W1S1", "option": "", "group": "*", "rack": "", "member": ""}])
        self.assertEqual(rack["shown_when"], [{"station": "W1S1", "option": "", "group": "TER", "rack": "", "member": ""}])
        self.assertEqual(rep["presets_reproduced"], 4)
        self.assertEqual(rep["floating"], [])
        self.assertTrue(visible(py, {"W1S1": self.ter}))
        self.assertFalse(visible(py, {"W1S2": self.aim}))
        self.assertFalse(visible(rack, {"W1S1": self.bomb}))

    def test_shared_part_and_stock_floating_store_is_forced(self):
        # one sub-model for both pylons; stock forgets it in one loadout although a store hangs on it
        l, r = opt("W1S1", 1, 1, "tank"), opt("W1S2", 1, 2, "tank")
        ac, sts, pre = aircraft([("W1S1", [l]), ("W1S2", [r])], [
            ("Default", {"W1S1": l["id"], "W1S2": r["id"]}, [], []),
            ("Ferry", {"W1S1": l["id"]}, ["Pylons"], []),
            ("Empty", {}, ["Pylons"], [])], ["Pylons"])
        f = facts({("W1S1", l["id"]): (0.25, {"Pylons": 0.0}), ("W1S2", r["id"]): (0.25, {"Pylons": 0.0})}, ["Pylons"])
        rules, rep = parts.derive(ac, sts, pre, f)
        p = rule(rules, "Pylons")
        self.assertTrue(visible(p, {"W1S1": l}) and visible(p, {"W1S2": r}))
        self.assertEqual([d["reason"] for d in p["differs"]], ["stock_leaves_store_floating"])
        self.assertEqual(rep["presets_reproduced"], 2)
        self.assertFalse(p["exact"])

    def test_rack_model_is_shown_only_by_its_rack(self):
        # TASK_349b (usaf_f-4e CAS): stock forgets to hide the LAU-88 when Rockeyes on a TER are loaded - that is no evidence;
        # a store that hangs on a part named after a rack still shows it (plaaf_j-16 MER_rack_C as the pylon of heavy stores)
        mav = dict(opt("W1S3", 1, 3, "agm-65b|LAU-88_Left", "LAU-88_Left"), rack="other", rack_label="LAU-88_Left")
        rock = dict(opt("W1S3", 1, 3, "rockeye|TERBL755", "TERBL755"), rack="TER", rack_label="TER")
        akf = dict(opt("W1S5", 1, 5, "akf-98|AKF-98O", "AKF-98O"), rack="", rack_label="")
        mer = dict(opt("W1S5", 1, 5, "mer_250|MERO", "MERO"), rack="MER", rack_label="MER")
        parts_ = ["LAU-88_Left", "TER_Rack_Left", "MER_rack_C"]
        ac, sts, pre = aircraft([("W1S3", [mav, rock]), ("W1S5", [akf, mer])], [
            ("AntiArmor", {"W1S3": mav["id"]}, ["TER_Rack_Left", "MER_rack_C"], []),
            ("CAS", {"W1S3": rock["id"]}, ["MER_rack_C"], []),                      # LAU-88_Left left visible
            ("Runway", {"W1S5": akf["id"]}, ["LAU-88_Left", "TER_Rack_Left"], []),
            ("Heavy", {"W1S5": mer["id"]}, ["LAU-88_Left", "TER_Rack_Left"], []),
            ("Empty", {}, parts_, [])], parts_)
        f = facts({("W1S3", mav["id"]): (FAR, {"LAU-88_Left": 0.002, "TER_Rack_Left": 0.002}),
                   ("W1S3", rock["id"]): (FAR, {"LAU-88_Left": 0.144, "TER_Rack_Left": 0.0}),
                   ("W1S5", akf["id"]): (FAR, {"MER_rack_C": 0.003}),
                   ("W1S5", mer["id"]): (FAR, {"MER_rack_C": 0.006})},
                  parts_, near={"LAU-88_Left": ["W1S3"], "TER_Rack_Left": ["W1S3"], "MER_rack_C": ["W1S5"]})
        rules, rep = parts.derive(ac, sts, pre, f)
        lau, ter, mr = rule(rules, "LAU-88_Left"), rule(rules, "TER_Rack_Left"), rule(rules, "MER_rack_C")
        self.assertTrue(visible(lau, {"W1S3": mav}))
        self.assertFalse(visible(lau, {"W1S3": rock}))                  # the TER does not show the LAU-88 any more
        self.assertTrue(visible(ter, {"W1S3": rock}))
        self.assertTrue(visible(mr, {"W1S5": mer}) and visible(mr, {"W1S5": akf}))
        self.assertEqual(rep["rack_models"]["LAU-88_Left"]["dropped"], ["W1S3=" + rock["id"]])
        self.assertEqual(rep["rack_models"]["MER_rack_C"]["dropped"], [])
        self.assertEqual([d["loadout"] for d in lau["differs"]], ["CAS"])   # stock's omission is reported, not copied
        self.assertEqual(parts.rack_key("TER_Rack_Left"), "ter")
        self.assertEqual(parts.rack_key("MER_rack_C"), "mer")
        self.assertEqual(parts.option_rack_keys(rock), {"terbl755", "ter"})

    def test_station_parent_forces_part(self):
        s = opt("W2S3", 2, 3, "mk84")
        ac, sts, pre = aircraft([("W2S3", [s])], [
            ("Default", {"W2S3": s["id"]}, ["Swing_Pylon"], []), ("Empty", {}, ["Swing_Pylon"], [])],
            ["Swing_Pylon"], parents={(2, 3): "Swing_Pylon"})
        rules, rep = parts.derive(ac, sts, pre, None)
        p = rule(rules, "Swing_Pylon")
        self.assertTrue(visible(p, {"W2S3": s}))
        self.assertEqual(p["differs"][0]["reason"], "stock_hides_parent")
        self.assertEqual(rep["geometry_additions"][0]["reason"], "parent")

    def test_cosmetic_part_keeps_first_loadout_and_loadout_key_part_follows_base(self):
        ac, sts, pre = aircraft(self.stations, [
            ("Default", {"W1S2": self.aim["id"]}, ["Seats"], []),
            ("Transport", {}, ["Crew2"], [("TransportCapacity", "6")]),
            ("Recon", {"W1S2": self.aim["id"]}, ["Seats", "Crew2"], [])], ["Seats", "Crew2"])
        rules, rep = parts.derive(ac, sts, pre, None)
        seats, crew = rule(rules, "Seats"), rule(rules, "Crew2")
        self.assertEqual((seats["mode"], seats["default"]), ("preset", "hidden"))
        self.assertTrue(visible(seats, {}, base_hidden=set()))           # base Transport shows the seats
        self.assertFalse(visible(seats, {}))                              # no base: default
        self.assertEqual((crew["mode"], crew["default"]), ("fixed", "visible"))
        self.assertEqual(crew["differs"][0]["reason"], "cosmetic")

    def test_shown_when_wins_over_hidden_when(self):
        r = {"name": "X", "mode": "hidden_when", "default": "visible",
             "shown_when": [{"station": "A", "option": "", "group": "*"}],
             "hidden_when": [{"station": "B", "option": "", "group": "*"}]}
        a, b = {"id": "1.1:a", "group": ""}, {"id": "1.2:b", "group": ""}
        self.assertTrue(visible(r, {"A": a, "B": b}))
        self.assertFalse(visible(r, {"B": b}))
        self.assertTrue(visible(r, {}))

    def test_condition_group_and_option(self):
        o = {"id": "1.1:mk82|TER", "group": "TER"}
        self.assertTrue(parts.cond_holds({"station": "S", "option": "", "group": "ter"}, {"S": o}))
        self.assertFalse(parts.cond_holds({"station": "S", "option": "", "group": ""}, {"S": o}))
        self.assertTrue(parts.cond_holds({"station": "S", "option": "1.1:mk82|TER", "group": "TER"}, {"S": o}))
        self.assertFalse(parts.cond_holds({"station": "T", "option": "", "group": "*"}, {"S": o}))


if __name__ == "__main__":
    unittest.main()
