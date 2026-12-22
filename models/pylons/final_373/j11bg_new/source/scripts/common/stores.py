"""Plain placeholder stores (clearly not detailed models) for scale renders and clearance checks."""
import math
import bpy
from mathutils import Matrix, Vector
import mbdlib as L


def placeholder_material():
    m = bpy.data.materials.get('PLACEHOLDER_store')
    if m:
        return m
    m = bpy.data.materials.new('PLACEHOLDER_store')
    m.use_nodes = True
    pb = m.node_tree.nodes['Principled BSDF']
    pb.inputs['Base Color'].default_value = (0.045, 0.055, 0.040, 1)
    pb.inputs['Roughness'].default_value = 0.6
    return m


def bomb_parts(length, diam, lug_from_nose, lug_spacing=0.25, nose=0.28, ring=True):
    """Body revolved about local +Z (distance from the nose); fins + tail ring; lugs drawn in (s, height)."""
    R_ = diam / 2
    prof = [(0.0, 0.0), (0.0, 0.11 * R_ * 2)]
    ln = nose * length
    for k in range(1, 9):
        s_ = ln * k / 8
        prof.append((s_, prof[1][1] + (R_ - prof[1][1]) * math.sin(math.pi / 2 * s_ / ln) ** 0.8))
    tail0 = 0.69 * length
    prof += [(tail0, R_), (0.78 * length, 0.83 * R_), (0.86 * length, 0.57 * R_), (0.875 * length, 0.0)]
    body = [L.revolve(prof, 32)]
    for k in range(4):
        fin = L.box_minmax(-0.003, 0.003, 0.35 * R_, R_ - 0.004, 0.78 * length, length)
        body.append(L.xform(fin, Matrix.Rotation(math.pi / 4 + k * math.pi / 2, 4, 'Z')))
    if ring:
        body.append(L.revolve([(0.92 * length, R_ - 0.004), (length, R_ - 0.004)], 32, False, False))
        body.append(L.revolve([(length, R_ - 0.012), (0.92 * length, R_ - 0.012)], 32, False, False))
    lugs = []
    for dy in (-lug_spacing / 2, lug_spacing / 2):
        c = lug_from_nose + dy
        eye = [(c - 0.018, R_ - 0.01), (c + 0.018, R_ - 0.01)] + L.circle_pts(c, R_ + 0.020, 0.018, 9, 0.0, math.pi)
        lugs.append(L.prism(eye, -0.005, 0.005, holes=[L.circle_pts(c, R_ + 0.020, 0.009, 10)], plane='YZ'))
    return body, lugs


def build_bomb(name, M, length, diam, lug_from_nose, lug_spacing=0.25, with_lugs=True, nose_dir=-1):
    """M places the bomb's mid-lug axis point; nose toward world -Y (nose_dir=-1) in M's frame."""
    body, lugs = bomb_parts(length, diam, lug_from_nose, lug_spacing)
    B = L.Builder()
    Mb = M @ Matrix.Translation((0, -lug_from_nose, 0))
    for p in body:
        B.add(p, 0, Mb @ Matrix.Rotation(math.radians(-90), 4, 'X'), smooth=True)
    if with_lugs:
        for p in lugs:
            B.add(p, 0, Mb)
    o = B.to_object(name, [placeholder_material()])
    o.data.set_sharp_from_angle(angle=math.radians(40))
    return o
