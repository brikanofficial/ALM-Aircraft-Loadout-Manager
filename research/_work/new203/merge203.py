"""2.0.3 research merge: an agent's results JSON (charts / clearance / racks / limits / bay_loads / progress) -> the research files.
    python3 research/_work/new203/merge203.py RESULTS.json [--dry]
Rows: family -> the station's family id (charts.matches), else a game family id (CHART_NEW_FAMILY game), else left as text
(flag family_not_on_any_sheet). Only new keys are added (an existing sheet / clearance key / rack entry / limits row is never
replaced). Every file written is backed up first to research/_work/new203/bk/<name>.<stamp>."""
import copy, csv, io, json, os, shutil, sys, time
sys.path.insert(0, os.getcwd())
from alm2 import charts, scan, build, families as families_mod
RES, DRY = sys.argv[1], "--dry" in sys.argv
STAMP = time.strftime("%Y%m%d_%H%M%S")
W = "research/_work/new203"; os.makedirs(W + "/bk", exist_ok=True)
data = json.load(open(RES, encoding="utf-8"))
aircraft, stores = scan.load()
fam = families_mod.build_families(aircraft, stores, build.Dates(stores=stores))
GLOBAL = sorted(fam["families"])
def sheet(n):
    return json.load(open("build/stations/%s.json" % n, encoding="utf-8"))
report = []
ALIAS = {"paveway ii (1,000 lb lgb)": "GBU-16", "gbu-10/12 / paveway ii": "GBU-10"}   # 1,000 lb Paveway II = GBU-16 class
def fid_for(sh, st_id, text, fam_given=""):
    import re as _re
    base = _re.sub(r"\s*\(.*?\)", "", text or "").strip()        # "Mk 82 (500 lb)" -> "Mk 82"
    alias = ALIAS.get((text or "").strip().lower())
    for t in ([alias] if alias else []) + ([base] if base and base != text else []):
        f, w = fid_for(sh, st_id, t, fam_given) if t != text else (None, None)
        if f: return f, w
    row = {"family": fam_given or "", "store": text or ""}
    st = next((s for s in sh["stations"] if s["id"] == st_id), None) if st_id else None
    pools = ([f["family"] for f in st.get("families", [])] if st else []) + ([f["family"] for s in sh["stations"] for f in s.get("families", [])] if not st else [])
    for pool, why in ((pools, "station"), (GLOBAL, "game")):
        for fid in pool:
            if charts.matches(row, fid):
                return fid, why
        if fam_given:
            for fid in pool:
                if charts.matches({"family": "", "store": text or ""}, fid):
                    return fid, why
    return None, None
def save(path, obj, kind="json"):
    if DRY: return
    if os.path.exists(path): shutil.copy2(path, "%s/bk/%s.%s" % (W, os.path.basename(path), STAMP))
    if kind == "json":
        with open(path, "w", encoding="utf-8") as fh: json.dump(obj, fh, indent=1, ensure_ascii=False); fh.write("\n")
    else:
        with open(path, "w", encoding="utf-8", newline="") as fh: fh.write(obj)
# ---- charts
US = ("usn_", "usaf_", "usmc_")
targets = {}
for n, e in (data.get("charts") or {}).items():
    if not os.path.isfile("build/stations/%s.json" % n): report.append("chart %s: no such sheet - skipped" % n); continue
    sh = sheet(n); ids = {s["id"] for s in sh["stations"]}
    e = copy.deepcopy(e); e.setdefault("station_map", {}); e.setdefault("searched", []); e.setdefault("summary", "")
    for sid in list((e.get("stations") or {})):
        if sid not in ids: report.append("chart %s: station %s not on the sheet - dropped" % (n, sid)); e["stations"].pop(sid); continue
        for r in e["stations"][sid].get("cleared") or []:
            fid, why = fid_for(sh, sid, r.get("store"), r.get("family"))
            if fid and fid != r.get("family"):
                r["family_orig"] = r.get("family") or ""; r["family"] = fid
            if not fid:
                r.setdefault("flags", []).append("family_not_on_any_sheet"); report.append("chart %s %s: %r matches no family" % (n, sid, r.get("store")))
            elif why == "game":
                report.append("chart %s %s: %r -> %s (not on the station: CHART_NEW_FAMILY)" % (n, sid, r.get("store"), fid))
            if isinstance(r.get("count"), str) and r["count"].strip().isdigit(): r["count"] = int(r["count"])
    g = "G1_us_built" if n.startswith(US) else "G2_european_other"
    targets.setdefault(g, {})[n] = e
