import contextlib
import io
import os
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import run_tests  # noqa: E402


class ParseResult(unittest.TestCase):
    def test_parse_ok(self):
        out = "........\n" + "-" * 70 + "\nRan 12 tests in 0.5s\n\nOK\n"
        self.assertEqual(run_tests.parse_result(out), (12, 0, 0))

    def test_parse_failed(self):
        out = "FAIL: x\n" + "-" * 70 + "\nRan 5 tests in 0.1s\n\nFAILED (failures=1, errors=2)\n"
        self.assertEqual(run_tests.parse_result(out), (5, 1, 2))

    def test_parse_crash(self):
        self.assertEqual(run_tests.parse_result("Traceback (most recent call last):\nImportError: no module\n"), (0, 0, 1))

    def test_parse_skipped_and_one_kind(self):
        self.assertEqual(run_tests.parse_result("Ran 1 test in 0.0s\n\nOK (skipped=1)\n"), (1, 0, 0))
        self.assertEqual(run_tests.parse_result("Ran 3 tests in 0.0s\n\nFAILED (errors=3, skipped=1)\n"), (3, 0, 3))


class ParseSkips(unittest.TestCase):
    """I-1 (final review): skipped and expected-failure tests are counted, not hidden."""

    def test_ok_with_skips(self):
        out = "Ran 5 tests in 0.1s\n\nOK (skipped=3)\n"
        self.assertEqual(run_tests.parse_skips(out), (3, 0))
        self.assertEqual(run_tests.parse_result(out), (5, 0, 0))

    def test_failed_with_skips(self):
        out = "Ran 6 tests in 0.1s\n\nFAILED (failures=1, skipped=2)\n"
        self.assertEqual(run_tests.parse_skips(out), (2, 0))
        self.assertEqual(run_tests.parse_result(out), (6, 1, 0))

    def test_ok_with_expected_failures(self):
        out = "Ran 4 tests in 0.1s\n\nOK (expected failures=1)\n"
        self.assertEqual(run_tests.parse_skips(out), (0, 1))
        self.assertEqual(run_tests.parse_result(out), (4, 0, 0))

    def test_expected_failures_are_not_failures(self):
        out = "Ran 4 tests in 0.1s\n\nFAILED (failures=1, expected failures=2, skipped=1)\n"
        self.assertEqual(run_tests.parse_result(out), (4, 1, 0))
        self.assertEqual(run_tests.parse_skips(out), (1, 2))

    def test_plain_ok_and_crash_have_none(self):
        self.assertEqual(run_tests.parse_skips("Ran 2 tests in 0s\n\nOK\n"), (0, 0))
        self.assertEqual(run_tests.parse_skips("Traceback...\n"), (0, 0))


def _tmp_pkg(root, body):
    pkg = os.path.join(root, "slowpkg")
    os.makedirs(pkg)
    open(os.path.join(pkg, "__init__.py"), "w").close()
    with open(os.path.join(pkg, "test_tiny.py"), "w") as fh:
        fh.write(body)
    return "slowpkg"


