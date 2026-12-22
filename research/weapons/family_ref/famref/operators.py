"""Operator evidence: who fields each weapon, from the master list, the hidden sheet and SIPRI.

Evidence kinds: "designer" (the designer's own country), "moved" (any other country's row or
hidden-sheet copy), "sipri" (a SIPRI delivery) and "note" (a country named in a row's notes:
a candidate only, it never counts until reviewed).
"""
from __future__ import annotations

import csv
import io
import re
from collections import defaultdict
from dataclasses import dataclass, replace
from pathlib import Path

from famref.codes import ALIASES, COUNTRY_CODES, code_for, format_codes
from famref.families import (
    book_of, data_dir,
    read_tsv, real_country, write_tsv, designer_of, family_of, load_designers,
    load_local, load_overrides, page_name_source,
)
from famref.load import load_master, load_moved
from famref.model import MasterRow

ROOT = Path(__file__).resolve().parent.parent
GROUP_SUFFIX = " (variant not stated)"  # heading for records that name no single variant
COUNTED_KINDS = ("designer", "moved", "sipri")
EVIDENCE_COLUMNS = [
    "family", "designation", "code", "kind", "confidence", "ioc", "foc", "first_test",
    "local_name", "stores", "date_basis", "sources", "from_tab", "from_row",
]


@dataclass(frozen=True)
class Evidence:
    family: str
    designation: str | None
    code: str
    kind: str  # "designer" | "moved" | "sipri" | "note"
    confidence: str  # "High" | "Medium" | "Low"
    ioc: int | None = None
    foc: int | None = None
    first_test: int | None = None
    local_name: str | None = None
    stores: str | None = None
    date_basis: str | None = None
    sources: str | None = None
    from_row: tuple[str, int] | None = None  # (tab, row) of the master row it belongs to


# --- helpers -----------------------------------------------------------------------------
def _year(value) -> int | None:
    return value if isinstance(value, int) else None


def _norm(text: str, drop_paren: bool = False) -> str:
    text = text.strip().upper()
    if drop_paren:
        text = re.sub(r"\s*\([^)]*\)", "", text)
    text = re.sub(r"^K?AN/", "", text)
    return re.sub(r"[^A-Z0-9]", "", text)


def designation_of(row: MasterRow, local: dict[str, str]) -> str:
    src = page_name_source(row)
    return local.get(src, src)


def _texts(row) -> list[str]:
    return [t for t in (row.date_basis, row.notes) if t]


def row_confidence(row) -> str:
    """The `confidence high|medium|low` tag in Date basis, else in Sources / notes, else Medium."""
    for text in _texts(row):
        m = re.search(r"confidence\s+(high|medium|low)", text, re.I)
        if m:
            return m.group(1).capitalize()
    return "Medium"


_NOT_FIELDED = re.compile(r"^\s*(?:fictional|what-if|not datable|not a dated weapon)", re.I)
_NO_FIELDING = re.compile(r"no source shows .{0,60}fielding|no [A-Za-z]+ use\b.{0,40}found|"
                          r"no record of (?:its )?(?:receipt|delivery)", re.I)
_USE_PROOF = re.compile(r"\bin [A-Za-z]+ use\b|documented service use|\bin service\b|"
                        r"\b(?:first|entered|entry into) (?:delivery|service|use)\b", re.I)
_NEGATION = re.compile(r"\b(?:no|never|not|without|nor)\b", re.I)


def _fielded(row) -> bool:
    """False when the row's own text says the country never fielded the weapon."""
    texts = _texts(row)
    return not any(_NOT_FIELDED.search(t) or _NO_FIELDING.search(t) for t in texts)


def _proves_use(row) -> bool:
    """A clause that states use (not negated), for rows with no IOC year."""
    for text in _texts(row):
        for clause in re.split(r"[;.]", text):
            if _USE_PROOF.search(clause) and not _NEGATION.search(clause):
                return True
    return False


