import json, sys
R = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "buoy_research.json")); stock = json.load(open("stock_types.json")); stores = json.load(open("buoy_stores.json"))
SHARED = ("base", "workshop:3629144864", "local:ALM additions")
def usable(l): return str(l.get("status") or "").lower() in ("sourced", "user_ai") and str(l.get("source") or "").strip()
def yr(v): return (v[0] if isinstance(v, list) else v) or 0
sh = lambda k: k.replace("usn_ssq-", "").replace("rn_ssq-", "rn").replace("wp_rgb-", "rgb").replace("_sonobuoy", "").replace("ran_ssq-", "ran")
for sid in sorted(stock):
    a = R["airframes"].get(sid)
    if not a: print("%-22s NOT RESEARCHED" % sid); continue
    applied = [l for l in a["buoys"] if usable(l)]
    if not applied: print("%-22s keep stock (%d leads)" % (sid, len(a["buoys"]))); continue
    allowed = set(SHARED) | {stock[sid]["layer"]}
    res, nostore = {}, []
    for l in applied:
        st = ((R["catalog"].get(l["key"]) or {}).get("game_store") or "").lower()
        s = stores.get(st)
        if not s or s["layer"] not in allowed: nostore.append(l["designation"].replace("AN/", "")); continue
        y = max(int(l.get("from") or 0), int(yr(s["year"]))); res[st] = min(res.get(st, y), y)
    wd = [t[0] for t in stock[sid]["types"] if t[0] not in res]
    print("%-22s USE %s | WITHDRAW %s | NO STORE %s" % (sid, ", ".join("%s@%d" % (sh(k), v) for k, v in sorted(res.items())) or "-",
          ",".join(sh(w) for w in wd) or "-", ",".join(sorted(set(nostore)))[:110] or "-"))
