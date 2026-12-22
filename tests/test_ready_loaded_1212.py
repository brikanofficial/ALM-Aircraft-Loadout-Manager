"""2026-12-12 (Brikan, master list comment thread 3c709fde, on the PLAAF pack's LS-6 MERs: "These are bombs, guided glide bombs."; "yes
move to bombs ... And i would like to clean up the racks to ALM rack standards."; "#2 and yes, this should apply to every other
ready-loaded rack"): a mod's ready-loaded rack container (a container that holds the family's rounds) is no longer the rack of its stock
count, nor of one store, where research gives the pylon an ALM rack - the family hangs on ALM's own rack at every count, as racks.json
`stock_counts_on_rack` already did for a few aircraft (FORMAT.md 3m). The airframe's own rack groups keep their stock drawing. ALM types
the LS-6 as a bomb (alm2/data/store_types.json), so it gets the count stepper and its MERs are bomb racks.
The Solver checks build the candidates of real aircraft from the step sheets (the meshes are loaded once per class)."""
import json
import os
import unittest

from alm2 import config, counts, scan

LS6 = ("plaaf_ls-6_250", "plaaf_ls-6_500", "plaaf_ls-6_500_zc")


def _sheet(name):
    p = scan.step_sheet_path(name)
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


class StoreTypeTests(unittest.TestCase):
    def test_ls6_is_a_bomb(self):
        ov = scan.type_overrides()
        for n in LS6:
            self.assertEqual(ov.get(n), "bomb", n)
        for n in ("plaaf_gb-3", "usn_gbu-39", "mr_gripen_gbu39", "usn_gbu-53", "plaaf_bbm2"):   # card answer 2026-12-12
            self.assertEqual(ov.get(n), "bomb", n)
        self.assertIsNone(ov.get("plaaf_kd-88"))             # only what Brikan classified
        self.assertNotIn("_doc", ov)

    def test_scan_keeps_the_files_own_type(self):
        from alm2 import layers as layers_mod
        rec = scan.scan_store(layers_mod.open_layers(), "plaaf_ls-6_250")
        if rec is None:
            self.skipTest("PLAAF Aircraft Pack not mounted")
        self.assertEqual((rec["type"], rec.get("game_type")), ("bomb", "missile"))
        other = scan.scan_store(layers_mod.open_layers(), "plaaf_gb-250")
        self.assertNotIn("game_type", other)

    def test_ls6_mer_is_a_bomb_rack(self):
        stores = {"plaaf_mer_ls-6_250_6": {"name": "plaaf_mer_ls-6_250_6", "type": "container", "round": "plaaf_ls-6_250",
                                           "attachments": [{}] * 6, "model": {"ResourcesMesh": "plaaf_mer"}},
                  "plaaf_ls-6_250": {"name": "plaaf_ls-6_250", "type": "bomb"}}
        self.assertEqual(counts.unit_of("plaaf_mer_ls-6_250_6", stores)[:2], ("plaaf_ls-6_250", 6))


class IconTests(unittest.TestCase):
    def test_glide_bomb_is_not_retarded(self):
        from alm2.icons import Icons
        ls6 = {"type": "bomb", "game_type": "missile", "mass": 262.0, "fuel": 0.0, "guidance": 0, "target_type": "", "target_type2": "",
               "rear_aspect_only": None, "warhead": 0, "parachute": False, "on_hit_spawn": False, "has_submunition": False,
               "model": {"ResourcesMeshForLaunch": "ls6_wings_out"}, "round": "", "attachments": [], "container_sensors": [],
               "container_weapons": [], "supply": False}
        plain = {k: v for k, v in ls6.items() if k != "game_type"}
        I = Icons({"plaaf_ls-6_250": ls6, "x_fins": plain})
        self.assertEqual(I.base("plaaf_ls-6_250"), "small_bomb")      # wings that unfold at launch are no drag device
        self.assertEqual(I.base("x_fins"), "small_bomb_retarded")       # a file-typed bomb with a launch mesh still is


class SignatureTests(unittest.TestCase):
    def test_only_aircraft_with_a_ready_loaded_rack_and_an_alm_rack(self):
        aircraft, _ = scan.load()
        by = {a["name"]: a for a in aircraft}
        h6 = _sheet("plaaf_h-6j")
        if h6 is None or "plaaf_h-6j" not in by:
            self.skipTest("no step sheet")
        rids = counts.alm_rack_ids(by["plaaf_h-6j"], h6)
        self.assertEqual(counts.ready_loaded_element(h6, rids), [["alm_ready_loaded", counts.READY_LOADED_SIG]])
        self.assertEqual(counts.ready_loaded_element(h6, []), [])        # no ALM rack: nothing changes, signature kept
        su = _sheet("wp_su-27")                                          # an MBD3 user without ready-loaded racks
        if su is not None:
            self.assertEqual(counts.ready_loaded_element(su, counts.alm_rack_ids(by["wp_su-27"], su)), [])


class SolverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from alm2 import geo, layers as layers_mod, mesh
        cls.aircraft, cls.stores = scan.load()
        cls.base = counts.base_rack_records(cls.stores)
        cls.models = mesh.Models(layers_mod.open_layers())
        cls.lib = geo.StoreLibrary(cls.models, cls.stores, config.SAMPLE_M)
        cls._S = {}

    def cands(self, name, sid, fid, n):
        if name not in self._S:
            sheet = _sheet(name)
            if sheet is None:
                self.skipTest("no step sheet for " + name)
            ac = next(a for a in self.aircraft if a["name"] == name)
            self._S[name] = counts.Solver(self.models, self.lib, ac, sheet, self.stores, self.base)
        S = self._S[name]
        st = S.by_id[sid]
        fam = next(f for f in st["families"] if f["family"] == fid)
        return S.candidates(st, fam, n)

    def test_stock_count_hangs_on_the_alm_rack(self):
        c = self.cands("plaaf_h-6j", "W1S5", "type-3-250", 6)          # was the PLAAF pack's MER with six Type 250-3 first
        self.assertEqual(c[0]["source"], "alm_rack", [(a["container"], a["source"]) for a in c[:4]])
        c = self.cands("plaaf_j-11", "W1S6", "fab-100", 6)             # was mbd_pyl_ofab-100 (6 x OFAB-100)
        self.assertEqual(c[0]["container"], "alm_rk_j11_pyl_mbd3", [(a["container"], a["source"]) for a in c[:4]])

    def test_one_store_hangs_on_the_alm_rack(self):
        c = self.cands("plaaf_h-6j", "W1S5", "type-3-250", 1)          # was one bomb on the PLAAF MER
        self.assertTrue(c[0]["container"].startswith("alm_rk_"), [(a["container"], a["source"]) for a in c[:4]])
        self.assertEqual(c[0]["attachments"].__len__(), 1)

    def test_airframe_rack_groups_keep_their_stock_drawing(self):
        c = self.cands("wp_su-24m", "W1S1", "fab-250", 3)              # glove point: the model's own MBD3 group
        self.assertEqual((c[0]["mount"], c[0]["source"], c[0]["group"]), ("group", "stock", "FAB250MBD3Wing"))

    def test_every_count_of_an_other_rack(self):
        # a mod's 'other' rack (not the base-game TER / MER mesh) gave its stock subsets before the ALM model at every count
        c = self.cands("plaaf_j-11", "W1S1", "fab-100", 3)             # mbd_pyl_ofab-100 -> ALM MBD3-U6-68
        self.assertEqual(c[0]["container"], "alm_rk_mbd3_u6_68", [(a["container"], a["source"]) for a in c[:4]])
        c = self.cands("mr_viggen_aj37", "W1S3", "mr_viggen_m71", 2)   # mr_viggen_m71_rack4 -> ALM m/71 bomb launcher
        self.assertEqual(c[0]["container"], "alm_rk_se_m71", [(a["container"], a["source"]) for a in c[:4]])
        c = self.cands("plaaf_j-8b", "W1S7", "type-3-250", 4)          # the PLAAF MER -> ALM Chinese 6-bomb rack
        self.assertEqual(c[0]["container"], "alm_rk_cn_mer6", [(a["container"], a["source"]) for a in c[:4]])

    def test_no_alm_rack_keeps_the_ready_loaded_rack(self):
        c = self.cands("swe_a32a", "W1S5", "swe_ls_bomb250", 2)        # research gives the A 32A no ALM rack
        self.assertEqual((c[0]["container"], c[0]["source"]), ("swe_lp_a_strike_3", "stock"))


