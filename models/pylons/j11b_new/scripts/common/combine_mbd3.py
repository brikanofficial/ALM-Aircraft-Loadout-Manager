"""Combined container mesh: a wing pylon + the ALM MBD3-U6-68 hung on its lock, one mesh / one 2k atlas
(PYLON_PLAN option a). The pylon's sway-brace screws are run out until their pads touch the MBD3 beam.

python3 combine_mbd3.py <pylon dir> <pylon prefix> <pylon object> <combo dir> <combo object> <combo prefix> <mbd3 decals: mbd3|cn_mer6>
Writes in <combo dir>: <combo prefix>_low_work.blend (HIGH + game mesh), layout.json (attachments), bake_low.json,
palette.json (copied from the pylon), scripts/decals_combo.py.
"""
import sys, os, json, math, shutil
sys.path.insert(0, '/home/claude/models/common')
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

PDIR, PPRE, POBJ, CDIR, COBJ, CPRE, DEC = sys.argv[-7:]
MBD3_WORK = '/home/claude/models/mbd3/mbd3_low_work.blend'
MBD3_GAME = '/home/claude/models/mbd3/mbd3_u6_68.blend'
U = 67.2
os.makedirs(CDIR + '/scripts', exist_ok=True)
LAY = json.load(open(PDIR + '/layout.json'))
MLAY = json.load(open('/home/claude/models/mbd3/layout.json'))
LF = LAY['lock_face_z']

bpy.ops.wm.open_mainfile(filepath='%s/%s_low_work.blend' % (PDIR, PPRE))
sc = bpy.context.scene
pH, pL = bpy.data.objects['HIGH'], bpy.data.objects[POBJ]


def append(path, name, new):
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = [name]
    o = dst.objects[0]
    sc.collection.objects.link(o)
    o.name = new
    return o


mH = append(MBD3_WORK, 'HIGH', 'MBD3_HIGH')
mL = append(MBD3_GAME, 'MBD3_U6_68_lod1', 'MBD3_LOW')
for o in (mH, mL):
    o.data = o.data.copy()
    o.data.transform(Matrix.Translation((0, 0, LF)))
    o.matrix_world = Matrix()
# materials: MBD3 high parts onto the pylon's part materials (same order PAINT, STEEL, ...), low onto LOWMAT
assert [m.name.split('.')[0] for m in mH.data.materials] == [m.name.split('.')[0] for m in pH.data.materials]
for i in range(len(mH.data.materials)):
    mH.data.materials[i] = pH.data.materials[i]
mL.data.materials.clear(); mL.data.materials.append(pL.data.materials[0])
for o in (pL, mL):
    o.data.uv_layers.active.name = 'UVMap'

# ---------------------------------------------------------------- sway braces run out to the MBD3 beam
mH.data.calc_loop_triangles()
bm = bmesh.new(); bm.from_mesh(mH.data); tree = BVHTree.FromBMesh(bm); bm.free()
cx, cz = LAY['pad_centre_xz']; dx, dz = LAY['pad_dir_xz']
s_list = [LAY.get('yokes_s', LAY.get('units_s'))]
ext = []
for s in (s_list[0], -s_list[0]):
    for sx in (1, -1):
        p = Vector((sx * cx, -s, cz)); d = Vector((sx * dx, 0, dz)).normalized()
        hit = None
        for k in range(-2, 3):           # pad face is a 34 mm disc: several rays across it
            q = p + Vector((0, k * 0.007, 0))
            loc, n, i, dist = tree.ray_cast(q, d, 0.5)
            if loc is not None:
                hit = dist if hit is None else min(hit, dist)
        ext.append(hit)
print('brace pad gaps to the MBD3 (m):', ext)
E = max(0.0, min(e for e in ext if e is not None) - 0.002) if any(e is not None for e in ext) else 0.0
for o in (pH, pL):
    gi = o.vertex_groups['brace_screw'].index
    for v in o.data.vertices:
        if any(g.group == gi for g in v.groups):
            sx = 1.0 if v.co.x > 0 else -1.0
            v.co.x += sx * dx * E; v.co.z += dz * E
    o.data.update()
print('brace screw extension %.3f m' % E)

# ---------------------------------------------------------------- join
for o in sc.objects:
    o.select_set(False)


def join(objs, name):
    for o in sc.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name; objs[0].data.name = name
    return objs[0]


