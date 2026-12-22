import json, collections, sys, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
rows = json.load(open(os.environ.get("WEAPONS", "weapons/master_weapons.json"))); T = json.load(open("weapons/layer_titles.json"))
R = json.load(open(os.environ.get("RESEARCH", "live_research.json")))["catalog"]
C = {}
for p, c in {("usn", "usa", "usaf", "usmc", "f4d", "uav"): "United States", ("wp", "sov", "su", "mbd"): "Soviet Union / Russia", ("rfn",): "Russia",
             ("fr",): "France", ("plaaf", "plan", "pla"): "China", ("swe", "bofors", "mr"): "Sweden", ("rn", "raf", "tsr", "lgt"): "United Kingdom",
             ("mm", "am", "it", "ita", "leo"): "Italy", ("spa",): "Spain", ("ger",): "Germany", ("gre",): "Greece", ("is", "isaf"): "Israel",
             ("knm",): "Norway", ("rcn", "rcaf"): "Canada", ("raaf", "ran", "adf"): "Australia", ("rnzaf",): "New Zealand", ("rnn", "nl"): "Netherlands",
             ("bel",): "Belgium", ("hun",): "Hungary", ("pol",): "Poland", ("fi", "fin"): "Finland", ("jasdf", "jmsdf", "jsdf", "js"): "Japan",
             ("ins",): "India", ("uae",): "United Arab Emirates", ("ir", "iriaf"): "Iran", ("nv",): "North Vietnam", ("eu",): "Europe (Euromod generic)",
             ("mbda",): "Europe (MBDA)", ("nato",): "NATO (generic)",
             ("all", "30mm", "damage", "dummy", "firedecal", "fs", "fs2", "para", "supply", "vehicle", "suicide"): "Generic"}.items():
    for x in p: C[x] = c
NAT = {"US": "United States", "USSR": "Soviet Union / Russia", "UK": "United Kingdom"}
alm = {}  # Brikan 2026-12-11: an ALM store's country is its own buoy's (alm_copy) first, else the row it stands in for
for f in ("alm_copy", "game_store", "alm_store"):
    for c in R.values():
        if c.get(f):
            alm.setdefault(c[f].lower(), NAT.get(c.get("nation"), c.get("nation")))
G = {0: "Unguided / none", 1: "IR homing", 2: "Semi-active radar", 3: "Active radar", 4: "Anti-radiation", 5: "Laser", 6: "TV",
     7: "Active sonar homing", 8: "Passive sonar homing", 9: "Wake homing", 10: "Active/passive sonar homing"}
def tab(r):
    t, tg, ac = r["type"], r["target"], r["aircraft"]
    if t == "missile" and tg == "aaw": return "Air-to-air missiles" if ac else "Surface-to-air missiles"
    if t == "missile" and tg == "asuw": return "Air-to-surface missiles" if ac else "Surface-to-surface missiles"
    if t == "missile" or t in ("asroc", "rbu", "airdepthcharge"): return "ASW missiles, rockets, charges"
    return {"torpedo": "Torpedoes", "bomb": "Bombs", "aerialrocket": "Rockets", "mlrs": "Rockets", "projectile": "Guns and shells",
            "sonobuoy": "Sonobuoys", "noisemaker": "Countermeasures", "chaff": "Countermeasures", "moss": "Countermeasures",
            "container": "Pods and racks", "fueltank": "Fuel tanks"}.get(t, "Other")
by = {r["store"]: r for r in rows}
KIND = {"passive_directional_difar": "Passive directional (DIFAR)", "passive_lofar": "Passive omni (LOFAR)", "passive_omni": "Passive omni",
        "passive_omni_broadband": "Passive omni (broadband)", "passive_directional": "Passive directional", "passive_vla": "Passive vertical line array",
        "active_directional": "Active directional", "active_range_only": "Active range-only", "active": "Active", "active_command": "Active (command-activated)",
        "active_passive": "Active/passive", "multistatic": "Multistatic", "explosive_source": "Explosive source", "bt": "Bathythermograph", "other": "Other"}
