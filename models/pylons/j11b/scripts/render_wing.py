"""On-wing preview renders (Cycles): the textured pylon on the J-11B wing at W1S5 / W1S6.

python3 render_wing.py <scene> <views> [samples]
scene: empty | mbd3 | single | alm371 (ALM 3.7.1: MBD3 raised 0.44 m, no pylon)
views: comma list of q34, q34l, side, front, below, wide, photo_j11b, photo_j16
The airframe is the PLAAF Aircraft Pack's J-11B.obj (read only, used for the fit and these previews; not shipped).
"""
import sys, os, math, json
sys.path.insert(0, '/home/claude/models/pyl_j11b/scripts'); sys.path.insert(0, '/home/claude/models/common')
import bpy, bmesh
from mathutils import Vector, Matrix
import bhelp as H
import scene as S
import stores

SCENE, VIEWS = sys.argv[-3], sys.argv[-2].split(',')
SAMPLES = int(sys.argv[-1])
OUT = '/home/claude/models/pyl_j11b/renders/wing'
os.makedirs(OUT, exist_ok=True)
LAY = S.LAY
PYL_BLEND = '/home/claude/models/pyl_j11b/alm_pyl_j11b_w.blend'
MBD3_BLEND = '/home/claude/models/mbd3/mbd3_u6_68.blend'
FAB = dict(length=1.60, diam=0.325, lug_from_nose=0.75, lug_spacing=0.25)     # FAB-250 M54 placeholder (as the MBD3 previews)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def append(path, names):
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = [n for n in names if n in src.objects]
    out = []
    for o in dst.objects:
        sc.collection.objects.link(o)
        o.hide_render = False
        out.append(o)
    return out


def extend_braces(o, dist):
    """Screw + pad of each sway brace (vertex group brace_screw) moved out along the screw axis (MBD3 setting)."""
    me = o.data.copy(); o.data = me
    gi = o.vertex_groups['brace_screw'].index
    dx, dz = LAY['pad_dir_xz']
    for v in me.vertices:
        if any(g.group == gi for g in v.groups):
            sx = 1.0 if v.co.x > 0 else -1.0
            v.co.x += sx * dx * dist
            v.co.z += dz * dist
    me.update()


# ------------------------------------------------------------------ objects
af_mat = bpy.data.materials.new('airframe')
af_mat.use_nodes = True
pb = af_mat.node_tree.nodes['Principled BSDF']
pb.inputs['Base Color'].default_value = (0.36, 0.38, 0.41, 1)
pb.inputs['Roughness'].default_value = 0.62
S.airframe(('hull', 'elevator'), af_mat)

pylons = {}
if SCENE != 'alm371':
    p = append(PYL_BLEND, ['ALM_PYL_J11B_W'])[0]
    for k in list(p.modifiers):
        p.modifiers.remove(k)
    if SCENE == 'mbd3':
        extend_braces(p, LAY['mbd3_screw_extension'])
    p.name = 'PYL_W1S5'
    S.place(p, 'W1S5')
    q = S.link_copy(p, 'PYL_W1S6')
    S.place(q, 'W1S6')
    pylons = {'W1S5': p, 'W1S6': q}


def hang_mbd3(st, dz):
    obs = append(MBD3_BLEND, ['MBD3_U6_68_loaded'] + ['PLACEHOLDER_FAB250_%d' % i for i in range(1, 7)])
    e = bpy.data.objects.new('MBD3_' + st, None); sc.collection.objects.link(e)
    for o in obs:
        o.parent = e
    S.place(e, st, dz)
    return e


if SCENE in ('mbd3', 'alm371'):
    for st in ('W1S5', 'W1S6'):
        if SCENE == 'mbd3':
            hang_mbd3(st, LAY['mbd3_lug_top_z'])
        else:   # ALM 3.7.1: rack pivot at station + 0.442 m, i.e. 0.442 - 0.508 below the wing contact point
            hang_mbd3(st, (-0.222 + 0.442) - LAY['wing_underside_game_y'])
