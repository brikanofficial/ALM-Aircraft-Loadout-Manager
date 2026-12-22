"""charts.frozen(): inside the block charts.load() lists the chart folder and checks file times once per (folder, settings)
(2026-12-13 clean-up, Task 2); outside any block every call checks, as before."""
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

from alm2 import charts


class FrozenTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self._dir = charts.DIR
        charts.DIR = self.tmp
        charts._cache.clear()
        self.write("G1_a.json", {})

    def tearDown(self):
        charts.DIR = self._dir
        charts._cache.clear()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, name, data):
        with open(os.path.join(self.tmp, name), "w", encoding="utf-8") as fh:
            json.dump(data, fh)

    def test_folder_listed_once_inside_frozen(self):
        with mock.patch.object(charts, "_files", wraps=charts._files) as spy:
            with charts.frozen():
                charts.load()
                charts.load(self.tmp)
                self.assertEqual(spy.call_count, 1)
            charts.load()
            charts.load()
            self.assertEqual(spy.call_count, 3)              # outside a block every call checks

    def test_settings_are_part_of_the_key_inside_frozen(self):
        with charts.frozen():
            a = charts.load()
            with mock.patch.dict(os.environ, {"ALM2_H6_BAY_TU16": "off"}):
                b = charts.load()
            self.assertIsNot(a, b)
            self.assertIs(charts.load(), a)

    def test_change_inside_block_is_not_seen_but_after_block_is(self):
        with charts.frozen():
            self.assertEqual(charts.load()["files"], ["G1_a.json"])
            self.write("G2_b.json", {})
            self.assertEqual(charts.load()["files"], ["G1_a.json"])
        self.assertEqual(charts.load()["files"], ["G1_a.json", "G2_b.json"])

    def test_change_after_block_is_seen(self):
        with charts.frozen():
            charts.load()
        self.write("G2_b.json", {})
        self.assertEqual(charts.load()["files"], ["G1_a.json", "G2_b.json"])

    def test_nested_blocks_keep_the_freeze(self):
        with mock.patch.object(charts, "_files", wraps=charts._files) as spy:
            with charts.frozen():
                charts.load()
                with charts.frozen():
                    charts.load()
                charts.load()
                self.assertEqual(spy.call_count, 1)
            self.write("G2_b.json", {})
            self.assertEqual(charts.load()["files"], ["G1_a.json", "G2_b.json"])

    def test_block_ends_on_an_exception(self):
        with self.assertRaises(RuntimeError):
            with charts.frozen():
                charts.load()
                raise RuntimeError("x")
        self.write("G2_b.json", {})
        self.assertEqual(charts.load()["files"], ["G1_a.json", "G2_b.json"])


if __name__ == "__main__":
    unittest.main()
