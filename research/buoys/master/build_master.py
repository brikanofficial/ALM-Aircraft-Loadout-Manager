"""Builds the master sonobuoy table (one row per catalog buoy) from the research agents' out_M*.json, the research catalog
(known values, older specs), the game's values (game_buoys.json) and the airframe research (who flies it)."""
import json, glob, sys, re
R = json.load(open(sys.argv[1])); G = json.load(open(sys.argv[2])); OUT = sys.argv[3]
cat = R["catalog"]
use = lambda l: str(l.get("status") or "").lower() in ("sourced", "user_ai") and str(l.get("source") or "").strip()
flown = {}
for sid, a in R["airframes"].items():
    for l in a["buoys"]:
        if use(l): flown.setdefault(l["key"], set()).add(a.get("operator") or "?")
    for oe in a.get("own_equivalents") or []:  # Brikan 2026-12-11: a nation's own copy flies in place of the foreign type
        if str(oe.get("status") or "").lower() in ("sourced", "user_ai"):
            for own in (oe.get("buoys") or {}).values(): flown.setdefault(own, set()).add(a.get("operator") or "?")
agent = {}
HERE = __import__("os").path.dirname(__import__("os").path.abspath(__file__))  # out_M*.json and sheet_order.py sit beside this script
for p in sorted(glob.glob(__import__("os").path.join(HERE, "out_M*.json"))):
    for e in json.load(open(p)): agent[e["key"]] = e
def j(v):
    if v is None or v == "": return None
    if isinstance(v, list): return "; ".join(str(x) for x in v if x not in (None, ""))
    if isinstance(v, dict): return "; ".join("%s: %s" % kv for kv in v.items())
    return v
def first(*vals):
    for v in vals:
        if v not in (None, "", []): return v
    return None
CUR = {}
def fa(field, *fallback):
    """The master research's value; it replaces the catalog's (the agents checked those and removed unsourced ones), so the
    catalog is a fallback only for a buoy no agent covered."""
    if CUR.get("a"):
        return j(CUR["a"].get(field))
    return first(*fallback)
def extra(n, c, g, own):
    """Brikan's decisions on the row (renames, splits) and the date basis of ALM's own store (Brikan's date rule,
    2026-12-11: IOC = introduction to service, preferred; FOC = full operation, IOC + 2 when no source gives it)."""
    add = [d for d in c.get("decisions") or [] if d not in (n or "")]
    if own and g and g.get("ioc_note") and g.get("layer") == "local:ALM additions":
        add.append("ALM store %s: IOC %s (%s); FOC %s (%s)." % (own, g.get("ioc") or "-", g.get("ioc_note"), g.get("foc") or "-",
                                                                g.get("foc_note") or "no note"))
    return " ".join(x for x in [n] + add if x) or None
H = ["Buoy", "Also known as", "Nation", "Kind", "First test", "In service (IOC)", "Retired", "Size class", "Length (mm)", "Diameter (mm)",
     "Mass (kg)", "Dispensers / launchers", "RF range (km)", "RF channels", "Operators", "Manufacturer",
     "Life (h)", "Hydrophone depth (m)", "Listening band (Hz)", "Active frequency (Hz)", "Source level (dB)", "Sensitivity", "Directional",
     "Detection range (km)", "Processors",
     "Game store", "Game IOC / FOC", "Game mass (kg)", "Game life (h)", "Game depth (m; files give ft)", "Game transmit range (nmi)", "Game sonar",
     "Flown by (aircraft research)", "Notes", "Sources"]
