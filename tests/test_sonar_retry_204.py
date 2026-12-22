"""2.0.4: a failed sonar lookup is not cached. Parallel build workers that open the layers while the layer index is being
rewritten can fail once; caching that failure made an active buoy (ALM's SSQ-50) 'passive' for the rest of a worker's sheets."""
import unittest
from unittest import mock

from alm2 import layers, layout


class SonarRetryTests(unittest.TestCase):
    def test_failed_lookup_is_retried_not_cached(self):
        layout._SONAR.pop("t_any_buoy", None)
        with mock.patch.object(layers, "open_layers", side_effect=OSError("layer index being rewritten")):
            self.assertEqual(layout.sonar_active_map(["t_any_buoy"]), {})
        self.assertNotIn("t_any_buoy", layout._SONAR)


if __name__ == "__main__":
    unittest.main()
