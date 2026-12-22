"""Airframes and Effect tabs of the research sheet (Brikan 2026-12-11: refresh both from the current data).

Airframes: one row per researched link of each aircraft (research/buoys/buoy_research.json), with what ALM's build did
with it ('In ALM', read from the built sheets' notes and buoy entries), then the links Brikan removed.
Effect: one row per aircraft that ALM's buoy rules cover, from the built sheets (build/stations/<aircraft>.json).

Run from the ALM2 folder: python3 research/buoys/master/build_tabs.py [research.json] [out.json]"""
import ast
import json
import os
import re
import sys

RES = sys.argv[1] if len(sys.argv) > 1 else "research/buoys/buoy_research.json"
OUT = sys.argv[2] if len(sys.argv) > 2 else "research/buoys/_work/tabs_1212.json"
R = json.load(open(RES, encoding="utf-8"))
CAT, AF = R["catalog"], R["airframes"]
ACS = sorted(x.strip() for x in open(os.path.expanduser("~/alm393/w/buoyall.txt")).read().split(",") if x.strip())


def usable(l):
    return str(l.get("status") or "").lower() in ("sourced", "user_ai") and str(l.get("source") or "").strip()


def plain(d):
    return re.sub(r"^AN/", "", d or "")


def dict_of(v):
    if isinstance(v, str):
        try:
            v = ast.literal_eval(v)
        except (ValueError, SyntaxError):
            return {"note": v}
    return v if isinstance(v, dict) else {}


def recheck(l):
    r2, r1 = dict_of(l.get("recheck2")), dict_of(l.get("recheck"))
    if r2.get("verdict") or r2.get("note"):
        return "%s (foreign-language sources): %s" % (r2.get("verdict") or "", r2.get("note") or "")
    if r1.get("verdict") or r1.get("note"):
        return "%s: %s" % (r1.get("verdict") or "", r1.get("note") or "")
    return None


def sheet(ac):
    try:
        return json.load(open("build/stations/%s.json" % ac, encoding="utf-8"))
    except FileNotFoundError:
        return None


def buoys_of(d):
    """The sheet's buoy pool (buoys/types): what the Custom editor offers. Station 'variants' are the stock premade
    loadouts, which ALM leaves alone. A store listed twice keeps its offered (not withdrawn) entry."""
    out = {}
    for e in (d.get("buoys") or {}).get("types") or []:
        if e["store"] not in out or (out[e["store"]].get("withdrawn") and not e.get("withdrawn")):
            out[e["store"]] = e
    return out


def stores_of(key):
    """The stores a catalog row can be offered as: its ALM copy, its game store, an ALM stand-in, then the stock stores
    its copy took over (where an own equivalent may stand in)."""
    c = CAT.get(key) or {}
    first = [(c.get(f) or "").lower() for f in ("alm_copy", "game_store", "alm_store")]
    later = [(c.get("stock_store") or "").lower()] + [x.lower() for x in c.get("replaces") or []]
    return [x for x in first if x], [x for x in later if x]


