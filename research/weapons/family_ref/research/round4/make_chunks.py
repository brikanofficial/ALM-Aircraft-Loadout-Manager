"""Round 4: list designer rows with no IOC after round 3 (live state) and write research chunks."""
import csv, glob, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from famref.round3 import build_round3, live_after_round2

R3 = ROOT / "research" / "round3"
RESULTS = [R3 / "results" / f"r3_0{n}.tsv" for n in range(1, 7)] + [R3 / "applied_lines.tsv"]
m = build_round3(ROOT, live=live_after_round2(ROOT), results=RESULTS)
tried = set()
for f in glob.glob(str(ROOT / "research" / "results" / "*.tsv")) + glob.glob(str(ROOT / "research" / "round*" / "results" / "*.tsv")):
    for r in csv.DictReader(open(f, encoding="utf-8"), delimiter="\t"):
        tried.add((r.get("designation") or "").strip())
NUM = {"Air-to-air missiles": "01", "Air-to-surface missiles": "02", "Bombs": "03", "Rockets": "04", "Torpedoes": "05",
       "ASW missiles, rockets, charges": "06", "Sonobuoys": "07", "Pods and racks": "08", "Countermeasures": "09", "Other": "10"}
skip = {(r["category"], r["designation"], r["country"]) for r in csv.DictReader(open(R3 / "undated_skipped.tsv", encoding="utf-8"), delimiter="\t")}
rows = []
for tab, book in m.books.items():
    for g in book.glossary:
        page = book.pages[g.sheet_name]
        heading = None
        for i, p in enumerate(page):
            if p.heading:
                heading = p.designation
                continue
            if p.designer and not isinstance(p.ioc, int) and (tab, heading, p.operator_country) not in skip and tab not in ("Bombs", "Pods and racks"):
                ops = sorted({q.operator for q in page if not q.heading and q.operator})
                rows.append({"kind": "designer_dates", "category": tab, "family": g.family, "designation": heading,
                             "country": p.operator_country, "stores": p.stores.replace("\n", " "), "workbook": NUM[tab],
                             "sheet": g.sheet_name, "page_row": i + 2, "round1": "yes" if heading in tried else "no",
                             "basis": (p.date_basis or p.sources or "")[:160].replace("\n", " ").replace("\t", " "),
                             "question": ("page operators: " + ", ".join(ops)) if ops else ""})
cols = ["kind", "category", "family", "designation", "country", "stores", "workbook", "sheet", "page_row", "round1", "basis", "question"]
out = ROOT / "research" / "round4"
def write(name, items):
    with open(out / name, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, cols, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        w.writeheader(); w.writerows(items)
by = {}
for r in rows:
    by.setdefault(r["category"], []).append(r)
write("undated_all.tsv", rows)
asm, sono = by.get("Air-to-surface missiles", []), by.get("Sonobuoys", [])
small1 = by.get("Air-to-air missiles", []) + by.get("Rockets", [])
small2 = by.get("Torpedoes", []) + by.get("ASW missiles, rockets, charges", []) + by.get("Countermeasures", []) + by.get("Other", [])
h = -(-len(asm) // 2); write("chunks/r4_01.tsv", asm[:h]); write("chunks/r4_02.tsv", asm[h:])
h = -(-len(sono) // 2); write("chunks/r4_03.tsv", sono[:h]); write("chunks/r4_04.tsv", sono[h:])
write("chunks/r4_05.tsv", small1); write("chunks/r4_06.tsv", small2)
print({t: len(v) for t, v in by.items()}, "total", len(rows))
