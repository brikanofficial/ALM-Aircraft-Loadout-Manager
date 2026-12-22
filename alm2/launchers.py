"""launchers: a launcher station is no station of its own (ALM 3.7.19, FORMAT.md section 15).

Some aircraft files carry a launcher or adapter as a store of its own: a container without rounds on an extra game station at
exactly the point of the station whose stores hang on it.  wp_taifun: `Station11=wp_aku-58|AKU58` at the point of Station5, loaded by
stock together with the AS-11 / AS-12 / AS-13 of Station5 and with nothing else.  As a sheet station of its own (a side slot under
its main) the launcher had to be picked by hand, and a missile picked without it hung in the air under the pylon.

Rule ("launcher station").  A sheet station L is the launcher station of a main station M when
  1. L is external (not a bay, not a buoy row), has one game station, and every option of it is a pure shape: a container without
     rounds that carries no sensor, weapon or supply system (scan store record), not date-based, loaded for every nation;
  2. that game station is at the point of a game station of M (SAME_SPOT_M in x, y and z, the same rotation) and M is the only
     external station there;
  3. stock loads L only together with M, and an option of M always with one option of L or never with any: the PAIRED options;
  4. a family of M is paired as a whole (every stock option of it, with the same launcher option) or not at all;
  5. the mirror station of L, when it has one, is a launcher station too.
3.7.20 (rule B'): a station that meets 1 but is NOT at a station's point (the MiG-23 / MiG-27 `wp_ua` adapter, 0.26 - 0.53 m from
the tank station it belongs to) is folded too when exactly ONE external station lies within NEAR_FOLD_M (straight distance) of its
game station: that one is its main; 3 - 5 as above.
A station that fails 3 - 5, or has several stations within NEAR_FOLD_M, is left as it is and listed with the reason
(build/launcher_stations.json).

Fold (fold(), at the end of build - the resumable steps keep measuring the sheet as it was, build/stations_merge):
  * L leaves the sheet (row, layout, strip, presets, geometry rows); its game station becomes a member of M;
  * every paired stock option of M, and every count entry that uses its mount, carries the launcher as `companion`
    {system, station, value, store, mass_kg}: the plugin writes it to its game station with the pick.  A count entry's rack_mass_kg
    includes the launcher (as an overlay's rack shell); a stock option's variants do not (add companion.mass_kg).  An entry on
    ALM's own rack (rack_own, or one that has a companion already) replaces the stock carriage and gets no launcher;
  * options stock never pairs get no companion; the rows that blocked them against the launcher go with L;
  * relations of the launcher with OTHER stations (conflicts, clears, part conditions) move to the paired options / entries;
  * a part the launcher itself passes through (exact contact of step `contacts`: the `part` rows between the launcher and the paired
    options that show the part) is no longer shown by those options: the store rides on its launcher, which hangs on the airframe.
    The stock presets that show it anyway are listed in the rule's `differs`.  Without valid `contacts` results (note
    contacts_stale / contacts_not_computed) there are no such rows and the paired options keep showing the part."""
import numpy as np

from . import config

SAME_SPOT_M = 0.02               # the launcher's game station at the point of the main's (as mirror.TOL_M: "the same spot")
ROT_TOL = 1.0                    # degrees
NEAR_FOLD_M = 0.60               # 3.7.20: not at a station's point - the only external station this near (straight) is its main


def _label(pr):
    return pr["name"] + ("@" + pr["nation"] if pr.get("nation") else "")


def _shape_only(o, stores):
    """Every store of the option is a container without rounds, sensors, weapons or supply; plain value, every nation."""
    if o.get("datebased") or o.get("nations"):
        return False
    vs = [v["store"] for v in o.get("variants", [])]
    if not vs or not all(vs):
        return False
    for n in vs:
        s = stores.get(n) or {}
        if s.get("type") != "container" or s.get("round") or s.get("container_sensors") or s.get("container_weapons") or s.get("supply"):
            return False
    return True


