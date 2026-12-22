"""Package the v2 pylon sources for the device: /mnt/user-data/outputs/pylons/<j11b_new|j11_j11a>/ (mirrors
ALM2/models/pylons/<...>/). Packs the textures into the finalized .blend files first. Prints the file list."""
import os, shutil, glob, json, subprocess, sys

OUT = '/mnt/user-data/outputs/pylons'
COMMON = ['pylhelp.py', 'v2scene.py', 'v2rackcfg.py', 'v2wing.py', 'v2fit.py', 'v2clay.py', 'v2sheets.py', 'v2meshinfo.py',
          'combine_mbd3.py', 'v2package.py']
SETS = {'j11b_new': ('/home/claude/models/pyl_j11b_new', 'alm_pyl_j11b_new_w', 'alm_rk_j11b_new_pyl_mbd3', None),
        'j11_j11a': ('/home/claude/models/pyl_j11', 'alm_pyl_j11_w', 'alm_rk_j11_pyl_mbd3', 'wing_contour.json')}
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
open('/tmp/v2pack.py', 'w').write(PACK)


def cp(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy(src, dst)
    return dst


files = []
for key, (D, pre, combo, extra) in SETS.items():
    O = OUT + '/' + key
    if os.path.exists(O):
        shutil.rmtree(O)
    for d, p, sub in ((D, pre, ''), (D + '/combo', combo, 'combo/')):
        b = O + '/' + sub
        os.makedirs(b, exist_ok=True)
        subprocess.run(['python3', '/tmp/v2pack.py', '%s/%s.blend' % (d, p), '%s%s.blend' % (b, p)], capture_output=True)
        files.append('%s%s.blend' % (b, p))
        files.append(cp('%s/%s_low_work.blend' % (d, p), '%s%s_high_low_work.blend' % (b, p)))
        files.append(cp('%s/%s.glb' % (d, p), '%s%s.glb' % (b, p)))
        for f in glob.glob(d + '/export/*'):
            files.append(cp(f, b + 'obj/' + os.path.basename(f)))
        for f in glob.glob(d + '/textures_lp/seapower/*.png'):
            files.append(cp(f, b + 'obj/' + os.path.basename(f)))
        for f in glob.glob(d + '/textures_lp/*_2k.png'):
            files.append(cp(f, b + 'textures/pbr/' + os.path.basename(f)))
        for n in ('layout.json', 'bake_low.json', 'palette.json', 'final_stats.json'):
            if os.path.exists(d + '/' + n):
                files.append(cp(d + '/' + n, b + 'data/' + n))
    if extra:
        files.append(cp(D + '/' + extra, O + '/data/' + extra))
    for f in glob.glob(D + '/scripts/*.py') + glob.glob(D + '/combo/scripts/*.py'):
        rel = 'scripts/' + ('combo_' if '/combo/' in f else '') + os.path.basename(f)
        files.append(cp(f, O + '/' + rel))
    for n in COMMON:
        files.append(cp('/home/claude/models/common/' + n, O + '/scripts/common/' + n))
    for n in ('MESH_INFO.txt', 'README.txt'):
        if os.path.exists('/home/claude/models/v2docs/%s_%s' % (key, n)):
            files.append(cp('/home/claude/models/v2docs/%s_%s' % (key, n), O + '/' + n))
json.dump(files, open(OUT + '/files.json', 'w'), indent=0)
print(len(files), 'files')
for f in files:
    print(f, os.path.getsize(f))
