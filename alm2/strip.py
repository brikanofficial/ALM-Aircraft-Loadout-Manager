"""strip: the rear-view picture across the top of the Loadout tab (TASK_31 items 1-3, FORMAT.md 12).

Per aircraft `python3 -m alm2 strips` (resumable) renders build/strips/<aircraft>.png - the airframe seen from
behind (left wing on the left), landing gear up, optional sub-models in their DEFAULT state (no racks, pallets
or optional pylons: the part rules evaluated with nothing loaded), cropped a little above the highest mount,
transparent background - and writes the mapping build/strips/<aircraft>.json: image size, scale, every
station's point on the image (px, origin top-left) and the column layout of the square row below the image:
one column per pylon / tank / pod station left -> right; stations at the same lateral spot with different
fore-aft position share a SPLIT column (slots top -> bottom = fwd -> aft); all bay stations -> one Bay column
with the bay outline rectangle; all buoy stations -> one Buoys column with its anchor point.  build merges the
mapping into the sheet's `strip` block.  The picture carries no stores: the plugin draws dots (mount points),
leader lines and the squares natively, so they follow the live loadout."""
import hashlib
import json
import os
import re
import time

import numpy as np

from . import config, geo, layers as layers_mod, mesh, meshsig, scan

VERSION = 4
W, H = 1280, 140                 # image px
PAD_X, PAD_TOP, PAD_BOTTOM = 8, 4, 6
CROP_ABOVE_M = 0.7               # m kept above the highest mount
SQ_W, SQ_H, SQ_GAP, ROW_GAP = 98, 48, 10, 8
SAME_LATERAL_M, SAME_HEIGHT_M, FWD_AFT_M = 0.12, 0.40, 0.30
MAX_SPLIT = 4                    # stations one split square may hold
GHOST_ALPHA = 0.35               # opacity of station-wide pylons that are hidden by default
LIGHT = np.array([-0.35, 0.75, -0.55])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def empty_strip():
    return {"image": "", "width": 0, "height": 0, "px_per_m": 0.0, "centre_x_px": 0.0, "top_m": 0.0,
            "ghost_parts": [], "points": [], "columns": [], "square": {"width": 0, "height": 0, "gap": 0, "top": 0}}


# ------------------------------------------------------------------ layout (pure)
def columns_of(stations):
    """Column groups, left -> right: [{"kind", "stations": [station dicts in slot order], "positions": [...]}]."""
    ext = sorted((s for s in stations if s["kind"] not in ("bay", "buoy")), key=lambda s: (s["pos_m"][0], -s["pos_m"][2]))
    cols = []
    for st in ext:
        for c in cols:
            m0 = c["stations"][0]
            if c["kind"] in ("station", "split") and abs(m0["pos_m"][0] - st["pos_m"][0]) < SAME_LATERAL_M \
                    and abs(m0["pos_m"][1] - st["pos_m"][1]) < SAME_HEIGHT_M:
                c["stations"].append(st)
                c["kind"] = "split"
                break
        else:
            cols.append({"kind": "station", "stations": [st]})
    for c in cols:
        ms = c["stations"]
        if len(ms) == 1:
            c["positions"] = [""]
            continue
        dz = max(m["pos_m"][2] for m in ms) - min(m["pos_m"][2] for m in ms)
        if dz >= FWD_AFT_M:
            ms.sort(key=lambda m: -m["pos_m"][2])
            c["positions"] = ["fwd"] + ["mid"] * (len(ms) - 2) + ["aft"]
        else:
            ms.sort(key=lambda m: -m["pos_m"][1])
            c["positions"] = ["upper"] + ["mid"] * (len(ms) - 2) + ["lower"]
    bay = [s for s in stations if s["kind"] == "bay"]
    # more than MAX_SPLIT stations at one lateral spot (Tornado MW-1: 56 KB 44 dispenser stations) cannot share a
    # square: they go to the Bay column, whose block lists stations one per row
    for c in [c for c in cols if len(c["stations"]) > MAX_SPLIT]:
        bay += c["stations"]
        cols.remove(c)
    buoy = [s for s in stations if s["kind"] == "buoy"]
    center = next((i for i, c in enumerate(cols) if c["stations"][0]["pos_m"][0] >= -config.CENTER_TOL_M), len(cols))
    extra = ([{"kind": "bay", "stations": sorted(bay, key=lambda s: s["order"]), "positions": [""] * len(bay)}] if bay else []) + \
            ([{"kind": "buoys", "stations": sorted(buoy, key=lambda s: s["order"]), "positions": [""] * len(buoy)}] if buoy else [])
    cols[center:center] = extra
    return cols


