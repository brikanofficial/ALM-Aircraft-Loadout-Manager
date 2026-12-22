"""TASK_358: write alm2/data/mesh_baseline.json - the geometry hashes (alm2/meshsig.py) of every model reference in the scan
(aircraft prefabs, borrowed sub-model prefabs, every store's mesh), taken from the cache content the step results were measured
with.  Base game: the base2_* entries in LEGACY_BASE_DIR (the 12-02 cache, copied before the refresh).  Mods: the cache entry of
the current .obj, or - when that file changed after the last step read it (no entry yet) - the newest cached entry of the same
layer / path / flags.

    python3 tools/mesh_baseline.py LEGACY_BASE_DIR [OUT]
"""
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alm2 import config, layers as layers_mod, mesh, meshsig, scan       # noqa: E402


def norm(name):
    return re.sub(r"_\d+_\d+_([a-z0-9_.-]*)\.npz$", r"_#_\1", name)


class Legacy:
    def __init__(self, base_dir, lay):
        self.base_dir, self.lay = base_dir, lay
        d = os.path.join(config.CACHE, "mesh")
        self.obj = {}
        for f in glob.glob(os.path.join(d, "obj2_*.npz")):
            self.obj.setdefault(norm(os.path.basename(f)), []).append(f)
        self.used = {}

    def hashes(self, path):
        p, flags = (path, "")
        if "," in path:
            p, flags = (x.strip() for x in path.split(",", 1))
        if not p.lower().endswith(".obj"):
            f = os.path.join(self.base_dir, os.path.basename(mesh._cache_name("base2", p.lower())))
        else:
            full, layer = self.lay.find(p)
            if not full:
                return None
            st = os.stat(full)
            f = mesh._cache_name("obj2", "%s_%s_%d_%d_%s" % (layer.ident(), p, st.st_size, int(st.st_mtime), flags))
            if not os.path.isfile(f):
                cands = self.obj.get(norm(os.path.basename(f)), [])
                f = max(cands, key=lambda c: int(re.search(r"_(\d+)_[a-z0-9_.-]*\.npz$", os.path.basename(c)).group(1))) if cands else ""
        if not f or not os.path.isfile(f):
            return None
        self.used[path.lower()] = os.path.basename(f)
        return mesh.child_hashes(mesh._load(f))


def main():
    base_dir = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else meshsig.BASELINE
    aircraft, stores = scan.load()
    leg = Legacy(base_dir, layers_mod.open_layers())
    memo, keys = {}, {}
    def hashes(path):
        if path.lower() not in memo:
            memo[path.lower()] = leg.hashes(path)
        return memo[path.lower()]
    refs = [r for ac in aircraft for r in meshsig.refs(ac, hashes=hashes)] + meshsig.refs({}, stores, sorted(stores))
    for path, spec in refs:
        hashes(path)
        k, h = meshsig.digest(memo[path.lower()], path, spec)
        if h:
            keys[k] = h
    doc = {"_doc": "TASK_358 (2026-12-05): geometry the cached step results were measured with; see alm2/meshsig.py. "
                   "Written by tools/mesh_baseline.py from the 12-02 base-game cache and the mod mesh cache. Do not edit.",
           "version": meshsig.VERSION, "hash_version": mesh.HASH_VERSION, "keys": dict(sorted(keys.items()))}
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=0, sort_keys=False)
        fh.write("\n")
    print("baseline: %d keys from %d models (%d references) -> %s" % (len(keys), sum(1 for v in memo.values() if v), len(refs), out))


if __name__ == "__main__":
    main()
