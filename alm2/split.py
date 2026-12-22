"""Optional sub-models split per station - TASK_344b section 5 (plugin 3.4.4): the F-14 Phoenix pallets ONLY (the user's decision:
no generic rollout).

The pallet sub-model is one mesh with four separate islands (no shared vertex positions) in both LODs: left / right forward and
left / right rear.  Each island belongs to the Phoenix station nearest to it:
  * the plugin shows an island only while its own station carries a store (it splits the mesh at run time and hides the original
    renderer; the game's own part state and drag stay as they are; no game file changes);
  * the parts check and the geometry check treat an island as present only with its own station loaded;
  * the islands are colliders: a store of another station within the clearance margin of an island cannot share the aircraft with
    ANY store of the island's station (every store there shows the island) - conflict rows of kind `part` (FORMAT section 4).
The sheet records the islands in `parts[].split` (FORMAT section 5).
"""
import numpy as np

from . import config
from .mesh import child

VERSION = 1
SEP = "#"
# aircraft -> (optional sub-model, game stations "k.j" that own its islands)
SPLITS = {name: ("Phoenix_Pallets", ("2.1", "2.2", "2.3", "2.4")) for name in ("usn_f-14a", "usn_f-14b", "iriaf_f-14a")}
WELD_M = 1e-4          # meters: vertex positions this close are one point (geometry check)
WELD_UNITS = 1e-6      # game units: the same for the mesh record (the plugin welds the same way)


# TASK_350 / TASK_353: wing-spanning optional parts split per SIDE.  TASK_353 made it automatic (no hand list): the parts facts
# measure per half every optional sub-model whose mesh is "clean two-sided" (side_class: every island, welded within WELD_M, off the
# centerline, islands on both sides, the sub-model neither placed nor parented nor scaled by the ini; not split per station), and
# build splits such a part when (FORMAT 5, split parts):
#   * its rule is mode shown_when / default hidden and its shown_when names stations of BOTH wings,
#   * every store that hangs on the part hangs on the half of its own side and none touches the other half (parts_check.split_sides),
#   * the mesh record splits the same way in every LOD (mesh-local) and agrees with the aircraft-frame halves,
#   * the mesh is CPU-readable at run time (a mod's OBJ, or a base-game mesh with m_IsReadable) or a readable donor with identical
#     vertices and triangles exists; TASK_356: otherwise the record says `gpu_readback` (the plugin reads the mesh back from the
#     graphics card) and the check / contacts treat the part as whole (sheet_side_parts).
# Each wing's half shows only while a station of that wing (or the centerline) shows the part by the rules.
SIDE_VERSION = 2
SIDES = ("L", "R")


def spec(name):
    return SPLITS.get(name)


def signature_part(name):
    """Extra signature element for the per-station split aircraft only (other aircraft keep their cached results); 2026-12-12
    (FORMAT.md 3n): and for an aircraft with a beam-swap rule (its side split records count the beam islands)."""
    from . import beamswap
    s = SPLITS.get(name)
    return ([] if not s else [["split", VERSION, s[0], list(s[1])]]) + beamswap.signature_element(name)


def placed(sub):
    """The sub-model is placed (ini position / rotation), parented or scaled by the ini: its mesh-local frame is not the aircraft
    frame, so a run-time split by the sign of the mesh-local x is not attempted."""
    return sub is None or any(abs(x) > 1e-9 for x in list(sub["position"]) + list(sub["rotation"])) or bool(sub["parent"]) \
        or bool(sub.get("scale_given"))


def side_class(info):
    """part_sides() entry -> "clean" (L and R islands only, not placed), "one_sided" (islands on one side only, center islands
    allowed), "placed_both" (both sides, placed / parented or with center islands), "no_geometry"."""
    if not info or not info.get("tris"):
        return "no_geometry"
    if info["L"] and info["R"]:
        return "clean" if not info["C"] and not info["placed"] else "placed_both"
    if bool(info["L"]) != bool(info["R"]):
        return "one_sided"
    return "centre"


