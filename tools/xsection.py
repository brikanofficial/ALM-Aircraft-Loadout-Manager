"""High-quality rear cross-section (seen from behind) of one aircraft with a loadout, mounts joined by
leader lines to labeled squares.  Example/proof for the ALM2 Loadout tab design.
python3 tools/xsection.py  -> build/report/xsection/usn_f-14a_rear.png"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alm2 import config, geo
from alm2.render import Renderer
from alm2.parts import part_visible

AC = "usn_f-14a"
# mount: (station, option id, store, square label, side)
LOAD = [
    ("W1S1", "1.1:DateBased_Sidewinder", "usn_aim-9l", "9L", "Wing outer L6"),
    ("W1S3", "1.3:DateBased_Sparrow|Rack1", "usn_aim-7m", "7M", "Wing glove L5"),
    ("W1S9", "1.9:usn_tank_267_f-14", "usn_tank_267_f-14", "Tank", "Nacelle L4"),
    ("W1S5", "1.5:DateBased_Sparrow|Rack1", "usn_aim-7e2", "7E-2", "Sparrow L fwd"),
    ("W2S1", "empty", "", "—", "Phoenix L fwd"),
    ("W2S3", "2.3:DateBased_Phoenix", "usn_aim-54a", "54A", "Phoenix L aft"),
    ("W1S7", "1.7:DateBased_Sparrow|Rack1", "usn_aim-7m", "7M", "Sparrow C fwd"),
    ("W1S8", "empty", "", "—", "Sparrow C aft"),
    ("W2S4", "2.4:DateBased_Phoenix", "usn_aim-54c", "54C", "Phoenix R aft"),
    ("W2S2", "empty", "", "—", "Phoenix R fwd"),
    ("W1S6", "1.6:DateBased_Sparrow|Rack1", "usn_aim-7e2", "7E-2", "Sparrow R fwd"),
    ("W1S10", "1.10:usn_tank_267_f-14", "usn_tank_267_f-14", "Tank", "Nacelle R4"),
    ("W1S4", "1.4:DateBased_Sparrow|Rack1", "usn_aim-7m", "7M", "Wing glove R5"),
    ("W1S2", "1.2:DateBased_Sidewinder", "usn_aim-9l", "9L", "Wing outer R6"),
]
BLOCKED = {"W2S1": "blocked by Sparrow L fwd / C fwd", "W2S2": "blocked by Sparrow R fwd / C fwd", "W1S8": "blocked by Phoenix aft pair"}

BG, PANEL, TEXT, MUTED, RED = "#222326", "#2B2D31", "#D0D2D6", "#9EA1A6", "#C4483B"
LIGHT = np.array([-0.35, 0.75, -0.55]); LIGHT /= np.linalg.norm(LIGHT)


def shaded(tris, base, amb=0.38, dif=0.62, spec=0.0):
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
    lam = np.abs(n @ LIGHT)
    k = amb + dif * lam + spec * lam ** 12
    return np.clip(np.asarray(base)[None, :] * k[:, None], 0, 1)


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    from matplotlib.patches import FancyBboxPatch
    R = Renderer()
    ac = R.by_name[AC]
    sheet = json.load(open(os.path.join(config.BUILD, "stations", AC + ".json"), encoding="utf-8"))
    opts = {(st["id"], o["id"]): o for st in sheet["stations"] for o in st["options"]}
    pos = {st["id"]: np.asarray(st["pos_m"]) for st in sheet["stations"]}
    picks = {s: opts[(s, o)] for s, o, *_ in LOAD if o != "empty"}
    hidden = {r["name"] for r in sheet["parts"] if not part_visible(r, picks)}
    parts = geo.assemble(R.models, ac, keep_optional=True)
    polys, cols, depth = [], [], []

    def add(tris, base, **kw):
        if tris is None or not len(tris):
            return
        polys.append(tris[:, :, [0, 1]]); cols.append(shaded(tris, base, **kw)); depth.append(-tris[:, :, 2].mean(axis=1))

    for p in parts:
        if (p["optional"] and p["name"] in hidden) or p["cls"] == "gear":
            continue   # gear left out: in flight, and it hides the nacelle tanks
        base = (0.60, 0.62, 0.65) if p["cls"] == "body" else (0.50, 0.52, 0.55)
        if p["optional"]:
            base = (0.56, 0.57, 0.60)
        add(p["tris"], base)
    for s, o, store, *_ in LOAD:
        if o == "empty":
            continue
        oo = opts[(s, o)]
        pseudo = {"store": store, "system": oo["system"], "station": oo["station"], "group": oo["group"]}
        base = (0.80, 0.80, 0.78) if "tank" in store else (0.93, 0.93, 0.90)
        for inst in R.lib.instances(ac, pseudo):
            for piece in inst["pieces"]:
                add(piece["tris"], base, amb=0.45, dif=0.55, spec=0.25)
    P = np.concatenate(polys); C = np.concatenate(cols); D = np.concatenate(depth)
    order = np.argsort(D)
    allxy = P.reshape(-1, 2)
    xmin, xmax = allxy[:, 0].min(), allxy[:, 0].max(); ymin, ymax = allxy[:, 1].min(), allxy[:, 1].max()

    W, H = 16.0, 7.6
    fig = plt.figure(figsize=(W, H), dpi=160, facecolor=BG)
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0]); ax.set_facecolor(BG); ax.axis("off")
    span = (xmax - xmin) * 1.06
    cx = (xmin + xmax) / 2
    x0, x1 = cx - span / 2, cx + span / 2
    sq_y = ymin - 1.35          # top of the squares
    sq_h = 1.05
    y0 = sq_y - sq_h - 0.55
    y1 = y0 + (x1 - x0) * H / W
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal")
    pc = PolyCollection(P[order], facecolors=C[order], edgecolors=C[order], linewidths=0.25, antialiased=True, zorder=2)
    ax.add_collection(pc)
    # squares row
    n = len(LOAD); gap = 0.12
    sq_w = ((x1 - x0) * 0.96 - gap * (n - 1)) / n
    left0 = x0 + (x1 - x0) * 0.02
    for i, (s, o, store, short, label) in enumerate(LOAD):
        mx, my = pos[s][0], pos[s][1]
        sx = left0 + i * (sq_w + gap); scx = sx + sq_w / 2
        loaded = o != "empty"; blocked = s in BLOCKED
        lc = RED if loaded else "#5A5D62"
        ax.plot([mx, mx, scx], [my, sq_y + 0.42, sq_y], color=lc, lw=1.1 if loaded else 0.8, zorder=3, solid_capstyle="round")
        ax.add_patch(plt.Circle((mx, my), 0.07, color=lc if loaded else "#8C9096", fill=loaded, lw=1.0, zorder=4))
        box = FancyBboxPatch((sx, sq_y - sq_h), sq_w, sq_h, boxstyle="square,pad=0", facecolor=PANEL,
                             edgecolor=RED if loaded else "#5A5D62", lw=2.0 if loaded else 1.0,
                             linestyle="-" if loaded else (0, (3, 2)), zorder=5)
        ax.add_patch(box)
        ax.text(scx, sq_y - 0.36, short if not blocked else "blocked", color="#FFFFFF" if loaded else "#6F7378",
                fontsize=13 if loaded else 9.5, ha="center", va="center", fontweight="medium", zorder=6)
        name, side = label.rsplit(" ", 1) if " " in label else (label, "")
        ax.text(scx, sq_y - 0.72, name, color=MUTED, fontsize=7.4, ha="center", va="center", zorder=6)
        ax.text(scx, sq_y - 0.92, side, color="#6F7378", fontsize=7.0, ha="center", va="center", zorder=6)
    ax.text(x0 + 0.25, y1 - 0.35, "F-14A Tomcat  ·  seen from behind  ·  left wing on the left", color=MUTED, fontsize=10, va="top")
    ax.text(x1 - 0.25, y1 - 0.35, "mesh: game model usn_f-14a  ·  parts by ALM2 part rules  ·  gear up", color="#6F7378", fontsize=8.5, va="top", ha="right")
    out = os.path.join(config.BUILD, "report", "xsection", AC + "_rear.png")
    fig.savefig(out, facecolor=BG)
    print(out, "hidden parts:", sorted(hidden))


if __name__ == "__main__":
    main()
