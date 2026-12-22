"""ALM release on Windows (2026-12-15): what mkinstall.sh and install.sh did on the cloud VM, as one tool with no time limits.

    alm2py tools\\release.py plan    [CONFIG]             stage the release and check it (writes only under WORK)
    alm2py tools\\release.py install [CONFIG] --dry-run   every install check, then what would be backed up and copied (writes nothing)
    alm2py tools\\release.py install [CONFIG]             backup, copy, verify - only after Brikan's OK
    alm2py tools\\release.py manifest DIR OUT             a folder's sha1 manifest ("sha1  path" per line)

CONFIG (default release\\release.json in ALM2): JSON with old_version, new_version, repo (the mod repository), old_dll_sha1 and
old_core_sha1 (the repository's DLLs now), bin (the folder of the new AircraftLoadoutManager.dll and .Core.dll), new_dll_sha1 and
new_core_sha1 (the tested build; install refuses while they are empty, and both refuse a BIN that holds another build),
changelog_line ("<new_version> (<date>): ..."; install refuses while it is empty), text_edits (optional: [{"path", "old", "new"}],
each old text exactly once in the file), work (the work folder, outside OneDrive) and backups (the backup root). Relative paths are
read from ALM2.

The release is the repository as it is now with only these files replaced or added; nothing is removed, image.jpg is never read
into the plan or written:
  stations/*.json         build/stations, minified (tools/minify_sheets.py: each proved JSON-equal to its source, stations_hash kept)
  ammunition/, weapons/   ALM's payload (alm2.payload.write): container inis with their meshes, materials and textures. An ini
                          whose only difference from the repository's is the [Measured] block the game baked into it stays as
                          installed (as in 2.0.4); one that changes otherwise loses the block (a NOTE; the game bakes it again)
  additions/              byte for byte (the real-life weights and ALM's own stores)
  overlays/               build/overlays
  ui/store_names_alm.ini  plugin/data/store_names_alm.ini
  the two DLLs            BIN
  _info.ini               only the version tag: "Description=[old] " -> "Description=[new] "
  changelog.txt           changelog_line, then the repository's changelog
  text_edits              as listed
An .ini written from a dev source gets the repository file's line endings (the names file is CRLF there, LF here). Files with no
source here (the icons, language_en, systems, ...) stay as installed.

plan: checks that the repository holds old_version (the _info.ini tag and both DLL sha1s), stages every changed file under
WORK/stage_<new> and writes WORK/plan_<new>.json, manifest_<old>.txt (the repository now) and manifest_<new>.txt (after the
install). Checks: every sheet minifies equal; no source gives a file two different contents; the names file keeps every section; no
staged file is a copy of a Custom Loadout Editor file (its Workshop folder when present, else tools/cle_md5); the staged rack and
pylon meshes are reported (alm2.objcheck). An earlier stage folder moves to WORK/old.

install: uses the saved plan, so a cut-off run can be run again. Before anything is written it checks the staged files against
the plan, that every planned file of the repository holds its old or its new content (anything else stops), that no other file
changed since the plan, and the DLLs, sha1s and changelog line. Then: 1. backup of every file it replaces into
<backups>/ALM_before_<new>_<stamp>/files (verified; added.txt lists the added files; restore = copy files\\. back and remove those),
2. copy (the library DLL, the plugin DLL, then the rest: when the game holds the DLLs, nothing else has changed yet), 3. verify
every file (a mismatch is read again once after 3 s: OneDrive can serve a file late). A run after a complete install says
"already installed". Exit 0 done; 1 stopped (the reason is printed)."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import minify_sheets as MS     # noqa: E402

DEFAULT_CONFIG = os.path.join(ROOT, "release", "release.json")
DLL, CORE = "AircraftLoadoutManager.dll", "AircraftLoadoutManager.Core.dll"
SKIP = {"image.jpg"}
CLE_ID = "3606134711"          # L963's Custom Loadout Editor


class Stop(Exception):
    pass


def stop(msg):
    raise Stop(msg)


def read(p):
    with open(p, "rb") as fh:
        return fh.read()


def sha1(b):
    return hashlib.sha1(b).hexdigest()


def listing(root):
    """{path with "/": absolute path} of a folder's files; image.jpg and a top-level _to_delete/ left out."""
    out = {}
    for d, dirs, fs in os.walk(root):
        if os.path.samefile(d, root):
            dirs[:] = [x for x in dirs if x != "_to_delete"]
        for f in fs:
            p = os.path.join(d, f)
            rel = os.path.relpath(p, root).replace("\\", "/")
            if rel not in SKIP:
                out[rel] = p
    return out


