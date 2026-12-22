"""Which versions of the weapons an aircraft already carries is it eligible for, by the reference sheets?
For every aircraft sheet (ALM2/build/stations) and every weapon family a station takes (missile, bomb, torpedo, air depth
charge, aerial rocket): the variants on the same reference-sheet page as the station's stores, that a nation flying the
aircraft bought, tested or planned (an operator row), and that have a store in game.  Reads only.  usage: eligible.py [ALM2 folder]

Rules
  A1 page = family.  Candidates are the other variant blocks of the page(s) the station family's stores sit on.
  A2 a nation is eligible for a variant when the block has an operator row for it (any status: used, tested, planned).
  A3 the store: a copy of the aircraft's own nation first, else a "home" copy (store prefix of the variant's designer nation,
     or a prefix no aircraft uses).  Another nation's local copy (mr_viggen_rb24j on a non-Swedish aircraft) is never used.
  A4 United States: Navy/Marine, Air Force and Army lines are kept apart.  A US aircraft takes a US store of another service
     only when the sheet text names its own service (USN/USAF ...); otherwise the row goes to the review list.
  A5 not added but listed: store not in ALM's scan, mass under 0.6x / over 1.6x the station's store.
  D1 drops are a REVIEW list only: an offered, non-stock version whose variant has operator rows but none for a nation of
     the aircraft.  Stock stores (any stock loadout or DateBased table of the aircraft) are never listed.
  A6 where the nation's own operator row names its store(s), that store is used; a nation whose named store the station
     already offers is left out of the row.
  P1 a nation is left out of a version that reached it after it retired the aircraft (ServiceDate end in <aircraft>_squadrons.ini)
     -> eligible_period_skipped.tsv.
  P2 review, not firm: the version reached the nation 25+ years after the aircraft entered service and the game gives no retirement year.
  P3 review, not firm (missiles, torpedoes): the version is over 10 years older than the aircraft's service entry and the nation
     already had a newer version of the page by then.  No ServiceDate in game: the newest stock missile's year stands in.
-> reference_versions.proposed.json (firm adds only, for the builder), eligible_versions.json, eligible_add.tsv, eligible_add_review.tsv, eligible_drop_review.tsv, eligible_no_store.tsv,
   eligible_variant_unknown.tsv, new_aircraft.tsv, ELIGIBLE.md"""
import collections, glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import ISO, ALT, NOSQ
ALM2 = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(HERE))
WEAPON = {"missile", "bomb", "torpedo", "airdepthcharge", "aerialrocket"}
SKIP_BOOK = {"Pods and racks", "Sonobuoys"}          # tanks, pods and racks are airframe parts; buoys have their own pool
FULL_LISTS = {"Air-to-air missiles", "Air-to-surface missiles", "Torpedoes", "Rockets"}   # operator lists researched per nation
BAD_USED = ("outdated", "overridden", "not loaded", "loses load order", "hidden", "removed")
SIZE_LO, SIZE_HI = 0.6, 1.6
US_PREF = {"usn": "NAVY", "usmc": "NAVY", "usaf": "AF", "usa": "ARMY", "uscg": "CG"}
TAGS = {"NAVY": re.compile(r"\b(USN|US Navy|U\.S\. Navy|Navy|USMC|Marines?)\b"), "AF": re.compile(r"\b(USAF|Air Force)\b"), "ARMY": re.compile(r"\b(US Army|U\.S\. Army)\b")}

ref = json.load(open(os.path.join(HERE, "reference.json"), encoding="utf-8"))
blocks = ref["blocks"]
an = json.load(open(os.path.join(HERE, "aircraft_nations.json")))
scan = json.load(open(os.path.join(ALM2, "build", "scan", "stores.json"), encoding="utf-8"))
prev = set()
p = os.path.join(HERE, "run_1215", "aircraft_summary.tsv")
if os.path.isfile(p):
    prev = {l.split("\t")[0] for l in open(p, encoding="utf-8").read().splitlines()[1:]}

def pref(x):
    return x.split("_")[0]

# prefix -> nation code, from the aircraft that carry the prefix
pc, pn = collections.defaultdict(collections.Counter), collections.Counter()
for ac, r in an.items():
    pn[pref(ac)] += 1
    for n in r.get("nations", {}):
        if n in ISO:
            pc[pref(ac)][ISO[n]] += 1
