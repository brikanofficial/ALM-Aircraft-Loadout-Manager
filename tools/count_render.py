"""What 'dynamic rack by count' looks like on the A-6E: 1 bomb = no rack (bomb on the pylon), 2-3 = the base game's
TER (usn_ter mesh, from usn_ter_mk82_3), 4-6 = the A-6E's own MER sub-model with its stock position groups.
python3 tools/count_render.py -> build/report/xsection/count_render_a6e.png"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alm2 import config, geo
from alm2.render import Renderer

BG, PANEL, MUTED, DIM, RED, AMBER = "#222326", "#2B2D31", "#9EA1A6", "#6F7378", "#C4483B", "#D5A876"
LIGHT = np.array([-0.45, 0.70, -0.55]); LIGHT /= np.linalg.norm(LIGHT)
AC = "usn_a-6e"
MER_PART = {"W1S1": "MER_Outer_Left", "W1S2": "MER_Inner_Left", "W1S4": "MER_Inner_Right", "W1S5": "MER_Outer_Right"}
SIDE = {"W1S1": "L", "W1S2": "L", "W1S4": "R", "W1S5": "R"}
ST_NO = {"W1S1": 1, "W1S2": 2, "W1S4": 4, "W1S5": 5}


def shade(t, base, amb=0.40, dif=0.60, spec=0.0):
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
    lam = np.abs(n @ LIGHT)
    return np.clip(np.asarray(base)[None] * (amb + dif * lam + spec * lam ** 12)[:, None], 0, 1)


def load_station(R, ac, st, count):
    """-> (list of (tris, color) for stores+rack, rack label, MER part shown?)"""
    out = []
    bomb = (0.90, 0.90, 0.86); rackc = (0.42, 0.44, 0.47)
    def inst(store, group):
        return R.lib.instances(ac, {"store": store, "system": 1, "station": ST_NO[st], "group": group})
    if count == 1:
        for i in inst("usn_mk-82", ""):
            out += [(p["tris"], bomb) for p in i["pieces"]]
        return out, "no rack", False
    if count in (2, 3):
        i = inst("usn_ter_mk82_3", "")[0]
        pieces = i["pieces"]
        cen = [p["tris"].reshape(-1, 3).mean(axis=0) for p in pieces]
        ext = [np.ptp(p["tris"].reshape(-1, 3)[:, 2]) for p in pieces]
        rack = int(np.argmax([c[1] for c in cen]))                     # the TER beam sits highest
        bombs = [k for k in range(len(pieces)) if k != rack]
        if count == 2:   # drop the inboard shoulder (stock MER2L/R keep the outboard one)
            inboard = max if SIDE[st] == "L" else min
            drop = inboard(bombs, key=lambda k: cen[k][0])
            bombs = [k for k in bombs if k != drop]
        out.append((pieces[rack]["tris"], rackc))
        out += [(pieces[k]["tris"], bomb) for k in bombs]
        return out, "TER (base game)", False
    group = {4: "MER4" + SIDE[st], 5: "MER6", 6: "MER6"}[count]
    ins = inst("usn_mk-82", group)
    if count == 5:   # MER6 minus the inboard aft shoulder
        pos = [np.asarray(i["pos"]) for i in ins]
        inboard_x = max if SIDE[st] == "L" else min
        cand = [k for k in range(len(ins)) if abs(pos[k][0] - np.mean([p[0] for p in pos])) > 0.05]
        drop = min(cand, key=lambda k: (pos[k][2], -pos[k][0] if SIDE[st] == "L" else pos[k][0]))
        drop = inboard_x(cand, key=lambda k: pos[k][0] * 1000 - pos[k][2])
        ins = [i for k, i in enumerate(ins) if k != drop]
    for i in ins:
        out += [(p["tris"], bomb) for p in i["pieces"]]
    return out, "MER (A-6E's own)", True


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    from matplotlib.patches import Rectangle
    R = Renderer(); ac = R.by_name[AC]
    sheet = json.load(open(os.path.join(config.BUILD, "stations", AC + ".json"), encoding="utf-8"))
    pos = {s["id"]: np.asarray(s["pos_m"]) for s in sheet["stations"]}
    allparts = [p for p in geo.assemble(R.models, ac, keep_optional=True) if p["cls"] != "gear"]

    def draw(ax, items, h, v, d, flip_h, window):
        P, C, D = [], [], []
        for t, col, kw in items:
            if t is None or not len(t):
                continue
            P.append(t[:, :, [h, v]] * np.array([-1 if flip_h else 1, 1])); C.append(shade(t, col, **kw)); D.append(t[:, :, d].mean(axis=1))
        P, C, D = np.concatenate(P), np.concatenate(C), np.concatenate(D)
        o = np.argsort(D)
        ax.add_collection(PolyCollection(P[o], facecolors=C[o], edgecolors=C[o], linewidths=0.25))
        ax.set_xlim(window[0], window[1]); ax.set_ylim(window[2], window[3]); ax.set_aspect("equal"); ax.axis("off")

    def airframe(shown_mer):
        return [(p["tris"], (0.60, 0.62, 0.65) if p["cls"] == "body" else (0.52, 0.54, 0.57), {})
                for p in allparts if not (p["optional"] and p["name"] not in shown_mer)]

    fig = plt.figure(figsize=(12.8, 7.6), dpi=100, facecolor=BG)
    # ---- top: whole aircraft from behind, four counts at once ----
    mix = {"W1S1": 1, "W1S2": 2, "W1S4": 3, "W1S5": 6}
    items, shown = [], set()
    for st, n in mix.items():
        its, lab, mer = load_station(R, ac, st, n)
        items += [(t, c, {"amb": 0.45, "dif": 0.55, "spec": 0.2}) for t, c in its]
        if mer:
            shown.add(MER_PART[st])
    ax = fig.add_axes([0.0, 0.47, 1.0, 0.50]); ax.set_facecolor(BG)
    draw(ax, airframe(shown) + items, 0, 1, 2, False, (-6.6, 6.6, -2.3, 1.2))
    ax.add_patch(Rectangle((-6.6, -2.3), 13.2, 3.5, fill=False, edgecolor=BG))
    for st, n in mix.items():
        _, lab, _ = load_station(R, ac, st, n) if False else (None, {1: "no rack", 2: "TER", 3: "TER", 6: "MER"}[n], None)
        ax.text(pos[st][0], -2.05, "×%d  %s" % (n, lab), color="#FFFFFF", fontsize=10, ha="center")
    fig.text(0.012, 0.975, "A-6E from behind  ·  Left 2 ×1 (no rack)  ·  Left 1 ×2 (TER)  ·  Right 1 ×3 (TER)  ·  Right 2 ×6 (MER)", color=MUTED, fontsize=10, va="top")
    # ---- bottom: left outer pylon, counts 1..6, side view over rear view ----
    st = "W1S1"; sx, sy, sz = pos[st]
    for n in range(1, 7):
        its, lab, mer = load_station(R, ac, st, n)
        near = []
        for p in allparts:
            if p["optional"] and p["name"] != (MER_PART[st] if mer else ""):
                continue
            tt = p["tris"][p["tris"][:, :, 0].mean(axis=1) < sx + 0.9]     # per triangle: keep the outer wing + this pylon
            if len(tt):
                near.append((tt, (0.60, 0.62, 0.65), {}))
        sitems = near + [(t, c, {"amb": 0.45, "dif": 0.55, "spec": 0.2}) for t, c in its]
        x0 = 0.004 + (n - 1) * 0.166
        a1 = fig.add_axes([x0, 0.17, 0.158, 0.25]); a1.set_facecolor(PANEL)
        draw(a1, sitems, 2, 1, 0, True, (-sz - 2.6, -sz + 2.6, sy - 1.25, sy + 0.55))
        a2 = fig.add_axes([x0, 0.02, 0.158, 0.15]); a2.set_facecolor(PANEL)
        draw(a2, sitems, 0, 1, 2, False, (sx - 1.15, sx + 1.15, sy - 1.0, sy + 0.4))
        fig.text(x0 + 0.006, 0.405, "×%d" % n, color="#FFFFFF", fontsize=13, va="top")
        fig.text(x0 + 0.152, 0.403, lab, color=AMBER if n < 4 else MUTED, fontsize=8.5, va="top", ha="right")
    fig.text(0.012, 0.445, "Left outer pylon (Left 2), counts 1–6  ·  side view from the left (nose left) above, view from behind below", color=MUTED, fontsize=10, va="top")
    out = os.path.join(config.BUILD, "report", "xsection", "count_render_a6e.png")
    fig.savefig(out, facecolor=BG); print(out)


if __name__ == "__main__":
    main()
