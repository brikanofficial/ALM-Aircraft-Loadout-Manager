"""payload: ALM-owned game files (TASK_367 / 369) - payload/ammunition/*.ini (containers: pylons, racks), payload/weapons/ (meshes) and
payload/meshes.json (the mesh of each container: ONE line per item, written into the ini's [Models] block at assembly).

container(name)  -> the scan-like record of an ALM container {name, type, mass, round, attachments: [{position, rotation}]} or None
                    (the overlays read their racks' attachment points here when the scan of the game layers does not have them: H2).
write(out_dir)   -> copies the payload into an install folder: ammunition inis with [Models] from meshes.json, the .obj meshes,
                    ALM _mat.ini materials and textures they use."""
import json
import os
import shutil

from . import config

DIR = os.path.join(config.ROOT, "payload")


def _lines(name):
    p = os.path.join(DIR, "ammunition", name + ".ini")
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as fh:
        return fh.read().splitlines()


def _kv(lines):
    sec, out = "", {}
    for raw in lines:
        t = raw.split("//", 1)[0].strip()
        if t.startswith("[") and t.endswith("]"):
            sec = t[1:-1]
        elif "=" in t:
            k, v = t.split("=", 1)
            out[(sec, k.strip())] = v.strip()
    return out


def _vec(t):
    return [float(x) for x in t.split(",")][:3]


def container(name):
    lines = _lines(name)
    if lines is None:
        return None
    kv = _kv(lines)
    n = int(kv.get(("Ammunition", "NumberOfAttachments"), "0") or 0)
    atts = [{"position": _vec(kv[("Ammunition", "AttachmentPosition%d" % i)]),
             "rotation": _vec(kv.get(("Ammunition", "AttachmentRotation%d" % i), "0,0,0"))} for i in range(1, n + 1)
            if ("Ammunition", "AttachmentPosition%d" % i) in kv]
    return {"name": name, "type": kv.get(("General", "Type"), "").lower(), "mass": float(kv.get(("General", "Mass"), "0") or 0),
            "round": kv.get(("Ammunition", "Ammunition"), ""), "attachments": atts, "layer": "alm_payload", "model": {}}


def meshes():
    with open(os.path.join(DIR, "meshes.json"), encoding="utf-8") as fh:
        return {k: v for k, v in json.load(fh).items() if not k.startswith("_")}


def models_block(spec):
    """[Models] lines for a meshes.json entry: an .obj of the payload (ResourcesRoot = file, ResourcesMesh = its object = the
    file name) or a base-game mesh folder/name; the material an ALM _mat.ini of the payload (folder + file, as workshop
    mods write it) or a base-game folder/name."""
    mesh, mat = spec["mesh"], spec["material"]
    folder, leaf = mesh.rsplit("/", 1)
    mfolder, mname = mat.rsplit("/", 1)
    root, name = (leaf, leaf[:-4]) if leaf.endswith(".obj") else (leaf, leaf)
    return ["[Models]", "ResourcesFolder=%s/" % folder, "ResourcesRoot=%s" % root, "ResourcesMesh=%s" % name,
            "ResourcesMaterialFolder=%s/" % mfolder, "ResourcesMaterial=%s" % mname]


def textures(mat):
    """Texture paths (relative to the mod root) a payload _mat.ini names in its [Textures] block."""
    kv = _kv(open(os.path.join(DIR, mat), encoding="utf-8").read().splitlines())
    return [v.replace("\\", "/") for (sec, _), v in sorted(kv.items()) if sec == "Textures" and v]


def files_of(spec):
    """Payload files one meshes.json entry needs in the install folder: the .obj (+ .mtl), an ALM _mat.ini and its textures."""
    out = []
    mesh, mat = spec["mesh"], spec["material"]
    if mesh.endswith(".obj"):
        out.append(mesh)
        if os.path.isfile(os.path.join(DIR, mesh[:-4] + ".mtl")):
            out.append(mesh[:-4] + ".mtl")
        # TASK_372b: the material library the mesh names (the B-52D I-beam halves b52_ibeam_f / _a share b52_ibeam.mtl)
        with open(os.path.join(DIR, mesh), encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if line.startswith("mtllib "):
                    rel = os.path.dirname(mesh) + "/" + line.split(None, 1)[1].strip()
                    if rel not in out and os.path.isfile(os.path.join(DIR, rel)):
                        out.append(rel)
                elif line.startswith(("v ", "f ")):
                    break
    if mat.endswith(".ini"):
        out += [mat] + textures(mat)
    for f in out:
        if not os.path.isfile(os.path.join(DIR, f)):
            raise FileNotFoundError("payload/" + f + " (meshes.json)")
    return out


def write(out_dir):
    """Ammunition inis (their [Models] block from meshes.json) and the payload files they use -> out_dir; -> list of files written."""
    written, ms = [], meshes()
    os.makedirs(os.path.join(out_dir, "ammunition"), exist_ok=True)
    for f in sorted(os.listdir(os.path.join(DIR, "ammunition"))):
        if not f.endswith(".ini"):
            continue
        name = f[:-4]
        lines = _lines(name)
        if name in ms:
            i = next((k for k, l in enumerate(lines) if l.strip().startswith("[Models]")), len(lines))
            j = next((k for k in range(i + 1, len(lines)) if lines[k].strip().startswith("[")), len(lines))
            lines = lines[:i] + models_block(ms[name]) + lines[j:]
            for rel in files_of(ms[name]):
                dst = os.path.join(out_dir, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copyfile(os.path.join(DIR, rel), dst)
                written.append(rel)
        with open(os.path.join(out_dir, "ammunition", f), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")
        written.append("ammunition/" + f)
    return sorted(set(written))