class OwnRackTests(unittest.TestCase):
    """Card answers 2026-12-12: loaded launchers and rocket rails get a count (Brimstone triple rail, 9M17 twin, AT-6 rack, HVAR
    twin, A 32A rocket racks); the guided bombs' own racks (BRU-61/A, 4 x GJ) are adopted for their bomb only - alm2/data/
    rack_containers.json `own_racks`: the round gets a count on that rack and nothing else uses it. Sheets re-annotated from the step
    sheets with ALM's store types (as the next scan types them)."""
    @classmethod
    def setUpClass(cls):
        from alm2 import families as families_mod
        from alm2.dates import Dates
        from alm2.icons import Icons
        cls.aircraft, stores = scan.load()
        for n, ty in scan.type_overrides().items():
            if stores.get(n) and stores[n]["type"] != ty:
                stores[n] = dict(stores[n], game_type=stores[n]["type"], type=ty)
        cls.stores, cls.fm, cls.dates, cls.icons = stores, families_mod, Dates(stores=stores), Icons(stores)
        cls.base = counts.base_rack_records(stores)
        cls._sheets = {}

    def sheet(self, name):
        if name not in self._sheets:
            sh = _sheet(name)
            if sh is None:
                self.skipTest("no step sheet for " + name)
            ac = next(a for a in self.aircraft if a["name"] == name)
            sh["families"] = counts.annotate(ac, sh["stations"], self.stores, self.fm.build_families([ac], self.stores, self.dates),
                                             self.icons)
            self._sheets[name] = (ac, sh)
        return self._sheets[name]

    def fam(self, name, sid, store):
        st = next(s for s in self.sheet(name)[1]["stations"] if s["id"] == sid)
        return next(f for f in st["families"] if store in f["versions"])

    def test_launcher_rounds_get_a_count(self):
        for name, sid, store, cap in (("mr_gripen_jas39c", "W1S3", "mr_gripen_brimstone", 3), ("sov_mi24d", "W1S1", "sov_mi24d_9m17p", 2),
                                      ("gre_f-84", "W1S4", "gre_hvar", 2),
                                      ("swe_a32a", "W1S1", "swe_ls_rak180", 2), ("swe_a32a", "W1S1", "swe_ls_srak15", 6),
                                      ("swe_a32a", "W1S1", "swe_ls_rak145", 6)):
            f = self.fam(name, sid, store)
            self.assertEqual((f["stepper"], f["cap"]), (True, cap), (name, sid, store))

    def test_ka29_keeps_its_count_by_rack(self):
        f = self.fam("wp_ka-29", "W2S1", "wp_at-6_rack")             # two racks on a two-position group: x1 / x2 racks
        self.assertEqual((f["stepper"], f["cap"]), (False, 2))

    def test_dedicated_racks_carry_only_their_bomb(self):
        self.assertEqual((self.fam("mr_gripen_jas39c", "W1S3", "mr_gripen_gbu39")["cap"]), 4)
        for store in ("mr_gripen_bk90", "mr_gripen_gbu49", "usn_gbu-12"):     # were 1: the BRU-61/A is no rack for them
            self.assertEqual(self.fam("mr_gripen_jas39c", "W1S3", store)["cap"], 1, store)
        self.assertEqual(self.fam("plaaf_j-16", "W1S11", "plaaf_bbm2")["cap"], 4)  # its own 4 x GJ, not the Chinese 6-bomb rack

    def cands(self, name, sid, store, n):
        ac, sh = self.sheet(name)
        S = counts.Solver(None, None, ac, sh, self.stores, self.base)
        st = S.by_id[sid]
        return S.candidates(st, next(f for f in st["families"] if store in f["versions"]), n)

    def test_own_rack_holds_every_count(self):
        for n in (1, 2, 3):
            c = self.cands("mr_gripen_jas39c", "W1S3", "mr_gripen_brimstone", n)
            self.assertTrue(c, n)
            self.assertEqual({a["container"] for a in c}, {"mr_gripen_brimstone_rail"}, n)
            self.assertEqual(len(c[0]["attachments"]), n)
        c = self.cands("mr_gripen_jas39c", "W1S3", "mr_gripen_gbu39", 2)
        self.assertEqual({a["container"] for a in c}, {"mr_gripen_gbu39_bru61"})
        self.assertNotIn("mr_gripen_gbu39_bru61", {a["container"] for a in self.cands("mr_gripen_jas39c", "W1S3", "usn_gbu-12", 1)})


class H6Ls6500Tests(unittest.TestCase):
    """Card answer 2026-12-12 (Brikan): "Twin rack x1-x2 only" - no source shows the LS-6 500 on H-6 wings or a MER carrying 500 kg bombs;
    the H-6 chart gives two 500 kg bombs per wing pylon on a twin rack. The LS-6 500 / 500 ER: x1-x2 on ALM's Chinese twin 500 kg rack,
    the PLAAF pack's 4-per-MER count leaves the stepper (store_limits `drop_stock`); its StrikeLongRange loadout still loads it."""
    @classmethod
    def setUpClass(cls):
        from alm2 import geo, layers as layers_mod, mesh
        cls.aircraft, stores = scan.load()
        for n, ty in scan.type_overrides().items():
            if stores.get(n) and stores[n]["type"] != ty:
                stores[n] = dict(stores[n], game_type=stores[n]["type"], type=ty)
        cls.stores = stores
        cls.models = mesh.Models(layers_mod.open_layers())
        cls.lib = geo.StoreLibrary(cls.models, stores, config.SAMPLE_M)

    def test_twin_rack_and_no_stock_x4(self):
        sheet = _sheet("plaaf_h-6j")
        if sheet is None:
            self.skipTest("no step sheet")
        for st in sheet["stations"]:
            for f in st["families"]:
                if f["family"].startswith("ls-6"):
                    f.update(stepper=True, type="bomb", cap=max(f["cap"], 6))    # as the next build annotates them
        ac = next(a for a in self.aircraft if a["name"] == "plaaf_h-6j")
        S = counts.Solver(self.models, self.lib, ac, sheet, self.stores, counts.base_rack_records(self.stores))
        st = S.by_id["W1S3"]
        ents = {e["count"]: e for e in S.solve(st, next(f for f in st["families"] if f["family"] == "ls-6-500"))}
        for n in (1, 2):
            self.assertTrue(ents[n]["offered"], n)
            self.assertEqual(ents[n]["_arr"]["container"], "alm_rk_cn_twin500", n)
        self.assertFalse(ents[4]["offered"])                              # the pack's MER x4: out of the stepper
        self.assertTrue(all(not e["offered"] for n, e in ents.items() if n > 2))


