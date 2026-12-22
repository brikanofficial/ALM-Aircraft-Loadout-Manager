"""TASK_358: the mesh cache notices changed game files by itself (base-game prefabs by the stamp of resources.assets /
.resS / globalgamemanagers, mod .obj files by size + mtime), records what changed, and the signatures of the cached step
results follow the geometry (alm2/meshsig.py), so a game update can no longer leave stale geometry in the sheets."""
import hashlib
import json
import os
import shutil
import tempfile
import unittest

from alm2 import config, mesh, meshsig, scan, strip

BODY = "aircraft/t_jet/t_jet"


def prefab(k=1.0, rail=False):
    out = {"t_jet": mesh.Mesh([[0, 0, 0], [k, 0, 0], [0, k, 0]], [[0, 1, 2]]),
           "t_jet_pylon": mesh.Mesh([[0, 0, 0], [0.1, 0, 0], [0, 0, 0.1]], [[0, 1, 2]], (1.0, 1.0, 1.0))}
    if rail:
        out["t_jet_rail"] = mesh.Mesh([[0, 0, 0], [0.2, 0, 0], [0, 0, 0.2]], [[0, 1, 2]])
    return out


class FakeBase(mesh.BaseAssets):
    """The base game without UnityPy: `game` = {resource path: prefab} plays resources.assets."""
    def __init__(self, game):
        super().__init__()
        self.game = game
        self.extracted = []

    def index(self):
        return set(self.game)

    def _extract(self, low):
        self.extracted.append(low)
        return {n: mesh.Mesh(m.v.copy(), m.f.copy(), m.ls) for n, m in self.game[low].items()}


class FakeLayer:
    def ident(self):
        return "local:T"


class FakeLayers:
    def __init__(self, root):
        self.root = root

    def find(self, rel):
        p = os.path.join(self.root, rel)
        return (p, FakeLayer()) if os.path.isfile(p) else (None, None)


class CacheCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="alm358_")
        self.old = {k: getattr(config, k) for k in ("DATA", "CACHE", "BUILD")}
        config.DATA = os.path.join(self.tmp, "data")
        config.BUILD = os.path.join(self.tmp, "build")
        config.CACHE = os.path.join(config.BUILD, "cache")
        os.makedirs(config.DATA)
        for f in mesh.STAMP_FILES:
            self.write(f, "v1")
        self.game = {BODY: prefab(1.0)}

    def tearDown(self):
        for k, v in self.old.items():
            setattr(config, k, v)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, name, text, mtime=None):
        p = os.path.join(config.DATA, name)
        with open(p, "w") as fh:
            fh.write(text)
        if mtime:
            os.utime(p, (mtime, mtime))

    def update_game(self, text="version 2 of the game files"):
        """A game update: resources.assets / .resS rewritten (other size and time)."""
        for f in mesh.STAMP_FILES[:2]:
            self.write(f, text, mtime=1900000000 + len(text))


