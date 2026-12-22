"""J-11B wing pylon - config for common/finalize.py and common/contact_sheet.py."""
import json, math
from mathutils import Matrix, Vector
RACK_DIR = '/home/claude/models/pyl_j11b'
BLEND = RACK_DIR + '/alm_pyl_j11b_w_low_work.blend'
OBJ = 'ALM_PYL_J11B_W'
PREFIX = 'alm_pyl_j11b_w'
TITLE = 'J-11B family inner-wing pylon (W1S5 / W1S6)'
TEX_DIR = RACK_DIR + '/textures_lp'
LOD_TARGETS = (4000, 1200, 500)
LAY = json.load(open(RACK_DIR + '/layout.json'))
STORES = {'fab250': dict(length=1.92, diam=0.27, lug_from_nose=0.79, lug_spacing=0.25)}   # game FAB-250 mesh size
STORE = STORES['fab250']
CLOSEUP = {'dir': (-0.50, 0.30, 0.81), 'target': (0.0, 0.0, -0.33), 'box': ((-0.13, 0.13), (-0.48, 0.48), (-0.40, -0.25)), 'lens': 50}
INFO = ['Pylon 2.59 x 0.16 x 0.45 m (fairing + BD3-USK-type holder), origin = wing contact above the lock',
        'Lock: 250 mm lugs, store lug tops 0.33 m below the origin; FAB-250 placeholder at game size']
VIEW_DIRS = {'stores': (-0.80, 0.45, 0.30), 'front34': (-0.80, 0.50, 0.33), 'rear34': (0.80, -0.50, 0.30)}


def stores(C):
    out = []
    for st in LAY['stations']:
        # placeholder lugs sit 0.038 m above the body (stores.build_bomb); body top at the pylon's store_top_z
        M = Matrix.Translation(Vector((0, 0, LAY['store_top_z'] - STORE['diam'] / 2)))
        out.append(('PLACEHOLDER_%s_%s' % (st['store'], st['label']), M, STORES[st['store']]))
    return out
