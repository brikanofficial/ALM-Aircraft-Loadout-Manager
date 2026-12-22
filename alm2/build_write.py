"""build_write: the build-wide report dicts, sheet checking and writing (split out of build.py, Task 5)."""
import hashlib
import json
import os

from . import config
from . import overlays as overlays_mod
from . import scan
from . import split as split_mod


def stations_hash(ac, stations):
    """16 hex digits over what a saved custom loadout depends on: every hardpoint station of the aircraft file
    (system, index, position, rotation, parent), its position groups and the sheet's station / option ids and values."""
    hp = [[w["index"], [[s["index"], [round(float(c), 6) for c in s["position"]], [round(float(c), 4) for c in s["rotation"]],
                         s.get("parent", "")] for s in w["stations"]],
           sorted([g["name"].lower(), g["raw_positions"], g["raw_rotations"], g["raw_offset"]] for g in w["groups"])]
          for w in overlays_mod.hash_systems(ac) if w["hardpoint"]]   # TASK_367: + overlay stations
    sh = [[st["id"], [[m["system"], m["station"]] for m in st["members"]], [[o["id"], o["value"]] for o in st["options"]]]
          for st in stations]
    return hashlib.sha1(json.dumps([hp, sh], sort_keys=True).encode("utf-8")).hexdigest()[:16]


NOT_MEASURED = -999.0
sheet_reports = {}          # aircraft -> parts validation of the last build (read by report)
mirror_reports = {}         # aircraft -> mirror completion of the last build (TASK_350; build/mirror_completion.json)
bay_reports = {}            # aircraft -> bay clash summary of the last build (TASK_354; build/bay_check.json)
merge_sheets = {}           # aircraft -> its sheet before apply_unarmed (TASK_358) / racks.merge (TASK_352); build/stations_merge/
special_sheets = {}         # aircraft -> its sheet before special_stores (3.7.20); build/stations_special/
rack_reports = {}           # aircraft -> racks.merge report (TASK_352)
part_reports = {}           # aircraft -> part stores applied / left as they are and why (3.7.19; build/part_stores.json)
launcher_reports = {}       # aircraft -> launcher stations folded / left as they are and why (3.7.19; build/launcher_stations.json)
added_reports = {}          # aircraft -> options rule D added / rows left and why (3.7.20c; build/added_options.json)


def apply_check(sheet, check):
    """Fold geometry results (build/check/<aircraft>.json) into a sheet, without nulls."""
    known = {(s["id"], o["id"]) for s in sheet["stations"] for o in s["options"]}

    def num(v):
        return NOT_MEASURED if v is None else v

    sheet["conflicts"] = [
        {"a": c["a"], "a_option": c["a_option"], "b": c["b"], "b_option": c["b_option"], "kind": c["kind"],
         "distance_m": c["distance_m"], "depth_m": c["depth_m"], "in_stock": c["in_stock"],
         "a_store": c.get("a_store", ""), "b_store": c.get("b_store", ""),
         "enforce": c["enforce"], "override": c.get("override", "")}
        for c in check.get("conflicts", [])
        if (c["a"], c["a_option"]) in known and (c["b"], c["b_option"]) in known]
    sheet["geometry"] = {"checked": True, "margin_m": check.get("margin_m", 0.0), "airframe": [
        {"station": a["station"], "option": a["option"], "store": a.get("store", ""), "status": a["status"],
         "clearance_m": num(a["clearance_m"]), "depth_m": a["depth_m"], "gap_m": num(a["gap_m"]),
         "direction": a["direction"], "carrier_part": a.get("carrier_part", ""), "gear_m": num(a["gear_m"]),
         "ground_m": num(a["ground_m"]), "group_m": num(a["group_m"]), "context": a["context"],
         "instances": a["instances"], "override": a.get("override", "")}
        for a in check.get("airframe", []) if (a["station"], a["option"]) in known]}


def write_sheet(sheet, folder=None):
    folder = folder or os.path.join(config.BUILD, "stations")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, sheet["aircraft"] + ".json")
    text = json.dumps(sheet, indent=1, ensure_ascii=False) + "\n"
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    os.replace(tmp, path)
    return path


