"""Game, mod and ALM snapshot -> committed JSON (data/specs/*.json).

The snapshot directory is a read-only extract of Sea Power's configuration files:
usersettings.ini, base/ammunition/*.ini, mods/<id>/_info.ini + ammunition/*.ini and
alm/<copy>/stations/*.json. Nothing here modifies it.

    python3 -m famref.specs_snapshot build SNAPSHOT_DIR [OUT_DIR]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "specs"

SECTION_GROUP = {"general": "General", "sensordata": "Sensor data", "physics": "Physics",
                 "warheaddata": "Warhead", "guidance": "Guidance", "buddyrefueling": "Buddy refueling"}
# Buddy refueling (the D-704's [BuddyRefueling]) was added by Brikan on 2026-12-15 and comes last, so the
# columns already on the pages keep their positions. Other sections stay out by his choice.
GAMEPLAY_GROUPS = ("General", "Sensor data", "Physics", "Warhead", "Guidance",
                   "Flight profile", "Seeker", "Buddy refueling")
EXCLUDED = {"DefaultCameraDistance", "CameraPivotHeight", "DecalClass", "FrontalArea",
            "SideArea", "BottomArea", "Volume"}
_PROFILE = re.compile(r"^#\W*flight\s*profile\W*$", re.I)
_SEEKER = re.compile(r"^#\W*seeker\W*$", re.I)
_COMMENT = re.compile(r"//.*$")


def _read(path) -> str:
    return Path(path).read_bytes().decode("utf-8", errors="replace").replace("\r", "")


def excluded(key: str) -> bool:
    return key in EXCLUDED or key.startswith("MinCameraDistance")


def load_order(path) -> list[list[dict]]:
    """The load-order lists of usersettings.ini, one per section: [LoadOrder] first, then the saved
    profiles ([LoadOrderProfile_*]) in file order."""
    sections: dict[str, list[dict]] = {}
    current: list[dict] | None = None
    for raw in _read(path).split("\n"):
        line = raw.strip()
        if line.startswith("["):
            name = line[1:line.index("]")].strip().lower() if "]" in line else line.lower()
            current = sections.setdefault(name, []) if name.startswith("loadorder") else None
            continue
        if current is None:
            continue
        m = re.match(r"Mod(\d+)Directory\s*=\s*(.*)$", line)
        if not m:
            continue
        parts = [p.strip() for p in m.group(2).split(",")]
        if len(parts) < 2:
            continue
        # the id is the first field; the directory (last field) may itself contain commas
        current.append({"position": int(m.group(1)), "id": parts[0], "enabled": parts[1].lower() == "true"})
    names = sorted(sections, key=lambda n: n != "loadorder")   # stable: the profiles keep file order
    return [sections[n] for n in names if sections[n]]


def parse_ini(text: str) -> list[tuple[str, list[tuple[str, str]]]]:
    """Sections in file order as (group, [(key, value)]); comments are stripped from values.

    [General], [SensorData], [Physics], [WarheadData] and [Guidance] get their group labels;
    [Guidance] is split at the '#...Flight Profile...' and '#...Seeker...' comment lines into
    Guidance / Flight profile / Seeker. Other sections keep their raw names. Sections without
    any key=value line (decorative headers) are dropped.
    """
    out: list[tuple[str, list[tuple[str, str]]]] = []
    cur: list[tuple[str, str]] | None = None
    guidance = False
    split_group = None

    def start(name):
        nonlocal cur
        cur = []
        out.append((name, cur))

    for raw in text.replace("\r", "").split("\n"):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("[") and "]" in line:
            sec = line[1:line.index("]")].strip()
            guidance = sec.lower() == "guidance"
            split_group = "Guidance" if guidance else None
            start(SECTION_GROUP.get(sec.lower(), sec))
            continue
        if line.startswith("//"):
            continue
        if line.startswith("#") or line.startswith(";"):
            if guidance:
                new = "Flight profile" if _PROFILE.match(line) else \
                      "Seeker" if _SEEKER.match(line) else None
                if new:
                    split_group = new
                    start(new)
            continue
        if "=" not in line or cur is None:
            continue
        key, _, val = line.partition("=")
        cur.append((key.strip(), _COMMENT.sub("", val).strip()))
    return [(n, kv) for n, kv in out if kv]


def mod_name(info_text: str, fallback: str) -> str:
    """The mod's English Name= (the first Name= if there is no [Language_en]), whitespace stripped."""
    names: dict[str, str] = {}
    sec = ""
    for raw in info_text.replace("\r", "").split("\n"):
        line = raw.strip()
        if line.startswith("["):
            sec = line.strip("[]").lower()
        elif re.match(r"Name\s*=", line):
            names.setdefault(sec, line.partition("=")[2].strip())
    if names.get("language_en"):
        return names["language_en"]
    for v in names.values():
        if v:
            return v
    return fallback