def _code(country: str | None, year: int | None, skipped: set | None = None) -> str | None:
    """Operator code for a row's country; None for Generic, Unknown and unmapped names.

    Names that look like countries but have no code are added to `skipped`.
    """
    name = real_country(country)
    if not name:
        return None
    try:
        return code_for(name, year)
    except (KeyError, TypeError):
        if skipped is not None:
            skipped.add(country)
        return None


def _evidence_for_row(row, family, designation, designer, local, skipped=None,
                      allow_proof=False) -> Evidence | None:
    """Evidence for one row. A row counts only if its research found real use: an IOC year with
    a date source (hidden-sheet rows may instead state use in their notes) and no "never
    fielded" text."""
    year = _year(row.ioc)
    code = _code(row.country, year, skipped)
    if code is None or not _fielded(row):
        return None
    sourced = year is not None and bool((row.date_sources or "").strip())
    if not (sourced or (allow_proof and _proves_use(row))):
        return None
    return Evidence(
        family=family, designation=designation, code=code,
        kind="designer" if real_country(row.country) == designer else "moved",
        confidence=row_confidence(row), ioc=year, foc=_year(row.foc),
        first_test=_year(row.first_test),
        local_name=page_name_source(row) if page_name_source(row) in local else None,
        stores=row.store, date_basis=row.date_basis, sources=row.date_sources,
        from_row=None,
    )


# --- master rows ---------------------------------------------------------------------------
def designer_evidence(rows, designers, local=None, overrides=None, designation_designers=None,
                      skipped=None):
    """One item per non-heading row whose country is a real operator.

    A row counts only with an IOC year. Kind "designer" when that country designed the
    weapon, "moved" when the row belongs to another country. Rows keep their (tab, row) in
    from_row. A family whose designer cannot be resolved raises ValueError.
    """
    local, overrides = local or {}, overrides or {}
    by_design = designation_designers or {}
    rows = [r for r in rows if not r.heading]
    fam = {id(r): family_of(r, local, overrides) for r in rows}
    groups = defaultdict(list)
    for r in rows:
        groups[fam[id(r)]].append(r)
    out = []
    for r in rows:
        family = fam[id(r)]
        designation = designation_of(r, local)
        designer = by_design.get(designation)
        if designer is None:
            if book_of(r):
                designer = designer_of(family, groups[family], designers, set(local))  # raises
            else:
                designer = real_country(r.country) or ""  # a tank belongs to its own airframe
        ev = _evidence_for_row(r, family, designation, designer, local, skipped)
        if ev:
            out.append(replace(ev, from_row=(r.tab, r.row)))
    return out


# --- hidden sheet --------------------------------------------------------------------------
def moved_evidence(moved, local, designers, overrides=None, skipped=None):
    """Evidence from the hidden sheet's moved rows (still unlinked: from_row is None).

    A moved row counts when it has an IOC year or a non-negated statement of use, and its
    notes do not say the country never fielded the weapon.
    """
    out = []
    for r in moved:
        family = family_of(r, local, overrides or {})
        designer = designers.get(family, "")
        ev = _evidence_for_row(r, family, designation_of(r, local), designer, local, skipped,
                               allow_proof=True)
        if ev:
            out.append(replace(ev,
                               sources=f"hidden sheet, from {r.from_tab} row {r.row}"
                                       + (f"; {r.date_sources}" if r.date_sources else "")))
    return out


def load_hidden_overrides(path) -> dict[str, dict[str, str]]:
    """Store -> {field: value} corrections for hidden-sheet rows (data/hidden_overrides.tsv:
    store, field, value, reason). A missing file is empty."""
    out: dict[str, dict[str, str]] = defaultdict(dict)
    for c in read_tsv(path):
        if len(c) >= 3:
            out[c[0].strip()][c[1].strip()] = c[2].strip()
    return dict(out)


def apply_hidden_overrides(moved, overrides):
    """The hidden-sheet rows with their overrides applied (matched by store)."""
    out = [replace(r, **overrides[r.store]) if r.store in overrides else r for r in moved]
    missing = set(overrides) - {r.store for r in moved}
    if missing:
        raise ValueError(f"hidden_overrides: no hidden-sheet row for {sorted(missing)}")
    return out


