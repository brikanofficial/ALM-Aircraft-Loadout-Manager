"""counts: the store-count stepper per station x weapon family (TASK_31 items 8-10, FORMAT.md 3c).

Rule from the user: 1 store = no rack (the store on the pylon), 2-3 = TER, 4-6 = MER.  TER = the aircraft's own
TER (its TER position groups + sub-model) where the station has one, else the BASE GAME TER (mesh usn_ter,
attachment layout from the base containers usn_ter_mk82_3 / _mk83_3 / _gbu12 / _mk82_snakeye_3).  MER = the
aircraft's own MER position groups (+ sub-model).  Stations whose stock multi-carriage for the family is
another rack (BRU-33 twin, AASM triple, MBD ...) keep that rack for every count.  Positions per count:
a stock arrangement of that size verbatim, else a subset of the nearest larger stock group in stock-frequency
order (2 on a TER leaves the inboard shoulder empty); every arrangement is geometry-checked (airframe, gear,
floating, stores of one arrangement against each other) with alternatives tried; overlaps with stores of
other stations become `clears`.  cap = the largest stock count of the family on the station or its mirror.
The mirror station takes the mirrored arrangement.  Only bomb-type families (bomb, air depth charge) get
derived counts; other families list their stock counts.

TASK_366 (FORMAT.md 3f, charts.py): on a station with a loading chart, a family's certified / tested chart count comes first (cap, chart
rack, no weight limit up to it); other generated loads are limited by the station capacity C (stores only); families without the stepper
get 1..min(chart count, stock count) where stock carries more than one there.

Two parts:  annotate() (pure, called by build): option family / rack fields, station families;
            run() (`python3 -m alm2 counts`, resumable): the count tables -> build/counts/<aircraft>.json,
            merged into the sheets by build."""
import hashlib
import itertools
import json
import os
import re
import time

import numpy as np

from . import almracks, beamswap, pylons, carriage as carriage_mod, charts, config, geo, layers as layers_mod, mesh, meshsig, rackrules, racks as racks_mod, scan
from .families import BOMB_TYPES, WEAPON_TYPES

# the split (Task 4): every name that lived here still imports from here
from .counts_common import (BAY_FIT_M, CARRIER_NEAR_M, CARRIER_TOUCH_M, CLEARED, FLOAT_M, GEAR_TOUCH, GROUND_MIN_M, LAUNCHER, LIFT_CELL_M, LIFT_CLEAR_M, LIFT_DOWN_M, LIFT_GAP_M, LIFT_MIN_M, LIFT_UNDER_M, LIFT_UP_M, MAX_SUBSETS, MAX_VERSIONS_CHECKED, RACK_BY_COUNT, RACK_MESH, RACK_STORE_MAX_M, SAME_M, U, VERSION, _PAIR_MEMO, _arr, _dedupe_versions, _group, _mirror_rot, _prefix, _station, _stock_years, add_chart_families, annotate, classify_option, container_arrangement, container_place, group_arrangement, group_lists, place_by_group, rack_of_group, ter_drop_order, unit_of, world_points)
from .counts_sig import (LAUNCHER_GROUP_SIG, RACK_SIG, READY_LOADED_SIG, alm_rack_ids, alm_signature, base_rack_records, carriage_info, carriage_signature, launcher_group_element, rack_signature, ready_loaded_element, signature)
from .counts_solver import Solver



# ------------------------------------------------------------------ output
ENTRY_FIELDS = ("count", "offered", "system", "station", "rack", "rack_label", "rack_own", "mount", "group", "source_group",
                "in_memory", "positions", "unit_positions", "unit_rotations", "unit_offset", "container", "attachments",
                "rack_mass_kg", "ready", "source", "option", "parts_option", "stock_options", "parts", "geometry", "clears")


