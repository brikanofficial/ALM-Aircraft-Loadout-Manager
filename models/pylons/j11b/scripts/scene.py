"""Scene helpers: J-11B airframe (game OBJ, PLAAF Aircraft Pack, local preview only), pylon / MBD3 / stores placement."""
import sys, pickle, json, math
sys.path.insert(0, '/home/claude/models/pyl_j11b/scripts'); sys.path.insert(0, '/home/claude/models/common')
import bpy
import numpy as np
from mathutils import Vector, Matrix
import bhelp as H

U = 67.2
ST = {'W1S5': (4.369, -0.222, -1.922), 'W1S6': (-4.436, -0.222, -1.922)}   # game meters (x right, y up, z fwd)
LAY = json.load(open('/home/claude/models/pyl_j11b/layout.json'))
WING_Y = LAY['wing_underside_game_y']


def airframe(parts=('hull',), mat=None):
    A = pickle.load(open('/home/claude/models/pyl_j11b/wip/airframe.pkl', 'rb'))
    off = {'elevator': (0, -0.004 * U, -0.093 * U)}
    obs = []
    for k in parts:
        V, F = A[k]
        V = V + np.array(off.get(k, (0, 0, 0)))
        o = H.mesh_obj('AF_' + k, H.g2b(V), F, mat, flip=True)
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.set_sharp_from_angle(angle=math.radians(40))
        obs.append(o)
    return obs


def pylon_origin(st):
    x, y, z = ST[st]
    return H.g2b([[x, WING_Y, z]])[0]


def place(obj, st, dz=0.0):
    o = Vector(pylon_origin(st))
    obj.location = o + Vector((0, 0, dz))
    return obj


def link_copy(src, name):
    d = src.copy(); d.data = src.data; d.name = name
    bpy.context.scene.collection.objects.link(d)
    return d
