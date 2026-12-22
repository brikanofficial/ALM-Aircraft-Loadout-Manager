"""Review sheets for the J-11 family pylons v2 -> /mnt/user-data/outputs/pylon_j11b_v2/ (files named for the review folder)."""
import json, os, shutil, glob
from PIL import Image, ImageDraw, ImageFont

NEW, J11 = '/home/claude/models/pyl_j11b_new', '/home/claude/models/pyl_j11'
W = '/home/claude/models/v2wing'
REF = '/home/claude/models/v2refs/'
OLD = '/mnt/user-data/uploads/common--Sea Power/_mod_dev/ALM2/review/pylon_j11b/refs/'
OUT = '/mnt/user-data/outputs/pylon_j11b_v2'
os.makedirs(OUT + '/refs', exist_ok=True)
F = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf'
BG, FG, FG2 = (36, 37, 39), (236, 236, 230), (200, 200, 194)


def stats(d):
    return json.load(open(d + '/final_stats.json'))['triangles'], json.load(open(d + '/layout.json'))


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


tn, ln = stats(NEW)
tj, lj = stats(J11)
tnc, lnc = stats(NEW + '/combo')
tjc, ljc = stats(J11 + '/combo')
cl_n = {r: json.load(open('%s/clearance_j11b_%s.json' % (W, r))) for r in ('empty', 'mbd3', 'single250', 'single500', 'alm371') if os.path.exists('%s/clearance_j11b_%s.json' % (W, r))}
cl_j = {r: json.load(open('%s/clearance_j11_%s.json' % (W, r))) for r in ('empty', 'mbd3', 'single250', 'single500', 'alm371') if os.path.exists('%s/clearance_j11_%s.json' % (W, r))}
tri_n = 'New pylon: LOD0 %d / LOD1 %d / LOD2 %d tris (bake source %d); pylon + MBD3: %d / %d / %d; textures 2048' % (
    tn['lod0'], tn['lod1'], tn['lod2'], ln['triangles_high'], tnc['lod0'], tnc['lod1'], tnc['lod2'])
tri_j = 'J-11 / J-11A pylon: LOD0 %d / LOD1 %d / LOD2 %d tris (bake source %d); pylon + MBD3: %d / %d / %d; textures 2048' % (
    tj['lod0'], tj['lod1'], tj['lod2'], lj['triangles_high'], tjc['lod0'], tjc['lod1'], tjc['lod2'])


def clr(c, k):
    return ('%.2f m' % c[k]['clearance_m']) if k in c else 'n/a'


# ---------------------------------------------------------------- copy single renders under review names
copies = []
for src, dst in ((NEW + '/renders/alm_pyl_j11b_new_w_%s.png', '01_new_pylon_%s.png'), (J11 + '/renders/alm_pyl_j11_w_%s.png', '05_j11_pylon_%s.png'),
                 (NEW + '/combo/renders/alm_rk_j11b_new_pyl_mbd3_%s.png', '03_new_combo_%s.png'), (J11 + '/combo/renders/alm_rk_j11_pyl_mbd3_%s.png', '07_j11_combo_%s.png')):
    for v in ('front34', 'rear34', 'side', 'top', 'underside', 'closeup', 'with_stores', 'contact_sheet'):
        if os.path.exists(src % v):
            shutil.copy(src % v, OUT + '/' + dst % v); copies.append(dst % v)
for f in glob.glob(W + '/*.png'):
    b = os.path.basename(f)
    af, sc, v = b[:-4].split('_', 2)
    pre = {'j11b': {'empty': '02_new_empty', 'mbd3': '03_new_mbd3', 'single250': '04_new_single_fab250', 'single500': '04_new_single_fab500', 'alm371': '10_new_alm371'},
           'j11': {'empty': '06_j11_empty', 'mbd3': '07_j11_mbd3', 'single250': '08_j11_single_fab250', 'single500': '08_j11_single_fab500', 'alm371': '10_j11_alm371'}}[af][sc]
    shutil.copy(f, '%s/%s_%s.png' % (OUT, pre, v))
for f in glob.glob(REF + '*.png'):
    shutil.copy(f, OUT + '/refs/' + os.path.basename(f))

# ---------------------------------------------------------------- photo comparisons
grid([(REF + 'R22_j11bg_70305_static_ccas2023_wing.png', 'R22: J-11BG 70305, Changchun 2023 static - slab-sided inner pylon'),
      (W + '/j11b_empty_photo.png', 'ALM newer pylon on the J-11B game model, similar low left view'),
      (REF + 'R24_j11bg_cockpit_view_j16_type_pylons.png', 'R24: J-11BG from the cockpit (ETC Weibo, Jul 2023), J-16-type inner pylon'),
      (W + '/j11b_empty_q34.png', 'ALM newer pylon on W1S5, front 3/4 from below (no cockpit-angle match)')],
     2, 800, 400, 'Newer pylon (J-11BG / J-16 universal type) - photos vs ALM model', [tri_n], OUT + '/09_compare_new_photos.png')