def part_sides(parts, ac):
    """Optional parts of geo.assemble() (aircraft frame, meters) -> {part: {tris, L, R, C (islands per side by box-center x),
    placed}}; split islands ("<part>#...") are skipped."""
    subs = {s_["name"]: s_ for s_ in ac["submodels"]}
    out = {}
    for p in parts:
        if not p.get("optional") or SEP in p["name"] or p["name"] in out:
            continue
        T = np.asarray(p["tris"]).reshape(-1, 3, 3)
        n = {"L": 0, "R": 0, "C": 0}
        for g in (islands(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), WELD_M) if len(T) else []):
            n[side_of_x(box_center(T[g])[0])] += 1
        out[p["name"]] = dict(tris=int(len(T)), placed=placed(subs.get(p["name"])), **n)
    return out


def sheet_side_parts(sheet):
    """Names of the sheet's parts split per side (parts[].split.by == "side") that the check and the contacts treat per half.
    TASK_356: a part whose split needs the plugin's GPU read-back (`gpu_readback`) is left out - it is checked whole, because the
    read-back can fail in game (then the part stays whole) and the whole part covers both halves."""
    return sorted(r["name"] for r in sheet.get("parts", []) if (r.get("split") or {}).get("by") == "side"
                  and not r["split"].get("gpu_readback"))


def gpu_split_parts(sheet):
    """TASK_356: names of the sheet's side-split parts whose mesh the plugin reads back from the GPU (checked whole)."""
    return sorted(r["name"] for r in sheet.get("parts", []) if (r.get("split") or {}).get("gpu_readback"))


def side_signature(names):
    """Extra signature element of the check / contacts results of a sheet with side-split parts (none: nothing added, so the
    results of every other aircraft stay valid)."""
    return [["side_split", SIDE_VERSION, sorted(names)]] if names else []


def side_of_x(x, tol=config.CENTER_TOL_M):
    return "L" if x < -tol else ("R" if x > tol else "C")


def side_groups(v, f, weld, tol):
    """Islands of one mesh grouped per side by the x of their box centers -> ({"L": [tri idx], "R": [...]}, pieces per side,
    error).  An island whose center lies on the centerline (|x| <= tol) makes the split impossible (error)."""
    v = np.asarray(v, float).reshape(-1, 3)
    f = np.asarray(f, int).reshape(-1, 3)
    groups = islands(v, f, weld)
    out, pieces = {"L": [], "R": []}, {"L": 0, "R": 0}
    for g in groups:
        c = box_center(v[f[g].reshape(-1)])
        sd = side_of_x(c[0], tol)
        if sd == "C":
            return None, None, "an island on the centerline (x %.4f)" % c[0]
        out[sd].append(g)
        pieces[sd] += 1
    if not out["L"] or not out["R"]:
        return None, None, "islands on one side only"
    return {k: np.concatenate(x) for k, x in out.items()}, pieces, ""


def split_sides(parts, ac, names=None, keep_whole=False, sides=None):
    """geo.assemble() parts with every side-split sub-model replaced (keep_whole: accompanied) by its two halves "<part>#L" /
    "<part>#R" (meters).  names: the parts to split (a sheet's split parts); None = every clean two-sided optional part (the parts
    facts measure them all; `sides` = part_sides() when already computed).  A part split per station (SPLITS) is never split per side.
    -> (parts, info) with info = [{"part", "sides": [{side, pieces, triangles, centre_m}], "error"}] (None when nothing to split)."""
    per_station = SPLITS.get(ac["name"], ("",))[0]
    if names is None:
        sides = sides if sides is not None else part_sides(parts, ac)
        names = [n for n, v in sides.items() if side_class(v) == "clean" and n != per_station]
    names = set(names) - {per_station}
    if not names:
        return parts, None
    out, info, seen = [], [], set()
    for p in parts:
        if p["name"] not in names or p["name"] in seen or not p.get("optional"):
            out.append(p)
            continue
        seen.add(p["name"])
        tris = np.asarray(p["tris"])
        grp, pieces, err = side_groups(tris.reshape(-1, 3), np.arange(len(tris) * 3).reshape(-1, 3), WELD_M, config.CENTER_TOL_M)
        if grp is None:
            out.append(p)
            info.append({"part": p["name"], "sides": [], "error": err})
            continue
        if keep_whole:
            out.append(p)
        sides_ = []
        for sd in SIDES:
            t = tris[np.sort(grp[sd])]
            out.append(dict(p, name=p["name"] + SEP + sd, tris=t, split_of=p["name"], station=None, side=sd))
            sides_.append({"side": sd, "pieces": pieces[sd], "triangles": int(len(t)),
                           "centre_m": [round(float(x), 3) for x in box_center(t)]})
        info.append({"part": p["name"], "sides": sides_, "error": ""})
    return out, info


