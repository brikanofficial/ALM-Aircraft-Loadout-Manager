"""Generic COMPACT strip: cropped rear view + one row of squares, for any aircraft and any picks.
Rules: one column per pylon/tank station sorted left->right; stations at the same lateral spot but different
fore/aft position share a split square (fwd/aft); all BAY stations collapse into one Bay square (summary of the
bay load, opens the bay block); all BUOY stations collapse into one Buoys square (pool used/capacity).
A multi-store option shows 'store xN' with its rack underneath.
python3 tools/strip.py usn_a-6e "W1S1=usn_mk-83|MER3" ... --year 1985 --title "..."  -> build/report/xsection/<ac>_strip.png"""
import argparse, json, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alm2 import config, geo
from alm2.render import Renderer
from alm2.parts import part_visible

BG, PANEL, MUTED, DIM, RED, AMBER = "#222326", "#2B2D31", "#9EA1A6", "#6F7378", "#C4483B", "#D5A876"
LIGHT = np.array([-0.35, 0.75, -0.55]); LIGHT /= np.linalg.norm(LIGHT)
SHORT = [(r"mk-?(\d+)_dc", r"Mk \1 DC"), (r"mk46_mod5", "Mk 46-5"), (r"mk46", "Mk 46"), (r"mk44", "Mk 44"), (r"mk-?(\d\d)$", r"Mk \1"),
         (r"rockeye", "Rockeye"), (r"agm-84\w*|rgm-84\w*|harpoon", "Harpoon"), (r"agm-45", "Shrike"), (r"agm-88\w*", "HARM"),
         (r"agm-123", "Skipper"), (r"agm-12b", "Bullpup"), (r"walleye2?", "Walleye"), (r"gbu-(\d+)", r"GBU-\1"), (r"aim-9(\w+)", r"9\1"),
         (r"aim-7(\w+)", r"7\1"), (r"lau-10a", "Zuni"), (r"tank_\d+|d-704", "Tank"), (r"ssq-(\d+)", r"SSQ-\1"), (r"asm-1", "ASM-1"),
         (r"aww-9", "AWW-9")]
RACK = [(r"^MER", "MER"), (r"TER", "TER"), (r"^LAU-?(\d+)", r"LAU-\1"), (r"^FT", ""), (r"^Sonobuoys", "")]


def short(store):
    s = store.split("_", 1)[-1] if store.startswith(("usn_", "usaf_", "jasdf_", "wp_")) else store
    for pat, rep in SHORT:
        m = re.search(pat, s)
        if m:
            out = m.expand(rep)
            return out.upper() if out[:1].isdigit() else out
    return s[:9]


def rack(group, count):
    for pat, rep in RACK:
        m = re.search(pat, group)
        if m:
            return m.expand(rep)
    return "" if count < 2 else group[:8]


