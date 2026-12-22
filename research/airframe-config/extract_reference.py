"""Reads the 8 ALM weapon reference workbooks (.xlsx downloads of the Claude Sheets, newest file per workbook)
-> reference.json (blocks with their stores and operator rows) + three TSVs.  No edits to the workbooks."""
import glob, json, os, re, sys
import openpyxl
HERE = os.path.dirname(os.path.abspath(__file__))
REF = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "weapons", "reference")   # folder with the .xlsx copies
KEY = {"Designation", "Specifications", "Store", "Real world"}

def s(c):
    if c is None:
        return ""
    if isinstance(c, float) and c == int(c):
        c = int(c)
    return str(c).replace("\r", "").strip()

def year(v):
    m = re.search(r"(1[89]\d\d|20\d\d)", v)
    return int(m.group(1)) if m else 0

def split_stores(v):
    return [x.strip().lower() for x in re.split(r"[,;\n/]+|\s{2,}", v) if re.match(r"^[A-Za-z0-9][\w.+\-]*$", x.strip())]

def workbook_of(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    return wb

def parse(path, wbname):
    wb = workbook_of(path)
    blocks = []
    for ws in wb.worksheets:
        if ws.title == "Glossary" or ws.title.startswith("Dropdown"):
            continue
        state, cur, family, shead, ohead = "top", None, "", {}, {}
        for rn, row in enumerate(ws.iter_rows(values_only=True), 1):
            r = [s(c) for c in row[:40]]
            if not any(r):
                continue
            a = r[0]
            b = r[1] if len(r) > 1 else ""
            if a.startswith("◀") or a in ("Designation", "Specifications", "Real world"):
                continue
            if a == "Store":
                shead = {h: i for i, h in enumerate(r) if h}
                state = "stores"
                continue
            if a == "" and b == "Operator":
                ohead = {h: i for i, h in enumerate(r) if h}
                state = "ops"
                continue
            if a and state != "stores":
                # a heading: a block (variant / item); a heading that never gets a Store table is a family heading
                if cur is not None and not cur["has_table"]:
                    family = cur["block"]
                    blocks.pop()
                g = lambda i: r[i] if len(r) > i else ""
                cur = {"workbook": wbname, "page": ws.title, "family": family, "block": a, "row": rn, "designer": g(1)[:120],
                       "local": g(3), "ioc": year(g(4)), "foc": year(g(5)), "first_test": year(g(6)), "ioc_raw": g(4), "foc_raw": g(5),
                       "confidence": g(7), "basis": g(9)[:400], "stores": [], "ops": [], "has_table": False}
                blocks.append(cur)
                state = "top"
                continue
            if cur is None:
                continue
            if state == "stores" and a:
                cur["has_table"] = True
                g = lambda h: r[shead[h]] if h in shead and len(r) > shead[h] else ""
                cur["stores"].append({"store": a.lower(), "source": g("Source"), "used": g("Used by ALM"), "type": g("Type"),
                                      "game_ioc": year(g("IOCDate")), "game_foc": year(g("FOCDate")), "row": rn})
                continue
            if state == "stores" and not a:
                continue
            if state == "ops" and not a and b:
                cur["has_table"] = True
                g = lambda h: r[ohead[h]] if h in ohead and len(r) > ohead[h] else ""
                cur["ops"].append({"code": b.upper()[:12], "country": g("Operator country"), "local": g("Local designation"),
                                   "ioc": year(g("IOC")), "foc": year(g("FOC")), "first_test": year(g("First test")),
                                   "ioc_raw": g("IOC"), "confidence": g("Confidence"), "stores": split_stores(g("Store(s) in game")),
                                   "stores_raw": g("Store(s) in game")[:200], "basis": g("Date basis")[:400], "row": rn})
        # a trailing heading without table stays as an (empty) block
    for bl in blocks:
        bl["has_table"] = bool(bl["stores"] or bl["ops"])
    return blocks

def main():
    files = {}
    for f in glob.glob(os.path.join(REF, "*.xlsx")):
        n = os.path.basename(f)
        if n.startswith("~$") or "master" in n.lower():
            continue
        try:
            wb = openpyxl.load_workbook(f, read_only=True)
            first = wb.sheetnames[1] if len(wb.sheetnames) > 1 else ""
            key = (wb.sheetnames[0], first, len(wb.sheetnames) // 8)
        except Exception as e:
            print("skip", n, e)
            continue
        name = re.sub(r"^ALM weapon reference\s*", "", n[:-5]).strip() or n
        name = re.sub(r"\s*\(\d+\)$", "", name)
        if name not in files or os.path.getmtime(f) > os.path.getmtime(files[name]):
            files[name] = f
    allb, meta = [], {}
    for name, f in sorted(files.items()):
        bl = parse(f, name)
        allb += bl
        meta[name] = {"file": os.path.basename(f), "mtime": int(os.path.getmtime(f)), "blocks": len(bl),
                      "stores": sum(len(b["stores"]) for b in bl), "ops": sum(len(b["ops"]) for b in bl)}
        print("%-32s %4d blocks %4d store rows %5d operator rows  (%s)" % (name, meta[name]["blocks"], meta[name]["stores"], meta[name]["ops"], os.path.basename(f)))
    json.dump({"workbooks": meta, "blocks": allb}, open(os.path.join(HERE, "reference.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    t = lambda *x: "\t".join(str(v).replace("\t", " ").replace("\n", " ") for v in x) + "\n"
    with open(os.path.join(HERE, "reference_blocks.tsv"), "w", encoding="utf-8") as fh:
        fh.write(t("workbook", "page", "family", "block", "row", "ioc", "foc", "first_test", "confidence", "stores", "operators", "designer"))
        for b in allb:
            fh.write(t(b["workbook"], b["page"], b["family"], b["block"], b["row"], b["ioc"] or "", b["foc"] or "", b["first_test"] or "",
                       b["confidence"], " ".join(x["store"] for x in b["stores"]), " ".join(o["code"] for o in b["ops"]), b["designer"]))
    with open(os.path.join(HERE, "reference_stores.tsv"), "w", encoding="utf-8") as fh:
        fh.write(t("store", "workbook", "page", "block", "block_ioc", "block_foc", "game_ioc", "game_foc", "source", "used_by_alm", "type"))
        for b in allb:
            for x in b["stores"]:
                fh.write(t(x["store"], b["workbook"], b["page"], b["block"], b["ioc"] or "", b["foc"] or "", x["game_ioc"] or "", x["game_foc"] or "", x["source"], x["used"], x["type"]))
    with open(os.path.join(HERE, "reference_operators.tsv"), "w", encoding="utf-8") as fh:
        fh.write(t("workbook", "page", "block", "code", "country", "ioc", "foc", "first_test", "confidence", "stores", "basis"))
        for b in allb:
            for o in b["ops"]:
                fh.write(t(b["workbook"], b["page"], b["block"], o["code"], o["country"], o["ioc"] or "", o["foc"] or "", o["first_test"] or "", o["confidence"], o["stores_raw"], o["basis"]))

main()
