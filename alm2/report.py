"""report: csv tables of the geometry check and renders of the worst cases -> build/report/."""
import csv
import json
import os
import time

from . import config, scan


def _load_results():
    d = os.path.join(config.BUILD, "check")
    out = {}
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.endswith(".json"):
                with open(os.path.join(d, f), encoding="utf-8") as fh:
                    out[f[:-5]] = json.load(fh)
    return out


def _write(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def worst_case(res):
    """(score, kind, picks, text) of the worst finding of one aircraft; score 0 = nothing to show."""
    best = (0.0, "", [], "")
    for c in res.get("conflicts", []):
        if c.get("override") is not None:
            continue
        s = (2.0 + c["depth_m"]) if c["kind"] == "overlap" else (1.0 - c["distance_m"])
        if not c["enforce"]:
            s *= 0.25                                   # stock loads this pair itself
        if s > best[0]:
            best = (s, "conflict", [(c["a"], c["a_option"], c.get("a_store", "")), (c["b"], c["b_option"], c.get("b_store", ""))],
                    "%s %s  %s  x  %s %s" % (c["kind"], ("%.3f m deep" % c["depth_m"]) if c["kind"] == "overlap"
                                             else ("%.3f m apart" % c["distance_m"]),
                                             c["a_option"], c["b_option"], "(stock pair)" if c["in_stock"] else ""))
    for r in res.get("airframe", []):
        if r["status"] != "hit" or r.get("override") is not None:
            continue
        s = 1.5 + r["depth_m"]
        if s > best[0]:
            best = (s, "airframe", [(r["station"], r["option"], r.get("store", ""))],
                    "airframe hit %.3f m deep  %s %s (stock loadout %s)" % (r["depth_m"], r["station"], r["option"], r["context"]))
    return best


def run(renders=30, budget=150):
    t0 = time.time()
    out = os.path.join(config.BUILD, "report")
    results = _load_results()
    aircraft, stores = scan.load()
    layer_of = {a["name"]: a["layer"] for a in aircraft}
    sheets = {}
    sd = os.path.join(config.BUILD, "stations")
    for f in sorted(os.listdir(sd)):
        if f.endswith(".json"):
            with open(os.path.join(sd, f), encoding="utf-8") as fh:
                sheets[f[:-5]] = json.load(fh)
    summary, conflicts, airframe, pairs, notes = [], [], [], [], []
    for a in aircraft:
        name = a["name"]
        sh = sheets.get(name)
        if sh is None:
            summary.append([name, a["layer"], 0, 0, "no sheet (no stock store on any hardpoint)"] + [""] * 14)
            continue
        res = results.get(name)
        st_name = {s["id"]: s["name"] for s in sh["stations"]}
        n_opt = sum(len(s["options"]) - 1 for s in sh["stations"])
        for n in sh["notes"]:
            notes.append([name, a["layer"], n["kind"], n["station"], n["loadout"], n["detail"]])
        if res is None:
            summary.append([name, a["layer"], len(sh["stations"]), n_opt, "not checked"] + [""] * 14)
            continue
        by = res["stats"].get("by_status", {})
        conf = res["conflicts"]
        enf = [c for c in conf if c["enforce"]]
        hits = [r for r in res["airframe"] if r["status"] == "hit"]
        grounds = [r["ground_m"] for r in res["airframe"] if r["ground_m"] is not None]
        gears = [r["gear_m"] for r in res["airframe"] if r["gear_m"] is not None]
        w = worst_case(res)
        summary.append([name, a["layer"], len(sh["stations"]), n_opt, res["model"],
                        by.get("ok", 0), by.get("close", 0), by.get("hit", 0), by.get("exempt-bay", 0),
                        by.get("no-mesh", 0) + by.get("no-airframe", 0),
                        len(conf), len(enf), sum(1 for c in conf if c["kind"] == "overlap"),
                        max([c["depth_m"] for c in conf], default=0.0),
                        max([r["depth_m"] for r in hits], default=0.0),
                        min(grounds) if grounds else "", min(gears) if gears else "",
                        len(res["pairs"]), res.get("same_as", "") if res.get("same_as") != name else ""])
        for c in conf:
            conflicts.append([name, c["a"], st_name.get(c["a"], ""), c["a_option"], c["b"], st_name.get(c["b"], ""),
                              c["b_option"], c.get("a_store", ""), c.get("b_store", ""), c["kind"], c["distance_m"], c["depth_m"], ";".join(c["in_stock"]),
                              "yes" if c["enforce"] else "no", c.get("override", "")])
        for r in res["airframe"]:
            airframe.append([name, r["station"], st_name.get(r["station"], ""), r["option"], r.get("store", ""), r["status"],
                             "" if r["clearance_m"] is None else r["clearance_m"], r["depth_m"],
                             "" if r["gap_m"] is None else r["gap_m"], r["direction"], r.get("carrier_part", ""),
                             "" if r["gear_m"] is None else r["gear_m"], "" if r["ground_m"] is None else r["ground_m"],
                             "" if r["group_m"] is None else r["group_m"], r["instances"], r["context"],
                             r.get("override", "")])
        for p in res["pairs"]:
            pairs.append([name, p["left"], p["right"], p["store"], p["kind"], p["detail"]])
    _write(os.path.join(out, "aircraft_summary.csv"),
           ["aircraft", "layer", "stations", "options", "model", "airframe_ok", "airframe_close", "airframe_hit",
            "bay_exempt", "no_mesh", "conflicts", "conflicts_enforced", "conflicts_overlap", "worst_overlap_m",
            "worst_airframe_hit_m", "min_ground_m", "min_gear_m", "left_right_findings", "geometry_same_as"], summary)
    _write(os.path.join(out, "conflicts.csv"),
           ["aircraft", "a", "a_name", "a_option", "b", "b_name", "b_option", "a_store", "b_store", "kind", "distance_m", "depth_m",
            "in_stock_loadouts", "enforced", "override"], conflicts)
    _write(os.path.join(out, "airframe.csv"),
           ["aircraft", "station", "station_name", "option", "store", "status", "clearance_m", "depth_m", "gap_m",
            "carrier_direction", "carrier_part", "gear_m", "ground_m", "group_m", "instances", "stock_loadout", "override"], airframe)
    _write(os.path.join(out, "left_right.csv"), ["aircraft", "left", "right", "store", "kind", "detail"], pairs)
    _write(os.path.join(out, "stock_notes.csv"), ["aircraft", "layer", "kind", "station", "loadout", "detail"], notes)
    print("report: %d aircraft, %d conflict rows, %d airframe rows, %d left/right findings, %d stock notes"
          % (len(summary), len(conflicts), len(airframe), len(pairs), len(notes)))
    if renders:
        ranked, seen = [], set()
        for name, res in results.items():
            first = res.get("first", name)
            if first in seen or name not in sheets:
                continue
            w = worst_case(res)
            if w[0] > 0:
                seen.add(first)
                ranked.append((w[0], name, w))
        ranked.sort(key=lambda r: (-r[0], r[1]))
        ranked = ranked[:renders]
        rd = os.path.join(out, "renders")
        os.makedirs(rd, exist_ok=True)
        keep = set()
        todo = []
        for i, (score, name, w) in enumerate(ranked):
            fn = "%02d_%s.png" % (i + 1, name)
            keep.add(fn)
            if not os.path.isfile(os.path.join(rd, fn)):
                todo.append((fn, name, w))
        for f in os.listdir(rd):
            if f.endswith(".png") and f not in keep and f[:2].isdigit():
                os.replace(os.path.join(rd, f), os.path.join(rd, "_old_" + f))
        _write(os.path.join(out, "renders.csv"), ["rank", "aircraft", "kind", "finding", "file"],
               [[i + 1, name, w[1], w[3], "renders/%02d_%s.png" % (i + 1, name)] for i, (s, name, w) in enumerate(ranked)])
        if todo:
            from .render import Renderer
            R = Renderer()
            n = 0
            for fn, name, w in todo:
                if time.time() - t0 > budget:
                    break
                R.render(name, w[2], os.path.join(rd, fn), "%s - %s" % (name, w[3]))
                n += 1
            print("renders: %d written, %d left" % (n, len(todo) - n))
        else:
            print("renders: up to date (%d)" % len(ranked))