# --- SIPRI ---------------------------------------------------------------------------------
def load_aliases(path) -> dict[str, str]:
    return {c[0].strip(): c[1].strip() for c in read_tsv(path) if len(c) >= 2}


def sipri_lines(csv_path):
    """Data lines of the SIPRI export (after the preamble), read by column position."""
    raw = Path(csv_path).read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    reader = csv.reader(io.StringIO(text, newline=""))
    for line in reader:
        if line and line[0] == "Recipient" and len(line) > 1 and line[1] == "Supplier":
            break
    else:
        raise ValueError("no SIPRI header line found")
    for line in reader:
        if len(line) >= 12:
            yield line


def _sipri_designation(text: str, family: str) -> str | None:
    """The variant named by the SIPRI string, or None if it names only the family."""
    token = re.split(r"\s", text.strip(), maxsplit=1)[0]
    t, f = _norm(token), _norm(family)
    return token if len(t) > len(f) and t.startswith(f) else None


# Comments that put a delivery on a ship, a boat, a coast or a ground/air-defence launcher.
_SURFACE = re.compile(
    r"surface-to-air|\bcoast|(?<!anti-)\bships?\b|frigate|corvette|destroyer|\bboats?\b|"
    r"patrol (?:craft|vessel|boat)|(?<!anti-)\bsubmarines?\b|SPYDER|NASAMS|Skyguard|Spada|"
    r"Sea Sparrow|Chaparral|air-defen[cs]e|ground launcher|land-based", re.I)
_SAM = re.compile(r"\bSAMs?\b|\bFAC\b")  # upper case only ("Samlet" is a missile name; FAC = fast attack craft)
# Every aircraft line among SIPRI's surface-word lines says "aircraft" or "helicopter"; airframe
# names are not used because ship classes share them ("F-3000S frigates", "Jaguar missile boats").
_AIRCRAFT = re.compile(r"aircraft|aicraft|helicopter", re.I)
# Clauses that only add to the delivery: "possibly also for use as SAM", "Incl RIM-7F Sea
# Sparrow (SAM) version" (the rest of the delivery is the air-launched missile).
_PARTIAL = re.compile(r"\b(?:(?:possibly )?also|incl)\b[^;]*", re.I)


def surface_only(comment: str) -> bool:
    """True when SIPRI's Comments put the delivery on a surface launcher (ship, boat, coast,
    SAM or ground launcher) and name no aircraft: such deliveries do not count (aircraft use only)."""
    if _AIRCRAFT.search(comment or ""):
        return False
    rest = _PARTIAL.sub("", comment or "")
    return bool(_SURFACE.search(rest) or _SAM.search(rest))


def load_sipri_comment_variants(path) -> list[tuple[str, str, re.Pattern, str, str]]:
    """Rules (family, normalized SIPRI designation, comment regex, target, "variant"|"group"):
    a SIPRI line whose Comments name the variant ("Penguin-2 Mod-7 version") goes to that
    variant (or, for "group", under "<target> (variant not stated)"). First match wins; a
    missing file is empty."""
    out = []
    for c in read_tsv(path):
        if len(c) < 5:
            continue
        family, designation, rx, target, kind = (x.strip() for x in c[:5])
        if kind not in ("variant", "group"):
            raise ValueError(f"{path}: kind {kind!r} for {designation!r} is not variant or group")
        out.append((family, _norm(designation), re.compile(rx, re.I), target, kind))
    return out