for g, entries in targets.items():
    p = "research/charts/%s.json" % g; cur = json.load(open(p, encoding="utf-8"))
    dup = sorted(set(entries) & set(cur))
    if dup: report.append("%s: already has %s - those are kept as they are" % (g, ", ".join(dup)))
    for n, e in entries.items():
        if n not in cur: cur[n] = e
    save(p, cur); report.append("%s: +%d sheet entries" % (g, len([n for n in entries if n not in dup])))
# ---- clearance
cl = {}
for k, v in (data.get("clearance") or {}).items():
    n, _, store = k.partition("|")
    if not os.path.isfile("build/stations/%s.json" % n): report.append("clearance %s: no such sheet" % k); continue
    fid, why = fid_for(sheet(n), None, store)
    if not fid: report.append("clearance %s: store matches no family - kept under its text" % k); fid = store
    g = "clearance_G1_us_built" if n.startswith(US) else "clearance_G2_european_other"
    cl.setdefault(g, {})["%s|%s" % (n, fid)] = dict(v, store=store)
for g, entries in cl.items():
    p = "research/charts/%s.json" % g; cur = json.load(open(p, encoding="utf-8"))
    add = {k: v for k, v in entries.items() if k not in cur}; cur.update(add); save(p, cur); report.append("%s: +%d keys" % (g, len(add)))
# ---- racks
if data.get("racks"):
    p = "research/rack_research.json"; R = json.load(open(p, encoding="utf-8")); known = set(R["racks"])
    added = 0
    for n, e in data["racks"].items():
        if n in R["aircraft"]: report.append("racks %s: already researched - kept" % n); continue
        e = copy.deepcopy(e)
        for sid, py in (e.get("pylons") or {}).items():
            unk = [x for x in py.get("racks") or [] if x not in known]
            if unk:
                py["racks"] = [x for x in py["racks"] if x in known]
                py["notes"] = (py.get("notes") or "") + " [2.0.3 merge: racks named in plain words, not in the rack table: %s]" % "; ".join(unk)
                report.append("racks %s %s: not in the rack table: %s" % (n, sid, unk))
        R["aircraft"][n] = e; added += 1
    save(p, R); report.append("rack_research.json: +%d aircraft" % added)
# ---- limits
if data.get("limits"):
    p = "research/limits.csv"; text = open(p, encoding="utf-8-sig").read()
    have = {r["aircraft_file"].strip().lower() for r in csv.DictReader(io.StringIO(text))}
    hdr = next(csv.reader(io.StringIO(text)))
    buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=hdr, lineterminator="\n", extrasaction="ignore")
    rows = [r for r in data["limits"] if str(r.get("aircraft_file", "")).lower() not in have]
    for r in rows: w.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in hdr})
    save(p, text.rstrip("\n") + "\n" + buf.getvalue(), kind="text"); report.append("limits.csv: +%d rows" % len(rows))
# ---- progress
prog = "research/charts/NEW203_PROGRESS.md"
block = "\n## %s (%s)\n\n%s\n" % (os.path.basename(RES), STAMP, data.get("progress") or "")
if data.get("bay_loads"):
    block += "\nBay loads (recorded only):\n" + "".join("- %s: %s\n" % (k, v) for k, v in data["bay_loads"].items())
block += "\nMerge report:\n" + "".join("- %s\n" % x for x in report)
if not DRY:
    with open(prog, "a", encoding="utf-8") as fh: fh.write(block)
print("\n".join(report))
