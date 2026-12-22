"""The game's layered file system (SeaPower.FileManager / FileLayer / IniHandler.open).

Priority, high to low: StreamingAssets/user, the enabled mods of usersettings.ini
[LoadOrder] in list order, the base game (StreamingAssets/original).  A file is
taken whole from the highest layer that has it; a mod's _info.ini [Replaces]
folders hide lower layers.  Opening an ini merges, first value wins:
  1. every enabled file with  #!extend <this path>   (higher layers first)
  2. the file itself
  3. its #!copy sources, recursively
  4. every enabled file with  #!prepend <this path>
  5. its #!alias files
"""
import os
import pickle
import re

from . import config, ini as I


class Layer:
    def __init__(self, name, path, kind, steam_id=0):
        self.name, self.path, self.kind, self.steam_id = name, path, kind, steam_id
        self.files = {}          # lower relative path -> relative path as on disk
        self.modifiers = []      # (kind, lower target, lower relative path of the modifier file)
        self.replaces = []       # lower folder prefixes
        self.title = name

    def ident(self):
        """Stable id used in sheets: 'base', 'user', 'workshop:<id>' or 'local:<folder>'."""
        if self.kind in ("base", "user"):
            return self.kind
        return "workshop:%d" % self.steam_id if self.steam_id else "local:" + self.name

    def full(self, rel_lower):
        r = self.files.get(rel_lower)
        return os.path.join(self.path, r) if r else None


def _signature(path):
    sig = []
    try:
        sig.append(("", int(os.stat(path).st_mtime)))
        for e in os.scandir(path):
            if e.is_dir():
                sig.append((e.name, int(e.stat().st_mtime)))
                try:
                    for e2 in os.scandir(e.path):
                        if e2.is_dir():
                            sig.append((e.name + "/" + e2.name, int(e2.stat().st_mtime)))
                except OSError:
                    pass
    except OSError:
        return None
    return tuple(sorted(sig))


def read_load_order(usersettings=None):
    """[(folder name, enabled, steam id)] in list order."""
    out = []
    path = usersettings or config.USERSETTINGS
    entries = []
    section = None
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        for line in fh:
            s = line.strip()
            if s.startswith("[") and s.endswith("]"):
                section = s[1:-1].strip().lower()
                continue
            if section not in (None, "loadorder"):      # 2.0.3: the game reads [LoadOrder] only; [LoadOrderProfile_*] are saved profiles
                continue
            m = re.match(r"\s*Mod(\d+)Directory\s*=\s*(.*)", s)
            if m:
                entries.append((int(m.group(1)), m.group(2)))
    for _, v in sorted(entries):
        parts = [p.strip() for p in v.split(",")]
        name = parts[0]
        enabled = len(parts) > 1 and parts[1].lower() == "true"
        sid = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
        out.append((name, enabled, sid))
    return out


def enabled_layers(excluded=config.EXCLUDED_LAYERS):
    """Layers the game reads, highest priority first, plus a list of skipped entries."""
    layers, skipped = [], []
    user = os.path.join(config.SA, "user")
    if os.path.isdir(user):
        layers.append(Layer("user", user, "user"))
    order = read_load_order()
    for name, enabled, sid in order:
        if not enabled:
            continue
        if name in excluded:
            skipped.append((name, "excluded (ALM 1)"))
            continue
        cands = []
        if sid:
            cands += [os.path.join(config.WORKSHOP, str(sid)), os.path.join(config.MNT, str(sid))]
        cands.append(os.path.join(config.SA, name))
        path = next((c for c in cands if os.path.isdir(c)), None)
        if path is None:
            skipped.append((name, "folder not found"))
            continue
        layers.append(Layer(name, path, "mod", sid))
    # 2.0.3: Workshop items not in [LoadOrder] yet (just subscribed; the game lists them last, unchecked) are read too
    listed = {str(sid) for _, _, sid in order if sid} | {name for name, _, _ in order}
    if os.path.isdir(config.WORKSHOP):
        for d in sorted(os.listdir(config.WORKSHOP)):
            if d.isdigit() and d not in listed and os.path.isdir(os.path.join(config.WORKSHOP, d)):
                layers.append(Layer(d, os.path.join(config.WORKSHOP, d), "mod", int(d)))
    # 2.0.3: ALM's own game files (ALM2/additions, e.g. aircraft_weights/*.ini #!extend fixes), just above the base game
    if os.path.isdir(config.ADDITIONS):
        layers.append(Layer("ALM additions", config.ADDITIONS, "mod"))
    layers.append(Layer("original", os.path.join(config.SA, "original"), "base"))
    return layers, skipped