def shaded(t, base, amb=0.38, dif=0.62, spec=0.0):
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
    lam = np.abs(n @ LIGHT)
    return np.clip(np.asarray(base)[None] * (amb + dif * lam + spec * lam ** 12)[:, None], 0, 1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("aircraft"); ap.add_argument("picks", nargs="*")
    ap.add_argument("--year", type=int, default=1985); ap.add_argument("--title", default=""); ap.add_argument("--out", default="")
    a = ap.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    from matplotlib.patches import Rectangle
    R = Renderer(); ac = R.by_name[a.aircraft]
    sheet = json.load(open(os.path.join(config.BUILD, "stations", a.aircraft + ".json"), encoding="utf-8"))
    sts = {st["id"]: st for st in sheet["stations"]}
    picks = {}
    for p in a.picks:
        sid, val = p.split("=", 1)
        o = next(o for o in sts[sid]["options"] if o["id"].split(":", 1)[-1] == val)
        v = [x for x in o["variants"] if x["store"] and x["from"] <= a.year] or [x for x in o["variants"] if x["store"]]
        picks[sid] = (o, v[-1]["store"])
    hidden = {r["name"] for r in sheet["parts"] if not part_visible(r, {k: v[0] for k, v in picks.items()})}
    parts = [p for p in geo.assemble(R.models, ac, keep_optional=True) if p["cls"] != "gear" and not (p["optional"] and p["name"] in hidden)]
    P, C, D = [], [], []
    def add(t, base, **kw):
        P.append(t[:, :, [0, 1]]); C.append(shaded(t, base, **kw)); D.append(-t[:, :, 2].mean(axis=1))
    for p in parts:
        add(p["tris"], (0.60, 0.62, 0.65) if p["cls"] == "body" else (0.52, 0.54, 0.57))
    for sid, (o, store) in picks.items():
        if sts[sid]["kind"] in ("bay", "buoy"):
            continue
        for inst in R.lib.instances(ac, {"store": store, "system": o["system"], "station": o["station"], "group": o["group"]}):
            for pc in inst["pieces"]:
                add(pc["tris"], (0.80, 0.80, 0.78) if "tank" in store or "d-704" in store else (0.93, 0.93, 0.90), amb=0.45, dif=0.55, spec=0.25)
    P = np.concatenate(P); C = np.concatenate(C); D = np.concatenate(D)
    xy = P.reshape(-1, 2); xmin, xmax, ymin = xy[:, 0].min(), xy[:, 0].max(), xy[:, 1].min()

    # columns
    cols = []
    for st in sorted([s for s in sheet["stations"] if s["kind"] not in ("bay", "buoy")], key=lambda s: s["pos_m"][0]):
        for c in cols:
            if c["kind"] == "pylon" and abs(c["mounts"][0]["pos_m"][0] - st["pos_m"][0]) < 0.12 and abs(c["mounts"][0]["pos_m"][1] - st["pos_m"][1]) < 0.4:
                c["mounts"].append(st); break
        else:
            cols.append({"kind": "pylon", "mounts": [st]})
    bay = [s for s in sheet["stations"] if s["kind"] == "bay"]; buoy = [s for s in sheet["stations"] if s["kind"] == "buoy"]
    centre = next((i for i, c in enumerate(cols) if c["mounts"][0]["pos_m"][0] >= 0), len(cols))
    extra = ([{"kind": "bay", "mounts": bay}] if bay else []) + ([{"kind": "buoy", "mounts": buoy}] if buoy else [])
    cols[centre:centre] = extra

    PX_W, PX_H = 1280, 200
    fig = plt.figure(figsize=(PX_W / 100, PX_H / 100), dpi=100, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_facecolor(BG); ax.axis("off"); ax.set_xlim(0, PX_W); ax.set_ylim(0, PX_H)
    ys = [s["pos_m"][1] for s in sheet["stations"] if s["kind"] not in ("buoy",)]
    top_m = max(ys) + 1.4
    sq_w, sq_h, gap = 98, 48, 10
    avail_h = PX_H - 8 - (sq_h + 34)
    s = min(PX_W * 0.66 / (xmax - xmin), avail_h / max(0.5, top_m - ymin))
    ac_top = PX_H - 8
    def T(x, y):
        return PX_W / 2 + x * s, ac_top - (top_m - y) * s
    o = np.argsort(D)
    pc = PolyCollection(np.stack(T(P[o][:, :, 0], P[o][:, :, 1]), axis=-1), facecolors=C[o], edgecolors=C[o], linewidths=0.2, zorder=2)
    ax.add_collection(pc); pc.set_clip_path(Rectangle((0, 0), PX_W, ac_top, transform=ax.transData))
    row_top = T(0, ymin)[1] - 18
    n = len(cols); total = n * sq_w + (n - 1) * gap; left0 = (PX_W - total) / 2

    def box(x, y, w, h, loaded, blocked=False):
        ax.add_patch(Rectangle((x, y), w, h, facecolor=PANEL, edgecolor=RED if loaded else "#5A5D62", lw=1.6 if loaded else 0.8,
                               linestyle="-" if loaded else (0, (3, 2)), zorder=6 if loaded else 5))

    def line(x0, y0, x1, y1, loaded, colour=None):
        ax.plot([x0, x1], [y0, y1], color=colour or (RED if loaded else "#4A4D52"), lw=0.9, zorder=3)
        ax.add_patch(plt.Circle((x0, y0), 2.4, color=colour or (RED if loaded else "#8C9096"), fill=loaded, lw=0.8, zorder=4))

    for i, c in enumerate(cols):
        sx = left0 + i * (sq_w + gap); cx = sx + sq_w / 2
        if c["kind"] == "pylon":
            ms = sorted(c["mounts"], key=lambda m: -m["pos_m"][2]); split = len(ms) > 1
            for j, m in enumerate(ms):
                pk = picks.get(m["id"]); hh = sq_h / len(ms); hy = row_top - hh * (j + 1)
                box(sx, hy, sq_w, hh, bool(pk))
                if pk:
                    o_, store = pk; nm = short(store); cnt = o_["count"]; rk = rack(o_["group"], cnt)
                    main = nm + (" ×%d" % cnt if cnt > 1 else "")
                else:
                    main, rk = "—", ""
                if split:
                    ax.text(sx + 5, hy + hh / 2, "fwd" if j == 0 else "aft", color=DIM, fontsize=7, va="center", zorder=7)
                    ax.text(sx + sq_w - 5, hy + hh / 2, main, color="#FFFFFF" if pk else DIM, fontsize=9, ha="right", va="center", zorder=7)
                else:
                    ax.text(cx, hy + hh - 15, main, color="#FFFFFF" if pk else DIM, fontsize=10.5 if pk else 9, ha="center", va="center", zorder=7)
                    ax.text(cx, hy + 11, (rk + " · " if rk else "") + m["name"], color=MUTED, fontsize=7, ha="center", va="center", zorder=7)
                mx, my = T(m["pos_m"][0], m["pos_m"][1]); line(mx, my, cx, row_top, bool(pk))
        elif c["kind"] == "bay":
            loads = {}
            for m in c["mounts"]:
                if m["id"] in picks:
                    nm = short(picks[m["id"]][1]); loads[nm] = loads.get(nm, 0) + 1
            box(sx, row_top - sq_h, sq_w, sq_h, bool(loads))
            main = "\n".join("%s ×%d" % kv for kv in loads.items()) or "empty"
            ax.text(cx, row_top - (15 if len(loads) < 2 else 18), main, color="#FFFFFF" if loads else DIM, fontsize=10 if len(loads) < 2 else 8.5,
                    ha="center", va="center", linespacing=1.15, zorder=7)
            ax.text(cx, row_top - sq_h + 11, "Bay · %d stations" % len(c["mounts"]), color=AMBER, fontsize=7, ha="center", va="center", zorder=7)
            bx = [m["pos_m"][0] for m in c["mounts"]]; by = [m["pos_m"][1] for m in c["mounts"]]
            (x0, y0), (x1, y1) = T(min(bx) - 0.25, max(by) + 0.2), T(max(bx) + 0.25, min(by) - 0.2)
            ax.add_patch(Rectangle((x0, y1), x1 - x0, y0 - y1, fill=False, edgecolor=AMBER, lw=0.9, linestyle=(0, (3, 2)), zorder=8))
            line((x0 + x1) / 2, y1, cx, row_top, bool(loads), AMBER)
        else:
            cap = sum(m["capacity"] if m.get("capacity") else max(o["count"] for o in m["options"]) for m in c["mounts"])
            used = sum(picks[m["id"]][0]["count"] for m in c["mounts"] if m["id"] in picks)
            types = len({picks[m["id"]][1] for m in c["mounts"] if m["id"] in picks})
            box(sx, row_top - sq_h, sq_w, sq_h, used > 0)
            ax.text(cx, row_top - 15, "%d / %d" % (used, cap), color="#FFFFFF" if used else DIM, fontsize=10.5, ha="center", va="center", zorder=7)
            ax.text(cx, row_top - sq_h + 11, "Buoys · %d types" % types, color=AMBER, fontsize=7, ha="center", va="center", zorder=7)
            fx, fy = T(0, ymin + 0.35); line(fx, fy, cx, row_top, used > 0, AMBER)
    ax.text(8, PX_H - 8, a.title or a.aircraft, color=DIM, fontsize=8, va="top")
    out = a.out or os.path.join(config.BUILD, "report", "xsection", a.aircraft + "_strip.png")
    fig.savefig(out, facecolor=BG); print(out)


if __name__ == "__main__":
    main()