def _ready(S, st, fam, a):
    if a["in_memory"]:
        return []
    if a["mount"] == "group":
        if a["container"]:                                 # stock containers placed by a group: the stock value only
            o = next((o for o in st["options"] if o["id"] == a["option"]), None)
            return [{"store": fam["default"], "value": o["value"]}] if o else []
        return [{"store": v, "value": v + ("|" + a["group"] if a["group"] else "")} for v in fam["versions"]]
    c = S.stores.get(a["container"]) or {}
    mesh_name = (c.get("model") or {}).get("ResourcesMesh", "").lower()
    out = []
    for v in fam["versions"]:
        for cand in [c] + [b for b in S.base_racks if b is not c]:
            if (cand.get("model") or {}).get("ResourcesMesh", "").lower() == mesh_name and cand.get("round") == v \
                    and len(cand.get("attachments", [])) == len(a["attachments"]):
                out.append({"store": v, "value": cand["name"] + ("|" + a["group"] if a["group"] else "")})
                break
    return out


class TimeUp(Exception):
    """The per-aircraft deadline passed: the station results so far are in the stage file; the next run resumes from it."""


def _clear_versions(S, a, versions):
    """TASK_371: the versions whose geometry decides an arrangement's clears - the first one, as before; on an ALM rack the
    LONGEST store first (a GBU-12D or Mk 83 reaches the neighboring station where the Mk 82 does not)."""
    if a.get("mount") == "container" and (S.stores.get(a.get("container")) or {}).get("alm_rack") and len(versions) > 1:
        def length(v):
            g = S.lib.get(v)
            return -float(np.ptp(g["tris"][:, :, 2])) if g is not None else 0.0
        return sorted(versions, key=length)
    return versions


