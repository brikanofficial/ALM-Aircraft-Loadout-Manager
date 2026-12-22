"""Weapon families, designers and the group B/C candidate list."""
from __future__ import annotations

import csv
import re
from collections import defaultdict
from pathlib import Path

from famref.model import MasterRow

ROOT = Path(__file__).resolve().parent.parent
SOVIET = "Soviet Union / Russia"
NON_COUNTRIES = ("Generic", "NATO (generic)", "Unmapped")
NO_FLAG_TABS = {"Other", "Countermeasures"}  # pilots, chaff, dummies: not weapons

# Generic carriage/equipment names: different hardware in each country, so the family is
# "<name> (<country>)" and its designer is that country.
GENERIC_NAMES = frozenset({
    "2-bomb rack", "3-bomb rack", "4-bomb rack", "Bomb rack", "Rocket rails",
    "MER", "TER", "Recon pod", "Pilot", "Chaff",
})

_SERIES = [
    (re.compile(r"^(?:MK|Mk)[ .\-]*(\d+)"), lambda m: f"MK {m.group(1)}"),
    (re.compile(r"^RBS?\s?(\d+)"), lambda m: f"RB {m.group(1)}"),
    (re.compile(r"^RGB-N"), lambda m: "RGB-N"),
    (re.compile(r"^(Type \d+)"), lambda m: m.group(1)),
    (re.compile(r"^(9M\d+)"), lambda m: m.group(1)),
    (re.compile(r"^([A-Z]{1,3}\.\d+)"), lambda m: m.group(1)),
    (re.compile(r"^([A-Za-z]+)-(\d+)"), lambda m: f"{'Kh' if m.group(1).upper() == 'KH' else m.group(1)}-{m.group(2)}"),
]
_VARIANT_TAIL = re.compile(r"\s+(?:M|Mk\.?|MK|Mod)\s?\d+[A-Za-z/]*$")
_PAREN_TAIL = re.compile(r"\s*\([^)]*\)\s*$")


FIXWAVE = "fixwave"  # stage: data/as_fixwave/, the data the final fix wave was built from


def data_dir(root: Path = ROOT, as_sent: bool = False, stage: str | None = None) -> Path:
    """The data files: data/ (current); with as_sent the frozen copies (data/as_sent/) that the
    live sheets were built from before the final fix wave; with a stage the frozen copies
    data/as_<stage>/ (FIXWAVE: what the fix wave was built from)."""
    if as_sent:
        return root / "data" / "as_sent"
    return root / "data" / f"as_{stage}" if stage else root / "data"


def page_name_source(row: MasterRow) -> str:
    """Name, else Native, else NATO, else the store id."""
    return row.name or row.native or row.nato or row.store or ""


def _series(text: str) -> str | None:
    text = re.sub(r"^K?AN/", "", text.strip())
    for rx, build in _SERIES:
        m = rx.search(text)
        if m:
            return build(m)
    return None


def _base_family(text: str) -> str:
    hit = _series(text)
    if hit:
        return hit
    text = _PAREN_TAIL.sub("", text.strip())
    while (shorter := _VARIANT_TAIL.sub("", text)) != text:
        text = shorter
    return text


def family_of(row: MasterRow, local: dict[str, str], overrides: dict[str, str]) -> str:
    """Overrides first, then the local-designation map, then the regex.

    Generic names (GENERIC_NAMES) are split by country.
    """
    family = _family_of(row, local, overrides)
    if family in GENERIC_NAMES:
        country = real_country(row.country) or ("Generic" if row.country == "Generic" else "Unknown")
        return f"{family} ({country})"
    return family


def _family_of(row: MasterRow, local: dict[str, str], overrides: dict[str, str]) -> str:
    src = page_name_source(row)
    if src in overrides:
        return overrides[src]
    if src in local:
        base = local[src]
        return overrides.get(base) or _base_family(base)
    if not (row.name or row.native or row.nato):
        # Unnamed row: try the store id without its operator prefix ("usn_lau-33").
        return _series(re.sub(r"^[a-z]+_", "", src).upper()) or src
    return _base_family(src)


