"""Game-mesh finalisation for a rack: 2k PBR material, LOD1/LOD2, loaded variant with placeholder stores,
clearance check, exports (.glb, game OBJ + _mat.ini draft), preview renders and a contact sheet.

python3 finalize.py <rack scripts dir> [views]       views: comma list or 'all'
The rack's scripts dir holds rackcfg.py with: RACK_DIR, BLEND, OBJ, PREFIX, TITLE, TEX_DIR, LOD_TARGETS,
  stores(L) -> [(name, matrix)], STORE (dict for stores.build_bomb), RAISE (vertex groups to rotate in the
  loaded variant: [(group, pivot, axis, deg)]), CLOSEUP (dict: dir, target, box), INFO (contact sheet lines),
  optional VIEW_DIRS overrides.
env: NOEXPORT=1, SAMPLES=n, PCT=n
"""
import sys, os, math, json, importlib
sys.path.insert(0, '/home/claude/models/common')
sys.path.insert(0, sys.argv[1])
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import mbdlib as L
import stores
import rackcfg as C

VIEWS = sys.argv[2].split(',') if len(sys.argv) > 2 else ['all']
if 'all' in VIEWS:
    VIEWS = ['front34', 'rear34', 'side', 'top', 'underside', 'closeup', 'stores']
SAMPLES = int(os.environ.get('SAMPLES', '96'))
GAME_UNIT = 67.2
REN = C.RACK_DIR + '/renders'
EXP = C.RACK_DIR + '/export'
os.makedirs(REN, exist_ok=True); os.makedirs(EXP, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=C.BLEND)
sc = bpy.context.scene
rack = bpy.data.objects[C.OBJ]
if getattr(C, 'RENAME', None):        # stencil variants reuse another rack's mesh under their own name
    rack.name = C.RENAME; rack.data.name = C.RENAME
OBJN = rack.name
for o in list(sc.objects):
    if o is not rack:
        bpy.data.objects.remove(o, do_unlink=True)


def img(path, srgb=False):
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    return im


def make_material():
    m = bpy.data.materials.new(C.PREFIX + '_mat')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    P = C.PREFIX.upper()
    tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = img('%s/%s_BaseColor_2k.png' % (C.TEX_DIR, P), True)
    to = nt.nodes.new('ShaderNodeTexImage'); to.image = img('%s/%s_ORM_2k.png' % (C.TEX_DIR, P))
    tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img('%s/%s_Normal_2k.png' % (C.TEX_DIR, P))
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(to.outputs['Color'], sep.inputs['Color'])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 0.6
    nt.links.new(tb.outputs['Color'], mul.inputs['A'])
    nt.links.new(sep.outputs['Red'], mul.inputs['B'])
    nt.links.new(mul.outputs['Result'], bsdf.inputs['Base Color'])
    nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
    nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    g = bpy.data.node_groups.get('glTF Material Output')
    if g is None:
        g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
        g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    gn = nt.nodes.new('ShaderNodeGroup'); gn.node_tree = g
    nt.links.new(sep.outputs['Red'], gn.inputs['Occlusion'])
    return m


MAT = make_material()
rack.data.materials.clear()
rack.data.materials.append(MAT)


# ------------------------------------------------------------------ LODs
def tris(o):
    o.data.calc_loop_triangles()
    return len(o.data.loop_triangles)


def dup(o, name):
    d = o.copy(); d.data = o.data.copy(); d.name = name; d.data.name = name
    sc.collection.objects.link(d)
    return d


def drop_groups(o, groups):
    idx = [o.vertex_groups[g].index for g in groups if g in o.vertex_groups]
    if not idx:
        return
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    dl = bm.verts.layers.deform.active
    kill = [f for f in bm.faces if all(any(gi in v[dl] for gi in idx) for v in f.verts)]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me); bm.free()


def decimate_to(o, target):
    n = tris(o)
    if n <= target:
        return
    md = o.modifiers.new('dec', 'DECIMATE'); md.decimate_type = 'COLLAPSE'; md.ratio = target / n
    md.use_collapse_triangulate = True
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.modifier_apply(modifier=md.name)


lod1 = dup(rack, OBJN + '_lod1'); drop_groups(lod1, ['small1']); decimate_to(lod1, C.LOD_TARGETS[1])
lod2 = dup(rack, OBJN + '_lod2'); drop_groups(lod2, ['small1', 'small2']); decimate_to(lod2, C.LOD_TARGETS[2])
TRIS = {'lod0': tris(rack), 'lod1': tris(lod1), 'lod2': tris(lod2)}
print('triangles', TRIS, flush=True)

# ------------------------------------------------------------------ loaded variant + placeholder stores
loaded = dup(rack, OBJN + '_loaded')
me = loaded.data
for grp, pivot, axis, deg in getattr(C, 'RAISE', []):
    if grp not in loaded.vertex_groups:
        continue
    gi = loaded.vertex_groups[grp].index
    piv = Vector(pivot)
    Rm = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-piv)
    for v in me.vertices:
        if any(g.group == gi for g in v.groups):
            v.co = Rm @ v.co
