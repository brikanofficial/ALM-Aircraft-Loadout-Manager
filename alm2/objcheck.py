"""objcheck (TASK_376): face orientation of the Wavefront .obj meshes ALM ships, checked the way Sea Power renders them.

How the game builds an .obj (Assembly-CSharp, Dummiesman.OBJLoader via ResourceLoader): vertices, normals and the corner order
of every face are kept as written (a path with the ",CORRECT_OBJ_ORIENTATION" flag mirrors x of v / vn AND reverses every face,
which leaves everything below unchanged).  Unity draws the side of a triangle (a, b, c) toward which cross(b - a, c - a) points
(clockwise on screen in its left-handed space) and culls the other side.  So a face is right when that geometric normal points
out of the part:
  * it agrees with the face's vertex normals (vn, the shading normals), and
  * a closed shell has a positive signed volume  sum(a . (b x c)) / 6.
Base-game meshes (resources.assets, read with UnityPy as stored: positions, normals, triangle order) all pass both tests
(TASK_376: usn_ter, usn_mer, usn_bru-55, usn_mk-82, wp_fab-250, usn_lau-10a, usaf_lau-7a, jasdf_pylons, wp_adapters).

Per object / LOD ('o' / 'g' block):  OK        >= 99 % of the face area (faces with a clear normal signal) agrees with vn and no
                                                closed shell has a negative volume;
                                     INVERTED  >= 99 % disagrees, or vn agree but every closed shell is negative (normals made
                                                from the reversed winding);
                                     MIXED     anything in between;   UNKNOWN  no normals and no closed shell.
Closed = every edge of the shell has exactly two faces running it in opposite directions (a consistently oriented closed
surface - two triangles laid back to back on the same three corners are not); flat closed shells carry no volume sign.
Also counted: corners whose vn is zero length (they shade black in game).

python3 -m alm2.objcheck            every mesh ALM ships (payload/meshes.json), one line per object / LOD; exit 1 if any is not OK
python3 -m alm2.objcheck FILE...    those files
python3 -m alm2.objcheck --fix FILE...   re-orients the faces in place (see fix_text) and prints before / after
"""
import os
import sys

import numpy as np

AGREE_OK = 0.99     # area share for OK / INVERTED
CLEAR_COS = 0.05    # |cos(geometric normal, vn sum)| below this: no clear signal (face follows the object's majority when fixed)
WELD = 1e-7         # corner positions welded on this grid (the files carry 7 decimals) to find shells
FLAT = 1e-4         # a closed shell with |volume| < FLAT * area^1.5 is flat (two faces back to back): no volume sign


def read(lines):
    """-> (V, VN, objects); objects = [[name, [face, ...]]] in file order, face = (v idx, vn idx, line index) with 0-based
    indices, -1 = none.  Faces before any 'o' / 'g' go to "default"."""
    V, VN, nvt, objects, cur = [], [], 0, [], None
    for li, line in enumerate(lines):
        s = line.strip()
        if not s or s[0] == "#":
            continue
        tag, _, rest = s.partition(" ")
        if tag == "v":
            a = rest.split()
            V.append((float(a[0]), float(a[1]), float(a[2])))
        elif tag == "vn":
            a = rest.split()
            VN.append((float(a[0]), float(a[1]), float(a[2])))
        elif tag == "vt":
            nvt += 1
        elif tag in ("o", "g"):
            cur = [rest.strip() or "default", []]
            objects.append(cur)
        elif tag == "f":
            if cur is None:
                cur = ["default", []]
                objects.append(cur)
            vi, ni = [], []
            for tok in rest.split():
                p = tok.split("/")
                i = int(p[0])
                vi.append(i - 1 if i > 0 else len(V) + i)
                if len(p) > 2 and p[2]:
                    j = int(p[2])
                    ni.append(j - 1 if j > 0 else len(VN) + j)
                else:
                    ni.append(-1)
            cur[1].append((vi, ni, li))
    return np.asarray(V, float).reshape(-1, 3), np.asarray(VN, float).reshape(-1, 3), [o for o in objects if o[1]]


def corner_triples(n):
    """Corner triples of an n-gon in the order Dummiesman.OBJObjectBuilder.PushFace emits them (no flag)."""
    if n == 3:
        return [(0, 1, 2)]
    if n == 4:
        return [(0, 1, 2), (2, 3, 0)]
    return [(0, k - 1, k) for k in range(n - 1, 1, -1)]