# Placeholder families in the Other tab: game plumbing (pilots, damage, dummies), not weapons.
# They get no page and no Glossary row, like fuel tanks (Brikan's review).
NO_PAGE_FAMILIES = frozenset({
    "Pilot (Generic)", "Pilot (Soviet Union / Russia)", "Pilot (United States)",
    "damage", "dummy", "usaf_pilot_potus", "President of US escape pod",
})


def book_of(row: MasterRow) -> str | None:
    """Workbook (master tab) that holds the row's page; None = no page.

    The placeholder check uses the regex family, which is what those names resolve to."""
    if row.heading:
        return None
    if row.tab == "Other" and family_of(row, {}, {}) in NO_PAGE_FAMILIES:
        return None
    if row.tab == "Fuel tanks":
        return "Pods and racks" if row.name == "D-704 Refueling Pod" else None
    return row.tab


def real_country(country: str | None) -> str | None:
    if not country or country.startswith(NON_COUNTRIES):
        return None
    return SOVIET if country == "Russia" else country


def designer_of(family: str, rows: list[MasterRow], designers: dict[str, str],
                local: set[str] | frozenset[str] = frozenset()) -> str:
    """Designer country: designers.tsv, else the one real country of the non-local rows."""
    if family in designers:
        return designers[family]
    countries = {c for r in rows if page_name_source(r) not in local
                 if (c := real_country(r.country))}
    if len(countries) == 1:
        return next(iter(countries))
    kept = [r for r in rows if page_name_source(r) not in local]
    if not countries and kept and all(r.country == "Generic" for r in kept):
        return "Generic"  # carries no operator code
    seen = ", ".join(sorted(countries)) or "none"
    raise ValueError(f"cannot resolve designer for family {family!r} (countries: {seen})")


# --- known local designations and heuristics for the B/C list ----------------------------
LOCAL_NAME_RES = [
    (re.compile(r"^RB\s?24"), "known local designation (RB 24 family)"),
    (re.compile(r"^PL-2[AB]$"), "known local designation (PL-2A/B)"),
    (re.compile(r"^K\w*AN/"), "known local designation (KAN/ licensed buoy)"),
    (re.compile(r"^AIM-9L/I$"), "known local designation (AIM-9L/I)"),
    (re.compile(r"^AIM-9JULI$"), "known local designation (AIM-9JULI)"),
]
# Prefixes that name another country's system; a hint for review, not a verdict.
PREFIX_HINTS = [
    (re.compile(r"^(?:AN/|AIM-|AGM-|ADM-|BGM-|GBU-|CBU-|BRU-|LAU-|GAU-|MK |Mk[ .\-])"), "United States"),
    (re.compile(r".*SSQ-"), "United States"),
    (re.compile(r"^(?:Kh|KH)-"), SOVIET),
]


def _flags(rows, local, overrides, designers):
    paged = [r for r in rows if not r.heading and book_of(r)]
    fam = {id(r): family_of(r, local, overrides) for r in paged}
    groups = defaultdict(list)
    for r in paged:
        groups[fam[id(r)]].append(r)
    out = []
    for r in paged:
        family = fam[id(r)]
        group = groups[family]
        name = page_name_source(r)
        try:
            designer = designer_of(family, group, designers, set(local))
        except ValueError:
            designer = ""
        reasons = [why for rx, why in LOCAL_NAME_RES if rx.search(name)]
        mine = real_country(r.country)
        if r.tab not in NO_FLAG_TABS:
            if designer:
                if mine != designer:
                    reasons.append(f"country {r.country} differs from designer {designer}")
            else:
                counts = defaultdict(int)
                for g in group:
                    counts[real_country(g.country)] += 1
                top = max(counts.values())
                if len(counts) > 1 and (counts[mine] < top or list(counts.values()).count(top) > 1):
                    reasons.append("country differs from family; designer unknown")
            for rx, country in PREFIX_HINTS:
                if rx.search(name) and mine and mine != country and r.tab != "Pods and racks":
                    reasons.append(f"designation looks {country}, row is {r.country}")
                    break
        if reasons:
            out.append((r.tab, r.row, name, r.country or "", family, designer, "; ".join(reasons)))
    return out


