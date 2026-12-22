"""Writes ALM's sonobuoy store files and in-game names from store_plan.py.

python3 gen_stores.py <ammunition dir> <names file> <game_buoys.json> [life_settings.json] [--dry]
Existing files: values patched (IOC/FOC always; life, mass, depth, sonar where the plan sets them); comments rewritten
unless keep_file. New files: written from the plan, inheriting what the plan leaves unset from the alias base.
Prints one line per store and a list of what is still pending (lives without a source).
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from store_plan import STORES, ADD  # noqa: E402

RULE = ("# Dates (Brikan 2026-12-11): IOCDate = introduction to service (first delivery); FOCDate = IOC + 2 years unless "
        "a source gives the full-operation year.\n# Life = combat-mode runtime: the shortest selectable setting (Brikan "
        "2026-12-11). Values marked est. or unsourced have no source.\n")


def ft(m):
    return int(round(m * 3.28084))


def fmt(v):
    return ("%g" % v) if isinstance(v, float) else str(v)


def life_lookup(tag, life):
    """Shortest combat life in hours for 'L:<variant>' from life_settings.json, else None."""
    want = tag[2:].replace("AN/", "").upper()
    for v in (life or {}).get("variants", []):
        name = str(v.get("variant") or "").replace("AN/", "").upper()
        if name.split(" ")[0] != want:
            continue
        modes = v.get("modes") or {}
        for k in ("continuous_transmit_h", "continuous_h", "transmitting_h", "operating_h", "operating_h_max"):
            if modes.get(k):
                return float(modes[k]), "%s %g h (%s)" % (k.split("_")[0], modes[k], v.get("url") or "")
        s = [x for x in (v.get("settings_h") or []) if isinstance(x, (int, float)) and x > 0]
        if s:
            return float(min(s)), ("settings %s h: the shortest (%s)" % ("/".join(fmt(x) for x in s), v.get("url") or "")
                                   if len(s) > 1 else "%g h (%s)" % (s[0], v.get("url") or ""))
    return None


def read_ini(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def parse_keys(text):
    sec, out = None, {}
    for line in text.splitlines():
        m = re.match(r"\s*\[(.+?)\]", line)
        if m:
            sec = m.group(1)
            continue
        m = re.match(r"\s*([A-Za-z0-9_]+)\s*=\s*([^/\r\n]*?)\s*(//\s*(.*))?$", line)
        if m and sec and not line.lstrip().startswith("#"):
            out[(sec, m.group(1))] = (m.group(2).strip(), (m.group(4) or "").strip())
    return out


def build(e, base_info, life, existing):
    """Returns (file text, report dict)."""
    rep = {"id": e["id"], "name": e["name"], "pending": []}
    keys = parse_keys(existing) if existing else {}
    ioc = e.get("ioc")
    if ioc is None:
        b = base_info.get(e.get("base") or "", {})
        ioc = b.get("ioc") or b.get("foc") or 0
        if not ioc:
            old = keys.get(("General", "IOCDate"), ("0", ""))[0]
            ioc = int(old) if old.isdigit() and int(old) else int(keys.get(("General", "FOCDate"), ("0", ""))[0] or 0)
    foc = e.get("foc") or ((ioc + 2) if ioc else 0)
    foc_note = e.get("foc_note") or ("IOC + 2 years: no source gives the full-operation year" if ioc else "")
    vals = {}                                           # (section, key) -> (value, comment)
    lf = e.get("life")
    if isinstance(lf, str) and lf.startswith("L:"):
        got = life_lookup(lf, life)
        if got:
            vals[("General", "LifeTime")] = (str(int(round(got[0] * 60)) * 60), "%s" % got[1])
        else:
            rep["pending"].append("life " + lf[2:])
    elif isinstance(lf, (int, float)):
        vals[("General", "LifeTime")] = (str(int(round(lf * 60)) * 60), e.get("life_note") or "")
    if e.get("mass") is not None:
        vals[("General", "Mass")] = (fmt(e["mass"]), e.get("mass_note") or "in kg")
        ap = round(e["mass"] * 1.25, 3)
        vals[("General", "AmmoPoints")] = (fmt(ap), "mass x 1.25, as the base game's buoys")
    vals[("General", "IOCDate")] = (str(ioc), e.get("ioc_note") or "")
    vals[("General", "FOCDate")] = (str(foc), foc_note)
    if e.get("sonar"):
        vals[("OnBoardSystems", "Sonar")] = (e["sonar"], "")
    if e.get("depth") is not None:
        vals[("OnBoardSystems", "SonarDepth")] = (str(ft(e["depth"])), "in feet, as the game reads it: %g m (%s)" % (
            e["depth"], e.get("depth_note") or ""))
    merged = dict(keys)
    merged.update(vals)
    rep.update(ioc=ioc, foc=foc, life=merged.get(("General", "LifeTime"), ("inherit", ""))[0],
               mass=merged.get(("General", "Mass"), ("inherit", ""))[0],
               depth_ft=merged.get(("OnBoardSystems", "SonarDepth"), ("inherit", ""))[0])
    if e.get("keep_file") and existing:
        lines = existing.splitlines()
        out, done, sec = [], set(), None
        for line in lines:
            m = re.match(r"\s*\[(.+?)\]", line)
            if m:
                if sec:                                    # flush keys of the previous section that were not present
                    for (s, k), (v, c) in vals.items():
                        if s == sec and (s, k) not in done:
                            out.append("%s=%s%s" % (k, v, ("    // " + c) if c else ""))
                            done.add((s, k))
                sec = m.group(1)
                out.append(line)
                continue
            m = re.match(r"\s*([A-Za-z0-9_]+)\s*=", line)
            if m and sec and (sec, m.group(1)) in vals and not line.lstrip().startswith("#"):
                v, c = vals[(sec, m.group(1))]
                out.append("%s=%s%s" % (m.group(1), v, ("    // " + c) if c else ""))
                done.add((sec, m.group(1)))
                continue
            out.append(line)
        if sec:
            for (s, k), (v, c) in vals.items():
                if s == sec and (s, k) not in done:
                    out.append("%s=%s%s" % (k, v, ("    // " + c) if c else ""))
                    done.add((s, k))
        for (s, k), (v, c) in vals.items():           # a section the file did not have
            if (s, k) not in done:
                if not any(l.strip() == "[%s]" % s for l in out):
                    out.append("[%s]" % s)
                out.append("%s=%s%s" % (k, v, ("    // " + c) if c else ""))
        text = "\n".join(out)
        if RULE.splitlines()[0] not in text:
            first = text.find("[General]")
            text = text[:first] + RULE + text[first:]
        return text.rstrip("\n") + "\n", rep
    alias = re.search(r"#!alias\s+(\S+)", existing).group(1) if existing else "ammunition/%s.ini" % e["base"]
    head = "#!alias %s\n# Aircraft Loadout Manager: %s%s, on %s.\n" % (
        alias, e["name"], (" (%s)" % e["nick"]) if e.get("nick") else "",
        "the file of %s" % alias.split("/")[-1][:-4])
    if e.get("replaces"):
        head += "# ALM's own copy: it replaces %s in the Custom editor; stock premade loadouts keep loading the original.\n" % (
            ", ".join(e["replaces"]))
    if e.get("status") in ("lead", "unsourced", "test"):
        head += "# Status: %s.\n" % {"lead": "lead (not fully sourced)", "unsourced": "year unsourced",
                                      "test": "test date (never past testing)"}[e["status"]]
    body = {"General": [], "OnBoardSystems": []}
    for (s, k), (v, c) in merged.items():
        body.setdefault(s, []).append((k, v, c))
    order = {"LifeTime": 0, "Mass": 1, "AmmoPoints": 2, "IOCDate": 3, "FOCDate": 4, "Sonar": 0, "SonarDepth": 1}
    text = head + RULE
    for s in ("General", "OnBoardSystems"):
        items = sorted(body.get(s, []), key=lambda x: (order.get(x[0], 9), x[0]))
        if items:
            text += "[%s]\n" % s
            for k, v, c in items:
                text += "%s=%s%s\n" % (k, v, ("    // " + c) if c else "")
    return text, rep


def names(path, dry):
    with open(path, encoding="utf-8", newline="") as f:
        raw = f.read()
    lines = raw.split("\r\n")
    idx = {l.split("=", 1)[0]: i for i, l in enumerate(lines) if "=" in l}
    changed = []
    for e in STORES:
        kind = e["t"]
        if e.get("keep_desc") and e["id"] in idx:
            i = idx[e["id"]]
            parts = lines[i].split("=", 1)[1].split(",", 3)
            if parts[0] != e["name"]:
                parts[0] = e["name"]
                lines[i] = "%s=%s" % (e["id"], ",".join(parts))
                changed.append(e["id"])
            continue
        if e.get("keep_desc"):
            continue
        line = "%s=%s,%s,%s,%s%s" % (e["id"], e["name"], e.get("nick") or "", kind, e["desc"], ADD)
        if "," in e["desc"]:
            pass                                          # the description is the last field: commas inside are kept
        if e["id"] in idx:
            if lines[idx[e["id"]]] != line:
                lines[idx[e["id"]]] = line
                changed.append(e["id"])
        else:
            while lines and lines[-1] == "":
                lines.pop()
            lines.append(line)
            idx[e["id"]] = len(lines) - 1
            changed.append(e["id"])
    out = "\r\n".join(lines).rstrip("\r\n") + "\r\n"
    if not dry:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(out)
    return changed


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    dry = "--dry" in sys.argv
    ammo, namesf, gbj = a[0], a[1], a[2]
    life = json.load(open(a[3])) if len(a) > 3 and os.path.exists(a[3]) else None
    base_info = {k: {"ioc": v.get("ioc") or 0, "foc": v.get("foc") or 0} for k, v in json.load(open(gbj)).items()}
    pending, written = [], 0
    for e in STORES:
        p = os.path.join(ammo, e["id"] + ".ini")
        existing = read_ini(p) if os.path.exists(p) else None
        if e.get("keep_file") and not existing:
            print("MISSING keep_file", e["id"])
            continue
        text, rep = build(e, base_info, life, existing)
        if not dry:
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
        written += 1
        print("%-16s %-14s IOC %-4s FOC %-4s life %-6s mass %-6s depth_ft %s%s" % (
            rep["id"], rep["name"], rep["ioc"], rep["foc"], rep["life"], rep["mass"], rep["depth_ft"],
            ("  PENDING " + ", ".join(rep["pending"])) if rep["pending"] else ""))
        pending += [(rep["id"], x) for x in rep["pending"]]
    ch = names(namesf, dry)
    print("files:", written, "| names changed or added:", len(ch), "| pending:", len(pending))


if __name__ == "__main__":
    main()
