"""mirror: mirror completion of game stations (TASK_350).

A hardpoint station of the aircraft file that no stock loadout uses gets the options of its geometric mirror station when
that one is used: same weapon system, x -> -x, |dx| (of the mirror image), |dy| and |dz| <= TOL_M, both positions read the
way the game reads them (scan `unparsed_stations`), the station rotations mirror each other ((rx, ry, rz) -> (rx, -ry, -rz),
Unity's Euler order Z-X-Y) and both stations are parented alike (none, or mirror-named parts).  Each option of the mirror
station is copied with its year table, nations and dates (no stock loadouts: `loadouts` []), on the mirrored position group
when the aircraft file defines one with the mirror image of the group's positions / rotations / offset (AIM-9_r -> AIM-9_l,
Right -> Left, _R -> _L), else on the same group when that group is itself mirror-symmetric; otherwise the option is not
copied.  Pods (containers without rounds: sensor, ECM, camera, targeting and gun pods), sonobuoys and cargo
(paratrooper stores) are never copied - often one-sided by design.  The added option carries `mirrored_from` (the source
game station "k.j") and `mirror_option` (the source option id).
TASK_354: a target listed in overrides.json as kind `mirror_exclude` (a person put the addition on hold) is skipped with the
reason.  TASK_356: every target of an aircraft with an `unarmed` entry is skipped (ara_s-61t; that entry superseded the S-61T's
mirror_exclude of 1.2, which was removed).
"""
import re

import numpy as np

from . import config

TOL_M = 0.02                      # meters: mirror image tolerance (x, y, z)
ROT_TOL = 1.0                     # degrees
SKIP_TYPES = ("sonobuoy", "paratrooper")

_SWAP = {"left": "right", "right": "left", "l": "r", "r": "l", "port": "starboard", "starboard": "port",
         "lh": "rh", "rh": "lh"}


def _case(src, word):
    if src.isupper():
        return word.upper()
    if src[:1].isupper():
        return word[:1].upper() + word[1:]
    return word


def side_variants(name):
    """Mirrored spellings of a part / group name, most specific first: every side token swapped (separators _ - space),
    then the words Left / Right swapped anywhere (camel case), then a trailing L / R letter.  [] = no side word."""
    out = []
    toks = re.split(r"([_\-\s]+)", name or "")
    sw = [(_case(t, _SWAP[t.lower()]) if t.lower() in _SWAP else t) for t in toks]
    if sw != toks:
        out.append("".join(sw))
    for a, b in (("Left", "Right"), ("Right", "Left"), ("left", "right"), ("right", "left"), ("LEFT", "RIGHT"), ("RIGHT", "LEFT")):
        if a in (name or ""):
            out.append(name.replace(a, b))
    m = re.match(r"^(.*[a-z0-9])([LR])$", name or "") or re.match(r"^(.*[0-9])([lr])$", name or "")
    if m and not out:
        out.append(m.group(1) + {"L": "R", "R": "L", "l": "r", "r": "l"}[m.group(2)])
    return list(dict.fromkeys(x for x in out if x != name))


def mirror_name(name, names):
    """The mirror-side name of `name` among `names` (case-insensitive), else `name` itself (a part that spans both sides)."""
    low = {n.lower(): n for n in names}
    for v in side_variants(name):
        if v.lower() in low:
            return low[v.lower()]
    return name


def mirror_rot(r):
    return (float(r[0]), -float(r[1]), -float(r[2]))


def _ang(a, b):
    d = (float(a) - float(b) + 180.0) % 360.0 - 180.0
    return abs(d)


def rot_mirrors(r, s, tol=ROT_TOL):
    m = mirror_rot(r)
    return all(_ang(m[i], s[i]) <= tol for i in range(3))


def _group(w, name):
    return next((g for g in w["groups"] if g["name"].lower() == (name or "").lower()), None)


