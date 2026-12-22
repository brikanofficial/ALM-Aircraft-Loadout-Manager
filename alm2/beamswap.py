"""2026-12-12 (Brikan, B-52G cards: "ALM's HSAB for x1-6", "Build the I-beam"; FORMAT.md 3n): a stock pylon part that is a stub pylon
and a rack beam in ONE mesh (base-game B-52G "Pylons" = usaf_b-52g_hsab). Where an ALM rack replaces the beam, that wing's beam islands
are hidden and the rack hangs from the stub pylon:
  * the sheet's side split of the part carries `beam` {top} and per half `beam_pieces` / `pylon_bottom` (split.side_mesh_record); the
    plugin keys the beam islands "<side>:beam" and hides them for a pick whose parts_hide lists "<part>:beam";
  * count entries on a rack of `racks` list "<part>:beam" in parts_hide (counts.Solver._alm_fit), the Solver's geometry has the beam as
    an optional part of its own ("<part>:beam", split_parts) - left out where the pick hides it, so alm_lift raises the rack to the
    stub pylon and the checks do not see the hidden beam;
  * `rack_first` {family: rack}: the family hangs on that ALM rack at every count (one store too).
Data: alm2/data/beam_swaps.json."""
import json
import os

import numpy as np

from . import config

VERSION = 1
_CACHE = {}


def rules(path=None):
    path = path or config.BEAM_SWAPS
    try:
        stamp = os.stat(path).st_mtime_ns
    except OSError:
        return {}
    hit = _CACHE.get(path)
    if hit and hit[0] == stamp:
        return hit[1]
    with open(path, encoding="utf-8") as fh:
        out = {k.lower(): v for k, v in json.load(fh).items() if not k.startswith("_")}
    _CACHE[path] = (stamp, out)
    return out


def rule(ac_name):
    return rules().get((ac_name or "").lower())


def beam_name(part):
    return part + ":beam"


def is_beam_island(box_top, top):
    """An island whose box top (max y, mesh-local game units) is at or below the rule's top belongs to the beam."""
    return float(box_top) <= float(top) + 1e-9


def split_parts(parts, r):
    """geo.assemble parts (aircraft frame, meters) -> the same list with the rule's part cut in two: the stub pylon islands keep the
    part's name, the beam islands become the optional part "<part>:beam" right after it. Unchanged when the part is missing or a
    side would lose all of its pylon or beam islands."""
    from .split import WELD_M, islands
    out = []
    for p in parts:
        if p["name"] != r["part"] or not len(p["tris"]):
            out.append(p)
            continue
        T = np.asarray(p["tris"], float).reshape(-1, 3, 3)
        top_m = float(r["top"]) * config.UNIT_M
        beam = np.zeros(len(T), bool)
        for g in islands(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), WELD_M):
            if is_beam_island(T[g][:, :, 1].max(), top_m):
                beam[g] = True
        if beam.all() or not beam.any():
            out.append(p)
            continue
        out.append(dict(p, tris=T[~beam]))
        out.append(dict(p, name=beam_name(p["name"]), tris=T[beam], optional=True))
    return out


def signature_element(ac_name):
    r = rule(ac_name)
    return [["beam_swap", VERSION, r]] if r else []