GB = json.load(open(os.environ.get("GAME_BUOYS", "game_buoys.json"))); cat = {}
for key, c in sorted(R.items()):  # an ALM copy belongs to its own buoy (Brikan 2026-12-11)
    if c.get("alm_copy"): cat[c["alm_copy"].lower()] = c
for key, c in sorted(R.items()):
    st = (c.get("game_store") or "").lower()
    if st and st != (c.get("alm_copy") or "").lower() and st in cat and (cat[st].get("alm_copy") or "").lower() == st:
        continue  # another buoy's own ALM copy stands in here: the copy keeps its own row
    if st and (st not in cat or (key.upper() == (by.get(st) or {}).get("name", "").upper().replace("AN/", ""))): cat[st] = c
for key, c in sorted(R.items()):  # the stock store an ALM copy took over keeps its research row
    for st in [(c.get("stock_store") or "").lower()] + [x.lower() for x in c.get("replaces") or []]:
        if st and (st not in cat or (key.upper() == (by.get(st) or {}).get("name", "").upper().replace("AN/", ""))): cat[st] = c
def buoy_kind(st):
    c = cat.get(st)
    if c and c.get("kind") in KIND and c.get("kind") != "other": return KIND[c["kind"]]
    sp = (GB.get(st) or {}).get("sonar_params") or {}
    a = float(sp.get("ActiveRange") or 0); pz = float(sp.get("PassiveRange") or 0)
    return "Active/passive" if a and pz else "Active" if a else "Passive" if pz else "Other"
for r in rows:
    if r["type"] == "sonobuoy":
        c = cat.get(r["store"]); r["kind"] = buoy_kind(r["store"])
        if r["layer"] == "local:ALM additions":  # Brikan 2026-12-11: ALM's own store dates follow his date rule (IOC, else FOC)
            if r["year"]: r["year_src"] = "research"
        elif c and c.get("service_year"): r["year"], r["year_src"] = c["service_year"], "research"
label = lambda s: "%s (%s)" % (s, by[s]["name"]) if s in by and by[s]["name"] else s
# licenses: one row per weapon and licensee nation (Brikan 11 Dec 2026: the license date, and license production from it where possible)
jp = [("usn_ssq-53b", "alm_hqs-13b", "HQS-13B", "1986 (HQS-13 bought from FY1986)", "sourced"),
      ("usn_ssq-53d", "alm_hqs-13d", "HQS-13D", "1999 (earliest record)", "sourced"), ("usn_ssq-53f", "alm_hqs-13f", "HQS-13F", "2006 (earliest record)", "sourced"),
      ("usn_ssq-53g", "alm_hqs-13g-1", "HQS-13G-1", "2010 (earliest record)", "sourced"), ("usn_ssq-53h", "alm_hqs-13h", "HQS-13H", "2022 (earliest record)", "sourced")]
LIC = [["Sonobuoys", label(o), "Japan", d, "Not found", y, "Oki Electric", label(s), st,
        "ATLA procurement records and contracts (NJSS 15077904, ATLA FY2024-25 results); Japanese Wikipedia (Sonobuoy); kc45-jp blog (procurement from FY1986)"] for o, s, d, y, st in jp]
LIC[-1][-1] += ". Note: the US SSQ-53H is dated 2024 (production, Ultra Maritime) while this Japanese record is from 2022: to check"
LIC.append(["Sonobuoys", label("usn_ssq-53d"), "South Korea", "KAN/SSQ-53D (mod IIIA1)", "Not found", "Dec 2015 (first article accepted)",
            "Meta Networks (ex-Vegatech); later Hanwha Systems", label("alm_kan-ssq-53d"), "sourced",
            "Meta Networks company history (MND development approval Jul 2007, Navy production approval May 2012, DAPA contract Sep 2014, first article accepted Dec 2015); Naver weaponinfor (license-built KAN/SSQ-53D mod IIIA1, production moved to Hanwha Systems)"])