def write_manifest(files, out):
    """files: {path: sha1}."""
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        for rel in sorted(files):
            fh.write("%s  %s\n" % (files[rel], rel))


def load_config(path):
    with open(path, encoding="utf-8") as fh:
        c = json.load(fh)
    miss = [k for k in ("old_version", "new_version", "repo", "old_dll_sha1", "old_core_sha1", "bin", "work", "backups") if not c.get(k)]
    if miss:
        stop("%s lacks %s" % (path, ", ".join(miss)))
    for k in ("repo", "bin", "work", "backups"):
        c[k] = os.path.normpath(os.path.join(ROOT, os.path.expandvars(os.path.expanduser(c[k]))))
    for k in ("new_dll_sha1", "new_core_sha1", "changelog_line"):
        c[k] = (c.get(k) or "").strip()
    c.setdefault("text_edits", [])
    if os.path.normcase(c["work"]).startswith(os.path.normcase(c["repo"])):
        stop("WORK (%s) is inside the repository" % c["work"])
    return c


def tags(c):
    return "Description=[%s] " % c["old_version"], "Description=[%s] " % c["new_version"]


def like_repo(new, old):
    """An .ini's new bytes with the line endings of the repository's file: CRLF when every line of that file ends in CRLF."""
    if not old or b"\r\n" not in old or old.count(b"\n") != old.count(b"\r\n"):
        return new
    return new.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")


def without_measured(b):
    """An ini's text without its [Measured] section, LF line ends, no trailing blank lines."""
    out, skip = [], False
    for line in b.decode("utf-8", "replace").replace("\r\n", "\n").split("\n"):
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            skip = s.lower() == "[measured]"
        if not skip:
            out.append(line)
    return "\n".join(out).rstrip("\n")


def sections(b):
    return {l.strip() for l in b.decode("utf-8", "replace").splitlines() if l.strip().startswith("[") and l.strip().endswith("]")}


def dev_sources(tmp, sheets_only=None):
    """{path: (bytes, source)} of every file the dev tree makes for the release.  sheets_only (config `sheets_only`, 2026-12-15): a list
    of aircraft names - only their sheets are staged, every other sheet stays as installed (a release that leaves the sheets changed
    by Workshop updates for a later, reviewed release)."""
    from alm2 import config, payload
    src = {}

    def put(rel, data, what):
        if rel in src and src[rel][0] != data:
            stop("two sources give %s different contents: %s and %s" % (rel, src[rel][1], what))
        src[rel] = (data, what)

    st = os.path.join(config.BUILD, "stations")
    not_round = []
    for f in sorted(os.listdir(st)):
        if f.endswith(".json") and (sheets_only is None or f[:-5] in sheets_only):
            pretty = read(os.path.join(st, f))
            mini = MS.minify(pretty)
            bad, again = MS.check(f, pretty, mini)
            if bad:
                stop("sheet %s does not minify equal: %s" % (f, "; ".join(bad)))
            if not again:
                not_round.append(f)
            put("stations/" + f, mini, "build/stations")
    pdir = os.path.join(tmp, "payload")
    for rel in payload.write(pdir):
        put(rel, read(os.path.join(pdir, rel)), "payload")
    for rel, p in listing(config.ADDITIONS).items():
        put(rel, read(p), "additions")
    ov = os.path.join(config.BUILD, "overlays")
    if os.path.isdir(ov):
        for rel, p in listing(ov).items():
            put("overlays/" + rel, read(p), "build/overlays")
    put("ui/store_names_alm.ini", read(config.STORE_NAMES), "plugin/data/store_names_alm.ini")
    return src, not_round


