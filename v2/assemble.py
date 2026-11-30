import json
import sys

import numpy as np
from PIL import Image

D = 'C:/Users/<user>/WorkBuddy/2026-11-11-18-27-21/parts_v2/'
CANVAS = (1920, 1071)


def load(n):
    return Image.open(D + n + '.png').convert('RGBA')


def place(base, img, scale, left, top):
    w = max(1, int(round(img.width * scale)))
    h = max(1, int(round(img.height * scale)))
    im = img.resize((w, h), Image.LANCZOS)
    base.alpha_composite(im, (int(round(left)), int(round(top))))


FEAT = {
    'brow_left':  (905.5, 339.5),
    'brow_right': (1050.0, 339.5),
    'eye_left':   (889.5, 399.5),
    'eye_right':  (1066.0, 399.5),
    'nose':       (979.5, 470.5),
    'mouth':      (978.0, 531.5),
}
GC = (977.75, 399.5)


def build(p):
    base = Image.new('RGBA', CANVAS, (0, 0, 0, 0))
    sf = p['face_scale']
    face_img = load('face')
    head_h = 263 * sf
    head_w = 193 * sf
    fx = p['neck_x']
    neck_bottom = p['neck_y']
    face_top = neck_bottom - head_h
    chin = face_top + 225 / 263 * head_h
    # back hair behind everything
    bh = load('back_hair')
    place(base, bh, p['bh_scale'], fx - 202.5 * p['bh_scale'] + p['bh_dx'], face_top - p['bh_up'])
    # dress
    place(base, load('dress'), p['dress_scale'], p['dress_x'], p['dress_y'])
    # face
    place(base, face_img, sf, fx - head_w / 2, face_top)
    # features
    sfe = p['feat_scale']
    bangs = face_top + p['bangs_frac'] * head_h
    eye_y = bangs + p['eye_frac'] * (chin - bangs)
    for n, (cx, cy) in FEAT.items():
        im = load(n)
        nx = fx + (cx - GC[0]) * sfe
        ny = eye_y + (cy - GC[1]) * sfe
        place(base, im, sfe, nx - im.width * sfe / 2, ny - im.height * sfe / 2)
    # front hair over face
    fh = load('front_hair')
    place(base, fh, p['fh_scale'], fx - p['fh_hole_cx'] * p['fh_scale'] + p['fh_dx'],
          bangs - p['fh_hole_top'] * p['fh_scale'])
    # sleeves
    place(base, load('sleeve_left'), p['arm_scale'], p['sl_x'], p['sl_y'])
    place(base, load('hand_book'), p['arm_scale'], p['hb_x'], p['hb_y'])
    return base


P = {
    'dress_scale': 1.0, 'dress_x': 560, 'dress_y': 0,
    'face_scale': 0.95, 'neck_x': 945, 'neck_y': 58,
    'feat_scale': 0.40, 'bangs_frac': 0.40, 'eye_frac': 0.32,
    'bh_scale': 1.0, 'bh_up': 20, 'bh_dx': 0,
    'fh_scale': 1.0, 'fh_hole_cx': 150, 'fh_hole_top': 195, 'fh_dx': 0,
    'arm_scale': 1.0, 'sl_x': 560 + 179, 'sl_y': 100,
    'hb_x': 560 + 393, 'hb_y': 115,
}

if __name__ == '__main__':
    variants = []
    for sf in (0.80, 0.92, 1.05):
        p = dict(P)
        p['face_scale'] = sf
        p['feat_scale'] = 0.40
        variants.append((sf, p))
    imgs = []
    for sf, p in variants:
        im = build(p)
        im.save('v2/var_%.2f.png' % sf)
        crop = im.crop((700, 0, 1200, 620))
        imgs.append(crop)
    sheet = Image.new('RGBA', (500 * len(imgs), 620), (0, 0, 0, 0))
    for i, im in enumerate(imgs):
        sheet.alpha_composite(im, (500 * i, 0))
    sheet.save('v2/variants_head.png')
    print('ok')
