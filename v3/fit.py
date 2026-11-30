import json
import sys

import cv2
import numpy as np

D = 'C:/Users/<user>/WorkBuddy/2026-11-11-18-27-21/parts_v2/'
ORIG = 'v3/original.png'


def load_orig():
    o = cv2.imread(ORIG, cv2.IMREAD_UNCHANGED)
    return o


def patches(part, n=3, frac=0.34):
    """opaque tiles of the part, in part coords"""
    h, w = part.shape[:2]
    a = (part[..., 3] > 250).astype(np.uint8)
    ph, pw = int(h * frac), int(w * frac)
    out = []
    for gy in range(n):
        for gx in range(n):
            y0 = int((h - ph) * gy / (n - 1))
            x0 = int((w - pw) * gx / (n - 1))
            if a[y0:y0 + ph, x0:x0 + pw].mean() > 0.995:
                out.append((x0, y0, pw, ph))
    return out


def fit(name, scales, region=None, n=3, frac=0.34, topk=6):
    orig = load_orig()
    part = cv2.imread(D + name + '.png', cv2.IMREAD_UNCHANGED)
    if region is None:
        region = (0, 0, orig.shape[1], orig.shape[0])
    x0, y0, x1, y1 = region
    roi = cv2.cvtColor(orig[y0:y1, x0:x1, :3], cv2.COLOR_BGR2GRAY).astype(np.float32)
    best = []
    for s in scales:
        im = cv2.resize(part, (max(4, int(round(part.shape[1] * s))),
                               max(4, int(round(part.shape[0] * s)))),
                        interpolation=cv2.INTER_AREA)
        pts = patches(part, n, frac)
        for (px, py, pw, ph) in pts:
            gx, gy = int(px * s), int(py * s)
            gwx, gwy = int(pw * s), int(ph * s)
            t = cv2.cvtColor(im[gy:gy + gwy, gx:gx + gwx, :3], cv2.COLOR_BGR2GRAY).astype(np.float32)
            if t.shape[0] >= roi.shape[0] or t.shape[1] >= roi.shape[1]:
                continue
            r = cv2.matchTemplate(roi, t, cv2.TM_CCOEFF_NORMED)
            r = np.nan_to_num(r, nan=-1, posinf=-1, neginf=-1)
            _, mx, _, ml = cv2.minMaxLoc(r)
            tx = x0 + ml[0] - gx
            ty = y0 + ml[1] - gy
            best.append((mx, round(s, 4), tx, ty, (px, py)))
    best.sort(reverse=True)
    for b in best[:topk]:
        print('  %-12s score=%.4f s=%.3f tx=%d ty=%d tile=%s' % ((name,) + b))
    return best


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    R = json.loads(sys.argv[2]) if len(sys.argv) > 2 else None
    region = tuple(R) if R else None
    if which == 'all':
        names = ['dress', 'face', 'front_hair', 'back_hair', 'hand_book', 'arm_reach']
        for n in names:
            sc = np.arange(1.05, 1.35, 0.01) if n in ('dress', 'face') else np.arange(0.85, 1.35, 0.01)
            fit(n, sc, region)
    else:
        lo, hi = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (0.8, 1.4)
        fit(which, np.arange(lo, hi, 0.005), region)
