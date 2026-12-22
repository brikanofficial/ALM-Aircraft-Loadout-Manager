"""Geometry part of the signatures of the cached step results (TASK_358).

The resumable steps (check, parts, counts, contacts, bays, strips) keep a result per aircraft while its signature holds.  The
signatures hash the ini data (model paths, stations, stores) but no mesh, so a game or mod update that changed a model under
the same path left the results - and the sheets built from them - stale (the 2026-12-04 game update rebuilt the F/A-18 model).
element() adds the geometry: one hash per model the step reads (mesh.Models.hashes, from the cache entries, which refresh
themselves when the game files change):
  * the aircraft prefab, all its children (key "<path>");
  * a prefab a sub-model borrows its mesh from (MeshFolder + RootMesh; key "<path>#<mesh>") - only as geo.assemble reads it:
    the aircraft prefab lacks the mesh and the part is measured (not a skipped / invisible part, unless optional);
  * the mesh each listed store hangs, chosen as geo.store_mesh does, and the store's container round (key "<path>#<mesh>").

So that the results measured before TASK_358 stay valid, only hashes that differ from alm2/data/mesh_baseline.json enter the
signature.  The baseline is the geometry those results were measured with (the 12-02 base-game cache and the mod meshes as cached
on 2026-12-05; tools/mesh_baseline.py wrote it).  An aircraft whose models all equal the baseline keeps its signature; a model
that changes (or changes back) changes the signatures of exactly the aircraft that read it, and the steps re-measure those on
their next run.  Not covered: the donor mesh of a split record (another aircraft's prefab, base game only)."""
import json
import os

from . import config, geo, mesh

VERSION = 1
BASELINE = os.path.join(config.PKG, "data", "mesh_baseline.json")

_BASE = {}
_MODELS = {}


def baseline():
    if BASELINE not in _BASE:
        _BASE.clear()
        keys = {}
        if os.path.isfile(BASELINE):
            with open(BASELINE, encoding="utf-8") as fh:
                keys = json.load(fh).get("keys", {})
        _BASE[BASELINE] = keys
    return _BASE[BASELINE]


def models():
    """Models over the enabled layers, one per configuration (the tests switch config)."""
    k = (config.GAME, config.WORKSHOP, config.MNT, config.USERSETTINGS, config.BUILD)
    if k not in _MODELS:
        _MODELS.clear()
        from . import layers
        _MODELS[k] = mesh.Models(layers.open_layers())
    return _MODELS[k]


def refs(ac, stores=None, names=(), hashes=None):
    """[(resource path, spec)] of every model the steps read for this aircraft and these stores (and their rounds).
    `hashes` = Models.hashes: a sub-model's own prefab counts only when the aircraft prefab lacks its mesh (geo.assemble)."""
    out = []
    m = ac.get("model") if isinstance(ac.get("model"), dict) else {}      # (test sheets pass a bare model name)
    if m.get("ResourcesRoot"):
        main_path = m.get("ResourcesFolder", "") + m["ResourcesRoot"]
        out.append((main_path, None))
        main = hashes(main_path) if hashes else None
        optional = set(ac.get("optional_parts") or [])
        for s in ac.get("submodels") or [] if main else []:
            if not isinstance(s, dict) or not (s.get("mesh") and s.get("mesh_folder") and s.get("root_mesh")) or s["mesh"].lower() in main:
                continue
            if (geo.part_class(s["name"], s["mesh"]) == "skip" or not s.get("visible", True)) and s["name"] not in optional:
                continue
            out.append((s["mesh_folder"] + s["root_mesh"], ("sub", s["mesh"])))
    seen, todo = set(), sorted(set(n for n in names if n), reverse=True)
    while todo:
        n = todo.pop()
        if n in seen:
            continue
        seen.add(n)
        s = (stores or {}).get(n)
        if not s:
            continue
        if s.get("round"):
            todo.append(s["round"])
        sm = s.get("model") or {}
        if s.get("has_models") and sm.get("ResourcesRoot"):
            out.append((sm.get("ResourcesFolder", "") + sm["ResourcesRoot"],
                        ("store", sm.get("ResourcesMeshForLaunch") or "", sm.get("ResourcesMesh") or "", sm["ResourcesRoot"])))
    return out


def digest(hashes, path, spec):
    """(key, hash) of one reference; hash "" = no model / no such mesh.  `hashes` = Models.hashes(path) (None: no model)."""
    low = path.lower()
    if spec is None:
        return low, mesh.whole_hash(hashes) if hashes else ""
    if spec[0] == "sub":
        want = spec[1].lower()
        pick = want if hashes and want in hashes else (next(iter(hashes)) if hashes and len(hashes) == 1 else "")
        return low + "#" + want, (pick + ":" + hashes[pick]) if pick else ""
    launch, own, root = (x.lower() for x in spec[1:])
    pick = ""
    if hashes:                                         # geo.store_mesh: launch mesh, own mesh, the only child, the root's name
        if launch and launch in hashes:
            pick = launch
        elif own and own in hashes:
            pick = own
        elif len(hashes) == 1:
            pick = next(iter(hashes))
        else:
            r = root.split(",")[0].replace(".obj", "").strip()
            pick = r if r in hashes else ""
    return low + "#" + (launch or own), (pick + ":" + hashes[pick]) if pick else ""


def element(ac, stores=None, names=(), models_=None):
    """Signature element: [] while every model the aircraft and these stores read equals the baseline, else
    [["geometry", VERSION, [[key, hash], ...]]] with the references that differ."""
    mm = models_ or models()
    base = baseline()
    got = {}
    for path, spec in refs(ac, stores, names, mm.hashes):
        key, h = digest(mm.hashes(path), path, spec)
        got[key] = h
    diff = sorted([k, h] for k, h in got.items() if base.get(k, "") != h)
    return [["geometry", VERSION, diff]] if diff else []

