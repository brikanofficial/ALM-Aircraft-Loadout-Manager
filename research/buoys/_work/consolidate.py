import json, re
O = "/mnt/user-data/outputs/"
W = json.load(open(O + "buoys_catalog_west.json")); E = json.load(open(O + "buoys_east.json"))
C = json.load(open(O + "buoys_airframes_c.json")); D = json.load(open(O + "buoys_airframes_d.json")); SP = json.load(open(O + "buoys_specs_older.json"))
def key(d):
    d = (d or "").upper().strip()
    if d.startswith("MK 1C") or d.startswith("MK1C"): return "MK1C"
    d = re.sub(r"\(.*?\)", "", d.replace("AN/", "")).replace(" ", "")
    return d
cat = {}
for b in W["buoys"] + E["buoys"]:
    k = key(b["designation"]); c = dict(b); c.pop("key", None); cat[k] = c
for s in SP["buoys"]:
    k = key(s["designation"])
    c = cat.setdefault(k, {"designation": s["designation"], "nation": s.get("nation"), "kind": s.get("kind"),
                           "service_year": s.get("service_year"), "game_store": None, "operators": [], "sources": [], "status": s.get("status")})
    c["specs"] = {x: s.get(x) for x in ("size_class", "length_m", "diameter_m", "mass_kg", "hydrophone_depths_m", "band_hz", "rf_channels",
                                        "life_h", "active", "detection", "retardation", "used_with", "sources", "status", "notes")}
# stand-ins: a letter version with no store of its own takes the game's store of the same buoy family
STAND_IN = {"SSQ-41A": "usn_ssq-41", "SSQ-47B": "usn_ssq-47", "SSQ-53A": "usn_ssq-53", "SSQ-77A": "usn_ssq-77"}
for k, st in STAND_IN.items():
    if k in cat and not cat[k].get("game_store"):
        cat[k]["game_store"] = st; cat[k]["game_store_basis"] = "stand-in: the game's store of the same buoy family (first production version)"
air = {}
for src in (C["airframes"], D["airframes"], E["airframes"]):
    for sid, a in src.items():
        a = dict(a); a["buoys"] = [dict(l, key=key(l.get("designation"))) for l in (a.get("buoys") or [])]
        air[sid] = a
doc = ("ALM 2.0.4 researched sonobuoy list (research agents, 2026-12-11; merged by Claude). Buoys are tied to the AIRFRAME with no "
       "end of life (Brikan): an airframe may use buoys certified, tested, designed or proposed for it (modernization programs "
       "included) from the year it could first use them, never before the buoy's own year. Links with status sourced/user_ai apply "
       "(alm2/buoyres.py); ai_lead links are recorded only. catalog.<key>.game_store maps a buoy to a game store (stand-ins marked "
       "game_store_basis). Raw agent outputs: research/buoys/agents/.")
json.dump({"_doc": doc, "catalog": cat, "airframes": air}, open("buoy_research.json", "w"), indent=1, ensure_ascii=False)
print(len(cat), len(air))
