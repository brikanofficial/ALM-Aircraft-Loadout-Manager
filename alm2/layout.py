"""layout: the compact Loadout tab's station row and the "Internal stores" pop-up (TASK_34, FORMAT.md 13, revision 7).

Station grouping (the rule, applied per side - left, center and right are never mixed):
  * candidates are the external stations (kind not `bay` / `buoy`); more than MAX_SAME_SPOT stations at one lateral spot
    (Tornado MW-1 dispenser stations) are internal-stores positions, not row squares;
  * stations are taken biggest first (size = families offered, then options, capacity, heaviest option; ties: front first);
  * a station becomes a SIDE SLOT of an already placed main square of its side when
      - it sits at the same lateral spot (within SAME_LATERAL_M sideways and SAME_HEIGHT_M in height: fore / aft mounts
        such as the F-14 Phoenix / Sparrow stations), or
      - it is within SLOT_LATERAL_M sideways of a strictly bigger main AND clashes with it: an enforced `conflicts` row
        between the two, or a generated count arrangement (count-table entry not verbatim stock) whose `clears` names
        the other station.  A clash that stock itself loads (`enforce` false, e.g. the A-7E tank + AIM-9) does not count:
        stock treats the two as independent pylons;
    the nearest such main wins; otherwise the station is a main square;
  * mains are shown in sheet order (left tip -> right tip); side slots under their main, left to right (front first at equal x);
  * TASK_348: a side slot more than FORWARD_SLOT_M in front of its pylon is a main square of its own (placed by lateral position;
    on a tie on the pylon's outboard side), so the side slots are the rear mounts;
  * bay stations (and crowded stations) are one Bay square at the fuselage center, the sonobuoy pool a small square under it
    (its own square when there is no bay).
Revision 8 (TASK_34 addendum 1):
  * ROCKET PODS: stations whose every option is ONE aerial rocket (a tube) and that chain at one lateral spot on a side (same-spot
    rule between tubes, at least MIN_POD) form one pod: a single choice per rocket store ("SNEB pod ×5") that fills every tube,
    shown as a side slot under the nearest main of its side; such tubes never count as crowded (the Gazelle stays in the row);
  * internal-stores positions say whether they are a real bay (`bay`) or a multi-station rack / dispenser group (`rack`): the
    pop-up's tab reads "Bomb bay" / "Bomb rack";
  * BAY SUBSETS: an internal-stores position whose family offers only some counts (stock groups: S-3A Mk 46 x2, F-35C GBU-53 x4)
    gets the missing smaller counts as in-memory arrangements made of the next larger entry's own positions / attachments;
  * preset names carry no nation suffix (the plugin shows only the presets of the unit's own nation).
Revision 9 (TASK_34 addendum 2): internal-stores positions at the same lateral x and fore/aft z but different heights form a STACK
COLUMN (`bay.columns`, position `column`): a column holds ONE store type, filling every level that takes it together (pairs on a
two-level bay); a store only some levels take goes on those levels alone. Bay subsets are no longer made from a group whose own
positions are stacked vertically (such a group loads whole). Stock presets that break the column rule are listed (`bay.stock_breaks`)."""
import copy
import re

SLOT_LATERAL_M = 0.70
# TASK_349 (plugin 3.4.8): stations shown as ONE square ("L2/3"): the union of their stores, each store on its own game station,
# loading one empties the others. Game stations "k.j" per set, primary first. F-14 only (the user's request).
MERGES = {n: [("2.1", "1.5"), ("2.2", "1.6")] for n in ("usn_f-14a", "usn_f-14b", "iriaf_f-14a")}
FORWARD_SLOT_M = 0.50            # TASK_348: a side slot this far IN FRONT of its pylon is its own top-row station
X_TIE_M = 0.02                   # lateral positions this close count as a tie when such a station is placed in the row
SAME_LATERAL_M, SAME_HEIGHT_M = 0.12, 0.40
MAX_SAME_SPOT = 4
MIN_POD = 2                      # rocket tubes chained at one spot that make a pod
STACK_X_M, STACK_Z_M, STACK_DY_M = 0.05, 0.10, 0.10   # stack column: same x / z within these, levels at least STACK_DY_M apart
STACK_UNITS = (0.05 / 67.2, 0.10 / 67.2, 0.10 / 67.2)  # the same in game units (group positions)
MAP_ROW_M = 0.15                 # bay positions within this fore-aft distance share a row of the pop-up's map
RULE_TEXT = ("side slot = same lateral spot (<= %.2f m sideways, < %.2f m in height) as a main, or within %.2f m sideways of a "
             "strictly bigger main of the same side that it clashes with (enforced conflict or a generated arrangement's clears); "
             "biggest first, nearest main wins" % (SAME_LATERAL_M, SAME_HEIGHT_M, SLOT_LATERAL_M))

CLUSTER = re.compile(r"rockeye|cbu|bl-?755|rbk|bk90|kb44|mw-?1|bme-?330", re.I)
PARA = re.compile(r"para", re.I)


def short_name(name):
    """'Left 7' -> 'L7', 'Center' -> 'C', 'Center 2' -> 'C2', 'Bay 3' -> 'B3', 'Buoys passive' -> 'SBP'."""
    n = (name or "").strip()
    m = re.match(r"^(Left|Right|Centre|Center|Bay)\s*(\d*)$", n, re.I)
    if m:
        return {"left": "L", "right": "R", "centre": "C", "center": "C", "bay": "B"}[m.group(1).lower()] + m.group(2)
    m = re.match(r"^Buoys\s+(\w+)\s*(\d*)$", n, re.I)
    if m:
        return "SB" + m.group(1)[0].upper() + m.group(2)
    return n


