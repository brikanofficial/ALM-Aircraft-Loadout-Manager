"""Clay fit check of a pylon low mesh on its airframe. python3 v2fit.py <work.blend> <object> <airframe> <out prefix> [store kind] [store axis z]"""
import sys, math
sys.path.insert(0, '/home/claude/models/common'); sys.path.insert(0, '/home/claude/models/pyl_j11b/scripts')
import bpy
from mathutils import Vector, Matrix
import bhelp as H, v2scene as S
blend, objn, af, out = sys.argv[1:5]
kind = sys.argv[5] if len(sys.argv) > 5 else None
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.name != objn:
        bpy.data.objects.remove(o)
pyl = bpy.data.objects[objn]
pyl.data.materials.clear(); pyl.data.materials.append(H.flat_mat('pyl', (0.15, 0.55, 0.6)))
S.place(pyl, af, 'W1S5'); p2 = S.link_copy(pyl, 'PYL_L'); S.place(p2, af, 'W1S6')
S.airframe(af, ('hull', 'elevator'), H.flat_mat('af', (0.6, 0.62, 0.65)))
if kind:
    zax = float(sys.argv[6])
    for st in ('W1S5', 'W1S6'):
        S.game_store('ST_' + st, kind, Matrix.Translation(S.pylon_origin(af, st) + Vector((0, 0, zax))))
H.workbench((1600, 900)); sc.display.shading.show_backface_culling = False
t5 = S.pylon_origin(af, 'W1S5')
for nm, d, ortho, tgt, dist in (('side', (1, 0, 0), 4.5, t5 + Vector((0, 0.3, -0.2)), 20), ('front', (0, -1, 0), 3.0, t5 + Vector((0, 0, -0.3)), 20),
                                 ('below', (0, 0, -1), 6.0, t5, 20), ('q34', (0.9, -1.0, -0.55), None, t5 + Vector((0, 0, -0.2)), 5.5)):
    for o in [o for o in bpy.data.objects if o.type == 'CAMERA']: bpy.data.objects.remove(o)
    H.camera(tgt, d, ortho=ortho, dist=dist, lens=40)
    if nm == 'below': sc.camera.rotation_euler = (math.pi, 0, math.pi / 2)
    H.render('%s_%s.png' % (out, nm))