def solve_aircraft(models, lib, ac, sheet, stores, base_racks, stage=None, sig=None, deadline=None):
    """-> {station id: [{family, cap, stepper, counts: [entry]}]} and stats.  TASK_366: with `stage` (a pickle path) and `deadline`, the
    per-station-family results are saved when the deadline passes (TimeUp) and reused by the next run with the same signature, so an
    aircraft that needs longer than one run (rcaf_cf-18 with CHART_NEW_FAMILY=game) completes over several runs."""
    import pickle
    S = Solver(models, lib, ac, sheet, stores, base_racks)
    results = {}
    if stage and os.path.isfile(stage):
        try:
            with open(stage, "rb") as fh:
                saved = pickle.load(fh)
            if saved.get("sig") == sig:
                results = saved["results"]
                S.research_report, S.chart_report = saved["research_report"], saved["chart_report"]
        except Exception:
            results = {}
    pair_i = 0
    if stage and os.path.isfile(stage) and results:
        try:
            S.pmemo = saved.get("pmemo") or {}
            pair_i = saved.get("pair_i", 0)
        except Exception:
            pass

    def checkpoint(what, i=0):
        if deadline is not None and stage and time.time() > deadline:
            with open(stage + ".tmp", "wb") as fh:
                pickle.dump({"sig": sig, "results": results, "research_report": S.research_report, "chart_report": S.chart_report,
                             "pmemo": S.pmemo, "pair_i": i}, fh)
            os.replace(stage + ".tmp", stage)
            raise TimeUp(what)
    order = sorted((st for st in sheet["stations"] if st["kind"] != "buoy"), key=lambda st: (st["side"] == "R", st["order"]))
    for st in order:
        for fam in st["families"]:
            if (st["id"], fam["family"]) in results:
                continue
            checkpoint("%d station families done" % len(results))
            mf = results.get((st["pair"], fam["family"])) if (st["side"] == "R" and st["pair"] and fam["stepper"]) else None
            results[(st["id"], fam["family"])] = S.solve(st, fam, mf)
    default_visible = {r["name"] for r in sheet["parts"]} - S.default_hidden
    # clears: stock options of other stations, then derived arrangements of other stations
    flat = []
    for (sid, fid), ents in results.items():
        fam = next(f for f in S.by_id[sid]["families"] if f["family"] == fid)
        for e in ents:
            a = e["_arr"]
            if e.get("_clears_done"):                       # TASK_366: done in an earlier (staged) run
                if a["source"] != "stock" and not S.by_id[sid]["bay"] and S.parts:
                    flat.append((sid, fid, e, fam))
                continue
            checkpoint("clears of stock options")
            if a["source"] == "stock" and a["option"]:
                pairs = sorted({(c["b"], c["b_option"]) if c["a"] == sid else (c["a"], c["a_option"]) for c in sheet["conflicts"]
                                if c["kind"] == "overlap" and ((c["a"], c["a_option"]) == (sid, a["option"]) or
                                                               (c["b"], c["b_option"]) == (sid, a["option"]))})
            else:
                pairs = S.clears(sid, a, _clear_versions(S, a, e["versions_checked"] or [fam["default"]]))
                if S.strict_entry(sid, a):                  # TASK_375: exact clears (Su-24 side fuselage points' MBD3-U6-68)
                    pairs = sorted(set(pairs) | set(S.strict_clears(sid, a, e["versions_checked"] or [fam["default"]])))
            e["clears"] = [{"station": t, "option": o, "family": "", "count": 0} for t, o in pairs]
            hidden = S.hidden_for(sid, a)
            e["parts"] = sorted(r["name"] for r in sheet["parts"] if r["name"] not in hidden and r["name"] not in default_visible)
            ad = e.get("adapter")
            if ad is not None:
                ad["clears"] = [{"station": t, "option": o, "family": "", "count": 0}
                                for t, o in S.clears(sid, ad["_arr"], e["versions_checked"] or [fam["default"]])]
                h2 = S.hidden_for(sid, ad["_arr"])
                ad["parts"] = sorted(r["name"] for r in sheet["parts"] if r["name"] not in h2 and r["name"] not in default_visible)
            e["_clears_done"] = True
            if a["source"] != "stock" and not S.by_id[sid]["bay"] and S.parts:
                flat.append((sid, fid, e, fam))
    from .check import pair_distance, HIT_DEPTH
    insts, eboxes = {}, {}
    for sid, fid, e, fam in flat:
        insts[id(e)] = S.instances(sid, e["_arr"], _clear_versions(S, e["_arr"], e["versions_checked"] or [fam["default"]])[0])
        ii = insts[id(e)]
        eboxes[id(e)] = (np.min([i["box"][0] for i in ii], axis=0), np.max([i["box"][1] for i in ii], axis=0)) if ii else None
    for i in range(pair_i, len(flat)):
        checkpoint("pairs from %d of %d" % (i, len(flat)), i)
        for j in range(i + 1, len(flat)):
            (sa, fa, ea, _), (sb, fb, eb, _) = flat[i], flat[j]
            ba, bb = eboxes[id(ea)], eboxes[id(eb)]
            if sa == sb or ba is None or bb is None or (ba[0] > bb[1] + 0.07).any() or (bb[0] > ba[1] + 0.07).any():
                continue
            hit = False
            for ia in insts[id(ea)]:
                for ib in insts[id(eb)]:
                    if (ia["box"][0] > ib["box"][1] + 0.07).any() or (ib["box"][0] > ia["box"][1] + 0.07).any():
                        continue
                    pk = (ia["key"], ib["key"])
                    if pk not in S.pmemo:
                        S.pmemo[pk] = pair_distance(ia, ib, S.margin, S.rng)
                    pr = S.pmemo[pk]
                    if pr and pr[0] == "overlap" and pr[2] >= HIT_DEPTH:
                        hit = True
                        break
                if hit:
                    break
            if not hit and (S.strict_entry(sa, ea["_arr"]) or S.strict_entry(sb, eb["_arr"])):
                # TASK_375: a station entry's ALM rack (strict_entry) - exact triangle test, every version of both loads
                va = ea["versions_checked"] or [flat[i][3]["default"]]
                vb = eb["versions_checked"] or [flat[j][3]["default"]]
                hit = S._tri_hit(S._all_insts(sa, ea["_arr"], va), S._all_insts(sb, eb["_arr"], vb))
            if hit:
                ea["clears"].append({"station": sb, "option": "", "family": fb, "count": eb["count"]})
                eb["clears"].append({"station": sa, "option": "", "family": fa, "count": ea["count"]})
    out, stats = {}, {"families": 0, "stepper_families": 0, "entries": 0, "derived": 0, "not_offered": 0, "failed": []}
    for st in sheet["stations"]:
        rows = []
        for fam in st["families"]:
            ents = results.get((st["id"], fam["family"]), [])
            stats["families"] += 1
            stats["stepper_families"] += 1 if fam["stepper"] else 0
            fmt = []
            for e in ents:
                a = e["_arr"]
                m = a["_member"]
                g = e["geometry"]
                ent = dict(a)
                ent.update(count=e["count"], offered=e["offered"], system=m["system"], station=m["station"],
                           ready=_ready(S, st, fam, a), stock_options=e["stock_options"], parts=e["parts"],
                           geometry={"status": g["status"], "airframe": g["airframe"], "gear_m": g["gear_m"], "gap_m": g["gap_m"],
                                     "self_m": g["self_m"], "tried": g["tried"], "failed": g["failed"]},
                           clears=e["clears"])
                row = {k: ent[k] for k in ENTRY_FIELDS}
                if g.get("ground_m") is not None:                        # TASK_371: ALM rack + rounds above the ground plane
                    row["geometry"]["ground_m"] = g["ground_m"]
                for k in ("over_max_kg", "stock_over_max_kg"):          # TASK_359 research weight limits
                    if e.get(k):
                        row[k] = e[k]
                if a.get("rack_positions"):                              # TASK_359: n stores on rack positions (racks.merge)
                    row["rack_positions"] = list(a["rack_positions"])
                if a.get("container_place"):                             # TASK_370b: ALM rack raised to its pylon (FORMAT.md 3g)
                    row["container_place"] = list(a["container_place"])
                if a.get("rack_fuel_kg"):                                # TASK_370b: the RPK-10's tank fuel
                    row["rack_fuel_kg"] = a["rack_fuel_kg"]
                if a.get("parts_hide"):                                  # TASK_370b: the stock option's carriage parts an ALM rack replaces
                    row["parts_hide"] = list(a["parts_hide"])
                if a.get("unit_positions_by_store"):                     # TASK_373: per-store attachment on an ALM pylon (FORMAT.md 3j)
                    row["unit_positions_by_store"] = {k: [list(p) for p in v] for k, v in sorted(a["unit_positions_by_store"].items())}
                if g.get("rack_store_m") is not None:
                    row["geometry"]["rack_store_m"] = g["rack_store_m"]
                ad = e.get("adapter")
                if ad is not None:
                    a2, g2 = ad["_arr"], ad["geometry"]
                    x = dict(a2)
                    x.update(count=e["count"], offered=ad["offered"], system=a2["_member"]["system"], station=a2["_member"]["station"],
                             ready=_ready(S, st, fam, a2), stock_options=[], parts=ad["parts"], clears=ad["clears"],
                             geometry={"status": g2["status"], "airframe": g2["airframe"], "gear_m": g2["gear_m"], "gap_m": g2["gap_m"],
                                       "self_m": g2["self_m"], "tried": 1, "failed": []})
                    row["adapter"] = dict({k: x[k] for k in ENTRY_FIELDS}, when=list(ad["when"]))
                fmt.append(row)
                stats["entries"] += 1
                if a["source"] != "stock":
                    stats["derived"] += 1
                if not e["offered"]:
                    stats["not_offered"] += 1
                    stats["failed"].append({"station": st["id"], "family": fam["family"], "count": e["count"],
                                            "status": g["status"], "tried": g["tried"]})
            rows.append({"family": fam["family"], "cap": fam["cap"], "stepper": fam["stepper"], "counts": fmt})
        out[st["id"]] = rows
    stats["rack_research"] = S.research_report                # TASK_359: tolerance passes, stock loads over a cap, dropped
    for st in sheet["stations"]:                               # TASK_366: chart rows that name no family of their station
        c = S.charts.get(st["id"])
        if c is None:
            continue
        for r in c["cleared"]:
            if r["usable"] and not any(charts.matches(r, f["family"]) for f in st["families"]):
                S.chart_report["unmatched"].append({"station": st["id"], "family": r["family"], "store": r["store"], "kind": r["kind"],
                                                    "count": r["count"]})
    if S.charts and any(S.charts.values()):
        stats["charts"] = S.chart_report
    return out, stats


