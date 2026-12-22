"""Reference sheets vs ALM's aircraft sheets (ALM2/build/stations).  Reads only; writes its results next to itself.
usage: compare.py [ALM2 folder]   (default: two folders up)
Needs reference.json (extract_reference.py) and aircraft_nations.json (aircraft_nations.py)."""
import collections, glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ALM2 = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from common import ISO, ALT, NOSQ
RACK = re.compile(r"rack|rail", re.I)

ref = json.load(open(os.path.join(HERE, "reference.json"), encoding="utf-8"))
blocks = ref["blocks"]
an = json.load(open(os.path.join(HERE, "aircraft_nations.json")))
sy = json.load(open(os.path.join(ALM2, "alm2", "data", "service_years.json"), encoding="utf-8"))
scan = json.load(open(os.path.join(ALM2, "build", "scan", "stores.json"), encoding="utf-8"))
store_blocks = collections.defaultdict(list)
for bi, b in enumerate(blocks):
    for x in b["stores"]:
        store_blocks[x["store"]].append((bi, x))

def primary(store):
    L = store_blocks.get(store)
    if not L:
        return None, None
    used = [t for t in L if t[1]["used"].startswith("✓")]
    bi, x = (used or L)[0]
    return blocks[bi], x

def ref_year(store, b):
    """Store-level year from the sheets: earliest operator row that names this store, else the block's IOC."""
    rows = [o for o in b["ops"] if store in o["stores"] and o["ioc"]]
    if rows:
        o = min(rows, key=lambda o: o["ioc"])
        return o["ioc"], o["confidence"] or b["confidence"], "earliest operator row naming the store (%s)" % o["code"]
    if b["ioc"]:
        return b["ioc"], b["confidence"], "block IOC"
    return 0, "", ""

def nation_row(store, b, code):
    codes = ALT.get(code, [code])
    rows = [o for o in b["ops"] if o["code"] in codes]
    if not rows:
        return None
    named = [o for o in rows if store in o["stores"]]
    pick = named or rows
    pick.sort(key=lambda o: (codes.index(o["code"]), o["ioc"] or 9999))
    return pick[0]

# ---- ALM side
use = {}
pairs = collections.defaultdict(set)      # (aircraft, store) -> nation names or "*"
via = {}
sheets = sorted(glob.glob(os.path.join(ALM2, "build", "stations", "*.json")))
ac_stores = collections.defaultdict(set)
for f in sheets:
    s = json.load(open(f, encoding="utf-8"))
    ac = s["aircraft"].lower()
    for stn in s["stations"]:
        for o in stn["options"]:
            onat = o.get("nations") or ["*"]
            for v in o.get("variants", []):
                st = (v.get("store") or "").lower()
                if not st:
                    continue
                u = use.setdefault(st, {"aircraft": set(), "years": collections.Counter(), "src": collections.Counter(), "type": v.get("type", ""), "kind": v.get("kind", ""), "round": (v.get("round") or "").lower()})
                u["aircraft"].add(ac)
                u["years"][v.get("store_year", 0)] += 1
                u["src"][v.get("year_source", "")] += 1
                pairs[(ac, st)].update(onat)
                ac_stores[ac].add(st)
                r = (v.get("round") or "").lower()
                if r and r != st:
                    pairs[(ac, r)].update(onat)
                    via.setdefault((ac, r), st)
rounds_only = {r for (ac, r) in via if r not in use}

def scan_year(st):
    """Approximate ALM year of a store that is only a round inside containers (dates.py order, without the base-file check)."""
    ov = sy.get("_overrides_ini", {})
    ov = {k.lower(): v for k, v in (ov.items() if isinstance(ov, dict) else [])}
    if st in ov:
        return int(ov[st]), "research-override~"
    x = scan.get(st) or {}
    y = x.get("ioc", 0) or x.get("foc", 0) or max(x.get("service_entry", 0), 0)
    if y > 0:
        return y, ("base~" if str(x.get("layer", "")).startswith("base") or x.get("layer") in ("original", "game") else "file~")
    r = {k.lower(): v for k, v in sy.items() if isinstance(v, int)}
    if st in r:
        return r[st], "research~"
    return 0, "none~"