def group_mirrors(g_src, g_dst, tol_u=TOL_M / config.UNIT_M):
    """g_dst places the mirror image of what g_src places (positions as a set, rotations per matched position, offset)."""
    P = [np.asarray(p, float) for p in g_src["positions"]]
    Q = [np.asarray(q, float) for q in g_dst["positions"]]
    if len(P) != len(Q) or not P:
        return False
    M = np.array([-1.0, 1.0, 1.0])
    o_s = np.asarray(g_src["offset"], float) if g_src["offset"] is not None else np.zeros(3)
    o_d = np.asarray(g_dst["offset"], float) if g_dst["offset"] is not None else np.zeros(3)
    if np.abs(o_s * M - o_d).max() > tol_u:
        return False

    def rot(g, k):
        r = g["rotations"]
        return r[k] if len(r) > k else (r[-1] if r else (0.0, 0.0, 0.0))

    used = set()
    for i, p in enumerate(P):
        hit = None
        for j, q in enumerate(Q):
            if j not in used and np.abs(p * M - q).max() <= tol_u and rot_mirrors(rot(g_src, i), rot(g_dst, j)):
                hit = j
                break
        if hit is None:
            return False
        used.add(hit)
    return True


def mirror_group(w, group):
    """-> (group name to use on the mirror station, reason): the mirror-named group when the file defines it and it places the
    mirror image, else the same group when it is mirror-symmetric itself; (None, reason) when neither works."""
    if not group:
        return "", ""
    g = _group(w, group)
    if g is None:
        return None, "group %s not defined" % group
    for v in side_variants(group):
        h = _group(w, v)
        if h is not None:
            if group_mirrors(g, h):
                return h["name"], ""
            return None, "group %s is not the mirror image of %s" % (h["name"], group)
    if group_mirrors(g, g):
        return group, ""
    return None, "group %s is not mirror-symmetric and has no mirror-named twin" % group


def store_skipped(stores, ref, table):
    """A pod (container without rounds), sonobuoy or cargo store anywhere in the option's table."""
    for _, v in table:
        s = stores.get(v) if v else None
        if s is None:
            continue
        t = (s.get("type") or "").lower()
        if t in SKIP_TYPES or (t == "container" and not s.get("round")):
            return "pod" if t == "container" else t
    return ""


def container_asymmetric(stores, table, tol_u=TOL_M / config.UNIT_M):
    """A rack container in the option's table whose rounds sit asymmetrically: the game adds AttachmentPosition<i> to the station
    point WITHOUT the station rotation, so such a container does not mirror (swe_a32a swe_lp_a_strike_3 puts its second bomb
    7.2 m to the right, on the mirror station).  -> the store name or ""."""
    M = np.array([-1.0, 1.0, 1.0])
    for _, v in table:
        st = stores.get(v) if v else None
        if not st or not st.get("attachments"):
            continue
        att = [(np.asarray(a["position"], float), a["rotation"]) for a in st["attachments"]]
        used = set()
        for p, r in att:
            hit = next((j for j, (q, r2) in enumerate(att) if j not in used and np.abs(p * M - q).max() <= tol_u
                        and rot_mirrors(r, r2)), None)
            if hit is None:
                return v
            used.add(hit)
    return ""


def exclusions(aircraft, overrides=None):
    """TASK_354: overrides.json entries of kind `mirror_exclude` ({aircraft, kind, target: "k.j", reason, reviewed}): mirror
    completion targets a person put on hold -> {target: reason}."""
    if overrides is None:
        from .check import load_overrides
        overrides = load_overrides()
    out = {ov["target"]: ov.get("reason", "") or "overrides.json" for ov in overrides
           if ov.get("kind") == "mirror_exclude" and ov.get("aircraft", "") in ("*", aircraft) and ov.get("target")}
    # TASK_356: an `unarmed` aircraft gets no mirror options at all (target "*")
    for ov in overrides:
        if ov.get("kind") == "unarmed" and ov.get("aircraft", "") == aircraft:
            out["*"] = "unarmed: %s" % (ov.get("reason", "") or "overrides.json")
    return out