def _face_arrays(V, VN, faces):
    """Per face: geometric normal (Newell, = the sum of its triangles' cross products), area, vn sum, cos between them."""
    g = np.zeros((len(faces), 3)); ns = np.zeros((len(faces), 3)); tris = []
    for k, (vi, ni, _) in enumerate(faces):
        P = V[vi]
        for a, b, c in corner_triples(len(vi)):
            g[k] += np.cross(P[b] - P[a], P[c] - P[a])
            tris.append((vi[a], vi[b], vi[c], k))
        if len(VN):
            for j in ni:
                if j >= 0:
                    ns[k] += VN[j]
    gl = np.linalg.norm(g, axis=1); nl = np.linalg.norm(ns, axis=1)
    cos = np.where((gl > 0) & (nl > 1e-9), np.einsum("ij,ij->i", g, ns) / np.maximum(gl * nl, 1e-300), 0.0)
    return g, 0.5 * gl, nl, cos, np.asarray(tris, np.int64).reshape(-1, 4)


def _shells(V, tris):
    """Edge-connected shells over welded positions: -> list of (triangle index array, closed: every edge has two faces
    running it in opposite directions)."""
    if not len(tris):
        return []
    key = np.round(V / WELD).astype(np.int64)
    _, wid = np.unique(key, axis=0, return_inverse=True)
    wid = np.asarray(wid).reshape(-1)
    t = wid[tris[:, :3]]
    nt = len(t)
    d = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])        # directed edges
    e = np.sort(d, axis=1)
    owner = np.repeat(np.arange(nt)[None, :], 3, axis=0).reshape(-1)
    m = int(wid.max()) + 1
    ek = e[:, 0] * m + e[:, 1]
    uniq, inv, cnt = np.unique(ek, return_inverse=True, return_counts=True)
    fwd = np.zeros(len(uniq), np.int64)
    np.add.at(fwd, inv, (d[:, 0] < d[:, 1]).astype(np.int64))           # an oriented closed edge: once each way
    parent = np.arange(nt)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    first = {}
    for idx in np.argsort(inv, kind="stable"):
        u = inv[idx]
        if u in first:
            ra, rb = find(first[u]), find(owner[idx])
            if ra != rb:
                parent[rb] = ra
        else:
            first[u] = owner[idx]
    roots = np.array([find(i) for i in range(nt)])
    open_tri = np.zeros(nt, bool)
    np.logical_or.at(open_tri, owner, (cnt[inv] != 2) | (fwd[inv] != 1))
    return [(np.flatnonzero(roots == r), not open_tri[roots == r].any()) for r in np.unique(roots)]


def check_object(V, VN, faces):
    g, area, nl, cos, tris = _face_arrays(V, VN, faces)
    clear = (np.abs(cos) >= CLEAR_COS) & (area > 0)
    tot = area[clear].sum()
    agree = float(area[clear & (cos > 0)].sum() / tot) if tot > 0 else float("nan")
    disagree = float(area[clear & (cos < 0)].sum() / tot) if tot > 0 else float("nan")
    zero_n = sum(1 for vi, ni, _ in faces for j in ni if j >= 0 and len(VN) and np.linalg.norm(VN[j]) < 1e-9)
    no_n = sum(1 for vi, ni, _ in faces for j in ni if j < 0)
    closed = closed_neg = flat = 0
    vol_all = 0.0
    for idx, is_closed in _shells(V, tris):
        P = V[tris[idx, :3]]
        vol = float(np.einsum("ij,ij->i", P[:, 0], np.cross(P[:, 1], P[:, 2])).sum() / 6.0)
        a = float(0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1).sum())
        vol_all += vol
        if not is_closed:
            continue
        if abs(vol) < FLAT * a ** 1.5:
            flat += 1
            continue
        closed += 1
        closed_neg += vol < 0
    if tot > 0:
        if agree >= AGREE_OK:
            status = "OK" if closed_neg == 0 else ("INVERTED" if closed_neg == closed else "MIXED")
        elif disagree >= AGREE_OK:
            status = "INVERTED"
        else:
            status = "MIXED"
    elif closed:
        status = "OK" if closed_neg == 0 else ("INVERTED" if closed_neg == closed else "MIXED")
    else:
        status = "UNKNOWN"
    return {"status": status, "faces": len(faces), "agree": agree, "disagree": disagree, "closed": closed,
            "closed_neg": int(closed_neg), "flat": flat, "volume": vol_all, "zero_normals": zero_n, "no_normals": no_n}


def check_lines(lines):
    V, VN, objs = read(lines)
    return [(name, check_object(V, VN, faces)) for name, faces in objs]


