"""Guard against writing to a live sheet that moved since it was downloaded."""
from __future__ import annotations

from famref.model import MasterRow


def check_alignment(live_stores: dict[int, str | None], rows: list[MasterRow], tab: str) -> list[str]:
    """Compare the live Store column with the downloaded rows; return problems."""
    problems = []
    known = set()
    for r in rows:
        if r.tab != tab:
            continue
        known.add(r.row)
        live = (live_stores.get(r.row) or "").strip() or None
        if live != r.store:
            problems.append(f"{tab} row {r.row}: live store {live!r}, downloaded {r.store!r}")
    for n, live in sorted(live_stores.items()):
        if n not in known and n > 1 and (live or "").strip():
            problems.append(f"{tab} row {n}: live store {live!r}, not in downloaded rows")
    return problems