if SCENE == 'single':
    for st in ('W1S5', 'W1S6'):
        b = stores.build_bomb('FAB250_' + st, Matrix.Translation((0, 0, LAY['store_top_z'] - FAB['diam'] / 2)), **FAB)
        S.place(b, st)

# ------------------------------------------------------------------ world, lights, camera
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
world = bpy.data.worlds.new('W'); sc.world = world
world.use_nodes = True
wn, wl = world.node_tree.nodes, world.node_tree.links
bg = wn['Background']
tc = wn.new('ShaderNodeTexCoord'); sep = wn.new('ShaderNodeSeparateXYZ'); ramp = wn.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.30; ramp.color_ramp.elements[0].color = (0.16, 0.17, 0.18, 1)
ramp.color_ramp.elements[1].position = 0.80; ramp.color_ramp.elements[1].color = (0.50, 0.56, 0.64, 1)
mr = wn.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1.0
wl.new(tc.outputs['Generated'], sep.inputs[0]); wl.new(sep.outputs['Z'], mr.inputs['Value'])
wl.new(mr.outputs[0], ramp.inputs['Fac']); wl.new(ramp.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = 1.0
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.2; sun.data.angle = math.radians(3)
sun.rotation_euler = (math.radians(35), math.radians(-25), math.radians(30))
fill = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'SUN')); sc.collection.objects.link(fill)
fill.data.energy = 2.0
fill.rotation_euler = (math.radians(180 - 30), math.radians(20), math.radians(-60))   # from below
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.sensor_width = 36
cam.data.clip_end = 400


def look(target, frm, lens=50, ortho=None, up=(0, 0, 1), res=(1600, 1000)):
    target, frm = Vector(target), Vector(frm)
    d = (target - frm).normalized()
    zc = -d
    xc = Vector(up).cross(zc).normalized()
    yc = zc.cross(xc)
    cam.rotation_euler = Matrix((xc, yc, zc)).transposed().to_euler()
    cam.location = frm
    if ortho:
        cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
    else:
        cam.data.type = 'PERSP'; cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = res


t5 = Vector(S.pylon_origin('W1S5')) + Vector((0, 0, -0.30))
t6 = Vector(S.pylon_origin('W1S6')) + Vector((0, 0, -0.30))
shots = {
    # right wing pylon (W1S5, Blender X < 0) from front, outboard, below
    'q34': lambda: look(t5, t5 + Vector((-2.6, -4.6, -2.2)), 50),
    # left wing pylon from rear, inboard, below
    'q34l': lambda: look(t6, t6 + Vector((-2.8, 4.4, -2.3)), 50),
    'side': lambda: look(t5 + Vector((0, 0.15, -0.15)), t5 + Vector((-12, 0.15, -0.15)), ortho=(4.7 if SCENE in ('mbd3', 'alm371') else 3.6), res=(1600, 900)),
    'front': lambda: look(Vector((0, 0, -0.4)), Vector((0, -40, -0.4)), ortho=11.5, res=(1600, 800)),
    'below': lambda: look(Vector((0, 2.0, 0)), Vector((0, 2.0, -40)), ortho=11.0, up=(0, -1, 0), res=(1600, 1000)),
    'wide': lambda: look(Vector((0, -1.0, -0.2)), Vector((-9.5, -14.0, -6.5)), 45),
    # match the user's photos
    'photo_j11b': lambda: look(Vector((0.8, -1.0, -0.4)), Vector((15.0, -25.0, -9.5)), 50, up=(0.38, 0, 1), res=(1280, 869)),
    'photo_j16': lambda: look(Vector((0.5, -1.0, -0.3)), Vector((14.0, -13.0, -3.5)), 50, res=(1200, 750)),
}
for v in VIEWS:
    shots[v]()
    sc.render.filepath = '%s/wing_%s_%s.png' % (OUT, SCENE, v)
    bpy.ops.render.render(write_still=True)
    print('rendered', SCENE, v, flush=True)