def sipri_records(csv_path, aliases: dict[str, str], skipped: set | None = None,
                  exclude_surface: bool = True, comment_variants=()) -> list[Evidence]:
    """One item per (family, designation, recipient) with a delivery year (High confidence).

    exclude_surface (the fix-wave rule): delivered lines whose Comments say surface launch
    (surface_only) are left out. As sent, every delivered line counted. comment_variants
    (load_sipri_comment_variants) send a line to the variant its Comments name."""
    compiled = [(fam, re.compile(rx)) for fam, rx in aliases.items()]
    agg: dict[tuple, dict] = {}
    for line in sipri_lines(csv_path):
        recipient, supplier, strings = line[0].strip(), line[1].strip(), line[6].strip()
        years = [int(y) for y in re.findall(r"\d{4}", line[10])]
        if not years:
            continue  # ordered, never delivered
        if exclude_surface and surface_only(line[12]):
            continue
        for family, rx in compiled:
            if not rx.search(strings):
                continue
            code = _code(recipient, min(years), skipped)
            if code is None:
                continue
            designation = _sipri_designation(strings, family)
            for fam, des, rx, target, kind in comment_variants:
                if fam == family and designation and _norm(designation) == des and rx.search(line[12]):
                    designation = target if kind == "variant" else target + GROUP_SUFFIX
                    break
            key = (family, designation, code)
            slot = agg.setdefault(key, {"years": [], "suppliers": set(), "strings": set()})
            slot["years"] += years
            slot["suppliers"].add(supplier)
            slot["strings"].add(strings)
    out = []
    for (family, designation, code), s in sorted(agg.items(), key=lambda kv: (kv[0][0], kv[0][1] or "", kv[0][2])):
        out.append(Evidence(
            family=family, designation=designation, code=code, kind="sipri", confidence="High",
            ioc=min(s["years"]),
            date_basis="SIPRI first delivery year",
            sources="SIPRI Arms Transfers Database: " + "; ".join(sorted(s["strings"]))
                    + " from " + ", ".join(sorted(s["suppliers"])),
        ))
    return out


# --- linking evidence to master rows ------------------------------------------------------
ALIAS_KINDS = ("variant", "group")


def load_designation_aliases(path) -> dict[tuple[str, str], tuple[str, str]]:
    """(family, normalized designation) -> (target, "variant" | "group").

    For SIPRI strings and hidden-sheet designations that the master spells differently
    ("variant": the target is that master designation) or that name several variants at once
    ("group": the record goes under "<target> (variant not stated)"). A missing file is empty.
    """
    out = {}
    for c in read_tsv(path):
        if len(c) < 4:
            continue
        family, designation, target, kind = (x.strip() for x in c[:4])
        if kind not in ALIAS_KINDS:
            raise ValueError(f"{path}: alias kind {kind!r} for {designation!r} is not variant or group")
        out[(family, _norm(designation))] = (target, kind)
    return out


def _is_prefix(short: str, long: str, strict: bool = True) -> bool:
    """`short` starts `long` and names the same variant.

    strict (the fix-wave rule): the rest of `long` is empty or a parenthesis ("CRV7" ->
    "CRV7 (HE)"). As sent: any rest that does not start with a letter or digit, which let a
    group ("AIM-120C") match a sub-variant ("AIM-120C-5")."""
    a, b = spaced(short), spaced(long)
    if not b.startswith(a):
        return False
    rest = b[len(a):]
    if strict:
        return rest == "" or rest.startswith(" (")
    return rest == "" or not rest[0].isalnum()


def _names_group(short: str, long: str) -> bool:
    """`long` is a sub-variant of `short` ("AIM-120C" -> "AIM-120C-5", "Kh-25M" -> "Kh-25MP"),
    not another number ("Mk 4" is not a group of "Mk 46")."""
    a, b = spaced(short), spaced(long)
    return len(b) > len(a) and b.startswith(a) and not (a[-1].isdigit() and b[len(a)].isdigit())


def spaced(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"^K?AN/", "", text.strip().upper()))