def store_category(name, stores, depth=0):
    """Category chip of a store for the pop-up's "Add" pane."""
    rec = stores.get(name) or {}
    t = (rec.get("type") or "").lower()
    if t == "torpedo":
        return "Torpedo"
    if t == "airdepthcharge":
        return "Depth charge"
    if t == "sonobuoy":
        return "Sonobuoy"
    if t == "paratrooper" or (t == "bomb" and rec.get("warhead") == -1 and PARA.search(name)):
        return "Paratrooper"
    if t == "bomb":
        if rec.get("has_submunition") or rec.get("warhead") == 4 or CLUSTER.search(name):
            return "Cluster"
        return "Guided" if rec.get("guidance") else "Bomb"
    if t == "missile":
        return "Missile"
    if t == "aerialrocket":
        return "Rocket"
    if t == "fueltank":
        return "Fuel tank"
    if t == "container":
        if rec.get("supply"):
            return "Supply"
        if rec.get("round") and depth < 2:
            return store_category(rec["round"], stores, depth + 1)
        return "Pod"
    return t.capitalize() if t else "Other"


def family_category(fam, stores):
    """Category of a sheet family: its newest version's (the default the player sees first)."""
    if fam.get("type") == "part":          # 3.7.19: a part store (alm2/partstores.py) is no ammunition file: its own category
        return fam.get("category") or "Pod"
    vs = [v["store"] for v in fam.get("versions", []) if v.get("store")]
    cats = [store_category(s, stores) for s in vs]
    if not cats:
        return store_category(fam.get("id", ""), stores)
    # one category for the family: the most common, newest wins a tie
    best = max(set(cats), key=lambda c: (cats.count(c), max(i for i, x in enumerate(cats) if x == c)))
    return best


def _size(st):
    mass = max([v.get("mass_kg", 0.0) for o in st["options"] for v in o.get("variants", [])] + [0.0])
    fams = [f for f in st.get("families") or [] if f.get("options", True)]  # TASK_366: chart-added families (options []) do not regroup
    return (len(fams) or len(st["options"]) - 1, len(st["options"]) - 1, st.get("capacity", 0), round(mass, 1))


def clashes(sheet):
    """Unordered station pairs that clash for the grouping rule."""
    out = set()
    for c in sheet.get("conflicts", []):
        if c.get("enforce"):
            out.add(frozenset((c["a"], c["b"])))
    for st in sheet["stations"]:
        for f in st.get("families") or []:
            if not f.get("options", True):
                continue                            # TASK_366: a chart-added family's clears do not regroup the compact row
            for e in f.get("counts") or []:
                if e.get("source") == "stock":
                    continue
                for c in e.get("clears") or []:
                    if c.get("station") and c["station"] != st["id"]:
                        out.add(frozenset((st["id"], c["station"])))
    return out


def same_spot(a, b):
    return abs(a["pos_m"][0] - b["pos_m"][0]) < SAME_LATERAL_M and abs(a["pos_m"][1] - b["pos_m"][1]) < SAME_HEIGHT_M


def rocket_only(st):
    """Every option is ONE aerial rocket (a single-rocket tube)."""
    opts = st["options"][1:]
    if not opts:
        return False
    for o in opts:
        stores = [v for v in o.get("variants", []) if v.get("store")]
        if o.get("count", 1) != 1 or not stores or any((v.get("type") or "").lower() != "aerialrocket" for v in stores):
            return False
    return True


def pods_of(stations):
    """Rocket pods: rocket-only tubes chained by the same-spot rule on one side, at least MIN_POD of them; sheet order."""
    tubes = [s for s in stations if s["kind"] not in ("bay", "buoy") and rocket_only(s)]
    seen, out = set(), []
    for a in sorted(tubes, key=lambda s: s["order"]):
        if a["id"] in seen:
            continue
        comp, i = [a], 0
        seen.add(a["id"])
        while i < len(comp):
            for b in tubes:
                if b["id"] not in seen and b["side"] == comp[i]["side"] and same_spot(comp[i], b):
                    comp.append(b)
                    seen.add(b["id"])
            i += 1
        if len(comp) >= MIN_POD:
            out.append(sorted(comp, key=lambda s: s["order"]))
    return out


def store_label(store):
    s = store or ""
    return (s.split("_", 1)[1] if "_" in s else s).upper()


def pod_choices(tubes):
    """One choice per rocket store every tube offers: [{name, store, picks}]."""
    sets = [{v["store"] for o in t["options"][1:] for v in o.get("variants", []) if v.get("store")} for t in tubes]
    common = sorted(set.intersection(*sets)) if sets else []
    out = []
    for store in common:
        picks = []
        for t in tubes:
            o = next(o for o in t["options"][1:] if any(v.get("store") == store for v in o.get("variants", [])))
            picks.append({"station": t["id"], "option": o["id"]})
        out.append({"name": "%s pod ×%d" % (store_label(store), len(tubes)), "store": store, "picks": picks})
    if not out:
        out.append({"name": "Rocket pod ×%d" % len(tubes), "store": "",
                    "picks": [{"station": t["id"], "option": t["options"][1]["id"]} for t in tubes]})
    return out