def load(name):
    p = os.path.join(config.BUILD, "counts", name + ".json")
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    return None


def run(only=None, budget=140, fresh=False, verbose=True):
    t0 = time.time()
    aircraft, stores = scan.load()
    out = os.path.join(config.BUILD, "counts")
    os.makedirs(out, exist_ok=True)
    models = mesh.Models(layers_mod.open_layers())
    lib = geo.StoreLibrary(models, stores, config.SAMPLE_M)
    racks = base_rack_records(stores)
    done = left = 0
    with charts.frozen():     # one check of the chart folder for the whole loop (it writes no chart file)
        for ac in aircraft:
            if only and ac["name"] not in only:
                continue
            sp = scan.step_sheet_path(ac["name"])          # TASK_358: an unarmed sheet as build merged into
            if not os.path.isfile(sp):
                continue
            with open(sp, encoding="utf-8") as fh:
                sheet = json.load(fh)
            if not any(s.get("families") for s in sheet["stations"]):
                continue
            sig = signature(ac, sheet, stores, racks)
            fp = os.path.join(out, ac["name"] + ".json")
            if not fresh and os.path.isfile(fp):
                with open(fp, encoding="utf-8") as fh:
                    if json.load(fh).get("signature") == sig:
                        continue
            if time.time() - t0 > budget:
                left += 1
                continue
            stage = os.path.join(out, ac["name"] + ".stage.pkl")
            try:
                tables, stats = solve_aircraft(models, lib, ac, sheet, stores, racks, stage=stage, sig=sig,
                                               deadline=t0 + max(budget, 30) + 35)
                res = {"aircraft": ac["name"], "version": VERSION, "signature": sig, "stations": tables, "stats": stats, "error": ""}
                if os.path.isfile(stage):
                    os.remove(stage)
            except TimeUp:
                left += 1
                if verbose:
                    print("  %-28s staged (resumes next run)" % ac["name"])
                continue
            except MemoryError:
                raise
            except Exception as e:
                import traceback
                res = {"aircraft": ac["name"], "version": VERSION, "signature": sig, "stations": {}, "stats": {},
                       "error": "%r %s" % (e, traceback.format_exc()[-600:])}
            scan.dump(fp, res)
            done += 1
            if verbose:
                st = res["stats"]
                print("  %-28s %s" % (ac["name"], ("entries %d derived %d not offered %d (%.1f s)" % (
                    st["entries"], st["derived"], st["not_offered"], time.time() - t0)) if st else res["error"][:200]))
    if verbose:
        print("counts: %d aircraft computed, %d left" % (done, left))
        if left == 0:
            print("counts complete - run `python3 -m alm2 build` to merge them into the sheets")
    return 0 if left == 0 else 3