rows, patch_set, patch_ov, rack_years, big, big_applied = [], {}, {}, {}, {}, {}
BIG = 5
proposed = {}
for st in sorted(set(use) | rounds_only):
    if st in use:
        u = use[st]
        alm_year, src = u["years"].most_common(1)[0][0], u["src"].most_common(1)[0][0]
        nac, typ = len(u["aircraft"]), u["type"]
    else:
        alm_year, src = scan_year(st)
        nac, typ = len({ac for (ac, r) in via if r == st}), (scan.get(st) or {}).get("type", "") + " (round)"
    b, x = primary(st)
    rec = {"store": st, "type": typ, "aircraft": nac, "alm_year": alm_year, "alm_source": src, "workbook": "", "page": "", "block": "",
           "block_ioc": "", "sheet_year": "", "confidence": "", "how": "", "action": "", "proposed": alm_year}
    if b is None:
        rnd = use.get(st, {}).get("round", "")
        rec["action"] = "not on the sheets" + (" (container; its round %s is)" % rnd if rnd and primary(rnd)[0] else "")
    else:
        y, conf, how = ref_year(st, b)
        rec.update(workbook=b["workbook"], page=b["page"], block=b["block"], block_ioc=b["ioc"] or "", sheet_year=y or "", confidence=conf, how=how)
        rack = b["workbook"] == "Pods and racks" and bool(RACK.search(b["page"]))
        base_src = src.rstrip("~")
        if not y:
            rec["action"] = "sheet has no year"
        elif rack:
            rec["action"] = "rack/rail year (fallback rule, not a store year)"
            rack_years[st] = y
        elif base_src == "base":
            rec["action"] = "keep base-game date" + ("" if y == alm_year else " (sheet says %d)" % y)
        elif base_src in ("none", ""):
            rec["action"] = "FILL"; rec["proposed"] = y; patch_set[st] = y
        elif base_src == "round":
            rec["action"] = "same" if y == alm_year else "review: container takes its round's year %s, sheet says %d" % (alm_year, y)
        elif y == alm_year:
            rec["action"] = "same"
        elif base_src == "file":
            if conf.lower().startswith("high"):
                rec["action"] = "OVERRIDE mod file date"; rec["proposed"] = y; patch_ov[st] = y
            else:
                rec["action"] = "review: mod file says %s, sheet says %d (%s)" % (alm_year, y, conf or "no confidence")
        elif base_src == "research":
            rec["action"] = "UPDATE researched year"; rec["proposed"] = y; patch_set[st] = y
        elif base_src == "research-override":
            rec["action"] = "UPDATE override year"; rec["proposed"] = y; patch_ov[st] = y
        else:
            rec["action"] = "review: source %s" % src
    is_big = rec["action"].startswith(("UPDATE", "OVERRIDE")) and abs(rec["proposed"] - alm_year) >= BIG
    if is_big and rec["confidence"].lower().startswith("high"):
        # Brikan's card, 2026-12-15 22:00 UTC: "Apply only the 9 High-confidence"; Medium and Low big changes stay held
        big_applied[st] = {"from": alm_year, "to": rec["proposed"], "block": rec["block"], "workbook": rec["workbook"], "aircraft": nac}
        rec["action"] += " (big change %+d years, approved by Brikan Dec 15)" % (rec["proposed"] - alm_year)
    elif is_big:
        big[st] = {"from": alm_year, "to": rec["proposed"], "source_now": src, "confidence": rec["confidence"], "block": rec["block"], "workbook": rec["workbook"], "aircraft": nac,
                   "section": "_overrides_ini" if st in patch_ov else "set"}
        patch_set.pop(st, None); patch_ov.pop(st, None)
        rec["action"] = "HELD big change (%+d years): %s" % (rec["proposed"] - alm_year, rec["action"])
        rec["proposed"] = alm_year
    proposed[st] = rec["proposed"]
    rows.append(rec)