def crowded(stations, exclude=()):
    """External stations of a same-spot cluster larger than MAX_SAME_SPOT (internal-stores positions); pod tubes excluded."""
    ext = [s for s in stations if s["kind"] not in ("bay", "buoy") and s["id"] not in exclude]
    out = set()
    for s in ext:
        cl = [t for t in ext if same_spot(s, t)]
        if len(cl) > MAX_SAME_SPOT:
            out.update(t["id"] for t in cl)
    return out


def group(sheet):
    """-> (mains in row order, {slot id: main id}, set of crowded ids, pods [[tube stations]], {pod index: main id})."""
    stations = sheet["stations"]
    pods = pods_of(stations)
    tube_ids = {s["id"] for p in pods for s in p}
    crowd = crowded(stations, tube_ids)
    cands = [s for s in stations if s["kind"] not in ("bay", "buoy") and s["id"] not in crowd and s["id"] not in tube_ids]
    clash = clashes(sheet)
    by_id = {s["id"]: s for s in stations}
    # revision 10: mirror-aware - a paired station is judged on the pair's average lateral position and size, the left side and the
    # center are grouped first and every paired right station copies its partner's decision
    def ex(s):
        p = by_id.get(s.get("pair") or "")
        if p is None:
            return s["pos_m"][0]
        a = (abs(s["pos_m"][0]) + abs(p["pos_m"][0])) / 2
        return a if s["pos_m"][0] > 0 else -a

    def size(s):
        p = by_id.get(s.get("pair") or "")
        return max(_size(s), _size(p)) if p is not None else _size(s)

    def clashing(a, b):
        if frozenset((a["id"], b["id"])) in clash:
            return True
        pa, pb = by_id.get(a.get("pair") or ""), by_id.get(b.get("pair") or "")
        return pa is not None and pb is not None and frozenset((pa["id"], pb["id"])) in clash

    def spot(a, b):
        return abs(ex(a) - ex(b)) < SAME_LATERAL_M and abs(a["pos_m"][1] - b["pos_m"][1]) < SAME_HEIGHT_M

    def decide(order, mains, slot_of):
        for s in order:
            best, best_dx = None, 9e9
            for m in mains:
                if m["side"] != s["side"]:
                    continue
                dx = abs(ex(s) - ex(m))
                ok = spot(s, m) or (dx <= SLOT_LATERAL_M and size(m) > size(s) and clashing(s, m))
                if ok and dx < best_dx:
                    best, best_dx = m, dx
            if best is not None:
                slot_of[s["id"]] = best["id"]
            else:
                mains.append(s)

    key = lambda s: tuple(-x for x in size(s)) + (-s["pos_m"][2], abs(s["pos_m"][0]), s["order"])
    mains, slot_of = [], {}
    decide(sorted([s for s in cands if s["side"] != "R"], key=key), mains, slot_of)
    cand_ids = {s["id"] for s in cands}
    rest = []
    for s in sorted([s for s in cands if s["side"] == "R"], key=key):
        p = by_id.get(s.get("pair") or "")
        if p is None or p["id"] not in cand_ids:
            rest.append(s)
        elif p["id"] in slot_of:
            pm = by_id[slot_of[p["id"]]]
            mm = by_id.get(pm.get("pair") or "")
            if mm is not None and mm["id"] in cand_ids and mm["side"] == "R":
                slot_of[s["id"]] = mm["id"]
                if mm not in mains and mm["id"] not in slot_of:
                    mains.append(mm)
            else:
                rest.append(s)
        else:
            if s not in mains:
                mains.append(s)
    decide([s for s in rest if s["id"] not in slot_of and s not in mains], mains, slot_of)
    for sid in list(slot_of):                      # a main that became a slot later, or a slot whose main is not a main
        if by_id[slot_of[sid]]["id"] in slot_of or by_id[slot_of[sid]] not in mains:
            del slot_of[sid]
            if by_id[sid] not in mains:
                mains.append(by_id[sid])
    mains = [m for m in mains if m["id"] not in slot_of]
    mains.sort(key=lambda s: s["order"])
    # TASK_348 (plugin 3.4.8): a side slot more than FORWARD_SLOT_M in front of its pylon (pos_m z larger) is its own top-row
    # station - the second row keeps the rear mounts.  Placed by lateral position among the mains; on an x tie on its pylon's
    # outboard side (left of it for L, right of it for R, before it for a center station)
    promoted = {sid: mid for sid, mid in slot_of.items() if by_id[sid]["pos_m"][2] - by_id[mid]["pos_m"][2] > FORWARD_SLOT_M}
    for sid in sorted(promoted, key=lambda i: by_id[i]["order"]):
        del slot_of[sid]
        s, pylon = by_id[sid], by_id[promoted[sid]]
        xs, idx = s["pos_m"][0], len(mains)
        for k, m in enumerate(mains):
            xm = m["pos_m"][0]
            if xm > xs + X_TIE_M:
                idx = k
                break
            if abs(xm - xs) <= X_TIE_M:
                if m is pylon:
                    if s["side"] == "R":
                        continue
                    idx = k
                    break
                if m["order"] > s["order"]:
                    idx = k
                    break
        mains.insert(idx, s)
    pod_main = {}
    for i, p in enumerate(pods):
        x = sum(s["pos_m"][0] for s in p) / len(p)
        same = [m for m in mains if m["side"] == p[0]["side"]] or mains
        if same:
            pod_main[i] = min(same, key=lambda m: (abs(m["pos_m"][0] - x), m["order"]))["id"]
    return mains, slot_of, crowd, pods, pod_main


def _picks_part(preset, ids):
    return sorted((p["station"], p["option"]) for p in preset["picks"] if p["station"] in ids and p["option"] != "empty")


