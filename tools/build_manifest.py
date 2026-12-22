"""sha256 manifest of what `build.run` writes (2026-12-13 clean-up, Task 1).

    python3 tools/build_manifest.py write <label> [--force]   -> review/cleanup_1213/manifest_<label>.json (refuses if it exists)
    python3 tools/build_manifest.py compare <a> <b>    prints added / removed / changed paths, exit 1 if any

Files: every *.json in the folders of WRITERS (stations, stations_merge, stations_special, overlays, excluded) and the build-wide files of
build.write_buildwide (the seven in the plan plus added_options.json, which `run` also writes).  `_all` = sha256 of the sorted
"path sha" lines."""
import glob
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "review", "cleanup_1213")
BUILD = os.path.join(ROOT, "build")
WIDE = ["stations_index.json", "parts_validation.json", "mirror_completion.json", "families.json", "bay_check.json",
        "part_stores.json", "launcher_stations.json", "added_options.json"]
# every build/ folder `build.run` writes into, with its writer (alm2/build.py unless noted); the test keeps this list complete
WRITERS = {
    "stations": "build.write_sheet(sheet) in run (alm2/build.py:1629); retire_sheet moves a sheet out of it",
    "stations_merge": "build.write_sheet(pre, build/stations_merge) in run (alm2/build.py:1636)",
    "stations_special": "build.write_sheet(sp, build/stations_special) in run (alm2/build.py:1641)",
    "overlays": "overlays.install_copy(ac) in run (alm2/build.py:1631; writes alm2/overlays.py:404-407)",
    "excluded": "build.retire_sheet(name) in run (alm2/build.py:1612; os.replace at 1169): an excluded aircraft's old sheet is moved here",
}
DIRS = list(WRITERS)
# build/ locations `run` reads or fills as a cache, not as output: not in the manifest
NOT_OUTPUT = {"check": "read (build.load_check)", "cache": "layers.pkl / mesh caches (alm2/layers.py, alm2/mesh.py), not output"}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def collect(build=BUILD):
    out = {}
    for d in DIRS:
        for f in sorted(glob.glob(os.path.join(build, d, "*.json"))):
            out["build/%s/%s" % (d, os.path.basename(f))] = sha(f)
    for f in WIDE:
        p = os.path.join(build, f)
        if os.path.isfile(p):
            out["build/" + f] = sha(p)
    out["_all"] = hashlib.sha256("\n".join("%s %s" % (k, out[k]) for k in sorted(out)).encode()).hexdigest()
    return out


def diff(a, b):
    ka, kb = set(a) - {"_all"}, set(b) - {"_all"}
    return sorted(kb - ka), sorted(ka - kb), sorted(k for k in ka & kb if a[k] != b[k])


def load(label):
    with open(os.path.join(B, "manifest_%s.json" % label), encoding="utf-8") as fh:
        return json.load(fh)


def main(argv):
    if argv[0] == "write":
        path = os.path.join(B, "manifest_%s.json" % argv[1])
        if os.path.exists(path) and "--force" not in argv[2:]:
            print("manifest_%s.json exists; pick a new label or pass --force to overwrite it" % argv[1], file=sys.stderr)
            return 1
        m = collect()
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(m, fh, indent=1, sort_keys=True)
            fh.write("\n")
        print("manifest %s: %d files, _all %s" % (argv[1], len(m) - 1, m["_all"]))
        return 0
    if argv[0] == "compare":
        added, removed, changed = diff(load(argv[1]), load(argv[2]))
        for tag, lst in (("added", added), ("removed", removed), ("changed", changed)):
            for p in lst:
                print("%s: %s" % (tag, p))
        print("compare %s %s: %d added, %d removed, %d changed" % (argv[1], argv[2], len(added), len(removed), len(changed)))
        return 1 if (added or removed or changed) else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