me.update()
st_objs, bodies = [], []
for item in C.stores(C):
    name, M = item[0], item[1]
    sd = item[2] if len(item) > 2 else C.STORE
    st_objs.append(stores.build_bomb(name, M, **sd))
    kw = dict(sd); kw['with_lugs'] = False
    bodies.append(stores.build_bomb('tmp_' + name, M, **kw))


def bvh(o):
    m = o.data
    m.calc_loop_triangles()
    return BVHTree.FromPolygons([v.co.copy() for v in m.vertices], [tuple(t.vertices) for t in m.loop_triangles])


rb = bvh(loaded)
clear = {b.name[4:]: len(bvh(b).overlap(rb)) for b in bodies}
for i, a in enumerate(bodies):
    for b in bodies[i + 1:]:
        n = len(bvh(a).overlap(bvh(b)))
        if n:
            clear[a.name[4:] + '~' + b.name[4:]] = n
for b in bodies:
    bpy.data.objects.remove(b, do_unlink=True)
print('overlapping triangle pairs (store bodies vs loaded rack / each other):', clear, flush=True)

# ------------------------------------------------------------------ exports
if not os.environ.get('NOEXPORT'):
    def write_obj(path, objs):
        with open(path, 'w') as fh:
            fh.write('# %s - original model. Units: Sea Power game units (1 = 67.2 m)\n' % C.TITLE)
            fh.write('# axes: x = rack right, y = up, z = forward (nose); origin = rack suspension point\n')
            fh.write('mtllib %s.mtl\n' % C.PREFIX.lower())
            vo = to = 0
            for o in objs:
                m = o.data
                m.calc_loop_triangles()
                uvl = m.uv_layers.active.data
                fh.write('o %s\nusemtl %s\n' % (o.name.lower(), C.PREFIX.lower()))
                for v in m.vertices:
                    x, y, z = v.co
                    fh.write('v %.7f %.7f %.7f\n' % (-x / GAME_UNIT, z / GAME_UNIT, -y / GAME_UNIT))
                cn = m.corner_normals
                for t in m.loop_triangles:
                    for li in t.loops:
                        u, vv = uvl[li].uv
                        n = cn[li].vector
                        fh.write('vt %.6f %.6f\nvn %.5f %.5f %.5f\n' % (u, vv, -n.x, n.z, -n.y))
                k = 0
                for t in m.loop_triangles:
                    a = [vo + t.vertices[j] + 1 for j in range(3)]
                    # the axis change (-x, z, -y) is a mirror (det -1): write the corners reversed so the
                    # faces point outward in the game (ALM 3.7.6 winding fix; checked by alm2.objcheck)
                    fh.write('f %d/%d/%d %d/%d/%d %d/%d/%d\n' % (a[0], to + k + 1, to + k + 1, a[2], to + k + 3,
                                                            to + k + 3, a[1], to + k + 2, to + k + 2))
                    k += 3
                vo += len(m.vertices); to += k
        with open(path.replace('.obj', '.mtl'), 'w') as fh:
            fh.write('newmtl %s\nmap_Kd %s_diff.png\n' % (C.PREFIX.lower(), C.PREFIX.lower()))
    write_obj('%s/%s.obj' % (EXP, C.PREFIX.lower()), [rack, lod1, lod2])
    with open('%s/%s_mat.ini' % (EXP, C.PREFIX.lower()), 'w') as fh:
        d = 'assets/alm_racks/'
        fh.write('[Shader]\nPath=Marmoset/Bumped Specular IBL\n[Textures]\n_MainTex=%s%s_diff.png\n'
                 '_SpecTex=%s%s_spec.png\n_BumpMap=%s%s_nrm.png\n' % ((d, C.PREFIX.lower()) * 3))
    for o in sc.objects:
        o.select_set(False)
    rack.select_set(True)
    bpy.context.view_layer.objects.active = rack
    bpy.ops.export_scene.gltf(filepath='%s/%s.glb' % (C.RACK_DIR, C.PREFIX.lower()), export_format='GLB',
                              use_selection=True, export_yup=True, export_apply=True, export_tangents=True)
    print('glb MB', round(os.path.getsize('%s/%s.glb' % (C.RACK_DIR, C.PREFIX.lower())) / 1e6, 1), flush=True)

# ------------------------------------------------------------------ studio
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES
sc.render.resolution_percentage = int(os.environ.get('PCT', '100'))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
world = sc.world or bpy.data.worlds.new('W'); sc.world = world
world.use_nodes = True
wn, wl = world.node_tree.nodes, world.node_tree.links
bg = wn['Background']
tc = wn.new('ShaderNodeTexCoord'); sepw = wn.new('ShaderNodeSeparateXYZ'); ramp = wn.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (0.20, 0.205, 0.21, 1)
ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (0.42, 0.43, 0.44, 1)
mapr = wn.new('ShaderNodeMapRange'); mapr.inputs['From Min'].default_value = -1.0
wl.new(tc.outputs['Generated'], sepw.inputs[0]); wl.new(sepw.outputs['Z'], mapr.inputs['Value'])
wl.new(mapr.outputs[0], ramp.inputs['Fac']); wl.new(ramp.outputs['Color'], bg.inputs['Color'])


