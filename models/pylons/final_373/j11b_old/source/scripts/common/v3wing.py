"""On-wing preview renders (Cycles) for the J-11 family pylons v3 (ALM 3.7.3 final), with the base game's own
FAB-250 / FAB-500 meshes.

python3 v3wing.py <type> <scene> <views> <samples> <out dir>
type:  old (J-11B.obj; J-11B / J-11BH transition beam + BD3-USK-type holder) | new (J-11B.obj; J-11BG / J-11BHG
       J-16-type pylon) | j11 (j-11.obj = j-11a.obj; Su-27SK transition beam + BD3-USK-A-type holder)
scene: empty | mbd3 (combined pylon + MBD3, 3 x FAB-250 on locks 1, 4, 6) | single250 | single500 |
       alm371 (ALM 3.7.1: MBD3 against the wing, no pylon)
views: comma list of q34, q34l, side, front, below, photo (af-specific photo match), under (R08 match)
Airframes and stores are read only (local previews, never shipped).
"""
import sys, os, math, json
sys.path.insert(0, '/home/claude/models/common'); sys.path.insert(0, '/home/claude/models/pyl_j11b/scripts')
import bpy
from mathutils import Vector, Matrix
import bhelp as H
import v2scene as S

TYPE, SCENE, VIEWS, SAMPLES, OUT = sys.argv[-5], sys.argv[-4], sys.argv[-3].split(','), int(sys.argv[-2]), sys.argv[-1]
os.makedirs(OUT, exist_ok=True)
CFG = {'old': {'af': 'j11b', 'dir': '/home/claude/models/v3/old', 'pyl': ('alm_pyl_j11b_w', 'ALM_PYL_J11B_W'),
               'combo': ('alm_rk_j11b_pyl_mbd3', 'ALM_RK_J11B_PYL_MBD3'), 'alm371_place': 0.4415},
       'new': {'af': 'j11b', 'dir': '/home/claude/models/v3/new', 'pyl': ('alm_pyl_j11b_new_w', 'ALM_PYL_J11B_NEW_W'),
               'combo': ('alm_rk_j11b_new_pyl_mbd3', 'ALM_RK_J11B_NEW_PYL_MBD3'), 'alm371_place': 0.4415},
       'j11': {'af': 'j11', 'dir': '/home/claude/models/v3/j11', 'pyl': ('alm_pyl_j11_w', 'ALM_PYL_J11_W'),
               'combo': ('alm_rk_j11_pyl_mbd3', 'ALM_RK_J11_PYL_MBD3'), 'alm371_place': 0.5281}}[TYPE]
AFN = CFG['af']
LAY = json.load(open(CFG['dir'] + '/layout.json'))
CLAY = json.load(open(CFG['dir'] + '/combo/layout.json'))
R = {'fab250': 0.1346, 'fab500': 0.1899}
Y_GROUND = -2.432          # effective ground at the wing stations (from ALM 3.7.1 ground_m, see PYLON_PLAN.md)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def append(path, names):
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = [n for n in names if n in src.objects]
    out = []
    for o in dst.objects:
        sc.collection.objects.link(o); o.hide_render = False; o.hide_viewport = False
        for m in list(o.modifiers):
            o.modifiers.remove(m)
        out.append(o)
    return out


af_mat = bpy.data.materials.new('airframe'); af_mat.use_nodes = True
pb = af_mat.node_tree.nodes['Principled BSDF']
pb.inputs['Base Color'].default_value = (0.36, 0.38, 0.41, 1); pb.inputs['Roughness'].default_value = 0.62
S.airframe(AFN, ('hull', 'elevator'), af_mat)

lowest = []


def note_lowest(o):
    bpy.context.view_layer.update()
    ys = [(o.matrix_world @ v.co).z for v in o.data.vertices]
    lowest.append(min(ys))