def side_stations(rule, stations):
    """Sheet stations whose `shown_when` conditions show a side's half: {"L": [ids], "R": [ids]} (a centerline station on both)."""
    side = {st["id"]: st.get("side", "C") for st in stations}
    out = {"L": [], "R": []}
    for c in rule.get("shown_when", []):
        sd = side.get(c["station"], "C")
        for k in (SIDES if sd == "C" else (sd,)):
            if c["station"] not in out[k]:
                out[k].append(c["station"])
    return out


def wing_sides(rule, stations):
    """Wings ("L" / "R") with an off-center station among the rule's `shown_when` conditions."""
    side = {st["id"]: st.get("side", "C") for st in stations}
    return {side.get(c["station"], "C") for c in rule.get("shown_when", [])} & set(SIDES)


def side_present(rule, stations, side, picks):
    """A side's half is there when a `shown_when` condition of a station of that side holds (FORMAT 5, split parts)."""
    from .parts import cond_holds
    own = set(side_stations(rule, stations)[side])
    return any(c["station"] in own and cond_holds(c, picks) for c in rule.get("shown_when", []))


def islands(v, f, weld):
    """Triangle groups connected through shared vertex POSITIONS (welded within `weld`): -> list of int arrays of triangle
    indices, ordered by their first triangle."""
    v = np.asarray(v, float).reshape(-1, 3)
    f = np.asarray(f, int).reshape(-1, 3)
    if not len(f):
        return []
    _, wid = np.unique(np.round(v / weld).astype(np.int64), axis=0, return_inverse=True)
    wid = np.asarray(wid).reshape(-1)
    parent = list(range(int(wid.max()) + 1))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for t in f:
        a = find(int(wid[t[0]]))
        for k in (1, 2):
            b = find(int(wid[t[k]]))
            if a != b:
                parent[b] = a
    groups = {}
    for i, t in enumerate(f):
        groups.setdefault(find(int(wid[t[0]])), []).append(i)
    return [np.asarray(g, int) for g in groups.values()]


def box_center(pts):
    pts = np.asarray(pts, float).reshape(-1, 3)
    return (pts.min(axis=0) + pts.max(axis=0)) / 2.0


def station_points(ac, unit=config.UNIT_M):
    return {"%d.%d" % (w["index"], s["index"]): np.asarray(s["position"], float) * unit
            for w in ac["weapon_systems"] if w["hardpoint"] for s in w["stations"]}


def assign(centers, pts, stations):
    """island -> the nearest of `stations`; None unless the match is one island per station."""
    if len(centers) != len(stations) or any(s not in pts for s in stations):
        return None
    out = [min(stations, key=lambda s: float(np.linalg.norm(pts[s] - c))) for c in centers]
    return out if sorted(out) == sorted(stations) else None


