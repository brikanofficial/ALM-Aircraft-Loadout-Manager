"""Scene helpers for the J-11 family pylon v2 previews: airframes (PLAAF Aircraft Pack game OBJs, read only, staged
locally as pickles), station points, pylon placement and the base game's own FAB-250 / FAB-500 meshes (ALM mesh
cache, read only; used only for previews and fit checks, never shipped)."""
import sys, pickle, math
sys.path.insert(0, '/home/claude/models/pyl_j11b/scripts')
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
import bhelp as H

U = 67.2
AF = {
    'j11b': {'pkl': '/home/claude/models/pyl_j11b/wip/airframe.pkl', 'wing_y': 0.2859717,
             'st': {'W1S5': (4.369, -0.222, -1.922), 'W1S6': (-4.436, -0.222, -1.922)}},
    'j11': {'pkl': '/home/claude/models/pyl_j11/wip/airframe.pkl', 'wing_y': 0.2794,
            'st': {'W1S5': (4.367, -0.3203, -2.1157), 'W1S6': (-4.4357, -0.3203, -2.1157)}},
}
GAME_STORES = {'fab250': '/home/claude/models/common/gamestores/wp_fab-250.npz',
               'fab500': '/home/claude/models/common/gamestores/wp_fab-500.npz'}


def airframe(af, parts=('hull', 'elevator'), mat=None):
    A = pickle.load(open(AF[af]['pkl'], 'rb'))
    obs = []
    for k in parts:
        if k not in A:
            continue
        V, F = A[k]
        o = H.mesh_obj('AF_%s_%s' % (af, k), H.g2b(V), F, mat, flip=True)
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.set_sharp_from_angle(angle=math.radians(40))
        obs.append(o)
    return obs


def pylon_origin(af, st):
    x, y, z = AF[af]['st'][st]
    return Vector(H.g2b([[x, AF[af]['wing_y'], z]])[0])


def station_point(af, st):
    return Vector(H.g2b([AF[af]['st'][st]])[0])


def place(obj, af, st, dz=0.0):
    obj.location = pylon_origin(af, st) + Vector((0, 0, dz))
    return obj


def link_copy(src, name):
    d = src.copy(); d.data = src.data; d.name = name
    bpy.context.scene.collection.objects.link(d)
    return d


def store_material():
    m = bpy.data.materials.get('GAME_store')
    if m:
        return m
    m = bpy.data.materials.new('GAME_store'); m.use_nodes = True
    pb = m.node_tree.nodes['Principled BSDF']
    pb.inputs['Base Color'].default_value = (0.055, 0.075, 0.045, 1)
    pb.inputs['Roughness'].default_value = 0.55
    m.diffuse_color = (0.12, 0.16, 0.10, 1)
    return m


def store_radius(kind):
    v = np.load(GAME_STORES[kind])['v0'] * U
    return float(max(-v[:, 0].min(), v[:, 0].max(), -v[:, 1].min(), v[:, 1].max()))


def game_store(name, kind, M=Matrix()):
    """base-game store mesh; its origin (= game attachment point, on the axis) at M's origin, nose toward -Y."""
    d = np.load(GAME_STORES[kind])
    V = d['v0'].astype(float) * U
    F = d['f0']
    o = H.mesh_obj(name, H.g2b(V), F, store_material(), flip=True, smooth=True)
    o.data.set_sharp_from_angle(angle=math.radians(35))
    o.data.transform(M)          # baked in (finalize's overlap check reads local coordinates)
    o.matrix_world = Matrix()
    return o