def _split_into_sheet(sheet, facts, parts_report):
    """parts[].split (the plugin's run-time split, mesh-local islands per LOD), parts_check.split and the island blocks."""
    name = split_mod.spec(sheet["aircraft"])[0]
    part = next((p for p in sheet["parts"] if p["name"] == name), None)
    rec = (facts or {}).get("split_mesh")
    by_member = {"%d.%d" % (m["system"], m["station"]): st["id"] for st in sheet["stations"] for m in st["members"]}
    if part is not None and rec and not rec.get("error") and rec.get("lods"):
        part["split"] = {
            "by": "island", "mesh": rec["mesh"], "resource": rec["resource"], "readable": rec["readable"], "donor": rec["donor"],
            "weld": split_mod.WELD_UNITS,
            "lods": [{"lod": l["lod"], "mesh": l["mesh"], "triangles": l["triangles"],
                      "islands": [dict(i, member=i["station"], station=by_member.get(i["station"], "")) for i in l["islands"]]}
                     for l in rec["lods"]],
        }
    elif part is not None and facts:
        sheet["notes"].append({"kind": "split_not_applied", "station": "", "loadout": "",
                               "detail": "%s: %s" % (name, (rec or {}).get("error") or "no parts geometry (run `python3 -m alm2 parts`)")})
    rep = (parts_report or {}).get("split")
    added = split_mod.add_blocks(sheet, facts) if facts else []
    if rep is not None:
        sheet["parts_check"]["split"] = {
            "part": name,
            "islands": [dict(i, station=by_member.get(i["station"], ""), member=i["station"]) for i in rep["islands"]],
            "own_stores_carried": not rep["not_carried"], "not_carried": rep["not_carried"],
            "blocks": [dict(b, island=by_member.get(b["island"], "")) for b in rep["blocks"]],
            "conflict_rows": len(added),
        }


def _side_split_into_sheet(sheet, facts, parts_report):
    """parts[].split of the side-split parts (`by` "side": per LOD the two halves with the stations that show each, FORMAT 5) and
    parts_check.split_sides (every store that hangs on the part hangs on its own side's half).  TASK_353: automatic - the parts facts
    measure every clean two-sided optional part per half; such a part whose shown_when names stations of both wings is split when
    its rule is mode shown_when / default hidden, its stores hang on their own side's half only, its mesh record splits in every LOD
    and the mesh is readable at run time (or has a donor).  Otherwise it stays whole with a `split_not_applied` note (the reason).
    TASK_356: a base-game mesh that is not CPU-readable and has no donor no longer stops the split: its record gets `readable` false
    and `gpu_readback` true (the plugin rebuilds a readable copy from the GPU buffers).  The check and the contacts keep treating
    such a part as whole (split.sheet_side_parts leaves it out): if the read-back fails in game the part stays whole, and a whole
    part covers every half the plugin can show."""
    recs = {r["part"]: r for r in (facts or {}).get("side_split_mesh") or []}
    infos = {r["part"]: r for r in (facts or {}).get("side_split") or []}
    reps = {r["part"]: r for r in ((parts_report or {}).get("side_split") or [])}
    out = []
    for part in sheet["parts"]:
        name = part["name"]
        if name not in infos or part.get("split"):
            continue
        if split_mod.wing_sides(part, sheet["stations"]) != {"L", "R"}:
            continue                               # not shown by both wings: the whole part follows its rule
        inf, rec, rp = infos[name], recs.get(name), reps.get(name)
        reason = ""
        if inf.get("error"):
            reason = inf["error"]
        elif part["mode"] != "shown_when" or part["default"] != "hidden":
            reason = "rule mode %s / default %s: the part is visible without a store that shows it" % (part["mode"], part["default"])
        elif rec is None or rec.get("error") or not rec.get("lods"):
            reason = (rec or {}).get("error") or "no mesh record"
        elif rp is None or rp.get("error"):
            reason = (rp or {}).get("error") or "no parts check"
        else:
            nc = ["%s=%s" % (x["station"], x["option"]) for sd in rp["sides"] for x in sd["not_carried"]]
            ot = ["%s=%s" % (x["station"], x["option"]) for sd in rp["sides"] for x in sd["other_side_touching"]]
            if nc:
                reason = "store(s) on the part not carried by their own side's half: " + ", ".join(nc[:6])
            elif ot:
                reason = "store(s) touching the other side's half: " + ", ".join(ot[:6])
        if reason:
            sheet["notes"].append({"kind": "split_not_applied", "station": "", "loadout": "", "detail": "%s: %s" % (name, reason)})
            continue
        sts = split_mod.side_stations(part, sheet["stations"])
        part["split"] = {
            "by": "side", "mesh": rec["mesh"], "resource": rec["resource"], "readable": rec["readable"], "donor": rec["donor"],
            "weld": split_mod.WELD_UNITS,
            "lods": [{"lod": l["lod"], "mesh": l["mesh"], "triangles": l["triangles"],
                      "halves": [dict({"side": h["side"], "stations": sts[h["side"]], "centre": h["centre"], "size": h["size"],
                                       "triangles": h["triangles"], "pieces": h["pieces"]},
                                      **{k: h[k] for k in ("beam_pieces", "pylon_bottom") if k in h}) for h in l["halves"]]}
                     for l in rec["lods"]],
        }
        if rec.get("beam"):
            part["split"]["beam"] = dict(rec["beam"])      # FORMAT.md 3n: the stock beam a rack of beam_swaps.json replaces
        if rec["readable"] is False and not rec.get("donor"):
            # TASK_356: no CPU copy and no donor - the plugin reads the mesh back from the graphics card (optional field)
            part["split"]["gpu_readback"] = True
        out.append({"part": name, "sides": [{"side": x["side"], "stations": x["stations"],
                                             "own_stores_carried": not x["not_carried"], "not_carried": x["not_carried"],
                                             "other_side_touching": x["other_side_touching"]} for x in rp.get("sides", [])]})
    if out:
        sheet["parts_check"]["split_sides"] = out


