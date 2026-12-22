"""Round 5: the round-5 research results and explicit corrections (research/round5/PLAN.md: all
earlier rulings carry over), as edits from the live state after round 4.

The base is round 4 as sent. `live_after_round4` rebuilds the round-4 model from round 4's own
inputs on the live state after round 3 (itself rebuilt and checked against out/round3), checks that
its edit files equal out/round4 file for file (sent unchanged: commit 21cffc5), and replays the sent
master edits. Round 5 uses the round-3 and round-4 machinery unchanged (famref.round3). Nothing here
is sent.

    python3 -m famref.round5 build [results.tsv ...] [--corrections PATH] [--out DIR] [--reports]
"""
from __future__ import annotations

import copy
import dataclasses
import json
import sys
from pathlib import Path

from famref.families import ROOT
from famref.round2 import Round2
from famref.round3 import LiveState, Spec

ROUND5 = ROOT / "research" / "round5"
OUT = ROOT / "out" / "round5"
CORRECTIONS = ROUND5 / "corrections.tsv"
DROPS = ROUND5 / "drop.tsv"
DECISIONS = ROUND5 / "decisions.tsv"
# The live revisions the round-5 files are diffs from (after round 4; research/round5/PLAN.md).
LIVE_REVISIONS = {"master": 235, "01": 27, "02": 29, "03": 24, "04": 8, "05": 12, "06": 4, "07": 13,
                  "08": 24, "09": 6, "10": 5}
SPEC = Spec(5, LIVE_REVISIONS, "round 4",
            "`famref.round5.live_after_round4` rebuilds the round-4 model from round 4's inputs on the live state "
            "after round 3 (itself checked against out/round3), checks that its edit files equal out/round4 as sent "
            "(commit 21cffc5), and replays the sent master edits.")


def round4_inputs(root: Path = ROOT) -> dict:
    r4 = root / "research" / "round4"
    return {"results": [r4 / "results" / f"r4_0{n}.tsv" for n in range(1, 9)] + [r4 / "applied_lines.tsv"],
            "corrections_path": r4 / "corrections.tsv", "drops_path": r4 / "drop.tsv",
            "decisions_path": r4 / "decisions.tsv"}


def live_after_round4(root: Path = ROOT, r3: LiveState | None = None, base: Round2 | None = None) -> LiveState:
    """The live state after round 4: the round-4 model, proven equal to what was sent (its edit
    files equal out/round4, file for file), with the live master the sent master edits leave."""
    from famref.replay import apply_master_edits
    from famref.round4 import build_round4, live_after_round3, round4_outputs

    if base is None:
        base = build_round4(root, live=r3 or live_after_round3(root), **round4_inputs(root))
    wave = round4_outputs(base)
    sent = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted((root / "out" / "round4").glob("*.json"))}
    mine = {k: json.loads(json.dumps(v, ensure_ascii=False)) for k, v in wave.files.items()}
    if wave.problems or mine != sent:
        raise ValueError("the round-4 model no longer gives out/round4 as sent: "
                         + ("; ".join(wave.problems) or ", ".join(sorted(set(mine) ^ set(sent)) or
                                                                 [k for k in mine if mine[k] != sent.get(k)])))
    master = next((v for k, v in sent.items() if k.startswith("master.")), [])
    live = apply_master_edits(base.fw.live, [e for u in master for e in u])
    by_store = {r.store: r for r in base.master if r.store}
    for r in live:
        if r.store and dataclasses.replace(by_store[r.store], row=r.row) != r:
            raise ValueError(f"{r.tab} row {r.row} ({r.store}): the replayed master differs from the round-4 model")
    return LiveState(base, copy.deepcopy(base.books), live)


def build_round5(root: Path = ROOT, live: LiveState | None = None, results=(), corrections_path=CORRECTIONS,
                 drops_path=DROPS, decisions_path=DECISIONS) -> Round2:
    """The round-5 model: round 3's build on the live state after round 4."""
    from famref.round3 import build_round3

    return build_round3(root, live or live_after_round4(root), results, corrections_path, drops_path, decisions_path,
                        number=5)


def round5_inputs(root: Path = ROOT) -> dict:
    r5 = root / "research" / "round5"
    return {"results": [r5 / "results" / f"r5_0{n}.tsv" for n in range(1, 3)] + [r5 / "applied_lines.tsv"],
            "corrections_path": r5 / "corrections.tsv", "drops_path": r5 / "drop.tsv",
            "decisions_path": r5 / "decisions.tsv"}


def live_after_round5(root: Path = ROOT, r4: LiveState | None = None, base: Round2 | None = None) -> LiveState:
    """The live state after round 5: the round-5 model, proven equal to what was sent (its edit
    files equal out/round5, file for file), with the live master the sent master edits leave."""
    from famref.replay import apply_master_edits

    if base is None:
        base = build_round5(root, live=r4 or live_after_round4(root), **round5_inputs(root))
    wave = round5_outputs(base)
    sent = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted((root / "out" / "round5").glob("*.json"))}
    mine = {k: json.loads(json.dumps(v, ensure_ascii=False)) for k, v in wave.files.items()}
    if wave.problems or mine != sent:
        raise ValueError("the round-5 model no longer gives out/round5 as sent: "
                         + ("; ".join(wave.problems) or ", ".join(sorted(set(mine) ^ set(sent)) or
                                                                 [k for k in mine if mine[k] != sent.get(k)])))
    master = next((v for k, v in sent.items() if k.startswith("master.")), [])
    live = apply_master_edits(base.fw.live, [e for u in master for e in u])
    by_store = {r.store: r for r in base.master if r.store}
    for r in live:
        if r.store and dataclasses.replace(by_store[r.store], row=r.row) != r:
            raise ValueError(f"{r.tab} row {r.row} ({r.store}): the replayed master differs from the round-5 model")
    return LiveState(base, copy.deepcopy(base.books), live)


def round5_outputs(model: Round2):
    """The edit files from the live state after round 4, each named by its round-5 base revision."""
    from famref.round3 import round3_outputs

    return round3_outputs(model, LIVE_REVISIONS)


def main(argv: list[str], root: Path = ROOT, out: Path = OUT) -> int:
    from famref.round3 import main as run

    return run(argv, root, out, SPEC, build_round5)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
