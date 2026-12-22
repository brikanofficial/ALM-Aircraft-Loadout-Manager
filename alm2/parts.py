"""parts: which hideable sub-models (pylons, racks, rails, adapters) each store needs.

Two steps:
  facts  (this module, `python3 -m alm2 parts`, resumable)  geometry per aircraft -> build/parts/<aircraft>.json
         * distance from every option's placed stores to the fixed airframe and to each optional sub-model
         * distance from every hardpoint station point to each optional sub-model
         * which optional sub-models touch each other
  rules  (derive(), called by build)  stock evidence + facts -> the sheet's `parts` rules, their validation
         against every stock preset and the floating-store sweep.

The game's own aircraft editor reasons the same way (SeaPower.AircraftEditor.RackParts: optional parts
within 0.0045 units = 0.30 m of a station, visible state learned per station and position group from the
stock loadouts); this module adds real mesh contact and a check that nothing is left floating.
"""
import hashlib
import json
import os
import re
import time

import numpy as np

from . import config, geo, layers as layers_mod, mesh, meshsig, scan, split
from . import mirror as mirror_mod

VERSION = 3          # 3: TASK_353 part_sides + every clean two-sided part measured per side half
NEAR_STATION = 0.30      # m, RackParts.NearRadius (0.0045 game units)
TOUCH = 0.05             # m: a store this close to a part hangs on it
PART_TOUCH = 0.03        # m: two parts this close belong to one assembly
FAR = 9.0                # written when nothing is within reach


def label(lo):
    return lo["name"] + ("@" + lo["nation"] if lo["nation"] else "")


# ------------------------------------------------------------------ facts
def _signature(ac, sheet, stores):
    used = sorted({v["store"] for st in sheet["stations"] for o in st["options"] for v in o["variants"] if v["store"]})
    hp = [{k: w[k] for k in ("index", "stations", "groups")} for w in ac["weapon_systems"] if w["hardpoint"]]
    blob = json.dumps([VERSION, ac["model"], ac["submodels"], ac["optional_parts"], hp] + split.signature_part(ac["name"]) + [
                       [(st["id"], st["bay"], [o["id"] for o in st["options"]]) for st in sheet["stations"]],
                       [(n, stores[n]["model"], stores[n]["attachments"], stores[n]["round"]) for n in used if stores.get(n)]]
                      + meshsig.element(ac, stores, used),        # TASK_358: models whose geometry differs from the baseline
                      sort_keys=True, default=str)
    return hashlib.sha1(blob.encode()).hexdigest()


