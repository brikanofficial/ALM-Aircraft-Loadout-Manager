"""MESH_INFO.txt for the v2 pylon folders. python3 v2meshinfo.py <j11b_new|j11> <out file>"""
import sys, json
U = 67.2


def f6(v):
    t = '%.6f' % v
    return '0' if t in ('0.000000', '-0.000000') else t


WHICH, OUT = sys.argv[1], sys.argv[2]
C = {'j11b_new': dict(dir='/home/claude/models/pyl_j11b_new', pre='alm_pyl_j11b_new_w', combo='alm_rk_j11b_new_pyl_mbd3',
                      title='J-11BG / J-11BHG inner-wing pylon for W1S5 / W1S6 (newer J-16 "universal adapter" type), one mesh fits both wings',
                      sheets='plaaf_j-11bg, plaaf_j-11bgh (and plaaf_j-11b / plaaf_j-11bh from 2019 if one pylon serves all four)',
                      station_y=-0.222, mass='about 90 kg (estimate, no source)', paint='gray (sRGB 146,152,158)',
                      airframe='J-11B.obj (PLAAF Aircraft Pack)'),
     'j11': dict(dir='/home/claude/models/pyl_j11', pre='alm_pyl_j11_w', combo='alm_rk_j11_pyl_mbd3',
                 title='J-11 / J-11A inner-wing pylon for W1S5 / W1S6 (Su-27SK type: two transition blocks + BD3-USK-A-type holder), one mesh fits both wings',
                 sheets='plaaf_j-11, plaaf_j-11a', station_y=-0.3203, mass='about 70 kg (estimate, no source)',
                 paint='light gray-blue (sRGB 150,160,168)', airframe='j-11.obj = j-11a.obj (PLAAF Aircraft Pack)')}[WHICH]
D = C['dir']
lay = json.load(open(D + '/layout.json'))
fs = json.load(open(D + '/final_stats.json'))
cl = json.load(open(D + '/combo/layout.json'))
cfs = json.load(open(D + '/combo/final_stats.json'))
wy = lay['wing_underside_game_y']
cp = (wy - C['station_y']) / U
bb = lay['bbox']
L = []
w = L.append
w('%s: %s' % (C['pre'], C['title']))
w('  sheets: %s; stations W1S5 / W1S6; airframe %s (read only, fit only)' % (C['sheets'], C['airframe']))
w('  origin = top attach point: the wing underside directly above the lock (game: station x, y %.4f m, z %.4f m)' % (wy, lay['station_game_z']))
t = fs['triangles']
w('  LOD0/1/2 = %d/%d/%d tris (objects %s, %s_lod1, %s_lod2); high-poly bake source %d tris' % (t['lod0'], t['lod1'], t['lod2'], C['pre'], C['pre'], C['pre'], lay['triangles_high']))
w('  textures 2048 PNG: %s_diff / _spec (gloss in alpha) / _nrm (OpenGL +Y); PBR set in textures/pbr/ (BaseColor, ORM, Normal, AO, Metallic, Roughness)' % C['pre'])
w('  size %.2f m long (%.2f m ahead of the lock, %.2f m behind), %.3f m wide over the sway braces, %.3f m deep (%+.3f .. %+.3f m)' % (
    bb[1][1] - bb[0][1], -bb[0][1], bb[1][1], bb[1][0] - bb[0][0], bb[1][2] - bb[0][2], bb[1][2], bb[0][2]))
w('  axes x right, y up, z forward, game units (1 = 67.2 m); no CORRECT_OBJ_ORIENTATION flag needed (same writer as the shipped racks)')
w('  container_place on W1S5 / W1S6 (station y %.4f m): 0,%.6f,0  (%.4f m; ALM alm_lift should find the same)' % (C['station_y'], cp, cp * U))
w('  store lug tops %.3f m below the origin, store body top %.3f m (%d mm lugs / feet); lugs 250 mm apart' % (-lay['lock_face_z'], -lay['store_top_z'], round(lay.get('lug_allow', 0.041) * 1000)))
w('')
w('  Single store on the pylon (in-memory container, 1 attachment; axis = lock face - %.3f - store radius):' % lay.get('lug_allow', 0.041))
for kind, r, nm in (('fab250', 0.1346, 'wp_fab-250 (FAB-250M-62, game mesh radius 0.1346 m)'), ('fab500', 0.1899, 'wp_fab-500 (FAB-500M-62, game mesh radius 0.1899 m)')):
    y = (lay['lock_face_z'] - lay.get('lug_allow', 0.041) - r) / U
    w('    AttachmentPosition1=0,%.6f,0   AttachmentRotation1=0,0,0   (%s)' % (y, nm))
w('')
ct = cfs['triangles']
w('%s: the pylon + ALM MBD3-U6-68 in one mesh (combined container, PYLON_PLAN option a)' % C['combo'])
w('  LOD0/1/2 = %d/%d/%d tris (pylon LOD0 + MBD3 LOD1 as LOD0); high-poly bake source %d tris; one 2048 atlas' % (ct['lod0'], ct['lod1'], ct['lod2'], cl['triangles_high']))
w('  same origin and container_place as %s (0,%.6f,0); MBD3 lug tops %.3f m below the origin (%.6f units); pylon sway-brace screws %.3f m longer than in the single-store mesh' % (
    C['pre'], cp, -cl['mbd3_lug_top_z'], cl['mbd3_lug_top_z'] / U, cl['brace_extension_m']))
w('  MBD3 locks: 1/2 left front/rear, 3/4 right front/rear, 5/6 bottom front/rear (ALM MBD3 numbering); 35 mm lugs')
w('  wp_fab-250 (game mesh, 1.917 m): 3 per rack on locks 1, 4, 6 (the 1.84 m lock pitch is shorter than the bomb, so 4-6 overlap):')
for row in cl['attachments']['fab250']:
    x, y, z = row['pos_game']
    w('    lock %d: AttachmentPosition=%s,%s,%s   AttachmentRotation=0,0,%g%s' % (row['lock'], f6(x), f6(y), f6(z), row['rot_game_z'], '   <- 3-bomb load' if row['lock'] in (1, 4, 6) else ''))
w('    as a 3-attachment container (locks 1, 4, 6):')
k = 0
for row in cl['attachments']['fab250']:
    if row['lock'] in (1, 4, 6):
        k += 1
        x, y, z = row['pos_game']
        w('      AttachmentPosition%d=%s,%s,%s   AttachmentRotation%d=0,0,%g' % (k, f6(x), f6(y), f6(z), k, row['rot_game_z']))
w('  FAB-500: not on the MBD3-U6-68 (250 kg locks); single only, on %s.' % C['pre'])
w('')
w('  Mass: pylon %s; combined = pylon + MBD3 148 kg. Paint: %s. All geometry, textures and stencils original.' % (C['mass'], C['paint']))
w('  Not shipped and not added to the game: preview only (review/pylon_j11b_v2/). mat.ini texture paths use assets/alm_racks/ (draft prefix).')
open(OUT, 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
