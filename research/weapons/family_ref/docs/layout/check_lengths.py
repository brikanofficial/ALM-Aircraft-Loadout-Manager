"""Compare a workbook's live sheet lengths with the V2 rendering.

Usage: python3 docs/layout/check_lengths.py NN live.json
live.json maps each sheet name to the last row of its readSheets filledRange
(for "A1:K97" write 97). Prints "OK" or every mismatch.
"""
import json
import sys

n, path = sys.argv[1], sys.argv[2]
exp = json.load(open("docs/layout/expected-lengths.json", encoding="utf-8"))[n]
live = json.load(open(path, encoding="utf-8"))
bad = {k: {"live": live.get(k), "expected": exp.get(k)} for k in sorted(set(exp) | set(live)) if live.get(k) != exp.get(k)}
print("OK" if not bad else json.dumps(bad, ensure_ascii=False, indent=1))
