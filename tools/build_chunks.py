"""Chunked build for the device's 170 s command limit (2026-12-13 clean-up, Task 1).

    python3 tools/build_chunks.py run <tag> <i> <n> [--workers 4]   build chunk i of n of the scan's aircraft
    python3 tools/build_chunks.py fold <tag>                         check the partials cover every aircraft once, write the build-wide files

Partials go to <tmp>/alm_chunks/<tag>/<i>_<w>.json (tempfile.gettempdir(): /tmp on the cloud VM, %TEMP% on Windows).  The helpers (`chunk_of`, `split_workers`, `coverage_problems`,
`check_coverage`) are pure, so the tests import them without starting a build."""
import glob
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(tempfile.gettempdir(), "alm_chunks")     # /tmp/alm_chunks on the cloud VM, %TEMP%\alm_chunks on Windows


def chunk_of(names, i, n):
    """Chunk i (1-based) of n: a contiguous, even slice of `names`; the n chunks together are `names`."""
    k = len(names)
    return list(names[(i - 1) * k // n: i * k // n])


def split_workers(chunk, workers):
    """The chunk as `workers` contiguous slices (some may be empty); together they are the chunk, in order."""
    return [chunk_of(chunk, w, workers) for w in range(1, workers + 1)]


def coverage_problems(names, partials):
    """-> (names no partial covers, names covered more than once)."""
    seen = {}
    for p in partials:
        for a in p["aircraft"]:
            seen[a] = seen.get(a, 0) + 1
    return [a for a in names if a not in seen], sorted(a for a, c in seen.items() if c > 1 or a not in set(names))


def check_coverage(names, partials):
    missing, repeated = coverage_problems(names, partials)
    if missing or repeated:
        raise ValueError("partials do not cover the scan exactly once: missing %s, repeated or unknown %s" % (missing[:10], repeated[:10]))


def _scan_names():
    sys.path.insert(0, ROOT)
    from alm2 import scan
    return [a["name"] for a in scan.load()[0]]


def _worker(partial, names_file):
    sys.path.insert(0, ROOT)
    from alm2 import build
    with open(names_file, encoding="utf-8") as fh:
        names = json.load(fh)
    build.run(only=set(names), verbose=False, partial=partial)


def cmd_run(tag, i, n, workers):
    names = _scan_names()
    out = os.path.join(TMP, tag)
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    procs = []
    for w, part in enumerate(split_workers(chunk_of(names, i, n), workers), 1):
        if not part:
            continue
        nf = os.path.join(out, "%d_%d.names" % (i, w))
        with open(nf, "w", encoding="utf-8") as fh:
            json.dump(part, fh)
        procs.append((w, len(part), subprocess.Popen([sys.executable, os.path.abspath(__file__), "_worker",
                                                      os.path.join(out, "%d_%d.json" % (i, w)), nf])))
    bad = 0
    for w, k, p in procs:
        rc = p.wait()
        bad += rc != 0
        print("chunk %d/%d worker %d: %d aircraft, exit %d" % (i, n, w, k, rc))
    print("chunk %d/%d done in %.1f s" % (i, n, time.time() - t0))
    return 1 if bad else 0


def cmd_fold(tag):
    sys.path.insert(0, ROOT)
    from alm2 import build
    parts = []
    for f in sorted(glob.glob(os.path.join(TMP, tag, "*.json"))):
        with open(f, encoding="utf-8") as fh:
            parts.append(json.load(fh))
    check_coverage(_scan_names(), parts)
    build.write_buildwide(parts)
    print("fold %s: %d partials, %d aircraft" % (tag, len(parts), sum(len(p["aircraft"]) for p in parts)))
    return 0


def main(argv):
    if argv[0] == "_worker":
        _worker(argv[1], argv[2])
        return 0
    workers = 4
    if "--workers" in argv:
        k = argv.index("--workers")
        workers = int(argv[k + 1])
        argv = argv[:k] + argv[k + 2:]
    if argv[0] == "run":
        return cmd_run(argv[1], int(argv[2]), int(argv[3]), workers)
    if argv[0] == "fold":
        return cmd_fold(argv[1])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
