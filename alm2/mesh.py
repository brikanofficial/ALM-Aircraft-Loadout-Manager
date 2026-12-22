"""Triangle meshes of game models, loaded the way the game does and cached.

* A model is the prefab at ResourcesFolder + ResourcesRoot.  A mod ships it as a
  Wavefront .obj below one of its folders (ResourceLoader.LoadGameObjectFromFile);
  the base game keeps it in resources.assets (read with UnityPy).
* .obj vertices are used as written; x is mirrored only when the path carries the
  flag ",CORRECT_OBJ_ORIENTATION".  Meshes exported from resources.assets have x
  mirrored relative to what Unity shows, so x is flipped back on import.
* A prefab is kept as {lower child name: Mesh}; the loaders look parts up by name
  and reset their local position and rotation to the ini values.  The node's own
  localScale survives unless the ini has a scale key (usn_dc_mk54 is modeled in
  meters with a node scale of 1/67.2), so it is kept with the mesh (Mesh.ls).
Units: game model units (1 = 67.2 m); axes x right, y up, z forward.

Cache (build/cache/mesh, TASK_358): one .npz per prefab with a `meta` record {hv, src, h, path, prev}.
* `src` stamps the source: a mod .obj by size + mtime (also part of the file name, so an edited .obj gets a new entry);
  a base-game prefab by size + mtime of resources.assets, resources.assets.resS (the vertex data) and globalgamemanagers
  (the Resources container).  A base entry whose stamp differs from the game files now (a game update) - or that has no
  stamp (the cache before TASK_358) - is extracted again and rewritten in place on its next use; `python3 -m alm2 meshes`
  does that for every cached base prefab at once.
* `h` = geometry hash per child (child_hashes: float32 vertices, triangles, node scale as stored); `prev` keeps the last
  change ({src, at, changed: {child: added / removed / changed}}).  Models.hashes() serves them without loading the arrays;
  alm2/meshsig.py puts them into the signatures of the cached step results, so the steps re-measure exactly the aircraft
  whose models changed.
"""
import hashlib
import json
import math
import os
import re

import numpy as np

from . import config


class Mesh:
    __slots__ = ("v", "f", "ls")

    def __init__(self, v, f, ls=(1.0, 1.0, 1.0)):
        self.v = np.asarray(v, dtype=np.float64).reshape(-1, 3)
        self.f = np.asarray(f, dtype=np.int32).reshape(-1, 3)
        self.ls = tuple(float(x) for x in ls)      # the prefab node's own localScale (kept by the game
        #                                            unless the ini gives a Scale / ResourcesMeshScale key)

    def transformed(self, R, t):
        return Mesh(self.v @ np.asarray(R).T + np.asarray(t), self.f)

    def bounds(self):
        return self.v.min(axis=0), self.v.max(axis=0)

    def triangles(self):
        return self.v[self.f]


def euler(e):
    """Unity Quaternion.Euler(x, y, z) as a matrix: rotate about z, then x, then y."""
    x, y, z = (math.radians(a) for a in e)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return ry @ rx @ rz


def parse_obj(lines, mirror_x=False):
    """-> {lower object/group name: Mesh}.  Faces are fan-triangulated."""
    verts, faces, cur = [], {}, "_"
    for line in lines:
        if line.startswith("v "):
            a = line.split()
            try:
                x, y, z = float(a[1]), float(a[2]), float(a[3])
            except (IndexError, ValueError):
                x = y = z = 0.0
            verts.append((-x if mirror_x else x, y, z))
        elif line.startswith(("o ", "g ")):
            p = line.split(None, 1)
            cur = p[1].strip().lower() if len(p) > 1 else "_"
        elif line.startswith("f "):
            ix = []
            for tok in line.split()[1:]:
                try:
                    i = int(tok.split("/")[0])
                except ValueError:
                    continue
                ix.append(i - 1 if i > 0 else len(verts) + i)
            fl = faces.setdefault(cur, [])
            for j in range(1, len(ix) - 1):
                fl.append((ix[0], ix[j], ix[j + 1]))
    V = np.asarray(verts, dtype=np.float64).reshape(-1, 3)
    out = {}
    for name, fl in faces.items():
        if not fl:
            continue
        fa = np.asarray(fl, dtype=np.int64)
        fa = fa[(fa >= 0).all(axis=1) & (fa < len(V)).all(axis=1)]
        if not len(fa):
            continue
        used = np.unique(fa)
        remap = np.full(len(V), -1, np.int64)
        remap[used] = np.arange(len(used))
        out[name] = Mesh(V[used], remap[fa])
    return out


