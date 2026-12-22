"""Which cached step results are stale (read-only for the sheets; layer and mesh caches may refresh themselves).

    python tools/measure_stale.py OUTFILE [--workers N]

Mirrors each resumable step's run() skip test, per aircraft: counts addopts check parts contacts strips sweep bays partstores, plus
the sheets' stale notes. 2026-12-15: brought over from review/rel204/measure.py (the 2.0.4 build's measure, logic unchanged) and
run as N parallel shards (round-robin over the scan's aircraft) instead of the cloud's one shard per command. OUTFILE gets
{"stale": {step: [aircraft, ...]}, "stale_notes": {kind: [aircraft, ...]}}; a summary is printed."""
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEPS = "counts addopts check parts contacts strips sweep bays partstores".split()


def _rd(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def shard(out, sh, ns):
    sys.path.insert(0, ROOT)
    from alm2 import scan, config, counts, check, parts, contacts, strip, sweep, bays, addopts, partstores, layers as layers_mod
    aircraft, stores = scan.load()
    B = config.BUILD

    def cached_sig(d, n):
        p = os.path.join(B, d, n + ".json")
        return _rd(p).get("signature") if os.path.isfile(p) else None

    stale = {k: [] for k in STEPS}
    racks = counts.base_rack_records(stores)
    table = addopts.load_table()
    families = addopts.families_index()
    lay = layers_mod.open_layers()
    margin = config.MARGIN_M
    for idx, ac in enumerate(aircraft):
        if idx % ns != sh:
            continue
        n = ac["name"]
        sp = scan.step_sheet_path(n)
        sheet = _rd(sp) if os.path.isfile(sp) else None
        if sheet is not None:
            if any(s.get("families") for s in sheet["stations"]):
                if cached_sig("counts", n) != counts.signature(ac, sheet, stores, racks): stale["counts"].append(n)
            if cached_sig("check", n) != check.signature(ac, sheet, stores, margin): stale["check"].append(n)
            if ac["optional_parts"] and cached_sig("parts", n) != parts._signature(ac, sheet, stores): stale["parts"].append(n)
            if cached_sig("contacts", n) != contacts._signature(ac, sheet, stores, contacts._carriers(n, sheet)): stale["contacts"].append(n)
            if cached_sig("strips", n) != strip.signature(ac, sheet): stale["strips"].append(n)
            if bays.needed(sheet) and cached_sig("bays", n) != bays.signature(ac, sheet, stores): stale["bays"].append(n)
        if n in table:
            sh2 = partstores.pre_rule_sheet(n)
            if sh2 is None:
                stale["addopts"].append(n)          # no pre-rule sheet yet: addopts must run
            else:
                rws = addopts.rows(n, sh2, table)
                if cached_sig("addopts", n) != addopts.signature(ac, sh2, stores, rws, families): stale["addopts"].append(n)
        bp = os.path.join(B, "stations", n + ".json")
        if os.path.isfile(bp):
            sw = sweep.aircraft_spec(lay, ac)
            if sw is not None:
                old = sweep.load(n)
                if not (old and old.get("signature") == sweep.signature(ac, _rd(bp), stores, sw, margin)): stale["sweep"].append(n)
        if ac.get("sensors") or ac.get("optional_parts"):
            sh3, facts, rename = partstores._step_inputs(ac, stores)
            if sh3 is not None:
                cands, _ = partstores.candidates(ac, sh3, facts, rename)
                if cands and cached_sig("partstores", n) != partstores.signature(ac, sh3, stores, cands, rename): stale["partstores"].append(n)
    notes = {}
    if sh == 0:
        for f in sorted(os.listdir(os.path.join(B, "stations"))):
            if not f.endswith(".json"):
                continue
            for nt in _rd(os.path.join(B, "stations", f)).get("notes", []):
                k = nt.get("kind", "")
                if "stale" in k or k == "counts_not_computed":
                    notes.setdefault(k, []).append(f[:-5])
    with open(out, "w", encoding="utf-8") as fh:
        json.dump({"stale": stale, "stale_notes": notes}, fh)


def measure(outfile, workers):
    """-> the merged result; also written to outfile."""
    t0 = time.time()
    tmp = tempfile.mkdtemp(prefix="alm_measure_")
    procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "_shard", os.path.join(tmp, "%d.json" % i), str(i), str(workers)],
                              cwd=ROOT) for i in range(workers)]
    bad = [i for i, p in enumerate(procs) if p.wait() != 0]
    if bad:
        raise RuntimeError("measure shards failed: %s" % bad)
    res = {"stale": {k: [] for k in STEPS}, "stale_notes": {}}
    for i in range(workers):
        part = _rd(os.path.join(tmp, "%d.json" % i))
        for k in STEPS:
            res["stale"][k] += part["stale"][k]
        for k, v in part["stale_notes"].items():
            res["stale_notes"].setdefault(k, []).extend(v)
    for k in STEPS:
        res["stale"][k].sort()
    if outfile:
        with open(outfile, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1)
    print("measured in %.0f s (%d shards)" % (time.time() - t0, workers))
    for k in STEPS:
        print("%-11s %d" % (k, len(res["stale"][k])))
    for k, v in res["stale_notes"].items():
        print("note %-22s %d" % (k, len(v)))
    return res


def default_workers():
    return min(20, os.cpu_count() or 4) if os.name == "nt" else 4


def main(argv):
    if argv and argv[0] == "_shard":
        shard(argv[1], int(argv[2]), int(argv[3]))
        return 0
    workers = default_workers()
    if "--workers" in argv:
        k = argv.index("--workers")
        workers = int(argv[k + 1])
        argv = argv[:k] + argv[k + 2:]
    if not argv:
        print(__doc__)
        return 2
    measure(argv[0], workers)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