def _index_layer(layer):
    files, mods = {}, []
    for dp, dn, fn in os.walk(layer.path):
        dn.sort()
        for f in sorted(fn):
            low = f.lower()
            if not low.endswith((".ini", ".obj")):
                continue
            rel = os.path.relpath(os.path.join(dp, f), layer.path).replace("\\", "/")
            files[rel.lower()] = rel
    for low, rel in sorted(files.items()):
        if not low.endswith(".ini"):
            continue
        try:
            with open(os.path.join(layer.path, rel), encoding="utf-8-sig", errors="replace") as fh:
                head = []
                for line in fh:
                    t = line.strip()
                    if t.startswith("["):
                        break
                    if t.startswith("#!"):
                        head.append(t)
        except OSError:
            continue
        if head:
            h = I.read_header(head)
            for kind in ("extend", "prepend"):
                for t in h[kind]:
                    mods.append((kind, t.lower(), low))
    info = {"title": layer.name, "replaces": []}
    ip = files.get("_info.ini")
    if ip:
        try:
            inf = I.parse_file(os.path.join(layer.path, ip))
            info["title"] = inf.get("Language_en", "Name", "") or layer.name
            info["replaces"] = [v.replace("\\", "/").strip("/").lower() for _, v in inf.items("Replaces") if v]
        except OSError:
            pass
    return {"files": files, "modifiers": mods, "info": info}


