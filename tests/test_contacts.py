"""TASK_349 (3.4.8): exact contacts - thin parts passing through each other, rounds of one arrangement, stores vs a pylon part."""
import unittest

import numpy as np

from alm2 import contacts, geo
from tests.test_layout import sheet, st


def box(c, s):
    c = np.asarray(c, float)
    v = np.array([[x, y, z] for x in (-s, s) for y in (-s, s) for z in (-s, s)]) + c
    f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    return v[np.array(f)]


class TriContactTests(unittest.TestCase):
    def test_boxes_and_thin_fins(self):
        self.assertGreater(geo.tri_contacts(box((0, 0, 0), 0.1), box((0.15, 0, 0), 0.1))[0], 0)    # overlapping boxes
        self.assertEqual(geo.tri_contacts(box((0, 0, 0), 0.1), box((0.25, 0, 0), 0.1))[0], 0)      # 5 cm apart
        # two fins (1 mm thick plates as two triangles each) crossing at right angles: the 2 cm surface samples of the geometry
        # check stay a centimetre apart, the triangle test sees them cross
        fin_a = np.array([[[0, 0, 0], [0.3, 0, 0], [0.3, 0.3, 0]], [[0, 0, 0], [0.3, 0.3, 0], [0, 0.3, 0]]], float)
        fin_b = np.array([[[0.15, 0.15, -0.1], [0.15, 0.15, 0.1], [0.15, 0.45, 0.1]], [[0.15, 0.15, -0.1], [0.15, 0.45, 0.1], [0.15, 0.45, -0.1]]], float)
        n, b = geo.tri_contacts(fin_a, fin_b)
        self.assertGreater(n, 0)
        pa, pb = geo.sample(fin_a.astype(np.float32), 0.02), geo.sample(fin_b.astype(np.float32), 0.02)
        self.assertGreater(float(geo.PointGrid(pb, 0.05).nearest(pa).min()), 0.0)


def f4e_like():
    # L4 (pylon with a Maverick option) and its shoulder rail L3 (a Sidewinder that shows the adapter part), plus L5 elsewhere
    a, b, c = st("W1S3", "Left 4", -2.4, fams=3, opts=2), st("W1S12", "Left 3", -2.1, fams=1), st("W1S20", "Left 6", -4.0, fams=1)
    sh = sheet([a, b, c], conflicts=[{"a": "W1S12", "a_option": "o0", "b": "W1S3", "b_option": "o1", "kind": "clearance", "enforce": True}])
    for s_ in sh["stations"]:
        s_["members"] = [{"system": 1, "station": int(s_["id"][3:])}]
        s_["bay"] = False
        for o in s_["options"][1:]:
            o.update(system=1, station=int(s_["id"][3:]), group="", rack="")
    sh["aircraft"] = "usaf_f-4e"
    sh["notes"] = []
    sh["parts"] = [{"name": "MAU-12_LAU-7", "mode": "shown_when", "shown_when": [{"station": "W1S12", "option": "", "group": "*", "rack": "", "member": ""}],
                    "hidden_when": []}]
    # the Sidewinder rail is a side slot of L4 (a clash within 0.7 m with a bigger main)
    sh["conflicts"].append({"a": "W1S12", "a_option": "o0", "b": "W1S3", "b_option": "o0", "kind": "overlap", "enforce": True})
    st4 = sh["stations"][[x["id"] for x in sh["stations"]].index("W1S3")]
    st4["families"] = [{"family": "agm-65", "counts": [{"count": 2, "source": "derived", "positions": [1, 2], "offered": True, "option": "", "clears": []},
                                                      {"count": 3, "source": "stock", "positions": [1, 2, 3], "offered": True, "option": "o1", "clears": []}]}]
    return sh


def pair(sh, x, y):
    """The conflict row of two (station, option) picks, whichever is `a`."""
    return next(c for c in sh["conflicts"] if {(c["a"], c["a_option"]), (c["b"], c["b_option"])} == {x, y})


