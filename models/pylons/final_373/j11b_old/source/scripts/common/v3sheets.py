"""Review sheets for the v3 (ALM 3.7.3 final) J-11 family pylons -> /mnt/user-data/outputs/pylon_final_373/
(mirrors ALM2/review/pylon_final_373/). python3 v3sheets.py"""
import os, json, glob, shutil
from PIL import Image, ImageDraw, ImageFont

V3 = '/home/claude/models/v3'
W = V3 + '/wing'
REF = '/home/claude/v3/refs/'
OLDREF = '/mnt/user-data/uploads/common--Sea Power/_mod_dev/ALM2/review/pylon_j11b/refs/'
V2REF = '/home/claude/models/v2refs/'
OUT = '/mnt/user-data/outputs/pylon_final_373'
os.makedirs(OUT + '/refs', exist_ok=True)
F = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf'
BG, FG, FG2 = (36, 37, 39), (236, 236, 230), (200, 200, 194)
TYPES = {'old': ('alm_pyl_j11b_w', 'alm_rk_j11b_pyl_mbd3', 'J-11B / J-11BH', '1'),
         'new': ('alm_pyl_j11b_new_w', 'alm_rk_j11b_new_pyl_mbd3', 'J-11BG / J-11BHG', '2'),
         'j11': ('alm_pyl_j11_w', 'alm_rk_j11_pyl_mbd3', 'J-11 / J-11A', '3')}


