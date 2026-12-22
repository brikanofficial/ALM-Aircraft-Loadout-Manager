"""build_notes: count merging, clear pruning and the research notes put on a sheet (split out of build.py, Task 5)."""
import json

from . import carriage as carriage_mod
from . import charts
from . import counts as counts_mod
from . import rackrules
from .build_special import sheet_override
from .build_write import merge_sheets


def _counts_missing(sheet):
    if any(f["stepper"] for st in sheet["stations"] for f in st["families"]):
        sheet["notes"].append({"kind": "counts_not_computed", "station": "", "loadout": "",
                               "detail": "run `python3 -m alm2 counts` (then build) to get the count tables"})


def apply_counts(sheet, ac, stores, res):
    """Fold build/counts/<aircraft>.json into the station families (only when computed for this sheet)."""
    sig = counts_mod.signature(ac, sheet, stores, counts_mod.base_rack_records(stores))
    if res.get("signature") != sig or res.get("error"):
        sheet["notes"].append({"kind": "counts_stale", "station": "", "loadout": "",
                               "detail": res.get("error", "")[:200] or "build/counts/%s.json was computed for other data; "
                               "run `python3 -m alm2 counts` again" % sheet["aircraft"]})
        return
    for st in sheet["stations"]:
        rows = {r["family"]: r for r in res["stations"].get(st["id"], [])}
        for f in st["families"]:
            r = rows.get(f["family"])
            if r:
                f["counts"] = r["counts"]
                for e in f["counts"]:                       # TASK_352 (FORMAT 3d): pylon / TER / MER / rack / bay
                    e["carriage"] = carriage_mod.label(e, st["bay"])
                    if e.get("adapter"):
                        e["adapter"]["carriage"] = "adapter"


def prune_dead_clears(sheet):
    """TASK_359: a count entry's clears that name another station's count entry which is not offered (no arrangement passed the
    checks, or contacts / research took it out) can never act: dropped, so every clear the plugin reads resolves.  -> dropped"""
    off = {(st["id"], f["family"], e["count"]) for st in sheet["stations"] for f in st.get("families", []) for e in f.get("counts", [])
           if e.get("offered", True)}
    n = 0
    for st in sheet["stations"]:
        for f in st.get("families", []):
            for e in f.get("counts", []):
                for ent in [e] + ([e["adapter"]] if e.get("adapter") else []):
                    keep = [c for c in ent.get("clears", []) if not c.get("family") or (c["station"], c["family"], c["count"]) in off]
                    n += len(ent.get("clears", [])) - len(keep)
                    ent["clears"] = keep
    return n


def rack_research_note(sheet, ac, stores, rack_positions=False, counts=None):
    """TASK_359: a sheet with multiple bomb racks whose aircraft research/rack_research.json does not cover (or with no research
    file) follows stock for racks, the single-store rule and weight limits: note `rack_research_missing`.  With research, report-only
    notes: `stock_over_max_kg` (a stock option heavier than the pylon's researched limit: offered as the game defines it),
    `rack_cap_tolerance` (a generated load that passes the limit only thanks to the 5 % tolerance)."""
    if sheet_override(ac["name"], "unarmed"):
        return
    by_id = {st["id"]: st for st in sheet["stations"]}
    stt = rackrules.status(ac["name"])
    if stt == "ok":
        tol = 1.0 + rackrules.TOLERANCE
        for st in sheet["stations"]:
            rr = rackrules.rule(ac["name"], st, sheet["stations"])
            mk = rackrules.max_kg(rr)
            cap = charts.capacity(charts.station(ac["name"], st, sheet["stations"]), st, by_id.get(st["pair"]), rr)
            if cap is not None:
                mk = cap["C"]                                   # TASK_366: a charted station's capacity replaces the pylon rating
            if not mk:
                continue
            for o in st["options"][1:]:
                m = max([float(v.get("mass_kg") or 0.0) for v in o["variants"] if v.get("store")] or [0.0])   # the option's whole load
                if m > mk + 1e-6:
                    sheet["notes"].append({"kind": "stock_over_max_kg", "station": st["id"], "loadout": "",
                                           "detail": "%s: %.0f kg against the researched %.0f kg pylon limit%s (stock: offered as the "
                                                     "game defines it)" % (o["id"], m, mk, " - within the 5 % tolerance" if m <= mk * tol else "")})
        rr = ((counts or {}).get("stats") or {}).get("rack_research") or {}
        masses = {v["store"]: float(v.get("unit_mass_kg") or 0.0) for f in sheet.get("families", []) for v in f["versions"]}
        for x in rr.get("stock_over", []):
            msk = x.get("max_store_kg")
            heavy = [v for v in x["versions"] if msk and masses.get(v, 0.0) > msk + 1e-6]
            if heavy:
                sheet["notes"].append({"kind": "stock_over_max_kg", "station": x["station"], "loadout": "",
                                       "detail": "%s x%d: %s %.0f kg each on a rack whose stations the research rates %.0f kg (a count stock "
                                                 "carries: offered as the game defines it)" % (x["family"], x["count"], ", ".join(heavy),
                                                                                              max(masses.get(v, 0.0) for v in heavy), msk)})
        for x in rr.get("tolerance", []):
            lim = rackrules.limit_text(x.get("max_kg"), x.get("max_store_kg"))
            sheet["notes"].append({"kind": "rack_cap_tolerance", "station": x["station"], "loadout": "",
                                   "detail": "%s x%d (%s) passes the researched %s only with the 5 %% tolerance"
                                             % (x["family"], x["count"], ", ".join(x["versions"]), lim)})
        return
    if stt == "excluded":
        return
    racked = rack_positions or any(rackrules.station_racks(ac, st, by_id.get(st["pair"]), stores) for st in sheet["stations"])
    if not racked:
        return
    sheet["notes"].append({"kind": "rack_research_missing", "station": "", "loadout": "",
                           "detail": ("research/rack_research.json is not there" if stt == "missing" else
                                      "research/rack_research.json has no entry for this aircraft")
                           + ": the racks offered, one store's carriage and the pylon weight limits follow stock (every bomb at "
                             "every count its pylon's racks hold, subject to the clash checks)"})