def cle_md5s():
    """md5 -> name of every Custom Loadout Editor file: its Workshop folder when it is there, and the md5 lists."""
    from alm2 import config
    known = {}
    for l in sorted(os.listdir(os.path.join(ROOT, "tools", "cle_md5"))):
        with open(os.path.join(ROOT, "tools", "cle_md5", l), encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if len(line) > 34 and line[32:34] in ("  ", " *"):
                    known.setdefault(line[:32].lower(), line[34:].strip())
    cle = os.path.join(config.WORKSHOP, CLE_ID)
    if os.path.isdir(cle):
        for rel, p in listing(cle).items():
            known.setdefault(hashlib.md5(read(p)).hexdigest(), rel)
    known.pop("d41d8cd98f00b204e9800998ecf8427e", None)        # the empty file
    return known, os.path.isdir(cle)


# ---------------------------------------------------------------- plan

def plan(c):
    repo, work = c["repo"], c["work"]
    R = listing(repo)
    old_tag, new_tag = tags(c)
    info = read(os.path.join(repo, "_info.ini"))
    if info.decode("utf-8").count(old_tag) != 1:
        stop("the repository's _info.ini does not say [%s] once (an install already made or cut off? run install again with the "
             "saved plan)" % c["old_version"])
    for name, want in ((DLL, c["old_dll_sha1"]), (CORE, c["old_core_sha1"])):
        if sha1(read(R[name])) != want:
            stop("the repository's %s is not %s's (%s)" % (name, c["old_version"], want))
    notes, entries = [], []
    tmp = tempfile.mkdtemp(prefix="alm_release_")
    src, not_round = dev_sources(tmp, set(c["sheets_only"]) if c.get("sheets_only") is not None else None)
    if not_round:
        notes.append("%d sheets are not byte-identical when pretty-printed again (still JSON-equal): %s" % (len(not_round), " ".join(not_round[:5])))
    new = {}                                     # path -> (bytes, source) of every file that changes or is added
    kept_measured, dropped_measured = [], []
    for rel, (data, what) in sorted(src.items()):
        old = read(R[rel]) if rel in R else None
        if rel.endswith(".ini"):
            data = like_repo(data, old)
        if old == data:
            continue
        if old is not None and rel.endswith(".ini") and b"[Measured]" in old:
            if without_measured(old) == without_measured(data):
                kept_measured.append(rel)
                continue
            dropped_measured.append(rel)
        new[rel] = (data, what)
    if kept_measured:
        notes.append("%d inis differ only by the [Measured] block the game baked into them: left as installed" % len(kept_measured))
    if dropped_measured:
        notes.append("these inis change and lose the [Measured] block the game baked into them (it bakes it again): %s" % ", ".join(dropped_measured))
    gone = [] if c.get("sheets_only") is not None else sorted(r for r in R if r.startswith("stations/") and r not in src)
    if gone:
        notes.append("%d repository sheets have no dev sheet; they stay as installed: %s" % (len(gone), " ".join(gone[:5])))
    # the DLLs
    for name, want in ((DLL, c["new_dll_sha1"]), (CORE, c["new_core_sha1"])):
        p = os.path.join(c["bin"], name)
        if not os.path.isfile(p):
            stop("BIN has no %s: %s" % (name, c["bin"]))
        data = read(p)
        if want and sha1(data) != want:
            stop("BIN's %s is %s, not the tested build %s" % (name, sha1(data), want))
        if not want:
            notes.append("new_%s_sha1 is empty: install refuses until the tested build's sha1 is filled in (BIN's is %s)"
                         % ("dll" if name == DLL else "core", sha1(data)))
        if data != read(R[name]):
            new[name] = (data, "bin")
    # _info.ini and changelog.txt
    new["_info.ini"] = (info.replace(old_tag.encode("utf-8"), new_tag.encode("utf-8")), "version tag")
    line = c["changelog_line"]
    if line:
        if not line.startswith(c["new_version"] + " ("):
            stop("changelog_line does not start with \"%s (\"" % c["new_version"])
        cl = read(R["changelog.txt"])
        nl = b"\r\n" if cl.count(b"\r\n") and cl.count(b"\n") == cl.count(b"\r\n") else b"\n"
        new["changelog.txt"] = (line.encode("utf-8") + nl + cl, "changelog_line")
    else:
        notes.append("changelog_line is empty: install refuses until it is filled in; changelog.txt is not staged")
    # text edits, on the staged text when the file is staged already
    for e in c["text_edits"]:
        rel = e["path"].replace("\\", "/")
        base = new[rel][0] if rel in new else read(R[rel]) if rel in R else stop("text_edits: no file %s" % rel)
        t = base.decode("utf-8")
        if t.count(e["old"]) != 1:
            stop("text_edits: %s holds the old text %d times, not once: %r" % (rel, t.count(e["old"]), e["old"][:80]))
        new[rel] = (t.replace(e["old"], e["new"]).encode("utf-8"), (new[rel][1] + " + text edit") if rel in new else "text edit")
    # checks
    for rel in new:
        if rel.startswith(("/", "..")) or "/../" in rel or ":" in rel:
            stop("a planned path is not inside the repository: %s" % rel)
        if rel.startswith("ui/loadout_icons/"):
            stop("the release would change an icon (%s): the icons have no source here" % rel)
    if "ui/store_names_alm.ini" in new:
        lost = sections(read(R["ui/store_names_alm.ini"])) - sections(new["ui/store_names_alm.ini"][0])
        if lost:
            stop("the names file would lose sections: %s" % ", ".join(sorted(lost)))
    known, cle_here = cle_md5s()
    hits = [r for r, (d, _) in new.items() if d and hashlib.md5(d).hexdigest() in known]
    if hits:
        stop("staged files are byte-identical to Custom Loadout Editor files: %s" % ", ".join(hits[:10]))
    # stage
    stage = os.path.join(work, "stage_" + c["new_version"])
    old_dir = os.path.join(work, "old")
    stamp = time.strftime("%Y%m%d_%H%M%S")
    for leftover in (stage, os.path.join(work, "plan_%s.json" % c["new_version"])):
        if os.path.exists(leftover):
            os.makedirs(old_dir, exist_ok=True)
            shutil.move(leftover, os.path.join(old_dir, "%s_%s" % (os.path.basename(leftover), stamp)))
    for rel, (data, what) in sorted(new.items()):
        dst = os.path.join(stage, rel.replace("/", os.sep))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as fh:
            fh.write(data)
        entries.append({"path": rel, "kind": "replace" if rel in R else "add", "source": what,
                        "old_sha1": sha1(read(R[rel])) if rel in R else None, "new_sha1": sha1(data)})
    objs = [os.path.join(stage, e["path"].replace("/", os.sep)) for e in entries if e["path"].endswith(".obj")]
    obj_line = "no staged meshes"
    if objs:
        r = subprocess.run([sys.executable, "-m", "alm2.objcheck"] + objs, cwd=ROOT, capture_output=True, text=True)
        obj_line = ((r.stdout.strip().splitlines() or ["(no output)"])[-1]) + ("" if r.returncode == 0 else " (exit %d)" % r.returncode)
    before = {rel: sha1(read(p)) for rel, p in R.items()}
    after = dict(before)
    after.update({e["path"]: e["new_sha1"] for e in entries})
    write_manifest(before, os.path.join(work, "manifest_%s.txt" % c["old_version"]))
    write_manifest(after, os.path.join(work, "manifest_%s.txt" % c["new_version"]))
    p = {"old_version": c["old_version"], "new_version": c["new_version"], "repo": repo, "made": time.strftime("%Y-%m-%d %H:%M:%S"),
         "new_dll_sha1": c["new_dll_sha1"], "new_core_sha1": c["new_core_sha1"], "changelog_line": line,
         "image_sha1": sha1(read(os.path.join(repo, "image.jpg"))) if os.path.isfile(os.path.join(repo, "image.jpg")) else None,
         "untouched": {rel: h for rel, h in before.items() if rel not in {e["path"] for e in entries}},
         "entries": entries, "notes": notes, "kept_measured": kept_measured}
    with open(os.path.join(work, "plan_%s.json" % c["new_version"]), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(p, fh, indent=1)
    # report
    by = {}
    for e in entries:
        k = (e["kind"], e["path"].split("/")[0] if "/" in e["path"] else e["path"])
        by[k] = by.get(k, 0) + 1
    print("plan %s -> %s: %d files replaced, %d added, nothing removed; the repository holds %d files (image.jpg aside)"
          % (c["old_version"], c["new_version"], sum(e["kind"] == "replace" for e in entries), sum(e["kind"] == "add" for e in entries), len(R)))
    for (kind, top), n in sorted(by.items()):
        print("  %-7s %4d  %s" % (kind, n, top))
    print("CLE check: %d staged files against %d known files of the Custom Loadout Editor (%s): 0 identical - OK"
          % (len(entries), len(known), "its Workshop folder and the md5 lists" if cle_here else "the md5 lists; it is not installed here"))
    print("rack and pylon meshes (alm2.objcheck): %s" % obj_line)
    for n in notes:
        print("NOTE " + n)
    print("staged in %s; plan %s" % (stage, os.path.join(work, "plan_%s.json" % c["new_version"])))
    return 0


# ---------------------------------------------------------------- install

def install(c, dry):
    repo, work = c["repo"], c["work"]
    pp = os.path.join(work, "plan_%s.json" % c["new_version"])
    if not os.path.isfile(pp):
        stop("no plan: run  tools\\release.py plan  first")
    with open(pp, encoding="utf-8") as fh:
        p = json.load(fh)
    plan_id = sha1(read(pp))[:12]
    stage = os.path.join(work, "stage_" + c["new_version"])
    refuse = []
    if os.path.normcase(os.path.normpath(p["repo"])) != os.path.normcase(repo):
        stop("the plan is for another repository: %s" % p["repo"])
    if not (c["new_dll_sha1"] and c["new_core_sha1"]):
        refuse.append("new_dll_sha1 / new_core_sha1 are empty (fill in the tested build's sha1s, then run plan again)")
    elif (p["new_dll_sha1"], p["new_core_sha1"]) != (c["new_dll_sha1"], c["new_core_sha1"]):
        refuse.append("the plan was made for other DLL sha1s than the config's: run plan again")
    if not p["changelog_line"]:
        refuse.append("changelog_line is empty (fill it in, then run plan again)")
    for e in p["entries"]:
        s = os.path.join(stage, e["path"].replace("/", os.sep))
        if not os.path.isfile(s) or sha1(read(s)) != e["new_sha1"]:
            stop("the staged %s is not the plan's: run plan again" % e["path"])
    state = {}
    for e in p["entries"]:
        t = os.path.join(repo, e["path"].replace("/", os.sep))
        h = sha1(read(t)) if os.path.isfile(t) else None
        state[e["path"]] = "new" if h == e["new_sha1"] else "old" if h == e["old_sha1"] else "other"
    other = [k for k, v in state.items() if v == "other"]
    if other:
        stop("%d planned files hold neither their old nor their new content (changed since the plan?): %s"
             % (len(other), ", ".join(other[:8])))
    changed = []
    for rel, h in p["untouched"].items():
        t = os.path.join(repo, rel.replace("/", os.sep))
        if not os.path.isfile(t) or sha1(read(t)) != h:
            changed.append(rel)
    if changed:
        stop("%d other repository files changed since the plan (the game may have baked a [Measured] block): %s - run plan again"
             % (len(changed), ", ".join(changed[:8])))
    todo = [e for e in p["entries"] if state[e["path"]] == "old"]
    if not todo:
        print("already installed: all %d planned files hold %s's content" % (len(p["entries"]), c["new_version"]))
        return verify(c, p, stage)
    if refuse:
        for r in refuse:
            print(("WOULD REFUSE: " if dry else "REFUSED: ") + r)
        if not dry:
            return 1
    backup_root = c["backups"]
    resumed = len(todo) < len(p["entries"])
    if dry:
        print("dry run: %d files would be backed up into %s\\ALM_before_%s_<stamp>\\files, then %d copied (%d replaced, %d added); "
              "%s" % (sum(e["kind"] == "replace" for e in todo), backup_root, c["new_version"], len(todo),
                      sum(e["kind"] == "replace" for e in todo), sum(e["kind"] == "add" for e in todo),
                      "a cut-off install would be continued" if resumed else "the repository holds %s" % c["old_version"]))
        print("dry run: nothing was written")
        return 0 if not refuse else 1
    # 1. backup (complete and verified before the first write)
    bk = None
    if resumed:
        for d in sorted(os.listdir(backup_root), reverse=True):
            m = os.path.join(backup_root, d, "COMPLETE")
            if d.startswith("ALM_before_%s_" % c["new_version"]) and os.path.isfile(m) and read(m).decode().strip() == plan_id:
                bk = os.path.join(backup_root, d)
                break
        if not bk:
            stop("the install was cut off but no complete backup of this plan is in %s" % backup_root)
        print("continuing the install; its backup: %s" % bk)
    else:
        bk = os.path.join(backup_root, "ALM_before_%s_%s" % (c["new_version"], time.strftime("%Y%m%d_%H%M%S")))
        files = os.path.join(bk, "files")
        for e in p["entries"]:
            if e["kind"] == "replace":
                dst = os.path.join(files, e["path"].replace("/", os.sep))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copyfile(os.path.join(repo, e["path"].replace("/", os.sep)), dst)
                if sha1(read(dst)) != e["old_sha1"]:
                    stop("backup copy of %s does not match: nothing in the repository was written" % e["path"])
        with open(os.path.join(bk, "added.txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("".join(e["path"] + "\n" for e in p["entries"] if e["kind"] == "add"))
        shutil.copyfile(pp, os.path.join(bk, "plan.json"))
        with open(os.path.join(bk, "RESTORE.txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("Restore %s: copy files\\. back into the repository (%s), then move the files in added.txt to _to_delete\\.\n"
                     % (c["old_version"], repo))
        with open(os.path.join(bk, "COMPLETE"), "w", encoding="utf-8") as fh:
            fh.write(plan_id)
        print("backup: %d files into %s (verified)" % (sum(e["kind"] == "replace" for e in p["entries"]), bk))
    # 2. copy: the library DLL, the plugin DLL, then the rest
    order = sorted(todo, key=lambda e: (e["path"] != CORE, e["path"] != DLL, e["path"]))
    n = 0
    for e in order:
        dst = os.path.join(repo, e["path"].replace("/", os.sep))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        tmp = dst + ".alm_new"
        try:
            shutil.copyfile(os.path.join(stage, e["path"].replace("/", os.sep)), tmp)
            os.replace(tmp, dst)
        except PermissionError as ex:
            stop("could not write %s (%s): close Sea Power and run install again; %d of %d files were copied"
                 % (e["path"], ex, n, len(order)))
        n += 1
    print("copied %d files" % n)
    return verify(c, p, stage)


def verify(c, p, stage):
    repo = c["repo"]
    bad = []
    for e in p["entries"]:
        t = os.path.join(repo, e["path"].replace("/", os.sep))
        if not os.path.isfile(t) or sha1(read(t)) != e["new_sha1"]:
            time.sleep(3)
            if not os.path.isfile(t) or sha1(read(t)) != e["new_sha1"]:
                bad.append(e["path"])
    other = [rel for rel, h in p["untouched"].items()
             if not os.path.isfile(os.path.join(repo, rel.replace("/", os.sep))) or sha1(read(os.path.join(repo, rel.replace("/", os.sep)))) != h]
    img = os.path.join(repo, "image.jpg")
    img_ok = p["image_sha1"] is None or (os.path.isfile(img) and sha1(read(img)) == p["image_sha1"])
    info = read(os.path.join(repo, "_info.ini")).decode("utf-8")
    tag_ok = info.count(tags(c)[1]) == 1
    print("verify: %d planned files %s; %d other files %s; image.jpg %s; _info.ini says [%s] %s"
          % (len(p["entries"]), "OK" if not bad else "%d WRONG: %s" % (len(bad), ", ".join(bad[:8])),
             len(p["untouched"]), "unchanged" if not other else "%d CHANGED: %s" % (len(other), ", ".join(other[:8])),
             "untouched" if img_ok else "CHANGED", c["new_version"], "OK" if tag_ok else "CHECK"))
    return 0 if not bad and not other and img_ok and tag_ok else 1


def main(argv):
    if not argv or argv[0] not in ("plan", "install", "manifest"):
        print(__doc__)
        return 2
    try:
        if argv[0] == "manifest":
            write_manifest({rel: sha1(read(p)) for rel, p in listing(argv[1]).items()}, argv[2])
            return 0
        args = [a for a in argv[1:] if not a.startswith("--")]
        c = load_config(args[0] if args else DEFAULT_CONFIG)
        os.makedirs(c["work"], exist_ok=True)
        if argv[0] == "plan":
            return plan(c)
        return install(c, "--dry-run" in argv)
    except Stop as e:
        print("STOP: %s" % e)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
