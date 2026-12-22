"""Task 1 of the 2026-12-13 clean-up: the chunked build's pure logic (nothing here writes under build/)."""
import json
import glob
import os
import re
import tempfile
import unittest

from alm2 import build
from tools import build_chunks, build_manifest

FILES = ["stations_index.json", "parts_validation.json", "mirror_completion.json", "families.json", "bay_check.json",
         "part_stores.json", "launcher_stations.json", "added_options.json"]


def _part(order, names):
    fams = {"families": [{"id": "f1"}, {"id": "f2"}], "rejected_links": []}
    return {"aircraft": list(names), "order": order, "families": fams,
            "index": [{"aircraft": n, "layer": "L", "sheet": True, "stations": 2, "options": 3} for n in names],
            "sheet_reports": {n: {"ok": 1} for n in names},
            "mirror_reports": {n: {"added": [n] if n == names[0] else [], "skipped": []} for n in names},
            "bay_reports": {n: ({"clash": 1} if n == names[-1] else {}) for n in names},
            "part_reports": {n: {"p": 1} for n in names},
            "launcher_reports": {n: {"folded": []} for n in names},
            "added_reports": {n: {"rows": []} for n in names}}


class BuildChunksTests(unittest.TestCase):
    def test_write_buildwide_is_order_independent(self):
        a, b = _part(0, ["ac_a", "ac_b"]), _part(2, ["ac_c", "ac_d"])
        with tempfile.TemporaryDirectory() as d0, tempfile.TemporaryDirectory() as d1:
            for parts, d in (([a, b], d0), ([b, a], d1)):
                build.write_buildwide(json.loads(json.dumps(parts)), d)
            for f in FILES:
                with open(os.path.join(d0, f), "rb") as x, open(os.path.join(d1, f), "rb") as y:
                    self.assertEqual(x.read(), y.read(), f)
            with open(os.path.join(d0, "stations_index.json"), encoding="utf-8") as fh:
                self.assertEqual([e["aircraft"] for e in json.load(fh)], ["ac_a", "ac_b", "ac_c", "ac_d"])

    def test_manifest_write_refuses_an_existing_label_unless_forced(self):
        """M-2 (final review): `write <label>` must not silently overwrite manifest_<label>.json."""
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as d:
            old = (build_manifest.B, build_manifest.collect)
            build_manifest.B = d
            calls = []
            build_manifest.collect = lambda: calls.append(1) or {"a": str(len(calls)), "_all": "all%d" % len(calls)}
            path = os.path.join(d, "manifest_x.json")
            try:
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
                    self.assertEqual(build_manifest.main(["write", "x"]), 0)
                    with open(path, encoding="utf-8") as fh:
                        first = fh.read()
                    self.assertEqual(build_manifest.main(["write", "x"]), 1)          # refused
                    with open(path, encoding="utf-8") as fh:
                        self.assertEqual(fh.read(), first)                             # untouched
                    self.assertEqual(build_manifest.main(["write", "x", "--force"]), 0)
                    with open(path, encoding="utf-8") as fh:
                        self.assertNotEqual(fh.read(), first)
                    self.assertEqual(build_manifest.main(["write", "y"]), 0)           # a new label is fine
            finally:
                build_manifest.B, build_manifest.collect = old
            self.assertIn("exists", err.getvalue())

    def test_chunks_cover_every_aircraft_once(self):
        names = ["a%02d" % i for i in range(37)]
        for n in range(1, 14):
            got = []
            for i in range(1, n + 1):
                chunk = build_chunks.chunk_of(names, i, n)
                parts = build_chunks.split_workers(chunk, 4)
                self.assertEqual(len(parts), 4)
                self.assertEqual([x for p in parts for x in p], chunk)
                got += chunk
            self.assertEqual(got, names, n)

    def test_fold_refuses_missing_or_repeated_aircraft(self):
        names = ["a", "b", "c"]
        ok = [{"aircraft": ["a", "b"]}, {"aircraft": ["c"]}]
        self.assertEqual(build_chunks.coverage_problems(names, ok), ([], []))
        build_chunks.check_coverage(names, ok)
        with self.assertRaises(ValueError):
            build_chunks.check_coverage(names, ok[:1])
        with self.assertRaises(ValueError):
            build_chunks.check_coverage(names, ok + [{"aircraft": ["b"]}])
        self.assertEqual(build_chunks.coverage_problems(names, ok[:1]), (["c"], []))

    def test_manifest_covers_every_folder_build_run_writes(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        found = set()
        mods = ["alm2/" + os.path.basename(p) for p in sorted(glob.glob(os.path.join(root, "alm2", "build*.py")))]     # build.py + its Task 5 split
        for f in mods + ["alm2/overlays.py"]:
            with open(os.path.join(root, f), encoding="utf-8") as fh:
                src = fh.read()
            found |= set(re.findall(r'config\.BUILD, "([A-Za-z_]+)"', src))
        src = ""
        for f in mods:
            with open(os.path.join(root, f), encoding="utf-8") as fh:
                src += fh.read()
        found |= set(re.findall(r'os\.path\.dirname\(folder\.rstrip\("/"\)\), "([A-Za-z_]+)"', src))     # retire_sheet's target
        self.assertIn("excluded", found)
        known = set(build_manifest.DIRS) | set(build_manifest.NOT_OUTPUT)
        self.assertEqual(found - known, set(), "a build/ folder run uses is neither in the manifest nor marked as not output")
        for d in ("stations", "stations_merge", "stations_special", "overlays", "excluded"):
            self.assertIn(d, build_manifest.DIRS)
        for f in re.findall(r'os\.path\.join\(out_dir, "([a-z_]+\.json)"\)', src):
            self.assertIn(f, build_manifest.WIDE)


if __name__ == "__main__":
    unittest.main()
