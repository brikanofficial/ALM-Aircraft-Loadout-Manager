"""Row types shared by the loaders and later builders."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MasterRow:
    tab: str
    row: int  # 1-based sheet row number
    guidance: str | None
    country: str | None
    name: str | None
    native: str | None
    nato: str | None
    nickname: str | None
    store: str | None
    source: str | None
    first_test: int | str | None
    ioc: int | str | None
    foc: int | str | None
    date_sources: str | None
    date_basis: str | None
    notes: str | None
    game_dates: int | str | None
    heading: bool = False
    operators: str | None = None  # live master only (column G); None in the rev-203 export


@dataclass(frozen=True)
class MovedRow(MasterRow):
    from_tab: str = ""