class Layers:
    def __init__(self, layers, skipped=()):
        self.layers = list(layers)
        self.skipped = list(skipped)
        self._ini = {}
        self._mods = None

    # -- file lookup ---------------------------------------------------------
    def find(self, rel, only=None):
        """-> (full path, layer) of the file the game would use, or (None, None). `only` = a layer ident ('base', 'workshop:<id>' ...):
        that layer's own file, whichever layer wins (FORMAT.md 10d: the plugin's base-game copies)."""
        low = rel.replace("\\", "/").lstrip("/").lower()
        if only:
            for layer in self.layers:
                if layer.ident() == only:
                    p = layer.full(low)
                    return (p, layer) if p else (None, None)
            return None, None
        for layer in self.layers:
            p = layer.full(low)
            if p:
                return p, layer
            if any(low == r or low.startswith(r + "/") for r in layer.replaces):
                break
        return None, None

    def list_dir(self, folder, suffix=".ini"):
        """Lower relative paths directly inside `folder`, visible through the layers."""
        prefix = folder.strip("/").lower() + "/"
        seen = {}
        for layer in self.layers:
            for low in layer.files:
                if low.startswith(prefix) and "/" not in low[len(prefix):] and low.endswith(suffix):
                    seen.setdefault(low, layer)
            if any(prefix.rstrip("/") == r or prefix.startswith(r + "/") for r in layer.replaces):
                break
        return seen

    def modifiers(self):
        if self._mods is None:
            m = {}
            for layer in self.layers:               # layer order = priority order
                for kind, target, low in layer.modifiers:
                    m.setdefault((kind, target), []).append((layer, low))
            self._mods = m
        return self._mods

    # -- merged ini ----------------------------------------------------------
    def open(self, rel, only=None):
        """Merged Ini as IniHandler.open builds it, or None when no layer has the file.
        Extra attributes: .layer (owner of the physical file), .rel, .modified_by.
        `only` = a layer ident: that layer's own file read the same way (IniHandler.get with its full path: extend / prepend
        modifiers, copies and aliases still apply as for the winning file), cached apart (FORMAT.md 10d)."""
        low = rel.replace("\\", "/").lstrip("/").lower()
        key = low + "@" + only if only else low
        if key in self._ini:
            return self._ini[key]
        path, layer = self.find(low, only)
        if path is None:
            self._ini[key] = None
            return None
        out = I.Ini()
        out.layer, out.rel, out.modified_by = layer, low, []
        mods = self.modifiers()
        # #!alias lines are collected from every file read (extend, main, copies, prepend) and from the aliased
        # files themselves, then read in order as a queue, each alias text once (IniHandler.open, 261130:
        # `while (list.Count > 0) ReadFileToIni(...)` with alreadyAliasedFiles) - so alias chains are followed.
        aliases, seen_alias = [], set()

        def take(h):
            for a in h["alias"]:
                if a.lower() not in seen_alias:
                    seen_alias.add(a.lower())
                    aliases.append(a)

        for ml, mlow in mods.get(("extend", low), []):
            mp = ml.full(mlow)
            if mp and mp != path:
                take(I.parse_into(out, I.read_lines(mp), mp))
                out.modified_by.append(("extend", ml.ident(), mlow))
        done = {path}
        queue = [path]
        while queue:
            p = queue.pop(0)
            h = I.parse_into(out, I.read_lines(p), p)
            take(h)
            for c in h["copy"]:
                cp, _ = self.find(c)
                if cp and cp not in done:
                    done.add(cp)
                    queue.append(cp)
        for ml, mlow in mods.get(("prepend", low), []):
            mp = ml.full(mlow)
            if mp and mp != path:
                take(I.parse_into(out, I.read_lines(mp), mp))
                out.modified_by.append(("prepend", ml.ident(), mlow))
        i = 0
        while i < len(aliases):
            ap, _ = self.find(aliases[i])
            i += 1
            if ap:
                take(I.parse_into(out, I.read_lines(ap), ap))
        self._ini[key] = out
        return out


def open_layers(rescan=False, verbose=False):
    """Enabled layers with their file index.  The index of each layer is cached in
    build/cache/layers.pkl and re-read when the layer's folder times change
    (always with rescan=True)."""
    layers, skipped = enabled_layers()
    cache_file = os.path.join(config.CACHE, "layers.pkl")
    cache = {}
    if os.path.isfile(cache_file):
        try:
            with open(cache_file, "rb") as fh:
                cache = pickle.load(fh)
        except Exception:
            cache = {}
    dirty = False
    kept = []
    for layer in layers:
        sig = _signature(layer.path)
        ent = cache.get(layer.path)
        if ent is None or rescan or ent.get("sig") != sig:
            if verbose:
                print("indexing", layer.name, flush=True)
            ent = _index_layer(layer)
            ent["sig"] = sig
            cache[layer.path] = ent
            dirty = True
            os.makedirs(config.CACHE, exist_ok=True)
            # 2.0.4: a temp file per process and a best-effort write - parallel build workers re-index at the same moment, and a
            # shared 'layers.pkl.tmp' made one worker's rename fail (FileNotFoundError); the index stays in memory either way
            tmp = config.scratch_file(cache_file)              # 2.0.5: in the local temp folder, never left in the synced build
            try:
                with open(tmp, "wb") as fh:
                    pickle.dump(cache, fh)
                config.replace_shared(tmp, cache_file)
            except OSError:
                if os.path.exists(tmp):
                    os.remove(tmp)
        layer.files, layer.modifiers = ent["files"], ent["modifiers"]
        layer.title, layer.replaces = ent["info"]["title"], ent["info"]["replaces"]
        if layer.kind == "mod" and layer.title in config.EXCLUDED_LAYERS:   # 2.0.3: ALM's Workshop copy (its folder is the Workshop id)
            skipped.append((layer.title, "excluded (ALM Workshop copy)"))
            continue
        kept.append(layer)
    return Layers(kept, skipped)