PREF_NATION = {k: c.most_common(1)[0][0] for k, c in pc.items() if c and c.most_common(1)[0][1] >= 0.6 * pn[k]}
country_code = {}
for b in blocks:
    for o in b["ops"]:
        if o["country"]:
            country_code.setdefault(o["country"].lower(), o["code"])
country_code.update({"united states": "USA", "soviet union": "SUN", "soviet union / russia": "SUN", "russia": "SUN", "ussr": "SUN", "united kingdom": "GBR", "china": "CHN", "france": "FRA"})

def home(b):
    """Designer nation of a variant block: the country in the Designer cell's first brackets, else the page's commonest store nation."""
    for m in re.findall(r"\(([^()]+)\)", b["designer"]):
        c = country_code.get(m.strip().lower())
        if c:
            return c
    return ""

GENERIC = "variant not stated"
store_block, page_blocks, page_generic = {}, collections.defaultdict(list), collections.defaultdict(set)
for bi, b in enumerate(blocks):
    key = (b["workbook"], b["page"])
    if GENERIC in b["block"].lower():
        page_generic[key].update(o["code"] for o in b["ops"])
        continue
    page_blocks[key].append(bi)
    for x in b["stores"]:
        if x["store"] not in store_block or (x["used"].startswith("✓") and not any(y["used"].startswith("✓") for y in blocks[store_block[x["store"]]]["stores"] if y["store"] == x["store"])):
            store_block[x["store"]] = bi
page_home = {}
for key, L in page_blocks.items():
    c = collections.Counter(h for h in (home(blocks[bi]) for bi in L) if h)
    c2 = collections.Counter(PREF_NATION.get(pref(x["store"])) for bi in L for x in blocks[bi]["stores"] if PREF_NATION.get(pref(x["store"])))
    page_home[key] = (c or c2).most_common(1)[0][0] if (c or c2) else ""

def stype(store, x=None):
    t = (scan.get(store) or {}).get("type") or (x or {}).get("type", "")
    return t.lower().replace(" ", "")

def op_row(b, code):
    codes = ALT.get(code, [code])
    rows = [o for o in b["ops"] if o["code"] in codes]
    rows.sort(key=lambda o: (codes.index(o["code"]), o["ioc"] or 9999))
    return rows[0] if rows else None

def has_code(codes_set, code):
    return any(c in codes_set for c in ALT.get(code, [code]))

def used_n(x):
    u = x["used"]
    if not u.startswith("✓"):
        return 0
    return int("".join(c for c in u[1:8] if c.isdigit()) or 1)

def us_tags(b, o):
    t = " ".join([b["designer"], b["basis"], (o or {}).get("basis", ""), (o or {}).get("local", "")])
    return {k for k, rx in TAGS.items() if rx.search(t)}

sheets = sorted(glob.glob(os.path.join(ALM2, "build", "stations", "*.json")))
year_of, data = {}, []
for f in sheets:
    s = json.load(open(f, encoding="utf-8"))
    data.append(s)
    for fam in s.get("families", []):
        for v in fam.get("versions", []):
            year_of.setdefault(v["store"].lower(), (v.get("year", 0), v.get("unit_mass_kg", 0)))

def store_year(st):
    if st in year_of:
        return year_of[st][0]
    x = scan.get(st) or {}
    return x.get("ioc", 0) or x.get("foc", 0) or max(x.get("service_entry", 0), 0)

def mass(st):
    return (year_of[st][1] if st in year_of and year_of[st][1] else (scan.get(st) or {}).get("mass", 0)) or 0