def internal_presets(sheet, ids):
    """Stock loadouts' parts on the given stations (bay or buoy), duplicates merged, in stock order."""
    out, seen = [], {}
    for p in sheet["presets"]:
        part = _picks_part(p, ids)
        if not part:
            continue
        key = tuple(part)
        lo = p["name"] + ("@" + p["nation"] if p.get("nation") else "")
        label = p["name"]
        if key in seen:
            e = out[seen[key]]
            if label not in e["names"]:
                e["names"].append(label)
            e["loadouts"].append(lo)
            continue
        seen[key] = len(out)
        out.append({"name": "", "names": [label], "loadouts": [lo], "picks": [{"station": s, "option": o} for s, o in part]})
    for e in out:
        e["name"] = " / ".join(e["names"][:3]) + (" +%d" % (len(e["names"]) - 3) if len(e["names"]) > 3 else "")
        del e["names"]
    return out


def bay_positions(sheet, bay_ids):
    """Bay positions for the pop-up's map, seen from above: one map row per fore-aft position (front row first, positions
    within MAP_ROW_M fore-aft share a row), left to right inside a row (upper before lower at equal x)."""
    by_id = {s["id"]: s for s in sheet["stations"]}
    pos = []
    for sid in bay_ids:
        st = by_id[sid]
        acc = []
        for f in st.get("families") or []:
            counts = sorted({e["count"] for e in f.get("counts") or [] if e.get("offered")})
            if not counts:
                counts = sorted({o.get("family_count") or o.get("count") or 1 for o in st["options"] if o["id"] in f.get("options", [])}) or [1]
            acc.append({"family": f["family"], "counts": counts})
        pos.append({"station": sid, "short": short_name(st["name"]), "kind": "bay" if st["kind"] == "bay" else "rack",
                    "x_m": st["pos_m"][0], "y_m": st["pos_m"][1], "z_m": st["pos_m"][2],
                    "accepts": acc, "map_row": 0, "map_col": 0})
    rows = []
    for p in sorted(pos, key=lambda p: -p["z_m"]):
        if rows and abs(rows[-1][0]["z_m"] - p["z_m"]) <= MAP_ROW_M:
            rows[-1].append(p)
        else:
            rows.append([p])
    for r, row in enumerate(rows):
        for c, p in enumerate(sorted(row, key=lambda p: (round(p["x_m"], 2), -p["y_m"]))):
            p["map_row"], p["map_col"] = r, c
    pos.sort(key=lambda p: (p["map_row"], p["map_col"]))
    col_of = {sid: c["id"] for c in stack_columns(pos) for sid in c["stations"]}
    for p in pos:
        p["column"] = col_of.get(p["station"], "")
    return pos


def bay_block(sheet, bay_ids):
    pos = bay_positions(sheet, bay_ids)
    cols = stack_columns(pos)
    return {"positions": pos, "columns": cols, "presets": internal_presets(sheet, set(bay_ids)), "stock_breaks": stock_breaks(sheet, cols)}


