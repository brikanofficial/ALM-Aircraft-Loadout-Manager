"""Package the v3 (ALM 3.7.3 final) pylon sets for the device: /mnt/user-data/outputs/final_373/<set>/ (mirrors
ALM2/models/pylons/final_373/<set>/). Packs textures into the finalized .blend files. Writes files.json."""
import os, sys, glob, json, shutil, subprocess

OUT = '/mnt/user-data/outputs/final_373'
V3 = '/home/claude/models/v3'
COMMON = ['pylhelp.py', 'mbdlib.py', 'decallib.py', 'bake_transfer.py', 'compose.py', 'finalize.py', 'stores.py', 'v2scene.py',
          'v2rackcfg.py', 'v3wing.py', 'v3sheets.py', 'v3meshinfo.py', 'v3package.py', 'combine_mbd3.py']
SETS = {'j11b_old': ('old', 'alm_pyl_j11b_w', 'alm_rk_j11b_pyl_mbd3'),
        'j11bg_new': ('new', 'alm_pyl_j11b_new_w', 'alm_rk_j11b_new_pyl_mbd3'),
        'j11_j11a': ('j11', 'alm_pyl_j11_w', 'alm_rk_j11_pyl_mbd3')}
PACK = '''import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2])
for im in bpy.data.images:
    if im.source == 'FILE' and not im.packed_file:
        try:
            im.pack()
        except Exception as e:
            print('pack failed', im.name, e)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1], compress=True)
'''
open('/tmp/v3pack.py', 'w').write(PACK)


def cp(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy(src, dst)
    return dst


files = []
only = sys.argv[1:] or list(SETS)
for key in only:
    t, pre, combo = SETS[key]
    D = V3 + '/' + t
    O = OUT + '/' + key
    if os.path.exists(O):
        shutil.rmtree(O)
    for d, p, sub in ((D, pre, ''), (D + '/combo', combo, 'combo/')):
        b = O + '/' + sub
        os.makedirs(b + 'source', exist_ok=True)
        r = subprocess.run(['python3', '/tmp/v3pack.py', '%s/%s.blend' % (d, p), '%ssource/%s.blend' % (b, p)], capture_output=True)
        files.append('%ssource/%s.blend' % (b, p))
        files.append(cp('%s/%s_low_work.blend' % (d, p), '%ssource/%s_high_low_work.blend' % (b, p)))
        files.append(cp('%s/%s.glb' % (d, p), '%ssource/%s.glb' % (b, p)))
        for f in glob.glob(d + '/export/*'):
            files.append(cp(f, b + 'obj/' + os.path.basename(f)))
        for f in glob.glob(d + '/textures_lp/seapower/*.png'):
            files.append(cp(f, b + 'obj/' + os.path.basename(f)))
        for f in glob.glob(d + '/textures_lp/*_2k.png'):
            files.append(cp(f, b + 'textures/pbr/' + os.path.basename(f)))
        for n in ('layout.json', 'bake_low.json', 'palette.json', 'final_stats.json', 'wing_contour.json'):
            if os.path.exists(d + '/' + n):
                files.append(cp(d + '/' + n, b + 'data/' + n))
    for f in glob.glob(D + '/scripts/*.py') + glob.glob(D + '/combo/scripts/*.py'):
        rel = 'source/scripts/' + ('combo_' if '/combo/' in f else '') + os.path.basename(f)
        files.append(cp(f, O + '/' + rel))
    for f in glob.glob(V3 + '/lib/*.py'):
        files.append(cp(f, O + '/source/scripts/lib/' + os.path.basename(f)))
    for n in COMMON:
        if os.path.exists('/home/claude/models/common/' + n):
            files.append(cp('/home/claude/models/common/' + n, O + '/source/scripts/common/' + n))
    for n in ('MESH_INFO.txt', 'README.txt'):
        f = '%s/docs/%s_%s' % (V3, key, n)
        if os.path.exists(f):
            files.append(cp(f, O + '/' + n))
json.dump(files, open(OUT + '/files_%s.json' % '_'.join(only), 'w'), indent=0)
print(len(files), 'files')
for f in files:
    print(f, os.path.getsize(f))