class RunModule(unittest.TestCase):
    def test_skipped_module_is_counted(self):
        with tempfile.TemporaryDirectory() as d:
            _tmp_pkg(d, "import unittest\nclass T(unittest.TestCase):\n"
                        "    def test_a(self): pass\n"
                        "    @unittest.skip('why')\n    def test_b(self): pass\n")
            r = run_tests.run_module("test_tiny", time.time() + 60, cwd=d, package="slowpkg", logs=d)
        self.assertEqual((r["status"], r["tests"], r["skipped"]), ("OK", 2, 1))

    def test_show_and_total_print_the_skip_count(self):
        r = {"module": "test_fast", "seconds": 0.2, "tests": 2, "failures": 0, "errors": 0, "status": "OK", "ids": [],
             "skipped": 1, "expected": 0}
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            run_tests.show(r)
        self.assertEqual(buf.getvalue().strip(), "0 2 OK test_fast skipped=1")
        self.assertEqual(run_tests.total_line([r, dict(r, skipped=2)], 7),
                         "TOTAL 4 tests, 0 failures, 0 errors, 3 skipped, 7 s")

    def test_timeout_is_an_error_and_keeps_the_earlier_output(self):
        body = ("import sys, time, unittest\n"
                "sys.stderr.write('EARLY-STDERR\\n'); sys.stderr.flush()\n"
                "sys.stdout.write('EARLY-STDOUT\\n'); sys.stdout.flush()\n"
                "class T(unittest.TestCase):\n    def test_sleep(self): time.sleep(30)\n")
        with tempfile.TemporaryDirectory() as d:
            _tmp_pkg(d, body)
            r = run_tests.run_module("test_tiny", time.time() + 1, cwd=d, package="slowpkg", logs=d)
            with open(os.path.join(d, "test_tiny.log"), encoding="utf-8") as fh:
                log = fh.read()
        self.assertEqual(r["status"], "ERROR")
        self.assertGreaterEqual(r["errors"], 1)
        self.assertIn("EARLY-STDERR", log)
        self.assertIn("EARLY-STDOUT", log)
        self.assertIn("TIMEOUT", log)

    def test_a_log_that_says_timeout_is_not_a_timeout(self):
        body = ("import unittest\nclass T(unittest.TestCase):\n    def test_x(self): self.fail('TIMEOUT in my message')\n")
        with tempfile.TemporaryDirectory() as d:
            _tmp_pkg(d, body)
            r = run_tests.run_module("test_tiny", time.time() + 60, cwd=d, package="slowpkg", logs=d)
        self.assertEqual(r["status"], "FAILED")


class FailOnSkip(unittest.TestCase):
    def _run(self, *args):
        with tempfile.TemporaryDirectory() as d:
            _tmp_pkg(d, "import unittest\nclass T(unittest.TestCase):\n    @unittest.skip('why')\n    def test_b(self): pass\n")
            tests_dir = os.path.join(d, "tests")
            os.makedirs(tests_dir)
            os.rename(os.path.join(d, "slowpkg", "test_tiny.py"), os.path.join(tests_dir, "test_tiny.py"))
            open(os.path.join(tests_dir, "__init__.py"), "w").close()
            old = (run_tests.ROOT, run_tests.TIMES, run_tests.LOGS)
            run_tests.ROOT, run_tests.TIMES, run_tests.LOGS = d, os.path.join(d, "times.json"), os.path.join(d, "logs")
            try:
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    rc = run_tests.main(list(args))
            finally:
                run_tests.ROOT, run_tests.TIMES, run_tests.LOGS = old
        return rc, out.getvalue()

    def test_default_ignores_skips(self):
        rc, out = self._run()
        self.assertEqual(rc, 0)
        self.assertIn("1 skipped", out)

    def test_flag_fails_on_a_skip(self):
        rc, out = self._run("--fail-on-skip")
        self.assertEqual(rc, 1)


class Order(unittest.TestCase):
    def test_order_longest_first_unknown_first(self):
        times = {"a": 1.0, "b": 50.0, "c": 7.5}
        self.assertEqual(run_tests.order(["a", "c", "new2", "b", "new1"], times), ["new1", "new2", "b", "c", "a"])


class FailingIds(unittest.TestCase):
    def test_failing_ids(self):
        out = ("ERROR: setUpClass (tests.test_x.Foo)\nTraceback...\n" + "=" * 70 + "\n"
               "FAIL: test_a (tests.test_x.Foo)\nTraceback...\n" + "=" * 70 + "\n"
               "FAIL: test_b (tests.test_x.Foo.test_b)\n  a line: FAIL: not at the start\n"
               "Ran 3 tests in 0.1s\n\nFAILED (failures=2, errors=1)\n")
        self.assertEqual(run_tests.failing_ids(out), ["ERROR: setUpClass (tests.test_x.Foo)", "FAIL: test_a (tests.test_x.Foo)",
                                                      "FAIL: test_b (tests.test_x.Foo.test_b)"])
        self.assertEqual(run_tests.failing_ids("Ran 1 test in 0s\n\nOK\n"), [])


if __name__ == "__main__":
    unittest.main()