def split_parts(parts, ac, keep_whole=False):
    """geo.assemble() parts with the split sub-model replaced (keep_whole: accompanied) by its islands "<part>#<k.j>".
    -> (parts, info); info = {"part", "islands": [{"station", "triangles", "centre_m"}], "error"} or None."""
    sp = SPLITS.get(ac["name"])
    if not sp:
        return parts, None
    name, stations = sp
    pts = station_points(ac)
    out, info = [], None
    for p in parts:
        if p["name"] != name or info is not None:
            out.append(p)
            continue
        tris = np.asarray(p["tris"])
        groups = islands(tris.reshape(-1, 3), np.arange(len(tris) * 3).reshape(-1, 3), WELD_M)
        centers = [box_center(tris[g]) for g in groups]
        owner = assign(centers, pts, stations)
        if owner is None:
            out.append(p)
            info = {"part": name, "islands": [], "error": "%d islands, no one-to-one match with %s" % (len(groups), ", ".join(stations))}
            continue
        if keep_whole:
            out.append(p)
        for g, s in zip(groups, owner):
            out.append(dict(p, name=name + SEP + s, tris=tris[g], split_of=name, station=s))
        info = {"part": name, "islands": [{"station": s, "triangles": int(len(g)), "centre_m": [round(float(x), 3) for x in c]}
                                          for g, c, s in zip(groups, centers, owner)]}
    return out, info


def island_station(part_name):
    """"Phoenix_Pallets#2.1" -> ("Phoenix_Pallets", "2.1"); "Ter#L" -> ("Ter", "L") (a side half); a whole part -> (name, None)."""
    if SEP in part_name:
        a, b = part_name.split(SEP, 1)
        return a, b
    return part_name, None


def loaded_members(loadout):
    """Game stations "k.j" a scanned stock loadout loads."""
    out = set()
    for e in loadout.get("systems", []):
        for st in e.get("stations", []):
            if any(a for _, a in st.get("alternatives", [])):
                out.add("%d.%d" % (e.get("system", 0), st.get("station", 0)))
    return out


def mesh_record(models, ac, donors=None):
    """The sheet's `split` block for the plugin: per LOD the islands of the sub-model's own mesh in mesh-local game units (box
    center and size, triangles; the plugin welds vertex positions within 1e-6 units, finds the islands and matches them by box
    center) with their owning game station; `readable` = the base game keeps the mesh CPU-readable (else the plugin takes the
    geometry from `donor`, a readable mesh of another split aircraft with identical vertices and triangles)."""
    sp = SPLITS.get(ac["name"])
    if not sp:
        return None
    name, stations = sp
    sub = next((s for s in ac["submodels"] if s["name"] == name), None)
    if sub is None or not sub["mesh"]:
        return {"part": name, "error": "no sub-model"}
    if any(abs(x) > 1e-9 for x in list(sub["position"]) + list(sub["rotation"])) or sub["parent"] or sub.get("scale_given"):
        return {"part": name, "error": "sub-model is placed / parented; only an unplaced sub-model is split"}
    m = ac["model"]
    path = m["ResourcesFolder"] + m["ResourcesRoot"]
    prefab = models.prefab(path)
    pts = station_points(ac, unit=1.0)
    rec = {"part": name, "mesh": sub["mesh"], "resource": path, "readable": None, "donor": None, "lods": []}
    meshes = []
    for lod in range(0, 3):
        mesh = child(prefab, sub["mesh"] + ("" if lod == 0 else "_lod%d" % lod))
        if mesh is None:
            break
        groups = islands(mesh.v, mesh.f, WELD_UNITS)
        centers = [box_center(mesh.v[mesh.f[g].reshape(-1)]) for g in groups]
        owner = assign(centers, pts, stations)
        if owner is None:
            rec["error"] = "LOD%d: %d islands, no one-to-one match" % (lod, len(groups))
            return rec
        isl = []
        for g, c, s in zip(groups, centers, owner):
            vv = mesh.v[mesh.f[g].reshape(-1)]
            isl.append({"station": s, "centre": [round(float(x), 6) for x in c],
                        "size": [round(float(x), 6) for x in vv.max(axis=0) - vv.min(axis=0)], "triangles": int(len(g))})
        isl.sort(key=lambda x: stations.index(x["station"]))
        rec["lods"].append({"lod": lod, "mesh": sub["mesh"] + ("" if lod == 0 else "_lod%d" % lod), "islands": isl,
                            "triangles": int(len(mesh.f))})
        meshes.append(mesh)
    if not rec["lods"]:
        rec["error"] = "mesh not found"
        return rec
    readable = getattr(models.base, "mesh_readable", None)
    rec["readable"] = readable(path, sub["mesh"]) if readable else None
    if rec["readable"] is False:
        for dn, dac in sorted((donors or {}).items()):
            if dn == ac["name"]:
                continue
            dsub = next((s for s in dac["submodels"] if s["name"] == name), None)
            if dsub is None:
                continue
            dpath = dac["model"]["ResourcesFolder"] + dac["model"]["ResourcesRoot"]
            if readable(dpath, dsub["mesh"]) is not True:
                continue
            dpre = models.prefab(dpath)
            same = True
            for lod, mine in enumerate(meshes):
                other = child(dpre, dsub["mesh"] + ("" if lod == 0 else "_lod%d" % lod))
                if other is None or other.v.shape != mine.v.shape or other.f.shape != mine.f.shape \
                        or not np.array_equal(other.f, mine.f) or float(np.abs(other.v - mine.v).max()) > 1e-7:
                    same = False
                    break
            if same:
                rec["donor"] = {"aircraft": dn, "resource": dpath, "mesh": dsub["mesh"]}
                break
    return rec


