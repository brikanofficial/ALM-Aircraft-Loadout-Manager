"""almracks: ALM's own rack containers (TASK_370, FORMAT.md 3g) - payload/racks.json maps each ALM rack container (payload/ammunition/
alm_rk_*.ini, mesh in payload/weapons/alm_racks/) to the research rack ids (research/rack_research.json `racks`) it draws.

User 2026-12-06 ("I would prefer if they used their own specific racks"; "5. yes"): where a nation's own rack has an ALM model, generated
counts on that rack hang on its container (count subsets = attachment subsets, in memory like usn_ter / usn_mer); it replaces the base-game
US TER / MER stand-in and a pylon entry's `draw_as` (the model's TER part drawing a French / Israeli carrier); stock options keep their
stock drawing.

table()            {container: {label, rack_ids, round, mass_kg, fuel_kg, attachments, ...}}
container_for(rid) the ALM container that draws research rack `rid`, or None
records()          scan-like store records of the containers (scan.load adds them; layer 'alm_payload'; model = the payload mesh)
capacity(rid, cap) the stores rack `rid` holds when drawn by its container: min(research capacity, attachments)
order(c, n, side)  attachment subsets of n in preference order (lateral balance, fore-aft balance, centerline first)
signature_element(rids)  the racks' records for the count tables' signature (only where an aircraft can use one).
stock_counts_listed(ac, name, st_id)  TASK_372 / TASK_375: racks.json `stock_counts_on_rack` lists the aircraft (every station) or
                   "<aircraft>:<sheet station id>" (that station only)."""
import itertools
import json
import os

from . import payload

LAYER = "alm_payload"
_cache = {}


def table():
    p = os.path.join(payload.DIR, "racks.json")
    try:
        mt = os.path.getmtime(p)
    except OSError:
        return {}
    if _cache.get("k") != mt:
        with open(p, encoding="utf-8") as fh:
            _cache["t"] = {k: v for k, v in json.load(fh).items() if not k.startswith("_")}
        _cache["k"] = mt
        _cache.pop("rec", None)
    return _cache["t"]


def by_rack_id():
    return {rid: name for name, v in table().items() for rid in v["rack_ids"]}


def container_for(rid):
    return by_rack_id().get(rid) if rid else None


def kind_of(name):
    """TER / MER / other: the kind of the first research rack the container draws (rackrules.rack_kind)."""
    from . import rackrules
    v = table().get(name) or {}
    recs = (rackrules.load() or {}).get("racks") or {}
    rid = (v.get("rack_ids") or [v.get("kind_of") or ""])[0]    # TASK_373: a pylon + rack container has the kind of the rack it replaces
    return rackrules.rack_kind(rid, recs.get(rid))


def records():
    table()
    if "rec" not in _cache:
        ms = payload.meshes()
        out = {}
        for name, v in table().items():
            c = payload.container(name)
            if c is None or name not in ms:
                continue
            mesh = ms[name]["mesh"]
            folder, leaf = mesh.rsplit("/", 1)
            c.update(has_models=True, layer=LAYER, fuel=float(v.get("fuel_kg") or 0.0), modified_by=[], always_display=False,
                     alm_rack=True, alm_label=v["label"], alm_kind=kind_of(name), rack_ids=list(v["rack_ids"]),
                     pylon_single=v.get("kind") == "pylon", pylon_type=v.get("pylon_type", ""),   # TASK_373 (FORMAT.md 3j)
                     model={"AssetBundleMesh": "", "ResourcesFolder": folder + "/", "ResourcesMesh": leaf[:-4], "ResourcesMeshForLaunch": "",
                            "ResourcesRoot": leaf, "launch_scale": [1.0, 1.0, 1.0], "launch_scale_given": False, "position": [0.0, 0.0, 0.0],
                            "rotation": [0.0, 0.0, 0.0], "scale": [1.0, 1.0, 1.0], "scale_given": False})
            out[name] = c
        _cache["rec"] = out
    return _cache["rec"]