LIC.append(["Sonobuoys", "ran_ssq-801 (SSQ-801A Barra)", "United Kingdom", "SSQ-981A (Barra)", "1987 (Plessey: USD 38 million contract for 7,000 buoys)", "late 1987", "Plessey Naval Systems",
            "alm_ssq-801 (SSQ-801A Barra, ALM stand-in)", "sourced", "Forecast International SSQ-801 report, via the master Sonobuoys tab (SSQ-801 row). The UK first bought SSQ-801s from AWA (RAF service mid-1980). Names per Brikan's family rule (Dec 11, 2026): SSQ-801A is the original, SSQ-981A the UK version. Note: the UK aircraft links date the 981A from 1990, while license production began in late 1987."])  # Brikan 2026-12-11 (question 18)
lic_of = collections.defaultdict(list)
for l in LIC: lic_of[l[1].split(" ")[0]].append("%s: %s (%s)" % (l[2], l[3], "license production from " + l[5].split(" (")[0] if l[5] != "Not found" else l[8] + ", dates not found"))
own = {s: o for o, s, *_ in jp}
own["alm_kan-ssq-53d"] = "usn_ssq-53d"  # Brikan 2026-12-11 (question 2): Korea's license-built copy
OWN_NAT = {"alm_kan-ssq-53d": "Korean"}
EQUIV = {"alm_hqs-6": "usn_ssq-41b", "alm_hqs-7": "usn_ssq-41", "alm_hqs-8": "usn_ssq-41", "alm_hqs-9": "usn_ssq-41", "alm_hqs-32": "alm_ssq-50",
         "alm_hqs-33": "usn_ssq-62"}  # question 1; HQS-33 = the DICASS line (Brikan 2026-12-11, question 13)
by_name = collections.defaultdict(list)
for r in rows:
    if r["name"] and r["type"] != "projectile": by_name[(r["type"], r["name"].lower())].append(r["store"])
out = collections.defaultdict(list); unm = collections.Counter()
for r in rows:
    pre = r["store"].split("_")[0]
    country = C.get(pre) or (alm.get(r["store"]) if pre == "alm" else None)
    if not country: country = "Unmapped (prefix %s)" % pre; unm[pre] += 1
    der = []
    if r["store"] in own: der.append("%s: %s license copy" % (label(own[r["store"]]), OWN_NAT.get(r["store"], "Japanese")))
    if r["store"] in EQUIV: der.append("%s: Japanese equivalent (license unconfirmed)" % label(EQUIV[r["store"]]))
    same = r.get("derived") and (by.get(r["derived"][1]) or {}).get("name", "").lower() == (r["name"] or "").lower() and r["name"]
    if r.get("derived") and not same and not (r["store"] in own and r["derived"][1] == own[r["store"]]) and not (r["store"] in EQUIV and r["derived"][1] == EQUIV[r["store"]]): der.append("%s (file %s)" % (label(r["derived"][1]), r["derived"][0]))
    also = [s for s in by_name.get((r["type"], (r["name"] or "").lower()), []) if s != r["store"]] if r["name"] else []
    out[tab(r)].append([country, r.get("kind") or G.get(r["guidance"], str(r["guidance"])), r["year"] or None, r["name"] or None, r.get("native") or None,
                        r.get("nato") or None, r["nick"] or None, r["store"], {"base": "Sea Power", "local:ALM additions": "Aircraft Loadout Manager"}.get(r["layer"], T.get(r["layer"]) or r["layer"]),
                        "Yes" if r["aircraft"] else "No", "; ".join(der) or None, ", ".join(also[:6]) + (" (+%d more)" % (len(also) - 6) if len(also) > 6 else "") or None,
                        {"base": "game", "file": "mod file", "research": "ALM research"}.get(r["year_src"], r["year_src"]) if r["year"] else None,
                        "; ".join(lic_of.get(r["store"], [])) or None, None])