def detect(sheet, ac, stores):
    """-> {folds: [{launcher, main, game: [k, j], paired: {main option id: launcher option id}}], skipped: [{station, reason}],
    rename: {launcher station: main station}} for a finished sheet (nothing is changed)."""
    out = {"folds": [], "skipped": [], "rename": {}}
    U = config.UNIT_M
    gp = {(w["index"], s["index"]): (np.asarray(s["position"], float) * U, np.asarray(s["rotation"], float))
          for w in ac["weapon_systems"] if w["hardpoint"] for s in w["stations"]}
    ext = [st for st in sheet["stations"] if not st["bay"] and st["kind"] != "buoy"]
    by_id = {st["id"]: st for st in sheet["stations"]}
    presets = sheet.get("presets") or []
    picks = [{k["station"]: k["option"] for k in pr["picks"]} for pr in presets]

    def dist(a, b):
        """(largest axis difference, largest rotation difference, straight distance) of two game stations."""
        ka, kb = (a["system"], a["station"]), (b["system"], b["station"])
        if ka not in gp or kb not in gp:
            return None, None, None
        d = gp[ka][0] - gp[kb][0]
        return float(np.abs(d).max()), float(np.abs(gp[ka][1] - gp[kb][1]).max()), float(np.sqrt((d * d).sum()))

    found = {}
    for L in ext:
        opts = L["options"][1:]
        if len(L["members"]) != 1 or not opts or not all(_shape_only(o, stores) for o in opts):
            continue
        loaded = [pk for pk in picks if L["id"] in pk]
        if not loaded:
            continue
        same, close = [], []
        for M in ext:
            if M is L:
                continue
            ds = [dist(L["members"][0], m) for m in M["members"]]
            ds = [d for d in ds if d[0] is not None]
            if not ds:
                continue
            d = min(ds)
            if d[0] <= SAME_SPOT_M and d[1] <= ROT_TOL:
                same.append(M)
            far = min(x[2] for x in ds)
            if far <= NEAR_FOLD_M:
                close.append((far, M))
        if len(same) > 1:
            out["skipped"].append({"station": L["id"], "reason": "at the point of %d stations (%s)" % (len(same), ", ".join(m["id"] for m in same))})
            continue
        away = 0.0
        if same:
            M = same[0]
        else:
            # 3.7.20 (rule B'): not at a station's point - its main is the ONLY external station within NEAR_FOLD_M
            if not close:
                continue
            if len(close) > 1:
                out["skipped"].append({"station": L["id"], "reason": "%d stations within %.2f m of it (%s): no single main" % (
                    len(close), NEAR_FOLD_M, ", ".join("%s %.3f m" % (m["id"], d) for d, m in sorted(close, key=lambda t: (t[0], t[1]["order"]))))})
                continue
            away, M = close[0]
        if any(M["id"] not in pk for pk in loaded):
            alone = [_label(pr) for pr, pk in zip(presets, picks) if L["id"] in pk and M["id"] not in pk]
            out["skipped"].append({"station": L["id"], "reason": "stock loads it without a store on %s (%s)" % (M["id"], ", ".join(alone[:4]))})
            continue
        paired, bad = {}, ""
        for pk in loaded:
            mo, lo = pk[M["id"]], pk[L["id"]]
            if paired.setdefault(mo, lo) != lo:
                bad = "stock loads %s with two different launchers" % mo
        for pk in picks:
            if M["id"] in pk and L["id"] not in pk and pk[M["id"]] in paired:
                bad = bad or "stock loads %s with the launcher and without it" % pk[M["id"]]
        mopt = {o["id"]: o for o in M["options"][1:]}
        if not bad and any(k not in mopt for k in paired):
            bad = "a stock pick of %s is no stock option (a pick code)" % M["id"]
        for f in M.get("families") or []:
            got = {paired.get(i) for i in f.get("options", [])}
            if not bad and len(got) > 1:
                bad = "family %s of %s is loaded with the launcher by some stock options only" % (f["family"], M["id"])
        if bad:
            out["skipped"].append({"station": L["id"], "reason": bad})
            continue
        m = L["members"][0]
        found[L["id"]] = {"launcher": L["id"], "main": M["id"], "game": [m["system"], m["station"]], "paired": paired,
                          "distance_m": round(away, 3)}
    # 5. mirror: both sides or none
    for lid in sorted(found, key=lambda i: by_id[i]["order"]):
        pair = by_id[lid].get("pair") or ""
        if pair and pair not in found:
            out["skipped"].append({"station": lid, "reason": "its mirror station %s is no launcher station" % pair})
            continue
        if pair and by_id[found[lid]["main"]].get("pair", "") != found[pair]["main"]:
            out["skipped"].append({"station": lid, "reason": "its mirror station %s belongs to a station that is not the mirror of %s"
                                                             % (pair, found[lid]["main"])})
            continue
        out["folds"].append(found[lid])
        out["rename"][lid] = found[lid]["main"]
    return out


