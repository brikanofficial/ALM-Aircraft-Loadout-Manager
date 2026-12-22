"""Orthographic pictures of an aircraft with chosen options: side, front and underside views.
Airframe gray, picked options in color.  Used for the worst-case renders of the report and
by `python3 -m alm2 render` to look at any combination."""
import json
import os

import numpy as np

from . import config, geo, layers as layers_mod, mesh, scan

COLORS = [(0.86, 0.24, 0.20), (0.16, 0.45, 0.82), (0.20, 0.65, 0.33), (0.85, 0.60, 0.10)]
VIEWS = (("side (from the left)", 2, 1, 0, -1), ("front", 0, 1, 2, 1), ("underside", 2, 0, 1, -1))


def _draw(ax, items, view, lo, hi):
    from matplotlib.collections import PolyCollection
    _, h, v, d, sgn = view
    polys, cols, depth = [], [], []
    for tris, col, alpha in items:
        if tris is None or not len(tris):
            continue
        tmin, tmax = tris.min(axis=1), tris.max(axis=1)
        keep = (tmax[:, h] >= lo[h]) & (tmin[:, h] <= hi[h]) & (tmax[:, v] >= lo[v]) & (tmin[:, v] <= hi[v]) \
            & (tmax[:, d] >= lo[d] - 1.5) & (tmin[:, d] <= hi[d] + 1.5)
        tris = tris[keep]
        if not len(tris):
            continue
        n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        nn = np.linalg.norm(n, axis=1) + 1e-12
        shade = 0.55 + 0.45 * np.abs(n[:, d]) / nn
        c = np.clip(np.asarray(col)[None, :] * shade[:, None], 0, 1)
        polys.append(tris[:, :, [h, v]])
        cols.append(np.concatenate([c, np.full((len(c), 1), alpha)], axis=1))
        depth.append(sgn * tris[:, :, d].mean(axis=1))
    if not polys:
        return
    polys, cols, depth = np.concatenate(polys), np.concatenate(cols), np.concatenate(depth)
    order = np.argsort(depth)
    ax.add_collection(PolyCollection(polys[order], facecolors=cols[order], edgecolors="none", linewidths=0))
    ax.set_xlim(lo[h], hi[h])
    ax.set_ylim(lo[v], hi[v])
    ax.set_aspect("equal")
    ax.set_title(view[0], fontsize=9)
    ax.tick_params(labelsize=7)
    if h == 2:
        ax.invert_xaxis()
    ax.grid(True, linewidth=0.3, alpha=0.5)


class Renderer:
    def __init__(self):
        self.aircraft, self.stores = scan.load()
        self.by_name = {a["name"]: a for a in self.aircraft}
        self.models = mesh.Models(layers_mod.open_layers())
        self.lib = geo.StoreLibrary(self.models, self.stores, config.SAMPLE_M)

    def render(self, name, picks, path, title="", pad=0.6, whole=False, rules=False):
        """picks: [(station id, option id)] or [(station id, option id, store)] (store = which entry of a
        date-based option; default its first).  rules=True: optional sub-models shown or hidden by the sheet's
        part rules for exactly these picks (a custom loadout without a base loadout) instead of the hide list
        of the first pick's stock loadout.  -> path or None when nothing could be drawn."""
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        ac = self.by_name[name]
        with open(os.path.join(config.BUILD, "stations", name + ".json"), encoding="utf-8") as fh:
            sheet = json.load(fh)
        opts = {(st["id"], o["id"]): o for st in sheet["stations"] for o in st["options"]}
        parts = geo.assemble(self.models, ac, keep_optional=rules)
        picks = [tuple(p) + ("",) if len(p) == 2 else tuple(p) for p in picks]
        first = opts[picks[0][:2]] if picks else {"loadouts": []}
        hidden = set()
        shown_opt = []
        if rules:
            from .parts import part_visible
            pk = {p[0]: opts[p[:2]] for p in picks if p[1] != "empty"}
            for r in sheet["parts"]:
                if part_visible(r, pk):
                    shown_opt.append(r["name"])
                else:
                    hidden.add(r["name"])
            title = (title or name) + "   [part rules] shown: " + (", ".join(shown_opt) or "none")
        elif first["loadouts"]:
            lo_name = first["loadouts"][0]
            for l in ac["loadouts"]:
                if l["name"] + ("@" + l["nation"] if l["nation"] else "") == lo_name:
                    hidden = set(l["hide"])
        items = []
        for p in parts:
            if p["optional"] and p["name"] in hidden:
                continue
            col = (0.62, 0.64, 0.67) if p["cls"] == "body" else (0.45, 0.47, 0.50)
            if p["optional"]:
                col = (0.72, 0.70, 0.58)
            items.append((p["tris"], col, 1.0))
        boxes = []
        legend = []
        for i, pk in enumerate(picks):
            col = COLORS[i % len(COLORS)]
            o = opts[pk[:2]]
            if pk[1] == "empty":
                st = next(s for s in sheet["stations"] if s["id"] == pk[0])
                boxes.append((np.asarray(st["pos_m"]) - 0.3, np.asarray(st["pos_m"]) + 0.3))
                legend.append((col, "%s  empty" % pk[0]))
                continue
            store = pk[2] or next(v["store"] for v in o["variants"] if v["store"])
            pseudo = {"store": store, "system": o["system"], "station": o["station"], "group": o["group"]}
            for inst in self.lib.instances(ac, pseudo):
                for piece in inst["pieces"]:
                    items.append((piece["tris"], col, 1.0))
                    boxes.append((piece["tris"].reshape(-1, 3).min(axis=0), piece["tris"].reshape(-1, 3).max(axis=0)))
            legend.append((col, "%s  %s  (%s)" % (pk[0], pk[1], store)))
        if not boxes:
            return None
        lo = np.min([b[0] for b in boxes], axis=0) - pad
        hi = np.max([b[1] for b in boxes], axis=0) + pad
        if whole and parts:
            allv = np.concatenate([p["tris"].reshape(-1, 3) for p in parts])
            lo, hi = allv.min(axis=0) - 0.3, allv.max(axis=0) + 0.3
        fig, axs = plt.subplots(1, 3, figsize=(19, 6.2), dpi=100)
        for ax, view in zip(axs, VIEWS):
            _draw(ax, items, view, lo, hi)
        for i, (col, text) in enumerate(legend):
            fig.text(0.01, 0.045 - 0.03 * i, text, color=col, fontsize=9)
        fig.suptitle(title or name, fontsize=10)
        fig.tight_layout(rect=(0, 0.07, 1, 0.95))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        fig.savefig(path)
        plt.close(fig)
        return path
