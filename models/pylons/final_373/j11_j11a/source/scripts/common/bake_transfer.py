"""Bake the raw texture passes from a high-poly rack (object HIGH, part materials PAINT/STEEL/...) onto the
low-poly game mesh's UVs (selected-to-active, Cycles CPU).

python3 bake_transfer.py <config.json>
config: {"blend": work .blend, "low": low object name, "raw": output dir, "res": 2048,
         "decals": [module dir, module name, function]  (function builds the decal objects, returns them),
         "extrusion": 0.012, "max_ray": 0.03}
Passes (16-bit PNG + float16 .npy, top row first):
  A  R edge mask (high bevel normal vs normal), G world normal Z, B part id      (EMIT, from HIGH)
  B  object-space noise x3                                                        (EMIT, from HIGH)
  C  ambient occlusion of the high-poly alone (AO node, only local, 10 cm)        (EMIT, from HIGH)
  D  tangent-space normal (high geometry + 2.5 mm rounded edges)                  (NORMAL, from HIGH)
  E  stencil masks R black / G red                                                (EMIT, decals; HIGH emits 0)
  F  height details R raised / G grooves                                          (EMIT, decals; HIGH emits 0)
"""
import sys, os, json, time, importlib
import bpy
import numpy as np
import cv2

CFG = json.load(open(sys.argv[-1]))
RES = CFG.get('res', 2048)
RAW = CFG['raw']
os.makedirs(RAW, exist_ok=True)
EXT, MAXR = CFG.get('extrusion', 0.012), CFG.get('max_ray', 0.03)

bpy.ops.wm.open_mainfile(filepath=CFG['blend'])
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.use_denoising = False
sc.render.bake.margin = 8
sc.render.bake.margin_type = 'EXTEND'
high = bpy.data.objects['HIGH']
low = bpy.data.objects[CFG['low']]
for o in list(sc.objects):
    if o not in (high, low):
        o.hide_render = True
PART = list(high.data.materials)
img = bpy.data.images.new('bake', RES, RES, alpha=False, float_buffer=True)
img.colorspace_settings.name = 'Non-Color'

# low-poly target material: just the active image node
lm = low.data.materials[0]
lm.use_nodes = True
lm.node_tree.nodes.clear()
lt = lm.node_tree.nodes.new('ShaderNodeTexImage'); lt.image = img
lm.node_tree.nodes.active = lt
lo_out = lm.node_tree.nodes.new('ShaderNodeOutputMaterial')
lo_bsdf = lm.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
lm.node_tree.links.new(lo_bsdf.outputs['BSDF'], lo_out.inputs['Surface'])


def reset(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    return nt, nt.nodes.new('ShaderNodeOutputMaterial')


def emit_setup(builder):
    for i, mat in enumerate(PART):
        nt, out = reset(mat)
        col = builder(nt, i)
        em = nt.nodes.new('ShaderNodeEmission')
        nt.links.new(col, em.inputs['Color'])
        nt.links.new(em.outputs['Emission'], out.inputs['Surface'])


def pass_A(nt, i):
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    bev = nt.nodes.new('ShaderNodeBevel'); bev.samples = 8; bev.inputs['Radius'].default_value = 0.004
    dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    nt.links.new(bev.outputs['Normal'], dot.inputs[0]); nt.links.new(geo.outputs['Normal'], dot.inputs[1])
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(dot.outputs['Value'], inv.inputs[1])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.use_clamp = True
    mul.inputs[1].default_value = 6.0
    nt.links.new(inv.outputs[0], mul.inputs[0])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Normal'], sep.inputs[0])
    nz = nt.nodes.new('ShaderNodeMapRange'); nz.inputs['From Min'].default_value = -1.0
    nt.links.new(sep.outputs['Z'], nz.inputs['Value'])
    cc = nt.nodes.new('ShaderNodeCombineColor')
    nt.links.new(mul.outputs[0], cc.inputs[0]); nt.links.new(nz.outputs[0], cc.inputs[1])
    cc.inputs[2].default_value = (i + 0.5) / 16.0
    return cc.outputs['Color']


def pass_B(nt, i):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    cc = nt.nodes.new('ShaderNodeCombineColor')
    for k, (scale, det, rough) in enumerate(((2.5, 4.0, 0.55), (22.0, 6.0, 0.6), (140.0, 2.0, 0.5))):
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = scale
        nz.inputs['Detail'].default_value = det
        nz.inputs['Roughness'].default_value = rough
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        nt.links.new(nz.outputs['Fac'], cc.inputs[k])
    return cc.outputs['Color']


def pass_C(nt, i):
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
    ao.samples = 24
    ao.only_local = True
    ao.inputs['Distance'].default_value = 0.10
    return ao.outputs['AO']


def pass_black(nt, i):
    rgb = nt.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (0, 0, 0, 1)
    return rgb.outputs[0]


def normal_setup():
    for mat in PART:
        nt, out = reset(mat)
        bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
        bev = nt.nodes.new('ShaderNodeBevel'); bev.samples = 8; bev.inputs['Radius'].default_value = 0.0025
        nt.links.new(bev.outputs['Normal'], bsdf.inputs['Normal'])
        nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])


def select(srcs):
    for o in sc.objects:
        o.select_set(False)
    for o in srcs:
        o.select_set(True); o.hide_render = False
    low.select_set(True)
    bpy.context.view_layer.objects.active = low


def bake(name, btype, samples, srcs, **kw):
    t = time.time()
    select(srcs)
    sc.cycles.samples = samples
    img.pixels.foreach_set(np.tile(np.array([0, 0, 0, 1], np.float32), RES * RES))
    bpy.ops.object.bake(type=btype, margin=8, use_clear=True, use_selected_to_active=True,
                        cage_extrusion=EXT, max_ray_distance=MAXR, **kw)
    arr = np.empty(RES * RES * 4, np.float32)
    img.pixels.foreach_get(arr)
    arr = np.ascontiguousarray(arr.reshape(RES, RES, 4)[::-1, :, :3])
    np.save('%s/%s.npy' % (RAW, name), arr.astype(np.float16))
    cv2.imwrite('%s/%s.png' % (RAW, name), (np.clip(arr[..., ::-1], 0, 1) * 65535).astype(np.uint16))
    print('baked %-14s %5.1fs' % (name, time.time() - t), flush=True)


want = os.environ.get('PASSES', 'ABCDEF')
if 'A' in want:
    emit_setup(pass_A); bake('A_edge_nz_id', 'EMIT', 8, [high])
if 'B' in want:
    emit_setup(pass_B); bake('B_noise', 'EMIT', 1, [high])
if 'C' in want:
    emit_setup(pass_C); bake('C_ao', 'EMIT', 16, [high])
if 'D' in want:
    normal_setup(); bake('D_normal', 'NORMAL', 8, [high], normal_space='TANGENT')
if 'E' in want or 'F' in want:
    mdir, mname, fname = CFG['decals']
    sys.path.insert(0, mdir)
    dmod = importlib.import_module(mname)
    dobs = getattr(dmod, fname)()
    emit_setup(pass_black)
    for kind, name in (('stencil', 'E_stencil'), ('height', 'F_height')):
        if name[0] in want:
            bake(name, 'EMIT', 4, [o for o in dobs if o['decal_kind'] == kind] + [high])
print('done')
