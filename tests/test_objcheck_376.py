"""TASK_376 (ALM 3.7.6): face orientation of ALM's own meshes (alm2/objcheck.py).  The RPK-10 rendered inside out in game: the
rack pipeline's export (models/racks/common_pipeline.zip, common/finalize.py write_obj) converted Blender coordinates with
v' = (-x, z, -y) / 67.2 - a reflection (determinant -1) - and wrote the faces in Blender's corner order, so in every ALM mesh the
geometric normal cross(b - a, c - a) pointed into the part (vn were converted with the same matrix and stayed outward).  The game's
.obj loader keeps the corner order and Unity draws the side that normal points to.  These tests keep every payload mesh (all LODs)
the right way out, and pin the convention with small synthetic meshes (a cube, Unity's own quad example, the loader's triangulation)."""
import os
import unittest

from alm2 import objcheck, payload


def cube(reverse=False, flip_normals=False, mirror=False, zero_normal=False):
    """A unit cube as .obj text, outward faces (cross(b-a, c-a) out), one vn per face corner, vt per corner."""
    P = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
    quads = [((0, 3, 2, 1), (0, 0, -1)), ((4, 5, 6, 7), (0, 0, 1)), ((0, 1, 5, 4), (0, -1, 0)),
             ((2, 3, 7, 6), (0, 1, 0)), ((1, 2, 6, 5), (1, 0, 0)), ((0, 4, 7, 3), (-1, 0, 0))]
    sx = -1 if mirror else 1
    out = ["# cube", "o cube"] + ["v %g %g %g" % (sx * x, y, z) for x, y, z in P]
    k = 0
    for q, n in quads:
        n = tuple(-c for c in n) if flip_normals else n
        for _ in q:
            out.append("vt 0.5 0.5")
            out.append("vn %g %g %g" % ((0, 0, 0) if zero_normal and k == 0 else (sx * n[0], n[1], n[2])))
            k += 1
    k = 0
    for i, (q, n) in enumerate(quads):
        tris = [(0, 1, 2), (0, 2, 3)]
        for t in tris:
            c = ["%d/%d/%d" % (q[j] + 1, 4 * i + j + 1, 4 * i + j + 1) for j in t]
            if reverse != mirror:
                c = [c[0], c[2], c[1]]
            if reverse and i % 2 and reverse == "half":
                c = [c[0], c[2], c[1]]
            out.append("f " + " ".join(c))
    return "\n".join(out) + "\n"


def status(text):
    return [r["status"] for _, r in objcheck.check_lines(text.splitlines())]