H = join([pH, mH], 'HIGH')
Lo = join([pL, mL], COBJ)
bpy.context.view_layer.objects.active = Lo
for o in sc.objects:
    o.select_set(o is Lo)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', margin=0.002, margin_method='FRACTION', shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
me = Lo.data
me.calc_loop_triangles(); H.data.calc_loop_triangles()
bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.active
A3 = sum(f.calc_area() for f in bm.faces)
AU = sum(abs(sum(l[uvl].uv.x * l.link_loop_next[uvl].uv.y - l.link_loop_next[uvl].uv.x * l[uvl].uv.y for l in f.loops)) / 2 for f in bm.faces)
bm.free()
pxm = 2048 * math.sqrt(AU / A3)
co = np.array([v.co for v in me.vertices])
print('%s: HIGH tris %d  LOW tris %d  UV fill %.3f  %.0f px/m' % (COBJ, len(H.data.loop_triangles), len(me.loop_triangles), AU, pxm))

# ---------------------------------------------------------------- attachments (game units, bomb axis at mid-lug)
LUG_MBD3 = 0.035
R = {'fab250': 0.1346, 'fab500': 0.1899}
locks = []
for st in MLAY['stations']:
    lp = Vector(st['lock_point']) + Vector((0, 0, LF)); dd = Vector(st.get('down_dir', (0, 0, -1)))
    roll = st.get('roll_deg', 0.0)
    locks.append({'lock': st['number'], 'kind': st['kind'], 'lock_point_b': list(lp), 'down_dir_b': list(dd), 'roll_deg': roll})


def game(v):
    return [round(-v[0] / U, 6), round(v[2] / U, 6), round(-v[1] / U, 6)]


att = {}
for kind, r in R.items():
    rows = []
    for L_ in sorted(locks, key=lambda q: q['lock']):
        ax = Vector(L_['lock_point_b']) + Vector(L_['down_dir_b']) * (LUG_MBD3 + r)
        rot_game = round(-L_['roll_deg'], 1) if L_['kind'] == 'S' else 0.0     # usn_mer sign: +x side positive
        rows.append({'lock': L_['lock'], 'axis_b': [round(c, 4) for c in ax], 'pos_game': game(ax), 'rot_game_z': rot_game})
    att[kind] = rows
lay = {'units': 'meters, Blender frame +X left, +Y aft, +Z up; origin = pylon top attachment point (wing contact above the lock)',
       'pylon': PPRE, 'mbd3_lug_top_z': LF, 'brace_extension_m': E, 'brace_gaps_m': ext,
       'triangles_low': len(me.loop_triangles), 'triangles_high': len(H.data.loop_triangles), 'px_per_m_2048': pxm,
       'bbox': [co.min(0).tolist(), co.max(0).tolist()], 'attachments': att, 'locks_3x_fab250': [1, 4, 6],
       'lock_face_z': LF, 'stations': [{'number': a['lock'], 'label': str(a['lock']), 'store': 'fab250'} for a in att['fab250']]}
json.dump(lay, open(CDIR + '/layout.json', 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath='%s/%s_low_work.blend' % (CDIR, CPRE))
shutil.copy(PDIR + '/palette.json', CDIR + '/palette.json')
mdec = {'mbd3': '/home/claude/models/mbd3/scripts/decals.py', 'cn_mer6': '/home/claude/models/cn_mer6/scripts/decals.py'}[DEC]
open(CDIR + '/scripts/decals_combo.py', 'w').write('''"""Decals of the combined mesh: the pylon's own decals + the MBD3's (moved down to the pylon lock)."""
import importlib.util
from mathutils import Matrix


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def build_all():
    obs = list(_load('dec_pyl', %r).build_all())
    mo = _load('dec_mbd3', %r).build_all()
    for o in mo:
        o.matrix_world = Matrix.Translation((0, 0, %r)) @ o.matrix_world
    return obs + list(mo)
''' % (PDIR + '/scripts/decals.py', mdec, LF))
json.dump({'blend': '%s/%s_low_work.blend' % (CDIR, CPRE), 'low': COBJ, 'raw': CDIR + '/textures_lp/raw', 'res': 2048,
           'decals': [CDIR + '/scripts', 'decals_combo', 'build_all'], 'extrusion': 0.012, 'max_ray': 0.03},
          open(CDIR + '/bake_low.json', 'w'), indent=1)
print('saved', CDIR)