def load_check(name):
    p = os.path.join(config.BUILD, "check", name + ".json")
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    return None


def write_buildwide(parts, out_dir=None):
    """The build-wide files from the partial results of one or several `run(partial=...)` calls (a full run passes its own
    accumulators as the only part).  Parts are merged in scan order (their `order`), so the files do not depend on the order given."""
    out_dir = out_dir or config.BUILD
    parts = sorted(parts, key=lambda p: p.get("order", 0))
    index, fams = [], None
    reps = {k: {} for k in ("sheet_reports", "mirror_reports", "bay_reports", "part_reports", "launcher_reports", "added_reports")}
    for p in parts:
        index += p["index"]
        if fams is None:
            fams = p["families"]
        elif fams != p["families"]:
            raise ValueError("the parts disagree on the family table")
        for k in reps:
            reps[k].update(p.get(k, {}))
    sheet_reports_, mirror_reports_, bay_reports_ = reps["sheet_reports"], reps["mirror_reports"], reps["bay_reports"]
    scan.dump(os.path.join(out_dir, "stations_index.json"), index)
    scan.dump(os.path.join(out_dir, "parts_validation.json"), {k: sheet_reports_[k] for k in sorted(sheet_reports_)})
    scan.dump(os.path.join(out_dir, "mirror_completion.json"),
              {k: mirror_reports_[k] for k in sorted(mirror_reports_) if mirror_reports_[k]["added"] or mirror_reports_[k]["skipped"]})
    scan.dump(os.path.join(out_dir, "families.json"), fams)
    scan.dump(os.path.join(out_dir, "bay_check.json"), {k: bay_reports_[k] for k in sorted(bay_reports_) if bay_reports_[k]})
    scan.dump(os.path.join(out_dir, "part_stores.json"), {k: reps["part_reports"][k] for k in sorted(reps["part_reports"])})
    scan.dump(os.path.join(out_dir, "launcher_stations.json"), {k: reps["launcher_reports"][k] for k in sorted(reps["launcher_reports"])})
    scan.dump(os.path.join(out_dir, "added_options.json"), {k: reps["added_reports"][k] for k in sorted(reps["added_reports"])})