def alias_target(text: str) -> str | None:
    """Store id named by a '#!alias ammunition/<name>.ini' line, if the file has one. A file that
    holds only that line has no groups: the game reads the target file instead (resolved later,
    against the load order)."""
    m = re.search(r"^#!alias\s+(?:.*/)?([^/\s]+?)(?:\.ini)?\s*$", text, re.M | re.I)
    return m.group(1).lower() if m else None


def _gameplay(text: str) -> list[list]:
    """Gameplay groups of one file as [[group, [[key, value], ...]], ...], exclusions applied."""
    merged: dict[str, list[list[str]]] = {}
    for group, kv in parse_ini(text):
        if group not in GAMEPLAY_GROUPS:
            continue
        merged.setdefault(group, []).extend([k, v] for k, v in kv if not excluded(k))
    return [[g, merged[g]] for g in GAMEPLAY_GROUPS if g in merged]


def store_files(snapshot_dir) -> dict[str, list[dict]]:
    """store id (lower-case file stem) -> [{"source_id", "source_name", "groups"[, "alias"]}]; base first,
    then mod folders sorted by name. Load order is applied later."""
    snap = Path(snapshot_dir)
    sources = [("base", "Sea Power (base game)", snap / "base" / "ammunition")]
    mods = snap / "mods"
    if mods.is_dir():
        for d in sorted(p for p in mods.iterdir() if p.is_dir()):
            info = d / "_info.ini"
            name = mod_name(_read(info), d.name) if info.is_file() else d.name
            sources.append((d.name, name, d / "ammunition"))
    out: dict[str, list[dict]] = {}
    for sid, sname, folder in sources:
        if not folder.is_dir():
            continue
        for f in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
            if f.is_file() and f.suffix.lower() == ".ini":
                text = _read(f)
                entry = {"source_id": sid, "source_name": sname, "groups": _gameplay(text)}
                alias = alias_target(text)
                if alias:
                    entry["alias"] = alias
                out.setdefault(f.stem.lower(), []).append(entry)
    return out


def alm_usage(stations_dir) -> dict[str, int]:
    """store id -> number of station files that name it in any "store" value."""
    counts: dict[str, int] = {}
    for f in sorted(Path(stations_dir).glob("*.json")):
        names = {m.lower() for m in re.findall(r'"store"\s*:\s*"([^"]*)"', _read(f))}
        for n in names:
            counts[n] = counts.get(n, 0) + 1
    return dict(sorted(counts.items()))


def _dump(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def write_data(snapshot_dir, out_dir=None) -> None:
    snap = Path(snapshot_dir)
    out = Path(out_dir) if out_dir else DATA
    out.mkdir(parents=True, exist_ok=True)
    _dump(out / "load_order.json", load_order(snap / "usersettings.ini"))
    _dump(out / "configs.json", dict(sorted(store_files(snap).items())))
    alm = snap / "alm"
    usage = {}
    if alm.is_dir():
        for d in sorted(p for p in alm.iterdir() if (p / "stations").is_dir()):
            usage[d.name] = alm_usage(d / "stations")
    _dump(out / "alm_usage.json", usage)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) < 2 or argv[0] != "build":
        print("usage: python3 -m famref.specs_snapshot build SNAPSHOT_DIR [OUT_DIR]", file=sys.stderr)
        return 2
    write_data(argv[1], argv[2] if len(argv) > 2 else None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