HASH_VERSION = 1          # child hash: sha1(float32 vertices, int32 triangles, float64 node scale)[:16]
STAMP_FILES = ("resources.assets", "resources.assets.resS", "globalgamemanagers")


def _cache_name(kind, key):
    return os.path.join(config.CACHE, "mesh", kind + "_" + re.sub(r"[^a-z0-9_.-]+", "_", key.lower())[-150:] + ".npz")


def child_hashes(prefab):
    """{child: geometry hash} - exactly what the cache stores (vertices as float32), so a hash taken before saving equals the
    hash of the loaded entry."""
    out = {}
    for n in sorted(prefab or {}):
        m = prefab[n]
        h = hashlib.sha1()
        h.update(np.ascontiguousarray(m.v, dtype=np.float32).tobytes())
        h.update(np.ascontiguousarray(m.f, dtype=np.int32).tobytes())
        h.update(np.asarray(m.ls, dtype=np.float64).tobytes())
        out[n] = h.hexdigest()[:16]
    return out


def whole_hash(hashes):
    """One hash for a whole prefab ("" for none)."""
    return hashlib.sha1(json.dumps(sorted(hashes.items())).encode()).hexdigest()[:16] if hashes else ""


def changed_children(old, new):
    return {n: ("added" if n not in old else "removed" if n not in new else "changed")
            for n in sorted(set(old) | set(new)) if old.get(n) != new.get(n)}