class IntoSheetTests(unittest.TestCase):
    def test_self_contacts_and_pylon_part_contacts(self):
        sh = f4e_like()
        res = {"rows": [{"station": "W1S3", "family": "agm-65", "count": 2, "positions": [1, 2], "source": "derived", "self_pairs": 4, "clips": True,
                         "group": "LAU-88_Left"},
                        {"station": "W1S3", "family": "agm-65", "count": 3, "positions": [1, 2, 3], "source": "stock", "self_pairs": 2, "clips": True,
                         "group": "LAU-88_Left"}],
               "parts": [{"station": "W1S3", "option": "o1", "part": "MAU-12_LAU-7", "pairs": 12, "shown_by": ["W1S12"], "other_side": []},
                         {"station": "W1S20", "option": "o0", "part": "MAU-12_LAU-7", "pairs": 3, "shown_by": ["W1S12"], "other_side": []}]}
        out = contacts.into_sheet(sh, res, overrides=[])
        ents = sh["stations"][[x["id"] for x in sh["stations"]].index("W1S3")]["families"][0]["counts"]
        self.assertEqual([e["offered"] for e in ents], [False, True])                     # generated arrangement removed, stock kept
        self.assertEqual([n["kind"] for n in sh["notes"]], ["stock_rack_clips"])
        rows = {(c["a"], c["a_option"], c["b"], c["b_option"]): c for c in sh["conflicts"]}
        c = rows[("W1S12", "o0", "W1S3", "o1")]                                           # the clearance row becomes a `part` block
        self.assertEqual((c["kind"], c["enforce"], c["part"]), ("part", True, "MAU-12_LAU-7"))
        self.assertFalse(any(k[0] == "W1S20" or k[2] == "W1S20" for k in rows))           # Left 6 is another pylon group: counted only
        self.assertEqual(out["part_other_group"], 1)
        self.assertEqual(out["not_offered"], ["L4 agm-65 x2"])


    def test_part_override_keeps_the_finding_but_does_not_block(self):
        # TASK_349c: overrides.json kind `part` (iriaf_f-4e MAU-12_Adapter: oversized rail pieces in the mesh)
        sh = f4e_like()
        sh["aircraft"] = "iriaf_f-4e"
        sh["conflicts"] = [c for c in sh["conflicts"] if c["kind"] != "clearance"]        # no check row for this pair
        res = {"rows": [], "parts": [{"station": "W1S3", "option": "o1", "part": "MAU-12_LAU-7", "pairs": 12, "shown_by": ["W1S12"],
                                      "other_side": []}]}
        ov = [{"aircraft": "iriaf_f-4e", "kind": "part", "part": "MAU-12_LAU-7", "stations": ["W1S3"], "store": "", "shown_by": [],
               "reason": "model artifact"},
              {"aircraft": "iriaf_f-4e", "kind": "conflict", "a": "", "b": "", "reason": "not for this step"}]
        out = contacts.into_sheet(sh, res, overrides=ov)
        c = pair(sh, ("W1S12", "o0"), ("W1S3", "o1"))
        self.assertEqual((c["kind"], c["enforce"], c["override"], c["part"]), ("part", False, "model artifact", "MAU-12_LAU-7"))
        self.assertEqual(len(out["part_overridden"]), 1)
        self.assertEqual(out["part_conflicts"], 0)
        # another aircraft: the same contact blocks
        sh2 = f4e_like()
        sh2["conflicts"] = [c for c in sh2["conflicts"] if c["kind"] != "clearance"]
        contacts.into_sheet(sh2, res, overrides=ov)
        c2 = pair(sh2, ("W1S12", "o0"), ("W1S3", "o1"))
        self.assertEqual((c2["enforce"], c2["override"]), (True, ""))
        # a row the geometry check wrote is left as it is (here a zero-gap clearance that blocks on its own)
        sh3 = f4e_like()
        sh3["aircraft"] = "iriaf_f-4e"
        contacts.into_sheet(sh3, res, overrides=ov)
        c3 = pair(sh3, ("W1S12", "o0"), ("W1S3", "o1"))
        self.assertEqual((c3["kind"], c3.get("part", "")), ("clearance", ""))


class SignatureTests(unittest.TestCase):
    def test_bay_subsets_do_not_change_the_signature(self):
        # build merges the contacts before layout.apply adds the in-memory bay subsets: the signature must not see them,
        # or every aircraft with a crowded rack (A400M, Nimrod, F-35) would read as stale
        ac = {"model": "m", "submodels": [], "weapon_systems": []}
        sh = f4e_like()
        for s_ in sh["stations"]:
            for o in s_["options"]:
                o["variants"] = []
        before = contacts._signature(ac, sh, {}, {})
        ents = sh["stations"][[x["id"] for x in sh["stations"]].index("W1S3")]["families"][0]["counts"]
        ents.append({"count": 2, "source": "bay_subset", "positions": [1, 2], "offered": True, "option": "", "clears": []})
        self.assertEqual(contacts._signature(ac, sh, {}, {}), before)
        ents.append({"count": 2, "source": "derived", "positions": [2, 3], "offered": True, "option": "", "clears": []})
        self.assertNotEqual(contacts._signature(ac, sh, {}, {}), before)


if __name__ == "__main__":
    unittest.main()
