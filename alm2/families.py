"""families: weapon families and their versions (TASK_31 item 11, FORMAT.md 3b).

A family is a set of stores that are versions of one weapon, so that a mount that stock loads with one of
them may take any other (same mount, same position group, same count - no new weapon types, no new mounts):

  1. designation: weapon stores (missile, bomb, torpedo, air depth charge, aerial rocket) whose file name,
     after the nation / mod prefix, starts with the same designation `<letters>-<number>[-<number>]` in its
     first token (a first token without a number - rockeye, stingray_mod0, samp_t25 - gives no designation)
     (usn_aim-7e2, usn_aim-7m -> aim-7; usn_mk-82, usn_mk-82_snakeye -> mk-82; wp_fab-500_m54 -> fab-500;
     pla_type-3-250 -> type-3-250).  A leading token that is an aircraft name of the same prefix is skipped
     (sov_il102_fab250 -> fab-250); a pure weight token right after the designation is kept (ls-6_250).
  2. DateBased_ tables: stores that share a `DateBased_<Name>` table on ANY aircraft of the enabled layers are
     one family - but a table never joins two different designations (AIM-7 -> AIM-120, AGM-65 -> AGM-84,
     Mk 82 -> GBU-12 tables are successions of different weapons; joining them would put new weapon types on
     mounts); a table does join br-250 / brp-250 (same number, one letter group extends the other).  A store without a designation joins the family of the designation it shares tables with when
     that is exactly one designation (or other stores without designation).
Only stores of the same [General] Type are joined.  The universe is every store an aircraft can carry: every
stock loadout value and every entry of every DateBased_ table (scan records them all).

Version years follow the IOC rules (dates.Dates: base-game dates win)."""
import re

from .dates import Dates

WEAPON_TYPES = ("missile", "bomb", "torpedo", "airdepthcharge", "aerialrocket")
BOMB_TYPES = ("bomb", "airdepthcharge")
_DESIG = re.compile(r"^([a-z]+)-?(\d+)(?:-(\d+))?")


def designation(name, type_, aircraft_names=()):
    """Designation key of a weapon store file name, or "" (not a weapon type / no designation)."""
    if type_ not in WEAPON_TYPES:
        return ""
    low = name.lower()
    pre, rest = (low.split("_", 1) + [""])[:2] if "_" in low else ("", low)
    tokens = rest.split("_")
    i = 0
    # skip leading tokens that, with the prefix, name an aircraft (sov_il102_fab250: il102 is the carrier)
    acc = pre
    while i < len(tokens) - 1 and (acc + "_" + tokens[i]) in aircraft_names:
        acc += "_" + tokens[i]
        i += 1
    m = _DESIG.match(tokens[i]) if i < len(tokens) else None
    if not m:
        return ""                                           # the first token names the weapon: no designation
    key = "%s-%s" % (m.group(1), m.group(2)) + ("-%s" % m.group(3) if m.group(3) else "")
    if m.end() == len(tokens[i]) and i + 1 < len(tokens) and tokens[i + 1].isdigit() and len(tokens[i + 1]) >= 3:
        key += "-" + tokens[i + 1]                          # ls-6_250: the weight class belongs to the designation
    return key


def same_weapon(a, b):
    """Two designations that a DateBased_ table may join: equal, or the same number with one letter group
    extending the other (Spanish br-250 / brp-250 / brps-250, bme-330 / bmep-330: retarded versions)."""
    if a == b:
        return True
    ma, mb = re.match(r"([a-z]+)-(.*)", a), re.match(r"([a-z]+)-(.*)", b)
    if not ma or not mb or ma.group(2) != mb.group(2):
        return False
    la, lb = ma.group(1), mb.group(1)
    return la.startswith(lb) or lb.startswith(la)


def version_label(name):
    """Display label of a version: the file name without its prefix, upper case (usn_aim-7e2 -> AIM-7E2)."""
    low = name.lower()
    rest = low.split("_", 1)[1] if "_" in low else low
    return rest.upper()


class _UF:
    def __init__(self):
        self.p = {}

    def find(self, x):
        p = self.p
        p.setdefault(x, x)
        while p[x] != x:
            p[x] = p[p[x]]
            x = p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            if rb < ra:
                ra, rb = rb, ra
            self.p[rb] = ra


def alm_versions(path=None):
    """alm2/data/alm_versions.json -> {stock store: [ALM store, ...]}: stores ALM makes (ALM2/additions) offered as versions of the
    stock store's family on every station that carries it (2026-12-15, PLAB-250-120 / PLAB-50 beside PLAB-100)."""
    import json
    import os
    path = path or os.path.join(os.path.dirname(__file__), "data", "alm_versions.json")
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return {k.lower(): [x.lower() for x in v] for k, v in json.load(fh).items() if not k.startswith("_")}


def alm_versions_not_on(path=None):
    """{ALM store: {aircraft, ...}} where alm_versions.json says that version is not offered (value {store: {"not_on": [...]}})."""
    import json
    import os
    path = path or os.path.join(os.path.dirname(__file__), "data", "alm_versions.json")
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        d = json.load(fh)
    return {x.lower(): {a.lower() for a in (e or {}).get("not_on", [])} for k, v in d.items() if not k.startswith("_") and isinstance(v, dict)
            for x, e in v.items()}