def build_layout(sheet):
    """-> the sheet's `layout` block; also sets the station fields short / row / slot_of / row_order / slot_order."""
    stations = sheet["stations"]
    mains, slot_of, crowd, pods, pod_main = group(sheet)
    by_id = {s["id"]: s for s in stations}
    bay_ids = [s["id"] for s in sorted(stations, key=lambda s: s["order"]) if s["kind"] == "bay" or s["id"] in crowd]
    add_bay_subsets(sheet, set(bay_ids))
    side_n = {}
    pod_list = []
    for i, p in enumerate(pods):
        side = p[0]["side"]
        side_n[side] = side_n.get(side, 0) + 1
        pod_list.append({"id": "POD%s%d" % (side, side_n[side]), "short": side + "P", "side": side, "main": pod_main.get(i, ""),
                         "stations": [s["id"] for s in p], "choices": pod_choices(p)})
    for side in side_n:
        if side_n[side] > 1:
            k = 0
            for pd in pod_list:
                if pd["side"] == side:
                    k += 1
                    pd["short"] = side + "P" + str(k)
    buoy_ids = [s["id"] for s in sorted(stations, key=lambda s: s["order"]) if s["kind"] == "buoy"]
    row = []
    for m in mains:
        slots = sorted((by_id[i] for i, mm in slot_of.items() if mm == m["id"]), key=lambda s: (s["pos_m"][0], -s["pos_m"][2]))
        row.append({"kind": "station", "station": m["id"], "short": short_name(m["name"]), "side": m["side"],
                    "slots": [s["id"] for s in slots], "pods": [pd["id"] for pd in pod_list if pd["main"] == m["id"]]})
    merged = []
    by_member = {"%d.%d" % (m["system"], m["station"]): s for s in stations for m in s.get("members", [])}
    for keys in MERGES.get(sheet.get("aircraft", ""), []):
        mem = [by_member.get(k) for k in keys]
        if any(m is None for m in mem):
            continue
        items = [next((r for r in row if r["station"] == m["id"]), None) for m in mem]
        if items[0] is None or any(it is None for it in items[1:]):
            continue                                    # every member must be a main square of its own
        main = items[0]
        nums = [re.sub(r"^\D+", "", short_name(m["name"])) for m in mem]
        word = re.sub(r"\s*\d+$", "", mem[0]["name"])
        main["short"] = short_name(mem[0]["name"]).rstrip("0123456789") + "/".join(nums)
        main["name"] = word + " " + "/".join(nums)
        main["merged"] = [m["id"] for m in mem]
        for it in items[1:]:
            main["slots"] += [x for x in it["slots"] if x not in main["slots"]]
            main["pods"] += [x for x in it["pods"] if x not in main["pods"]]
            row.remove(it)
        merged.append({"main": mem[0]["id"], "stations": [m["id"] for m in mem], "short": main["short"], "name": main["name"]})
    center = next((i for i, r in enumerate(row) if r["side"] != "L"), len(row))
    extra = []
    kinds = {"bay" if by_id[i]["kind"] == "bay" else "rack" for i in bay_ids}
    bay_label = "" if not kinds else "Bomb bay" if kinds == {"bay"} else "Bomb rack" if kinds == {"rack"} else "Bomb bay / rack"
    if bay_ids:
        extra.append({"kind": "bay", "station": "", "short": "Rack" if kinds == {"rack"} else "Bay", "side": "C", "slots": [], "pods": []})
    if buoy_ids and not bay_ids:
        extra.append({"kind": "buoys", "station": "", "short": "Buoys", "side": "C", "slots": [], "pods": []})
    row[center:center] = extra
    for st in stations:
        st["short"] = short_name(st["name"])
        st["row"], st["slot_of"], st["row_order"], st["slot_order"], st["pod"] = "", "", 0, 0, ""
    for i, r in enumerate(row, 1):
        if r["kind"] == "station":
            st = by_id[r["station"]]
            st["row"], st["row_order"] = "main", i
            for sid in r.get("merged", [])[1:]:
                s = by_id[sid]
                s["row"], s["slot_of"], s["row_order"] = "merged", r["station"], i
            for j, sid in enumerate(r["slots"], 1):
                s = by_id[sid]
                s["row"], s["slot_of"], s["row_order"], s["slot_order"] = "slot", r["station"], i, j
            for j, pid in enumerate(r["pods"], len(r["slots"]) + 1):
                for sid in next(pd for pd in pod_list if pd["id"] == pid)["stations"]:
                    s = by_id[sid]
                    s["row"], s["slot_of"], s["row_order"], s["slot_order"], s["pod"] = "pod", r["station"], i, j, pid
        elif r["kind"] == "bay":
            for sid in bay_ids:
                by_id[sid]["row"], by_id[sid]["row_order"] = "bay", i
            for sid in buoy_ids:
                by_id[sid]["row"], by_id[sid]["row_order"] = "buoys", i
        else:
            for sid in buoy_ids:
                by_id[sid]["row"], by_id[sid]["row_order"] = "buoys", i
    out = {"rule": RULE_TEXT,
           "row": row,
           "pods": pod_list,
           "bay_label": bay_label,
           "buoys_under_bay": bool(bay_ids and buoy_ids),
           "bay": bay_block(sheet, bay_ids),
           "buoys": {"stations": buoy_ids, "presets": internal_presets(sheet, set(buoy_ids))}}
    if merged:
        out["merged"] = merged          # TASK_349: only on the sheets that merge (F-14)
    return out


def empty_layout():
    return {"rule": RULE_TEXT, "row": [], "pods": [], "bay_label": "", "buoys_under_bay": False, "bay": {"positions": [], "columns": [], "presets": [], "stock_breaks": []},
            "buoys": {"stations": [], "presets": []}}


def buoy_role(store, stock_roles, sonar_active):
    """'active' when the buoy's sonar is active-only (sensors.ini IsActiveOnly), 'VLAD' when stock carries it only in
    VLAD groups, else 'passive'; without sonar data: the stock group role it is carried in most."""
    if sonar_active is True:
        return "active"
    roles = stock_roles or []
    if roles and all(r == "VLAD" for r in roles):
        return "VLAD"
    if sonar_active is False:
        return "passive"
    return max(set(roles), key=roles.count) if roles else "passive"


def apply(sheet, stores, sonar=None, gpos=None):
    """Adds revision-7+ data to a built sheet: family categories, buoy roles, the blocking fix (revision 10), station row fields
    and `layout`."""
    sheet["blocking"] = fix_blocking(sheet, gpos)
    for f in sheet.get("families", []):
        f["category"] = family_category(f, stores)
    sonar = sonar or {}
    roles = {}
    for st in sheet["stations"]:
        if st["kind"] != "buoy":
            continue
        for o in st["options"]:
            for v in o.get("variants", []):
                if v.get("store"):
                    roles.setdefault(v["store"], []).append(st.get("role") or "passive")
    for t in sheet["buoys"]["types"]:
        t["role"] = buoy_role(t["store"], roles.get(t["store"]), sonar.get(t["store"]))
    sheet["layout"] = build_layout(sheet)
    return sheet


_SONAR = {}


def sonar_active_map(store_names):
    """store -> True (sonar IsActiveOnly) / False (passive sonar) / missing (no data), read through the enabled layers."""
    names = [n for n in store_names if n not in _SONAR]
    if names:
        try:
            from . import layers as layers_mod
            L = layers_mod.open_layers()
            sens = L.open("systems/sensors.ini")
            for n in names:
                a = L.open("ammunition/%s.ini" % n)
                son = a.get("OnBoardSystems", "Sonar", "").split("//")[0].split("#")[0].strip() if a is not None else ""
                if not son or sens is None:
                    _SONAR[n] = None
                    continue
                r = sens.get_bool(son, "IsActiveOnly", False) if sens.has(son) else _raw_active(sens.sources, son)
                if r is None:          # a mod's full sensors.ini without the buoy's sonar: the base game's file
                    base = [ly.full("systems/sensors.ini") for ly in L.layers if ly.kind == "base"]
                    r = _raw_active([b for b in base if b], son)
                _SONAR[n] = r
        except Exception:   # 2.0.4: not cached - a transient failure (a parallel worker rewriting the layer index) is retried
            pass
    return {n: _SONAR[n] for n in store_names if _SONAR.get(n) is not None}


