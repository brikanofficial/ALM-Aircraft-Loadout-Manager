"""Variant review: one proposal cell per aircraft from the agents' out_V*.json (Brikan 2026-12-11: go aircraft by aircraft,
specific sonobuoy variants take over the generic buoys)."""
import json, glob, re
def nm(s): return re.sub(r"^AN/", "", (s or "").strip())
G = json.load(open("../game_buoys.json"))
canon = lambda s: re.sub(r"[^A-Z0-9]", "", s.upper().replace("AN/", ""))
STORE = {canon(re.sub(r"_sonobuoy$", "", k.split("_", 1)[1])): k for k in G}
def store_of(v):
    return STORE.get(canon(nm(v["variant"]).split(" ")[0]))
def line(p):
    orig, k = nm(p["replaces"]), p.get("keep_original_until")
    vs = []
    for v in p.get("variants", []):
        t = "%s %s" % (nm(v["variant"]), v["from"] if v.get("from") else "(year not found)")
        extra = [v.get("status") or "?"] + ([] if store_of(v) else ["no store"])
        vs.append("%s (%s)" % (t, ", ".join(extra)))
    if not any(v.get("status") == "sourced" for v in p.get("variants", [])):
        return "%s: keep as is%s" % (orig, ("; leads only: " + ", ".join(vs)) if vs else " (nothing found)")
    if k is None:
        return "%s stays; add: %s" % (orig, ", ".join(vs))
    return "%s until %s, then: %s" % (orig, k, ", ".join(vs))
rows = {}
for f in sorted(glob.glob("out_V*.json")):
    d = json.load(open(f))
    for ac, e in d["aircraft"].items():
        ps = e.get("proposals", [])
        n_s = sum(1 for p in ps for v in p.get("variants", []) if v.get("status") == "sourced")
        n_l = sum(1 for p in ps for v in p.get("variants", []) if v.get("status") != "sourced")
        rows[ac] = {"proposal": "\n".join(line(p) for p in ps) or "no generic buoy to replace",
                    "evidence": "%d sourced, %d leads" % (n_s, n_l), "notes": (e.get("notes") or "").strip(), "file": f}
json.dump(rows, open("compiled_proposals.json", "w"), ensure_ascii=False, indent=1)
print(len(rows), "aircraft compiled")
for a in ("usn_p-3c", "jmsdf_sh-60k", "spa_p-3a", "sov_be12", "rok_p-3c"):
    if a in rows: print("--", a, rows[a]["evidence"]); print(rows[a]["proposal"][:700])
