"""What the plugin will draw over the strip picture: the bare-airframe PNG + mount dots, leader lines and one row
of squares (red = loaded, gray dashed = empty, amber = bay / buoys), filled from a stock preset or from count
picks.  For looking at the strip mapping only - the plugin draws this natively.
python3 -m alm2 strips --composite usn_f-14a [--preset Strike] -> build/report/strips/<aircraft>_<preset>.png"""
import json
import os
import re

from . import config

BG, PANEL, MUTED, DIM, RED, AMBER, GRAY = "#2B2D31", "#222326", "#9EA1A6", "#6F7378", "#C4483B", "#D5A876", "#5A5D62"


def short(store):
    s = store.split("_", 1)[-1] if "_" in store else store
    s = re.sub(r"_air$", "", s)
    return s.upper()[:10]


def draw(name, preset="", picks=None, out=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    sheet = json.load(open(os.path.join(config.BUILD, "stations", name + ".json"), encoding="utf-8"))
    sp = sheet["strip"]
    if not sp["image"]:
        return "no strip for %s" % name
    img = plt.imread(os.path.join(config.BUILD, sp["image"]))
    W, H = sp["width"], sp["height"]
    sq = sp["square"]
    total_h = sq["top"] + sq["height"] + 22
    by_id = {st["id"]: st for st in sheet["stations"]}
    opts = {(st["id"], o["id"]): o for st in sheet["stations"] for o in st["options"]}
    loaded = {}
    if picks is None:
        pr = next((p for p in sheet["presets"] if p["name"] == preset), None) if preset else \
            next((p for p in sheet["presets"] if len(p["picks"]) >= 2), sheet["presets"][0] if sheet["presets"] else None)
        preset = pr["name"] if pr else ""
        for p in (pr["picks"] if pr else []):
            o = opts[(p["station"], p["option"])]
            v = [x for x in o["variants"] if x["store"]]
            text = (o.get("part") or {}).get("label") or (short(v[-1]["store"]) if v else "?")     # 3.7.19: a part store has no store file
            loaded[p["station"]] = (text, o["family_count"] or o["count"], o["rack_label"])
    else:
        loaded = picks
    fig = plt.figure(figsize=(W / 100, total_h / 100), dpi=100, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(total_h, 0)
    ax.axis("off")
    ax.imshow(img, extent=(0, W, H, 0), zorder=1)
    pts = {p["station"]: (p["x"], p["y"]) for p in sp["points"]}
    row = sq["top"]
    for c in sp["columns"]:
        x0 = c["x"] - c["width"] / 2
        w = c["width"]
        if c["kind"] in ("station", "split"):
            n = len(c["slots"])
            hh = sq["height"] / n
            for k, sl in enumerate(c["slots"]):
                sid = sl["station"]
                ld = loaded.get(sid)
                px, py = pts[sid]
                col = RED if ld else "#8C9096"
                ax.plot([px, c["x"]], [py, row], color=RED if ld else "#4A4D52", lw=0.9, zorder=3)
                ax.add_patch(plt.Circle((px, py), 2.6, color=col, fill=bool(ld), lw=0.8, zorder=4))
                y = row + k * hh
                ax.add_patch(Rectangle((x0, y), w, hh, facecolor=PANEL, edgecolor=RED if ld else GRAY,
                                       lw=1.5 if ld else 0.8, linestyle="-" if ld else (0, (3, 2)), zorder=5))
                main = ("%s x%d" % (ld[0], ld[1]) if ld[1] > 1 else ld[0]) if ld else "-"
                if n == 1:
                    ax.text(c["x"], y + 16, main, color="#FFFFFF" if ld else DIM, fontsize=9 if ld else 8, ha="center", va="center", zorder=6)
                    ax.text(c["x"], y + hh - 10, ((ld[2] + " · ") if ld and ld[2] else "") + by_id[sid]["name"], color=MUTED,
                            fontsize=6.5, ha="center", va="center", zorder=6)
                else:
                    ax.text(x0 + 4, y + hh / 2, sl["position"], color=DIM, fontsize=6, va="center", zorder=6)
                    ax.text(x0 + w - 4, y + hh / 2, main, color="#FFFFFF" if ld else DIM, fontsize=7.5, ha="right", va="center", zorder=6)
            if n > 1:
                ax.text(c["x"], row + sq["height"] + 9, by_id[c["slots"][0]["station"]]["name"].rsplit(" ", 1)[0], color=MUTED,
                        fontsize=6.5, ha="center", va="center")
        else:
            sids = [s["station"] for s in c["slots"]]
            ld = [loaded[s] for s in sids if s in loaded]
            ax.plot([c["anchor_x"], c["x"]], [c["anchor_y"], row], color=AMBER, lw=0.9, zorder=3)
            ax.add_patch(plt.Circle((c["anchor_x"], c["anchor_y"]), 2.6, color=AMBER, fill=bool(ld), lw=0.8, zorder=4))
            if c["kind"] == "bay":
                o = c["outline"]
                ax.add_patch(Rectangle((o["x"], o["y"]), o["w"], o["h"], fill=False, edgecolor=AMBER, lw=0.9, linestyle=(0, (3, 2)), zorder=4))
                summ = {}
                for s, n, _ in ld:
                    summ[s] = summ.get(s, 0) + n
                main = " / ".join("%s x%d" % kv for kv in summ.items()) or "empty"
                sub = "Bay · %d stations" % len(sids)
            else:
                used = sum(n for _, n, _ in ld)
                cap = sheet["buoys"]["capacity"]
                main = "%d / %d" % (used, cap)
                sub = "Buoys · %d types" % len({s for s, _, _ in ld})
            ax.add_patch(Rectangle((x0, row), w, sq["height"], facecolor=PANEL, edgecolor=AMBER if ld else GRAY, lw=1.2,
                                   linestyle="-" if ld else (0, (3, 2)), zorder=5))
            ax.text(c["x"], row + 16, main, color="#FFFFFF" if ld else DIM, fontsize=7.5, ha="center", va="center", zorder=6, wrap=True)
            ax.text(c["x"], row + sq["height"] - 10, sub, color=AMBER, fontsize=6.5, ha="center", va="center", zorder=6)
    ax.text(6, 10, "%s · %s · plugin overlay mock-up" % (name, preset or "picks"), color=DIM, fontsize=7, va="center")
    out = out or os.path.join(config.BUILD, "report", "strips", "%s_%s.png" % (name, re.sub(r"\W+", "_", preset or "picks")))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig.savefig(out, facecolor=BG)
    plt.close(fig)
    return out
