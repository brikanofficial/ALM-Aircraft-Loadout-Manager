"""Compiles the family audit (agents A1..A4) into rows for the "Family audit" tab of the research sheet.
One row per family, in the master list's order (country, kind, year, name); extra entries (stock lettered stores) after it."""
import json, glob, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "master")); import sheet_order as so
fam = json.load(open(os.path.join(HERE, "families.json"))); U = json.load(open(os.path.join(HERE, "usage.json")))
W = json.load(open(os.path.join(HERE, "all_buoy_stores.json")))
master = json.load(open(os.path.join(HERE, "..", "master", "master_rows_dec.json")))["rows"]
order = {r[0]: i for i, r in enumerate(master)}
nation = {r[0]: r[2] for r in master}
out = []
for p in sorted(glob.glob(os.path.join(HERE, "out_A*.json"))):
    for f in json.load(open(p)): f["_agent"] = os.path.basename(p)[4:6]; out.append(f)

def yr(v):
    y = v.get("service_year")
    return str(y) if y else "year not found"

def src_of(s):
    return "%s: \"%s\"%s" % (s.get("url"), s.get("quote"), (" (%s)" % s["translation"]) if s.get("translation") and s.get("language") not in (None, "en") else "")

def aircraft(stores):
    rows = []
    for s in stores:
        ac = ["%s (from %s)" % (af, t.get("from") or "start") for af, ts in sorted(U.items()) for t in ts if t["store"] == s and not t.get("withdrawn")]
        if ac: rows.append("%s: %d aircraft - %s" % (s, len(ac), ", ".join(ac[:12]) + (" ..." if len(ac) > 12 else "")))
    return "\n".join(rows) or None

def fmt_set(d):
    if not d: return "file values kept"
    parts = []
    for k, v in d.items():
        if v in (None, "", []): continue
        parts.append("%s %s" % (k, ", ".join(str(x) for x in v) if isinstance(v, list) else v))
    return "; ".join(parts) or "file values kept"

rows = []
for f in out:
    n = f["family"]; fm = f.get("first_model") or {}
    variants = []
    if fm.get("designation") and not any((v.get("designation") or "") == fm.get("designation") for v in f.get("variants") or []):
        variants.append("%s (first model, %s)" % (fm["designation"], yr(fm)))
    for v in f.get("variants") or []:
        variants.append("%s (%s%s)%s" % (v.get("designation"), yr(v), ("-%s" % v["end_year"]) if v.get("end_year") else "",
                                         "" if v.get("status") == "sourced" else " - lead"))
    stores = [s.get("store") for s in f.get("store_matches") or []]
    sm = ["%s (%s, \"%s\") = %s [%s]" % (s.get("store"), (W.get(s.get("store")) or {}).get("source", "?"), (W.get(s.get("store")) or {}).get("name", "?"),
                                          s.get("best_match"), s.get("confidence")) for s in f.get("store_matches") or []]
    pr = ["%s \"%s\" from %s: %s%s" % (a.get("store_id"), a.get("name"), a.get("alias_of"), fmt_set(a.get("set")),
                                    "" if (a.get("status") or "sourced") == "sourced" else " (lead)") for a in f.get("proposed_alm_stores") or []]
    srcs = []
    for v in ([fm] if fm else []) + list(f.get("variants") or []) + list(f.get("proposed_alm_stores") or []):
        for s in v.get("sources") or []:
            u = s.get("url") if isinstance(s, dict) else s if isinstance(s, str) and s.startswith("http") else None
            if u and u not in srcs: srcs.append(u)
    todo = (f.get("notes") or "").strip()
    if f.get("blocked_sites"): todo += ("\n" if todo else "") + "Blocked sites (open in your browser): " + "; ".join(f["blocked_sites"])
    key = (order.get(n, 10 ** 6), so.sort_key(nation.get(n, ""), "", None, n))
    rows.append((key, [n, nation.get(n) or (fam.get(n) or {}).get("nation"), f.get("unlettered_is"), "\n".join(variants) or None,
                       "\n".join(sm) or None, "\n".join(pr) or "none", aircraft(stores), f.get("master_row"), todo or None,
                       "\n".join(srcs[:10]) or None, None]))
rows.sort(key=lambda r: r[0])
H = ["Family", "Nation", "Unlettered name is", "Variants (in service)", "Game stores and the variant each matches", "Proposed ALM stores",
     "Aircraft that get these stores now", "Master list", "Notes and open questions", "Sources", "Decision"]
json.dump({"header": H, "rows": [r for _, r in rows]}, open(os.path.join(HERE, "audit_rows.json"), "w"), ensure_ascii=False)
print(len(rows), "families from", sorted({f["_agent"] for f in out}))
