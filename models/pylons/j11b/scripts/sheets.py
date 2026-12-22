"""Review sheets for the J-11B pylon: photo comparisons, 3.7.1 vs pylon, overall contact sheet.
Writes into /mnt/user-data/outputs/pylon_j11b/review/."""
import json, os
from PIL import Image, ImageDraw, ImageFont

R = '/home/claude/models/pyl_j11b'
W = R + '/renders/wing'
OUT = '/mnt/user-data/outputs/pylon_j11b/review'
F = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf'
BG, FG, FG2 = (36, 37, 39), (236, 236, 230), (200, 200, 194)
st = json.load(open(R + '/final_stats.json'))['triangles']
lay = json.load(open(R + '/layout.json'))


def fit(im, w, h):
    im = im.convert('RGB')
    s = min(w / im.width, h / im.height)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def grid(cells, cols, tw, th, title, foot=(), path=None, lab=30):
    rows = (len(cells) + cols - 1) // cols
    pad = 12
    Wd = cols * tw + (cols + 1) * pad
    Hd = 64 + rows * (th + lab + pad) + pad + 34 * len(foot)
    S = Image.new('RGB', (Wd, Hd), BG)
    d = ImageDraw.Draw(S)
    d.text((pad, 16), title, font=ImageFont.truetype(F, 28), fill=FG)
    fl = ImageFont.truetype(F, 18)
    for i, (img, label) in enumerate(cells):
        c, r = i % cols, i // cols
        x0, y0 = pad + c * (tw + pad), 64 + r * (th + lab + pad)
        if img:
            im = fit(Image.open(img), tw, th)
            S.paste(im, (x0 + (tw - im.width) // 2, y0 + (th - im.height) // 2))
        d.text((x0 + 4, y0 + th + 5), label, font=fl, fill=FG2)
    y = 64 + rows * (th + lab + pad) + 4
    for k, line in enumerate(foot):
        d.text((pad, y + k * 32), line, font=ImageFont.truetype(FR, 20), fill=FG2)
    S.save(path)
    print(path, S.size)


tri = 'Pylon triangles: LOD0 %d, LOD1 %d, LOD2 %d (high-poly bake source %d); textures 2048 diff / spec / nrm' % (
    st['lod0'], st['lod1'], st['lod2'], lay['triangles_high'])

# ---------------------------------------------------------------- photo comparisons
REF = OUT + '/refs/'
grid([('/mnt/user-data/uploads/91090e03-image.png', "User photo: J-11B, PL-12 on the inner wing pylons (Planespotters.net, Yiran)"),
      (W + '/wing_empty_photo_j11b.png', 'ALM pylon on the J-11B game model, empty, similar angle'),
      (REF + 'R03_j11b_40636_pl12_wing_pylons.png', 'J-11B 40636: rounded pylon nose ahead of the leading edge (R03)'),
      (W + '/wing_empty_side.png', 'ALM pylon, side (orthographic), W1S5 right wing from outboard')],
     2, 800, 520, 'J-11B wing pylon - user photo and references vs ALM model',
     ['The photos show the PL-12 launcher fit; the ALM pylon is the bomb fit (transition fairing + BD3-USK-type holder) for the same spot.', tri],
     OUT + '/06_compare_j11b_photo.png')
grid([('/mnt/user-data/uploads/2097c35e-image.png', 'User photo: J-16 1601 with bombs on 6-bomb racks'),
      (W + '/wing_mbd3_photo_j16.png', 'ALM pylon + MBD3-U6-68 + 6 x FAB-250 (M54 placeholders) on the J-11B'),
      (REF + 'R01_user_photo_j16_racks_crop.png', 'User photo crop: the J-16 racks hang from a separate adapter'),
      (W + '/wing_mbd3_side.png', 'ALM pylon + MBD3, side (orthographic)')],
     2, 800, 520, 'Bombs on racks - user J-16 photo vs ALM pylon + MBD3-U6-68 on the J-11B',
     ['The J-16 has its own newer pylons in its game model (not changed); the J-11B gets the Su-27-lineage pylon + MBD3.',
      'Placeholders: FAB-250 M54 size (1.60 x 0.325 m), as in the earlier MBD3 previews; the game FAB-250 mesh (1.92 m) fits 3 on the rack.'],
     OUT + '/06_compare_j16_photo.png')
# ---------------------------------------------------------------- 3.7.1 vs pylon
grid([(W + '/wing_alm371_side.png', 'ALM 3.7.1 (installed): MBD3 raised 0.44 m, flush against the wing'),
      (W + '/wing_mbd3_side.png', 'With the pylon: MBD3 lug tops 0.33 m below the wing (rack 0.265 m lower)'),
      (W + '/wing_alm371_q34.png', 'ALM 3.7.1, front 3/4 below'),
      (W + '/wing_mbd3_q34.png', 'With the pylon, front 3/4 below')],
     2, 800, 500, 'W1S5 / W1S6 MBD3-U6-68: ALM 3.7.1 vs pylon', [tri], OUT + '/05_before_after_371.png')

# ---------------------------------------------------------------- overall contact sheet
P = R + '/renders/alm_pyl_j11b_w_'
cells = [(P + 'front34.png', 'Pylon alone - front 3/4 (from below)'), (P + 'side.png', 'Pylon alone - side (orthographic)'),
         (P + 'underside.png', 'Pylon alone - below (orthographic)'), (P + 'closeup.png', 'Lock bay: hooks 250 mm, ejector, sway braces'),
         (W + '/wing_empty_q34.png', 'On the wing, W1S5 (right), empty'), (W + '/wing_empty_side.png', 'On the wing, side'),
         (W + '/wing_empty_front.png', 'Front: both pylons W1S5 / W1S6'), (W + '/wing_empty_below.png', 'Below: pylons at 35 % chord'),
         (W + '/wing_mbd3_q34.png', 'MBD3-U6-68 + 6 x FAB-250 (placeholders)'), (W + '/wing_mbd3_front.png', 'MBD3 on both pylons, front'),
         (W + '/wing_single_q34.png', 'Single FAB-250 on the pylon'), (W + '/wing_single_side.png', 'Single FAB-250, side')]
grid(cells, 4, 600, 380, 'J-11B family inner-wing pylon (W1S5 / W1S6) - ALM preview (not in the game)',
     [tri, 'Origin = wing contact above the lock; container_place 0,0.007565,0; store lug tops 0.33 m below; one mesh for both wings.',
      'Airframe: PLAAF Aircraft Pack J-11B.obj (read only, for fit and preview). Pylon geometry, textures and stencils original.'],
     OUT + '/00_contact_sheet.png')