def _raw_active(paths, section):
    """IsActiveOnly of a section whose header line carries a trailing comment ("[SSQ-62_Sonar] #DICASS, 1979"), read from
    the physical files merged into `ini` (first file that has the section wins, as the game's first-value rule)."""
    head = re.compile(r"^\s*\[\s*%s\s*\]" % re.escape(section), re.I)
    for path in paths:
        try:
            lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
        except OSError:
            continue
        inside = False
        for ln in lines:
            if head.match(ln):
                inside = True
                continue
            if inside and ln.strip().startswith("["):
                return False
            if inside:
                m = re.match(r"^\s*IsActiveOnly\s*=\s*(\w+)", ln, re.I)
                if m:
                    return m.group(1).lower() == "true"
        if inside:
            return False
    return None


def add_bay_subsets(sheet, ids):
    """Bay singles (TASK_34 addendum 1.4): every count 1..max-1 a family of an internal-stores position lacks is made from the next
    larger offered entry that places its stores by its own positions (a position group: the first k positions) or attachments (a
    rack container: the first k attachments), in memory (`source` `bay_subset`, `in_memory` true, no `ready` text). Returns how
    many entries were added."""
    added = 0
    for st in sheet["stations"]:
        if st["id"] not in ids:
            continue
        for f in st.get("families") or []:
            offered = [e for e in f.get("counts") or [] if e.get("offered")]
            if not offered:
                continue
            have = {e["count"] for e in offered}
            new = []
            for k in range(1, max(have)):
                if k in have:
                    continue
                src = None
                for e in sorted(offered, key=lambda e: e["count"]):
                    if e["count"] <= k:
                        continue
                    if e.get("mount") == "container" and len(e.get("attachments") or []) >= e["count"]:
                        src = e
                        break
                    if e.get("mount", "group") == "group" and len(e.get("unit_positions") or []) >= e["count"]:
                        src = e
                        break
                if src is None or stacked_group(src):
                    continue
                e2 = copy.deepcopy(src)
                n_pos = len(src.get("unit_positions") or [])
                rots = src.get("unit_rotations") or []
                e2.update(count=k, offered=True, in_memory=True, ready=[], source="bay_subset", option="", stock_options=[], clears=[],
                          parts_option=src.get("parts_option") or src.get("option") or "",
                          positions=(src.get("positions") or list(range(1, n_pos + 1)))[:k],
                          unit_positions=(src.get("unit_positions") or [])[:k],
                          unit_rotations=rots[:k] if len(rots) >= k and len(rots) == n_pos else rots)
                if e2.get("mount") == "container":
                    e2["attachments"] = (src.get("attachments") or [])[:k]
                else:
                    e2["source_group"] = src.get("group") or src.get("source_group") or ""
                    e2["group"] = ""
                g = dict(e2.get("geometry") or {})
                g["status"] = "exempt-bay"
                e2["geometry"] = g
                new.append(e2)
                added += 1
            if new:
                f["counts"] = sorted(f["counts"] + new, key=lambda e: e["count"])
    return added


def stacked_group(entry):
    """A count entry whose own positions are stacked vertically (same x / z, different height): it loads whole (revision 9)."""
    pts = entry.get("unit_positions") or []
    tx, tz, ty = STACK_UNITS
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            a, b = pts[i], pts[j]
            if abs(a[0] - b[0]) < tx and abs(a[2] - b[2]) < tz and abs(a[1] - b[1]) >= ty:
                return True
    return False


def stack_columns(positions):
    """Stack columns of the internal-stores positions: [{id, stations (top -> bottom), x_m, z_m}], columns of two or more levels."""
    cols, used = [], set()
    for a in positions:
        if a["station"] in used:
            continue
        col = [b for b in positions if b["station"] not in used and abs(b["x_m"] - a["x_m"]) < STACK_X_M and abs(b["z_m"] - a["z_m"]) < STACK_Z_M]
        if len(col) < 2 or max(b["y_m"] for b in col) - min(b["y_m"] for b in col) < STACK_DY_M:
            continue
        col.sort(key=lambda b: -b["y_m"])
        used.update(b["station"] for b in col)
        cols.append({"id": "K%d" % (len(cols) + 1), "stations": [b["station"] for b in col], "x_m": col[0]["x_m"], "z_m": col[0]["z_m"]})
    return cols


def stock_breaks(sheet, columns):
    """Stock presets that break the column rule: two different stores in one column ("mixed"), or a store every level of the
    column takes on only some of them ("half")."""
    by_id = {s["id"]: s for s in sheet["stations"]}
    out = []
    for p in sheet["presets"]:
        picks = {k["station"]: k["option"] for k in p["picks"] if k["option"] != "empty"}
        lo = p["name"] + ("@" + p["nation"] if p.get("nation") else "")
        for c in columns:
            fam = {}
            for sid in c["stations"]:
                if sid in picks:
                    o = next((o for o in by_id[sid]["options"] if o["id"] == picks[sid]), None)
                    fam[sid] = (o or {}).get("family") or picks[sid]
            if not fam:
                continue
            short = lambda sid: short_name(by_id[sid]["name"])
            kinds = sorted(set(fam.values()))
            if len(kinds) > 1:
                out.append({"loadout": lo, "column": c["id"], "kind": "mixed",
                            "detail": ", ".join("%s %s" % (short(s), fam[s]) for s in c["stations"] if s in fam)})
                continue
            f = kinds[0]
            takes = [s for s in c["stations"] if any(x["family"] == f for x in by_id[s].get("families") or [])]
            if len(takes) > 1 and set(fam) != set(takes):
                out.append({"loadout": lo, "column": c["id"], "kind": "half",
                            "detail": "%s on %s only (also taken by %s)" % (f, ", ".join(short(s) for s in fam),
                                                                           ", ".join(short(s) for s in takes if s not in fam))})
    return out