def _revalidate(sheet, rule, why):
    """`differs` / `exact` of one part rule against every stock preset, after its conditions changed (parts.derive's validation;
    the entries of presets whose outcome did not change are kept as they were)."""
    from . import parts as parts_mod
    opt_of = {(st["id"], o["id"]): o for st in sheet["stations"] for o in st["options"]}
    old = {d["loadout"]: d for d in rule.get("differs", [])}
    out = []
    for pr in sheet["presets"]:
        picks = {k["station"]: opt_of[(k["station"], k["option"])] for k in pr["picks"] if (k["station"], k["option"]) in opt_of}
        want = rule["name"] not in pr["hide"]
        got = parts_mod.part_visible(rule, picks, pr["hide"])
        if got == want:
            continue
        lab = _label(pr)
        was = old.get(lab)
        if was and was["stock"] == ("visible" if want else "hidden"):
            out.append(was)
        elif want:
            out.append({"loadout": lab, "stock": "visible", "rule": "hidden",
                        "reason": "stock_shows_unused" if pr["picks"] else "stock_shows_on_bare_aircraft", "detail": why})
        else:
            out.append({"loadout": lab, "stock": "hidden", "rule": "visible", "reason": "other", "detail": "rule shows it, stock hides it"})
    rule["differs"] = out
    rule["exact"] = not out