def capacity(rid, cap=None):
    name = container_for(rid)
    if not name:
        return None
    n = int((table().get(name) or {}).get("attachments") or 0)
    return n if not cap else min(int(cap), n)


def order(c, n, side="C"):
    """Attachment index subsets (0-based) of n, best first: |sum x| (lateral balance), |sum z| (fore-aft), mean |x| (centerline / bottom
    stations first), then the lower stations."""
    atts = c["attachments"]
    k = len(atts)

    def score(idx):
        xs = [atts[i]["position"][0] for i in idx]
        zs = [atts[i]["position"][2] for i in idx]
        ys = [atts[i]["position"][1] for i in idx]
        return (round(abs(sum(xs)), 5), round(abs(sum(zs)), 5), round(sum(abs(x) for x in xs) / n, 5), round(sum(ys), 5), idx)

    return [list(t) for t in sorted(itertools.combinations(range(k), n), key=score)]


def signature_element(rids):
    names = sorted({container_for(r) for r in rids if container_for(r)})
    if not names:
        return []
    rec = records()
    # version 6 (TASK_371): same-rack store-vs-store and ground checks; the rack mesh file's hash (a re-shaped model, same file name)
    return [["alm_racks", 6, [(n, rec[n]["attachments"], rec[n]["mass"], rec[n]["model"]["ResourcesRoot"], rec[n]["alm_kind"],
                               _mesh_hash(n)) for n in names if n in rec]]]


def stock_counts_listed(ac_name, name, st_id=None):
    """TASK_372: payload/racks.json `stock_counts_on_rack` of ALM rack `name` lists the aircraft - the stock count of the family on that
    rack's kind hangs on the ALM rack on every station (counts.Solver alm_first). TASK_375: an entry "<aircraft>:<sheet station id>" lists
    one station only (Su-24 side fuselage points W1S2 / W1S3: their x2 on the MBD3-U6-68, while the glove points keep the model's own MBD3)."""
    lst = (table().get(name) or {}).get("stock_counts_on_rack") or ()
    return ac_name in lst or (st_id is not None and "%s:%s" % (ac_name, st_id) in lst)


def station_listed(ac_name, name, st_id):
    """TASK_375: racks.json `stock_counts_on_rack` of ALM rack `name` lists "<aircraft>:<st_id>" (a station entry, not the whole aircraft):
    the station's entries on that rack get the exact clears (counts.Solver.strict_entry)."""
    return bool(st_id) and "%s:%s" % (ac_name, st_id) in ((table().get(name) or {}).get("stock_counts_on_rack") or ())


def stock_counts_element(ac_name, rids):
    """TASK_372: the ALM racks (of these research rack ids) whose payload/racks.json `stock_counts_on_rack` lists the aircraft - the stock
    count then hangs on the ALM rack (counts.Solver alm_first), so adding or removing an aircraft there re-counts it.  [] when none (every
    other aircraft keeps its signature).  TASK_375: station entries ("<aircraft>:<station>") join as version 3 with the listed
    "<rack>|<station>" pairs (their entries' exact clears); an aircraft listed whole and without station entries keeps the version-1 element."""
    names = sorted({container_for(r) for r in rids if container_for(r)})
    on = [n for n in names if ac_name in ((table().get(n) or {}).get("stock_counts_on_rack") or ())]
    pre = ac_name + ":"
    by_st = sorted("%s|%s" % (n, e[len(pre):]) for n in names for e in ((table().get(n) or {}).get("stock_counts_on_rack") or ())
                   if isinstance(e, str) and e.startswith(pre))
    if by_st:                                               # version 3: + the station entries' exact clears (counts.Solver.strict_clears)
        return [["alm_stock_counts_on_rack", 3, on, by_st]]
    return [["alm_stock_counts_on_rack", 1, on]] if on else []


def _mesh_hash(name):
    import hashlib
    m = (payload.meshes().get(name) or {}).get("mesh") or ""
    p = os.path.join(payload.DIR, m) if m else ""
    try:
        with open(p, "rb") as fh:
            return hashlib.sha1(fh.read()).hexdigest()[:16]
    except OSError:
        return ""

