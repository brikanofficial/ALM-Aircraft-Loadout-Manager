"""Newer J-11B-family pylon (J-11BG / J-16 universal type) - config for common/finalize.py and contact_sheet.py."""
import sys, json
sys.path.insert(0, '/home/claude/models/common')
import v2rackcfg as V
RACK_DIR = '/home/claude/models/pyl_j11b_new'
BLEND = RACK_DIR + '/alm_pyl_j11b_new_w_low_work.blend'
OBJ = 'ALM_PYL_J11B_NEW_W'
PREFIX = 'alm_pyl_j11b_new_w'
TITLE = 'J-11BG / J-11BHG inner-wing pylon (W1S5 / W1S6), J-16 universal type'
TEX_DIR = RACK_DIR + '/textures_lp'
LOD_TARGETS = (4000, 900, 400)
LAY = json.load(open(RACK_DIR + '/layout.json'))
STORE = dict(length=1.92, diam=0.27, lug_from_nose=0.79, lug_spacing=0.25)
CLOSEUP = {'dir': (-0.50, 0.30, 0.81), 'target': (0.0, 0.0, -0.30), 'box': ((-0.13, 0.13), (-0.42, 0.42), (-0.36, -0.24)), 'lens': 50}
INFO = ['Slab-sided pylon 2.75 x 0.18 x 0.30 m with hook slot and two ejector / sway-brace units; origin = wing contact above the lock',
        '250 mm hooks, lug tops 0.295 m below the origin; game FAB-250 (M-62) mesh, read only']
VIEW_DIRS = {'stores': (-0.80, 0.45, 0.30), 'front34': (-0.80, 0.50, 0.33), 'rear34': (0.80, -0.50, 0.30)}


def stores(C):
    return V.single(LAY, 'fab250')