def fit(im, w, h):
    im = im.convert('RGB')
    s = min(w / im.width, h / im.height)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def grid(cells, cols, tw, th, title, foot=(), path=None, lab=30):
    rows = (len(cells) + cols - 1) // cols
    pad = 12
    Wd = cols * tw + (cols + 1) * pad
    Hd = 64 + rows * (th + lab + pad) + pad + 30 * len(foot)
    S = Image.new('RGB', (Wd, Hd), BG)
    d = ImageDraw.Draw(S)
    d.text((pad, 16), title, font=ImageFont.truetype(F, 28), fill=FG)
    fl = ImageFont.truetype(F, 17)
    for i, (img, label) in enumerate(cells):
        c, r = i % cols, i // cols
        x0, y0 = pad + c * (tw + pad), 64 + r * (th + lab + pad)
        if img and os.path.exists(img):
            im = fit(Image.open(img), tw, th)
            S.paste(im, (x0 + (tw - im.width) // 2, y0 + (th - im.height) // 2))
        else:
            d.text((x0 + 10, y0 + 10), 'missing: %s' % os.path.basename(str(img)), font=fl, fill=(220, 90, 80))
        d.text((x0 + 4, y0 + th + 5), label, font=fl, fill=FG2)
    y = 64 + rows * (th + lab + pad) + 4
    for k, line in enumerate(foot):
        d.text((pad, y + k * 30), line, font=ImageFont.truetype(FR, 19), fill=FG2)
    S.save(path)
    print(os.path.basename(path), S.size)


def tri(t):
    a = json.load(open('%s/%s/final_stats.json' % (V3, t)))['triangles']
    b = json.load(open('%s/%s/combo/final_stats.json' % (V3, t)))['triangles']
    return a, b


def clr(t, sc):
    f = '%s/clearance_%s_%s.json' % (W, t, sc)
    return ('%.2f m' % json.load(open(f))['clearance_m']) if os.path.exists(f) else 'n/a'


LINES = {}
for t, (pre, combo, fam, num) in TYPES.items():
    a, b = tri(t)
    LINES[t] = '%s: pylon LOD0 %d / LOD1 %d / LOD2 %d tris; pylon + MBD3 %d / %d / %d; 2048 textures. Ground clearance: MBD3 + 3 x FAB-250 %s, FAB-500 %s, FAB-250 %s' % (
        fam, a['lod0'], a['lod1'], a['lod2'], b['lod0'], b['lod1'], b['lod2'], clr(t, 'mbd3'), clr(t, 'single500'), clr(t, 'single250'))

# ---------------------------------------------------------------- copies under review names
n = 0
for t, (pre, combo, fam, num) in TYPES.items():
    for v in ('front34', 'rear34', 'side', 'top', 'underside', 'closeup', 'with_stores', 'contact_sheet'):
        for src, dst in (('%s/%s/renders/%s_%s.png' % (V3, t, pre, v), '%sa_%s_alone_%s.png' % (num, t, v)),
                         ('%s/%s/combo/renders/%s_%s.png' % (V3, t, combo, v), '%sb_%s_combo_%s.png' % (num, t, v))):
            if os.path.exists(src):
                shutil.copy(src, OUT + '/' + dst); n += 1
    for f in sorted(glob.glob('%s/%s_*.png' % (W, t))):
        b = os.path.basename(f)[len(t) + 1:-4]
        sc, v = b.split('_', 1)
        shutil.copy(f, '%s/%sc_%s_on_aircraft_%s_%s.png' % (OUT, num, t, sc, v)); n += 1
for f in glob.glob(REF + '*.png'):
    shutil.copy(f, OUT + '/refs/' + os.path.basename(f))
print('copied', n)

# ---------------------------------------------------------------- side-by-sides with photos
grid([(REF + 'R42_j11b_70605_ccas2025_left_wing_bare_beams.png', 'R42: J-11B 70605, Changchun 2025 - bare transition beams (holders off)'),
      (W + '/old_empty_photo.png', 'ALM v3 J-11B pylon (beam + BD3-USK-type holder) on J-11B.obj, similar view'),
      (REF + 'R43_j11b_70605_beam_with_pl12_launcher.png', 'R43: same aircraft - PL-12 launcher hung from the inner beam'),
      (W + '/old_empty_photo2.png', 'ALM v3: holder hung from the same beam (left side)'),
      (REF + 'R46_su34_bd3usk_ofab250_milru.png', 'R46: Su-34, BD3-USK holders + OFAB-250 (Russian MoD 2015) - gray holder, steel pads'),
      (W + '/old_single250_side.png', 'ALM v3 J-11B pylon + game FAB-250 (side)')],
     2, 800, 420, 'J-11B / J-11BH pylon v3 - photos vs ALM model', [LINES['old']], OUT + '/4a_compare_old_photos.png')
grid([(REF + 'R48_j11bg_70305_ccas2023_inner_pylon_and_wheel.png', 'R48: J-11BG 70305, Changchun 2023 - slab inner pylon, main wheel for scale'),
      (W + '/new_empty_photo.png', 'ALM v3 J-11BG pylon (2.60 m) on J-11B.obj, similar view'),
      (V2REF + 'R24_j11bg_cockpit_view_j16_type_pylons.png', 'R24: J-11BG from the cockpit (ETC Weibo, Jul 2023)'),
      (W + '/new_empty_photo2.png', 'ALM v3, similar cockpit-side view'),
      (OLDREF + 'R08_j16_pylon_from_below.png', 'R08: J-16 pylon from below - light cross units, metal feet'),
      (W + '/new_empty_under.png', 'ALM v3 from below (light gray arms, steel feet)')],
     2, 800, 420, 'J-11BG / J-11BHG pylon v3 - photos vs ALM model', [LINES['new']], OUT + '/4b_compare_new_photos.png')
grid([(REF + 'R45b_su27ubk_ccas2025_front_left_view.png', 'R45: Su-27UBK, Changchun 2025 - single transition beam under the right wing'),
      (W + '/j11_empty_photo.png', 'ALM v3 J-11 pylon on j-11.obj, similar low front-left view'),
      (REF + 'R47_su34_bd3usk_fab500_loading_milru.png', 'R47: Su-34, FAB-500 going onto a BD3-USK (Russian MoD 2015)'),
      (W + '/j11_single500_q34.png', 'ALM v3 J-11 pylon + game FAB-500'),
      (OLDREF + 'R14_bd3-usk-a_product_photo.jpg', 'R14: BD3-USK-A product photo (slanted ends, yokes)'),
      (V3 + '/j11/renders/alm_pyl_j11_w_side.png', 'ALM v3 J-11 pylon, side (orthographic)')],
     2, 800, 420, 'J-11 / J-11A pylon v3 - photos vs ALM model', [LINES['j11']], OUT + '/4c_compare_j11_photos.png')

# ---------------------------------------------------------------- v1 / v2 -> v3
V1R = '/home/claude/models/pyl_j11b/renders/alm_pyl_j11b_w_side.png'
grid([(V1R, 'v1 J-11B pylon (faired, 2.59 m) - replaced'),
      (V3 + '/old/renders/alm_pyl_j11b_w_side.png', 'v3 J-11B / BH: beam 0.70 m + holder 2.12 m'),
      ('/home/claude/models/pyl_j11/renders/alm_pyl_j11_w_side.png', 'v2 J-11 / J-11A: two 0.24 m blocks, holder close to the wing'),
      (V3 + '/j11/renders/alm_pyl_j11_w_side.png', 'v3 J-11 / J-11A: one 0.70 m beam (0.27 m deep) + holder'),
      ('/home/claude/models/pyl_j11b_new/renders/alm_pyl_j11b_new_w_side.png', 'v2 J-11BG: 2.75 m, red-brown feet'),
      (V3 + '/new/renders/alm_pyl_j11b_new_w_side.png', 'v3 J-11BG: 2.60 m, steel feet, light gray arms')],
     2, 800, 420, 'What changed: v1 / v2 -> v3 (side views, same scale per row only roughly)',
     ['All three keep the pivot at the wing contact above the lock; container_place J-11B family 0,0.007559,0 / J-11 family 0,0.008924,0.'],
     OUT + '/4d_v1v2_to_v3.png')

# ---------------------------------------------------------------- overall contact sheet
cells = []
for t, (pre, combo, fam, num) in TYPES.items():
    R = '%s/%s/renders/%s_' % (V3, t, pre)
    cells += [(R + 'front34.png', '%s pylon alone - front 3/4' % fam), (R + 'closeup.png', '%s - lock / units close-up' % fam),
              (W + '/%s_empty_q34.png' % t, '%s: on the wing, empty' % fam),
              (W + '/%s_mbd3_q34.png' % t, '%s: pylon + MBD3 + 3 x FAB-250' % fam),
              (W + '/%s_single500_q34.png' % t, '%s: single FAB-500' % fam)]
grid(cells, 5, 520, 330, 'J-11 family inner-wing pylons - ALM 3.7.3 final meshes (W1S5 / W1S6), preview',
     [LINES['old'], LINES['new'], LINES['j11'],
      'Airframes: PLAAF Aircraft Pack J-11B.obj / j-11.obj; stores: base game wp_fab-250 / wp_fab-500 meshes (read only). Pylon geometry, textures and stencils original.'],
     OUT + '/00_contact_sheet.png')