def _gmirror(pos):
    """Mirror partners of game stations ("k.j" -> "k.j"): |x| within 0.12 m, y / z within 0.05 m (as build.mirror_map)."""
    L = [k for k, p in pos.items() if p[0] < -0.02]
    R = [k for k, p in pos.items() if p[0] > 0.02]
    c = []
    for a in L:
        for b in R:
            p, q = pos[a], pos[b]
            dx, dy, dz = abs(p[0] + q[0]), abs(p[1] - q[1]), abs(p[2] - q[2])
            if dx <= 0.12 and dy <= 0.05 and dz <= 0.05:
                c.append((dx + dy + dz, a, b))
    m = {}
    for _, a, b in sorted(c):
        if a not in m and b not in m:
            m[a], m[b] = b, a
    return m


MIRROR_SAME_M = 0.02         # mirror stations closer than this to an exact mirror image block alike


def fix_blocking(sheet, gpos=None):
    """Revision 10 (TASK_344): clear / block relations between picks (enforced overlap conflicts and count-table `clears`),
    at game-station level ("k.j", family, count):
      * never between two picks a stock loadout carries together (stock is the baseline): such clears are dropped, such
        conflicts lose `enforce`;
      * mirrored: a relation whose mirror image (both game stations mirrored within MIRROR_SAME_M, the same stores) is missing gets
        it, as a `clears` entry of the mirror pick (or a conflict row when the mirror pick has no count entry); where the two sides
        really differ in geometry the relation stays one-sided and is listed.
    gpos: {"k.j": [x, y, z] m} of the aircraft's game stations (None: the stations' first-member points).  Returns statistics."""
    st = {x["id"]: x for x in sheet["stations"]}
    opt, entries, row_of = {}, {}, {}
    for x in sheet["stations"]:
        for o in x["options"][1:]:
            opt[(x["id"], o["id"])] = o
            row_of.setdefault("%d.%d" % (o.get("system", 0), o.get("station", 0)), x["id"])
        for f in x.get("families") or []:
            for e in f.get("counts") or []:
                if e.get("offered"):
                    entries[(x["id"], f["family"], e["count"])] = e
                    row_of.setdefault("%d.%d" % (e.get("system", 0), e.get("station", 0)), x["id"])
    if gpos is None:
        gpos = {}
        for x in sheet["stations"]:
            for m in x.get("members") or []:
                gpos.setdefault("%d.%d" % (m["system"], m["station"]), x["pos_m"])

    def od(sid, oid):
        o = opt.get((sid, oid))
        if not o:
            return None
        return ("%d.%d" % (o.get("system", 0), o.get("station", 0)), o.get("family") or o.get("value", o["id"]).split("|")[0], o.get("family_count") or o.get("count") or 1)

    def ed(sid, fam, n):
        e = entries.get((sid, fam, n))
        return ("%d.%d" % (e.get("system", 0), e.get("station", 0)), fam, n) if e else None

    stock = set()
    for pr in sheet["presets"]:
        ds = [d for d in (od(p["station"], p["option"]) for p in pr["picks"]) if d]
        for i in range(len(ds)):
            for j in range(i + 1, len(ds)):
                stock.add(frozenset((ds[i], ds[j])))
    # TASK_350: the mirror image of a stock combination counts as stock for options mirror completion added
    from . import mirror as mirror_mod
    mstock = set()
    for pr in mirror_mod.stock_mirror_pairs(sheet):
        a, b = sorted(pr)
        da, db = od(*a), od(*b)
        if da and db and frozenset((da, db)) not in stock:
            mstock.add(frozenset((da, db)))
    stock |= mstock
    # TASK_371 (plugin FORMAT_REQUESTS 11, F/A-18D: R2 BRU-55 next to R1 AIM-7M exempt because stock CAS carries them, the mirror pair
    # L2 / L1 enforced): the geometry is mirrored, so the mirror image of every stock pair is exempt too - where both mirror game
    # stations exist and lie within MIRROR_SAME_M of the mirror image (a centerline station is its own mirror)
    gm0 = _gmirror(gpos)

    def gmir(k):
        if k in gm0:
            return gm0[k]
        return k if k in gpos and abs(gpos[k][0]) <= 0.02 else None
    for pr in list(stock):
        if len(pr) != 2:
            continue
        a, b = sorted(pr, key=repr)
        ma, mb = gmir(a[0]), gmir(b[0])
        if not ma or not mb or (ma, mb) == (a[0], b[0]):
            continue
        A, B = (ma, a[1], a[2]), (mb, b[1], b[2])
        fs = frozenset((A, B))
        if fs in stock or not all(k in gpos for k in (a[0], b[0], ma, mb)):
            continue
        pa, pb, qa, qb = gpos[a[0]], gpos[b[0]], gpos[ma], gpos[mb]
        if max(abs(pa[0] + qa[0]), abs(pb[0] + qb[0]), abs(pa[1] - qa[1]), abs(pb[1] - qb[1]), abs(pa[2] - qa[2]), abs(pb[2] - qb[2])) <= MIRROR_SAME_M:
            mstock.add(fs)
    stock |= mstock
    stats = {"stock_dropped": 0, "mirror_added": 0, "geometry_kept": 0, "kept": []}
    # 1. stock baseline
    for c in sheet.get("conflicts", []):
        a, b = od(c["a"], c["a_option"]), od(c["b"], c["b_option"])
        if c.get("enforce") and a and b and frozenset((a, b)) in stock:
            c["enforce"] = False
            c["override"] = c.get("override") or ("the mirror image of a stock loadout carries both" if frozenset((a, b)) in mstock
                                                  else "a stock loadout carries both")
            stats["stock_dropped"] += 1
    for (sid, fam, n), e in entries.items():
        a = ed(sid, fam, n)
        keep = []
        for c in e.get("clears") or []:
            b = od(c["station"], c["option"]) if c.get("option") else ed(c["station"], c.get("family"), c.get("count"))
            if b is not None and frozenset((a, b)) in stock:
                stats["stock_dropped"] += 1
                continue
            keep.append(c)
        e["clears"] = keep
    # 2. relations now in force
    rel = set()
    for c in sheet.get("conflicts", []):
        if c.get("enforce") and c.get("kind") != "clearance":
            a, b = od(c["a"], c["a_option"]), od(c["b"], c["b_option"])
            if a and b:
                rel.add(frozenset((a, b)))
    for (sid, fam, n), e in entries.items():
        a = ed(sid, fam, n)
        for c in e.get("clears") or []:
            b = od(c["station"], c["option"]) if c.get("option") else ed(c["station"], c.get("family"), c.get("count"))
            if b:
                rel.add(frozenset((a, b)))
    # 3. mirror completion (TASK_352 step 0: never the mirror of a row a person lifted - overrides.json `bay_conflict`)
    lifted = set()
    for c in sheet.get("conflicts", []):
        if c.pop("_lifted", False):
            a, b = od(c["a"], c["a_option"]), od(c["b"], c["b_option"])
            if a and b:
                lifted.add(frozenset((a, b)))
    gm = _gmirror(gpos)

    def entry_of(d):
        k, f, n = d
        sid = row_of.get(k)
        e = entries.get((sid, f, n)) if sid else None
        return (sid, e) if e is not None and "%d.%d" % (e.get("system", 0), e.get("station", 0)) == k else (sid, None)

    def option_of(d):
        k, f, n = d
        sid = row_of.get(k)
        if not sid:
            return None
        for o in st[sid]["options"][1:]:
            if od(sid, o["id"]) == d:
                return o
        return None

    def ref(d):
        sid = row_of.get(d[0])
        o = option_of(d)
        if o is not None:
            return {"count": 0, "family": "", "option": o["id"], "station": sid}
        _, e = entry_of(d)
        return {"count": d[2], "family": d[1], "option": "", "station": sid} if e is not None else None

    for r in sorted(rel, key=lambda x: sorted(map(repr, x))):      # sorted: the same sheet on every run (set order is per process)
        a, b = (sorted(r, key=repr) * 2)[:2]
        ma, mb = gm.get(a[0]), gm.get(b[0])
        if ma is None or mb is None:
            continue
        A, B = (ma, a[1], a[2]), (mb, b[1], b[2])
        if frozenset((A, B)) in rel or frozenset((A, B)) in stock or frozenset((A, B)) in lifted:
            continue
        if (entry_of(A)[1] is None and option_of(A) is None) or (entry_of(B)[1] is None and option_of(B) is None):
            continue                                   # the mirror side cannot take these stores at all
        if not all(k in gpos for k in (a[0], b[0], ma, mb)):
            continue
        pa, pb, qa, qb = gpos[a[0]], gpos[b[0]], gpos[ma], gpos[mb]
        d = max(abs(pa[0] + qa[0]), abs(pb[0] + qb[0]), abs(pa[1] - qa[1]), abs(pb[1] - qb[1]), abs(pa[2] - qa[2]), abs(pb[2] - qb[2]))
        if d > MIRROR_SAME_M:
            stats["geometry_kept"] += 1
            stats["kept"].append("%s %s x%d / %s %s x%d: mirror stations differ by %.2f m" % (a[0], a[1], a[2], b[0], b[1], b[2], d))
            continue
        sa, ea = entry_of(A)
        sb, eb = entry_of(B)
        if ea is not None and ref(B) is not None:
            ea.setdefault("clears", []).append(ref(B))
            if eb is not None and option_of(B) is None and ref(A) is not None:
                eb.setdefault("clears", []).append(ref(A))      # a count entry on the other end lists it back (both directions in the data)
        elif eb is not None and ref(A) is not None:
            eb.setdefault("clears", []).append(ref(A))
        else:
            oa, ob = option_of(A), option_of(B)
            if oa is None or ob is None:
                continue
            sheet.setdefault("conflicts", []).append({"a": row_of[A[0]], "a_option": oa["id"], "b": row_of[B[0]], "b_option": ob["id"], "kind": "overlap",
                                                      "distance_m": 0.0, "depth_m": 0.0, "in_stock": [], "a_store": "", "b_store": "",
                                                      "enforce": True, "override": "mirror of the other side"})
        rel.add(frozenset((A, B)))
        stats["mirror_added"] += 1
    return stats