class BaseCacheTests(CacheCase):
    def test_entry_is_read_from_the_cache_while_the_game_files_stay(self):
        b1 = FakeBase(self.game)
        self.assertEqual(sorted(b1.prefab(BODY)), ["t_jet", "t_jet_pylon"])
        b2 = FakeBase(self.game)                       # a later run
        b2.prefab(BODY)
        self.assertEqual((b1.extracted, b2.extracted), ([BODY], []))
        self.assertEqual(b2.entry(BODY)[1], "fresh")
        meta = mesh._meta(mesh._cache_name("base2", BODY))
        self.assertEqual((meta["src"], meta["path"], meta["hv"]), (b2.stamp(), BODY, mesh.HASH_VERSION))
        self.assertIn("resources.assets.resS", meta["src"])

    def test_game_update_re_extracts_the_entry_and_records_what_changed(self):
        FakeBase(self.game).prefab(BODY)
        old_h = mesh._meta(mesh._cache_name("base2", BODY))["h"]
        self.update_game()
        self.game[BODY] = prefab(2.0, rail=True)        # the update rebuilt the body and added a rail
        b = FakeBase(self.game)
        pf = b.prefab(BODY)
        self.assertEqual(b.extracted, [BODY])
        self.assertAlmostEqual(float(pf["t_jet"].v.max()), 2.0)
        meta = mesh._meta(mesh._cache_name("base2", BODY))
        self.assertEqual(meta["prev"]["changed"], {"t_jet": "changed", "t_jet_rail": "added"})
        self.assertNotEqual(meta["h"]["t_jet"], old_h["t_jet"])
        self.assertEqual(meta["h"]["t_jet_pylon"], old_h["t_jet_pylon"])
        # the same geometry after a further update: re-stamped only, the last change is kept
        self.update_game("version 3, same meshes")
        b3 = FakeBase(self.game)
        self.assertEqual(b3.entry(BODY)[1], "restamped")
        self.assertEqual(mesh._meta(mesh._cache_name("base2", BODY))["prev"]["changed"], {"t_jet": "changed", "t_jet_rail": "added"})

    def test_entry_of_the_old_cache_without_stamp_is_checked_once(self):
        cf = mesh._cache_name("base2", BODY)
        mesh._save(cf, prefab(0.5))                     # written before TASK_358: no meta
        b = FakeBase(self.game)
        self.assertEqual(b.entry(BODY)[1], "changed")
        self.assertEqual(mesh._meta(cf)["prev"], {"src": "unstamped", "at": b.stamp(), "changed": {"t_jet": "changed"}})
        mesh._save(cf, prefab(1.0))                     # an unstamped entry that is still right
        self.assertEqual(FakeBase(self.game).entry(BODY)[1], "restamped")
        self.assertAlmostEqual(float(FakeBase(self.game).prefab(BODY)["t_jet"].v.max()), 1.0)

    def test_refresh_brings_every_cached_prefab_up_to_date(self):
        self.game["weapons/t_rack/t_rack"] = {"t_rack": mesh.Mesh([[0, 0, 0], [1, 0, 0], [0, 1, 0]], [[0, 1, 2]])}
        b = FakeBase(self.game)
        for p in self.game:
            b.prefab(p)
        self.update_game()
        self.game[BODY] = prefab(3.0)
        res = FakeBase(self.game).refresh(verbose=False)
        self.assertEqual(res, {"changed": [BODY], "restamped": ["weapons/t_rack/t_rack"]})
        self.assertEqual(FakeBase(self.game).refresh(verbose=False), {"fresh": [BODY, "weapons/t_rack/t_rack"]})

    def test_index_and_readability_cache_follow_the_stamp(self):
        b = mesh.BaseAssets()
        os.makedirs(config.CACHE, exist_ok=True)
        with open(os.path.join(config.CACHE, "resources_index.txt"), "w") as fh:
            fh.write(b.stamp() + "\n" + BODY + "\n")
        self.assertEqual(b.index(), {BODY})                # no UnityPy needed while the stamp holds
        self.update_game()
        b2 = mesh.BaseAssets()
        b2._open = lambda: setattr(b2, "_container", {BODY: [], "aircraft/new/new": []})
        self.assertEqual(b2.index(), {BODY, "aircraft/new/new"})

    def test_no_game_files_no_base_models(self):
        for f in mesh.STAMP_FILES:
            os.remove(os.path.join(config.DATA, f))
        b = mesh.BaseAssets()
        self.assertIsNone(b.stamp())
        self.assertIsNone(b.prefab(BODY))


