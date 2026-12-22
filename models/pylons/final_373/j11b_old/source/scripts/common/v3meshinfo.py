"""MESH_INFO.txt for the v3 (ALM 3.7.3 final) J-11 family pylons. python3 v3meshinfo.py <old|new|j11> <out file>"""
import sys, json, os

U = 67.2


def f6(v):
    t = '%.6f' % v
    return '0' if t in ('0.000000', '-0.000000') else t


WHICH, OUT = sys.argv[1], sys.argv[2]
C = {
    'old': dict(dir='/home/claude/models/v3/old', pre='alm_pyl_j11b_w', combo='alm_rk_j11b_pyl_mbd3', folder='j11b_old',
                title='J-11B / J-11BH inner-wing pylon for W1S5 / W1S6: fixed transition beam + BD3-USK-type beam holder (Su-27 type, as on the J-11B 70605 at Changchun 2025)',
                family='J-11B / J-11BH (plaaf_j-11b, plaaf_j-11bh), all dates; airframe J-11B.obj (PLAAF Aircraft Pack)',
                station_y=-0.222, mass_p=65, mass_note='holder about 45 kg + transition beam about 20 kg (estimate; no source gives either)',
                paint='light gray (sRGB 150,156,160)'),
    'new': dict(dir='/home/claude/models/v3/new', pre='alm_pyl_j11b_new_w', combo='alm_rk_j11b_new_pyl_mbd3', folder='j11bg_new',
                title='J-11BG / J-11BHG inner-wing pylon for W1S5 / W1S6: newer J-16-type "universal adapter" pylon (slab fairing, hook slot, two ejector / sway-brace units)',
                family='J-11BG / J-11BHG (plaaf_j-11bg, plaaf_j-11bgh), all dates (the sheets are the 2019+ upgrade); airframe J-11B.obj (PLAAF Aircraft Pack)',
                station_y=-0.222, mass_p=90, mass_note='about 90 kg (estimate; no source)', paint='gray (sRGB 146,152,158); ejector / sway-brace arms light gray (182,185,186)'),
    'j11': dict(dir='/home/claude/models/v3/j11', pre='alm_pyl_j11_w', combo='alm_rk_j11_pyl_mbd3', folder='j11_j11a',
                title='J-11 / J-11A inner-wing pylon for W1S5 / W1S6: Su-27SK fixed transition beam + BD3-USK-A-type beam holder (Chinese stencils)',
                family='J-11 / J-11A (plaaf_j-11, plaaf_j-11a), all dates; airframe j-11.obj = j-11a.obj (PLAAF Aircraft Pack)',
                station_y=-0.3203, mass_p=65, mass_note='holder about 45 kg + transition beam about 20 kg (estimate; no source gives either)',
                paint='light gray-blue (sRGB 150,160,168)'),
}[WHICH]
D = C['dir']
lay = json.load(open(D + '/layout.json'))
fs = json.load(open(D + '/final_stats.json'))
cl = json.load(open(D + '/combo/layout.json'))
cfs = json.load(open(D + '/combo/final_stats.json'))
wy = lay['wing_underside_game_y']
cp = (wy - C['station_y']) / U
bb = lay['bbox']
LA = lay.get('lug_allow', 0.041)
L = []
w = L.append
w('ALM 3.7.3 final mesh set "%s" (folder final_373/%s/)' % (WHICH, C['folder']))
w('')
w('%s: %s' % (C['pre'], C['title']))
w('  aircraft family: %s; stations W1S5 (right) / W1S6 (left); one mesh fits both wings' % C['family'])
w('  pivot / origin = top attach point: the wing underside directly above the lock (game: station x, y %.4f m, z %.4f m)' % (wy, lay['station_game_z']))
t = fs['triangles']
w('  LOD0/1/2 = %d/%d/%d tris (objects %s, %s_lod1, %s_lod2 in obj/%s.obj); high-poly bake source %d tris' % (
    t['lod0'], t['lod1'], t['lod2'], C['pre'], C['pre'], C['pre'], C['pre'], lay['triangles_high']))