class Convention376Tests(unittest.TestCase):
    def test_cube(self):
        self.assertEqual(status(cube()), ["OK"])
        self.assertEqual(status(cube(reverse=True)), ["INVERTED"])        # the 3.7.5 meshes: winding in, vn out
        self.assertEqual(status(cube(reverse="half")), ["MIXED"])
        self.assertEqual(status(cube(flip_normals=True)), ["INVERTED"])   # vn in, winding out
        # ",CORRECT_OBJ_ORIENTATION": the loader mirrors x of v / vn and reverses every face - still OK
        self.assertEqual(status(cube(mirror=True)), ["OK"])

    def test_unity_quad_example(self):
        """Unity's manual ("Example - creating a quad"): vertices 0,0,0 / 1,0,0 / 0,1,0 / 1,1,0, triangles 0,2,1 and 2,3,1, normals
        -forward, seen by a camera looking along +z: the triangle order Unity draws agrees with its normals."""
        text = "\n".join(["o quad", "v 0 0 0", "v 1 0 0", "v 0 1 0", "v 1 1 0"] + ["vn 0 0 -1"] * 4 +
                         ["f 1//1 3//3 2//2", "f 3//3 4//4 2//2"])
        r = objcheck.check_lines(text.splitlines())[0][1]
        self.assertEqual((r["status"], r["agree"]), ("OK", 1.0))

    def test_loader_triangulation(self):
        """Dummiesman.OBJObjectBuilder.PushFace (no flag): 3 -> (0,1,2); 4 -> (0,1,2),(2,3,0); n > 4 -> fan from the last corner."""
        self.assertEqual(objcheck.corner_triples(3), [(0, 1, 2)])
        self.assertEqual(objcheck.corner_triples(4), [(0, 1, 2), (2, 3, 0)])
        self.assertEqual(objcheck.corner_triples(5), [(0, 3, 4), (0, 2, 3), (0, 1, 2)])

    def test_fix_keeps_corners(self):
        bad = cube(reverse=True, zero_normal=True)
        r0 = objcheck.check_lines(bad.splitlines())[0][1]
        self.assertEqual((r0["status"], r0["zero_normals"]), ("INVERTED", 2))   # corners using the zero vn
        new, st = objcheck.fix_text(bad)
        self.assertEqual((st["faces"], st["reversed"], st["zero_normals_fixed"]), (12, 12, 1))
        r1 = objcheck.check_lines(new.splitlines())[0][1]
        self.assertEqual((r1["status"], r1["zero_normals"]), ("OK", 0))
        for a, b in zip(bad.splitlines(), new.splitlines()):
            if a.startswith("f "):
                ta, tb = a.split()[1:], b.split()[1:]
                self.assertEqual(sorted(ta), sorted(tb))                 # every corner keeps its v / vt / vn
                self.assertEqual(ta[0], tb[0])
            elif a.startswith("vn ") and a != "vn 0 0 0":
                self.assertEqual(a, b)
            elif not a.startswith("vn "):
                self.assertEqual(a, b)
        self.assertEqual(objcheck.fix_text(cube())[1]["reversed"], 0)   # a right mesh is left alone

    def test_flat_and_unclear_shells(self):
        # two triangles back to back on the same three corners are not a closed shell (no volume sign)
        text = "\n".join(["o pair", "v 0 0 0", "v 1 0 0", "v 0 1 0", "vn 0 0 1", "f 1//1 2//1 3//1", "f 1//1 2//1 3//1"])
        r = objcheck.check_lines(text.splitlines())[0][1]
        self.assertEqual((r["status"], r["closed"]), ("OK", 0))


class Payload376Tests(unittest.TestCase):
    def test_every_payload_mesh_renders_outside_out(self):
        files = objcheck.payload_meshes()
        self.assertGreaterEqual(len(files), 29)
        bad = []
        for p in files:
            res = objcheck.check_file(p)
            self.assertTrue(res, p)
            for name, r in res:
                if r["status"] != "OK" or r["zero_normals"]:
                    bad.append("%s %s %s agree %.3f closed<0 %d zero-vn %d" % (os.path.basename(p), name, r["status"], r["agree"],
                                                                                r["closed_neg"], r["zero_normals"]))
        self.assertEqual(bad, [])

    def test_lods_checked(self):
        """Every shipped rack / pylon mesh of meshes.json is a payload .obj; objcheck checks every object of a file (LODs too)."""
        names = {}
        for item, spec in payload.meshes().items():
            m = (spec or {}).get("mesh") or ""
            if m.endswith(".obj"):
                p = os.path.join(payload.DIR, m)
                self.assertTrue(os.path.isfile(p), p)
                names[item] = [n for n, _ in objcheck.check_file(p)]
        self.assertGreaterEqual(len(names), 29)
        # every object of a multi-object .obj is checked, a LOD object too (the payload meshes exercised that until 3.7.15):
        # a main object the right way out and a `_lod1` object on the same corners, inside out
        lod1 = ["o cube_lod1"] + [l for l in cube(reverse=True).splitlines() if l.startswith("f ")]
        self.assertEqual([(n, r["status"]) for n, r in objcheck.check_lines(cube().splitlines() + lod1)],
                         [("cube", "OK"), ("cube_lod1", "INVERTED")])
        # 3.7.16: no payload mesh has a LOD object.  For a container the game instantiates only the child named ResourcesMesh
        # (SeaPower.WeaponSystemHardpoint.LoadWeaponContainerObject), so the _lod1 / _lod2 objects the rack pipeline writes were
        # never shown; they were removed from the payload .obj files in 3.7.16 (strip them again after a re-export).
        self.assertEqual({item: objs for item, objs in names.items() if any("_lod" in n.lower() for n in objs)}, {})


if __name__ == "__main__":
    unittest.main()