def tsv(name, head, data):
    with open(os.path.join(HERE, name), "w", encoding="utf-8") as fh:
        fh.write("\t".join(head) + "\n")
        for r in data:
            fh.write("\t".join(str(r.get(h, "") if isinstance(r, dict) else r[i]).replace("\t", " ") for i, h in enumerate(head)) + "\n")

tsv("store_years.tsv", ["store", "type", "aircraft", "alm_year", "alm_source", "sheet_year", "proposed", "action", "confidence", "workbook", "page", "block", "block_ioc", "how"], rows)
json.dump({"_doc": "Proposed changes to alm2/data/service_years.json from the weapon reference Sheets (compare.py). set = top-level years; _overrides_ini = High-confidence years that beat a mod file's own date; rack_years = racks and rails (fallback rule, not plain store years).",
           "set": patch_set, "_overrides_ini": patch_ov, "rack_years": rack_years, "big_changes_held": big, "big_changes_applied": big_applied}, open(os.path.join(HERE, "service_years_patch.json"), "w"), indent=1, sort_keys=True)

merged = json.loads(json.dumps(sy))
ovm = merged.get("_overrides_ini", {})
if isinstance(ovm, str):
    import ast
    ovm = ast.literal_eval(ovm)
ovm = dict(ovm); ovm.update(patch_ov); merged["_overrides_ini"] = ovm
low = {k.lower(): k for k in merged if not k.startswith("_")}
for k, v in patch_set.items():
    merged[low.get(k, k)] = v
json.dump(merged, open(os.path.join(HERE, "service_years.proposed.json"), "w", encoding="utf-8"), ensure_ascii=False)
tsv("not_on_sheets.tsv", ["store", "type", "aircraft", "alm_year", "alm_source", "action"], [r for r in rows if r["action"].startswith("not on")])

# ---- per nation
later, missing, unknown_nat = [], collections.defaultdict(lambda: {"aircraft": set()}), collections.Counter()
ny = {}
ac_stat = collections.defaultdict(collections.Counter)
for (ac, st), nset in sorted(pairs.items()):
    names = list((an.get(ac) or {}).get("nations", {})) or ([NOSQ[ac]] if ac in NOSQ else [])
    if "*" not in nset:
        names = [n for n in names if n in nset] or sorted(nset)
    b, x = primary(st)
    if b is None:
        if st in use:
            ac_stat[ac]["not_on_sheets"] += 1
        continue
    base = proposed.get(st, 0)
    for n in names:
        code = ISO.get(n)
        if not code:
            unknown_nat[n] += 1
            continue
        o = nation_row(st, b, code)
        if o is None:
            m = missing[(st, code)]
            m["aircraft"].add(ac)
            m.update(store=st, code=code, nation=n, workbook=b["workbook"], page=b["page"], block=b["block"], via=via.get((ac, st), ""),
                     block_operators=" ".join(sorted({q["code"] for q in b["ops"]})))
            ac_stat[ac]["nation_missing"] += 1
        elif o["ioc"] and o["ioc"] > base:
            later.append({"aircraft": ac, "nation": n, "code": code, "store": st, "store_year": base, "nation_year": o["ioc"], "confidence": o["confidence"],
                          "via": via.get((ac, st), ""), "workbook": b["workbook"], "block": b["block"], "basis": o["basis"][:90]})
            ny.setdefault(ac, {}).setdefault(st, {})[n] = o["ioc"]
            ac_stat[ac]["nation_later"] += 1