def _save(path, prefab, meta=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    names = sorted(prefab)
    arrs = {"names": np.array(names, dtype=object)}
    for i, n in enumerate(names):
        arrs["v%d" % i] = prefab[n].v.astype(np.float32)
        arrs["f%d" % i] = prefab[n].f
        arrs["s%d" % i] = np.asarray(prefab[n].ls, np.float64)
    if meta is not None:
        arrs["meta"] = np.array(json.dumps(meta, sort_keys=True))
    tmp = config.scratch_file(path, ".tmp.npz")         # parallel workers may refresh the same entry (config.replace_shared)
    np.savez_compressed(tmp, **arrs)
    config.replace_shared(tmp, path)


def _load(path):
    z = np.load(path, allow_pickle=True)
    return {n: Mesh(z["v%d" % i], z["f%d" % i], z["s%d" % i]) for i, n in enumerate(z["names"])}


def _meta(path):
    """The entry's meta record ({} for an entry written before TASK_358, or an unreadable one)."""
    try:
        with np.load(path, allow_pickle=False) as z:
            if "meta" in z.files:
                return json.loads(str(z["meta"]))
    except Exception:
        pass
    return {}


class BaseAssets:
    """Prefabs of the base game's Resources folder."""

    def __init__(self):
        self._env = None
        self._container = None
        self._index = None
        self._stamp = None

    def stamp(self):
        """Size + mtime of the files the prefabs come from (STAMP_FILES), taken once per instance; None when the game has no
        resources.assets (test trees)."""
        if self._stamp is None:
            parts = []
            for f in STAMP_FILES:
                p = os.path.join(config.DATA, f)
                if os.path.isfile(p):
                    st = os.stat(p)
                    parts.append("%s %d %d" % (f, st.st_size, int(st.st_mtime)))
                elif f == STAMP_FILES[0]:
                    parts = []
                    break
            self._stamp = "; ".join(parts)
        return self._stamp or None

    def index(self):
        """Lower resource paths that exist; cached in build/cache/resources_index.txt (keyed on stamp())."""
        if self._index is None:
            p = os.path.join(config.CACHE, "resources_index.txt")
            stamp = self.stamp()
            if stamp is None:
                self._index = set()
                return self._index
            if os.path.isfile(p):
                with open(p, encoding="utf-8") as fh:
                    lines = fh.read().splitlines()
                if lines and lines[0] == stamp:
                    self._index = set(lines[1:])
            if self._index is None:
                self._open()
                self._index = set(self._container)
                os.makedirs(config.CACHE, exist_ok=True)
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write(stamp + "\n" + "\n".join(sorted(self._index)) + "\n")
        return self._index

    def _open(self):
        if self._env is not None:
            return
        import UnityPy
        self._env = UnityPy.load(os.path.join(config.DATA, "globalgamemanagers"),
                                 os.path.join(config.DATA, "resources.assets"))
        rm = next(o for o in self._env.objects if o.type.name == "ResourceManager").read()
        self._container = {}
        for k, v in rm.m_Container:
            self._container.setdefault(k.lower(), []).append(v)

    def entry(self, path, force=False):
        """Cache file of the prefab `path`, valid for the game files as they are now; None when the resource does not exist.
        An entry stamped for other game files (or not stamped: the cache before TASK_358) is extracted again and rewritten;
        when its geometry differs, `prev` records the children that changed.  -> (file, "fresh" | "restamped" | "changed" |
        "new" | "rehashed")"""
        low = path.lower()
        if low not in self.index():
            return None, ""
        cf = _cache_name("base2", low)
        stamp = self.stamp()
        old_h, prev, old_src = None, None, ""
        if os.path.isfile(cf):
            meta = _meta(cf)
            if meta.get("src") == stamp and not force:
                if meta.get("hv") == HASH_VERSION:
                    return cf, "fresh"
                pf = _load(cf)                                   # older hash version: same data, new hashes
                _save(cf, pf, dict(meta, hv=HASH_VERSION, h=child_hashes(pf), path=low))
                return cf, "rehashed"
            old_src, prev = meta.get("src") or "unstamped", meta.get("prev")
            old_h = meta.get("h") if meta.get("hv") == HASH_VERSION else None
            if old_h is None:
                try:
                    old_h = child_hashes(_load(cf))
                except Exception:
                    old_h = {}
        out = self._extract(low)
        h = child_hashes(out)
        meta = {"hv": HASH_VERSION, "src": stamp, "h": h, "path": low}
        state = "new"
        if old_h is not None:
            ch = changed_children(old_h, h)
            if ch:
                meta["prev"], state = {"src": old_src, "at": stamp, "changed": ch}, "changed"
            else:
                state = "restamped"
                if prev:
                    meta["prev"] = prev
        _save(cf, out, meta)
        return cf, state

    def prefab(self, path):
        cf, _ = self.entry(path)
        return _load(cf) if cf else None

    def _extract(self, low):
        """{child: Mesh} of the resource's prefab read from the game files (UnityPy)."""
        self._open()
        out = {}
        for ptr in self._container.get(low, []):
            obj = ptr.read()
            if obj.object_reader.type.name != "GameObject":
                continue
            self._walk(obj, out)
            break
        return out

    def cached(self):
        """{lower resource path: cache file} of every base prefab in the cache (resource paths of entries written before
        TASK_358 are found through the index)."""
        d = os.path.join(config.CACHE, "mesh")
        have = set(os.listdir(d)) if os.path.isdir(d) else set()
        return {low: os.path.join(d, os.path.basename(_cache_name("base2", low))) for low in sorted(self.index())
                if os.path.basename(_cache_name("base2", low)) in have}

    def refresh(self, budget=None, verbose=True):
        """`python3 -m alm2 meshes`: bring every cached base prefab up to the game files now (resumable: a refreshed entry is
        fresh on the next run).  -> {state: [paths]} with "left" for those the budget did not reach."""
        import time
        t0, res = time.time(), {}
        for low, cf in self.cached().items():
            if budget is not None and time.time() - t0 > budget:
                res.setdefault("left", []).append(low)
                continue
            _, state = self.entry(low)
            res.setdefault(state, []).append(low)
            if verbose and state == "changed":
                ch = _meta(cf).get("prev", {}).get("changed", {})
                kinds = {}
                for v in ch.values():
                    kinds[v] = kinds.get(v, 0) + 1
                print("  changed: %s (%s of %d children)" % (low, ", ".join("%d %s" % (n, k) for k, n in sorted(kinds.items())),
                                                             len(_meta(cf).get("h", {}))))
        return res

    def mesh_readable(self, path, mesh_name):
        """True / False: the base game's mesh keeps its CPU copy (Unity m_IsReadable; a run-time split needs it); None when the
        resource is not in resources.assets.  Cached in build/cache/mesh_readable.json (keyed on the resources.assets stamp)."""
        low, want = path.lower(), (mesh_name or "").lower()
        if low not in self.index():
            return None
        stamp = self.stamp()
        cp = os.path.join(config.CACHE, "mesh_readable.json")
        cache = {}
        if os.path.isfile(cp):
            import json
            try:                                   # another worker may be replacing it (a game update restamps it for all of them)
                with open(cp, encoding="utf-8") as fh:
                    cache = json.load(fh)
            except (ValueError, OSError):
                cache = {}
            if cache.get("stamp") != stamp:
                cache = {}
        key = low + "|" + want
        if key in cache.get("meshes", {}):
            return cache["meshes"][key]
        self._open()
        found = None

        def walk(go):
            nonlocal found
            tr = None
            for c in go.m_Components:
                comp = c.read() if hasattr(c, "read") else c.component.read()
                t = comp.object_reader.type.name
                if t == "Transform":
                    tr = comp
                elif t == "MeshFilter" and comp.m_Mesh and go.m_Name.lower() == want and found is None:
                    found = bool(getattr(comp.m_Mesh.read(), "m_IsReadable", False))
            if tr is not None and found is None:
                for ch in tr.m_Children:
                    walk(ch.read().m_GameObject.read())

        for ptr in self._container.get(low, []):
            obj = ptr.read()
            if obj.object_reader.type.name == "GameObject":
                walk(obj)
                break
        import json
        cache.setdefault("meshes", {})[key] = found
        cache["stamp"] = stamp
        os.makedirs(config.CACHE, exist_ok=True)
        tmp = config.scratch_file(cp)              # written whole, then swapped in: parallel workers never read half a file
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(cache, fh, indent=1, sort_keys=True)
        config.replace_shared(tmp, cp)
        return found

    def _walk(self, go, out):
        tr = None
        for c in go.m_Components:
            comp = c.read() if hasattr(c, "read") else c.component.read()
            t = comp.object_reader.type.name
            if t == "Transform":
                tr = comp
            elif t == "MeshFilter" and comp.m_Mesh:
                try:
                    m = comp.m_Mesh.read()
                    parts = parse_obj(m.export().splitlines(), mirror_x=True)
                    if parts:
                        vs, fs, off = [], [], 0
                        for p in parts.values():
                            vs.append(p.v)
                            fs.append(p.f + off)
                            off += len(p.v)
                        ls = (1.0, 1.0, 1.0)
                        if tr is not None:
                            sc = tr.m_LocalScale
                            ls = (sc.x, sc.y, sc.z)
                        out.setdefault(go.m_Name.lower(), Mesh(np.concatenate(vs), np.concatenate(fs), ls))
                except Exception:
                    pass
        if tr is not None:
            for ch in tr.m_Children:
                self._walk(ch.read().m_GameObject.read(), out)


class Models:
    """Resolves a resource path through the mod layers, then the base game."""

    def __init__(self, layers):
        self.layers = layers
        self.base = BaseAssets()
        self._mem = {}
        self._hmem = {}

    def entry(self, path):
        """Cache file holding the prefab `path` resolves to (written now when missing or stale), or None."""
        if not path:
            return None
        flags = ""
        if "," in path:
            path, flags = (x.strip() for x in path.split(",", 1))
        if not path.lower().endswith(".obj"):
            return self.base.entry(path)[0]
        full, layer = self.layers.find(path)
        ident = layer.ident() if layer is not None else ""
        if not full:                                       # TASK_370: ALM's own payload meshes (racks), as the installed mod has them
            from . import payload
            p = os.path.join(payload.DIR, path.replace("\\", "/").lstrip("/"))
            if not os.path.isfile(p):
                return None
            full, ident = p, "alm_payload"
        st = os.stat(full)
        cf = _cache_name("obj2", "%s_%s_%d_%d_%s" % (ident, path, st.st_size, int(st.st_mtime), flags))
        if not os.path.isfile(cf):
            with open(full, errors="replace") as fh:
                res = parse_obj(fh, mirror_x="CORRECT_OBJ_ORIENTATION" in flags)
            _save(cf, res, {"hv": HASH_VERSION, "src": "%d %d" % (st.st_size, int(st.st_mtime)), "h": child_hashes(res),
                            "path": "%s:%s%s" % (ident, path, ("," + flags) if flags else "")})
        return cf

    def hashes(self, path):
        """{child: geometry hash} of the prefab `path` resolves to (cache entry refreshed first when stale), None when there
        is no model.  Read from the entry's meta without loading the arrays; an entry without hashes is hashed once and
        rewritten with them."""
        if not path:
            return None
        key = path.lower()
        if key in self._hmem:
            return self._hmem[key]
        cf = self.entry(path)
        h = None
        if cf:
            meta = _meta(cf)
            h = meta.get("h") if meta.get("hv") == HASH_VERSION else None
            if h is None:
                pf = _load(cf)
                h = child_hashes(pf)
                _save(cf, pf, dict(meta, hv=HASH_VERSION, h=h))
        if len(self._hmem) > 4000:
            self._hmem.clear()
        self._hmem[key] = h
        return h

    def prefab(self, path):
        """path = ResourcesFolder + ResourcesRoot, may end in '.obj' and carry ',FLAGS'.  -> {name: Mesh} or None."""
        if not path:
            return None
        flags = ""
        if "," in path:
            path, flags = (x.strip() for x in path.split(",", 1))
        key = (path.lower(), flags)
        if key in self._mem:
            return self._mem[key]
        cf = self.entry(path + ("," + flags if flags else ""))
        res = _load(cf) if cf else None
        if len(self._mem) > 400:
            self._mem.clear()
        self._mem[key] = res
        return res


def child(prefab, name):
    if not prefab or not name:
        return None
    return prefab.get(name.lower())
