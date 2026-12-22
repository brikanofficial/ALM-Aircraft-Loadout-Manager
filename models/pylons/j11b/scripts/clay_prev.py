import sys, math
sys.path.insert(0, '/home/claude/models/pyl_j11b/scripts')
import bpy
from mathutils import Vector
import bhelp as H
which = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath='/home/claude/models/pyl_j11b/alm_pyl_j11b_w_low_work.blend')
sc = bpy.context.scene
for o in sc.objects:
    o.hide_render = (o.name != which)
cols = [(0.62, 0.65, 0.68), (0.35, 0.36, 0.38), (0.75, 0.75, 0.72), (0.08, 0.08, 0.08), (0.1, 0.1, 0.1), (0.05, 0.05, 0.05), (0.3, 0.32, 0.2), (0.9, 0.9, 0.9), (0.45, 0.5, 0.35)]
for i, m in enumerate(bpy.data.objects[which].data.materials):
    m.diffuse_color = (*cols[i % len(cols)], 1)
H.workbench((1400, 700))
sc.display.shading.show_backface_culling = False
out = []
for nm, d, ortho, tgt in (('side', (1, 0, 0), 2.8, (0, 0.05, -0.15)), ('front', (0, -1, 0), 0.7, (0, 0, -0.17)), ('below', (0, 0, -1), 2.8, (0, 0.05, -0.15)),
                          ('q34', (0.7, -0.8, -0.45), None, (0, 0, -0.18)), ('lock', (0.55, -0.35, -0.75), None, (0, 0.0, -0.33))):
    for o in [o for o in bpy.data.objects if o.type == 'CAMERA']:
        bpy.data.objects.remove(o)
    if nm == 'lock':
        H.camera(tgt, d, dist=1.1, lens=50)
    else:
        H.camera(tgt, d, ortho=ortho, dist=6 if ortho else 3.4, lens=45)
    if d == (0, 0, -1):
        cam = sc.camera; cam.rotation_euler = (math.pi, 0, math.pi / 2)
    H.render('/home/claude/models/pyl_j11b/wip/clay_%s_%s.png' % (which, nm))