def add_blocks(sheet, facts, margin=config.MARGIN_M):
    """Store vs island collider: an option of another station whose stores come within `margin` of an island (parts facts,
    per island) conflicts with EVERY option of the island's station (any store there shows the island).  Conflict rows of kind
    `part` (both ways through the plugin), the same pairs as `clears` of the stock count entries.  -> rows added or upgraded."""
    sp = SPLITS.get(sheet["aircraft"])
    if not sp or not facts or not (facts.get("split") or {}).get("islands"):
        return []
    name = sp[0]
    by_member = {"%d.%d" % (m["system"], m["station"]): st for st in sheet["stations"] for m in st["members"]}
    order = {st["id"]: st.get("order", i) for i, st in enumerate(sheet["stations"])}
    conflicts = sheet.setdefault("conflicts", [])
    index = {}
    for c in conflicts:
        index[(c["a"], c["a_option"], c["b"], c["b_option"])] = c
        index[(c["b"], c["b_option"], c["a"], c["a_option"])] = c
    stock = {}
    for pr in sheet.get("presets", []):
        ids = {(p["station"], p["option"]) for p in pr["picks"]}
        label = pr["name"] + ("@" + pr["nation"] if pr.get("nation") else "")
        for x in ids:
            stock.setdefault(x, {})[label] = ids
    store_of = {(st["id"], o["id"]): next((v["store"] for v in o.get("variants", []) if v.get("store")), "")
                for st in sheet["stations"] for o in st["options"][1:]}
    touched = []

    def entries(st, oid):
        for f in st.get("families", []):
            for e in f.get("counts", []):
                if e.get("option") == oid or oid in e.get("stock_options", []):
                    yield e

    def add_clear(e, station, option):
        e.setdefault("clears", [])
        if not any(c["station"] == station and c["option"] == option for c in e["clears"]):
            e["clears"].append({"station": station, "option": option, "family": "", "count": 0})

    for isl in facts["split"]["islands"]:
        T = by_member.get(isl["station"])
        if T is None:
            continue
        iname = name + SEP + isl["station"]
        for S in sheet["stations"]:
            if S is T or S.get("bay"):
                continue
            for o in S["options"][1:]:
                row = (facts.get("options") or {}).get(S["id"] + "|" + o["id"])
                d = (row or {}).get("parts", {}).get(iname)
                if d is None or d > margin:
                    continue
                for b in T["options"][1:]:
                    a_, b_ = ((S, o), (T, b)) if order[S["id"]] <= order[T["id"]] else ((T, b), (S, o))
                    in_stock = sorted(set(stock.get((S["id"], o["id"]), {})) & set(stock.get((T["id"], b["id"]), {})))
                    c = index.get((S["id"], o["id"], T["id"], b["id"]))
                    if c is None:
                        c = {"a": a_[0]["id"], "a_option": a_[1]["id"], "b": b_[0]["id"], "b_option": b_[1]["id"]}
                        conflicts.append(c)
                        index[(c["a"], c["a_option"], c["b"], c["b_option"])] = c
                        index[(c["b"], c["b_option"], c["a"], c["a_option"])] = c
                        c.update(depth_m=0.0, a_store=store_of.get((c["a"], c["a_option"]), ""),
                                 b_store=store_of.get((c["b"], c["b_option"]), ""))
                    elif c.get("kind") == "overlap" and c.get("enforce"):
                        continue        # the stores themselves already overlap
                    c.update(kind="part", part=name, island=T["id"], distance_m=round(float(d), 3), in_stock=in_stock,
                             enforce=not in_stock, override="a stock loadout carries both" if in_stock else "")
                    touched.append(c)
                    if not in_stock:
                        for e in entries(S, o["id"]):
                            add_clear(e, T["id"], b["id"])
                        for e in entries(T, b["id"]):
                            add_clear(e, S["id"], o["id"])
    conflicts.sort(key=lambda c: (order.get(c["a"], 0), order.get(c["b"], 0), c["a_option"], c["b_option"]))
    return touched


