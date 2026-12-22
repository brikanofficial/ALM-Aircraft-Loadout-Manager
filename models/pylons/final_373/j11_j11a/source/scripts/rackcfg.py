"""v3 alm_pyl_j11_w - config for common/finalize.py and common/contact_sheet.py."""
import sys, json
sys.path.insert(0, '/home/claude/models/common')
import v2rackcfg as V
RACK_DIR = '/home/claude/models/v3/j11'
BLEND = RACK_DIR + '/alm_pyl_j11_w_low_work.blend'
OBJ = 'ALM_PYL_J11_W'
PREFIX = 'alm_pyl_j11_w'
TITLE = 'J-11 / J-11A inner-wing pylon (W1S5 / W1S6): Su-27SK transition beam + BD3-USK-A-type holder'
TEX_DIR = RACK_DIR + '/textures_lp'
LOD_TARGETS = (4000, 700, 350)
LAY = json.load(open(RACK_DIR + '/layout.json'))
STORE = dict(length=1.92, diam=0.27, lug_from_nose=0.79, lug_spacing=0.25)
CLOSEUP = {'dir': (-0.50, 0.30, 0.81), 'target': (0.0, 0.0, -0.50), 'box': ((-0.13, 0.13), (-0.48, 0.48), (-0.58, -0.33)), 'lens': 50}
INFO = ['Transition beam 0.70 x 0.11 x 0.335 m + BD3-USK-type holder 2.12 x 0.128 x 0.215 m; origin = wing contact above the lock',
        'D3-UM-type lock, 250 mm lugs, lug tops %.3f m below the origin; game FAB-250 (M-62) mesh, read only' % -LAY['lock_face_z']]
VIEW_DIRS = {'stores': (-0.80, 0.45, 0.30), 'front34': (-0.80, 0.50, 0.33), 'rear34': (0.80, -0.50, 0.30)}


def stores(C):
    return V.single(LAY, 'fab250')