def area_light(name, loc, size, power, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.size = size; ld.energy = power; ld.color = color
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (Vector((0, 0, -0.2)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return lo


KEY = area_light('key', (3.5, -3.0, 3.0), 3.0, 1100, (1.0, 0.97, 0.92))
FILL = area_light('fill', (-3.5, -1.5, 1.0), 4.0, 450, (0.9, 0.95, 1.0))
area_light('rim', (0.5, 4.0, 2.5), 2.5, 600)
area_light('under', (1.0, -0.5, -3.0), 4.0, 260)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam); sc.camera = cam
cam.data.sensor_width = 36


def place_lights(cam_loc, tgt):
    off = cam_loc - tgt
    sgn = 1.0 if off.z >= 0 else -1.0
    flat = Vector((off.x, off.y, 0))
    plan = flat.length < 0.2 * off.length
    flat = (Vector((3.0, -2.0, 0)) if plan else flat).normalized() * 4.5
    for lo, ang, z in ((KEY, 40, 3.2), (FILL, -70, 0.6)):
        p = tgt + (Matrix.Rotation(math.radians(ang), 3, 'Z') @ flat) + Vector((0, 0, z * sgn))
        lo.location = p
        lo.rotation_euler = (tgt - p).to_track_quat('-Z', 'Y').to_euler()
        lo.data.energy = (1100 if lo is KEY else 450) * (0.6 if plan else 1.0)


def shoot(name, view_dir, lens=50, ortho=False, up=(0, 0, 1), res=(1600, 900), show=None, margin=1.06,
          target=None, box=None):
    show = show or [OBJN]
    for o in sc.objects:
        if o.type == 'MESH':
            o.hide_render = o.name not in show
    if box:
        pts = [Vector((x, y, z)) for x in box[0] for y in box[1] for z in box[2]]
    else:
        pts = []
        for n in show:
            vs = sc.objects[n].data.vertices
            step = max(1, len(vs) // 4000)
            pts += [vs[i].co.copy() for i in range(0, len(vs), step)]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    tgt = Vector(target) if target else (lo + hi) / 2
    d = Vector(view_dir).normalized()
    zc = -d
    xc = Vector(up).cross(zc).normalized()
    yc = zc.cross(xc)
    Rm = Matrix((xc, yc, zc)).transposed()
    cam.rotation_euler = Rm.to_euler()
    Rinv = Rm.transposed()
    sc.render.resolution_x, sc.render.resolution_y = res
    asp = res[0] / res[1]
    loc = [Rinv @ (c - tgt) for c in pts]
    if ortho:
        cam.data.type = 'ORTHO'
        w = max(max(abs(p.x) for p in loc) * 2, max(abs(p.y) for p in loc) * 2 * asp)
        cam.data.ortho_scale = w * margin
        cam.location = tgt - d * 10.0
        cam.data.clip_end = 30
    else:
        cam.data.type = 'PERSP'; cam.data.lens = lens
        tx = (cam.data.sensor_width / 2) / lens
        ty = tx / asp
        dist = 0.1
        for p in loc:
            dist = max(dist, p.z + abs(p.x) * margin / tx, p.z + abs(p.y) * margin / ty)
        cam.location = tgt - d * dist
    place_lights(cam.location.copy(), tgt)
    sc.render.filepath = '%s/%s_%s.png' % (REN, C.PREFIX.lower(), name)
    bpy.ops.render.render(write_still=True)
    print('rendered', name, flush=True)


VD = {'front34': (-0.80, 0.50, -0.33), 'rear34': (0.80, -0.50, -0.30), 'stores': (-0.80, 0.50, -0.30)}
VD.update(getattr(C, 'VIEW_DIRS', {}))
if 'front34' in VIEWS:
    shoot('front34', VD['front34'], 42)
if 'rear34' in VIEWS:
    shoot('rear34', VD['rear34'], 42)
if 'side' in VIEWS:
    shoot('side', (-1, 0, 0), ortho=True)
if 'top' in VIEWS:
    shoot('top', (0, 0, -1), ortho=True, up=(-1, 0, 0))
if 'underside' in VIEWS:
    shoot('underside', (0, 0, 1), ortho=True, up=(1, 0, 0))
if 'closeup' in VIEWS:
    cu = C.CLOSEUP
    shoot('closeup', cu['dir'], cu.get('lens', 50), res=(1600, 1000), target=cu['target'], box=cu['box'])
if 'stores' in VIEWS:
    shoot('with_stores', VD['stores'], 40, show=[loaded.name] + [o.name for o in st_objs])

json.dump({'triangles': TRIS, 'overlaps': clear}, open(C.RACK_DIR + '/final_stats.json', 'w'), indent=1)
if not os.environ.get('NOEXPORT'):
    for o in [lod1, lod2, loaded] + st_objs:
        o.hide_render = True
    bpy.ops.wm.save_as_mainfile(filepath='%s/%s.blend' % (C.RACK_DIR, C.PREFIX.lower()))
print('finished')