def link_evidence(evidence, rows, local=None, overrides=None, strict=True, aliases=None):
    """Give hidden-sheet and SIPRI evidence the master rows it belongs to.

    Rows of the same family match on designation: exact first, then rows whose designation
    starts with it (see _is_prefix). Designer rows win over local-designation rows. `aliases`
    (load_designation_aliases) first renames a designation spelled differently, or marks it as
    a group. With strict, a SIPRI string that names a group of the family's variants
    ("AIM-120C" for AIM-120C-5 and -7) goes under "<group> (variant not stated)" and never sets
    a master cell. Evidence with no designation, or no matching row, stays unlinked (from_row None).
    """
    local, overrides, aliases = local or {}, overrides or {}, aliases or {}
    index = defaultdict(list)
    for r in rows:
        if not r.heading:
            index[family_of(r, local, overrides)].append(r)

    def targets(designation, family):
        group = index.get(family, [])
        for want_local in (False, True):
            pool = [r for r in group if (page_name_source(r) in local) == want_local]
            exact = [r for r in pool if _norm(designation_of(r, local)) == _norm(designation)]
            if exact:
                return exact
            prefix = [r for r in pool if _is_prefix(designation, designation_of(r, local), strict)]
            if prefix:
                return prefix
        return []

    out = []
    for ev in evidence:
        if ev.from_row is not None or not ev.designation:
            out.append(ev)
            continue
        alias = aliases.get((ev.family, _norm(ev.designation)))
        if alias:
            target, kind = alias
            if kind == "group":
                out.append(replace(ev, designation=target + GROUP_SUFFIX))
                continue
            ev = replace(ev, designation=target)
        hit = targets(ev.designation, ev.family)
        if hit:
            out += [replace(ev, from_row=(r.tab, r.row)) for r in hit]
        elif strict and ev.kind == "sipri" and any(
                _names_group(ev.designation, designation_of(r, local)) for r in index.get(ev.family, [])):
            out.append(replace(ev, designation=ev.designation + GROUP_SUFFIX))
        else:
            out.append(ev)
    return out


def row_codes(evidence, tab: str, row: int) -> str:
    """The master row's Operators cell: counted evidence only, sorted codes joined by ', '."""
    return format_codes(e.code for e in evidence
                        if e.kind in COUNTED_KINDS and e.from_row == (tab, row))


# --- note candidates -----------------------------------------------------------------------
_NAMES = sorted(set(COUNTRY_CODES) | set(ALIASES), key=len, reverse=True)
_NAME_RE = re.compile(r"(?<![A-Za-z])(" + "|".join(re.escape(n) for n in _NAMES) + r")(?![A-Za-z])")


def note_candidates(rows, local=None, overrides=None, skipped=None):
    """(Evidence, country name found, sentence) for each country named in a row's notes or date basis."""
    local, overrides = local or {}, overrides or {}
    out = []
    for r in rows:
        text = "\n".join(t for t in (r.notes, r.date_basis) if t)
        if r.heading or not text:
            continue
        own = _code(r.country, _year(r.ioc), skipped)
        family, designation = family_of(r, local, overrides), designation_of(r, local)
        seen = set()
        for sentence in re.split(r"(?<=[.;])\s+|\n", text):
            for name in dict.fromkeys(_NAME_RE.findall(sentence)):
                try:
                    code = code_for(name)
                except KeyError:
                    if skipped is not None:
                        skipped.add(name)
                    continue
                if code == own or (code, sentence) in seen:
                    continue
                seen.add((code, sentence))
                out.append((Evidence(
                    family=family, designation=designation, code=code, kind="note",
                    confidence="Low", stores=r.store, date_basis=f"note names {name}",
                    sources=sentence.strip(), from_row=(r.tab, r.row)), name, sentence.strip()))
    return out


def final_codes(auto_rows, kept_path):
    """Union of the auto codes and the reviewed note lines: [(tab, row, store, codes)].

    `kept_path` is a TSV with at least tab, row, store, code columns.
    """
    codes = {(t, int(r)): (st, set(c.split(", ")) - {""}) for t, r, st, c in auto_rows}
    order = list(codes)
    for line in read_tsv(kept_path):
        key = (line[0], int(line[1]))
        if key not in codes:
            codes[key] = (line[2], set())
            order.append(key)
        codes[key][1].add(line[3].strip())
    return [(t, r, codes[(t, r)][0], format_codes(codes[(t, r)][1])) for t, r in order]


