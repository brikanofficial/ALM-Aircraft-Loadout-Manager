"""List designer rows with no IOC after round 2 and write research chunks (round 3)."""
import csv, glob, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from famref.round2 import build_round2

R2 = ROOT / "research" / "round2"
RESULTS = [R2 / "results" / f"r2_0{n}.tsv" for n in range(1, 6)] + [R2 / "results" / "r2_06_juli.tsv", R2 / "phase_b_results.tsv"]
m = build_round2(ROOT, results=RESULTS, corrections_path=R2 / "corrections.tsv", drops_path=R2 / "drop.tsv",
                 decisions_path=R2 / "decisions.tsv")
tried = set()
for f in glob.glob(str(ROOT / "research" / "results" / "*.tsv")) + glob.glob(str(R2 / "results" / "*.tsv")):
    for r in csv.DictReader(open(f, encoding="utf-8"), delimiter="\t"):
        tried.add((r.get("designation") or "").strip())
NUM = {"Air-to-air missiles": "01", "Air-to-surface missiles": "02", "Bombs": "03", "Rockets": "04", "Torpedoes": "05",
       "ASW missiles, rockets, charges": "06", "Sonobuoys": "07", "Pods and racks": "08", "Countermeasures": "09", "Other": "10"}
rows = []
for tab, book in m.books.items():
    for g in book.glossary:
        page = book.pages[g.sheet_name]
        heading = None
        for i, p in enumerate(page):
            if p.heading:
                heading = p.designation
                continue
            if p.designer and not isinstance(p.ioc, int):
                ops = sorted({q.operator for q in page if not q.heading and q.operator})
                rows.append({"kind": "designer_dates", "category": tab, "family": g.family, "designation": heading,
                             "country": p.operator_country, "stores": p.stores.replace("\n", " "), "workbook": NUM[tab],
                             "sheet": g.sheet_name, "page_row": i + 2, "round1": "yes" if heading in tried else "no",
                             "basis": (p.date_basis or p.sources or "")[:160].replace("\n", " ").replace("\t", " "),
                             "question": "page operators: " + ", ".join(ops) if ops else ""})
cols = ["kind", "category", "family", "designation", "country", "stores", "workbook", "sheet", "page_row", "round1", "basis", "question"]
out = ROOT / "research" / "round3"
def write(name, items):
    with open(out / name, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, cols, delimiter="\t", lineterminator="\n")
        w.writeheader(); w.writerows(items)
by = {}
for r in rows:
    by.setdefault(r["category"], []).append(r)
write("undated_all.tsv", rows)
plan = [("Pods and racks", 3, 3), ("Bombs", 2, 6)]
for tab, n, start in plan:
    items = by.get(tab, [])
    size = -(-len(items) // n)
    for k in range(n):
        write(f"chunks/r3_{start + k:02d}.tsv", items[k * size:(k + 1) * size])
print({t: len(v) for t, v in by.items()}, "total", len(rows))