class ObjCacheTests(CacheCase):
    def test_edited_obj_gives_new_geometry_and_hashes(self):
        root = os.path.join(self.tmp, "mod")
        os.makedirs(os.path.join(root, "models"))
        p = os.path.join(root, "models", "t.obj")
        with open(p, "w") as fh:
            fh.write("o A\nv 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n")
        m1 = mesh.Models(FakeLayers(root))
        h1 = m1.hashes("models/t.obj")
        with open(p, "w") as fh:
            fh.write("o A\nv 0 0 0\nv 1.5 0 0\nv 0 1 0\nf 1 2 3\no B\nv 0 0 0\nv 1 0 0\nv 0 0 1\nf 4 5 6\n")
        m2 = mesh.Models(FakeLayers(root))
        self.assertEqual(sorted(m2.prefab("models/t.obj")), ["a", "b"])
        h2 = m2.hashes("models/t.obj")
        self.assertNotEqual(h1["a"], h2["a"])
        self.assertEqual(mesh.child_hashes(m2.prefab("models/t.obj")), h2)          # hashes = what the entry holds

    def test_entry_without_hashes_gets_them(self):
        root = os.path.join(self.tmp, "mod")
        os.makedirs(os.path.join(root, "models"))
        p = os.path.join(root, "models", "u.obj")
        with open(p, "w") as fh:
            fh.write("o A\nv 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n")
        m = mesh.Models(FakeLayers(root))
        cf = m.entry("models/u.obj")
        mesh._save(cf, m.prefab("models/u.obj"))          # as the cache before TASK_358 wrote it
        self.assertEqual(mesh._meta(cf), {})
        h = mesh.Models(FakeLayers(root)).hashes("models/u.obj")
        self.assertEqual(mesh._meta(cf)["h"], h)


