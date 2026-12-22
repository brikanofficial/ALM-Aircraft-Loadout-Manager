import json, re
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Alignment, Font
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter
R = json.load(open("buoy_research.json")); stock = json.load(open("stock_types.json")); stores = json.load(open("buoy_stores.json"))
SP = json.load(open("/mnt/user-data/outputs/buoys_specs_older.json"))["buoys"]
SHARED = ("base", "workshop:3629144864", "local:ALM additions")
def usable(l): return str(l.get("status") or "").lower() in ("sourced", "user_ai") and str(l.get("source") or "").strip()
def yr(v): return (v[0] if isinstance(v, list) else v) or 0
def first_url(x):
    for s in (x.get("sources") or []):
        if s.get("url"): return s["url"]
    return x.get("source") or ""
cat = R["catalog"]; air = R["airframes"]
wb = Workbook()
def sheet(ws, name, header, rows, widths, wrap=()):
    ws.title = name
    ws.append(header)
    for r in rows: ws.append(r)
    for c in range(1, len(header) + 1):
        ws.cell(row=1, column=c).fill = PatternFill("solid", fgColor="F3F3F3")
        ws.column_dimensions[get_column_letter(c)].width = widths[c - 1]
    for col in wrap:
        for row in ws.iter_rows(min_row=2, min_col=col, max_col=col):
            for cell in row: cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    t = Table(displayName=re.sub(r"\W", "", name), ref="A1:%s%d" % (get_column_letter(len(header)), len(rows) + 1))
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=False)
    ws.add_table(t)
# 1. Airframes: one row per researched airframe-buoy link
rows = []
for sid in sorted(air):
    a = air[sid]; lay = (stock.get(sid) or {}).get("layer")
    allowed = set(SHARED) | ({lay} if lay else set())
    for l in a["buoys"]:
        c = cat.get(l["key"]) or {}
        st = (c.get("game_store") or "").lower()
        s = stores.get(st)
        if not usable(l): alm = "Recorded only (lead)"
        elif not s or s["layer"] not in allowed: alm = "No game store"
        else: alm = "Applies"
        rows.append([sid, a.get("airframe") or "", a.get("operator") or "", (l.get("designation") or "").replace("AN/", ""), l.get("basis") or "",
                     l.get("from"), l.get("status") or "", st or "none", alm, l.get("program") or "", l.get("source") or ""])
sheet(wb.active, "Airframes", ["Aircraft", "Airframe", "Operator", "Buoy", "Basis", "From", "Status", "Game store", "In ALM", "Program", "Source"],
      rows, [20, 28, 18, 12, 14, 8, 10, 20, 20, 30, 50], wrap=(2, 10))
# 2. Effect per aircraft
rows = []
sh = lambda k: k
for sid in sorted(stock):
    a = air.get(sid) or {}
    now = ", ".join("%s%s" % (sh(t[0]), ("@%d" % (t[1] or t[3])) if (t[1] or t[3]) else "") for t in stock[sid]["types"])
    applied = [l for l in a.get("buoys", []) if usable(l)]
    allowed = set(SHARED) | {stock[sid]["layer"]}
    res, nostore = {}, []
    for l in applied:
        st = ((cat.get(l["key"]) or {}).get("game_store") or "").lower(); s = stores.get(st)
        if not s or s["layer"] not in allowed: nostore.append((l.get("designation") or "").replace("AN/", "")); continue
        y = max(int(l.get("from") or 0), int(yr(s["year"]))); res[st] = min(res.get(st, y), y)
    if not a: result = "Not researched"
    elif not applied: result = "Keeps stock (leads only)"
    elif not res: result = "No researched buoy has a game store"
    else: result = "Researched list"
    wd = [sh(t[0]) for t in stock[sid]["types"] if t[0] not in res] if res or applied else []
    rows.append([sid, a.get("airframe") or "", result, now, ", ".join("%s@%d" % (sh(k), v) for k, v in sorted(res.items())),
                 ", ".join(wd) if applied else "", ", ".join(sorted(set(nostore))), a.get("service_from"), a.get("acoustic_system") or "", a.get("launcher") or ""])
sheet(wb.create_sheet(), "Effect", ["Aircraft", "Airframe", "Result", "In game now", "With research applied", "Would be withdrawn",
      "Researched, no game store", "In service from", "Acoustic system", "Launcher"], rows, [20, 28, 26, 36, 40, 26, 30, 10, 36, 30], wrap=(2, 4, 5, 6, 7, 9, 10))
# 3. Buoys catalog
flown = {}
for sid, a in air.items():
    for l in a["buoys"]:
        if usable(l): flown.setdefault(l["key"], set()).add(a.get("operator") or "?")
rows = []
for k in sorted(cat, key=lambda k: ((cat[k].get("nation") or ""), k)):
    c = cat[k]
    ops = "; ".join("%s %s%s" % (o.get("nation") or "", o.get("service") or "", (" " + str(o["from"])) if o.get("from") else "") for o in (c.get("operators") or []))
    rows.append([(c.get("designation") or k).replace("AN/", ""), c.get("nickname") or c.get("nato_name") or "", c.get("nation") or "", c.get("kind") or "",
                 c.get("service_year"), c.get("first_test_year"), c.get("game_store") or "none",
                 (yr((stores.get((c.get("game_store") or "").lower()) or {}).get("year")) or None), ops, "; ".join(sorted(flown.get(k, ()))),
                 c.get("status") or "", first_url(c)])
sheet(wb.create_sheet(), "Buoys", ["Buoy", "Name", "Nation", "Kind", "Service year", "First test", "Game store", "Store year", "Operators",
      "Flown by (aircraft research)", "Status", "Source"], rows, [18, 16, 10, 22, 10, 10, 20, 10, 50, 40, 10, 50], wrap=(9, 10))
# 4. Older buoy specs (for making the missing stores)
rows = []
for s in SP:
    j = lambda v: ", ".join(str(x) for x in v) if isinstance(v, list) else (v if v is not None else "")
    rows.append([(s.get("designation") or "").replace("AN/", ""), s.get("nickname") or "", s.get("nation") or "", s.get("kind") or "", s.get("size_class") or "",
                 s.get("length_m"), s.get("diameter_m"), s.get("mass_kg"), j(s.get("hydrophone_depths_m")), j(s.get("band_hz")), j(s.get("life_h")),
                 s.get("service_year"), s.get("used_with") or "", s.get("status") or "", first_url(s)])
sheet(wb.create_sheet(), "Older buoy specs", ["Buoy", "Name", "Nation", "Kind", "Size", "Length (m)", "Diameter (m)", "Mass (kg)", "Hydrophone depth (m)",
      "Band (Hz)", "Life (h)", "Service year", "Used with", "Status", "Source"], rows, [16, 14, 10, 20, 6, 10, 11, 9, 14, 12, 9, 10, 26, 9, 50], wrap=(13,))
wb.save("/mnt/user-data/outputs/ALM_sonobuoy_research.xlsx")
print("ok", [ws.title for ws in wb.worksheets], [ws.max_row for ws in wb.worksheets])
