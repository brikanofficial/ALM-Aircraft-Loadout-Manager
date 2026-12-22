"""Small bpy helpers: numpy mesh -> object (game frame -> Blender frame), cameras, workbench renders."""
import bpy, math
import numpy as np
from mathutils import Vector, Matrix

def g2b(V):
    """game (x right, y up, z fwd) meters -> Blender (X = left, Y = aft, Z = up)."""
    V = np.asarray(V, float)
    return np.stack([-V[:, 0], -V[:, 2], V[:, 1]], 1)

def mesh_obj(name, V, F, mat=None, flip=True, smooth=False):
    me = bpy.data.meshes.new(name)
    F = np.asarray(F)
    if flip:
        F = F[:, ::-1]
    me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in f) for f in F])
    me.validate(); me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if mat:
        o.data.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return o

def flat_mat(name, rgb, rough=0.6, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    pb = m.node_tree.nodes['Principled BSDF']
    pb.inputs['Base Color'].default_value = (*rgb, 1)
    pb.inputs['Roughness'].default_value = rough
    pb.inputs['Metallic'].default_value = metal
    m.diffuse_color = (*rgb, 1)
    return m

def camera(target, direction, ortho=None, dist=12.0, lens=50, name='CAM'):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new(name)
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else:
        cd.lens = lens
    cd.clip_end = 500
    cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam)
    d = Vector(direction).normalized()
    cam.location = Vector(target) + d * dist
    rot = (-d).to_track_quat('-Z', 'Y')
    cam.rotation_euler = rot.to_euler()
    sc.camera = cam
    return cam

def workbench(res=(1600, 1000)):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'
    sh.show_cavity = True; sh.show_object_outline = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.film_transparent = False
    sc.world = sc.world or bpy.data.worlds.new('W')

def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
