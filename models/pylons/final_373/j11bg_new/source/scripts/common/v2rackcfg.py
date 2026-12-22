"""Shared rackcfg builder for the v2 pylons: game-mesh stores (FAB-250 / FAB-500) in finalize's previews."""
import sys, json, math
sys.path.insert(0, '/home/claude/models/common')
from mathutils import Matrix, Vector
import stores as _stores
import v2scene

_orig = _stores.build_bomb


def build_bomb(name, M, game=None, with_lugs=True, **kw):
    if game:
        return v2scene.game_store(name, game, M)
    return _orig(name, M, with_lugs=with_lugs, **kw)


_stores.build_bomb = build_bomb
R = {'fab250': 0.1346, 'fab500': 0.1899}


def single(lay, kind='fab250'):
    """one store on the pylon lock: axis at lock face - 41 mm lug - radius."""
    z = lay['lock_face_z'] - lay.get('lug_allow', 0.041) - R[kind]
    return [('GAME_%s_S' % kind, Matrix.Translation(Vector((0, 0, z))), {'game': kind})]


def mbd3_three(lay, kind='fab250', locks=(1, 4, 6)):
    out = []
    for row in lay['attachments'][kind]:
        if row['lock'] in locks:
            roll = row['rot_game_z']
            M = Matrix.Translation(Vector(row['axis_b'])) @ Matrix.Rotation(math.radians(roll), 4, 'Y')
            out.append(('GAME_%s_%d' % (kind, row['lock']), M, {'game': kind}))
    return out
