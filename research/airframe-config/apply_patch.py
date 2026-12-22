"""Add operator rows from reference_patch_*.json to reference.json (rows the sheet threads wrote to the Google main sheets
after the last .xlsx read).  Idempotent: a nation already on the block is left alone.  usage: apply_patch.py <patch.json>"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ref = json.load(open(os.path.join(HERE, "reference.json"), encoding="utf-8"))
patch = json.load(open(sys.argv[1], encoding="utf-8"))["rows"]
norm = lambda s: re.sub(r"[^a-z0-9]", "", (s or "").lower())
added = skipped = 0
missing = []
for r in patch:
    hits = [b for b in ref["blocks"] if b["workbook"].startswith(r["workbook"]) and b["page"] == r["page"] and norm(b["block"]) == norm(r["block"])]
    if not hits:
        names = sorted({b["block"] for b in ref["blocks"] if b["workbook"].startswith(r["workbook"]) and b["page"] == r["page"]})
        missing.append("%s / %s / %s (%s): page has %s" % (r["workbook"], r["page"], r["block"], r["code"], "; ".join(names)[:300]))
        continue
    b = max(hits, key=lambda x: len(x["stores"]))
    if any(o["code"] == r["code"] for o in b["ops"]):
        skipped += 1
        continue
    b["ops"].append({"code": r["code"], "country": "", "local": "", "ioc": r["ioc"], "foc": r["foc"], "first_test": 0, "confidence": r["confidence"],
                     "stores": r["stores"], "stores_raw": ", ".join(r["stores"]), "basis": r["basis"], "patched": True})
    added += 1
ref.setdefault("patches", []).append(os.path.basename(sys.argv[1]))
json.dump(ref, open(os.path.join(HERE, "reference.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("added %d, already there %d, no block found %d" % (added, skipped, len(missing)))
print("\n".join(missing))
