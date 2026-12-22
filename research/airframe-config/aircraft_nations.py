"""Which nations fly each aircraft in game: Nation= and ServiceDate= lines of every <aircraft>_squadrons.ini
(base game + every Workshop mod).  -> aircraft_nations.json  {aircraft: {"nations": {name: sections}, "service": {name: [from, to]}, "files": n}}
Resumable: keeps a cache of folders already read (run again if it stops on the time budget)."""
import glob, json, os, re, sys, time
M = os.path.expanduser("~/mnt")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aircraft_nations.json")
CACHE = OUT.replace(".json", ".cache.json")
budget = float(sys.argv[1]) if len(sys.argv) > 1 else 140.0
t0 = time.time()
cache = json.load(open(CACHE)) if os.path.isfile(CACHE) else {"dirs": {}}
dirs = [os.path.join(M, "common--Sea Power", "Sea Power_Data", "StreamingAssets", "original", "aircraft")]
for pat in ("*/aircraft", "*/*/aircraft"):
    dirs += sorted(glob.glob(os.path.join(M, "1286220", pat)))
done = True
for d in dirs:
    key = os.path.relpath(d, M)
    if key in cache["dirs"]:
        continue
    if time.time() - t0 > budget:
        done = False
        break
    res = {}
    try:
        names = [n for n in os.listdir(d) if n.lower().endswith("_squadrons.ini")]
    except OSError:
        names = []
    for n in names:
        ac = n[:-len("_squadrons.ini")].lower()
        try:
            txt = open(os.path.join(d, n), encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        nat, svc, cur = {}, {}, None
        for line in txt.splitlines():
            line = line.split("#")[0].strip()
            m = re.match(r"Nation\s*=\s*(\S+)", line)
            if m:
                cur = m.group(1)
                nat[cur] = nat.get(cur, 0) + 1
            m = re.match(r"ServiceDate\s*=\s*(\d+)\s*\|?\s*(\d*)", line)
            if m and cur:
                a, b = int(m.group(1)), int(m.group(2) or 0)
                o = svc.get(cur)
                svc[cur] = [a, b] if not o else [min(o[0], a) if a else o[0], max(o[1], b)]
        res[ac] = {"nations": nat, "service": svc}
    cache["dirs"][key] = res
    json.dump(cache, open(CACHE, "w"))
out = {}
for key, res in cache["dirs"].items():
    for ac, r in res.items():
        o = out.setdefault(ac, {"nations": {}, "service": {}, "files": 0})
        o["files"] += 1
        for k, v in r["nations"].items():
            o["nations"][k] = max(o["nations"].get(k, 0), v)
        for k, v in r["service"].items():
            p = o["service"].get(k)
            o["service"][k] = v if not p else [min(p[0], v[0]) if v[0] else p[0], max(p[1], v[1])]
json.dump(out, open(OUT, "w"), indent=0, sort_keys=True)
print("dirs read %d of %d; aircraft with squadrons %d; %s" % (len(cache["dirs"]), len(dirs), len(out), "DONE" if done else "PARTIAL, run again"))