tsv("nation_years.tsv", ["aircraft", "nation", "code", "store", "store_year", "nation_year", "confidence", "via", "workbook", "block", "basis"], later)
json.dump({"_doc": "aircraft -> store -> game nation -> first year that nation had the store, only where later than the store's own year (reference Sheets operator rows).", "years": ny},
          open(os.path.join(HERE, "nation_years.json"), "w"), indent=0, sort_keys=True)
mrows = []
for (st, code), m in sorted(missing.items(), key=lambda kv: (kv[1]["workbook"], kv[1]["page"], kv[0])):
    m = dict(m); m["n_aircraft"] = len(m["aircraft"]); m["aircraft"] = " ".join(sorted(m["aircraft"])); mrows.append(m)
tsv("nation_missing.tsv", ["workbook", "page", "block", "store", "code", "nation", "n_aircraft", "via", "block_operators", "aircraft"], mrows)
for r in rows:
    if r["action"] == "FILL":
        for ac in use.get(r["store"], {}).get("aircraft", ()):
            ac_stat[ac]["filled"] += 1
arows = [{"aircraft": ac, "nations": " ".join((an.get(ac) or {}).get("nations", {})) or NOSQ.get(ac, ""), "stores": len(ac_stores[ac]), "years_filled": c["filled"],
          "nation_later": c["nation_later"], "nation_missing": c["nation_missing"], "not_on_sheets": c["not_on_sheets"]} for ac, c in sorted((a, ac_stat[a]) for a in ac_stores)]
tsv("aircraft_summary.tsv", ["aircraft", "nations", "stores", "years_filled", "nation_later", "nation_missing", "not_on_sheets"], arows)

acts = collections.Counter(re.sub(r"\(.*|:.*", "", r["action"]).strip() for r in rows)
out = ["# Reference sheets vs ALM aircraft sheets", "",
       "Workbooks: " + "; ".join("%s (%d blocks, %d stores, %d operator rows)" % (k, v["blocks"], v["stores"], v["ops"]) for k, v in ref["workbooks"].items()), "",
       "Aircraft sheets read: %d. Stores offered: %d (+%d that only sit inside containers)." % (len(sheets), len(use), len(rounds_only)), "", "## Store years", ""]
out += ["- %s: %d" % kv for kv in acts.most_common()]
out += ["", "service_years_patch.json: %d years to set, %d mod-file dates to override, %d rack/rail years, %d big changes held." % (len(patch_set), len(patch_ov), len(rack_years), len(big)), "",
        "### Big changes applied (5 years or more, High confidence; Brikan's card Dec 15 22:00 UTC)", ""]
out += ["- %s: %s -> %s (%s / %s, %d aircraft)" % (k, v["from"], v["to"], v["workbook"], v["block"], v["aircraft"]) for k, v in sorted(big_applied.items())]
out += ["", "### Big changes held (5 years or more, Medium or Low confidence; not in the patch)", ""]
out += ["- %s: %s -> %s (%s, %s / %s, %d aircraft)" % (k, v["from"], v["to"], v["confidence"] or "no confidence", v["workbook"], v["block"], v["aircraft"]) for k, v in sorted(big.items())]
out += ["",
        "## Per nation", "", "- (aircraft, nation, store) rows where the nation got the store later than the store's own year: %d (%d aircraft, %d stores)" % (len(later), len(ny), len({r["store"] for r in later})),
        "- (store, nation) pairs with no operator row on the sheets: %d, on %d aircraft" % (len(mrows), len({a for m in missing.values() for a in m["aircraft"]})),
        "- no-operator-row pairs by workbook: %s" % ", ".join("%s %d" % kv for kv in collections.Counter(m["workbook"] for m in mrows).most_common()),
        "- nation names without a code (skipped): %s" % (dict(unknown_nat) or "none"), ""]
open(os.path.join(HERE, "SUMMARY.md"), "w", encoding="utf-8").write("\n".join(out))
print("\n".join(out))