grid([(OLD + 'R08_j16_pylon_from_below.png', 'R08: J-16 pylon from below - nose window, two cross-shaped ejector / brace units, hook slot'),
      (W + '/j11b_empty_under.png', 'ALM newer pylon from below (W1S5)'),
      (REF + 'R25_j16_78731_side_pylons.png', 'R25: J-16 78731, side - shallow slab pylons'),
      (NEW + '/renders/alm_pyl_j11b_new_w_side.png', 'ALM newer pylon, side (orthographic)')],
     2, 800, 520, 'Newer pylon - J-16 references vs ALM model', [tri_n], OUT + '/09_compare_new_j16.png')
grid([(REF + 'R29_su27ubk_ccas2025_static_wing.png', 'R29: Su-27UBK, Changchun 2025 - Su-27SK wing stations'),
      (W + '/j11_empty_photo.png', 'ALM J-11 pylon on the j-11.obj game model, similar view'),
      (OLD + 'R17_gwh_su27ub_bd3usk_pylon_C.png', 'R17: GWH Su-27UB kit - BD3-USK-A holder (parts 3 + 4) with notches for the blocks'),
      (J11 + '/renders/alm_pyl_j11_w_front34.png', 'ALM J-11 pylon: two transition blocks + BD3-USK-A-type holder'),
      (OLD + 'R14_bd3-usk-a_product_photo.jpg', 'R14: BD3-USK-A product photo (yokes, slanted ends)'),
      (REF + 'R28_j11b_ccas2025_static_bare_blocks.png', 'R28: J-11B 2025 static - bare transition blocks (holders off)')],
     2, 800, 400, 'J-11 / J-11A pylon (Su-27SK type) - references vs ALM model', [tri_j], OUT + '/09_compare_j11_photos.png')
grid([(W + '/j11b_alm371_side.png', 'J-11B, ALM 3.7.1: MBD3 against the wing, ground %s' % clr(cl_n, 'alm371')),
      (W + '/j11b_mbd3_side.png', 'J-11B newer pylon + MBD3 + 3 x FAB-250, ground %s' % clr(cl_n, 'mbd3')),
      (W + '/j11_alm371_side.png', 'J-11 / J-11A, ALM 3.7.1: MBD3 raised 0.53 m, ground %s' % clr(cl_j, 'alm371')),
      (W + '/j11_mbd3_side.png', 'J-11 / J-11A pylon + MBD3 + 3 x FAB-250, ground %s' % clr(cl_j, 'mbd3'))],
     2, 800, 450, 'MBD3-U6-68 at W1S5 / W1S6: ALM 3.7.1 vs pylon (game FAB-250M-62 on locks 1, 4, 6)',
     ['Ground clearance = lowest store point to the effective ground at the station (ALM 3.7.1 ground_m as reference).'], OUT + '/10_before_after_371.png')

# ---------------------------------------------------------------- overall contact sheet
P, Q = NEW + '/renders/alm_pyl_j11b_new_w_', J11 + '/renders/alm_pyl_j11_w_'
cells = [(P + 'front34.png', 'Newer pylon alone - front 3/4'), (P + 'side.png', 'Newer pylon - side'), (P + 'closeup.png', 'Newer pylon - hooks, ejector / brace units'),
         (W + '/j11b_empty_q34.png', 'J-11B: newer pylon on W1S5, empty'),
         (W + '/j11b_mbd3_q34.png', 'J-11B: pylon + MBD3 + 3 x FAB-250 (game mesh)'), (W + '/j11b_single250_q34.png', 'J-11B: single FAB-250 (game mesh)'),
         (W + '/j11b_single500_q34.png', 'J-11B: single FAB-500 (game mesh)'), (W + '/j11b_empty_front.png', 'J-11B: both pylons, front'),
         (Q + 'front34.png', 'J-11 / J-11A pylon alone - front 3/4'), (Q + 'side.png', 'J-11 / J-11A pylon - side'), (Q + 'closeup.png', 'J-11 pylon - D3-UM lock bay'),
         (W + '/j11_empty_q34.png', 'J-11: pylon on W1S5, empty'),
         (W + '/j11_mbd3_q34.png', 'J-11: pylon + MBD3 + 3 x FAB-250'), (W + '/j11_single250_q34.png', 'J-11: single FAB-250'),
         (W + '/j11_single500_q34.png', 'J-11: single FAB-500'), (W + '/j11_empty_front.png', 'J-11: both pylons, front')]
grid(cells, 4, 600, 380, 'J-11 family inner-wing pylons v2 (W1S5 / W1S6) - ALM preview (not in the game)',
     [tri_n, tri_j,
      'Ground clearance (lowest store): J-11B newer pylon MBD3 %s, FAB-250 %s, FAB-500 %s;  J-11 MBD3 %s, FAB-250 %s, FAB-500 %s' % (
          clr(cl_n, 'mbd3'), clr(cl_n, 'single250'), clr(cl_n, 'single500'), clr(cl_j, 'mbd3'), clr(cl_j, 'single250'), clr(cl_j, 'single500')),
      'Airframes: PLAAF Aircraft Pack J-11B.obj / j-11.obj; stores: base game wp_fab-250 / wp_fab-500 meshes (read only). Pylon geometry, textures and stencils original.'],
     OUT + '/00_contact_sheet.png')
print('copied', len(copies))
