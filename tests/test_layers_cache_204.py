"""2.0.4: the layer index cache is written best-effort, through a temp file of its own per process. Parallel build workers
that re-indexed at the same moment raced on one shared 'layers.pkl.tmp' and crashed (FileNotFoundError on the rename)."""
import os
import shutil
import unittest
from unittest import mock

from tests import fixture


class LayerCacheRaceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = fixture.make()
        self.restore = fixture.configure(self.tmp)

    def tearDown(self):
        self.restore()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_a_lost_cache_rename_does_not_crash_open_layers(self):
        from alm2 import layers
        with mock.patch.object(layers.os, "replace", side_effect=FileNotFoundError("taken by another worker")):
            L = layers.open_layers()
        self.assertTrue(L.layers)

    def test_each_process_writes_its_own_temp_file(self):
        from alm2 import layers
        seen, real = [], os.replace
        def spy(src, dst):
            seen.append(src)
            return real(src, dst)
        with mock.patch.object(layers.os, "replace", side_effect=spy):
            layers.open_layers()
        self.assertTrue(seen)
        self.assertTrue(all(str(os.getpid()) in os.path.basename(s) for s in seen))


if __name__ == "__main__":
    unittest.main()