def _find_mesh(models, ac, sub, suffix=""):
    """The sub-model's mesh as geo.assemble finds it (the aircraft's prefab, else the sub-model's own MeshFolder + RootMesh) ->
    (mesh or None, resource path)."""
    m = ac["model"]
    path = m["ResourcesFolder"] + m["ResourcesRoot"]
    mesh = child(models.prefab(path), sub["mesh"] + suffix)
    if mesh is None and sub.get("mesh_folder") and sub.get("root_mesh"):
        alt_path = sub["mesh_folder"] + sub["root_mesh"]
        alt = models.prefab(alt_path)
        mesh = child(alt, sub["mesh"] + suffix)
        if mesh is None and not suffix and alt and len(alt) == 1:
            mesh = next(iter(alt.values()))
        if mesh is not None:
            path = alt_path
    return mesh, path


def side_mesh_record(models, ac, part, donors=None, world=None):
    """The sheet's `split` block of a side-split part (FORMAT 5): per LOD the two halves of the sub-model's own mesh (mesh-local game
    units: box center and size of all islands of that side, their triangles and number of islands).  The plugin welds vertex
    positions within WELD_UNITS, finds the islands, groups them by the sign of their box-center x and checks the groups against
    these records (center within a quarter of the distance between the two sides' centers, same number of islands).
    world = the part's split_sides() info (aircraft frame): LOD0 must give the same triangles per side (else the mesh-local x is not
    the aircraft's).  donors = {aircraft: scan record} searched for a readable mesh with identical vertices and triangles when the
    base game's mesh is not readable."""
    sub = next((s for s in ac["submodels"] if s["name"] == part), None)
    if sub is None or not sub["mesh"]:
        return {"part": part, "error": "no sub-model"}
    if placed(sub):
        return {"part": part, "error": "sub-model is placed / parented; only an unplaced sub-model is split"}
    rec = {"part": part, "mesh": sub["mesh"], "resource": "", "readable": None, "donor": None, "lods": []}
    meshes = []
    from . import beamswap
    bsr = beamswap.rule(ac["name"])
    beam_err = []
    for lod in range(0, 3):
        mesh, path = _find_mesh(models, ac, sub, "" if lod == 0 else "_lod%d" % lod)
        if mesh is None:
            break
        if lod == 0:
            rec["resource"] = path
            if min(mesh.ls) <= 0:
                rec["error"] = "the mesh node has a mirroring scale %s" % (list(mesh.ls),)
                return rec
        grp, pieces, err = side_groups(mesh.v, mesh.f, WELD_UNITS, config.CENTER_TOL_M / config.UNIT_M)
        if grp is None:
            rec["error"] = "LOD%d: %s" % (lod, err)
            return rec
        halves = []
        for sd in SIDES:
            vv = mesh.v[mesh.f[grp[sd]].reshape(-1)]
            halves.append({"side": sd, "centre": [round(float(x), 6) for x in box_center(vv)],
                           "size": [round(float(x), 6) for x in vv.max(axis=0) - vv.min(axis=0)],
                           "triangles": int(len(grp[sd])), "pieces": int(pieces[sd])})
            if bsr and bsr["part"] == part:
                # FORMAT.md 3n: the islands of the half at or below the rule's top are its removable beam, the rest its stub pylon
                ff = mesh.f[grp[sd]]
                n_beam, bottom = 0, None
                for g in islands(mesh.v, ff, WELD_UNITS):
                    pts = mesh.v[ff[g].reshape(-1)]
                    if beamswap.is_beam_island(pts[:, 1].max(), bsr["top"]):
                        n_beam += 1
                    else:
                        bottom = float(pts[:, 1].min()) if bottom is None else min(bottom, float(pts[:, 1].min()))
                if n_beam and bottom is not None:
                    halves[-1].update(beam_pieces=n_beam, pylon_bottom=round(bottom, 6))
                else:
                    beam_err.append("LOD%d %s: %d beam islands, %s pylon" % (lod, sd, n_beam, "a" if bottom is not None else "no"))
        if lod == 0 and world and world.get("sides"):
            wt = {x["side"]: x["triangles"] for x in world["sides"]}
            if any(wt.get(h["side"]) != h["triangles"] for h in halves):
                rec["error"] = "mesh-local halves (%s) differ from the aircraft-frame halves (%s)" % (
                    ", ".join("%s %d" % (h["side"], h["triangles"]) for h in halves), ", ".join("%s %d" % kv for kv in sorted(wt.items())))
                return rec
        rec["lods"].append({"lod": lod, "mesh": sub["mesh"] + ("" if lod == 0 else "_lod%d" % lod), "halves": halves,
                            "triangles": int(len(mesh.f))})
        meshes.append(mesh)
    if not rec["lods"]:
        rec["error"] = "mesh not found"
        return rec
    if bsr and bsr["part"] == part:
        if beam_err:                                       # the plugin keeps the beam with its pylon where the counts are missing
            rec["beam_error"] = "; ".join(beam_err)
        if any("beam_pieces" in h for l in rec["lods"] for h in l["halves"]):
            rec["beam"] = {"top": bsr["top"]}
    readable = getattr(models.base, "mesh_readable", None)
    base = not rec["resource"].split(",")[0].strip().lower().endswith(".obj")     # a mod ships a Wavefront .obj (readable)
    rec["readable"] = readable(rec["resource"], sub["mesh"]) if (readable and base) else None
    if base and rec["readable"] is None:
        rec["error"] = "base-game mesh whose CPU-readable flag was not found"
        return rec
    if rec["readable"] is False:
        for dn, dac in sorted((donors or {}).items()):
            if dn == ac["name"]:
                continue
            dsub = next((s for s in dac["submodels"] if s["name"] == part or s["mesh"] == sub["mesh"]), None)
            if dsub is None or not dsub["mesh"]:
                continue
            first, dpath = _find_mesh(models, dac, dsub)
            if first is None or first.v.shape != meshes[0].v.shape or dpath.lower() == rec["resource"].lower():
                continue
            if readable(dpath, dsub["mesh"]) is not True:
                continue        # a base-game mesh the game keeps readable (a mod's OBJ has another vertex layout at run time)
            same = True
            for lod, mine in enumerate(meshes):
                o, _ = _find_mesh(models, dac, dsub, "" if lod == 0 else "_lod%d" % lod)
                if o is None or o.v.shape != mine.v.shape or not np.array_equal(o.f, mine.f) or float(np.abs(o.v - mine.v).max()) > 1e-7:
                    same = False
                    break
            if same:
                rec["donor"] = {"aircraft": dn, "resource": dpath, "mesh": dsub["mesh"]}
                break
    return rec