def check_file(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return check_lines(fh.read().splitlines())


def decide(V, VN, faces):
    """Which faces of one object to reverse: a face whose geometric normal clearly opposes its vertex normals; a face without a
    clear signal (vn nearly in its plane, zero-length vn, no vn, degenerate) follows the object's majority, except in a closed
    shell made only of such faces, which is turned so that its volume is positive.  -> (bool array, geometric normals)"""
    g, area, nl, cos, tris = _face_arrays(V, VN, faces)
    clear = (np.abs(cos) >= CLEAR_COS) & (area > 0)
    majority = area[clear & (cos < 0)].sum() > area[clear & (cos > 0)].sum()
    rev = np.where(clear, cos < 0, majority)
    if len(tris):
        t = tris.copy()
        flip = rev[t[:, 3]]
        t[flip, 1], t[flip, 2] = tris[flip, 2], tris[flip, 1]
        for idx, closed in _shells(V, t):
            fk = np.unique(t[idx, 3])
            if not closed or clear[fk].any():
                continue
            P = V[t[idx, :3]]
            vol = float(np.einsum("ij,ij->i", P[:, 0], np.cross(P[:, 1], P[:, 2])).sum() / 6.0)
            a = float(0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1).sum())
            if vol < 0 and abs(vol) >= FLAT * a ** 1.5:
                rev[fk] = ~rev[fk]
    return rev, g


def fix_text(text):
    """Re-orients the faces of an .obj text (decide()): a reversed face gets its corner order reversed, every corner keeping its
    own v / vt / vn (UVs and normals intact).  Zero-length vn lines are set to the area-weighted normal of the re-oriented faces
    that use them.  Everything else stays byte for byte.  -> (new text, stats {faces, reversed, zero_normals_fixed})"""
    lines = text.splitlines(keepends=True)
    V, VN, objs = read([l.rstrip("\r\n") for l in lines])
    stats = {"faces": 0, "reversed": 0, "zero_normals_fixed": 0}
    fixed_g = {}                                       # vn index -> accumulated normal of the faces using it (after the fix)
    zero = set(int(j) for j in np.flatnonzero(np.linalg.norm(VN, axis=1) < 1e-9)) if len(VN) else set()
    for name, faces in objs:
        rev, g = decide(V, VN, faces)
        for k, (vi, ni, li) in enumerate(faces):
            stats["faces"] += 1
            if rev[k]:
                line = lines[li]
                body = line.rstrip("\r\n"); end = line[len(body):]
                lead = body[:len(body) - len(body.lstrip())]
                toks = body.split()
                lines[li] = lead + " ".join([toks[0], toks[1]] + toks[:1:-1]) + end   # f c0 c(n-1) ... c1
                stats["reversed"] += 1
            gk = -g[k] if rev[k] else g[k]
            for j in ni:
                if j in zero:
                    fixed_g[j] = fixed_g.get(j, np.zeros(3)) + gk
    if fixed_g:
        vn_line = [li for li, l in enumerate(lines) if l.lstrip().startswith("vn ")]
        for j, n in fixed_g.items():
            ln = np.linalg.norm(n)
            n = n / ln if ln > 0 else np.array([0.0, 1.0, 0.0])
            li = vn_line[j]
            body = lines[li].rstrip("\r\n"); end = lines[li][len(body):]
            lines[li] = "vn %.5f %.5f %.5f" % tuple(n) + end
            stats["zero_normals_fixed"] += 1
    return "".join(lines), stats


def fix_file(path, out=None):
    with open(path, encoding="utf-8", newline="") as fh:
        text = fh.read()
    new, stats = fix_text(text)
    with open(out or path, "w", encoding="utf-8", newline="") as fh:
        fh.write(new)
    return stats


def payload_meshes():
    """The .obj meshes ALM ships: every mesh payload/meshes.json names (payload.write copies exactly those; other files below
    payload/weapons, e.g. the unused alm_pylons/alm_placeholder_pylon.obj, are not shipped)."""
    from . import payload
    out = []
    for spec in payload.meshes().values():
        m = (spec or {}).get("mesh") or ""
        if m.lower().endswith(".obj"):
            p = os.path.join(payload.DIR, m)
            if p not in out:
                out.append(p)
    return sorted(out)


def fmt(fname, name, r):
    pct = (lambda x: "  n/a " if x != x else "%5.1f%%" % (100 * x))
    return ("%-28s %-30s %-8s faces %5d  vn-agree %s  closed %3d (vol<0 %3d, flat %2d)  zero-vn %3d" %
            (fname, name, r["status"], r["faces"], pct(r["agree"]), r["closed"], r["closed_neg"], r["flat"], r["zero_normals"]))


def main(argv):
    fix = "--fix" in argv
    files = [a for a in argv if not a.startswith("--")] or payload_meshes()
    bad = 0
    for p in files:
        if fix:
            before = check_file(p)
            st = fix_file(p)
            after = check_file(p)
            for (n, b), (_, a) in zip(before, after):
                print("%-28s %-30s %-8s -> %-8s" % (os.path.basename(p), n, b["status"], a["status"]))
            print("  %s: %d faces, %d reversed, %d zero normals set" % (os.path.basename(p), st["faces"], st["reversed"], st["zero_normals_fixed"]))
            res = after
        else:
            res = check_file(p)
            for n, r in res:
                print(fmt(os.path.basename(p), n, r))
        bad += sum(1 for _, r in res if r["status"] != "OK" or r["zero_normals"])
    print("%d objects not OK" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