class LauncherGroupTests(unittest.TestCase):
    """2026-12-12 (Brikan: "look into it" - two GB-3 on the J-10C's PL-15 twin launcher): a stock position group with two or more
    places that only missiles or rocket pods use, and whose name is no TER / MER, is no bomb rack (FORMAT.md 3m). Before, sources() took
    every such group: Mk 84 x2-x6 on the B-52G's AGM-84 / AGM-86 pylon places, Mk 82 x2 on the F/A-18A's AIM-9 twin rails, FAB on the
    J-11B's S-8 pairs and the Su-24's S-25 twins. A group named TER / MER stays a rack whatever stock hangs on it (A-4 ZuniTER)."""
    @classmethod
    def setUpClass(cls):
        from alm2 import families as families_mod, geo, layers as layers_mod, mesh
        from alm2.dates import Dates
        from alm2.icons import Icons
        cls.aircraft, stores = scan.load()
        for n, ty in scan.type_overrides().items():
            if stores.get(n) and stores[n]["type"] != ty:
                stores[n] = dict(stores[n], game_type=stores[n]["type"], type=ty)
        cls.stores, cls.fm, cls.dates, cls.icons = stores, families_mod, Dates(stores=stores), Icons(stores)
        cls.base = counts.base_rack_records(stores)
        cls.models = mesh.Models(layers_mod.open_layers())
        cls.lib = geo.StoreLibrary(cls.models, stores, config.SAMPLE_M)

    def solver(self, name, fresh=False):
        sheet = _sheet(name)
        if sheet is None:
            self.skipTest("no step sheet for " + name)
        ac = next(a for a in self.aircraft if a["name"] == name)
        if fresh:                                       # with ALM's store types, as the next build annotates
            sheet["families"] = counts.annotate(ac, sheet["stations"], self.stores,
                                                self.fm.build_families([ac], self.stores, self.dates), self.icons)
        return counts.Solver(self.models, self.lib, ac, sheet, self.stores, self.base), sheet

    def groups(self, name, sid, pick, n, fresh=False):
        S, _ = self.solver(name, fresh)
        st = S.by_id[sid]
        fam = next(f for f in st["families"] if pick(f))
        return [str(a.get("source_group") or a.get("group") or "").lower() for a in S.candidates(st, fam, n)]

    def test_no_bombs_on_launcher_places(self):
        for name, sid, fid, n, bad in (("usaf_b-52g", "W2S1", "mk-84", 2, {"agm84_pylon", "agm86_pylon"}),
                                       ("usaf_b-52g", "W2S2", "mk-84", 6, {"agm84_pylon", "agm86_pylon"}),
                                       ("raaf_fa-18a", "W1S1", "mk-82", 2, {"aim9twin"}),
                                       ("wp_su-24m", "W1S1", "fab-100~1983", 2, {"s25twinwing"})):
            g = self.groups(name, sid, lambda f, fid=fid: f["family"] == fid, n)
            self.assertFalse(bad & set(g), (name, sid, fid, n, g[:6]))
        g = self.groups("plaaf_j-10c", "W1S3", lambda f: "plaaf_gb-3" in f["versions"], 2, fresh=True)
        self.assertNotIn("pl-15x2", g, g[:6])

    def test_ter_named_groups_stay_racks(self):
        g = self.groups("usn_a-4e", "W1S3", lambda f: f["family"] == "mk-82", 2)
        self.assertIn("zuniter", g)                     # the A-4's centre TER, stock with Zuni pods, still takes bombs

    def test_signature_element(self):
        for name, want in (("usaf_b-52g", True), ("raaf_fa-18a", True), ("usaf_c-130", False)):
            sheet = _sheet(name)
            if sheet is None:
                continue
            ac = next(a for a in self.aircraft if a["name"] == name)
            self.assertEqual(bool(counts.launcher_group_element(ac, sheet, self.stores)), want, name)


if __name__ == "__main__":
    unittest.main()