def complete(ac, uses, stores, overrides=None):
    """Add mirror options to `uses` in place (build._stock_usage records) -> report
    {added: [{target, source, options: [option id], skipped: [{option, reason}]}], skipped: [{target, source, reason}]}.
    Targets: unused, defined, off-center stations.  Pairing: one-to-one, nearest mirror image first (ties by station index).
    A target at the same spot as a USED station of any hardpoint system (an alternative / dummy station: F-15C 1.3 / 1.4 at
    1.2, Taifun 2.7 at 2.1, CP-140 'dummy' stations) is not a missing mirror and is skipped."""
    hp = {w["index"]: w for w in ac["weapon_systems"] if w["hardpoint"]}
    bad = {(b["system"], b["station"]) for b in ac.get("unparsed_stations", [])}
    subs = [s["name"] for s in ac.get("submodels", [])]
    rep = {"added": [], "skipped": []}
    if not uses:
        return rep
    excluded = exclusions(ac["name"], overrides)
    pos, sts = {}, {}
    for k, w in hp.items():
        for s in w["stations"]:
            pos[(k, s["index"])] = np.asarray(s["position"], float) * config.UNIT_M
            sts[(k, s["index"])] = s
    used = set(uses)
    cands = []
    for t in sorted(sts):
        s = sts[t]
        if t in used or not s["defined"] or abs(pos[t][0]) < config.CENTER_TOL_M:
            continue
        for src in sorted(used):
            if src[0] != t[0] or src not in pos:
                continue
            p, q = pos[t], pos[src]
            dx, dy, dz = abs(p[0] + q[0]), abs(p[1] - q[1]), abs(p[2] - q[2])
            if max(dx, dy, dz) <= TOL_M:
                cands.append((round(dx + dy + dz, 6), t, src))
    pairs, taken = [], set()
    for _, t, src in sorted(cands):
        if t in taken or src in taken:
            continue
        taken.update((t, src))
        pairs.append((t, src))
    for t, src in sorted(pairs):
        k, j = t
        i = src[1]
        w = hp[k]
        s, s2 = sts[t], sts[src]
        label_t, label_s = "%d.%d" % t, "%d.%d" % src
        why = ""
        dup = sorted(u for u in used if u != t and np.abs(pos[u] - pos[t]).max() <= TOL_M)
        if label_t in excluded or "*" in excluded:
            why = "excluded by overrides.json: %s" % excluded.get(label_t, excluded.get("*"))
        elif dup:
            why = "alternative station at the same spot as used %s (not a missing mirror)" % ", ".join("%d.%d" % u for u in dup)
        elif t in bad or src in bad:
            why = "station position not readable by the game (%s)" % (label_t if t in bad else label_s)
        elif not rot_mirrors(s2["rotation"], s["rotation"]):
            why = "station rotations do not mirror (%s %s vs %s %s)" % (label_s, list(s2["rotation"]), label_t, list(s["rotation"]))
        elif bool(s.get("parent")) != bool(s2.get("parent")) or (
                s.get("parent") and mirror_name(s2["parent"], subs) != s["parent"] and s2["parent"] != s["parent"]):
            why = "stations parented differently (%s: %r, %s: %r)" % (label_s, s2.get("parent", ""), label_t, s.get("parent", ""))
        if why:
            rep["skipped"].append({"target": label_t, "source": label_s, "reason": why})
            continue
        done, skipped = [], []
        for (ref, group), u in sorted(uses[src].items(), key=lambda x: (x[0][0].lower(), x[0][1].lower())):
            sid = "%d.%d:%s%s" % (k, i, ref, "|" + group if group else "")
            kind = store_skipped(stores, ref, u["table"])
            if kind:
                skipped.append({"option": sid, "reason": "%s store (often one-sided by design)" % kind})
                continue
            asym = container_asymmetric(stores, u["table"])
            if asym:
                skipped.append({"option": sid, "reason": "container %s places its rounds asymmetrically (attachments are not "
                                                          "rotated with the station)" % asym})
                continue
            g2, gwhy = mirror_group(w, group)
            if g2 is None:
                skipped.append({"option": sid, "reason": gwhy})
                continue
            key = (ref, g2)
            if key in uses.get(t, {}):
                continue
            uses.setdefault(t, {})[key] = {"loadouts": [], "dates": list(u["dates"]), "nations": set(u["nations"]),
                                          "all_nations": u["all_nations"], "table": list(u["table"]),
                                          "mirrored_from": label_s, "mirror_option": sid}
            if u.get("substituted_from"):
                uses[t][key].update(substituted_from=list(u["substituted_from"]), substitute_layer=u["substitute_layer"])
            done.append("%d.%d:%s%s" % (k, j, ref, "|" + g2 if g2 else ""))
        if done:
            rep["added"].append({"target": label_t, "source": label_s, "options": done, "skipped": skipped})
        elif skipped:
            rep["skipped"].append({"target": label_t, "source": label_s,
                                   "reason": "; ".join("%s: %s" % (x["option"], x["reason"]) for x in skipped)})
    return rep


