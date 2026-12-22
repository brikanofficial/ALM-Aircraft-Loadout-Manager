"""Weapon-list rows for ALM's own sonobuoy stores as now built (Brikan 2026-12-11): the scan (build/scan/stores.json),
the in-game names and each store file's alias base. Other rows of master_weapons.json are kept as they are.
Run from the ALM2 folder: python3 research/weapons/alm_rows.py -> research/weapons/master_weapons_1212.json"""
import json
import re

rows = json.load(open("research/weapons/master_weapons.json", encoding="utf-8"))
st = json.load(open("build/scan/stores.json", encoding="utf-8"))
names = {}
for line in open("additions/language_en/ammunition_names.ini", encoding="utf-8", errors="replace"):
    line = line.strip()
    if "=" in line and not line.startswith(("//", ";", "[")):
        k, v = line.split("=", 1)
        p = v.split(",")
        names[k.strip().lower()] = (p[0].strip(), p[1].strip() if len(p) > 1 else "")
buoys = sorted(k for k, s in st.items() if k.startswith("alm_") and s.get("buoy"))
old = {r["store"]: r for r in rows}
out = [r for r in rows if r["store"] not in buoys]
for sid in buoys:
    s, o = st[sid], old.get(sid, {})
    t = open("additions/ammunition/%s.ini" % sid, encoding="utf-8", errors="replace").read()
    m = re.search(r"#!alias\s+ammunition/([^\s]+?)\.ini", t, re.I)
    nm, nick = names.get(sid, ("", ""))
    ioc, foc = int(s.get("ioc") or 0), int(s.get("foc") or 0)
    out.append({"store": sid, "name": nm, "nick": nick, "type": "sonobuoy", "target": o.get("target", "asw"), "guidance": 0,
                "year": ioc if ioc > 0 else foc, "year_src": "file", "layer": "local:ALM additions",
                "aircraft": o.get("aircraft", False), "derived": ["alias", m.group(1).lower()] if m else o.get("derived"),
                "equiv": o.get("equiv"), "native": o.get("native", ""), "nato": o.get("nato", "")})
json.dump(out, open("research/weapons/master_weapons_1212.json", "w", encoding="utf-8"), ensure_ascii=False)
print(len(out), "rows;", len(buoys), "ALM buoy stores;", sum(1 for b in buoys if b not in old), "new")
