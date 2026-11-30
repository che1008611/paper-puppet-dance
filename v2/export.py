import json
import os

from PIL import Image

D = 'C:/Users/<user>/WorkBuddy/2026-11-11-18-27-21/parts_v2/'
OUT = 'v2/comp/'
W, H = 1080, 1920
G = 1.37
OX, OY = 25.5 - 300 * G, 38.5 - 67 * G

P = dict(dress_x=300, dress_y=380, neck_x=685, neck_y=428,
         face_scale=1.05, feat_scale=0.40, bangs_frac=0.40, eye_frac=0.32,
         bh_scale=1.0, bh_up=20, fh_scale=1.0, fh_hole_cx=150, fh_hole_top=195,
         sl_x=517, sl_y=476, hb_x=660, hb_y=465)

FH = {'brow_left': (905.5, 339.5), 'brow_right': (1050.0, 339.5),
      'eye_left': (889.5, 399.5), 'eye_right': (1066.0, 399.5),
      'nose': (979.5, 470.5), 'mouth': (978.0, 531.5)}
GC = (977.75, 399.5)


def load(n):
    return Image.open(D + n + '.png').convert('RGBA')


def placement():
    sf = P['face_scale']
    head_h = 263 * sf
    face_top = P['neck_y'] - head_h
    chin = face_top + 225 / 263 * head_h
    bangs = face_top + P['bangs_frac'] * head_h
    eye_y = bangs + P['eye_frac'] * (chin - bangs)
    out = []
    out.append(('back_hair', load('back_hair'), P['bh_scale'],
                P['neck_x'] - 202.5 * P['bh_scale'], face_top - P['bh_up']))
    out.append(('dress', load('dress'), 1.0, P['dress_x'], P['dress_y']))
    out.append(('face', load('face'), sf, P['neck_x'] - 193 * sf / 2, face_top))
    for n, (cx, cy) in FH.items():
        im = load(n)
        nx = P['neck_x'] + (cx - GC[0]) * P['feat_scale']
        ny = eye_y + (cy - GC[1]) * P['feat_scale']
        out.append((n, im, P['feat_scale'], nx - im.width * P['feat_scale'] / 2,
                    ny - im.height * P['feat_scale'] / 2))
    out.append(('front_hair', load('front_hair'), P['fh_scale'],
                P['neck_x'] - P['fh_hole_cx'] * P['fh_scale'],
                bangs - P['fh_hole_top'] * P['fh_scale']))
    out.append(('sleeve_left', load('sleeve_left'), 1.0, P['sl_x'], P['sl_y']))
    out.append(('hand_book', load('hand_book'), 1.0, P['hb_x'], P['hb_y']))
    return out


ZORDER = ['back_hair', 'dress', 'face', 'brow_left', 'brow_right', 'eye_left',
          'eye_right', 'nose', 'mouth', 'front_hair', 'sleeve_left', 'hand_book']

PIVOTS_MASTER = {
    'root': (675, 1412),
    'torso': (685, 428),
    'Lsh': (667, 523),
    'Rsh': (750, 490),
    'fh': (690, 110),
    'bh': (685, 165),
    'eye_left': (649.7, 302.5),
    'eye_right': (720.3, 302.5),
}


def to_comp(x, y):
    return round(x * G + OX, 2), round(y * G + OY, 2)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    items = {n: (im, s, x, y) for n, im, s, x, y in placement()}
    for name in ZORDER:
        im, s, x, y = items[name]
        canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        w = int(round(im.width * s * G))
        h = int(round(im.height * s * G))
        sm = im.resize((w, h), Image.LANCZOS)
        px = int(round(x * G + OX))
        py = int(round(y * G + OY))
        canvas.alpha_composite(sm, (max(px, 0), max(py, 0)))
        canvas.save(OUT + name + '.png')
    piv = {k: to_comp(*v) for k, v in PIVOTS_MASTER.items()}
    with open('v2/pivots.json', 'w') as f:
        json.dump({'canvas': [W, H], 'pivots': piv}, f, indent=2)
    # flat reference still
    flat = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for name in ZORDER:
        flat.alpha_composite(Image.open(OUT + name + '.png'))
    flat.save('v2/flat.png')
    bg = Image.new('RGBA', (W, H), (238, 235, 230, 255))
    bg.alpha_composite(flat)
    bg.convert('RGB').save('v2/flat_bg.png')
    print(json.dumps(piv, indent=2))
