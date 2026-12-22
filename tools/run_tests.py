"""Parallel test runner: python3 tools/run_tests.py [--workers N] [--timeout S] [--fail-on-skip] [module ...]

Defaults: 4 workers and a 165 s limit on the cloud VM (its command limit); on Windows (Brikan's PC, 2026-12-15) one worker per
core up to 20 and no time limit. --timeout 0 = no limit anywhere.

Runs each tests/test_*.py as its own `python3 -m unittest tests.<m>` process. Modules in SERIAL run first, one at a time; the
rest run in parallel, longest first (times from build/test_times.json, timings only, rewritten each run; unknown modules first).
Prints `<seconds> <tests> <OK|FAILED|ERROR> <module> skipped=<n>` per module (and the ids of its failing tests under it;
`expected_failures=<n>` is added when there are any), then
`TOTAL <tests> tests, <failures> failures, <errors> errors, <skipped> skipped, <seconds> s`. Exit 0 only if every module is OK.
Skipped tests are counted, not hidden; --fail-on-skip makes any skip exit 1 (off by default).
Each module's full output is kept in <tmp>/alm_run_tests/<module>.log (the device's /tmp, not the synced folder).

SERIAL: modules that write where another module reads. Empty after the Task 3 survey: every writing test writes into a temp
dir (fixture.configure / tempfile) or to a path nothing else reads (see PROGRESS.md).
"""
import argparse
import concurrent.futures
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIMES = os.path.join(ROOT, "build", "test_times.json")
LOGS = os.path.join(tempfile.gettempdir(), "alm_run_tests")
SERIAL = set()


def parse_result(output):
    """(tests, failures, errors) from unittest's text; no 'Ran' line (a crash) is (0, 0, 1)."""
    m = re.search(r"^Ran (\d+) tests? in ", output, re.M)
    if not m:
        return (0, 0, 1)
    f = re.search(r"^FAILED \(([^)]*)\)", output, re.M)
    fails = errs = 0
    if f:
        for key, n in re.findall(r"(?<!expected )(failures|errors)=(\d+)", f.group(1)):    # not "expected failures="
            if key == "failures":
                fails = int(n)
            else:
                errs = int(n)
    return (int(m.group(1)), fails, errs)


def parse_skips(output):
    """(skipped, expected_failures) from the closing `OK (skipped=3)` / `FAILED (failures=1, skipped=2)` /
    `OK (expected failures=1)` line; (0, 0) when there is none (plain OK, or a crash)."""
    m = re.search(r"^(?:OK|FAILED) \(([^)]*)\)", output, re.M)
    skipped = expected = 0
    if m:
        for key, n in re.findall(r"(skipped|expected failures)=(\d+)", m.group(1)):
            if key == "skipped":
                skipped = int(n)
            else:
                expected = int(n)
    return (skipped, expected)


def failing_ids(output):
    """The 'FAIL: ...' / 'ERROR: ...' header lines of unittest output, e.g. 'FAIL: test_a (tests.test_x.Foo)'."""
    return [m.group(0).rstrip() for m in re.finditer(r"^(?:FAIL|ERROR): .+$", output, re.M)]


def order(modules, times):
    """Unknown modules first (by name), then the known ones, longest first."""
    unknown = sorted(m for m in modules if m not in times)
    known = sorted((m for m in modules if m in times), key=lambda m: (-times[m], m))
    return unknown + known


def load_times():
    try:
        with open(TIMES, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def _text(x):
    """A TimeoutExpired's captured stream: bytes or str, or None."""
    if x is None:
        return ""
    return x.decode("utf-8", "replace") if isinstance(x, bytes) else x


def run_module(mod, deadline, cwd=None, package="tests", logs=None):
    """Run one module; cwd/package/logs default to the real suite (the tests override them to run a scratch module)."""
    cwd = cwd or ROOT
    logs = logs or LOGS
    t0 = time.time()
    left = None if deadline is None else max(1.0, deadline - t0)
    timed_out = False
    try:
        p = subprocess.run([sys.executable, "-m", "unittest", package + "." + mod], cwd=cwd, capture_output=True, text=True,
                           errors="replace", timeout=left)
        out, rc = p.stdout + p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        # unittest writes to stderr, so keep both streams
        out = _text(e.stdout) + _text(e.stderr) + "\nTIMEOUT\n"
        rc = -1
        timed_out = True
    secs = time.time() - t0
    os.makedirs(logs, exist_ok=True)
    with open(os.path.join(logs, mod + ".log"), "w", encoding="utf-8") as fh:
        fh.write(out)
    n, f, e = parse_result(out)
    skipped, expected = parse_skips(out)
    if rc == 0 and not f and not e:
        status = "OK"
    elif n and (f or e) and not timed_out:
        status = "FAILED"
    else:
        status = "ERROR"
        if not (f or e):
            e = 1
    return {"module": mod, "seconds": secs, "tests": n, "failures": f, "errors": e, "status": status, "ids": failing_ids(out),
            "skipped": skipped, "expected": expected}


def show(r):
    extra = " expected_failures=%d" % r["expected"] if r.get("expected") else ""
    print("%d %d %s %s skipped=%d%s" % (round(r["seconds"]), r["tests"], r["status"], r["module"], r["skipped"], extra), flush=True)
    for i in r["ids"]:
        print("    " + i, flush=True)


def total_line(results, seconds):
    tot = [sum(r[k] for r in results) for k in ("tests", "failures", "errors", "skipped")]
    return "TOTAL %d tests, %d failures, %d errors, %d skipped, %d s" % (tot[0], tot[1], tot[2], tot[3], round(seconds))


def main(argv=None):
    ap = argparse.ArgumentParser()
    local = os.name == "nt"
    ap.add_argument("--workers", type=int, default=min(20, os.cpu_count() or 4) if local else 4)
    ap.add_argument("--timeout", type=float, default=0 if local else 165)
    ap.add_argument("--fail-on-skip", action="store_true", help="exit 1 if any test was skipped (default: skips do not fail the run)")
    ap.add_argument("modules", nargs="*")
    a = ap.parse_args(argv)
    t0 = time.time()
    deadline = t0 + a.timeout if a.timeout > 0 else None
    allm = sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(ROOT, "tests", "test_*.py")))
    want = [re.sub(r"^tests[./]", "", m).replace(".py", "") for m in a.modules]
    for m in want:
        if m not in allm:
            print("unknown module: " + m, file=sys.stderr)
            return 2
    mods = want or allm
    times = load_times()
    serial = [m for m in order(mods, times) if m in SERIAL]
    rest = [m for m in order(mods, times) if m not in SERIAL]
    results = []
    for m in serial:
        r = run_module(m, deadline)
        show(r)
        results.append(r)
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, a.workers)) as ex:
        for r in ex.map(lambda m: run_module(m, deadline), rest):
            show(r)
            results.append(r)
    new = dict(times)
    for r in results:
        new[r["module"]] = round(r["seconds"], 2)
    try:
        with open(TIMES, "w", encoding="utf-8") as fh:
            json.dump(new, fh, indent=0, sort_keys=True)
    except OSError as e:
        print("could not write %s: %s" % (TIMES, e), file=sys.stderr)
    print(total_line(results, time.time() - t0))
    skipped = sum(r["skipped"] for r in results)
    if a.fail_on_skip and skipped:
        print("--fail-on-skip: %d skipped" % skipped, file=sys.stderr)
        return 1
    return 0 if all(r["status"] == "OK" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