out, adds, review, drops, period = {}, [], [], [], []
LATE_YEARS, OLD_YEARS, AGEING = 25, 10, ("missile", "torpedo")
US_ANY_SERVICE = True    # Brikan, card Dec 19 08:15 UTC: "Any US service"
nostore = collections.defaultdict(lambda: {"aircraft": set(), "nations": set()})
unknown = collections.defaultdict(lambda: {"aircraft": set()})
stat = collections.Counter()
for s in data:
    ac = s["aircraft"].lower()
    names = list((an.get(ac) or {}).get("nations", {})) or ([NOSQ[ac]] if ac in NOSQ else [])
    nat = {n: ISO[n] for n in names if n in ISO}
    service = US_PREF.get(pref(ac)) if "US" in nat else None
    sv = (an.get(ac) or {}).get("service") or {}
    froms = [v[0] for v in sv.values() if v and v[0]]
    est = 0                                             # no ServiceDate in game: newest fixed stock store year stands in for service entry
    stock = set()
    for stn in s["stations"]:
        for o in stn["options"]:
            for v in o.get("variants", []):
                stock.add((v.get("store") or "").lower())
                if v.get("round"):
                    stock.add(v["round"].lower())
    fams = {}
    for stn in s["stations"]:
        for fam in stn.get("families", []):
            if fam.get("type") not in WEAPON:
                continue
            e = fams.setdefault(fam["family"], {"type": fam["type"], "stations": [], "versions": [], "default": fam.get("default", "")})
            e["stations"].append(stn["id"])
            for v in fam["versions"]:
                if v.lower() not in e["versions"]:
                    e["versions"].append(v.lower())
    if not froms:
        for only in (("missile",), WEAPON):
            est = max([store_year(v) for e in fams.values() if e["type"] in only for v in e["versions"] if v in stock] or [0])
            if est:
                break
        if est:
            froms = [est]
            stat["aircraft with an estimated service year"] += 1
    rec = {"nations": nat, "new_aircraft": ac not in prev and bool(prev), "service_from": min(froms) if froms else 0, "service_estimated": bool(est), "families": {}}
    stat["aircraft"] += 1
    stat["aircraft without a known nation"] += 0 if nat else 1
    for fid, e in fams.items():
        cur = e["versions"]
        pages = collections.OrderedDict()
        for v in cur:
            bi = store_block.get(v)
            if bi is not None and blocks[bi]["workbook"] not in SKIP_BOOK:
                pages[(blocks[bi]["workbook"], blocks[bi]["page"])] = 1
        fr = {"type": e["type"], "stations": e["stations"], "pages": ["%s / %s" % q for q in pages], "stock": [v for v in cur if v in stock],
              "offered": cur, "add": [], "add_review": [], "drop_review": [], "not_on_sheets": [v for v in cur if v not in store_block]}
        rec["families"][fid] = fr
        stat["aircraft-families"] += 1
        stat["families not on the sheets"] += 0 if pages else 1
        if not pages or not nat:
            continue
        cur_blocks = {store_block[v] for v in cur if v in store_block}
        ref_mass = mass(e["default"].lower()) or next((mass(v) for v in cur if mass(v)), 0)
        stock_pref = {pref(v) for v in cur if v in stock} or {pref(v) for v in cur}
        for v in cur:                                    # D1
            bi = store_block.get(v)
            if v in stock or bi is None:
                continue
            b = blocks[bi]
            key = (b["workbook"], b["page"])
            if b["ops"] and not any(op_row(b, c) for c in nat.values()):
                listed = [c for c in nat.values() if has_code(page_generic.get(key, ()), c)]
                cls = "nation listed for the family, variant not stated" if listed else ("operator list researched per nation" if b["workbook"] in FULL_LISTS else "operator list incomplete (bombs, charges)")
                d = {"aircraft": ac, "family": fid, "store": v, "variant": b["block"], "page": b["page"], "workbook": b["workbook"], "class": cls,
                     "nations": " ".join(nat.values()), "variant_operators": " ".join(sorted({o["code"] for o in b["ops"]})), "stations": " ".join(e["stations"])}
                fr["drop_review"].append({k: d[k] for k in ("store", "variant", "class")})
                drops.append(d)
        for pg in pages:                                 # A1..A5
            for n, c in nat.items():
                if has_code(page_generic.get(pg, ()), c) and not any(op_row(blocks[bi], c) for bi in page_blocks[pg]):
                    unknown[(pg[0], pg[1], c)]["aircraft"].add(ac)
            for bi in page_blocks[pg]:
                if bi in cur_blocks:
                    continue
                b = blocks[bi]
                rows = {n: op_row(b, c) for n, c in nat.items()}
                rows = {n: o for n, o in rows.items() if o}
                if not rows:
                    continue
                elig = {nat[n] for n in rows}
                H = home(b) or page_home.get(pg, "")
                cands, local_only = [], False
                for x in b["stores"]:
                    if stype(x["store"], x) != e["type"] or (x["used"].startswith("✗") and any(w in x["used"].lower() for w in BAD_USED)):
                        continue
                    P = PREF_NATION.get(pref(x["store"]))
                    own = P in elig
                    if own or P is None or P == H:
                        cands.append((x, own))
                    else:
                        local_only = True
                for n in [n for n, o in rows.items() if {x2.lower() for x2 in (o.get("stores") or [])} & set(cur)]:
                    del rows[n]                              # that nation's row names a store the station already offers
                    stat["nation rows whose named store is already offered"] += 1
                if not rows:
                    continue
                named = {x2.lower() for o in rows.values() for x2 in (o.get("stores") or [])}
                if any(t[0]["store"] in named for t in cands):      # the nation's own operator row names its store
                    cands = [t for t in cands if t[0]["store"] in named]
                if not cands:
                    if not b["stores"]:
                        k = (b["workbook"], b["page"], b["block"])
                        nostore[k]["aircraft"].add(ac); nostore[k]["nations"].update(elig)
                    elif local_only:
                        stat["variants with only another nation's local copy"] += 1
                    continue
                cands.sort(key=lambda t: (t[0]["store"] not in scan, not t[1], pref(t[0]["store"]) not in stock_pref, pref(t[0]["store"]) != pref(ac),
                                          (scan.get(t[0]["store"]) or {}).get("layer") != "base", -used_n(t[0])))
                x, own = cands[0]
                st = x["store"]
                why = []
                if "US" in rows and service and not US_ANY_SERVICE:   # A4 (off since Brikan's card of Dec 19: the USA is one nation)
                    G = US_PREF.get(pref(st))
                    if G and G != service and service not in us_tags(b, rows["US"]):
                        if len(rows) == 1:
                            why.append("other US service (%s store on a %s aircraft, and the sheet does not name this service)" % (G, service))
                        else:
                            rows = {n: o for n, o in rows.items() if n != "US"}
                sy = store_year(st)
                years = {n: max(sy, o["ioc"] or 0) for n, o in rows.items()}
                held = {}                                    # P1..P3: the version against the aircraft's service period
                for n in list(rows):
                    y, c = years[n], nat[n]
                    s = sv.get(n) or []
                    sf = (s[0] if s and s[0] else 0) or (min(froms) if froms else 0)
                    se = s[1] if len(s) > 1 else 0
                    if se and y > se:                        # P1
                        period.append({"aircraft": ac, "family": fid, "store": st, "variant": b["block"], "page": b["page"], "workbook": b["workbook"],
                                       "nation": c, "version_year": y, "service_from": sf, "service_to": se})
                        del rows[n]
                    elif not se and sf and y > sf + LATE_YEARS:   # P2
                        held[n] = "arrived %d+ years after the aircraft entered service and the game gives no retirement year" % LATE_YEARS
                    elif sf and e["type"] in AGEING and y < sf - OLD_YEARS and any(
                            y < ((op_row(blocks[b2], c) or {}).get("ioc") or 0) <= sf for b2 in page_blocks[pg]):   # P3
                        held[n] = "over %d years older than the aircraft and already replaced by a newer version for that nation%s" % (OLD_YEARS, " [service year estimated]" if est else "")
                if not rows:
                    stat["versions left out: all nations had retired the aircraft"] += 1
                    continue
                m = mass(st)
                ratio = round(m / ref_mass, 2) if m and ref_mass else 0
                if st not in scan:
                    why.append("store not in ALM's scan (no aircraft carries it)")
                if ratio and not (SIZE_LO <= ratio <= SIZE_HI):
                    why.append("size differs (mass x%s)" % ratio)

                def entry(ns, reasons):
                    yy = {n: years[n] for n in ns}
                    own2 = PREF_NATION.get(pref(st)) in {nat[n] for n in ns}
                    return {"aircraft": ac, "family": fid, "store": st, "variant": b["block"], "page": b["page"], "workbook": b["workbook"], "store_year": sy,
                            "year": min(yy.values()), "years": yy, "nations": " ".join("%s %d" % (nat[n], y) for n, y in sorted(yy.items())),
                            "not_for": " ".join(nat[n] for n in nat if n not in ns), "confidence": "/".join(sorted({rows[n]["confidence"] or "?" for n in ns})),
                            "copy": "own nation" if own2 else "home copy (%s)" % (H or "?"), "mass_kg": m, "mass_ratio": ratio, "layer": (scan.get(st) or {}).get("layer", ""),
                            "stations": " ".join(e["stations"]), "why": "; ".join(reasons)}
                firm = [n for n in rows if n not in held]
                if why:
                    firm, late_ns = [], list(rows)
                else:
                    late_ns = list(held)
                if firm:
                    a = entry(firm, [])
                    adds.append(a)
                    fr["add"].append({k: a[k] for k in ("store", "variant", "year", "years", "confidence", "copy")})
                if late_ns:
                    a = entry(late_ns, why + sorted({held[n] for n in late_ns if n in held}))
                    review.append(a)
                    fr["add_review"].append({k: a[k] for k in ("store", "variant", "year", "years", "why")})
    out[ac] = rec

