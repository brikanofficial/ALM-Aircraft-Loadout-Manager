"""Shared decal helpers: original stencil / height textures drawn with PIL, placed as thin decal surfaces
above a rack's skin (baked onto the game mesh by bake_transfer.py, passes E and F).
Stencil textures: R = black (or dark) paint, G = red paint.  Height textures: R = raised, G = grooves."""
import math, os
import numpy as np
import bpy
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFont

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
PXM = 4000
FONT_INDEX = 0
SRC = '/tmp/decal_src'


def set_src(path):
    global SRC
    SRC = path
    os.makedirs(SRC, exist_ok=True)


# ------------------------------------------------------------------------------- texture drawing
def _canvas(w_m, h_m):
    W, H = max(8, int(round(w_m * PXM))), max(8, int(round(h_m * PXM)))
    return np.zeros((H, W, 3), np.float32), W, H


def text_tex(name, w_m, h_m, lines, channel=0, align='center', arrow=None):
    """lines: [(text, rel_height)]; channel 0 black paint, 1 red paint.  arrow: 'left'/'right' prefix."""
    arr, W, H = _canvas(w_m, h_m)
    img = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(img)
    tot = sum(r for _, r in lines)
    y = 0.0
    for txt, rel in lines:
        lh = H * rel / tot
        size = int(lh * 0.86)
        while size > 4:
            f = ImageFont.truetype(FONT, size, index=FONT_INDEX)
            bb = d.textbbox((0, 0), txt, font=f)
            tw = bb[2] - bb[0] + (lh * 1.4 if arrow else 0)
            if tw <= W * 0.97:
                break
            size -= 2
        th = bb[3] - bb[1]
        x0 = (W - tw) / 2 if align == 'center' else W * 0.015
        if arrow:
            ah, aw = lh * 0.55, lh * 1.1
            cy = y + lh / 2
            if arrow == 'left':
                d.polygon([(x0, cy), (x0 + aw * 0.45, cy - ah / 2), (x0 + aw * 0.45, cy - ah / 5),
                           (x0 + aw, cy - ah / 5), (x0 + aw, cy + ah / 5), (x0 + aw * 0.45, cy + ah / 5),
                           (x0 + aw * 0.45, cy + ah / 2)], fill=255)
                d.text((x0 + lh * 1.4 - bb[0], y + (lh - th) / 2 - bb[1]), txt, font=f, fill=255)
            else:
                d.text((x0 - bb[0], y + (lh - th) / 2 - bb[1]), txt, font=f, fill=255)
                xa = x0 + (bb[2] - bb[0]) + lh * 0.3
                d.polygon([(xa + aw, cy), (xa + aw * 0.55, cy - ah / 2), (xa + aw * 0.55, cy - ah / 5),
                           (xa, cy - ah / 5), (xa, cy + ah / 5), (xa + aw * 0.55, cy + ah / 5),
                           (xa + aw * 0.55, cy + ah / 2)], fill=255)
        else:
            d.text((x0 - bb[0], y + (lh - th) / 2 - bb[1]), txt, font=f, fill=255)
        y += lh
    a = np.asarray(img, np.float32) / 255.0
    # slight stencil-paint breakup: tiny speckle loss
    rng = np.random.default_rng(abs(hash(name)) % 2**32)
    a *= (rng.random(a.shape) > 0.035).astype(np.float32) * 0.15 + 0.85
    arr[..., channel] = a
    return save(name, arr)


def dots(arr, pts_m, r_m, chan=0, profile='dome'):
    H, W = arr.shape[:2]
    R = r_m * PXM
    yy, xx = np.mgrid[0:H, 0:W]
    for (u, v) in pts_m:
        cx, cy = u * PXM, H - v * PXM
        x0, x1 = int(max(0, cx - R - 2)), int(min(W, cx + R + 3))
        y0, y1 = int(max(0, cy - R - 2)), int(min(H, cy + R + 3))
        if x0 >= x1 or y0 >= y1:
            continue
        rr = np.hypot(xx[y0:y1, x0:x1] - cx, yy[y0:y1, x0:x1] - cy) / R
        if profile == 'dome':
            h = np.sqrt(np.clip(1 - rr ** 2, 0, 1))
        else:   # screw: dome with a slot groove written into G
            h = np.sqrt(np.clip(1 - rr ** 2, 0, 1)) * 0.8
        arr[y0:y1, x0:x1, chan] = np.maximum(arr[y0:y1, x0:x1, chan], h)
        if profile == 'screw':
            slot = (np.abs(yy[y0:y1, x0:x1] - cy) < R * 0.18) & (rr < 0.85)
            arr[y0:y1, x0:x1, 1] = np.maximum(arr[y0:y1, x0:x1, 1], slot * 0.7)


def line(arr, p0, p1, w_m, chan=1, val=1.0):
    H, W = arr.shape[:2]
    img = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(img)
    d.line([(p0[0] * PXM, H - p0[1] * PXM), (p1[0] * PXM, H - p1[1] * PXM)], fill=255,
           width=max(1, int(w_m * PXM)))
    a = np.asarray(img, np.float32) / 255.0
    arr[..., chan] = np.maximum(arr[..., chan], a * val)


def save(name, arr):
    p = '%s/%s.png' % (SRC, name)
    Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(p)
    return p


# ------------------------------------------------------------------------------- decal geometry
COLL = None


def _coll():
    global COLL
    if COLL is None:
        COLL = bpy.data.collections.new('DECALS')
        bpy.context.scene.collection.children.link(COLL)
    return COLL


def _mat(name, tex_path):
    m = bpy.data.materials.new('dm_' + name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    img = bpy.data.images.load(tex_path, check_existing=True)
    img.colorspace_settings.name = 'Non-Color'
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img; ti.interpolation = 'Linear'
    em = nt.nodes.new('ShaderNodeEmission')
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(ti.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    return m


def _obj(name, verts, faces, uvs, kind, tex):
    me = bpy.data.meshes.new('d_' + name)
    me.from_pydata(verts, [], faces)
    uvl = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    ob = bpy.data.objects.new('d_' + name, me)
    _coll().objects.link(ob)
    ob['decal_kind'] = kind
    me.materials.append(_mat(name, tex))
    return ob


def planar(name, centre, n, v, w, h, tex, kind, off=0.0008):
    """Flat decal: center on the surface, outward normal n, 'up' direction v; text runs along u = v x n."""
    n, v = Vector(n).normalized(), Vector(v).normalized()
    u = v.cross(n).normalized()
    v = n.cross(u).normalized()
    c = Vector(centre) + n * off
    verts = [c - u * w / 2 - v * h / 2, c + u * w / 2 - v * h / 2, c + u * w / 2 + v * h / 2, c - u * w / 2 + v * h / 2]
    return _obj(name, [tuple(p) for p in verts], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], kind, tex)