def frame(stations, ext):
    """Scale and placement.  ext = airframe extents in meters {xmax_abs, ymin, ymax} (gear up), or None."""
    mounts = [s for s in stations if s["kind"] != "buoy"] or stations
    ys = [s["pos_m"][1] for s in mounts]
    xs = [abs(s["pos_m"][0]) for s in stations]
    span = max([ext["xmax_abs"] if ext else 0.0] + xs + [1.0])
    top = max(ys) + CROP_ABOVE_M
    if ext:
        top = min(top, ext["ymax"] + 0.05)
    bottom = min([ext["ymin"] if ext else min(ys) - 1.0] + ys) - 0.05
    s = min((W / 2 - PAD_X) / span, (H - PAD_TOP - PAD_BOTTOM) / max(0.5, top - bottom))
    top_px = H - PAD_BOTTOM - (top - bottom) * s            # bottom-aligned: the airframe sits near the squares
    return {"px_per_m": s, "top_m": top, "bottom_m": bottom, "top_px": top_px}


def to_px(fr, x, y):
    return W / 2 + x * fr["px_per_m"], fr["top_px"] + (fr["top_m"] - y) * fr["px_per_m"]


def layout(sheet, ext):
    """-> the strip mapping (without image name)."""
    stations = sheet["stations"]
    fr = frame(stations, ext)
    pts = {}
    for st in stations:
        x, y = to_px(fr, st["pos_m"][0], st["pos_m"][1])
        pts[st["id"]] = (round(x, 1), round(y, 1))
    groups = columns_of(stations)
    n = len(groups)
    gap = SQ_GAP if n <= 11 else 6
    sq = min(SQ_W, (W - 2 * 16 - (n - 1) * gap) / max(1, n))
    total = n * sq + (n - 1) * gap
    left = (W - total) / 2
    cols = []
    for i, g in enumerate(groups):
        cx = left + i * (sq + gap) + sq / 2
        outline = {"x": 0.0, "y": 0.0, "w": 0.0, "h": 0.0}
        if g["kind"] == "bay":
            bx = [m["pos_m"][0] for m in g["stations"]]
            by = [m["pos_m"][1] for m in g["stations"]]
            x0, y0 = to_px(fr, min(bx) - 0.25, max(by) + 0.2)
            x1, y1 = to_px(fr, max(bx) + 0.25, min(by) - 0.2)
            outline = {"x": round(x0, 1), "y": round(y0, 1), "w": round(x1 - x0, 1), "h": round(y1 - y0, 1)}
            ax, ay = (x0 + x1) / 2, y1
        elif g["kind"] == "buoys":
            ax, ay = to_px(fr, float(np.mean([m["pos_m"][0] for m in g["stations"]])),
                           float(np.mean([m["pos_m"][1] for m in g["stations"]])))
        else:
            ax, ay = pts[g["stations"][0]["id"]]
        cols.append({"kind": g["kind"], "x": round(cx, 1), "width": round(sq, 1),
                     "slots": [{"station": m["id"], "position": p} for m, p in zip(g["stations"], g["positions"])],
                     "anchor_x": round(float(ax), 1), "anchor_y": round(float(ay), 1), "outline": outline})
    return {"width": W, "height": H, "px_per_m": round(fr["px_per_m"], 3), "centre_x_px": W / 2,
            "top_m": round(fr["top_m"], 3), "ghost_parts": [],
            "points": [{"station": st["id"], "x": pts[st["id"]][0], "y": pts[st["id"]][1]} for st in stations],
            "columns": cols, "square": {"width": round(sq, 1), "height": SQ_H, "gap": gap, "top": H + ROW_GAP}}


# ------------------------------------------------------------------ rendering
PYLON = re.compile(r"pyl", re.I)                       # only pylons are drawn faint ...
RACKISH = re.compile(r"MER|TER|rack|pallet|rail|launcher|adapt|BRU|LAU", re.I)   # ... never racks, rails, pallets


def ghost_names(sheet):
    """Optional parts hidden by default that come with ANY store of a station (pylons: a `shown_when` condition
    with group "*"): drawn faint so that a mount point under the wing is not left in mid-air.  Racks, rails,
    pallets (conditions on certain stores / groups / rack families) are not drawn."""
    from .parts import part_visible
    return sorted(r["name"] for r in sheet["parts"] if not part_visible(r, {}) and r["mode"] == "shown_when"
                  and PYLON.search(r["name"]) and not RACKISH.search(r["name"])
                  and any(not c["option"] and (c["group"] == "*" or c.get("member")) and not c.get("rack") for c in r["shown_when"]))


def airframe(models, ac, sheet):
    """Triangles of the airframe as the strip shows it: gear up, optional parts in their default state (plus
    faint station-wide pylons, part["ghost"])."""
    from .parts import part_visible
    hidden = {r["name"] for r in sheet["parts"] if not part_visible(r, {})}
    ghosts = set(ghost_names(sheet))
    parts = geo.assemble(models, ac, keep_optional=True)
    out = []
    for p in parts:
        if p["cls"] == "gear" or (p["optional"] and p["name"] in hidden and p["name"] not in ghosts):
            continue
        p["ghost"] = bool(p["optional"] and p["name"] in ghosts)
        out.append(p)
    return out


