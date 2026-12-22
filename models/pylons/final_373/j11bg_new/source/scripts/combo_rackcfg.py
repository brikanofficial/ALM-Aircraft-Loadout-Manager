"""J-11 / J-11A pylon + MBD3-U6-68 (combined container) - config for common/finalize.py and contact_sheet.py."""
import sys, json
sys.path.insert(0, '/home/claude/models/common')
import v2rackcfg as V
RACK_DIR = '/home/claude/models/v3/new/combo'
BLEND = RACK_DIR + '/alm_rk_j11b_new_pyl_mbd3_low_work.blend'
OBJ = 'ALM_RK_J11B_NEW_PYL_MBD3'
PREFIX = 'alm_rk_j11b_new_pyl_mbd3'
TITLE = 'J-11BG / J-11BHG pylon (J-16-type universal pylon) + MBD3-U6-68 (combined container)'
TEX_DIR = RACK_DIR + '/textures_lp'
LOD_TARGETS = (4000, 1500, 700)
LAY = json.load(open(RACK_DIR + '/layout.json'))
MLAY = json.load(open('/home/claude/models/mbd3/layout.json'))
STORE = dict(length=1.92, diam=0.27, lug_from_nose=0.79, lug_spacing=0.25)
RAISE = [(p['group'], [p['pivot'][0], p['pivot'][1], p['pivot'][2] + LAY['lock_face_z']], 'X', 90.0) for p in MLAY['paws']]
CLOSEUP = {'dir': (-0.62, 0.55, 0.42), 'target': (0.12, -0.98, LAY['lock_face_z'] - 0.24), 'box': ((-0.05, 0.36), (-1.26, -0.70), (LAY['lock_face_z'] - 0.42, LAY['lock_face_z'] + 0.02))}
INFO = ['Pylon + ALM MBD3-U6-68 in one mesh (one 2k atlas); MBD3 lug tops %.3f m below the pylon origin' % -LAY['lock_face_z'],
        '3 x game FAB-250 (M-62, 1.917 m) on locks 1, 4, 6 (read only); attachments in MESH_INFO.txt']
VIEW_DIRS = {'stores': (-0.80, 0.45, 0.30), 'front34': (-0.80, 0.50, 0.33), 'rear34': (0.80, -0.50, 0.30)}


def stores(C):
    return V.mbd3_three(LAY, 'fab250')
