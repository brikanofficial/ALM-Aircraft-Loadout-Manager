"""Small geometry toolkit for the MBD3-U6-68 build (pure bpy/mathutils, no add-ons).

A Part is (verts: list[Vector], faces: list[tuple[int]]).  Parts are transformed and appended to a
Builder that keeps one vertex/face list with a material index per face and named vertex groups,
then becomes one Blender mesh object.

Blender frame used everywhere: +X = rack LEFT side, +Y = aft (nose at -Y), +Z = up, meters.
"""
import math
import bmesh
import bpy
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon


# ----------------------------------------------------------------------------------------- builder
class Builder:
    def __init__(self):
        self.v, self.f, self.m, self.smooth = [], [], [], []
        self.groups = {}          # name -> set(vertex index)

    def add(self, part, mat, M=None, smooth=False, group=None):
        verts, faces = part
        M = M or Matrix.Identity(4)
        flip = M.to_3x3().determinant() < 0          # mirrored placement: keep normals pointing outward
        o = len(self.v)
        self.v.extend(M @ Vector(p) for p in verts)
        for fc in faces:
            self.f.append(tuple(i + o for i in (reversed(fc) if flip else fc)))
            self.m.append(mat)
            self.smooth.append(smooth)
        if group:
            self.groups.setdefault(group, set()).update(range(o, len(self.v)))
        return range(o, len(self.v))

    def to_object(self, name, materials, collection=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in self.v], [], self.f)
        me.validate(clean_customdata=False)
        for mat in materials:
            me.materials.append(mat)
        me.polygons.foreach_set("material_index", self.m)
        me.polygons.foreach_set("use_smooth", self.smooth)
        ob = bpy.data.objects.new(name, me)
        (collection or bpy.context.scene.collection).objects.link(ob)
        for g, idx in self.groups.items():
            vg = ob.vertex_groups.new(name=g)
            vg.add(sorted(idx), 1.0, 'REPLACE')
        return ob