def facts_for(models, lib, ac, sheet, donors=None):
    from .check import Airframe, build_instances
    parts = geo.assemble(models, ac, keep_optional=True)
    # TASK_344b: a split sub-model (F-14 Phoenix pallets) is measured whole AND per island ("<part>#<k.j>")
    parts, sinfo = split.split_parts(parts, ac, keep_whole=True)
    # TASK_350 / TASK_353: every clean two-sided optional part (islands on both sides of the centerline only, not placed) is
    # measured whole AND per side half ("<part>#L" / "<part>#R"); build decides which of them the sheet splits
    sides = split.part_sides(parts, ac)
    parts, ssinfo = split.split_sides(parts, ac, keep_whole=True, sides=sides)
    out = {"aircraft": ac["name"], "model": "ok" if parts else "missing", "options": {}, "near": {}, "part_touch": [],
           "part_mesh": sorted(p["name"] for p in parts if p["optional"]), "part_sides": sides}
    if sinfo is not None:
        out["split"] = sinfo
        out["split_mesh"] = split.mesh_record(models, ac, donors)
    if ssinfo is not None:
        out["side_split"] = ssinfo
        out["side_split_mesh"] = [split.side_mesh_record(models, ac, inf["part"], donors, inf) for inf in ssinfo if not inf["error"]]
    if not parts:
        return out
    af = Airframe(parts, config.SAMPLE_M)
    insts = build_instances(lib, ac, sheet)
    boxes = [i["box"] for v in insts.values() for _, ii in v for i in ii]
    st_pts = {}
    for w in ac["weapon_systems"]:
        if w["hardpoint"]:
            for s in w["stations"]:
                st_pts[(w["index"], s["index"])] = np.asarray(s["position"], float) * config.UNIT_M
    used_pts = [st_pts[(m["system"], m["station"])] for st in sheet["stations"] for m in st["members"]]
    lo = np.min([b[0] for b in boxes] + used_pts, axis=0) if (boxes or used_pts) else np.zeros(3)
    hi = np.max([b[1] for b in boxes] + used_pts, axis=0) if (boxes or used_pts) else np.zeros(3)
    af.set_region(lo - 0.2, hi + 0.2)
    opt_idx = [i for i, p in enumerate(parts) if p["optional"]]
    fixed_idx = [i for i, p in enumerate(parts) if not p["optional"] and p["cls"] == "body"]
    grids = {i: af.grid(("part", i), [i]) for i in opt_idx}
    fixed = af.grid("body", fixed_idx) if fixed_idx else None
    for st in sheet["stations"]:
        for m in st["members"]:
            p = st_pts[(m["system"], m["station"])].astype(np.float32)[None, :]
            for i in opt_idx:
                if len(grids[i].pts) and float(geo.brute_min(p, grids[i].pts)[0]) <= NEAR_STATION:
                    out["near"].setdefault(parts[i]["name"], [])
                    if st["id"] not in out["near"][parts[i]["name"]]:
                        out["near"][parts[i]["name"]].append(st["id"])
        for o in st["options"][1:]:
            per = insts.get((st["id"], o["id"]), [])
            if not per:
                continue
            pts = np.concatenate([pc["pts"] for _, ii in per for i in ii for pc in i["pieces"]])
            if len(pts) > 6000:
                pts = pts[:: len(pts) // 6000 + 1]
            row = {"fixed": FAR, "parts": {}}
            if fixed is not None:
                d = fixed.nearest(pts)
                if np.isfinite(d).any():
                    row["fixed"] = round(float(d.min()), 3)
            for i in opt_idx:
                d = grids[i].nearest(pts)
                if np.isfinite(d).any():
                    row["parts"][parts[i]["name"]] = round(float(d.min()), 3)
            out["options"][st["id"] + "|" + o["id"]] = row
    for a in range(len(opt_idx)):
        for b in range(a + 1, len(opt_idx)):
            if split.SEP in parts[opt_idx[a]]["name"] or split.SEP in parts[opt_idx[b]]["name"]:
                continue        # islands of a split part: not separate assemblies
            ga, gb = grids[opt_idx[a]], grids[opt_idx[b]]
            if not len(ga.pts) or not len(gb.pts):
                continue
            small, big = (ga, gb) if len(ga.pts) <= len(gb.pts) else (gb, ga)
            q = small.pts if len(small.pts) <= 4000 else small.pts[:: len(small.pts) // 4000 + 1]
            d = big.nearest(q)
            if np.isfinite(d).any() and float(d.min()) <= PART_TOUCH:
                out["part_touch"].append(sorted([parts[opt_idx[a]]["name"], parts[opt_idx[b]]["name"]]))
    out["part_touch"].sort()
    return out


def run(only=None, budget=140, fresh=False, verbose=True):
    t0 = time.time()
    aircraft, stores = scan.load()
    out = os.path.join(config.BUILD, "parts")
    os.makedirs(out, exist_ok=True)
    models = mesh.Models(layers_mod.open_layers())
    lib = geo.StoreLibrary(models, stores, config.SAMPLE_M)
    donors = {a["name"]: a for a in aircraft}       # TASK_353: any aircraft may lend a readable copy of a split part's mesh
    done = left = 0
    for ac in aircraft:
        if only and ac["name"] not in only:
            continue
        sp = scan.step_sheet_path(ac["name"])          # TASK_358: an unarmed sheet as build merged into
        if not os.path.isfile(sp) or not ac["optional_parts"]:
            continue
        with open(sp, encoding="utf-8") as fh:
            sheet = json.load(fh)
        sig = _signature(ac, sheet, stores)
        fp = os.path.join(out, ac["name"] + ".json")
        if not fresh and os.path.isfile(fp):
            with open(fp, encoding="utf-8") as fh:
                if json.load(fh).get("signature") == sig:
                    continue
        if time.time() - t0 > budget:
            left += 1
            continue
        try:
            f = facts_for(models, lib, ac, sheet, donors)
        except MemoryError:
            raise
        except Exception as e:
            f = {"aircraft": ac["name"], "model": "error: %r" % (e,), "options": {}, "near": {}, "part_touch": [], "part_mesh": []}
        f["signature"] = sig
        scan.dump(fp, f)
        done += 1
    print("parts: %d aircraft measured this run, %d left" % (done, left))
    if left == 0:
        from . import build
        build.run(only, verbose=verbose)
    return 2 if left else 0


def load_facts(name):
    p = os.path.join(config.BUILD, "parts", name + ".json")
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    return None


# ------------------------------------------------------------------ rules
# Evaluation (FORMAT.md section 5, revision 4), the same in the plugin and in the validation below:
#   1. any `shown_when` condition holds             -> visible   (a store that hangs on the part always wins)
#   2. else any `hidden_when` condition holds       -> hidden
#   3. else mode "preset" and a base stock loadout  -> as in that loadout's `hide` list
#   4. else `default`
GAP = 0.10                # m: a store this close to visible airframe sits with a modeling gap, it does not float
SKIP_FEATURE_KEYS = ("readyuptime", "cooldowntime", "salvofireamount", "fuel", "additionalmass")


def cond_holds(c, picks):
    """picks: {station id: option dict or count arrangement}.  A condition holds when its station carries a
    matching pick (FORMAT.md 5, revision 5):
      option set -> the pick is that stock option (a stock option: its id; a count arrangement: its `parts_option`,
                    the stock option whose mount it uses, else its `option`);
      rack set   -> the pick's rack family (`rack`: TER / MER) is that family;
      group "*"  -> any pick;  otherwise the pick's effective group: its `group`, or for an in-memory arrangement
      its `source_group` (the stock group whose positions it uses)."""
    o = picks.get(c["station"])
    if o is None:
        return False
    if c["option"]:
        return ((o.get("parts_option") or o.get("option", "")) if "mount" in o else o.get("id", "")) == c["option"]
    if c.get("rack"):
        return (o.get("rack") or "").lower() == c["rack"].lower()
    if c.get("member"):
        return "%d.%d" % (o.get("system", 0), o.get("station", 0)) == c["member"]
    if c["group"] == "*":
        return True
    g = o.get("source_group", "") if o.get("in_memory") else o.get("group", "")
    return (g or "").lower() == c["group"].lower()


def add_rack_conditions(rules, stations):
    """Revision 5: conditions that also hold for count arrangements the generator derives (other position subsets,
    other stock groups, the base-game TER), added only where they hold for exactly the same stock options as the
    rule's own conditions on that station - so stock picks evaluate as before:
      group  - every stock option on the station that uses position group G satisfies the rule -> {group: G}
               (an arrangement built from G's positions has G as its `source_group`);
      rack   - every stock option of rack family TER (or MER) satisfies it -> {rack: "TER"} (TASK_31 item 10);
      member - the station row has several game stations and every stock option on game station k.j satisfies
               it -> {member: "k.j"} (a pylon that comes with any store on that game station)."""
    by_id = {st["id"]: st for st in stations}
    for r in rules:
        # a TER / MER part that stock shows with every option of a station whose options all use that rack family
        # is the rack, not a pylon: key it on the family so that a single store or a base-game TER hides it
        fam_of_name = [f for f in ("MER", "TER") if f in r["name"]]
        if fam_of_name:
            for c in r["shown_when"]:
                st = by_id.get(c["station"])
                if st is None or c["option"] or c["group"] != "*" or c.get("rack") or c.get("member"):
                    continue
                racks = {o.get("rack", "") for o in st["options"][1:]}
                if len(racks) == 1 and racks <= set(fam_of_name):
                    c.update(group="", rack=racks.pop())
        for key in ("shown_when", "hidden_when"):
            conds = r[key]
            add = []
            for sid in dict.fromkeys(c["station"] for c in conds):
                st = by_id.get(sid)
                if st is None or any(c["station"] == sid and not c["option"] and c["group"] == "*" for c in conds):
                    continue
                mine = [c for c in conds if c["station"] == sid]
                opts = st["options"][1:]
                held = {o["id"] for o in opts if any(cond_holds(c, {sid: o}) for c in mine)}

                def have(**kw):
                    return any(c["station"] == sid and all(c.get(k, "") == v for k, v in kw.items()) for c in conds + add)

                for g in sorted({o["group"] for o in opts if o["group"]}, key=str.lower):
                    of = [o["id"] for o in opts if o["group"].lower() == g.lower()]
                    if all(i in held for i in of):
                        # the group condition replaces the option conditions it covers (same stock result)
                        conds[:] = [c for c in conds if not (c["station"] == sid and c["option"] in of)]
                        if not have(option="", group=g):
                            add.append({"station": sid, "option": "", "group": g, "rack": "", "member": ""})
                for fam in ("TER", "MER"):
                    of = [o["id"] for o in opts if o.get("rack") == fam]
                    if of and all(i in held for i in of) and not have(rack=fam):
                        add.append({"station": sid, "option": "", "group": "", "rack": fam, "member": ""})
                if len(st.get("members", [])) > 1:
                    for m in st["members"]:
                        mk = "%d.%d" % (m["system"], m["station"])
                        of = [o["id"] for o in opts if (o["system"], o["station"]) == (m["system"], m["station"])]
                        if of and all(i in held for i in of) and not have(member=mk):
                            add.append({"station": sid, "option": "", "group": "", "rack": "", "member": mk})
            r[key] = conds + add
    return rules


def part_visible(rule, picks, base_hidden=None):
    """One part rule for one set of picks; base_hidden = `hide` of the stock loadout the custom one started from."""
    if any(cond_holds(c, picks) for c in rule["shown_when"]):
        return True
    if any(cond_holds(c, picks) for c in rule["hidden_when"]):
        return False
    if rule["mode"] == "preset" and base_hidden is not None:
        return rule["name"] not in base_hidden
    return rule["default"] == "visible"


def _compress(keys, stations):
    """[(station id, option id)] -> conditions, widened to a position group or the whole station where
    every option of that scope is in the set."""
    by = {}
    for sid, oid in keys:
        by.setdefault(sid, set()).add(oid)
    out = []
    for st in stations:
        chosen = by.get(st["id"])
        if not chosen:
            continue
        opts = st["options"][1:]
        if all(o["id"] in chosen for o in opts):
            out.append({"station": st["id"], "option": "", "group": "*", "rack": "", "member": ""})
            continue
        groups = {}
        for o in opts:
            groups.setdefault(o["group"].lower(), []).append(o)
        for g in sorted(groups):
            members = groups[g]
            inside = [o for o in members if o["id"] in chosen]
            if len(inside) == len(members) and len(members) > 1:
                out.append({"station": st["id"], "option": "", "group": members[0]["group"], "rack": "", "member": ""})
            else:
                for o in inside:
                    out.append({"station": st["id"], "option": o["id"], "group": o["group"], "rack": "", "member": ""})
    return out


def _features(lo):
    """Loadout-wide facts a custom loadout inherits from its base stock loadout (plugin: extras, other systems,
    sensors to remove) -> set of hashable features."""
    f = set()
    for o in lo["other_sections"]:
        f.add(("system", o["system"]))
    for t in (x.strip().lower() for x in lo["sensors_to_remove"].split(",")):
        if t:
            f.add(("sensor_removed", t))
    for e in lo["extras"]:
        k = e["key"].lower()
        if k in SKIP_FEATURE_KEYS:
            continue
        f.add(("key", k))
        if k in ("enablesensorsystems", "airoleoverride", "lockwingsweep"):
            f.add(("key", k, e["value"].strip().lower()))
    return f


def _feature_text(ft):
    if ft[0] == "system":
        return "the loadout brings its own [WeaponSystem%d<Loadout>] section" % ft[1]
    if ft[0] == "sensor_removed":
        return "the loadout removes sensor %s" % ft[1]
    return "the loadout sets %s" % "=".join(str(x) for x in ft[1:])


def _cover(cands, los, vis, stations):
    """Stock-only evidence: the fewest stations / groups / options (from cands, never loaded with the part hidden)
    that cover every stock loadout showing the part.  Larger units first: a whole station, then a group, then one store."""
    units = []
    for st in stations:
        keys = {(st["id"], o["id"]) for o in st["options"][1:]}
        used = {k for k in keys if any(k in lo["keys"] for lo in los)}
        if used and used <= cands:
            units.append((0, keys))
        groups = {}
        for o in st["options"][1:]:
            groups.setdefault(o["group"].lower(), set()).add((st["id"], o["id"]))
        for gk in groups.values():
            if gk & used and (gk & used) <= cands:
                units.append((1, gk))
        units += [(2, {k}) for k in used & cands]
    todo = {i for i, v in enumerate(vis) if v}
    out = set()
    while todo:
        best = max(units, key=lambda u: (len({i for i in todo if los[i]["keys"] & u[1]}), -u[0]), default=None)
        if best is None:
            break
        hit = {i for i in todo if los[i]["keys"] & best[1]}
        if not hit:
            break
        out |= best[1]
        todo -= hit
    # left/right: what is chosen on one station is chosen on its mirror station too (same stock value)
    by_id = {st["id"]: st for st in stations}
    for sid, oid in list(out):
        st = by_id[sid]
        if not st.get("pair") or st["pair"] not in by_id:
            continue
        val = next(o["value"] for o in st["options"][1:] if o["id"] == oid)
        out |= {(st["pair"], o["id"]) for o in by_id[st["pair"]]["options"][1:]
                if (o["value"] == val or o.get("mirror_option") == oid) and (st["pair"], o["id"]) in cands}
    return out


# TASK_349b: rack models. A part whose name, without its side word and "rack", is a rack an option uses (its position group,
# its rack label or its rack family: LAU-88_Left <- group LAU-88_Left, LAU-34_Right <- group LAU-34, TER_Rack_Left <- rack TER,
# MER_rack_C <- rack MER) is that rack's own model: only the options that use that rack at that spot show it. A stock loadout
# that merely fails to hide it (usaf_f-4e CAS: Rockeye on TERBL755 with LAU-88_Left left visible) is no evidence.
_SIDE_WORDS = {"left", "l", "port", "right", "r", "stbd", "starboard", "center", "centre", "c", "middle", "mid"}


_OV_CACHE = {}


def part_rule_overrides(aircraft):
    """overrides.json entries of kind `part_rule` (TASK_350) for this aircraft: {aircraft, kind, part, stations, store, reason,
    reviewed} - the options of `stations` ([] = any) whose stores include `store` ("" = any) do not show `part`."""
    if "all" not in _OV_CACHE:
        from .check import load_overrides
        _OV_CACHE["all"] = [ov for ov in load_overrides() if ov.get("kind") == "part_rule"]
    return [ov for ov in _OV_CACHE["all"] if ov.get("aircraft", "") in ("*", aircraft)]


def rack_key(name):
    """Part / group / label name -> rack key: lower case, without a trailing side word and without the word "rack"."""
    toks = [x for x in re.split(r"[_\s]+", (name or "").lower()) if x]
    if len(toks) > 1 and toks[-1] in _SIDE_WORDS:
        toks = toks[:-1]
    return "_".join(x for x in toks if x != "rack")


def option_rack_keys(o):
    """The rack keys an option uses: its group and rack label (as written and without side / "rack"), its TER / MER family."""
    keys = set()
    for f in (o.get("group") or "", o.get("rack_label") or ""):
        if f:
            keys |= {f.lower(), rack_key(f)}
    if (o.get("rack") or "").upper() in ("TER", "MER"):
        keys.add(o["rack"].lower())
    keys.discard("")
    return keys


def derive(ac, stations, presets, facts):
    """-> (rules, report).  rules = the sheet's `parts`; report = validation against every stock preset and the
    floating-store sweep (build/parts_validation.json)."""
    sub = {s["name"] for s in ac["submodels"]}
    names = [p for p in ac["optional_parts"] if p in sub]
    opt = {(st["id"], o["id"]): o for st in stations for o in st["options"][1:]}
    members_of = {st["id"]: {"%d.%d" % (m["system"], m["station"]) for m in st.get("members", [])} for st in stations}
    side_of = {st["id"]: st.get("side", "C") for st in stations}
    bay_st = {st["id"] for st in stations if st["bay"]}
    # Station<j>Parent=<optional part>: the game parents the stores to that part; hidden part = invisible stores
    par = {(w["index"], s["index"]): s.get("parent", "") for w in ac["weapon_systems"] if w["hardpoint"] for s in w["stations"]}
    parent_of = {k: par.get((o["system"], o["station"]), "") for k, o in opt.items()}
    los = []
    for lo, pr in zip(ac["loadouts"], presets):
        picks = {p["station"]: opt[(p["station"], p["option"])] for p in pr["picks"]}
        los.append({"label": label(lo), "name": lo["name"], "hide": set(lo["hide"]), "picks": picks,
                    "keys": {(sid, o["id"]) for sid, o in picks.items()}, "feat": _features(lo)})
    have_geo = bool(facts) and facts.get("model") == "ok"
    meshes = set(facts["part_mesh"]) if have_geo else set()
    touch_pairs = {}
    if have_geo:
        for a, b in facts["part_touch"]:
            touch_pairs.setdefault(a, set()).add(b)
            touch_pairs.setdefault(b, set()).add(a)

    def row(k):
        return facts["options"].get(k[0] + "|" + k[1]) if have_geo else None

    def dist(p, k):
        r = row(k)
        return None if r is None else r["parts"].get(p, FAR)

    def hangs(p, k):
        d = dist(p, k)
        return d is not None and d <= TOUCH

    def needs(p, k):
        """k's stores hang on p and on no fixed airframe."""
        r = row(k)
        return r is not None and r["parts"].get(p, FAR) <= TOUCH and r["fixed"] > TOUCH

    def geo_users(p):
        g = {k for k in opt if hangs(p, k) or k[0] in facts["near"].get(p, [])}
        for q in touch_pairs.get(p, ()):
            g |= {k for k in opt if hangs(q, k)}
        return g

    # TASK_350: an option mirror completion added has no stock loadout; it takes the stock evidence of its source option for the
    # mirror-named part (pyl_aa_2_r with 1.10 -> pyl_aa_2_l with 1.9; a part both wings share keeps its name)
    mirrored = mirror_mod.mirrored_options(stations)
    sub_all = [s_["name"] for s_ in ac["submodels"]]
    ev_memo = {}

    def evidence(p):
        if p not in ev_memo:
            ev_ = {}
            for lo in los:
                v = p not in lo["hide"]
                for k in lo["keys"]:
                    e = ev_.setdefault(k, [0, 0])
                    e[0 if v else 1] += 1
            ev_memo[p] = ev_
        return ev_memo[p]

    rules, info = [], {}
    for p in names:
        vis = [p not in lo["hide"] for lo in los]
        ev = {k: list(v) for k, v in evidence(p).items()}
        if mirrored:
            ev_m = evidence(mirror_mod.mirror_name(p, sub_all))
            for mk, src in mirrored.items():
                if src in ev_m:
                    ev[mk] = list(ev_m[src])
        geo_ok = have_geo and p in meshes
        parents = {k for k in opt if parent_of[k] == p}
        carrier = bool(parents) or (geo_ok and any(needs(p, k) for k in opt))
        rule = {"name": p, "mode": "fixed", "default": "visible" if vis[0] else "hidden", "shown_when": [],
                "hidden_when": [], "basis": "", "exact": True, "differs": [],
                "default_hidden": not vis[0], "show_with": []}
        why = {"show": set(), "hide": set(), "forced": {}, "carrier": carrier, "users": set()}
        if all(vis) or not any(vis):
            rule["default"] = "visible" if vis[0] else "hidden"
            rule["basis"] = "stock: %s in every stock loadout" % ("visible" if vis[0] else "hidden")
        else:
            g = geo_users(p) if geo_ok else set(ev)
            why["users"] = g
            if geo_ok:
                # geometric users that stock shows it with more often than not (a stock loadout that forgets it
                # does not cancel the evidence of the others); ties count when the store hangs on nothing else
                s0 = {k for k, (a, b) in ev.items() if a > b or (a == b and a > 0 and needs(p, k))}
            else:
                s0 = {k for k, (a, b) in ev.items() if b == 0}
            h0 = {k for k, (a, b) in ev.items() if a == 0}
            if not geo_ok and s0:
                s0 = _cover(s0, los, vis, stations)
            show = (g & s0) | parents
            hide = (g & h0) - parents - s0

            def score(keys, shown):
                return sum((bool(lo["keys"] & keys) == shown) == v for lo, v in zip(los, vis))

            n = len(los)
            src = "stock + geometry" if geo_ok else "stock only (%s)" % ("part mesh not found" if have_geo else "no model")
            cands = []                                 # (score, preference, mode, keys, basis)
            if carrier:
                cands.append((n + 1, 0, "shown_when", show, src + (": shown for the stores that hang on it" if show else
                              ": carrier; stock shows it inconsistently")))
            if show:
                cands.append((score(show, True), 0, "shown_when", show, src + ": shown for the stores that use it"))
            # one store (or one station) that stock loads exactly when the part is shown / hidden
            for k in sorted(ev):
                has = [k in lo["keys"] for lo in los]
                if has == vis or [not h for h in has] == vis:
                    cands.append((n, 2.5, "shown_when" if has == vis else "hidden_when", {k},
                                  "stock: %s exactly when this store is loaded" % ("shown" if has == vis else "hidden")))
                    break
            for st in stations:
                has = [st["id"] in lo["picks"] for lo in los]
                if has == vis or [not h for h in has] == vis:
                    cands.append((n, 2.5, "shown_when" if has == vis else "hidden_when", {kk for kk in opt if kk[0] == st["id"]},
                                  "stock: %s exactly when this station is loaded" % ("shown" if has == vis else "hidden")))
                    break
            if hide:
                # without geometry a store that merely coincides with the part's absence is weak evidence
                cands.append((score(hide, False), 2 if geo_ok else 3.5, "hidden_when", hide,
                              src + ": visible unless a store that replaces it is loaded"))
            allf = set().union(*(lo["feat"] for lo in los))
            for ft in sorted(allf, key=str):
                has = [ft in lo["feat"] for lo in los]
                if has == vis or [not h for h in has] == vis:
                    cands.append((n, 2.2, "preset", set(), "no store uses it; follows the base stock loadout (%s %s)"
                                  % ("visible where" if has == vis else "hidden where", _feature_text(ft))))
                    break
            cands.append((sum(v == vis[0] for v in vis), 4, "fixed", set(),
                          "no store or loadout key explains it: kept as in the first stock loadout (%s)" % los[0]["label"]))
            best = max(cands, key=lambda c: (c[0], -c[1]))
            _, _, mode, keys, basis = best
            rule.update(mode=mode, basis=basis)
            if mode == "shown_when":
                rule["default"] = "hidden"
                why["show"] = set(keys)
            elif mode == "hidden_when":
                rule["default"] = "visible"
                why["hide"] = set(keys)
            rule["default_hidden"] = rule["default"] == "hidden"
        rules.append(rule)
        info[p] = why

    by_name = {r["name"]: r for r in rules}
    # ---- chains: a part that stock always shows together with a touching part supports it (rack on pylon)
    if have_geo:
        for _ in range(3):
            grew = False
            for q, r in by_name.items():
                if not info[q]["show"]:
                    continue
                vq = [q not in lo["hide"] for lo in los]
                for p in sorted(touch_pairs.get(q, ())):
                    rp = by_name.get(p)
                    if rp is None or (rp["mode"] == "fixed" and rp["default"] == "visible"):
                        continue
                    vp = [p not in lo["hide"] for lo in los]
                    if any(vq) and all(b for a, b in zip(vq, vp) if a):
                        add = info[q]["show"] - info[p]["show"]
                        if add:
                            info[p]["show"] |= add
                            info[p]["hide"] -= add
                            for k in add:
                                info[p]["forced"].setdefault(k, "chain:" + q)
                            if rp["mode"] in ("fixed", "hidden_when") and not info[p]["hide"]:
                                rp.update(mode="shown_when", default="hidden", default_hidden=True)
                            grew = True
            if not grew:
                break

    # ---- rack models (TASK_349b, geometry only): a rack's own model is shown only by the options that use that rack at its
    #      spot (station within NEAR_STATION or stores within TOUCH), by stores parented to it and by stores that hang on it
    #      (within TOUCH: a shoulder station's store, or a model the author named after a rack and uses as the pylon of other
    #      stores - plaaf_j-16 MER_rack_C, which stock shows with every heavy store on L3 / R3 and hides the outer pylon for).
    #      Stock evidence from any other option (a loadout that fails to hide it) no longer counts.
    rack_users, rack_dropped = {}, {}
    if have_geo:
        for p in names:
            key = rack_key(p)
            near_st = set(facts["near"].get(p, []))
            users = {k for k, o in opt.items() if key and key in option_rack_keys(o) and (k[0] in near_st or hangs(p, k))}
            if not users:
                continue
            rack_users[p] = users
            keep = {k for k in info[p]["show"]
                    if k in users or parent_of[k] == p or hangs(p, k)}
            dropped = info[p]["show"] - keep
            if dropped:
                rack_dropped[p] = sorted(dropped)
                info[p]["show"] = keep
                for k in dropped:
                    info[p]["forced"].pop(k, None)
                if not keep and by_name[p]["mode"] == "shown_when":
                    by_name[p]["basis"] += "; rack model: none of the options that use the rack is loaded in stock"
                else:
                    by_name[p]["basis"] += "; rack model: shown only with the rack"

    def rack_ok(n, k):
        return n not in rack_users or k in rack_users[n] or hangs(n, k)

    # ---- overrides.json kind "part_rule" (TASK_350): reviewed false evidence - these options do not show the part (a store that
    #      would then float is still caught by the sweep below)
    rule_overrides = []
    for ov in part_rule_overrides(ac["name"]):
        p = ov.get("part", "")
        if p not in by_name:
            continue
        for k in sorted(info[p]["show"]):
            o = opt[k]
            stores_k = {v["store"] for v in o["variants"] if v["store"]}
            if (not ov.get("stations") or k[0] in ov["stations"]) and (not ov.get("store") or ov["store"] in stores_k):
                info[p]["show"].discard(k)
                info[p]["forced"].pop(k, None)
                rule_overrides.append({"part": p, "station": k[0], "option": k[1], "reason": ov.get("reason", "")})
        if any(x["part"] == p for x in rule_overrides) and "overrides.json" not in by_name[p]["basis"]:
            by_name[p]["basis"] += "; overrides.json: %s" % ov.get("reason", "")

    # ---- floating sweep: every option alone; a carrier counts only if the rules show it whatever else is loaded
    def sure_visible(p, k):
        base, isl = split.island_station(p)
        if isl in split.SIDES:   # TASK_350: a side half is there only with a store of its own side that shows the part
            return side_of.get(k[0], "C") in (isl, "C") and sure_visible(base, k)
        if isl is not None:      # an island of a split part is there only with its own station loaded (TASK_344b)
            return isl in members_of.get(k[0], ()) and sure_visible(base, k)
        r = by_name.get(p)
        if r is None:
            return True
        if k in info[p]["show"]:
            return True
        return r["mode"] == "fixed" and r["default"] == "visible" and not info[p]["hide"]

    floating, additions, internal = [], [], []
    for k, o in sorted(opt.items()):
        if parent_of[k] in by_name and k not in info[parent_of[k]]["show"]:
            p = parent_of[k]
            info[p]["show"].add(k)
            info[p]["hide"].discard(k)
            info[p]["forced"][k] = "parent"
            if by_name[p]["mode"] == "fixed":
                by_name[p].update(mode="shown_when", default="hidden", default_hidden=True)
            additions.append({"station": k[0], "option": k[1], "part": p, "reason": "parent",
                              "detail": "Station%d of weapon system %d is parented to %s" % (o["station"], o["system"], p)})
        r = row(k)
        if r is None:
            continue
        if r["fixed"] <= TOUCH or any(d <= TOUCH and sure_visible(n, k) for n, d in r["parts"].items()):
            continue
        def shown_with(n):
            kk, nn = k, n
            if k in mirrored:                  # TASK_350: an added mirror option: its source with the mirror-named part
                kk, nn = mirrored[k], mirror_mod.mirror_name(n, sub_all)
            a = sum(1 for lo in los if kk in lo["keys"] and nn not in lo["hide"])
            b = sum(1 for lo in los if kk in lo["keys"])
            return a / b if b else 0.0

        def foreign_rack(n):
            """TASK_350: n is the own model of a rack this option does not use (F/A-18D BRU_55_Right under the AIM-9 on the
            composite rack 1.12, 1 mm away): a non-rack part the store touches as closely carries it first.  Names compared
            with '-' read as '_' (part BRU_55_Right, group BRU-55)."""
            users = rack_users.get(n)
            if users is None:
                key = rack_key(n).replace("-", "_")
                near_st = set(facts["near"].get(n, []))
                users = {kk for kk, oo in opt.items() if key and key in {x.replace("-", "_") for x in option_rack_keys(oo)}
                         and (kk[0] in near_st or hangs(n, kk))}
                if not users:
                    return 0
            return 0 if k in users else 1

        cands = sorted((-shown_with(n), foreign_rack(n), d, n) for n, d in r["parts"].items() if d <= TOUCH and n in by_name and rack_ok(n, k))
        if not cands and not any(d <= GAP and sure_visible(n, k) for n, d in r["parts"].items()) and r["fixed"] > GAP:
            # nothing within reach: a hidden part within the modeling-gap distance still carries it
            cands = sorted((-shown_with(n), foreign_rack(n), d, n) for n, d in r["parts"].items() if d <= GAP and n in by_name and rack_ok(n, k))
        if cands:
            _, _, d, n = cands[0]
            info[n]["show"].add(k)
            info[n]["hide"].discard(k)
            info[n]["forced"][k] = "hangs"
            rn = by_name[n]
            if rn["mode"] == "fixed":
                rn.update(mode="shown_when", default="hidden", default_hidden=True,
                          basis=rn["basis"] + "; shown for stores that hang on it (geometry)")
            elif "geometry" not in rn["basis"]:
                rn["basis"] += "; shown for stores that hang on it (geometry)"
            additions.append({"station": k[0], "option": k[1], "part": n, "reason": "hangs",
                              "detail": "the store hangs on %s (%.2f m) and on nothing else that is always shown" % (n, d)})
            continue
        near = min([r["fixed"]] + [d for n, d in r["parts"].items() if sure_visible(n, k)])
        rec = {"station": k[0], "option": k[1], "nearest_m": round(near, 3) if near < FAR else -999.0,
               "detail": "nearest visible airframe %s; no optional part within %.2f m"
                         % ("%.2f m" % near if near < FAR else "beyond 0.10 m", TOUCH)}
        if k[0] in bay_st:
            internal.append(rec)
        elif near <= GAP:
            rec["detail"] = "sits %.2f m off the airframe (stock modeling gap), no optional part closer" % near
            internal.append(dict(rec, kind="gap"))
        else:
            floating.append(rec)

    # ---- TASK_353 (B): a one-sided part (every island on one side of the centerline, aircraft frame; placed parts included) is not
    #      shown by the other wing's stations: when its show set names stations of both wings, the other wing's entries are dropped
    #      unless that store hangs on the part (within TOUCH, carried by it in the floating sweep above, or parented to it)
    wrong_wing = []
    psides = (facts.get("part_sides") or {}) if have_geo else {}
    for p in names:
        ps = psides.get(p)
        if split.side_class(ps) != "one_sided":
            continue
        own = "L" if ps["L"] else "R"
        keys = info[p]["show"]
        if {side_of.get(k[0], "C") for k in keys} & {"L", "R"} != {"L", "R"}:
            continue
        other = sorted(k for k in keys if side_of.get(k[0], "C") not in (own, "C"))
        kept = [k for k in other if hangs(p, k) or info[p]["forced"].get(k) in ("hangs", "parent") or parent_of[k] == p]
        drop = [k for k in other if k not in kept]
        for k in drop:
            keys.discard(k)
            info[p]["forced"].pop(k, None)
        if drop:
            by_name[p]["basis"] += "; one-sided part (%s wing): the other wing's stores do not show it" % ("left" if own == "L" else "right")
        wrong_wing.append({"part": p, "side": own, "dropped": ["%s=%s" % k for k in drop],
                           "kept_by_geometry": ["%s=%s" % k for k in kept]})

    for r in rules:
        w = info[r["name"]]
        r["shown_when"] = _compress(sorted(w["show"]), stations)
        r["hidden_when"] = _compress(sorted(w["hide"]), stations)
        r["show_with"] = [c["station"] for c in r["shown_when"] if not c["option"] and c["group"] == "*"]
    add_rack_conditions(rules, stations)

    # ---- validation against every stock preset (base loadout = the preset itself) -----------------------
    bad, n_diff = 0, 0
    reasons = {}
    for lo in los:
        diffs = 0
        for r in rules:
            want = r["name"] not in lo["hide"]
            got = part_visible(r, lo["picks"], lo["hide"])
            if got == want:
                continue
            diffs += 1
            w = info[r["name"]]
            held = sorted(k for k in lo["keys"] if k in w["show"])
            if want:
                if not lo["keys"]:
                    reason = "stock_shows_on_bare_aircraft"
                    detail = "stock shows it in a loadout with no store at all"
                elif any(cond_holds(c, lo["picks"]) for c in r["hidden_when"]):
                    reason = "stock_shows_with_replacing_store"
                    detail = "stock shows it although a store that replaces it elsewhere is loaded"
                elif r["mode"] == "fixed":
                    reason = "cosmetic"
                    detail = "stock changes it between loadouts; no store or loadout key explains it"
                else:
                    reason = "stock_shows_unused"
                    detail = "stock shows it although none of the stores that use it is loaded"
            else:
                forced = [w["forced"][k] for k in held if k in w["forced"]]
                if any(f == "parent" for f in forced):
                    reason = "stock_hides_parent"
                    detail = "stock hides it although a loaded station is parented to it (its stores are invisible in stock)"
                elif any(f == "hangs" for f in forced):
                    reason = "stock_leaves_store_floating"
                    detail = "stock hides it although %s hangs on it" % ", ".join("%s=%s" % k for k in held if w["forced"].get(k) == "hangs")
                elif forced:
                    reason = "stock_hides_support"
                    detail = "stock hides it although the part it supports (%s) is shown" % forced[0].split(":", 1)[1]
                elif lo["name"] == "Empty":
                    reason = "empty_loadout"
                    detail = "stock hides it only in the Empty loadout"
                elif r["mode"] == "fixed":
                    reason = "cosmetic"
                    detail = "stock changes it between loadouts; no store or loadout key explains it"
                elif r["mode"] == "hidden_when" and not held:
                    reason = "stock_hides_without_replacing_store"
                    detail = "stock hides it although none of the stores that replace it is loaded"
                elif any(needs(r["name"], k) for k in held):
                    reason = "stock_leaves_store_floating"
                    detail = "stock hides it although %s hangs on it" % ", ".join("%s=%s" % k for k in held if needs(r["name"], k))
                elif held:
                    reason = "stock_hides_used"
                    detail = "stock hides it although %s, which uses it in the other stock loadouts, is loaded" \
                             % ", ".join("%s=%s" % k for k in held)
                else:
                    reason = "other"
                    detail = "rule shows it, stock hides it"
            reasons[reason] = reasons.get(reason, 0) + 1
            r["differs"].append({"loadout": lo["label"], "stock": "visible" if want else "hidden",
                                 "rule": "visible" if got else "hidden", "reason": reason, "detail": detail})
        n_diff += diffs
        if diffs:
            bad += 1
    for r in rules:
        r["exact"] = not r["differs"]
    # ---- split part (TASK_344b): every store of an island's station must hang on its OWN island; stores of other stations
    #      within the margin of an island are blocked by the island's station (split.add_blocks)
    split_report = None
    if have_geo and facts.get("split") and facts["split"].get("islands"):
        sp_name = facts["split"]["part"]
        own, blocks = [], []
        for isl in facts["split"]["islands"]:
            iname = sp_name + split.SEP + isl["station"]
            for k in sorted(opt):
                r = row(k)
                if r is None:
                    continue
                d = r["parts"].get(iname, FAR)
                if isl["station"] in members_of.get(k[0], ()):
                    others = [r["parts"].get(sp_name + split.SEP + o["station"], FAR) for o in facts["split"]["islands"] if o is not isl]
                    own.append({"station": k[0], "option": k[1], "island_m": d, "other_islands_m": min(others) if others else FAR,
                                "carried": d <= TOUCH})
                elif d <= config.MARGIN_M:
                    blocks.append({"station": k[0], "option": k[1], "island": isl["station"], "distance_m": d})
        split_report = {"part": sp_name, "islands": facts["split"]["islands"], "own": own, "blocks": blocks,
                        "not_carried": [x for x in own if not x["carried"]]}
    # ---- side-split parts (TASK_350, AV-8B+): every store that hangs on the whole part hangs on the half of its OWN side
    side_report = None
    if have_geo and facts.get("side_split"):
        side_report = []
        for inf in facts["side_split"]:
            r0 = by_name.get(inf["part"])
            if r0 is None or inf.get("error"):
                side_report.append({"part": inf["part"], "error": inf.get("error") or "no rule", "sides": []})
                continue
            sts = split.side_stations(r0, stations)
            sides = []
            for sd in split.SIDES:
                own, wrong = [], []
                for k in sorted(opt):
                    rr = row(k)
                    if rr is None or rr["parts"].get(inf["part"], FAR) > TOUCH:
                        continue
                    d_own = rr["parts"].get(inf["part"] + split.SEP + sd, FAR)
                    if side_of.get(k[0], "C") == sd:
                        own.append({"station": k[0], "option": k[1], "half_m": d_own, "carried": d_own <= TOUCH})
                    elif side_of.get(k[0], "C") != "C" and d_own <= TOUCH:
                        wrong.append({"station": k[0], "option": k[1], "half_m": d_own})
                sides.append({"side": sd, "stations": sts[sd], "own": own, "not_carried": [x for x in own if not x["carried"]],
                              "other_side_touching": wrong})
            side_report.append({"part": inf["part"], "error": "", "sides": sides})
    report = {"presets": len(los), "presets_reproduced": len(los) - bad, "differences": n_diff, "reasons": reasons,
              "floating": floating, "internal_or_gap": internal, "geometry_additions": additions, "geometry": have_geo,
              "parts": len(rules),
              "by_mode": {m: sum(1 for r in rules if r["mode"] == m) for m in ("shown_when", "hidden_when", "preset", "fixed")},
              "differs": [dict(d, part=r["name"]) for r in rules for d in r["differs"]], "split": split_report, "side_split": side_report, "rule_overrides": rule_overrides,
              "wrong_wing": wrong_wing,
              "rack_models": {p: {"users": len(rack_users[p]), "dropped": ["%s=%s" % k for k in rack_dropped.get(p, [])]}
                              for p in sorted(rack_users)}}
    return rules, report