def tsv(name, head, rows):
    with open(os.path.join(HERE, name), "w", encoding="utf-8") as fh:
        fh.write("\t".join(head) + "\n")
        for r in rows:
            fh.write("\t".join(str(r.get(h, "")).replace("\t", " ") for h in head) + "\n")

AH = ["aircraft", "family", "store", "variant", "workbook", "page", "store_year", "year", "nations", "not_for", "confidence", "copy", "mass_kg", "mass_ratio", "layer", "stations"]
tsv("eligible_add.tsv", AH, adds)
tsv("eligible_add_review.tsv", AH + ["why"], review)
tsv("eligible_period_skipped.tsv", ["aircraft", "family", "store", "variant", "workbook", "page", "nation", "version_year", "service_from", "service_to"], period)
tsv("eligible_drop_review.tsv", ["aircraft", "family", "store", "variant", "workbook", "page", "class", "nations", "variant_operators", "stations"], drops)
ns = [{"workbook": k[0], "page": k[1], "variant": k[2], "n_aircraft": len(v["aircraft"]), "nations": " ".join(sorted(v["nations"])), "aircraft": " ".join(sorted(v["aircraft"]))}
      for k, v in sorted(nostore.items(), key=lambda kv: -len(kv[1]["aircraft"]))]
tsv("eligible_no_store.tsv", ["workbook", "page", "variant", "n_aircraft", "nations", "aircraft"], ns)
un = [{"workbook": k[0], "page": k[1], "nation": k[2], "n_aircraft": len(v["aircraft"]), "aircraft": " ".join(sorted(v["aircraft"]))} for k, v in sorted(unknown.items())]
tsv("eligible_variant_unknown.tsv", ["workbook", "page", "nation", "n_aircraft", "aircraft"], un)
newac = [{"aircraft": ac, "nations": " ".join(r["nations"].values()), "weapon_families": len(r["families"]),
          "stock_stores": " ".join(sorted({v for f in r["families"].values() for v in f["stock"]})),
          "add": sum(len(f["add"]) for f in r["families"].values()), "add_review": sum(len(f["add_review"]) for f in r["families"].values()),
          "drop_review": sum(len(f["drop_review"]) for f in r["families"].values())} for ac, r in sorted(out.items()) if r["new_aircraft"]]