by_des = {plain(c.get("designation") or k).upper(): k for k, c in CAT.items()}
air, eff = [], []
for ac in sorted(set(ACS) | set(AF)):
    a, d = AF.get(ac) or {}, sheet(ac)
    notes = [n for n in (d or {}).get("notes") or [] if n.get("kind", "").startswith("buoy")]
    ents = buoys_of(d) if d else {}
    fam = {}  # (designation, year) -> variant designation, from the family-link notes
    for n in notes:
        m = re.match(r"(.+?) from (\d+) names the family: the (.+?) of that year", n["detail"])
        if n["kind"] == "buoy_family_link" and m:
            fam[(plain(m.group(1)).upper(), int(m.group(2)))] = plain(m.group(3))
    copies = {}  # stock store -> (stock store, ALM variant, year), from the build's notes
    for n in notes:
        m = re.match(r"(\S+) is offered as ALM's own (\S+) from (\d+)", n["detail"])
        if n["kind"] == "buoy_alm_copy" and m:
            copies[m.group(1)] = (m.group(1), m.group(2), m.group(3))
    ruled = {}
    for ro in a.get("ruled_out") or []:
        for k in ro.get("buoys") or []:
            ruled[k] = ro.get("why") or ""
    # ---- Airframes rows ----
    if ac in AF:
        for l in a.get("buoys") or []:
            key = l.get("key") or ""
            des = plain((CAT.get(key) or {}).get("designation") or l.get("designation") or key)
            if str(l.get("status")).lower() == "removed":
                alm = "Removed: %s" % (l.get("removed_why") or "Brikan 2026-12-11")
            elif not usable(l):
                alm = "Lead, not counted"
            elif str(l.get("basis") or "").lower() == "tested" and any(
                    usable(x) and x.get("key") == key and str(x.get("basis") or "").lower() != "tested" for x in a.get("buoys") or []):
                alm = "Not used for the year: a service link to the same buoy sets it (Brikan 2026-12-12)"
            elif key in ruled:
                alm = "Not applied: ruled out (%s)" % ruled[key]
            else:
                y = int(str(l.get("from") or 0)[:4] or 0)
                var = fam.get((plain(l.get("designation") or key).upper(), y))
                own, stock = stores_of(by_des.get(var.upper(), "")) if var else stores_of(key)
                st = next((x for x in own if x in ents), own[0] if own else "")
                e = ents.get(st)
                if not e or e.get("withdrawn"):  # an own equivalent may stand in for the stock store
                    e2 = next((ents[x] for x in own + stock if x in ents and ents[x].get("same_as")), None)
                    e = e2 or e
                swap = next((copies[x] for x in stock + own if x in copies), None)
                if (not e or (e.get("withdrawn") and not e.get("same_as"))) and swap:
                    alm = "Applied through the stock %s: offered as %s from %s" % swap
                elif e and not e.get("withdrawn"):
                    alm = "Applied%s: %s from %s" % (" as the %s" % var if var else "", st, e.get("from") or "the store's year")
                    if e.get("replaced_by"):
                        alm += ", then %s from %s" % (e["replaced_by"], e.get("replaced_from"))
                elif e and e.get("same_as"):
                    alm = "Applied as %s (%s's own buoy) from %s" % (e["same_as"], a.get("operator") or "the operator", e.get("from"))
                elif any(n["kind"] == "buoy_no_store" and plain(l.get("designation") or "") in n["detail"] for n in notes) or not st:
                    alm = "No game store"
                else:
                    alm = "Not applied (see the Effect tab)"
            air.append([ac, a.get("airframe"), a.get("operator"), des, l.get("basis"), l.get("from"), l.get("status"), alm,
                        recheck(l), l.get("program"), l.get("source")])
        for l in a.get("removed_links") or []:
            des = plain((CAT.get(l.get("key")) or {}).get("designation") or l.get("designation") or l.get("key"))
            air.append([ac, a.get("airframe"), a.get("operator"), des, l.get("basis"), l.get("from"), "removed",
                        "Removed: %s" % (l.get("removed_why") or "Brikan 2026-12-11"), recheck(l), l.get("program"),
                        l.get("source")])
    # ---- Effect rows ----
    if ac not in ACS:
        continue
    live = sorted((e for e in ents.values() if not e.get("withdrawn")), key=lambda e: (e.get("from") or 0, e["store"]))
    offers = ["%s@%s%s%s" % (e["store"], e.get("from") or "store year", "*" if e.get("researched") else "",
                             " (then %s from %s)" % (e["replaced_by"], e.get("replaced_from")) if e.get("replaced_by") else "")
              for e in live]
    swapped = []
    for n in notes:
        m = re.match(r"(\S+) is offered as ALM's own (\S+) from", n["detail"])
        if n["kind"] == "buoy_alm_copy" and m:
            swapped.append("%s -> %s" % (m.group(1), m.group(2)))
        elif n["kind"] == "buoy_straight_copy":
            m = re.match(r"(\S+) is a straight copy of (\S+)", n["detail"])
            if m:
                swapped.append("%s -> %s (straight copy)" % (m.group(1), m.group(2)))
    for e in sorted(ents.values(), key=lambda e: e["store"]):
        if e.get("withdrawn") and e.get("same_as"):
            swapped.append("%s -> %s (own buoy)" % (e["store"], e["same_as"]))
    for n in notes:
        if n["kind"] == "buoy_ruled_out":
            t = re.sub(r"^none carried: ", "", n["detail"])
            swapped.append("ruled out: %s" % (t[:160] + ("..." if len(t) > 160 else "")))
    swapped = list(dict.fromkeys(swapped))
    nostore = sorted({plain(re.sub(r" \(.*", "", n["detail"])) for n in notes if n["kind"] == "buoy_no_store"})
    leads = sorted({plain(re.sub(r" \(.*", "", n["detail"])) for n in notes if n["kind"] == "buoy_research_recorded"})
    if not ents:
        res = "No buoys offered" + ("" if ac in AF else " (no research record)")
    elif any(e.get("researched") for e in live):
        res = "Researched list applied"
    elif not live:
        res = "Ruled out (hidden)"
    else:
        why = ("no research record" if ac not in AF else "unverified leads only" if leads else
               "researched buoys have no game store" if nostore else "no evidence either way")
        res = "Stock list as ALM variants (%s)" % why
    eff.append([ac, a.get("airframe") or "", res, ", ".join(offers), "; ".join(swapped), ", ".join(nostore), ", ".join(leads),
                a.get("service_from"), a.get("acoustic_system"), a.get("launcher")])
json.dump({"airframes": air, "effect": eff}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
print(len(air), "Airframes rows;", len(eff), "Effect rows")