w('  textures 2048 PNG: obj/%s_diff / _spec (gloss in alpha) / _nrm (OpenGL +Y); obj/%s_mat.ini (Marmoset/Bumped Specular IBL);' % (C['pre'], C['pre']))
w('    PBR set in textures/pbr/ (BaseColor, ORM, Normal, AO, Metallic, Roughness)')
w('  size %.2f m long (%.2f m ahead of the lock, %.2f m behind), %.3f m wide over the sway braces, %.3f m deep (%+.3f .. %+.3f m)' % (
    bb[1][1] - bb[0][1], -bb[0][1], bb[1][1], bb[1][0] - bb[0][0], bb[1][2] - bb[0][2], bb[1][2], bb[0][2]))
if 'beam' in lay:
    b = lay['beam']
    w('  parts: transition beam %.2f m long (front face %.2f m ahead of the lock), %.3f m wide, bottom %.3f m below the origin;' % (
        b['front_s'] - b['rear_top_s'], b['front_s'], b['width'], -b['bottom_z']))
    w('         holder %.2f x %.3f x %.3f m, top %.3f m below the origin' % (lay['length'], lay['body']['w'], lay['body']['h'], -lay['body']['top']))
w('  axes x right, y up, z forward, game units (1 = 67.2 m); no CORRECT_OBJ_ORIENTATION flag needed (same writer as the shipped racks)')
w('  container_place on W1S5 / W1S6 (station y %.4f m): 0,%.6f,0  (%.4f m; ALM alm_lift should find the same)' % (C['station_y'], cp, cp * U))
w('  store lug tops %.3f m below the origin, store body top %.3f m (%d mm lugs / pads); lugs 250 mm apart' % (
    -lay['lock_face_z'], -lay['store_top_z'], round(LA * 1000)))
w('')
w('  Single store on the pylon (in-memory container, 1 attachment; axis = lock face - %.3f - store radius):' % LA)
for kind, r, nm in (('fab250', 0.1346, 'wp_fab-250 (FAB-250M-62, game mesh radius 0.1346 m)'), ('fab500', 0.1899, 'wp_fab-500 (FAB-500M-62, game mesh radius 0.1899 m)')):
    y = (lay['lock_face_z'] - LA - r) / U
    w('    AttachmentPosition1=0,%.6f,0   AttachmentRotation1=0,0,0   (%s; axis %.3f m below the origin)' % (y, nm, -(lay['lock_face_z'] - LA - r)))
w('')
ct = cfs['triangles']
w('%s: the pylon + ALM MBD3-U6-68 in one mesh (combined container)' % C['combo'])
w('  LOD0/1/2 = %d/%d/%d tris (objects %s, _lod1, _lod2 in combo/obj/%s.obj); high-poly bake source %d tris; one 2048 atlas' % (
    ct['lod0'], ct['lod1'], ct['lod2'], C['combo'], C['combo'], cl['triangles_high']))
w('  same origin and container_place as %s (0,%.6f,0); MBD3 lug tops %.3f m below the origin (%.6f units); pylon sway-brace screws %.3f m longer than in the single-store mesh' % (
    C['pre'], cp, -cl['mbd3_lug_top_z'], cl['mbd3_lug_top_z'] / U, cl['brace_extension_m']))
w('  MBD3 locks: 1/2 left front/rear, 3/4 right front/rear, 5/6 bottom front/rear (ALM MBD3 numbering); 35 mm lugs; Chinese stencils')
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
w('  Mass (estimate): %s about %d kg (%s); %s = pylon + MBD3-U6-68 (<= 148 kg, stated) = about %d kg.' % (
    C['pre'], C['mass_p'], C['mass_note'], C['combo'], C['mass_p'] + 148))
w('  Paint: %s. Hooks, bolts and sway-brace screws plain zinc-plated steel; ejector feet / pads bare steel; bay roof gray primer.' % C['paint'])
w('  All geometry, textures and stencils original (stencils: invented Chinese wording). Not shipped and not added to the game;')
w('  mat.ini texture paths use assets/alm_racks/ (draft prefix) - the build agent sets the final paths.')
open(OUT, 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