if SCENE in ('empty', 'single250', 'single500'):
    p = append('%s/%s.blend' % (CFG['dir'], CFG['pyl'][0]), [CFG['pyl'][1]])[0]
    p.name = 'PYL_W1S5'; S.place(p, AFN, 'W1S5')
    q = S.link_copy(p, 'PYL_W1S6'); S.place(q, AFN, 'W1S6')
    note_lowest(p)
    if SCENE != 'empty':
        kind = 'fab250' if SCENE == 'single250' else 'fab500'
        z = LAY['lock_face_z'] - LAY.get('lug_allow', 0.041) - R[kind]
        for st in ('W1S5', 'W1S6'):
            o = S.game_store('%s_%s' % (kind, st), kind, Matrix.Translation(S.pylon_origin(AFN, st) + Vector((0, 0, z))))
            note_lowest(o)
elif SCENE == 'mbd3':
    p = append('%s/combo/%s.blend' % (CFG['dir'], CFG['combo'][0]), [CFG['combo'][1]])[0]
    p.name = 'COMBO_W1S5'; S.place(p, AFN, 'W1S5')
    q = S.link_copy(p, 'COMBO_W1S6'); S.place(q, AFN, 'W1S6')
    for st in ('W1S5', 'W1S6'):
        for row in CLAY['attachments']['fab250']:
            if row['lock'] in (1, 4, 6):
                M = Matrix.Translation(S.pylon_origin(AFN, st) + Vector(row['axis_b'])) @ Matrix.Rotation(math.radians(row['rot_game_z']), 4, 'Y')
                o = S.game_store('fab250_%s_%d' % (st, row['lock']), 'fab250', M)
                if st == 'W1S5':
                    note_lowest(o)
elif SCENE == 'alm371':
    m = append('/home/claude/models/mbd3/mbd3_u6_68.blend', ['MBD3_U6_68'])[0]
    for st in ('W1S5', 'W1S6'):
        o = m if st == 'W1S5' else S.link_copy(m, 'MBD3_W1S6')
        o.location = S.station_point(AFN, st) + Vector((0, 0, CFG['alm371_place']))
        for row in CLAY['attachments']['fab250']:
            if row['lock'] in (1, 4, 6):
                ax = Vector(row['axis_b']) - Vector((0, 0, CLAY['mbd3_lug_top_z']))
                M = Matrix.Translation(o.location + ax) @ Matrix.Rotation(math.radians(row['rot_game_z']), 4, 'Y')
                s_ = S.game_store('fab250_%s_%d' % (st, row['lock']), 'fab250', M)
                if st == 'W1S5':
                    note_lowest(s_)
if lowest:
    print('lowest point z %.3f m -> ground clearance %.3f m' % (min(lowest), min(lowest) - Y_GROUND), flush=True)
    json.dump({'type': TYPE, 'af': AFN, 'scene': SCENE, 'lowest_z': min(lowest), 'clearance_m': min(lowest) - Y_GROUND},
              open('%s/clearance_%s_%s.json' % (OUT, TYPE, SCENE), 'w'))

# ------------------------------------------------------------------ world, lights, camera (as v1 render_wing.py)
sc.render.resolution_percentage = int(os.environ.get('PCT', '100'))
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
wn, wl = world.node_tree.nodes, world.node_tree.links
bg = wn['Background']
tc = wn.new('ShaderNodeTexCoord'); sep = wn.new('ShaderNodeSeparateXYZ'); ramp = wn.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.30; ramp.color_ramp.elements[0].color = (0.16, 0.17, 0.18, 1)
ramp.color_ramp.elements[1].position = 0.80; ramp.color_ramp.elements[1].color = (0.50, 0.56, 0.64, 1)
mr = wn.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1.0
wl.new(tc.outputs['Generated'], sep.inputs[0]); wl.new(sep.outputs['Z'], mr.inputs['Value'])
wl.new(mr.outputs[0], ramp.inputs['Fac']); wl.new(ramp.outputs['Color'], bg.inputs['Color'])
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.2; sun.data.angle = math.radians(3)
sun.rotation_euler = (math.radians(35), math.radians(-25), math.radians(30))
fill = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'SUN')); sc.collection.objects.link(fill)
fill.data.energy = 2.0; fill.rotation_euler = (math.radians(150), math.radians(20), math.radians(-60))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.sensor_width = 36; cam.data.clip_end = 400; cam.data.clip_start = 0.05