def build_families(aircraft, stores, dates=None):
    """-> {"families": {family id: {...}}, "of": {store: family id}, "rejected": [...]}.
    Family id = designation key, or the store name for a store without designation that joined nothing."""
    dates = dates or Dates(stores=stores)
    names = {a["name"] for a in aircraft}
    carried = set()
    from .substitute import substitute_for, outdated_for
    for ac in aircraft:
        for lo in ac["loadouts"]:
            for e in lo["systems"]:
                for st in e["stations"]:
                    for _, a in st["alternatives"]:
                        if a and outdated_for(a, stores) and not st.get("ref", "").startswith("DateBased_"):
                            carried.add(outdated_for(a, stores)["substitute"])        # outdated mods: the straight replacement
                        elif a and stores.get(a.lower()):
                            carried.add(a.lower())
                        elif a and not st["ref"].startswith("DateBased_") and substitute_for(a, stores):
                            s = substitute_for(a, stores)["substitute"]                # TASK_354: what ALM loads instead
                            carried.add(outdated_for(s, stores)["substitute"] if outdated_for(s, stores) else s)
        for d in ac["datebased"]:
            for _, a in d["alternatives"]:
                if a and a.lower() != "none" and stores.get(a.lower()):
                    carried.add(a.lower())
    extra = {x: k for k, xs in alm_versions().items() if k in carried for x in xs
             if stores.get(x) and stores[x]["type"] == stores[k]["type"]}
    carried |= set(extra)                                   # ALM's own stores as versions of a stock family (alm_versions.json)
    typ = {n: stores[n]["type"] for n in carried}
    desig = {n: designation(n, typ[n], names) for n in carried}
    uf = _UF()
    by_key = {}
    for n in sorted(carried):
        uf.find(n)
        if desig[n]:
            by_key.setdefault((desig[n], typ[n]), []).append(n)
    for (_, _), members in by_key.items():
        for m in members[1:]:
            uf.union(members[0], m)
    for x, k in sorted(extra.items()):
        uf.union(k, x)
    # DateBased tables: pairs of stores of one type in one table
    links, rejected = {}, []
    for ac in aircraft:
        for d in ac["datebased"]:
            st = sorted({a.lower() for _, a in d["alternatives"] if a and a.lower() in carried})
            for i, a in enumerate(st):
                for b in st[i + 1:]:
                    if typ[a] != typ[b]:
                        continue
                    links.setdefault((a, b), []).append("%s:%s" % (ac["name"], d["name"]))
    keyless_targets = {}
    for (a, b), where in sorted(links.items()):
        da, db = desig[a], desig[b]
        if da and db:
            if same_weapon(da, db):
                uf.union(a, b)
            else:
                rejected.append({"a": a, "b": b, "a_designation": da, "b_designation": db, "tables": where[:3],
                                 "reason": "different designations"})
        elif not da and not db:
            uf.union(a, b)
        else:
            free, keyed = (a, b) if not da else (b, a)
            keyless_targets.setdefault(free, set()).add((desig[keyed], keyed, tuple(where[:3])))
    for free, tg in sorted(keyless_targets.items()):
        keys = {k for k, _, _ in tg}
        if len({uf.find(n) for _, n, _ in tg}) == 1:
            uf.union(free, sorted(tg)[0][1])
        else:
            rejected.append({"a": free, "b": ",".join(sorted(keys)), "a_designation": "", "b_designation": ",".join(sorted(keys)),
                             "tables": sorted({w for _, _, ws in tg for w in ws})[:3],
                             "reason": "store without designation shares tables with several designations"})
    groups = {}
    for n in sorted(carried):
        groups.setdefault(uf.find(n), []).append(n)
    fams, of = {}, {}
    for root, members in groups.items():
        keys = sorted({desig[m] for m in members if desig[m]})
        fid = keys[0] if keys else root
        if keys and sum(1 for (k, _) in by_key if k == keys[0]) > 1:
            fid += ":" + typ[members[0]]                    # the same designation exists for two store types
        while fid in fams:
            fid += "+"
        vers = []
        for m in members:
            y, src = dates.year(m)
            s = stores[m]
            rnd = stores.get(s["round"]) if s.get("round") else None
            n_att = len(s["attachments"]) if rnd else 0
            vers.append({"store": m, "label": version_label(m), "type": s["type"], "year": y, "year_source": src,
                         "unit_mass_kg": round(s["mass"] + (n_att * rnd["mass"] if rnd else 0.0), 1),
                         "layer": s["layer"]})
        vers.sort(key=lambda v: (v["year"], v["label"], v["store"]))
        tables = sorted({w for (a, b), ws in links.items() if a in members and b in members for w in ws})
        fams[fid] = {"id": fid, "designation": keys[0] if keys else "", "type": typ[members[0]],
                     "versions": vers, "tables": tables}
        for m in members:
            of[m] = fid
    return {"families": fams, "of": of, "rejected": rejected}
