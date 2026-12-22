"""pylons (TASK_373, FORMAT.md 3j): ALM's own pylon containers for stations whose game model has no pylon for bombs (J-11 family W1S5 /
W1S6: the stock twin carrier hangs straight from the wing). research/pylons_373.json (written by ~/alm374/s373/import_pylons.py from the
pylon meshes' MESH_INFO.txt):
  types     {type: {pylon, combo, replaces, container_place, body_top_m, single_y {store: y}, max_store_kg, lug_mm, mass_kg, ...}}
  aircraft  {sheet: {type, stations}}  - the user's rule (2026-12-07): each variant gets the pylon it actually carried.
spec(ac, sid)              the type record for one station (+ "type"), or None
signature_element(ac)      [] for every other aircraft (their count signatures stay)."""
import hashlib
import json
import os

from . import config, payload

PATH = os.path.join(config.ROOT, "research", "pylons_373.json")
_c = {}


def load():
    try:
        mt = os.path.getmtime(PATH)
    except OSError:
        return {"types": {}, "aircraft": {}}
    if _c.get("k") != mt:
        with open(PATH, encoding="utf-8") as fh:
            _c["d"] = json.load(fh)
        _c["k"] = mt
    return _c["d"]


def spec(ac_name, sid):
    a = (load().get("aircraft") or {}).get(ac_name)
    if not a or sid not in a.get("stations", []):
        return None
    t = (load().get("types") or {}).get(a["type"])
    return dict(t, type=a["type"]) if t else None


def _hash(name):
    m = (payload.meshes().get(name) or {}).get("mesh") or ""
    try:
        with open(os.path.join(payload.DIR, m), "rb") as fh:
            return hashlib.sha1(fh.read()).hexdigest()[:16]
    except OSError:
        return ""


def signature_element(ac_name):
    a = (load().get("aircraft") or {}).get(ac_name)
    if not a:
        return []
    t = (load().get("types") or {}).get(a["type"]) or {}
    c = [payload.container(n) for n in (t.get("pylon"), t.get("combo")) if n]
    return [["alm_pylons", 1, a, t, [(x or {}).get("attachments") for x in c], [(x or {}).get("mass") for x in c],
             _hash(t.get("pylon", "")), _hash(t.get("combo", ""))]]