def look(target, frm, lens=50, ortho=None, up=(0, 0, 1), res=(1600, 1000)):
    target, frm = Vector(target), Vector(frm)
    d = (target - frm).normalized(); zc = -d
    xc = Vector(up).cross(zc).normalized(); yc = zc.cross(xc)
    cam.rotation_euler = Matrix((xc, yc, zc)).transposed().to_euler(); cam.location = frm
    if ortho:
        cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
    else:
        cam.data.type = 'PERSP'; cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = res


t5 = S.pylon_origin(AFN, 'W1S5') + Vector((0, 0, -0.30))
t6 = S.pylon_origin(AFN, 'W1S6') + Vector((0, 0, -0.30))
big = SCENE in ('mbd3', 'alm371')
shots = {
    'q34': lambda: look(t5, t5 + Vector((-2.6, -4.6, -2.2)), 50),
    'q34l': lambda: look(t6, t6 + Vector((2.8, 4.4, -2.3)), 50),
    'side': lambda: look(t5 + Vector((0, 0.15, -0.25 if big else -0.15)), t5 + Vector((-12, 0.15, -0.15)), ortho=(4.9 if big else 3.8), res=(1600, 900)),
    'front': lambda: look(Vector((0, 0, -0.4)), Vector((0, -40, -0.4)), ortho=11.5, res=(1600, 800)),
    'below': lambda: look(Vector((0, 2.0, 0)), Vector((0, 2.0, -40)), ortho=11.0, up=(0, -1, 0), res=(1600, 1000)),
    # straight up at the right pylon (R08 view)
    'under': lambda: look(t5, t5 + Vector((0, 0.6, -3.2)), 45, up=(0, -1, 0), res=(900, 1400)),
}
if TYPE == 'old':
    # R42 (Commons J-11B 70605, Changchun 2025): low, ahead of the RIGHT wing (starboard-front quarter), looking back
    shots['photo'] = lambda: look(t5 + Vector((1.0, 1.2, -0.10)), t5 + Vector((-3.0, -9.0, -0.50)), 48, res=(1400, 850))
    # WT forum fa0a (70605 left side, PL-12 launcher under the beam): from the left, slightly ahead
    shots['photo2'] = lambda: look(t6 + Vector((0.4, 0.4, -0.25)), t6 + Vector((9.0, -3.4, -1.0)), 70, res=(1400, 600))
elif AFN == 'j11b':
    # R22 (J-11BG static, Changchun 2023): low, from the left side ahead of the wing; R24: from the cockpit back to the left wing
    shots['photo'] = lambda: look(t6 + Vector((-0.2, 0.3, 0.05)), t6 + Vector((7.5, -5.5, -1.0)), 85, res=(1220, 500))
    shots['photo2'] = lambda: look(t6 + Vector((0.3, 0.9, -0.25)), Vector((1.25, -5.4, 0.80)), 24, res=(950, 600))
else:
    # R45 / R29 (Su-27UBK static, Changchun 2025): low view from ahead of the RIGHT wing (starboard-front quarter)
    shots['photo'] = lambda: look(t5 + Vector((0.5, 0.5, 0.0)), t5 + Vector((2.4, -14.0, -0.9)), 50, res=(1400, 850))
for v in VIEWS:
    shots[v]()
    sc.render.filepath = '%s/%s_%s_%s.png' % (OUT, TYPE, SCENE, v)
    bpy.ops.render.render(write_still=True)
    print('rendered', TYPE, SCENE, v, flush=True)