rows = []
for k in sorted(cat, key=lambda k: ((cat[k].get("nation") or ""), k)):
    c = cat[k]; a = agent.get(k) or {}; sp = c.get("specs") or {}
    CUR["a"] = agent.get(k)
    st = (c.get("game_store") or "").lower(); alt = (c.get("alm_store") or "").lower(); own = (c.get("alm_copy") or "").lower()
    g = (G.get(own) if own and own in (st, alt) else None) or G.get(st) or G.get(alt) or {}  # Brikan 2026-12-11: ALM's own copy shows
    gs = g.get("sonar_params") or {}
    if g:
        son = ("active %s km, gain %s, %s" % (gs.get("ActiveRange"), gs.get("ActiveGain"), gs.get("ActiveFrequency")) if str(gs.get("IsActiveOnly")).lower() == "true"
               else "passive %s km, gain %s, %s, processing %s%s, bearing %s deg" % (gs.get("PassiveRange"), gs.get("Gain"), gs.get("SonarFrequency"),
               gs.get("SignalProcessing"), ", narrowband" if str(gs.get("NarrowBandCapable")).lower() == "true" else "", gs.get("AngularResolution")))
    life = g.get("life_s")
    DEC3 = c.get("year_basis") == "deliveries / contract records"  # Brikan 2026-12-11 (question 3): delivery and contract dates win
    srcs = [s.get("url") for s in (a.get("sources") or []) if s.get("url")] + [s.get("url") for s in (c.get("sources") or []) if s.get("url")]
    if DEC3: srcs = [s.get("url") for s in (c.get("sources") or []) if s.get("url")] + srcs  # the year's source first
    srcs = list(dict.fromkeys(srcs))
    rows.append([re.sub(r"^AN/", "", c.get("designation") or k), fa("aka", c.get("nickname"), c.get("nato_name")), c.get("nation"),
        fa("kind", c.get("kind")), fa("first_test_year", c.get("first_test_year")), (c.get("service_year") if DEC3 else fa("service_year", c.get("service_year"), sp.get("service_year"))),
        a.get("retired_year"), fa("size_class", sp.get("size_class")),
        fa("length_mm", (sp.get("length_m") or 0) * 1000 or None), fa("diameter_mm", (sp.get("diameter_m") or 0) * 1000 or None),
        fa("mass_kg", c.get("mass_kg"), sp.get("mass_kg")), j(a.get("dispensers")), a.get("rf_range_km"), fa("rf_channels", sp.get("rf_channels")),
        fa("operators", "; ".join("%s %s%s" % (o.get("nation") or "", o.get("service") or "", (" " + str(o["from"])) if o.get("from") else "") for o in (c.get("operators") or [])) or None),
        j(a.get("manufacturer")), fa("life_h", j(sp.get("life_h"))), fa("hydrophone_depth_m", j(sp.get("hydrophone_depths_m"))),
        fa("band_hz", j(sp.get("band_hz"))), j(a.get("active_frequency_hz")), j(a.get("source_level_db")), j(a.get("sensitivity")),
        j(a.get("directional")), j(a.get("detection_range_km")), fa("processors", c.get("system")),
        (st or ("none (master-list row only)" if c.get("row_only") else "none")) + ((" (ALM store: %s)" if alt == own else " (ALM stand-in: %s)") % alt if alt else ""), ("%s / %s%s" % (g.get("ioc") or "-", g.get("foc") or "-", " (FOC = IOC + 2)" if "IOC + 2" in (g.get("foc_note") or "") else "")) if g else None,
        g.get("mass_kg"), round(int(life) / 3600, 2) if life and str(life).isdigit() else None, g.get("sonar_depth_m"), g.get("transmitter_range_nmi"),
        son if g else None, "; ".join(sorted(flown.get(k, ()))) or None, extra((lambda n: (("In service %s from delivery and contract records%s (Brikan 2026-12-11)." % (c.get("service_year"), "; was %s" % c["service_year_before"] if c.get("service_year_before") else "")) + (" " + n if n else "")) if DEC3 else n)(fa("notes", c.get("notes"))), c, g, own), " ".join(srcs[:8]) or None])
import sys; sys.path.insert(0, HERE); import sheet_order as so  # Brikan 2026-12-11: country, kind, year, name
names = {r[0] for r in rows}
for r in rows:
    r[3] = so.KIND_FIX.get(r[3], r[3]); r[4:4] = [so.introduced(r[4], r[5]), so.derived(r[0], names)]
# Brikan 2026-12-11: a master-list-only variant sits in its parent's kind group and names its parent
byname = {re.sub(r"^AN/", "", cat[k].get("designation") or k): k for k in cat}
rowof = {byname.get(r[0]): r for r in rows}
for k, c in cat.items():
    if c.get("row_only") and c.get("parent") in rowof and k in rowof:
        r, pr = rowof[k], rowof[c["parent"]]
        r[3] = pr[3]
        if not r[5]:
            r[5] = "variant of %s" % pr[0]
# a new variant with no research of its own takes its family's kind (the first member, by order, that has research)
fam = {}
for k, c in cat.items():
    if c.get("family"):
        fam.setdefault(c["family"], []).append((int(c.get("order") or 0), k))
for k, c in cat.items():
    if k in rowof and k not in agent and c.get("family"):
        sib = next((s for _, s in sorted(fam[c["family"]]) if s in agent and s in rowof), None)
        if sib:
            rowof[k][3] = rowof[sib][3]
for k, c in cat.items():  # still a raw kind: take the unlettered row's (SSQ-2B from SSQ-2, SSQ-125B from SSQ-125)
    if k in rowof and k not in agent and ("_" in (rowof[k][3] or "") or rowof[k][3] == "multistatic"):
        m = re.fullmatch(r"(.+?\d)[A-Z]", rowof[k][0])
        base = next((x for x in rows if m and x[0] == m.group(1)), None)
        if base:
            rowof[k][3] = base[3]
rows.sort(key=lambda r: so.sort_key(r[2], r[3], r[4], r[0])); H[4:4] = ["Introduced", "Derived from"]
json.dump({"header": H, "rows": rows}, open(OUT, "w"), ensure_ascii=False)
print(len(rows), "rows;", sum(1 for k in cat if k in agent), "with agent research")
