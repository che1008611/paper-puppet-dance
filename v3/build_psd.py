import importlib.util
import json
import math
import os
import subprocess

from PIL import Image

CLI = 'D:/软件66/PhotoCraft/photocraft-cli.exe'
SRC = 'C:/Users/<user>/WorkBuddy/2026-11-11-18-27-21/parts_v2/'
OUT = 'D:/<projects>/projects/puppet-dance/v3/out/'
os.makedirs(OUT, exist_ok=True)

spec = importlib.util.spec_from_file_location('compose', 'v3/compose.py')
compose = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compose)
P, FEAT, FEAT_S = compose.P, compose.FEAT, compose.FEAT_S
W, H = compose.CANVAS


def native(n):
    return Image.open(SRC + n + '.png').size


def scaled(name, img, s, left, top):
    w, h = native(img)
    cx, cy = left + w * s / 2, top + h * s / 2
    return (name, SRC + img + '.png', round(s * 100, 2), [round(cx, 2), round(cy, 2)], None)


def rotated(name, img, s, pivot_src, pivot_dst, rot_ccw):
    w, h = native(img)
    lc = (w / 2, h / 2)
    th = math.radians(rot_ccw)
    c, si = math.cos(th), math.sin(th)
    dx0, dy0 = (pivot_src[0] - lc[0]) * s, (pivot_src[1] - lc[1]) * s
    rx, ry = c * dx0 + si * dy0, -si * dx0 + c * dy0
    tf = {'scaleX': round(s * 100, 2), 'scaleY': round(s * 100, 2),
          'rotate': -rot_ccw, 'dx': round(-rx, 2), 'dy': round(-ry, 2)}
    return (name, SRC + img + '.png', 100, [round(pivot_dst[0], 2), round(pivot_dst[1], 2)], tf)


def layers():
    out = [
        scaled('01 back_hair', 'back_hair', P['bh_s'], P['bh_x'], P['bh_y']),
        scaled('02 dress', 'dress', P['dress_s'], P['dress_x'], P['dress_y']),
        scaled('03 face', 'face', P['face_s'], P['face_x'], P['face_y']),
    ]
    names = {'brow_left': '04 brow_L', 'brow_right': '05 brow_R', 'eye_left': '06 eye_L',
             'eye_right': '07 eye_R', 'nose': '08 nose', 'mouth': '09 mouth'}
    for n in ['brow_left', 'brow_right', 'eye_left', 'eye_right', 'nose', 'mouth']:
        s = FEAT_S[n]
        w, h = native(n)
        cx, cy = FEAT[n]
        out.append(scaled(names[n], n, s, cx - w * s / 2, cy - h * s / 2))
    out.append(scaled('10 front_hair', 'front_hair', P['fh_s'], P['fh_x'], P['fh_y']))
    out.append(rotated('11 arm_book', 'hand_book', P['hb_s'], (90, 2),
                       P['hb_shoulder'], P['hb_rot']))
    out.append(rotated('12 arm_reach', 'arm_reach', P['reach_s'], (37, 5),
                       P['reach_shoulder'], P['reach_rot']))
    return out


def main():
    out_psd = OUT + 'puppet_assembled.psd'
    if os.path.exists(out_psd):
        os.remove(out_psd)
    args = [CLI, 'run', '--new',
            json.dumps({'width': W, 'height': H, 'mode': 'rgb', 'depth': 8,
                        'background': 'transparent', 'resolution': 144})]
    for name, path, scale, center, tf in layers():
        args += ['--cmd', 'file.placeEmbedded', '--params', json.dumps({
            'path': path, 'scale': scale, 'fit': False,
            'smartObject': True, 'center': center})]
        args += ['--cmd', 'layer.renameLayer', '--params', json.dumps({'name': name})]
        if tf:
            args += ['--cmd', 'edit.transform', '--params', json.dumps(tf)]
    args += ['--cmd', 'layer.delete', '--params', json.dumps({'layer': 2})]
    args += ['--out', out_psd]
    r = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace')
    print(r.stdout[-900:])
    print(r.stderr[-400:])
    print('exit', r.returncode)


if __name__ == '__main__':
    main()
