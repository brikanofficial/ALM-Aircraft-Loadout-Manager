# Copied verbatim (logic unchanged) on 2026-12-13 from the device VM home ~/alm393/scripts/regen.py, where the clean-up review found it. Use it for the next build's counts step (counts.run with os.remove turned into a move to _to_delete/, because the synced folder forbids deletes): python3 tools/regen_counts.py counts [BUDGET] [only,...]. Not part of the test suite.
"""2.0.3 rebuild driver: run one resumable generator step for at most BUDGET seconds without the step's own closing
`build.run` (the full build is run separately, in chunks that fit the shell).  usage: regen.py STEP [BUDGET] [only,...]"""
import sys, time
sys.path.insert(0, ".")
import os
from alm2 import build
build.run = lambda *a, **k: print("(closing build skipped)")
# deleting is not allowed in the connected folder: a step's own clean-up (counts' stage files) moves the file to _to_delete/
_remove = os.remove
def _keep_remove(path, *a, **k):
    try:
        _remove(path, *a, **k)
    except PermissionError:
        d = os.path.join(os.path.dirname(os.path.abspath(path)), "_to_delete")
        os.makedirs(d, exist_ok=True)
        os.replace(path, os.path.join(d, "%d_%s" % (int(time.time() * 1000), os.path.basename(path))))
os.remove = _keep_remove
# parallel workers: when a layer changed, each one rewrites build/cache/layers.pkl; one that loses the race reads it again
from alm2 import layers as _layers
_open = _layers.open_layers
def _open_retry(*a, **k):
    for i in range(5):
        try:
            return _open(*a, **k)
        except FileNotFoundError:
            time.sleep(1 + i)
    return _open(*a, **k)
_layers.open_layers = _open_retry
step = sys.argv[1]
budget = float(sys.argv[2]) if len(sys.argv) > 2 else 150
only = set(sys.argv[3].split(",")) if len(sys.argv) > 3 and sys.argv[3] else None
mod = __import__("alm2." + step, fromlist=["run"])
t0 = time.time()
rc = mod.run(only, budget=budget, fresh=os.environ.get("FRESH") == "1", verbose=True)
print("regen %s rc=%s %.0fs" % (step, rc, time.time() - t0))
