"""Task 5 (ALM clean-up): alm2/build.py split by job; every old name still reachable, no cycles, no huge files."""
import ast
import glob
import os
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Top-level names of the original alm2/build.py (1638 lines), frozen 2026-12-13 from the saved original so this test does not read review/.
ORIGINAL_NAMES = [
    'BROUGHT_OVER_BY_PLUGIN', 'Dates', 'FORMAT_REVISION', 'FORMAT_VERSION', 'Icons', 'MERGE_DX', 'MERGE_DY', 'MERGE_DZ',
    'MIRROR_DX', 'MIRROR_DYZ', 'NOT_MEASURED', 'PAIR_TOL', 'SHEET_KINDS', 'SHIPPED_3719', 'U', 'UNARMED_PRESET', '_ORIGIN',
    '_buoys', '_counts_missing', '_names_and_pairs', '_option', '_side_split_into_sheet', '_slots', '_split_into_sheet',
    '_stock_usage', 'added_reports', 'addopts_mod', 'apply_check', 'apply_counts', 'apply_mass_override',
    'apply_part_clears', 'apply_shared_stations', 'apply_unarmed', 'bay_reports', 'bays_mod', 'build_sheet', 'buoy_role',
    'buoyres', 'carriage_mod', 'chart_note', 'charts', 'config', 'contacts_mod', 'counts_mod', 'csv', 'euler',
    'families_mod', 'hashlib', 'json', 'launcher_reports', 'launchers_mod', 'layout_mod', 'load_check', 'load_limits',
    'load_mass_overrides', 'load_part_clears', 'load_shared_stations', 'load_vto_limits', 'merge_sheets', 'mirror_map',
    'mirror_mod', 'mirror_reports', 'np', 'opt_id_station', 'option_kind', 'origin_for', 'os', 'overlay_reports',
    'overlays_mod', 'part_reports', 'parts_mod', 'partstores_mod', 'prune_chart_families', 'prune_dead_clears', 'r3',
    'rack_reports', 'rack_research_note', 'rackrules', 'racks_mod', 'retire_sheet', 'run', 'run_special', 'scan',
    'sheet_override', 'sheet_reports', 'special_sheets', 'special_stores', 'split_mod', 'station_id', 'stations_hash',
    'strip_mod', 'substitute_mod', 'sweep_mod', 'write_sheet',
]
# Task 6 dead code, see PROGRESS.md "Clean-up 2026-12-13: dead code"
REMOVED_DEAD = {"SHEET_KINDS", "opt_id_station"}
ADDED = {"write_buildwide"}                       # added by Task 1, after the original was saved


class BuildSplit(unittest.TestCase):
    def test_every_original_name_still_imports(self):
        from alm2 import build
        missing = sorted(n for n in (set(ORIGINAL_NAMES) | ADDED) - REMOVED_DEAD if not hasattr(build, n))
        self.assertEqual(missing, [])

    def test_new_modules_exist(self):
        for m in ("build_overrides", "build_special", "build_notes", "build_write"):
            self.assertTrue(os.path.exists(os.path.join(HERE, "alm2", m + ".py")), m)

    def test_moved_names_are_the_same_objects(self):
        from alm2 import build, build_overrides, build_special, build_notes, build_write
        self.assertIs(build.load_shared_stations, build_overrides.load_shared_stations)
        self.assertIs(build.special_stores, build_special.special_stores)
        self.assertIs(build.chart_note, build_notes.chart_note)
        self.assertIs(build.write_buildwide, build_write.write_buildwide)

    def test_shared_state_is_one_object(self):
        from alm2 import build, build_write, build_overrides
        for n in ("sheet_reports", "mirror_reports", "bay_reports", "merge_sheets", "special_sheets", "rack_reports",
                  "part_reports", "launcher_reports", "added_reports"):
            self.assertIs(getattr(build, n), getattr(build_write, n), n)
        self.assertIs(build._ORIGIN, build_overrides._ORIGIN)

    def test_no_module_imports_build(self):
        bad = []
        for p in sorted(glob.glob(os.path.join(HERE, "alm2", "build_*.py"))):
            with open(p, encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
            for n in ast.walk(tree):
                if isinstance(n, ast.ImportFrom) and ((n.level == 1 and n.module == "build") or n.module == "alm2.build"
                                                      or (n.level == 1 and n.module is None and any(a.name == "build" for a in n.names))):
                    bad.append(os.path.basename(p))
                if isinstance(n, ast.Import) and any(a.name == "alm2.build" for a in n.names):
                    bad.append(os.path.basename(p))
        self.assertEqual(bad, [])

    def test_files_under_800_lines(self):
        big = {}
        for p in glob.glob(os.path.join(HERE, "alm2", "build*.py")):
            with open(p, encoding="utf-8") as fh:
                n = sum(1 for _ in fh)
            if n > 800:
                big[os.path.basename(p)] = n
        self.assertEqual(big, {})

    def test_patched_shared_stations_still_reach_their_caller(self):
        """Review Focus 1: tests replace `build.load_shared_stations`; both callers must look it up on alm2.build."""
        from alm2 import addopts, build
        import tests.test_added_options_3720c as T
        calls = []
        old = build.load_shared_stations
        build.load_shared_stations = lambda path=None: calls.append(path) or {}
        try:
            addopts.apply(T.sheet3(), {"name": "t"}, {}, T.result(), T.TABLE)
        finally:
            build.load_shared_stations = old
        self.assertEqual(len(calls), 1)                                      # addopts.apply reaches the stub
        # the other caller, build_sheet, resolves the name in alm2.build's own globals (it stays in build.py)
        self.assertIs(build.build_sheet.__globals__, vars(build))
        self.assertIn("load_shared_stations", build.build_sheet.__code__.co_names)
        self.assertIs(build.load_shared_stations, old)                       # restored


if __name__ == "__main__":
    unittest.main()