# --- outputs -------------------------------------------------------------------------------
def _clean(value) -> str:
    return "" if value is None else re.sub(r"\s+", " ", str(value)).strip()


def evidence_row(e: Evidence) -> list[str]:
    tab, row = e.from_row or ("", "")
    return [_clean(x) for x in (e.family, e.designation, e.code, e.kind, e.confidence, e.ioc, e.foc,
                                e.first_test, e.local_name, e.stores, e.date_basis, e.sources, tab, row)]


SIPRI_CSV = Path("/mnt/user-data/uploads/c27b6a5c-trade-register.csv")


def collect(root: Path = ROOT, sipri_csv: Path = SIPRI_CSV, as_sent: bool = False,
            stage: str | None = None):
    """(master rows, counted evidence linked to rows, note candidates, skipped names).

    as_sent: the data files and rules the live sheets were built with; stage: frozen data
    files with the current rules (see data_dir)."""
    master = load_master(root / "input" / "master.xlsx")
    data = data_dir(root, as_sent, stage)
    moved = apply_hidden_overrides(load_moved(root / "input" / "hidden.xlsx"),
                                   load_hidden_overrides(data / "hidden_overrides.tsv"))
    local = load_local(data / "local_designations.tsv")
    designers = load_designers(data / "designers.tsv")
    overrides = load_overrides(data / "family_overrides.tsv")
    by_design = load_designers(data / "designation_designers.tsv")
    sipri_aliases = load_aliases(data / "sipri_aliases.tsv")
    designation_aliases = load_designation_aliases(data / "designation_aliases.tsv")
    rows = [r for r in master if not r.heading]

    skipped: set = set()
    counted = designer_evidence(rows, designers, local, overrides, by_design, skipped)
    counted += moved_evidence(moved, local, designers, overrides, skipped)
    counted += sipri_records(sipri_csv, sipri_aliases, skipped, exclude_surface=not as_sent,
                             comment_variants=load_sipri_comment_variants(data / "sipri_comment_variants.tsv"))
    counted = link_evidence(counted, rows, local, overrides, strict=not as_sent,
                            aliases=designation_aliases)
    notes = note_candidates(rows, local, overrides, skipped)
    return rows, counted, notes, skipped


def build(root: Path = ROOT, sipri_csv: Path = SIPRI_CSV):
    """Write out/evidence.tsv, out/operators_auto.tsv and out/note_candidates.tsv."""
    rows, counted, notes, skipped = collect(root, sipri_csv)
    evidence = counted + [e for e, _, _ in notes]

    out = root / "out"
    out.mkdir(exist_ok=True)
    write_tsv(out / "evidence.tsv", EVIDENCE_COLUMNS, [evidence_row(e) for e in evidence])
    auto = [(r.tab, r.row, r.store or "", row_codes(counted, r.tab, r.row)) for r in rows]
    write_tsv(out / "operators_auto.tsv", ["tab", "row", "store", "codes"], auto)
    final = final_codes(auto, root / "data" / "note_kept.tsv")
    write_tsv(root / "data" / "operators_final.tsv", ["tab", "row", "store", "codes"], final)
    store = {(r.tab, r.row): r.store or "" for r in rows}
    write_tsv(out / "note_candidates.tsv", ["tab", "row", "store", "code", "country name", "sentence"],
           [(*e.from_row, store[e.from_row], e.code, name, s) for e, name, s in notes])
    kinds = defaultdict(int)
    for e in evidence:
        kinds[e.kind] += 1
    kinds["unlinked (family-level only)"] = sum(e.from_row is None for e in counted)
    return (dict(kinds), sum(bool(c) for *_, c in final), sum(not c for *_, c in final),
            len(notes), sorted(skipped))


if __name__ == "__main__":
    kinds, with_codes, blank, n_notes, skipped = build()
    print("evidence lines by kind:", kinds)
    print(f"master rows with codes: {with_codes}, blank: {blank}, note candidates: {n_notes}")
    print("skipped country names (no code):", skipped)