def fold(sheet, ac, stores, plan):
    """Folds the launcher stations of `plan` (detect()) into their main stations, in place.  -> report."""
    from . import parts as parts_mod
    rep = {"folded": [], "skipped": plan["skipped"], "parts_changed": []}
    if not plan["folds"]:
        return rep
    by_id = {st["id"]: st for st in sheet["stations"]}
    opt_of = {(st["id"], o["id"]): o for st in sheet["stations"] for o in st["options"]}
    rename = plan["rename"]
    comp = {}                       # (main id, main option id) -> companion object
    of_launcher = {}                # (launcher id, launcher option id) -> [(main id, main option id)]
    for f in plan["folds"]:
        L, M = by_id[f["launcher"]], by_id[f["main"]]
        k, j = f["game"]
        for mo, lo in f["paired"].items():
            X = opt_of[(L["id"], lo)]
            v = X["variants"][0]
            comp[(M["id"], mo)] = {"system": k, "station": j, "value": X["value"], "store": v["store"],
                                   "mass_kg": max(x["mass_kg"] for x in X["variants"]), "label": X.get("rack_label") or ""}
            of_launcher.setdefault((L["id"], lo), []).append((M["id"], mo))
    paired_of = {}                  # main id -> {paired option ids}
    for (mid, mo) in comp:
        paired_of.setdefault(mid, set()).add(mo)

    # ---- parts the launcher passes through: the paired options stop showing them (before the rows leave the sheet)
    through = {}                    # part -> {(main id, option id)}
    for c in sheet.get("conflicts", []):
        if c.get("kind") != "part" or not c.get("part"):
            continue
        for a, b in ((("a", "a_option"), ("b", "b_option")), (("b", "b_option"), ("a", "a_option"))):
            if (c[a[0]], c[a[1]]) in of_launcher and (c[b[0]], c[b[1]]) in of_launcher[(c[a[0]], c[a[1]])]:
                through.setdefault(c["part"], set()).add((c[b[0]], c[b[1]]))
    rules = {r["name"]: r for r in sheet.get("parts", [])}
    for pname in sorted(through):
        r = rules.get(pname)
        if r is None:
            continue
        changed = []
        for mid in sorted({m for m, _ in through[pname]}, key=lambda i: by_id[i]["order"]):
            M = by_id[mid]
            mine = [c for c in r["shown_when"] if c["station"] == mid]
            held = [o["id"] for o in M["options"][1:] if any(parts_mod.cond_holds(c, {mid: o}) for c in mine)]
            drop = [i for i in held if (mid, i) in through[pname]]
            if not drop:
                continue
            tmp = {"name": pname, "shown_when": parts_mod._compress([(mid, i) for i in held if i not in drop], [M]), "hidden_when": []}
            parts_mod.add_rack_conditions([tmp], [M])
            at = next(n for n, c in enumerate(r["shown_when"]) if c["station"] == mid)
            r["shown_when"] = [c for c in r["shown_when"] if c["station"] != mid]
            r["shown_when"][at:at] = tmp["shown_when"]
            for f in M.get("families") or []:
                for e in f.get("counts") or []:
                    if (e.get("parts_option") or e.get("option")) in drop and pname in (e.get("parts") or []):
                        e["parts"] = [x for x in e["parts"] if x != pname]
            changed += ["%s=%s" % (mid, i) for i in drop]
        if changed:
            stores_ = sorted({comp[tuple(x.split("=", 1))]["store"] for x in changed})
            r["basis"] = (r.get("basis", "") + "; launcher station folded (3.7.19): %s ride on their launcher %s, which passes through "
                          "this part" % (", ".join(changed), ", ".join(stores_)))
            r["show_with"] = [c["station"] for c in r["shown_when"] if not c["option"] and c["group"] == "*"]
            rep["parts_changed"].append({"part": pname, "dropped": changed})

    # ---- companions on the paired options and the count entries that use their mounts
    own_rack = []
    for f in plan["folds"]:
        L, M = by_id[f["launcher"]], by_id[f["main"]]
        for o in M["options"][1:]:
            c = comp.get((M["id"], o["id"]))
            if c is None:
                continue
            o["companion"] = {k: c[k] for k in ("system", "station", "value", "store", "mass_kg")}
            if not o.get("rack_label") and c["label"]:
                o["rack_label"] = c["label"]
        for fam in M.get("families") or []:
            for e in fam.get("counts") or []:
                c = comp.get((M["id"], e.get("parts_option") or e.get("option") or ""))
                if c is None:
                    continue
                if e.get("companion") or e.get("rack_own"):
                    # an arrangement on ALM's own rack (its shell may be the companion already) replaces the stock carriage:
                    # it keeps what it has and gets no launcher
                    own_rack.append("%s %s x%d" % (M["id"], fam["family"], e["count"]))
                    continue
                e["companion"] = {k: c[k] for k in ("system", "station", "value", "store", "mass_kg")}
                e["rack_mass_kg"] = round(float(e.get("rack_mass_kg") or 0.0) + c["mass_kg"], 1)
                if not e.get("rack_label") and c["label"]:
                    e["rack_label"] = c["label"]
        for m in L["members"]:
            if m not in M["members"]:
                M["members"].append(m)
        M["stock_name"] = " / ".join(dict.fromkeys(x for st in (M, L) for x in st.get("stock_name", "").split(" / ") if x))
        rep["folded"].append({"launcher": L["id"], "main": M["id"], "game": "%d.%d" % tuple(f["game"]), "distance_m": f.get("distance_m", 0.0),
                              "companions": {mo: comp[(M["id"], mo)]["value"] for mo in sorted(f["paired"])},
                              "without": sorted(o["id"] for o in M["options"][1:] if (M["id"], o["id"]) not in comp)})

    gone = set(rename)

    def to_main(sid, oid):
        """A reference to a launcher option -> the paired options that now carry it [(station, option)]."""
        return of_launcher.get((sid, oid), [])

    # ---- conflicts: rows inside a pair go; a row of the launcher against another station moves to the paired options
    keep, have = [], set()
    for c in sheet.get("conflicts", []):
        a, b = (c["a"], c["a_option"]), (c["b"], c["b_option"])
        if a[0] not in gone and b[0] not in gone:
            keep.append(c)
            have.add((a, b))
    order = {st["id"]: st["order"] for st in sheet["stations"]}
    for c in sheet.get("conflicts", []):
        a, b = (c["a"], c["a_option"]), (c["b"], c["b_option"])
        if a[0] not in gone and b[0] not in gone:
            continue
        for x in (to_main(*a) if a[0] in gone else [a]):
            for y in (to_main(*b) if b[0] in gone else [b]):
                if x[0] == y[0]:
                    continue                      # the launcher against its own main (or the two launchers of one main)
                p, q = (x, y) if order[x[0]] <= order[y[0]] else (y, x)
                if (p, q) in have or (q, p) in have:
                    continue
                have.add((p, q))
                swap = (p, q) != (x, y)
                keep.append(dict(c, a=p[0], a_option=p[1], b=q[0], b_option=q[1],
                                 a_store=c.get("b_store", "") if swap else c.get("a_store", ""),
                                 b_store=c.get("a_store", "") if swap else c.get("b_store", "")))
    sheet["conflicts"] = keep

    # ---- clears: references to a launcher option -> the paired options; the launcher entries' own clears -> the paired entries
    def remap(refs, me):
        out = []
        for r in refs:
            if r["station"] not in gone:
                new = [r]
            elif r.get("option"):
                new = [{"count": 0, "family": "", "option": o, "station": s} for s, o in to_main(r["station"], r["option"])]
            else:                                    # a count entry of the launcher station: its stock option's pairs
                L = by_id[r["station"]]
                e = next((e for f in L.get("families") or [] if f["family"] == r.get("family") for e in f.get("counts") or []
                          if e["count"] == r.get("count")), None)
                new = [{"count": 0, "family": "", "option": o, "station": s}
                       for s, o in (to_main(L["id"], e.get("option") or e.get("parts_option") or "") if e else [])]
            for x in new:
                if x["station"] != me and x not in out:
                    out.append(x)
        return out

    for f in plan["folds"]:
        L, M = by_id[f["launcher"]], by_id[f["main"]]
        for lf in L.get("families") or []:
            for le in lf.get("counts") or []:
                lo = le.get("option") or le.get("parts_option") or ""
                mains = {mo for _, mo in to_main(L["id"], lo)}
                extra = [r for r in le.get("clears") or [] if rename.get(r["station"], r["station"]) != M["id"]]
                for mf in M.get("families") or []:
                    for me in mf.get("counts") or []:
                        cm = me.get("companion") or {}
                        if (me.get("parts_option") or me.get("option")) in mains and [cm.get("system"), cm.get("station")] == f["game"]:
                            for r in extra:
                                if r not in me["clears"]:
                                    me["clears"].append(r)
    for st in sheet["stations"]:
        if st["id"] in gone:
            continue
        for fam in st.get("families") or []:
            for e in fam.get("counts") or []:
                e["clears"] = remap(e.get("clears") or [], st["id"])
                if e.get("adapter"):
                    e["adapter"]["clears"] = remap(e["adapter"].get("clears") or [], st["id"])

    # ---- part conditions on a launcher station -> its main's paired options
    for r in sheet.get("parts", []):
        moved = False
        for key in ("shown_when", "hidden_when"):
            out = []
            for c in r.get(key, []):
                new = [c]
                if c["station"] in gone:
                    moved = True
                    L = by_id[c["station"]]
                    hold = [o["id"] for o in L["options"][1:] if parts_mod.cond_holds(c, {L["id"]: o})]
                    new = [{"station": s, "option": o, "group": opt_of[(s, o)].get("group", ""), "rack": "", "member": ""}
                           for lo in hold for s, o in to_main(L["id"], lo)]
                for x in new:
                    if x not in out:
                        out.append(x)
            r[key] = out
        if moved and "show_with" in r:
            r["show_with"] = [c["station"] for c in r["shown_when"] if not c["option"] and c["group"] == "*"]
        sp = r.get("split")
        if sp:
            for lod in sp.get("lods", []):
                for h in lod.get("halves", []):
                    if "stations" in h:
                        h["stations"] = list(dict.fromkeys(rename.get(s, s) for s in h["stations"]))
    for pc in rep["parts_changed"]:
        _revalidate(sheet_without(sheet, gone), rules[pc["part"]],
                    "stock shows it although the launcher that carries the loaded store passes through it")

    # ---- presets, geometry rows, notes, strip, families, stations
    for pr in sheet["presets"]:
        pr["picks"] = [k for k in pr["picks"] if k["station"] not in gone]
    sheet["geometry"]["airframe"] = [g for g in sheet["geometry"].get("airframe", []) if g["station"] not in gone]
    for n_ in sheet.get("notes", []):
        if n_.get("station") in gone:
            n_["station"] = rename[n_["station"]]
    strip = sheet.get("strip") or {}
    if strip.get("points"):
        strip["points"] = [p for p in strip["points"] if p["station"] not in gone]
    cols = []
    for col in strip.get("columns") or []:
        slots = [s for s in col.get("slots", []) if s.get("station") not in gone]
        if not slots:
            continue
        if len(slots) != len(col.get("slots", [])) and len(slots) == 1 and col.get("kind") == "split":
            col = dict(col, kind="station", slots=[dict(slots[0], position="")])
        else:
            col = dict(col, slots=slots)
        cols.append(col)
    if "columns" in strip:
        strip["columns"] = cols
    sides = {by_id[i]["side"] for i in gone}
    theirs = {o.get("family") for i in gone for o in by_id[i]["options"][1:]} | {f["family"] for i in gone for f in by_id[i].get("families") or []}
    sheet["stations"] = [st for st in sheet["stations"] if st["id"] not in gone]
    for i, st in enumerate(sheet["stations"], 1):
        st["order"] = i
        if st.get("pair") in gone:
            st["pair"] = ""
    # display names as build names them (build._names_and_pairs), on the sides a launcher station left: numbered from the fuselage
    # outward, the center front to back
    for side, word in (("L", "Left"), ("R", "Right")):
        if side not in sides:
            continue
        sts = [st for st in sheet["stations"] if st["side"] == side and not st["bay"]]
        for i, st in enumerate(sorted(sts, key=lambda st: (round(abs(st["pos_m"][0]), 2), -round(st["pos_m"][2], 2), st["order"]))):
            st["name"] = "%s %d" % (word, i + 1)
    if "C" in sides:
        center = [st for st in sheet["stations"] if st["side"] == "C" and not st["bay"]]
        for i, st in enumerate(sorted(center, key=lambda st: (-st["pos_m"][2], st["order"]))):
            st["name"] = "Center" if len(center) == 1 else "Center %d" % (i + 1)
    # the launcher's own family leaves the sheet's family list when nothing offers it any more
    used = {f["family"] for st in sheet["stations"] for f in st.get("families") or []} | \
           {o.get("family") for st in sheet["stations"] for o in st["options"][1:]}
    sheet["families"] = [f for f in sheet["families"] if f["id"] in used or f["id"] not in theirs]
    pc = sheet.get("parts_check") or {}
    if rep["parts_changed"] and "presets_reproduced" in pc:
        bad = {d["loadout"] for r in sheet["parts"] for d in r.get("differs", [])}
        pc["presets_reproduced"] = sum(1 for pr in sheet["presets"] if _label(pr) not in bad)
        pc["differences"] = sum(len(r.get("differs", [])) for r in sheet["parts"])
    for x in rep["folded"]:
        sheet["notes"].append({"kind": "launcher_station", "station": x["main"], "loadout": "",
                               "detail": "game station %s (was sheet station %s%s) is the launcher of this station: %s; no launcher with %s"
                                         % (x["game"], x["launcher"],
                                            ", %.3f m from this station's point" % x["distance_m"] if x["distance_m"] > SAME_SPOT_M else "",
                                            ", ".join("%s + %s" % (k, v) for k, v in x["companions"].items()),
                                            ", ".join(x["without"]) or "-")})
    rep["gone"] = sorted(gone)
    rep["own_rack_entries"] = own_rack
    return rep


def sheet_without(sheet, gone):
    """The sheet's stations and presets as they will be after the launcher stations left (for the rule validation)."""
    return {"stations": [st for st in sheet["stations"] if st["id"] not in gone],
            "presets": [dict(pr, picks=[k for k in pr["picks"] if k["station"] not in gone]) for pr in sheet["presets"]]}
