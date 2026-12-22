"""Decals of the combined mesh: the pylon's own decals + the MBD3's (moved down to the pylon lock)."""
import importlib.util
from mathutils import Matrix


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def build_all():
    obs = list(_load('dec_pyl', '/home/claude/models/pyl_j11b_new/scripts/decals.py').build_all())
    mo = _load('dec_mbd3', '/home/claude/models/cn_mer6/scripts/decals.py').build_all()
    for o in mo:
        o.matrix_world = Matrix.Translation((0, 0, -0.295)) @ o.matrix_world
    return obs + list(mo)