H = ["Country", "Guidance", "Introduced", "Name", "Native name", "NATO name", "Nickname", "Store", "Source (game or mod)", "Aircraft store",
     "Derived from", "Also in game as", "Year from", "Licenses (see Licenses tab)", "Sources / notes"]
order = ["Air-to-air missiles", "Air-to-surface missiles", "Bombs", "Rockets", "Torpedoes", "ASW missiles, rockets, charges", "Sonobuoys",
         "Pods and racks", "Fuel tanks", "Countermeasures", "Surface-to-air missiles", "Surface-to-surface missiles", "Guns and shells", "Other"]
wb = Workbook(); ws = wb.active; ws.title = "README"
for line in ["Master weapon and equipment list for Aircraft Loadout Manager research, started 11 Dec 2026 from the game data ALM reads: Sea Power, Euromod and the installed mods.",
             "One tab per weapon type. Rows are sorted by country, then guidance, then year introduced, then name.",
             "Country comes from the store's prefix (usn_, wp_, fr_ ...). 'Unmapped (prefix x)' marks a mod's own prefix that names no country.",
             "Guidance: the weapon's guidance type; for sonobuoys, the buoy's sensor kind (passive DIFAR, active and so on). Introduced is the year ALM uses for the store. Year from says where it came from: game = Sea Power's date, mod file = the mod's date, ALM research = a sourced date.",
             "Derived from: a license or other copy of another weapon (e.g. Japan's HQS-13 sonobuoys of the US SSQ-53), or 'file alias/copy' where the store's file is built on another store's file.",
             "Also in game as: other stores of the same type with the same name, usually the same weapon under another nation or service.",
             "Licenses tab: one row per weapon and licensee nation, with the license date and the start of license production from it where known.",
             "Procurement rule (Brikan, 11 Dec 2026): a nation's aircraft gets a weapon only if that nation bought, tested or planned it, or holds a license agreement or license purchase for it or for the equipment that uses it. It is checked for the nation as a whole as well as per airframe, because forces buy weapons for the whole force.",
             "Real-world derivations and licenses beyond those listed are filled in as research covers them."]:
    ws.append([line])
ws.column_dimensions["A"].width = 110
for row in ws.iter_rows():
    for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
def sheet(name, head, data, widths):
    s = wb.create_sheet(name[:31]); s.append(head)
    for d in data: s.append(d)
    s.freeze_panes = "B2"
    for c in s[1]: c.fill = PatternFill("solid", fgColor="F3F3F3")
    s.auto_filter.ref = s.dimensions
    for i, w in enumerate(widths): s.column_dimensions[chr(65 + i)].width = w
counts = {}
for name in order:
    data = sorted(out.get(name, []), key=lambda x: (x[0], x[1], x[2] or 9999, (x[3] or x[7]).lower()))
    if data: sheet(name, H, data, [22, 22, 11, 26, 18, 16, 16, 26, 24, 9, 40, 34, 12, 36, 30]); counts[name] = len(data)
sheet("Licenses", ["Weapon type", "Original (store)", "Licensee nation", "Licensed version", "License date", "License production from", "Maker",
                   "Licensee's store", "Status", "Sources"], LIC, [14, 30, 16, 18, 12, 26, 14, 30, 10, 70])
TABS = {n: sorted(out.get(n, []), key=lambda x: (x[0], x[1], x[2] or 9999, (x[3] or x[7]).lower())) for n in order}
json.dump({"tabs": TABS, "lic": LIC}, open(os.environ.get("WEAPONS_JSON", "/tmp/weapons_tabs.json"), "w"), ensure_ascii=False)
wb.save(os.environ.get("WEAPONS_XLSX", "/mnt/user-data/outputs/ALM_master_weapons.xlsx"))
print(counts, "| total", sum(counts.values()), "| licenses", len(LIC), "| unmapped", dict(unm))