tsv("new_aircraft.tsv", ["aircraft", "nations", "weapon_families", "add", "add_review", "drop_review", "stock_stores"], newac)
for fn in ("eligible_drop.tsv", "eligible_size_review.tsv", "eligible_needs_scan.tsv"):      # first-pass names, now merged into the review files
    q = os.path.join(HERE, fn)
    if os.path.isfile(q):
        open(q, "w", encoding="utf-8").write("superseded: see eligible_add_review.tsv and eligible_drop_review.tsv\n")
# Brikan, card Dec 19 08:18 UTC: "Remove only AIM-9C, 9G and 9H" (US Navy only) from planes whose nations have no operator row.
REMOVE_STORES = {"usn_aim-9c", "usn_aim-9g", "usn_aim-9h"}
rem, remrows = {}, []
for d in drops:
    if d["store"] in REMOVE_STORES and d["class"] == "operator list researched per nation" and d["variant_operators"] == "USA":
        rem.setdefault(d["aircraft"], {}).setdefault(d["family"], []).append({"store": d["store"], "variant": d["variant"], "stations": d["stations"].split()})
        remrows.append(d)
tsv("eligible_remove.tsv", ["aircraft", "family", "store", "variant", "workbook", "page", "nations", "variant_operators", "stations"], remrows)
json.dump({"_doc": "Versions to stop offering (Brikan's card of Dec 19 08:18 UTC: remove only AIM-9C, 9G and 9H). aircraft -> station family id -> versions. Each is offered today as a non-stock version; the Air-to-air sheet lists only the USA as operator and no nation flying the aircraft is the USA. Stock stores are never listed. The other rows of eligible_drop_review.tsv wait for the sheet check.",
           "aircraft": rem}, open(os.path.join(HERE, "reference_removals.proposed.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
print("REMOVE: %d option rows on %d aircraft" % (len(remrows), len(rem)))
prop = {}
for a in adds:
    prop.setdefault(a["aircraft"], {}).setdefault(a["family"], []).append({"store": a["store"], "variant": a["variant"], "sheet": "%s / %s" % (a["workbook"], a["page"]),
        "year": a["year"], "nations": a["years"], "confidence": a["confidence"], "copy": a["copy"], "stations": a["stations"].split()})
json.dump({"_doc": "Firm additions only. aircraft -> station family id -> versions to offer next to the ones the family has today. nations = game nation name -> first year for that nation (already max(store year, nation's sheet year)); a nation of the aircraft that is not listed does not get the version. year = the earliest of those. Built by research/airframe-config/eligible.py from the reference sheets of 2026-12-19 and build/scan + build/stations of Dec 19 03:41 UTC. Stock loadouts are not touched.",
           "aircraft": prop}, open(os.path.join(HERE, "reference_versions.proposed.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
json.dump({"_doc": "Per aircraft and weapon family (the sheet's family id). add = variants of the same reference page that a nation flying the aircraft had, with a store in game, not offered today; years per game nation = max(store year, that nation's year). add_review / drop_review = lists to look at, nothing to apply as is. Stock stores are never listed for dropping. Rules in eligible.py.",
           "workbooks": ref["workbooks"], "prefix_nation": PREF_NATION, "aircraft": out}, open(os.path.join(HERE, "eligible_versions.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
C = collections.Counter
md = ["# Eligible weapon versions per aircraft (reference sheets of 2026-12-19, ALM scan of Dec 19 03:41 UTC)", "",
      "Aircraft sheets: %d. New since Dec 15 (%d): %s." % (stat["aircraft"], len(newac), ", ".join(r["aircraft"] for r in newac)),
      "Weapon families on stations: %d aircraft-families; %d have no store on the reference sheets; %d aircraft have no known nation." % (stat["aircraft-families"], stat["families not on the sheets"], stat["aircraft without a known nation"]), "",
      "## Add (firm)", "", "%d versions on %d aircraft, %d distinct stores." % (len(adds), len({a["aircraft"] for a in adds}), len({a["store"] for a in adds})),
      "- by workbook: " + ", ".join("%s %d" % kv for kv in C(a["workbook"] for a in adds).most_common()),
      "- by copy: " + ", ".join("%s %d" % kv for kv in C(a["copy"].split(" (")[0] for a in adds).most_common()),
      "- top stores: " + ", ".join("%s (%d)" % kv for kv in C(a["store"] for a in adds).most_common(20)), "",
      "## Add, to review (not applied)", "", "%d rows." % len(review)]
md += ["- %s: %d" % kv for kv in C(re.sub(r" \(.*", "", w) for a in review for w in a["why"].split("; ")).most_common()]
md += ["", "## Offered today, but no nation of the aircraft has an operator row (review list, nothing dropped)", "", "%d rows on %d aircraft, %d distinct stores." % (len(drops), len({d["aircraft"] for d in drops}), len({d["store"] for d in drops}))]
md += ["- %s: %d" % kv for kv in C(d["class"] for d in drops).most_common()]
md += ["- top stores: " + ", ".join("%s (%d)" % kv for kv in C(d["store"] for d in drops).most_common(15)), "",
       "## Gaps", "", "- eligible variants with no store in game: %d (top: %s)" % (len(ns), ", ".join("%s %s (%s aircraft)" % (r["page"], r["variant"], r["n_aircraft"]) for r in ns[:8])),
       "- nation listed for a family with no variant stated: %d (page, nation) pairs" % len(un),
       "- variants whose only store is another nation's local copy: %d aircraft-variants skipped" % stat["variants with only another nation's local copy"],
       "- nation rows left out because the version came after that nation retired the aircraft (game ServiceDate): %d (eligible_period_skipped.tsv)" % len(period), ""]
open(os.path.join(HERE, "ELIGIBLE.md"), "w", encoding="utf-8").write("\n".join(md))
print("\n".join(md))