class SignatureTests(CacheCase):
    def setUp(self):
        super().setUp()
        self.ac = {"name": "t_jet", "model": {"ResourcesFolder": "aircraft/t_jet/", "ResourcesRoot": "t_jet", "ResourcesMesh": "t_jet"},
                   "optional_parts": ["Rail"],
                   "submodels": [{"name": "Rail", "mesh": "t_lau", "mesh_folder": "weapons/t_lau/", "root_mesh": "t_lau", "visible": True},
                                 {"name": "Pilot", "mesh": "t_pilot", "mesh_folder": "crew/t_pilot/", "root_mesh": "t_pilot", "visible": True},
                                 {"name": "Pylon", "mesh": "t_jet_pylon", "mesh_folder": "weapons/t_lau/", "root_mesh": "t_lau", "visible": True}]}
        self.game["weapons/t_lau/t_lau"] = {"t_lau": mesh.Mesh([[0, 0, 0], [1, 0, 0], [0, 1, 0]], [[0, 1, 2]])}
        self.game["crew/t_pilot/t_pilot"] = {"t_pilot": mesh.Mesh([[0, 0, 0], [1, 0, 0], [0, 1, 0]], [[0, 1, 2]])}
        self.game["weapons/t_bomb/t_bomb"] = {"t_bomb": mesh.Mesh([[0, 0, 0], [1, 0, 0], [0, 0, 1]], [[0, 1, 2]]),
                                              "t_bomb_launch": mesh.Mesh([[0, 0, 0], [2, 0, 0], [0, 0, 1]], [[0, 1, 2]])}
        self.stores = {"t_bomb": {"has_models": True, "round": "", "model": {"ResourcesFolder": "weapons/t_bomb/", "ResourcesRoot": "t_bomb",
                                                                              "ResourcesMesh": "t_bomb", "ResourcesMeshForLaunch": ""}}}
        self.mm = mesh.Models(FakeLayers(self.tmp))
        self.mm.base = FakeBase(self.game)
        self.old_models, self.old_base = meshsig.models, meshsig.BASELINE
        meshsig.models = lambda: self.mm
        meshsig.BASELINE = os.path.join(self.tmp, "baseline.json")
        keys = {}
        for path, spec in meshsig.refs(self.ac, self.stores, ["t_bomb"], self.mm.hashes):
            k, h = meshsig.digest(self.mm.hashes(path), path, spec)
            keys[k] = h
        with open(meshsig.BASELINE, "w") as fh:
            json.dump({"keys": keys}, fh)
        self.sheet = {"parts": [], "stations": [{"id": "W1S1", "pos_m": [1, 0, 0], "kind": "pylon", "order": 1}]}

    def tearDown(self):
        meshsig.models, meshsig.BASELINE = self.old_models, self.old_base
        meshsig._BASE.clear()
        super().tearDown()

    def fresh_models(self):
        self.mm = mesh.Models(FakeLayers(self.tmp))
        self.mm.base = FakeBase(self.game)

    def test_references_follow_geo(self):
        paths = [(p, s and s[0]) for p, s in meshsig.refs(self.ac, self.stores, ["t_bomb"], self.mm.hashes)]
        # the optional rail borrows its mesh; the pilot is never measured; the pylon is in the aircraft prefab itself
        self.assertEqual(paths, [("aircraft/t_jet/t_jet", None), ("weapons/t_lau/t_lau", "sub"), ("weapons/t_bomb/t_bomb", "store")])

    def test_unchanged_geometry_keeps_the_old_signature(self):
        self.assertEqual(meshsig.element(self.ac, self.stores, ["t_bomb"]), [])
        before = strip.signature(self.ac, self.sheet)
        # = the formula before TASK_358 (no geometry part): every cached result stays valid
        blob = json.dumps([strip.VERSION, strip.W, strip.H, self.ac["model"], self.ac["submodels"], self.ac["optional_parts"], [],
                           [(s["id"], s["pos_m"], s["kind"], s["order"]) for s in self.sheet["stations"]]], sort_keys=True, default=str)
        self.assertEqual(before, hashlib.sha1(blob.encode()).hexdigest())

    def test_a_game_update_changes_the_signatures_of_the_aircraft_that_read_the_model(self):
        sig0 = strip.signature(self.ac, self.sheet)
        self.update_game()
        self.game[BODY] = prefab(1.25)                   # the update rebuilt the airframe
        self.fresh_models()
        e = meshsig.element(self.ac, self.stores, ["t_bomb"])
        self.assertEqual([k for k, _ in e[0][2]], ["aircraft/t_jet/t_jet"])
        self.assertNotEqual(strip.signature(self.ac, self.sheet), sig0)
        # only the store changed: only signatures that list the store see it
        self.game[BODY] = prefab(1.0)
        self.game["weapons/t_bomb/t_bomb"]["t_bomb"] = mesh.Mesh([[0, 0, 0], [1, 0, 0], [0, 0, 3]], [[0, 1, 2]])
        self.update_game("version 3")
        self.fresh_models()
        self.assertEqual(strip.signature(self.ac, self.sheet), sig0)
        self.assertEqual([k for k, _ in meshsig.element(self.ac, self.stores, ["t_bomb"])[0][2]], ["weapons/t_bomb/t_bomb#t_bomb"])
        # a child the store does not hang (the launch mesh is not its ResourcesMeshForLaunch) changes nothing
        self.game["weapons/t_bomb/t_bomb"]["t_bomb"] = mesh.Mesh([[0, 0, 0], [1, 0, 0], [0, 0, 1]], [[0, 1, 2]])
        self.game["weapons/t_bomb/t_bomb"]["t_bomb_launch"] = mesh.Mesh([[0, 0, 0], [9, 0, 0], [0, 0, 1]], [[0, 1, 2]])
        self.update_game("version 4!")
        self.fresh_models()
        self.assertEqual(meshsig.element(self.ac, self.stores, ["t_bomb"]), [])


class StepSheetTests(unittest.TestCase):
    def test_unarmed_sheet_is_measured_as_build_merged_into(self):
        tmp = tempfile.mkdtemp(prefix="alm358_")
        old = config.BUILD
        try:
            config.BUILD = tmp
            os.makedirs(os.path.join(tmp, "stations"))
            os.makedirs(os.path.join(tmp, "stations_merge"))
            final = os.path.join(tmp, "stations", "x.json")
            with open(final, "w") as fh:
                fh.write('{"stations": []}\n')
            self.assertEqual(scan.step_sheet_path("x"), final)
            with open(final, "rb") as fh:
                sha = hashlib.sha1(fh.read()).hexdigest()
            merge = os.path.join(tmp, "stations_merge", "x.json")
            with open(merge, "w") as fh:
                json.dump({"stations": [{"id": "W1S1"}], "final_sha1": sha}, fh)
            self.assertEqual(scan.step_sheet_path("x"), merge)
            with open(final, "w") as fh:                  # the aircraft is no longer unarmed: the old merge sheet is ignored
                fh.write('{"stations": [{"id": "W1S1"}]}\n')
            self.assertEqual(scan.step_sheet_path("x"), final)
        finally:
            config.BUILD = old
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
