"""Rebuild until nothing is stale (2026-12-15: builds moved from the cloud VM to Brikan's PC).

    python tools/rebuild.py [--workers N] [--max-passes 8] [--scan] [--measure-only]

The cloud's 2.0.4 build needed five hand-run passes of measure -> recompute -> rebuild, each split into 2-minute rounds for the
device's command limit. This does the same loop in one command, with no time limits:

  0. --scan: read the game and the enabled mods again first (python -m alm2 scan); without it the last scan is used.
  1. measure (tools/measure_stale.py, N shards): the aircraft whose cached step results no longer match their inputs.
  2. every step with stale aircraft, in pipeline order (ORDER), recomputed in N parallel workers (the step's own run() on disjoint
     shards, no time budget, the step's closing build skipped - as tools/regen_counts.py did on the cloud).
  3. the full build (tools/build_chunks.py: one chunk, N workers, then fold).
  4. back to 1, until the measure finds nothing stale and no sheet carries a stale note; after --max-passes it stops with exit 1.

Deleting is not allowed in the synced folder (standing rule): a step's own clean-up (counts' stage files) moves the file into
build/_to_delete/ instead. Each pass is logged to build/rebuild_log.json. --measure-only prints the measure and changes nothing."""
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_chunks      # noqa: E402
import measure_stale     # noqa: E402

ORDER = ["check", "parts", "counts", "addopts", "partstores", "contacts", "bays", "strips", "sweep"]
MODULE = {"strips": "strip"}          # measure's step name -> alm2 module
LOG = os.path.join(ROOT, "build", "rebuild_log.json")


def shards(names, n):
    """names as at most n round-robin shards, none empty."""
    n = max(1, min(n, len(names)))
    return [names[i::n] for i in range(n)]


def _worker(step, names_csv):
    """One recompute worker (subprocess): the step's run() for these aircraft, no budget, no closing build."""
    sys.path.insert(0, ROOT)
    os.chdir(ROOT)
    from alm2 import build, layers
    build.run = lambda *a, **k: None
    real_remove = os.remove
    bin_ = os.path.join(ROOT, "build", "_to_delete")

    def keep(path, *a, **k):          # no deletes in the synced folder: move instead
        os.makedirs(bin_, exist_ok=True)
        os.replace(path, os.path.join(bin_, "%d_%d_%s" % (int(time.time() * 1000), os.getpid(), os.path.basename(path))))
    os.remove = keep
    real_open = layers.open_layers

    def open_retry(*a, **k):          # parallel workers may race on build/cache/layers.pkl
        for i in range(5):
            try:
                return real_open(*a, **k)
            except FileNotFoundError:
                time.sleep(1 + i)
        return real_open(*a, **k)
    layers.open_layers = open_retry
    mod = __import__("alm2." + MODULE.get(step, step), fromlist=["run"])
    mod.run(set(names_csv.split(",")), budget=1e9, fresh=False, verbose=False)   # an exception exits non-zero
    os.remove = real_remove
    return 0


def regen(step, names, workers):
    t0 = time.time()
    procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "_worker", step, ",".join(part)], cwd=ROOT)
             for part in shards(sorted(names), workers)]
    bad = sum(p.wait() != 0 for p in procs)
    print("  %-10s %3d aircraft, %d workers, %.0f s%s" % (step, len(names), len(procs), time.time() - t0, ", %d FAILED" % bad if bad else ""),
          flush=True)
    return bad == 0


def full_build(workers, tag):
    t0 = time.time()
    rc = build_chunks.cmd_run(tag, 1, 1, workers)
    if rc == 0:
        rc = build_chunks.cmd_fold(tag)
    print("  build: exit %d, %.0f s" % (rc, time.time() - t0), flush=True)
    return rc == 0


def counts_of(res):
    return {k: len(v) for k, v in res["stale"].items() if v}, {k: len(v) for k, v in res["stale_notes"].items()}


def main(argv):
    if argv and argv[0] == "_worker":
        return _worker(argv[1], argv[2])
    workers, passes, scan, only_measure = measure_stale.default_workers(), 8, False, False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--workers":
            workers = int(argv[i + 1]); i += 1
        elif a == "--max-passes":
            passes = int(argv[i + 1]); i += 1
        elif a == "--scan":
            scan = True
        elif a == "--measure-only":
            only_measure = True
        else:
            print(__doc__); return 2
        i += 1
    os.chdir(ROOT)
    t_all = time.time()
    log = []
    if scan and not only_measure:
        t0 = time.time()
        rc = subprocess.call([sys.executable, "-m", "alm2", "scan"], cwd=ROOT)
        print("scan: exit %d, %.0f s" % (rc, time.time() - t0), flush=True)
        if rc:
            return 1
    built_for_notes = False
    for n in range(1, passes + 1):
        print("pass %d: measure" % n, flush=True)
        res = measure_stale.measure(None, workers)
        stale, notes = counts_of(res)
        log.append({"pass": n, "stale": stale, "stale_notes": notes, "time": time.strftime("%Y-%m-%d %H:%M:%S")})
        if only_measure:
            break
        if not stale and not notes:
            print("DONE after %d pass(es), %.0f s: nothing stale, no stale notes" % (n, time.time() - t_all))
            _write_log(log)
            return 0
        if not stale:                     # only notes left: one build clears them, a second time means they stay
            if built_for_notes:
                print("STOP: stale notes remain after a build: %s" % notes)
                _write_log(log)
                return 1
            built_for_notes = True
        ok = True
        for step in ORDER:
            names = res["stale"].get(step) or []
            if names:
                ok = regen(step, names, workers) and ok
        if not ok:
            print("STOP: a recompute worker failed (see its output above)")
            _write_log(log)
            return 1
        if not full_build(workers, "rebuild_%d_%d" % (int(time.time()), n)):
            _write_log(log)
            return 1
    _write_log(log)
    if only_measure:
        return 0
    print("STOP: still stale after %d passes" % passes)
    return 1


def _write_log(log):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(log, fh, indent=1)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