def extents(parts):
    if not parts:
        return None
    v = np.concatenate([p["tris"].reshape(-1, 3) for p in parts])
    return {"xmax_abs": float(np.abs(v[:, 0]).max()), "ymin": float(v[:, 1].min()), "ymax": float(v[:, 1].max())}


def _shade(t, base):
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
    lam = np.abs(n @ LIGHT)
    return np.clip(np.asarray(base)[None] * (0.38 + 0.62 * lam)[:, None], 0, 1)


def render_png(parts, fr, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    fig.patch.set_alpha(0.0)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    ax.patch.set_alpha(0.0)
    P, C, D = [], [], []
    for p in parts:
        t = p["tris"].astype(np.float64)
        keep = t[:, :, 1].max(axis=1) >= fr["bottom_m"] - 0.5
        t = t[keep]
        if not len(t):
            continue
        x = W / 2 + t[:, :, 0] * fr["px_per_m"]
        y = fr["top_px"] + (fr["top_m"] - t[:, :, 1]) * fr["px_per_m"]
        P.append(np.stack([x, y], axis=-1))
        c = _shade(t, (0.60, 0.62, 0.65) if p["cls"] == "body" else (0.52, 0.54, 0.57))
        C.append(np.concatenate([c, np.full((len(c), 1), GHOST_ALPHA if p.get("ghost") else 1.0)], axis=1))
        D.append(-t[:, :, 2].mean(axis=1))                   # painter: far (forward) first, the viewer is behind
    if P:
        P, C, D = np.concatenate(P), np.concatenate(C), np.concatenate(D)
        o = np.argsort(D)
        ax.add_collection(PolyCollection(P[o], facecolors=C[o], edgecolors=C[o], linewidths=0.25, antialiased=True))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp.png"
    fig.savefig(tmp, transparent=True, dpi=100)
    plt.close(fig)
    os.replace(tmp, path)


def signature(ac, sheet):
    from .parts import part_visible
    hidden = sorted(r["name"] for r in sheet["parts"] if not part_visible(r, {}))
    st = [(s["id"], s["pos_m"], s["kind"], s["order"]) for s in sheet["stations"]]
    blob = json.dumps([VERSION, W, H, ac["model"], ac["submodels"], ac["optional_parts"], hidden, st]
                      + meshsig.element(ac), sort_keys=True, default=str)                  # TASK_358: the airframe's geometry
    return hashlib.sha1(blob.encode()).hexdigest()


def load(name):
    p = os.path.join(config.BUILD, "strips", name + ".json")
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    return None


def apply(sheet, ac, res):
    if res.get("signature") != signature(ac, sheet):
        sheet["notes"].append({"kind": "strip_stale", "station": "", "loadout": "",
                               "detail": "build/strips/%s.* was rendered for other data; run `python3 -m alm2 strips`" % sheet["aircraft"]})
        return
    sheet["strip"] = {k: res[k] for k in empty_strip()}


def run(only=None, budget=140, fresh=False, verbose=True):
    t0 = time.time()
    aircraft, stores = scan.load()
    out = os.path.join(config.BUILD, "strips")
    os.makedirs(out, exist_ok=True)
    models = mesh.Models(layers_mod.open_layers())
    done = left = failed = 0
    for ac in aircraft:
        if only and ac["name"] not in only:
            continue
        sp = scan.step_sheet_path(ac["name"])          # TASK_358: an unarmed sheet as build merged into
        if not os.path.isfile(sp):
            continue
        with open(sp, encoding="utf-8") as fh:
            sheet = json.load(fh)
        sig = signature(ac, sheet)
        fp = os.path.join(out, ac["name"] + ".json")
        if not fresh and os.path.isfile(fp):
            with open(fp, encoding="utf-8") as fh:
                if json.load(fh).get("signature") == sig:
                    continue
        if time.time() - t0 > budget:
            left += 1
            continue
        try:
            parts = airframe(models, ac, sheet)
            ext = extents(parts)
            res = layout(sheet, ext)
            res["image"] = ""
            res["ghost_parts"] = sorted(p["name"] for p in parts if p.get("ghost"))
            if parts:
                render_png(parts, frame(sheet["stations"], ext), os.path.join(out, ac["name"] + ".png"))
                res["image"] = "strips/%s.png" % ac["name"]
            res.update(aircraft=ac["name"], version=VERSION, signature=sig, error="" if parts else "no model")
        except MemoryError:
            raise
        except Exception as e:
            res = dict(empty_strip(), aircraft=ac["name"], version=VERSION, signature=sig, error=repr(e))
            failed += 1
        scan.dump(fp, res)
        done += 1
    if verbose:
        print("strips: %d rendered (%d failed), %d left" % (done, failed, left))
        if left == 0:
            print("strips complete - run `python3 -m alm2 build` to merge the mapping into the sheets")
    return 0 if left == 0 else 3
