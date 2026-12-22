"""Compares a workbook's live page lengths with the V3 rendering.

    python3 docs/v3/check_lengths.py NN LIVE.json

LIVE.json maps each sheet name to the last row of its filledRange (from readSheets). Prints OK, or
one line per page whose length differs and per expected page that is missing.
"""
import json
import sys
from pathlib import Path

want = json.loads((Path(__file__).with_name("expected-lengths.json")).read_text())[sys.argv[1]]
got = json.loads(Path(sys.argv[2]).read_text())
bad = [f"{s}: expected {n}, found {got.get(s)}" for s, n in want.items() if got.get(s) != n]
print("\n".join(bad) if bad else "OK")
sys.exit(1 if bad else 0)
