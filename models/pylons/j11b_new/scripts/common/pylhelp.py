"""Shared pylon build helpers (bar, hidden-face removal + UV unwrap/pack)."""
import math
import bpy, bmesh
from mathutils import Vector
import mbdlib as L
from mbdlib import box_minmax
PAINT = 0


def bar(A, B, w, t, ch=0.0, mat=PAINT):
    u = (B - A)
    Lg = u.length
    M = L.T(*A) @ Vector((0, 0, 1)).rotation_difference(u.normalized()).to_matrix().to_4x4()
    return box_minmax(-t / 2, t / 2, -w / 2, w / 2, 0.0, Lg, ch), mat, M


def uv_and_cleanup(low, high, rotate_method='ANY', margin=0.002, bands=None):
    me = low.data
    for o in (high, low):
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data); bm.free()
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new(); bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(bm)
    kill = []
    for f in bm.faces:
        c = f.calc_center_median(); nrm = f.normal
        pts = [c] + [c + (v.co - c) * 0.85 for v in f.verts]

        def covered(p):
            loc, hn, idx, dist = tree.ray_cast(p + nrm * 0.0005, nrm, 0.30)
            return loc is not None and (dist < 0.003 or hn.dot(nrm) > 0.2)
        if all(covered(p) for p in pts):
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me); bm.free()
    print('hidden LOW faces removed:', len(kill))
    for o in bpy.context.scene.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = low
    low.select_set(True)
    gi = low.vertex_groups['uvA'].index
    uvA = {v.index for v in me.vertices if any(g.group == gi for g in v.groups)}
    cuts = [-1e9] + sorted(bands or []) + [1e9]
    for sel_a, ang in ((True, 35), (False, 60)):
        for b0, b1 in zip(cuts[:-1], cuts[1:]):
            bm = bmesh.new(); bm.from_mesh(me)
            any_sel = False
            for f in bm.faces:
                yc = f.calc_center_median().y
                f.select = (all(v.index in uvA for v in f.verts) == sel_a) and (b0 <= yc < b1 or not sel_a)
                any_sel |= f.select
            bm.to_mesh(me); bm.free()
            if not any_sel or (not sel_a and b0 > -1e9):
                continue
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.uv.smart_project(angle_limit=math.radians(ang), island_margin=0.0, area_weight=0.0,
                                     correct_aspect=True, scale_to_bounds=False)
            bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, rotate_method=rotate_method, margin=margin, margin_method='FRACTION', shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    me.calc_loop_triangles(); high.data.calc_loop_triangles()
    bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.active
    A3 = sum(f.calc_area() for f in bm.faces)
    AU = sum(abs(sum(l[uvl].uv.x * l.link_loop_next[uvl].uv.y - l.link_loop_next[uvl].uv.x * l[uvl].uv.y
                     for l in f.loops)) / 2 for f in bm.faces)
    bm.free()
    return AU, 2048 * math.sqrt(AU / A3)