def bc_candidates(rows, local=None, overrides=None, designers=None):
    """(tab, row, name, country, family, designer) for rows that may need a new country."""
    return [f[:6] for f in bc_flagged(rows, local, overrides, designers)]


def bc_flagged(rows, local=None, overrides=None, designers=None):
    """Same as bc_candidates plus a seventh item: why the row was flagged."""
    return _flags(rows, local or {}, overrides or {}, designers or {})


# --- data files and the scan ------------------------------------------------------------
def read_tsv(path) -> list[list[str]]:
    path = Path(path)
    if not path.exists():
        return []
    lines = [ln.rstrip("\n") for ln in path.read_text(encoding="utf-8").splitlines()]
    body = [ln for ln in lines[1:] if ln.strip() and not ln.lstrip().startswith("#")]
    return [ln.split("\t") for ln in body]


def load_overrides(path) -> dict[str, str]:
    return {c[0].strip(): c[1].strip() for c in read_tsv(path) if len(c) >= 2}


def load_designers(path) -> dict[str, str]:
    return {c[0].strip(): c[1].strip() for c in read_tsv(path) if len(c) >= 2}


def load_local(path) -> dict[str, str]:
    return {c[0].strip(): c[1].strip() for c in read_tsv(path) if len(c) >= 2}


def write_tsv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def family_table(rows, local, over, designers):
    """(family lines, unresolved lines) for out/families.tsv and out/designer_unresolved.tsv.

    The designer is resolved from the family's rows that get a page, the same rows the B/C
    flags use (_flags); a family with no paged row gets none."""
    groups = defaultdict(list)
    for r in rows:
        if not r.heading:
            groups[family_of(r, local, over)].append(r)
    fam_rows, unresolved = [], []
    for fam in sorted(groups, key=str.casefold):
        g = groups[fam]
        paged = [r for r in g if book_of(r)]
        countries = sorted({r.country or "" for r in g})
        try:
            designer = designer_of(fam, paged, designers, set(local)) if paged else ""
        except ValueError:
            designer = ""
            unresolved.append((fam, "; ".join(countries),
                               "; ".join(f"{r.tab}:{r.row} {page_name_source(r)} ({r.country})" for r in paged)))
        fam_rows.append((fam, "; ".join(sorted({r.tab for r in g})), designer, "; ".join(countries),
                         len(g), "; ".join(page_name_source(r) for r in g)))
    return fam_rows, unresolved


def scan(root: Path = ROOT):
    """Write out/families.tsv, out/bc_candidates.tsv, out/designer_unresolved.tsv."""
    from famref.load import load_master

    rows = [r for r in load_master(root / "input" / "master.xlsx") if not r.heading]
    local = load_local(root / "data" / "local_designations.tsv")
    over = load_overrides(root / "data" / "family_overrides.tsv")
    designers = load_designers(root / "data" / "designers.tsv")
    fam_rows, unresolved = family_table(rows, local, over, designers)
    out = root / "out"
    out.mkdir(exist_ok=True)
    write_tsv(out / "families.tsv", ["family", "tabs", "designer", "countries", "rows", "designations"], fam_rows)
    flagged = bc_flagged(rows, local, over, designers)
    write_tsv(out / "bc_candidates.tsv", ["tab", "row", "name", "country", "family", "designer", "why"], flagged)
    write_tsv(out / "designer_unresolved.tsv", ["family", "countries", "rows"], unresolved)
    books = defaultdict(set)
    for r in rows:
        if book_of(r):
            books[book_of(r)].add(family_of(r, local, over))
    return {b: len(f) for b, f in sorted(books.items())}, len(flagged), len(unresolved)


if __name__ == "__main__":
    counts, n_bc, n_un = scan()
    for book, n in counts.items():
        print(f"{n:4d}  {book}")
    print("bc_candidates:", n_bc, "designer_unresolved:", n_un)