# ---------------------------------------------------------------- sheet-level helpers (check, parts, contacts, layout)
def mirrored_options(sheet_or_stations):
    """{(station id, option id): (station id, option id) of its source} for the options mirror completion added."""
    stations = sheet_or_stations["stations"] if isinstance(sheet_or_stations, dict) else sheet_or_stations
    where = {o["id"]: (st["id"], o["id"]) for st in stations for o in st["options"][1:]}
    out = {}
    for st in stations:
        for o in st["options"][1:]:
            src = o.get("mirror_option")
            if src and src in where:
                out[(st["id"], o["id"])] = where[src]
    return out


def option_mirror(sheet):
    """(station id, option id) -> its mirror image on the pair station: the option mirror completion made from it (or its
    source), else the pair station's option with the same value, else with the same store and count (plugin Rules.Mirror)."""
    by_id = {st["id"]: st for st in sheet["stations"]}
    added = mirrored_options(sheet)
    rev = {v: k for k, v in added.items()}
    out = {}
    for st in sheet["stations"]:
        pair = by_id.get(st.get("pair") or "")
        for o in st["options"][1:]:
            k = (st["id"], o["id"])
            if k in added:
                out[k] = added[k]
                continue
            if k in rev:
                out[k] = rev[k]
                continue
            if pair is None:
                continue
            m = next((x for x in pair["options"][1:] if x["value"] == o["value"]), None)
            if m is None:
                part = o["value"].split("|")[0]
                m = next((x for x in pair["options"][1:] if x["value"].split("|")[0] == part and x["count"] == o["count"]), None)
            if m is not None:
                out[k] = (pair["id"], m["id"])
    return out


def stock_mirror_pairs(sheet):
    """Mirror images of the option pairs stock presets carry together, where one side is an option mirror completion added:
    {frozenset({(station, option), (station, option)})}.  Stock is the baseline: the mirror image of a stock combination is the
    same arrangement on the other side (F/A-18D AirToAir: AIM-9 x2 on the right composite rack -> the left one)."""
    added = mirrored_options(sheet)
    if not added:
        return set()
    mir = option_mirror(sheet)
    out = set()
    for pr in sheet.get("presets", []):
        picks = [(p["station"], p["option"]) for p in pr["picks"]]
        img = [mir.get(k) for k in picks]
        for i in range(len(img)):
            for j in range(i + 1, len(img)):
                a, b = img[i], img[j]
                if a and b and a != b and (a in added or b in added):
                    out.add(frozenset((a, b)))
    return out


def mirror_hide(hide, names):
    """A stock loadout's hide list seen from the other side: every side-specific part swapped for its mirror-named twin."""
    return sorted({mirror_name(p, names) for p in hide}, key=str.lower)