# ----------------------------------------------------------------------------------------- matrices
def T(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def R(axis, deg):
    return Matrix.Rotation(math.radians(deg), 4, axis)


def frame(origin, xaxis, yaxis, zaxis):
    """Matrix whose columns are the given axes (local -> world)."""
    M = Matrix.Identity(4)
    for i, a in enumerate((xaxis, yaxis, zaxis)):
        a = Vector(a)
        M[0][i], M[1][i], M[2][i] = a
    M[0][3], M[1][3], M[2][3] = origin
    return M


# ----------------------------------------------------------------------------------------- primitives
def _bm_to_part(bm):
    bm.verts.index_update()
    verts = [v.co.copy() for v in bm.verts]
    faces = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return verts, faces


def box(sx, sy, sz, cx=0.0, cy=0.0, cz=0.0, chamfer=0.0):
    """Axis-aligned box of full sizes sx, sy, sz centered at (cx, cy, cz); optional edge chamfer."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if chamfer > 0:
        c = min(chamfer, 0.45 * min(sx, sy, sz))
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=c, segments=1, affect='EDGES',
                        profile=0.5, clamp_overlap=True)
    bmesh.ops.translate(bm, vec=(cx, cy, cz), verts=bm.verts)
    return _bm_to_part(bm)


def box_minmax(x0, x1, y0, y1, z0, z1, chamfer=0.0):
    return box(x1 - x0, y1 - y0, z1 - z0, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, chamfer)


def revolve(profile, segs=24, cap0=True, cap1=True, phase=0.0):
    """Surface of revolution about local +Z.  profile = [(z, r), ...] in order.  r == 0 -> pole."""
    verts, faces, rings = [], [], []
    for z, r in profile:
        if r <= 1e-6:
            rings.append([len(verts)])
            verts.append(Vector((0, 0, z)))
        else:
            ring = []
            for k in range(segs):
                a = phase + 2 * math.pi * k / segs
                ring.append(len(verts))
                verts.append(Vector((r * math.cos(a), r * math.sin(a), z)))
            rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        if len(ra) == 1 and len(rb) == 1:
            continue
        if len(ra) == 1:
            for k in range(segs):
                faces.append((ra[0], rb[(k + 1) % segs], rb[k]))
        elif len(rb) == 1:
            for k in range(segs):
                faces.append((ra[k], ra[(k + 1) % segs], rb[0]))
        else:
            for k in range(segs):
                k2 = (k + 1) % segs
                faces.append((ra[k], ra[k2], rb[k2], rb[k]))
    if cap0 and len(rings[0]) > 1:
        faces.append(tuple(reversed(rings[0])))
    if cap1 and len(rings[-1]) > 1:
        faces.append(tuple(rings[-1]))
    return verts, faces


def cylinder_between(p0, p1, r, segs=12, cap=True):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    part = revolve([(0, r), (L, r)], segs, cap, cap)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return xform(part, T(*p0) @ q.to_matrix().to_4x4())


def xform(part, M):
    verts, faces = part
    return [M @ Vector(p) for p in verts], list(faces)


def prism(outer, z0, z1, holes=(), plane='XY', caps=True):
    """Extrude a 2D polygon (with optional holes, all CCW or any order) from z0 to z1.
    plane: which world plane the 2D coords (a, b) live in; extrusion along the remaining axis.
      'XY' -> (x=a, y=b, z=t); 'XZ' -> (x=a, y=t, z=b); 'YZ' -> (x=t, y=a, z=b)"""
    loops = [list(outer)] + [list(h) for h in holes]
    # orientation: outer CCW, holes CW (in a-b plane) so side walls face outward
    def area(lp):
        return 0.5 * sum(lp[i][0] * lp[(i + 1) % len(lp)][1] - lp[(i + 1) % len(lp)][0] * lp[i][1]
                         for i in range(len(lp)))
    if area(loops[0]) < 0:
        loops[0].reverse()
    for i in range(1, len(loops)):
        if area(loops[i]) > 0:
            loops[i].reverse()
    flat = [p for lp in loops for p in lp]
    tris = tessellate_polygon([[Vector((a, b, 0)) for a, b in lp] for lp in loops])
    n = len(flat)
    verts = [Vector((a, b, z0)) for a, b in flat] + [Vector((a, b, z1)) for a, b in flat]
    faces = []
    for t in (tris if caps else []):
        # tessellate_polygon returns indices into the concatenated loops
        a, b, c = t
        pa, pb, pc = flat[a], flat[b], flat[c]
        cross = (pb[0] - pa[0]) * (pc[1] - pa[1]) - (pb[1] - pa[1]) * (pc[0] - pa[0])
        if cross > 0:
            faces.append((n + a, n + b, n + c))
            faces.append((c, b, a))
        else:
            faces.append((n + c, n + b, n + a))
            faces.append((a, b, c))
    o = 0
    for lp in loops:
        m = len(lp)
        for i in range(m):
            i0, i1 = o + i, o + (i + 1) % m
            faces.append((i0, i1, n + i1, n + i0))
        o += m
    if z1 < z0:
        faces = [tuple(reversed(fc)) for fc in faces]
    if plane == 'XZ':
        verts = [Vector((p.x, p.z, p.y)) for p in verts]
        faces = [tuple(reversed(fc)) for fc in faces]
    elif plane == 'YZ':
        verts = [Vector((p.z, p.x, p.y)) for p in verts]
    return verts, faces


def circle_pts(cx, cy, r, n=16, a0=0.0, a1=None):
    if a1 is None:
        return [(cx + r * math.cos(a0 + 2 * math.pi * k / n), cy + r * math.sin(a0 + 2 * math.pi * k / n))
                for k in range(n)]
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / (n - 1)), cy + r * math.sin(a0 + (a1 - a0) * k / (n - 1)))
            for k in range(n)]


def hull(points):
    bm = bmesh.new()
    for p in points:
        bm.verts.new(Vector(p))
    res = bmesh.ops.convex_hull(bm, input=list(bm.verts))
    # remove interior/unused verts
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _bm_to_part(bm)


def hexagon_prism(r, h, z0=0.0):
    pts = circle_pts(0, 0, r, 6, math.pi / 6)
    return prism(pts, z0, z0 + h)


def tube_along(points, radius, sides=6, samples_per_seg=4, cap=True):
    """Sweep a circle along a Catmull-Rom spline through points (parallel-transport frames)."""
    P = [Vector(p) for p in points]
    pts = []
    for i in range(len(P) - 1):
        p0 = P[i - 1] if i > 0 else P[i] * 2 - P[i + 1]
        p1, p2 = P[i], P[i + 1]
        p3 = P[i + 2] if i + 2 < len(P) else P[i + 1] * 2 - P[i]
        for k in range(samples_per_seg):
            t = k / samples_per_seg
            t2, t3 = t * t, t * t * t
            pts.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
                              (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    pts.append(P[-1])
    verts, faces = [], []
    tang = [(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(len(pts))]
    ref = Vector((0, 0, 1)) if abs(tang[0].z) < 0.9 else Vector((1, 0, 0))
    nrm = tang[0].cross(ref).normalized()
    for i, (p, t) in enumerate(zip(pts, tang)):
        if i > 0:
            q = tang[i - 1].rotation_difference(t)
            nrm = (q @ nrm).normalized()
        bin_ = t.cross(nrm)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            verts.append(p + radius * (math.cos(a) * nrm + math.sin(a) * bin_))
    for i in range(len(pts) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    if cap:
        faces.append(tuple(reversed(range(sides))))
        last = (len(pts) - 1) * sides
        faces.append(tuple(range(last, last + sides)))
    return verts, faces


def octagon(af, cx=0.0, cy=0.0):
    """Regular octagon with across-flats af, flats aligned to the axes, in the a-b plane."""
    R = af / 2 / math.cos(math.pi / 8)
    return [(cx + R * math.cos(math.pi / 8 + k * math.pi / 4), cy + R * math.sin(math.pi / 8 + k * math.pi / 4))
            for k in range(8)]


def rrect(w, h, r, n=3, cx=0.0, cz=0.0, flat_bottom=False):
    """Rounded rectangle in the x-z plane (w, h full sizes), CCW, 4*(n+1) points (first at top-right corner)."""
    r = min(r, w / 2 * 0.999, h / 2 * 0.999)
    pts = []
    corners = ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270))
    for (ox, oz, a0) in corners:
        rr = (0.0005 if (flat_bottom and a0 >= 180) else r)
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + ox + (r - rr) * (1 if ox > 0 else -1) * 0 + rr * math.cos(a), cz + oz + rr * math.sin(a)))
    return pts


def loft(sections, cap0=True, cap1=True):
    """sections: [(y, [(x, z), ...])] with equal point counts (a single point = pole). Returns a Part."""
    verts, faces, rings = [], [], []
    for y, pts in sections:
        ring = []
        for x, z in pts:
            ring.append(len(verts))
            verts.append(Vector((x, y, z)))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        if len(ra) == 1:
            n = len(rb)
            for k in range(n):
                faces.append((ra[0], rb[k], rb[(k + 1) % n]))
        elif len(rb) == 1:
            n = len(ra)
            for k in range(n):
                faces.append((ra[k], ra[(k + 1) % n], rb[0])[::-1])
        else:
            n = len(ra)
            for k in range(n):
                k2 = (k + 1) % n
                faces.append((ra[k], rb[k], rb[k2], ra[k2]))
    if cap0 and len(rings[0]) > 2:
        faces.append(tuple(rings[0]))
    if cap1 and len(rings[-1]) > 2:
        faces.append(tuple(reversed(rings[-1])))
    return verts, faces
