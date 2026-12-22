"""Writes alm2/data/reference/shared_airframes.json: what the sheets of one airframe can lend each other (2.0.5, Brikan
2026-12-20: the settings page's "Weapons of every operator" - an Iranian and a US F-14A can use the weapons available to both).

Two sheets are the same airframe when their ids are equal after the operator prefix (iriaf_f-14a / usn_f-14a). For each such
pair A <- B, a version B offers to its own operators on a station family that A has too (same station id at the same place on the
airframe, within 0.3 m; same family name without its "~year") and that A does not offer its own operators is listed for A, marked with B's operator nations
(the Nation values of the game's aircraft/<id>_squadrons.ini) that are not A's. refdata.apply adds it as a version "only" for
those nations: hidden and refused while the nation rules are on, offered when the player turns them off. Operators the two
sheets share lend nothing (it would change what that nation is offered with the rules on).

Reads the built sheets (build/stations) and is stable on its own output: a version a sheet only holds for another sheet's
operators is not its own and is not lent on.     python tools/shared_airframes.py [stations folder]"""
import collections, glob, json, os, re, sys
sys.path.insert(0, ".")
from alm2 import config, layers

OUT = os.path.join(config.PKG, "data", "reference", "shared_airframes.json")


def designation(name):
    return name.split("_", 1)[1] if "_" in name else name


def base(fid):
    return fid.split("~")[0]


def same_place(p, q):
    return not p or not q or all(abs(a - b) <= 0.3 for a, b in zip(p, q))


def nations_of(L, name):
    path, _ = L.find("aircraft/%s_squadrons.ini" % name)
    if not path:
        return []
    out = []
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        for line in fh:
            m = re.match(r"\s*Nation\s*=\s*([^#;/\s]+)", line)
            if m and m.group(1) not in out:
                out.append(m.group(1))
    return out


def own_versions(f, nations):
    """{store: {nation: year}} of the versions a station family offers the sheet's own operators (year 0 = no year of its own)."""
    vn = {x["store"]: x for x in f.get("version_nations", [])}
    low = {n.lower() for n in nations}
    out = {}
    for s in f["versions"]:
        x = vn.get(s)
        d = {n["nation"].lower(): n["year"] for n in x["nations"]} if x else {}
        if x and x["only"] and not (set(d) & low):
            continue                                          # held for another sheet's operators only
        out[s] = {n: d.get(n.lower(), 0) for n in nations}
    return out


def main(folder):
    L = layers.open_layers()
    sheets = {}
    for p in sorted(glob.glob(os.path.join(folder, "*.json"))):
        with open(p, encoding="utf-8") as fh:
            s = json.load(fh)
        sheets[s["aircraft"]] = s
    groups = collections.defaultdict(list)
    for a in sheets:
        groups[designation(a)].append(a)
    nat = {a: nations_of(L, a) for g in groups.values() if len(g) > 1 for a in g}
    out, rows, no_nation = {}, 0, []
    for des, members in sorted(groups.items()):
        if len(members) < 2:
            continue
        for a in sorted(members):
            mine = {}
            for st in sheets[a]["stations"]:
                for f in st["families"]:
                    mine[(st["id"], base(f["family"]))] = (f["family"], own_versions(f, nat[a]), st.get("pos_m"))
            lows = {n.lower() for n in nat[a]}
            acc = {}                                          # (family id, store) -> {"nations": {}, "stations": [], "from": []}
            for b in sorted(members):
                if b == a:
                    continue
                if not nat[b]:
                    if b not in no_nation:
                        no_nation.append(b)
                    continue
                lend = [n for n in nat[b] if n.lower() not in lows]
                if not lend:
                    continue
                for st in sheets[b]["stations"]:
                    for f in st["families"]:
                        hit = mine.get((st["id"], base(f["family"])))
                        if not hit or not same_place(hit[2], st.get("pos_m")):
                            continue
                        fid, have = hit[0], hit[1]
                        for s, years in own_versions(f, nat[b]).items():
                            if s in have:
                                continue
                            r = acc.setdefault((fid, s), {"nations": {}, "stations": [], "from": []})
                            for n in lend:
                                y = years.get(n, 0)
                                r["nations"][n] = min(r["nations"].get(n, y), y)
                            if st["id"] not in r["stations"]:
                                r["stations"].append(st["id"])
                            if b not in r["from"]:
                                r["from"].append(b)
            for (fid, s), r in sorted(acc.items()):
                out.setdefault(a, {}).setdefault(fid, []).append({"store": s, "nations": dict(sorted(r["nations"].items())),
                                                                  "stations": sorted(r["stations"]), "from": r["from"]})
                rows += len(r["stations"])
    doc = {"_doc": "Made by tools/shared_airframes.py (see its text): versions the sheets of one airframe lend each other, added by "
                   "refdata.apply as versions only for the lending sheet's operator nations. aircraft -> its station family id -> "
                   "[{store, nations {game nation: first year or 0}, stations, from [lending sheets]}].",
           "aircraft": out}
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    print("%d airframes shared by %d sheets; %d sheets borrow, %d station rows; sheets without a squadrons file (lend nothing): %s"
          % (sum(1 for g in groups.values() if len(g) > 1), len(nat), len(out), rows, ", ".join(no_nation) or "none"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join("build", "stations"))