# ------------------------------------------------------------------ looking at a count table
def draw(name, sid, family, out=None):
    """Every count of one station x family: view from behind (top row) and from the left (bottom row), the
    airframe with the parts the rules show for that arrangement, stores in white.
    python3 -m alm2 counts --draw usn_a-6e:W1S1:mk-82 -> build/report/counts/<aircraft>_<station>_<family>.png"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    from .strip import _shade
    aircraft, stores = scan.load()
    ac = next(a for a in aircraft if a["name"] == name)
    with open(os.path.join(config.BUILD, "stations", name + ".json"), encoding="utf-8") as fh:
        sheet = json.load(fh)
    models = mesh.Models(layers_mod.open_layers())
    lib = geo.StoreLibrary(models, stores, config.SAMPLE_M)
    S = Solver(models, lib, ac, sheet, stores, base_rack_records(stores))
    st = S.by_id[sid]
    fam = next(f for f in st["families"] if f["family"] == family)
    ents = fam["counts"]
    p0 = np.asarray(st["pos_m"], float)
    fig = plt.figure(figsize=(2.3 * max(1, len(ents)), 4.6), dpi=100, facecolor="#2B2D31")
    for i, e in enumerate(ents):
        arr = dict(e, _member={"system": e["system"], "station": e["station"]})
        if e["mount"] == "container" and e["group"]:
            w, _ = _station(ac, e["system"], e["station"])
            arr = place_by_group(arr, w, e["group"])
        hidden = S.hidden_for(sid, arr)
        items = []
        for p in S.parts:
            if p["cls"] == "gear" or (p["optional"] and p["name"] in hidden):
                continue
            t = p["tris"]
            keep = (np.abs(t.mean(axis=1) - p0) < np.array([1.6, 1.6, 3.5])).all(axis=1)
            items.append((t[keep], (0.60, 0.62, 0.65) if not p["optional"] else (0.75, 0.66, 0.45)))
        for inst in S.instances(sid, arr, fam["default"]):
            for pc in inst["pieces"]:
                items.append((pc["tris"], (0.95, 0.95, 0.92)))
        for row, (h, v, d, flip) in enumerate(((0, 1, 2, False), (2, 1, 0, True))):
            ax = fig.add_axes([i / len(ents) + 0.005, 0.5 - row * 0.47, 1 / len(ents) - 0.01, 0.42])
            ax.set_facecolor("#222326")
            P, C, D = [], [], []
            for t, col in items:
                if not len(t):
                    continue
                q = t[:, :, [h, v]].astype(np.float64)
                if flip:
                    q[:, :, 0] *= -1
                P.append(q)
                C.append(_shade(t.astype(np.float64), col))
                D.append(-t[:, :, d].mean(axis=1) if not flip else t[:, :, d].mean(axis=1))
            if P:
                P, C, D = np.concatenate(P), np.concatenate(C), np.concatenate(D)
                o = np.argsort(D)
                ax.add_collection(PolyCollection(P[o], facecolors=C[o], edgecolors=C[o], linewidths=0.2))
            cx = p0[0] if not flip else -p0[2]
            ax.set_xlim(cx - (1.2 if not flip else 2.6), cx + (1.2 if not flip else 2.6))
            ax.set_ylim(p0[1] - 1.3, p0[1] + 0.5)
            ax.set_aspect("equal")
            ax.axis("off")
        g = e["geometry"]
        fig.text(i / len(ents) + 0.01, 0.97, "x%d  %s %s" % (e["count"], e["rack_label"] or "no rack", "(own)" if e["rack_own"] else ""),
                 color="#FFFFFF", fontsize=9, va="top")
        fig.text(i / len(ents) + 0.01, 0.925, "%s · %s%s" % (e["source"], g["status"], "" if e["offered"] else " · NOT OFFERED"),
                 color="#D5A876" if e["source"] != "stock" else "#9EA1A6", fontsize=7, va="top")
    out = out or os.path.join(config.BUILD, "report", "counts", "%s_%s_%s.png" % (name, sid, family.replace(":", "_")))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig.savefig(out, facecolor="#2B2D31")
    plt.close(fig)
    return out
