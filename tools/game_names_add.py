"""Adds to plugin/tests/data/game_names.tsv (the game's merged English store names the store-name tests read) every store of the
given station sheets that the table lacks, named as the running game merges them: the first enabled layer (alm2.layers priority:
StreamingAssets/user, the enabled mods of usersettings.ini in order, the base game) whose language_en/ammunition_names.ini has the
store wins (the stack includes ALM's own additions, so ALM's stores are named too). Existing lines stay as they are; the new ones go at the end.
    python3 tools/game_names_add.py <stations folder>        (2026-12-12, 2.0.3 build: new mod aircraft brought new stores)"""
import io, json, os, sys
sys.path.insert(0, ".")
from alm2 import layers

TSV = os.path.join("plugin", "tests", "data", "game_names.tsv")

def names_file(path):
    d = {}
    if not os.path.isfile(path):
        return d
    for line in io.open(path, encoding="utf-8-sig", errors="replace"):
        s = line.strip()
        if not s or s[0] in "#;[" or "=" not in s:
            continue
        k, v = s.split("=", 1)
        d.setdefault(k.strip().lower(), v.strip())
    return d

def stores_of(sheet):
    out = set()
    for st in sheet.get("stations", []):
        for o in st.get("options", []):
            oid = o.get("id") if isinstance(o, dict) else o
            if isinstance(oid, str) and ":" in oid:
                out.add(oid.split(":", 1)[1].split("|", 1)[0].lower())
        for f in st.get("families", []):
            out.update(v.lower() for v in f.get("versions", []))
    for t in (sheet.get("buoys") or {}).get("types", []):      # the sonobuoy pool
        if t.get("store"):
            out.add(t["store"].lower())
    return out

folder = sys.argv[1]
want = set()
for f in sorted(os.listdir(folder)):
    if f.endswith(".json"):
        want |= stores_of(json.load(io.open(os.path.join(folder, f), encoding="utf-8")))
lines = io.open(TSV, encoding="utf-8").read().splitlines()
have = {l.split("\t", 1)[0].lower() for l in lines if l and not l.startswith("#")}
missing = sorted(want - have)
tables = [names_file(os.path.join(l.path, "language_en", "ammunition_names.ini")) for l in layers.enabled_layers()[0]]   # includes the 'ALM additions' layer
added, unnamed = [], []
for s in missing:
    v = next((t[s] for t in tables if s in t), None)
    if v is None:
        unnamed.append(s)
        continue
    added.append(s + "\t" + ",".join((v.split(",") + ["", ""])[:3]))
io.open(TSV, "w", encoding="utf-8", newline="\n").write("\n".join([l for l in lines if l] + added) + "\n")   # new lines at the end
print("stores on the sheets: %d; in the table: %d; added: %d; no name in any layer: %d %s" % (len(want), len(have), len(added), len(unnamed), unnamed[:20]))
for a in added[:60]: print("  +", a)
