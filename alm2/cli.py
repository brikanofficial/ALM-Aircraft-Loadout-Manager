"""python3 -m alm2 <scan|substitutes|meshes|build|special|check|parts|counts|contacts|bays|addopts|partstores|strips|sweep|report|render> [options]"""
import argparse
import sys
import time


def main(argv=None):
    ap = argparse.ArgumentParser(prog="alm2", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("scan", help="read enabled layers and every aircraft -> build/scan/")
    p.add_argument("--rescan", action="store_true", help="re-index every layer folder")
    p.add_argument("--only", help="comma list of aircraft")
    p.add_argument("--sensors", action="store_true", help="3.7.19: only add the `sensors` field (what each sensor system is mounted "
                                                          "on) to an existing build/scan/aircraft.json - no rescan")
    p = sub.add_parser("substitutes", help="TASK_354: substitutes for store files a mod names but no layer ships (base game, then "
                                           "Euromod - Main Pack) -> build/scan/substitutes.json (+ their records in stores.json)")
    p = sub.add_parser("meshes", help="TASK_358: bring every cached base-game prefab (build/cache/mesh) up to the game files now - "
                                      "entries stamped for other game files are extracted again - and list the ones whose geometry "
                                      "changed (resumable; the steps then re-measure the aircraft that read them)")
    p.add_argument("--budget", type=float, default=140)
    p = sub.add_parser("bays", help="TASK_354: exact clash check between the stores of different internal-bay positions -> build/bays/ "
                                    "(resumable; needs build/stations; run build afterward)")
    p.add_argument("--only")
    p.add_argument("--budget", type=float, default=140)
    p.add_argument("--fresh", action="store_true")
    p = sub.add_parser("build", help="write one sheet per aircraft -> build/stations/")
    p.add_argument("--only")
    p = sub.add_parser("sweep", help="2.0.3: swing wings - the sweep step each option or option pair keeps the wings from "
                                     "-> build/sweep/ (resumable; needs build/stations; puts the block into the sheets)")
    p.add_argument("--only")
    p.add_argument("--budget", type=float, default=150, help="seconds to work before stopping (run again to continue)")
    p.add_argument("--fresh", action="store_true", help="discard earlier results")
    p = sub.add_parser("check", help="geometry check -> build/check/ (resumable)")
    p.add_argument("--only")
    p.add_argument("--margin", type=float, default=None, help="clearance margin in meters (default 0.05)")
    p.add_argument("--budget", type=float, default=150, help="seconds to work before stopping (run again to continue)")
    p.add_argument("--fresh", action="store_true", help="discard earlier results")
    p = sub.add_parser("parts", help="measure optional sub-models against stations and stores -> build/parts/ "
                                     "(resumable; rebuilds the sheets when done)")
    p.add_argument("--only")
    p.add_argument("--budget", type=float, default=140)
    p.add_argument("--fresh", action="store_true")
    p = sub.add_parser("counts", help="store-count tables per station x weapon family -> build/counts/ "
                                      "(resumable; run build afterward)")
    p.add_argument("--only")
    p.add_argument("--budget", type=float, default=140)
    p.add_argument("--fresh", action="store_true")
    p.add_argument("--draw", default="", help="AIRCRAFT:STATION:FAMILY[,...] - picture of every count of that station "
                                             "and family -> build/report/counts/")
    p = sub.add_parser("contacts", help="exact contacts (rounds of one arrangement vs each other, stock options vs parts other stations show) "
                                        "-> build/contacts/ (resumable; needs build/stations and build/check; run build afterward)")
    p.add_argument("--only")
    p.add_argument("--budget", type=float, default=140)
    p.add_argument("--fresh", action="store_true")
    p = sub.add_parser("special", help="3.7.20: apply the two end-of-build rules (part stores, launcher stations) to the sheets as "
                                       "they are in build/stations, without a rebuild (for aircraft whose step results are stale)")
    p.add_argument("--only", required=True, help="comma list of aircraft")
    p = sub.add_parser("addopts", help="3.7.20c: measurements of the options alm2/data/added_options.json adds (rule D: arrangement, "
                                       "geometry row, conflicts, clears) -> build/addopts/ (resumable; needs build/stations; run "
                                       "`special` or build afterward)")
    p.add_argument("--only")
    p.add_argument("--budget", type=float, default=140)
    p.add_argument("--fresh", action="store_true")
    p = sub.add_parser("partstores", help="3.7.19: clash data of the part stores (optional sub-models offered as a station's option) "
                                          "against the other stations' stores -> build/partstores/ (resumable; needs build/stations "
                                          "and build/parts; run build afterward)")
    p.add_argument("--only")
    p.add_argument("--budget", type=float, default=140)
    p.add_argument("--fresh", action="store_true")
    p = sub.add_parser("strips", help="rear-view strip pictures + mapping -> build/strips/ (resumable; run build afterward)")
    p.add_argument("--only")
    p.add_argument("--budget", type=float, default=140)
    p.add_argument("--fresh", action="store_true")
    p.add_argument("--composite", default="", help="comma list of aircraft: draw the strip with plugin-style overlays "
                                                  "(dots, leader lines, squares; stock preset or --picks) -> build/report/strips/")
    p.add_argument("--preset", default="", help="with --composite: stock preset to show (default: the first with stores)")
    p = sub.add_parser("report", help="csv tables and renders -> build/report/")
    p.add_argument("--renders", type=int, default=30)
    p.add_argument("--budget", type=float, default=150)
    p.add_argument("--no-renders", action="store_true")
    p = sub.add_parser("render", help="picture of one aircraft with chosen options")
    p.add_argument("aircraft")
    p.add_argument("picks", nargs="+", help="STATION=OPTION, e.g. W2S1=2.1:usn_aim-54a")
    p.add_argument("--out", default=None)
    p.add_argument("--whole", action="store_true", help="show the whole aircraft instead of zooming on the stores")
    p.add_argument("--rules", action="store_true", help="show/hide optional sub-models by the sheet's part rules")
    a = ap.parse_args(argv)
    t0 = time.time()
    only = set(x.strip().lower() for x in a.only.split(",")) if getattr(a, "only", None) else None
    if a.cmd == "scan":
        from . import layers, scan
        lay = layers.open_layers(rescan=a.rescan, verbose=True)
        if a.sensors:
            import os
            from . import config
            path = os.path.join(config.BUILD, "scan", "aircraft.json")
            aircraft, _ = scan.load()
            added = scan.add_sensors(lay, aircraft)[0]
            if added:
                scan.dump(path, aircraft)
            print("%s done in %.1f s" % (a.cmd, time.time() - t0))
            return 0
        scan.run(lay, only)
    elif a.cmd == "substitutes":
        import os
        from . import config, layers, scan, substitute
        lay = layers.open_layers()
        aircraft, stores = scan.load()
        n0 = len(stores)
        substitute.run(lay, aircraft, stores, scan.scan_store)
        if len(stores) != n0:
            scan.dump(os.path.join(config.BUILD, "scan", "stores.json"), {k: stores[k] for k in sorted(stores)})
            print("stores.json: %d store records added" % (len(stores) - n0))
    elif a.cmd == "meshes":
        from . import mesh
        res = mesh.BaseAssets().refresh(budget=a.budget)
        print("meshes: %d cached base prefabs - %s" % (sum(len(v) for v in res.values()),
                                                      ", ".join("%d %s" % (len(v), k) for k, v in sorted(res.items())) or "none"))
        if res.get("left"):
            print("run again to continue")
            return 2
    elif a.cmd == "bays":
        from . import bays
        return bays.run(only, budget=a.budget, fresh=a.fresh)
    elif a.cmd == "build":
        from . import build
        build.run(only)
    elif a.cmd == "sweep":
        from . import sweep
        return sweep.run(only, budget=a.budget, fresh=a.fresh)
    elif a.cmd == "check":
        from . import check
        return check.run(only, margin=a.margin, budget=a.budget, fresh=a.fresh)
    elif a.cmd == "parts":
        from . import parts
        return parts.run(only, budget=a.budget, fresh=a.fresh)
    elif a.cmd == "counts":
        from . import counts
        if a.draw:
            for spec in a.draw.split(","):
                ac_, sid, fam = spec.split(":", 2)
                print(counts.draw(ac_.lower(), sid, fam))
            return 0
        return counts.run(only, budget=a.budget, fresh=a.fresh)
    elif a.cmd == "contacts":
        from . import contacts
        return contacts.run(only, budget=a.budget, fresh=a.fresh)
    elif a.cmd == "partstores":
        from . import partstores
        return partstores.run(only, budget=a.budget, fresh=a.fresh)
    elif a.cmd == "addopts":
        from . import addopts
        return addopts.run(only, budget=a.budget, fresh=a.fresh)
    elif a.cmd == "special":
        from . import build
        build.run_special(only)
    elif a.cmd == "strips":
        from . import strip
        if a.composite:
            from . import composite
            for name in a.composite.split(","):
                print(composite.draw(name.strip().lower(), preset=a.preset))
        else:
            return strip.run(only, budget=a.budget, fresh=a.fresh)
    elif a.cmd == "report":
        from . import report
        report.run(renders=0 if a.no_renders else a.renders, budget=a.budget)
    elif a.cmd == "render":
        import os
        from . import config
        from .render import Renderer
        picks = [tuple(x.split("=", 1)) for x in a.picks]          # STATION=OPTION
        out = a.out or os.path.join(config.BUILD, "report", "looked_at", a.aircraft + "_" + "_".join(p[0] for p in picks) + ".png")
        print(Renderer().render(a.aircraft.lower(), picks, out, whole=a.whole, rules=a.rules))
    print("%s done in %.1f s" % (a.cmd, time.time() - t0))
    return 0