def prune_chart_families(sheet, ac):
    """TASK_366: a chart-added station family (no stock options) whose count table offers nothing - no arrangement passed the geometry /
    clash / contacts checks - is not published (the player would see a store that cannot be loaded; `chart_not_drawn` keeps the record).
    The resumable steps keep measuring the unpruned sheet (build/stations_merge, scan.step_sheet_path), so their signatures stay valid.
    Only with merged count tables.  -> number of families removed"""
    if any(n["kind"] in ("counts_stale", "counts_not_computed") for n in sheet["notes"]):
        return 0
    # TASK_371 (plugin FORMAT_REQUESTS 9): a clearance-dated alias "<family>~<year>" is published only with the counts the plain
    # family of the same station does not offer (AV-8B+: the plain family is the TER positions' stock, the alias repeated it from
    # 1993; Su-24M fab-250~1983 repeated the rack-capacity counts) - nothing left: no alias
    dup = []
    for st in sheet["stations"]:
        fams = {f["family"]: f for f in st.get("families", [])}
        for f in st.get("families", []):
            if "~" not in f["family"] or f.get("options"):
                continue
            plain = fams.get(charts.base_family(f["family"]))
            if plain is None:
                continue
            have = {e["count"] for e in plain.get("counts", []) if e.get("offered", True)}
            for e in f.get("counts", []):
                if e["count"] in have:
                    dup.append((st["id"], f["family"], e["count"]))
    dead = {(st["id"], f["family"]) for st in sheet["stations"] for f in st.get("families", [])
            if not f.get("options") and not any(e.get("offered", True) and (st["id"], f["family"], e["count"]) not in set(dup)
                                                for e in f.get("counts", []))}
    if not dead and not dup:
        return 0
    if ac["name"] not in merge_sheets:
        merge_sheets[ac["name"]] = json.loads(json.dumps(sheet))     # the steps measure this one (scan.step_sheet_path)
    if dup:
        dset = set(dup)
        for st in sheet["stations"]:
            for f in st.get("families", []):
                f["counts"] = [e for e in f.get("counts", []) if (st["id"], f["family"], e["count"]) not in dset]
        for sid, fid in sorted({(a, b) for a, b, _ in dup}):
            left = [e["count"] for st in sheet["stations"] if st["id"] == sid for f in st["families"] if f["family"] == fid for e in f["counts"]
                    if e.get("offered", True)]
            sheet["notes"].append({"kind": "alias_counts_dropped", "station": sid, "loadout": "",
                                   "detail": "%s: x%s already offered by %s on this station - %s" % (
                                       fid, ",".join(str(c) for a, b, c in dup if (a, b) == (sid, fid)), charts.base_family(fid),
                                       ("alias keeps x" + ",".join(map(str, left))) if left else "alias not published")})
    for st in sheet["stations"]:
        st["families"] = [f for f in st.get("families", []) if (st["id"], f["family"]) not in dead]
    used = {f["family"] for st in sheet["stations"] for f in st.get("families", [])}
    sheet["families"] = [f for f in sheet["families"] if f["id"] in used or "~" not in f["id"] and any(
        o.get("family") == f["id"] for st in sheet["stations"] for o in st["options"][1:])]
    keep = []
    for n in sheet["notes"]:
        if n["kind"] == "chart_cleared_from" and any(n["station"] == sid and n["detail"].startswith(charts.base_family(fid) + " ")
                                                     for sid, fid in dead):
            continue
        keep.append(n)
    sheet["notes"] = keep
    return len(dead) + len(dup)


