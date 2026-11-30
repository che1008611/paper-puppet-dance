import json
import math
import sys

import numpy as np
from PIL import Image

SRC = 'C:/Users/<user>/WorkBuddy/2026-11-11-18-27-21/parts_v2/'
CANVAS = (941, 1672)

_cache = {}


def load(n):
    if n not in _cache:
        _cache[n] = Image.open(SRC + n + '.png').convert('RGBA')
    return _cache[n]


def place(base, img, s, left, top):
    w = max(1, int(round(img.width * s)))
    h = max(1, int(round(img.height * s)))
    im = img.resize((w, h), Image.LANCZOS)
    base.alpha_composite(im, (int(round(left)), int(round(top))))


def place_rot(base, img, s, pivot_src, pivot_dst, angle_deg):
    w = max(1, int(round(img.width * s)))
    h = max(1, int(round(img.height * s)))
    im = img.resize((w, h), Image.LANCZOS)
    pad = 700
    big = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    big.alpha_composite(im, (pad, pad))
    px, py = pivot_src[0] * s + pad, pivot_src[1] * s + pad
    rot = big.rotate(angle_deg, resample=Image.BICUBIC, center=(px, py))
    base.alpha_composite(rot, (int(round(pivot_dst[0] - px)), int(round(pivot_dst[1] - py))))


FEAT = {
    'brow_left':  (443, 189),
    'brow_right': (499, 185),
    'eye_left':   (441, 210),
    'eye_right':  (497, 204),
    'nose':       (470, 227),
    'mouth':      (478, 241),
}

FEAT_S = {'brow_left': 0.44, 'brow_right': 0.44,
          'eye_left': 0.40, 'eye_right': 0.40,
          'nose': 0.38, 'mouth': 0.40}

P = {
    'dress_s': 1.2056, 'dress_x': 23.4, 'dress_y': 319.2,
    'face_s': 0.80, 'face_x': 402.8, 'face_y': 108.0,
    'fh_s': 0.9501, 'fh_x': 277.4, 'fh_y': 17.9,
    'bh_s': 1.75, 'bh_x': 120.4, 'bh_y': 25.0,
    'reach_s': 0.60, 'reach_shoulder': (543.0, 424.0), 'reach_rot': -12,
    'hb_s': 0.55, 'hb_shoulder': (396.0, 436.0), 'hb_rot': 35,
}


def build(p):
    base = Image.new('RGBA', CANVAS, (0, 0, 0, 0))
    place(base, load('back_hair'), p['bh_s'], p['bh_x'], p['bh_y'])
    place(base, load('dress'), p['dress_s'], p['dress_x'], p['dress_y'])
    place(base, load('face'), p['face_s'], p['face_x'], p['face_y'])
    for n, (cx, cy) in FEAT.items():
        im = load(n)
        s = FEAT_S[n]
        place(base, im, s, cx - im.width * s / 2, cy - im.height * s / 2)
    place(base, load('front_hair'), p['fh_s'], p['fh_x'], p['fh_y'])
    hb = load('hand_book')
    place_rot(base, hb, p['hb_s'], (90, 2), p['hb_shoulder'], p['hb_rot'])
    place_rot(base, load('arm_reach'), p['reach_s'], (37, 5),
              p['reach_shoulder'], p['reach_rot'])
    return base


if __name__ == '__main__':
    p = dict(P)
    if len(sys.argv) > 1:
        p.update(json.loads(sys.argv[1]))
    im = build(p)
    im.save('v3/assembled.png')
    bg = Image.new('RGBA', CANVAS, (240, 238, 232, 255))
    bg.alpha_composite(im)
    bg.convert('RGB').save('v3/assembled_bg.png')
    orig = Image.open('v3/original.png').convert('RGBA')
    ob = Image.new('RGBA', CANVAS, (240, 238, 232, 255))
    ob.alpha_composite(orig)
    sheet = Image.new('RGB', (CANVAS[0] * 2 + 20, CANVAS[1]), (235, 235, 235))
    sheet.paste(ob.convert('RGB'), (0, 0))
    sheet.paste(bg.convert('RGB'), (CANVAS[0] + 20, 0))
    sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save('v3/compare.png')
    print('ok')
