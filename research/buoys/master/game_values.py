"""Game values for the master Sonobuoys list (Brikan 2026-12-11): the game's buoy stores (research/buoys/_work/
game_buoys.json) plus ALM's own stores as they are now built (build/scan/stores.json, ALM's sensor file and the
comments on each store file's dates), so the master list shows what ALM ships.

Run from the ALM2 folder: python3 research/buoys/master/game_values.py
Writes research/buoys/_work/game_buoys_alm.json (game_buoys.json itself is left alone: gen_stores reads it)."""
import glob
import json
import os
import re

G = json.load(open("research/buoys/_work/game_buoys.json", encoding="utf-8"))
ST = json.load(open("build/scan/stores.json", encoding="utf-8"))


def ini_sections(paths):
    out, cur = {}, None
    for p in paths:
        for line in open(p, encoding="utf-8", errors="replace"):
            line = line.split("//")[0].strip()
            m = re.match(r"^\[(.+)\]$", line)
            if m:
                cur = out.setdefault(m.group(1).strip(), {})
            elif cur is not None and "=" in line:
                k, v = line.split("=", 1)
                cur[k.strip()] = v.strip()
    return out


SENS = ini_sections(sorted(glob.glob("additions/systems/*.ini")))
BY_SONAR = {g.get("sonar"): g.get("sonar_params") for g in G.values() if g.get("sonar") and g.get("sonar_params")}


def comment(text, key):
    m = re.search(r"^\s*%s\s*=[^\r\n]*?//\s*([^\r\n]*)" % key, text, re.M | re.I)
    return m.group(1).strip() if m else ""


def feet_to_m(ft):
    try:
        return round(float(str(ft).split(",")[0]) * 0.3048, 1)
    except (TypeError, ValueError):
        return None


out = dict(G)
n = 0
for sid, s in sorted(ST.items()):
    if not sid.startswith("alm_"):
        continue
    b = s.get("buoy") or {}
    path = "additions/ammunition/%s.ini" % sid
    text = open(path, encoding="utf-8", errors="replace").read() if os.path.exists(path) else ""
    son = b.get("sonar")
    out[sid] = {"layer": s.get("layer"), "mass_kg": s.get("mass"), "ioc": s.get("ioc"), "foc": s.get("foc"),
                "life_s": b.get("lifetime"), "sonar": son, "sonar_depth_ft": b.get("sonar_depth"),
                "sonar_depth_m": feet_to_m(b.get("sonar_depth")), "transmitter_range_nmi": b.get("transmitter_range"),
                "sonar_params": SENS.get(son) or BY_SONAR.get(son),
                "ioc_note": comment(text, "IOCDate"), "foc_note": comment(text, "FOCDate")}
    n += 1
json.dump(out, open("research/buoys/_work/game_buoys_alm.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("game values:", len(out), "stores;", n, "ALM stores;",
      sum(1 for k, v in out.items() if k.startswith("alm_") and not v.get("sonar_params")), "ALM stores without sonar data")