def chart_note(sheet, ac, counts=None):
    """TASK_366 report-only notes: `chart_not_drawn` - a certified / tested chart count of a station's family that the final sheet does
    not offer (the airframe has no such rack, or the geometry / clash / contacts checks fail; stepper families 1..chart count, others
    1..min(chart count, the stock count) where stock carries more than one); `chart_secondary` - a chart count above stock resting on a secondary source (sim manual, forum, derived split;
    CHART_SECONDARY=count); `chart_recorded` - a missile / rail count kept as a record
    (ALM carries one of that store on the station, or fewer than the chart: from the count tables)."""
    stations = sheet["stations"]
    for st in stations:
        sc = charts.station(ac["name"], st, stations)
        if sc is None:
            continue
        rr = rackrules.rule(ac["name"], st, stations)
        for f in st.get("families", []):
            p = charts.family_plan(sc, f["family"], rr)
            if p is None or not f.get("counts"):
                continue
            stock_n = max([o["family_count"] for o in st["options"][1:] if o["id"] in f["options"]] or [0])
            if p["source_kind"] == "secondary" and p["count"] > stock_n:   # CHART_SECONDARY=count: the count is offered, marked here
                sheet["notes"].append({"kind": "chart_secondary", "station": st["id"], "loadout": "",
                                       "detail": "%s x%d (chart, on %s) rests on a secondary source (%s); CHART_SECONDARY=record would keep it as a "
                                                 "record" % (f["family"], p["count"], p["rack"] or "the pylon", p["source"][:80])})
            top = p["count"]
            if not f["options"] and not f["stepper"]:
                top = 1                                         # CHART_NEW_FAMILY: a missile / pod family added here takes one
            elif not f["stepper"]:
                m = max([o["family_count"] for o in st["options"][1:] if o["id"] in f["options"]] or [0])
                if m <= 1:
                    continue
                top = min(top, m)
            ents = {e["count"]: e for e in f["counts"]}
            miss = [k for k in range(1, top + 1) if not (ents.get(k) or {}).get("offered")]
            if miss:
                why = sorted({ents[k]["geometry"]["status"] for k in miss if k in ents}) or []
                if any(k not in ents for k in miss):
                    why.append("no arrangement on the chart rack")
                sheet["notes"].append({"kind": "chart_not_drawn", "station": st["id"], "loadout": "",
                                       "detail": "%s x%s (chart: %d on %s): not drawn - %s" % (
                                           f["family"], ",".join(str(k) for k in miss), p["count"], p["rack"] or "the pylon", ", ".join(why))})
    for x in counts_mod.CLEARED.get(ac["name"], []):    # TASK_366 phase 4: the year a chart-added family is offered from
        if x.get("withheld"):
            sheet["notes"].append({"kind": "chart_withheld", "station": x["station"], "loadout": "",
                                   "detail": "%s: charted, clearance year unknown (default %d) - withheld (CLEARANCE_UNKNOWN=withhold)"
                                             % (x["family"], x["year"])})
        elif x.get("never"):
            sheet["notes"].append({"kind": "chart_never_cleared", "station": x["station"], "loadout": "",
                                   "detail": "%s: charted, but the clearance research says this airframe / operator was never cleared - not added"
                                             % x["family"]})
        elif x["alias"] != x["family"] or x["flag"]:
            sheet["notes"].append({"kind": "chart_cleared_from", "station": x["station"], "loadout": "",
                                   "detail": "%s offered from %d%s (%s%s; store from %d)" % (
                                       x["family"], x["year"], (" until %d" % x["until"]) if x.get("until") else "", x["basis"],
                                       ", cleared_from_unknown" if x["flag"] else "", x["store_year"])})
    for w in charts.withdrawn(ac["name"]):              # 3.7.13: research - the airframe never carried it: not offered in the Custom editor
        for st in sheet["stations"]:
            if w["stations"] and st["id"] not in w["stations"]:
                continue
            hit = False
            for f in st.get("families") or []:
                if charts.base_family(f["family"]) == w["family"]:
                    f["withdrawn"] = w["reason"]
                    hit = True
            for o in st["options"][1:]:
                if charts.base_family(o.get("family") or "") == w["family"]:
                    o["withdrawn"] = w["reason"]
                    hit = True
            if hit:
                sheet["notes"].append({"kind": "research_withdrawn", "station": st["id"], "loadout": "",
                                       "detail": "%s: not offered in the Custom editor - %s; stock presets still load it" % (w["family"], w["reason"])})
    ch = ((counts or {}).get("stats") or {}).get("charts") or {}
    for x in ch.get("recorded", []):
        sheet["notes"].append({"kind": "chart_recorded", "station": x["station"], "loadout": "",
                               "detail": "%s x%d (chart, on %s): recorded only - %s" % (x["family"], x["chart"], x["rack"] or "the pylon",
                                                                                        x["why"])})
