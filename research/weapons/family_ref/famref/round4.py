"""Round 4: the round-4 research results and explicit corrections (research/round4/PLAN.md: all
round-3 rulings carry over), as edits from the live state after round 3.

The base is round 3 as sent. `live_after_round3` rebuilds the round-3 model from round 3's own
inputs on the live state after round 2 (itself rebuilt and checked against out/round2), checks
that its edit files equal out/round3 file for file (sent unchanged: commit c632f7c), and replays
the sent master edits. Round 4 uses round 3's machinery unchanged (famref.round3): split_own and
move_designer first, then the results (own-use lines, column D check lines, the first-test rule),
then the other corrections, with merge_pairs lines last. Nothing here is sent.

    python3 -m famref.round4 build [results.tsv ...] [--corrections PATH] [--out DIR] [--reports]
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

ROUND4 = ROOT / "research" / "round4"
OUT = ROOT / "out" / "round4"
CORRECTIONS = ROUND4 / "corrections.tsv"
DROPS = ROUND4 / "drop.tsv"
DECISIONS = ROUND4 / "decisions.tsv"
# The live revisions the round-4 files are diffs from (after round 3; research/round4/PLAN.md).
LIVE_REVISIONS = {"master": 231, "01": 26, "02": 27, "03": 23, "04": 7, "05": 11, "06": 4, "07": 12,
                  "08": 23, "09": 5, "10": 5}
SPEC = Spec(4, LIVE_REVISIONS, "round 3",
            "`famref.round4.live_after_round3` rebuilds the round-3 model from round 3's inputs on the live state "
            "after round 2 (itself checked against out/round2), checks that its edit files equal out/round3 as sent "
            "(commit c632f7c), and replays the sent master edits.")


def round3_inputs(root: Path = ROOT) -> dict:
    r3 = root / "research" / "round3"
    return {"results": [r3 / "results" / f"r3_0{n}.tsv" for n in range(1, 7)] + [r3 / "applied_lines.tsv"],
            "corrections_path": r3 / "corrections.tsv", "drops_path": r3 / "drop.tsv",
            "decisions_path": r3 / "decisions.tsv"}


def live_after_round3(root: Path = ROOT, r2: LiveState | None = None, base: Round2 | None = None) -> LiveState:
    """The live state after round 3: the round-3 model, proven equal to what was sent (its edit
    files equal out/round3, file for file), with the live master the sent master edits leave."""
    from famref.replay import apply_master_edits
    from famref.round3 import build_round3, live_after_round2, round3_outputs

    if base is None:
        base = build_round3(root, live=r2 or live_after_round2(root), **round3_inputs(root))
    wave = round3_outputs(base)
    sent = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted((root / "out" / "round3").glob("*.json"))}
    mine = {k: json.loads(json.dumps(v, ensure_ascii=False)) for k, v in wave.files.items()}
    if wave.problems or mine != sent:
        raise ValueError("the round-3 model no longer gives out/round3 as sent: "
                         + ("; ".join(wave.problems) or ", ".join(sorted(set(mine) ^ set(sent)) or
                                                                 [k for k in mine if mine[k] != sent.get(k)])))
    master = next((v for k, v in sent.items() if k.startswith("master.")), [])
    live = apply_master_edits(base.fw.live, [e for u in master for e in u])
    by_store = {r.store: r for r in base.master if r.store}
    for r in live:
        if r.store and dataclasses.replace(by_store[r.store], row=r.row) != r:
            raise ValueError(f"{r.tab} row {r.row} ({r.store}): the replayed master differs from the round-3 model")
    return LiveState(base, copy.deepcopy(base.books), live)


def build_round4(root: Path = ROOT, live: LiveState | None = None, results=(), corrections_path=CORRECTIONS,
                 drops_path=DROPS, decisions_path=DECISIONS) -> Round2:
    """The round-4 model: round 3's build on the live state after round 3."""
    from famref.round3 import build_round3

    return build_round3(root, live or live_after_round3(root), results, corrections_path, drops_path, decisions_path,
                        number=4)


def round4_outputs(model: Round2):
    """The edit files from the live state after round 3, each named by its round-4 base revision."""
    from famref.round3 import round3_outputs

    return round3_outputs(model, LIVE_REVISIONS)


def main(argv: list[str], root: Path = ROOT, out: Path = OUT) -> int:
    from famref.round3 import main as run

    return run(argv, root, out, SPEC, build_round4)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
