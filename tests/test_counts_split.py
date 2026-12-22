"""Task 4 (ALM clean-up): alm2/counts.py split by job; every old name still reachable, no cycles, no huge files."""
import ast
import glob
import os
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Top-level names of the original alm2/counts.py (2577 lines), frozen 2026-12-13 from the saved original so this test does not read review/.
ORIGINAL_NAMES = [
    'BAY_FIT_M', 'BOMB_TYPES', 'CARRIER_NEAR_M', 'CARRIER_TOUCH_M', 'CLEARED', 'ENTRY_FIELDS', 'FLOAT_M', 'GEAR_TOUCH',
    'GROUND_MIN_M', 'LAUNCHER', 'LAUNCHER_GROUP_SIG', 'LIFT_CELL_M', 'LIFT_CLEAR_M', 'LIFT_DOWN_M', 'LIFT_GAP_M',
    'LIFT_MIN_M', 'LIFT_UNDER_M', 'LIFT_UP_M', 'MAX_SUBSETS', 'MAX_VERSIONS_CHECKED', 'RACK_BY_COUNT', 'RACK_MESH',
    'RACK_SIG', 'RACK_STORE_MAX_M', 'READY_LOADED_SIG', 'SAME_M', 'Solver', 'TimeUp', 'U', 'VERSION', 'WEAPON_TYPES',
    '_PAIR_MEMO', '_arr', '_clear_versions', '_dedupe_versions', '_group', '_mirror_rot', '_prefix', '_ready', '_station',
    '_stock_years', 'add_chart_families', 'alm_rack_ids', 'alm_signature', 'almracks', 'annotate', 'base_rack_records',
    'beamswap', 'carriage_info', 'carriage_mod', 'carriage_signature', 'charts', 'classify_option', 'config',
    'container_arrangement', 'container_place', 'draw', 'geo', 'group_arrangement', 'group_lists', 'hashlib', 'itertools',
    'json', 'launcher_group_element', 'layers_mod', 'load', 'mesh', 'meshsig', 'np', 'os', 'place_by_group', 'pylons',
    'rack_of_group', 'rack_signature', 'rackrules', 'racks_mod', 're', 'ready_loaded_element', 'run', 'scan', 'signature',
    'solve_aircraft', 'ter_drop_order', 'time', 'unit_of', 'world_points',
]

# Method names of the original Solver class, frozen the same way.
ORIGINAL_SOLVER_METHODS = [
    '__init__', '_af_points', '_all_insts', '_alm_fit', '_candidates', '_carriage_part', '_freq', '_groups_used', '_inst',
    '_lift_refine', '_member', '_mirror', '_rack_id_of', '_rack_pylon', '_single_holder', '_single_index', '_store_limit',
    '_subsets', '_tri_hit', '_weight', 'af_for', 'allowed_for', 'alm_lift', 'alm_mount', 'alm_rack_extra', 'alm_racks_for',
    'base_cap', 'baseline', 'bay_envelope', 'candidates', 'chart_extra', 'clears', 'evaluate', 'hidden_for', 'instances',
    'mirror', 'parts', 'plan', 'pylon_single', 'pylon_y', 'rack_position_arrangement', 'rack_ref_option', 'ref_option',
    'solve', 'stock_geometry', 'stock_ground', 'stock_insts', 'strict_clears', 'strict_entry', 'subset_candidates',
    'ter_layouts', 'unusable_locks', 'versions_for',
]
# Task 6 may add the names of dead code it removes here; the test then no longer requires them.
REMOVED_DEAD = set()


class CountsSplit(unittest.TestCase):
    def test_every_original_name_still_imports(self):
        from alm2 import counts
        missing = sorted(n for n in set(ORIGINAL_NAMES) - REMOVED_DEAD if not hasattr(counts, n))
        self.assertEqual(missing, [])

    def test_solver_keeps_every_method(self):
        from alm2 import counts
        self.assertEqual(sorted(m for m in ORIGINAL_SOLVER_METHODS if not hasattr(counts.Solver, m)), [])

    def test_solver_is_the_one_class(self):
        from alm2 import counts, counts_solver
        self.assertIs(counts.Solver, counts_solver.Solver)

    def test_shared_state_is_one_object(self):
        from alm2 import counts, counts_common
        self.assertIs(counts.CLEARED, counts_common.CLEARED)
        self.assertIs(counts._PAIR_MEMO, counts_common._PAIR_MEMO)

    def test_no_module_imports_counts(self):
        bad = []
        for p in sorted(glob.glob(os.path.join(HERE, "alm2", "counts_*.py"))):
            with open(p, encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
            for n in ast.walk(tree):
                if isinstance(n, ast.ImportFrom) and ((n.level == 1 and n.module == "counts") or n.module in ("alm2.counts",)
                                                      or (n.level == 1 and n.module is None and any(a.name == "counts" for a in n.names))):
                    bad.append(os.path.basename(p))
                if isinstance(n, ast.Import) and any(a.name == "alm2.counts" for a in n.names):
                    bad.append(os.path.basename(p))
        self.assertEqual(bad, [])

    def test_files_under_800_lines(self):
        big = {}
        for p in glob.glob(os.path.join(HERE, "alm2", "counts*.py")):
            with open(p, encoding="utf-8") as fh:
                n = sum(1 for _ in fh)
            if n > 800:
                big[os.path.basename(p)] = n
        self.assertEqual(big, {})


if __name__ == "__main__":
    unittest.main()
