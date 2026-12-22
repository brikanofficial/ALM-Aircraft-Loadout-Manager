"""Writes the not-yet-sent rest of a V3 edit file as a new file, splitting any update whose API
operation count could pass 64 (observed rule: copyCells = 1 + rows copied, formatCells = 2, any other
edit = 1; tooManyOperations refusal of 01 update 33). The edits stay in the same order.

    python3 docs/v3/split_rest.py out/v3/NN.base<B>.json FIRST_UNSENT LIVE_REVISION
writes out/v3/NN.rest<LIVE_REVISION>.json and checks that its edits equal the rest of the old file.
"""
import json, re, sys
from pathlib import Path

LIMIT = 60


def rows_of(rng):
    m = re.fullmatch(r"([A-Z]+)(\d+)(?::([A-Z]+)(\d+))?", rng)
    return int(m[4] or m[2]) - int(m[2]) + 1


def ops(e):
    k = e["kind"]
    if k == "copyCells":
        return 1 + rows_of(e["range"])
    if k == "formatCells":
        return 2
    return 1


def split(update):
    out, cur, n = [], [], 0
    for e in update:
        if cur and n + ops(e) > LIMIT:
            out.append(cur)
            cur, n = [], 0
        cur.append(e)
        n += ops(e)
        if e["kind"] == "fitColumns":   # a fit stays the last edit of its update
            out.append(cur)
            cur, n = [], 0
    if cur:
        out.append(cur)
    return out


src, first, rev = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
old = json.loads(src.read_text())
rest = old[first - 1:]
new = [part for u in rest for part in (split(u) if sum(ops(e) for e in u) > LIMIT else [u])]
assert [e for u in new for e in u] == [e for u in rest for e in u], "edits changed"
assert all(sum(ops(e) for e in u) <= LIMIT for u in new)
dst = src.with_name(f"{src.name[:2]}.rest{rev}.json")
dst.write_text(json.dumps(new, ensure_ascii=False))
print(dst, "updates", len(new), "from", len(rest), "chars", sum(len(json.dumps(u, ensure_ascii=False)) for u in new))
