"""Specifications rows and option lists for the V3 variant blocks.

Reads the committed data/specs/*.json (see specs_snapshot) and lays out, per store, one row per
enabled source file: store, source name, "Used by ALM" marker and the option values.

precedence.json "rule": null means which copy of a duplicated store the game keeps is unknown.
A rule, once known, is "first_enabled_wins" (the source at the lowest enabled position, Mod1 being the top, wins)
or "last_enabled_wins" (the highest position wins); the base game is always last either way.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from .specs_snapshot import GAMEPLAY_GROUPS, excluded

BASE_ID = "base"
BASE_NAME = "Sea Power (base game)"
ALM_COPIES = ("3853685923", "Aircraft Loadout Manager")
ALM_MAIN = "3853685923"
GUIDANCE_GROUPS = ("Guidance", "Flight profile", "Seeker")   # one INI section, [Guidance]
MAX_ALIAS_DEPTH = 5
_NUMBER = re.compile(r"^-?\d+(\.\d+)?$")


@dataclass
class SpecData:
    configs: dict       # store id -> [{"source_id", "source_name", "groups", "alias"?}]
    usage: dict         # ALM copy id -> {store id: aircraft count}
    precedence: dict    # {"active_list": 1-based or None, "rule": None or "first_enabled_wins"/"last_enabled_wins"}
    load_order: list    # lists of {"position", "id", "enabled"}


@dataclass(frozen=True)
class SpecRow:
    store: str
    source: str
    marker: str
    values: tuple


def load_spec_data(root=None) -> SpecData:
    base = (Path(root) if root else Path(__file__).resolve().parent.parent) / "data" / "specs"

    def read(name):
        return json.loads((base / name).read_text(encoding="utf-8"))

    return SpecData(read("configs.json"), read("alm_usage.json"), read("precedence.json"),
                    read("load_order.json"))


def cell_value(raw):
    """A plain number stays a number; anything else is text with a leading apostrophe."""
    if raw is None or raw == "":
        return None
    if _NUMBER.match(raw):
        return float(raw) if "." in raw else int(raw)
    return "'" + raw


def block_stores(rows) -> list[str]:
    out: list[str] = []
    for r in rows:
        for s in r.stores.split(","):
            s = s.strip()
            if s and s not in out:
                out.append(s)
    return out


def _active_list(data: SpecData) -> list[dict]:
    n = data.precedence.get("active_list")
    lists = data.load_order
    if n is not None:
        if not 1 <= n <= len(lists):
            raise ValueError(f"precedence active_list {n} is not one of the {len(lists)} load-order lists")
        return lists[n - 1]
    for lst in lists:
        if any(e["id"] == ALM_MAIN and e["enabled"] for e in lst):
            return lst
    return []


def _enabled_ids(data: SpecData) -> list[str]:
    """Enabled mods of the active list from the top; a mod listed twice counts once."""
    seen: list[str] = []
    for e in sorted(_active_list(data), key=lambda e: e["position"]):
        if e["enabled"] and e["id"] not in seen:
            seen.append(e["id"])
    return seen


def _priority(data: SpecData) -> list[str]:
    ids = _enabled_ids(data)
    if data.precedence.get("rule") == "last_enabled_wins":
        ids.reverse()
    return ids + [BASE_ID]


def _alm_usage(data: SpecData) -> dict:
    enabled = set(_enabled_ids(data))
    for copy in ALM_COPIES:
        if copy in enabled and copy in data.usage:
            return data.usage[copy]
    for copy in data.usage:
        if copy in enabled:
            return data.usage[copy]
    return {}


def _drop_guidance_key(groups: dict, key: str, keep: str) -> None:
    """[Guidance] is one INI section: a key lives in one of its three comment groups only."""
    for g in GUIDANCE_GROUPS:
        if g != keep and key in groups.get(g, {}):
            del groups[g][key]
            if not groups[g]:
                del groups[g]


def _own_keys(f) -> dict:
    """{group: {key: value}} of one file; a repeated key keeps its first position, last value."""
    out: dict = {}
    for group, kvs in f["groups"]:
        d = out.setdefault(group, {})
        for k, v in kvs:
            d[k] = v
            if group in GUIDANCE_GROUPS:
                _drop_guidance_key(out, k, group)
    return out


class _Resolver:
    def __init__(self, data: SpecData):
        self.data = data
        self.order = _priority(data)
        self.rank = {s: i for i, s in enumerate(self.order)}
        self.unconfirmed = data.precedence.get("rule") is None

    def files(self, store):
        """Enabled files of the store, highest priority first."""
        fs = [f for f in self.data.configs.get(store, []) if f["source_id"] in self.rank]
        return sorted(fs, key=lambda f: self.rank[f["source_id"]])

    def resolve(self, store, f, trail=()):
        """-> (groups, state): state None, "unconfirmed" or "missing" for an alias file."""
        own = _own_keys(f)
        target = f.get("alias")
        if not target:
            return own, None
        if len(trail) >= MAX_ALIAS_DEPTH or target in trail or target == store:
            return own, "missing"
        tfiles = self.files(target)
        if not tfiles:
            return own, "missing"
        base, tstate = self.resolve(target, tfiles[0], trail + (store,))
        if tstate == "missing":
            state = "missing"
        elif len(tfiles) > 1 and self.unconfirmed:
            state = "unconfirmed"
        else:
            state = None
        merged = {g: dict(kv) for g, kv in base.items()}
        for g, kv in own.items():
            merged.setdefault(g, {}).update(kv)
            if g in GUIDANCE_GROUPS:
                for k in kv:
                    _drop_guidance_key(merged, k, g)
        return merged, state


def _lookup(groups: dict, group: str, key: str):
    if group in GUIDANCE_GROUPS:
        for g in GUIDANCE_GROUPS:
            if key in groups.get(g, {}):
                return groups[g][key]
        return None
    return groups.get(group, {}).get(key)


def _source_label(f, state) -> str:
    name = f["source_name"]
    target = f.get("alias")
    if not target:
        return name
    label = f"{name} (alias of {target})"
    if state == "unconfirmed":
        label += "; target copy unconfirmed"
    elif state == "missing":
        label += " (alias target not found)"
    return label


_LABEL_SUFFIXES = re.compile(r"(?: \(alias of [^()]*\))?(?:; target copy unconfirmed| \(alias target not found\))?"
                             r"(?: \(no gameplay values\))?$")


def bare_source(label: str) -> str:
    """A source row's label without the suffixes `_source_label` and `spec_rows` can add: the alias note,
    "; target copy unconfirmed", " (alias target not found)" and " (no gameplay values)"."""
    return _LABEL_SUFFIXES.sub("", label)


def option_list(store_ids_in_order, data: SpecData) -> list[tuple[str, str]]:
    """(group, key) in first-seen order within each group; disabled sources' files count too. A column
    is one (INI section, key): the three Guidance groups are one section, so a [Guidance] key has one
    column, in the group where it is first seen."""
    res = _Resolver(data)
    seen = {g: [] for g in GAMEPLAY_GROUPS}

    def take(groups):
        for g, kv in groups.items():
            if g not in seen:
                continue
            for k in kv:
                if excluded(k) or k in seen[g]:
                    continue
                if g in GUIDANCE_GROUPS and any(k in seen[x] for x in GUIDANCE_GROUPS):
                    continue
                seen[g].append(k)

    for store in store_ids_in_order:
        for f in data.configs.get(store, []):
            take(res.resolve(store, f)[0])
    return [(g, k) for g in GAMEPLAY_GROUPS for k in seen[g]]


def spec_rows(stores, options, data: SpecData) -> list[SpecRow]:
    res = _Resolver(data)
    usage = _alm_usage(data)
    rule = data.precedence.get("rule")
    out: list[SpecRow] = []
    for store in stores:
        n = usage.get(store, 0)
        files = res.files(store)
        if not files:
            out.append(SpecRow(store, "not found", f"✓ {n} aircraft" if n else "",
                               tuple(None for _ in options)))
            continue
        for i, f in enumerate(files):
            groups, state = res.resolve(store, f)
            if not n:
                marker = ""
            elif len(files) == 1:
                marker = f"✓ {n} aircraft"
            elif rule is None:
                marker = f"✓ {n} aircraft (copy unconfirmed)"
            else:
                marker = f"✓ {n} aircraft" if i == 0 else ""
            label = _source_label(f, state)
            if not groups and not f.get("alias"):
                label += " (no gameplay values)"
            vals = tuple(cell_value(_lookup(groups, g, k)) for g, k in options)
            out.append(SpecRow(store, label, marker, vals))
    return out
