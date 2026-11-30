import json
import sys

import cv2
import numpy as np

SRC = 'C:/Users/<user>/WorkBuddy/2026-11-11-18-27-21/parts_v2/'
ORIG = 'v3/original.png'

o = cv2.imread(ORIG, cv2.IMREAD_UNCHANGED).astype(np.float32)
al = o[..., 3:4] / 255.0
og = cv2.cvtColor(o[..., :3], cv2.COLOR_BGR2GRAY) * al[..., 0]
og = cv2.GaussianBlur(og, (3, 3), 0)
gx = cv2.Sobel(og, cv2.CV_32F, 1, 0, ksize=3)
gy = cv2.Sobel(og, cv2.CV_32F, 0, 1, ksize=3)
oe = cv2.magnitude(gx, gy)


def edge_of(path, mask_thr=64):
    p = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    g = cv2.cvtColor(p[..., :3].astype(np.float32), cv2.COLOR_BGR2GRAY)
    a = p[..., 3].astype(np.float32)
    g = cv2.GaussianBlur(g, (3, 3), 0)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    e = cv2.magnitude(gx, gy) * (a / 255.0)
    m = (a > mask_thr).astype(np.float32)
    # erode mask slightly so border edges do not dominate
    m = cv2.erode(m, np.ones((3, 3), np.uint8))
    return e, m, a


def best(name, s0, s1, ds, region=None, mask_thr=64):
    e, m, a = edge_of(SRC + name + '.png', mask_thr)
    h, w = e.shape
    bestv = None
    s = s0
    while s <= s1 + 1e-9:
        nw, nh = int(round(w * s)), int(round(h * s))
        if nw < 6 or nh < 6 or nw >= oe.shape[1] or nh >= oe.shape[0]:
            s = round(s + ds, 4)
            continue
        t = cv2.resize(e, (nw, nh), interpolation=cv2.INTER_AREA)
        mm = cv2.resize(m, (nw, nh), interpolation=cv2.INTER_NEAREST)
        if mm.mean() < 0.05:
            s = round(s + ds, 4)
            continue
        img = oe
        if region:
            x0, y0, x1, y1 = region
            img = oe[y0:y1, x0:x1]
        r = cv2.matchTemplate(img, t, cv2.TM_CCORR_NORMED, mask=mm)
        r = np.nan_to_num(r, nan=-1, posinf=-1, neginf=-1)
        _, mx, _, mloc = cv2.minMaxLoc(r)
        if bestv is None or mx > bestv[0]:
            ox = region[0] if region else 0
            oy = region[1] if region else 0
            bestv = (float(mx), round(s, 3), mloc[0] + ox, mloc[1] + oy, nw, nh)
        s = round(s + ds, 4)
    return bestv


if __name__ == '__main__':
    jobs = {
        'dress': (1.10, 1.32, 0.01, None),
        'front_hair': (0.85, 1.05, 0.01, None),
        'back_hair': (0.9, 2.0, 0.02, None),
        'face': (0.58, 0.80, 0.01, (350, 30, 640, 330)),
        'eye_left': (0.30, 0.62, 0.01, (390, 110, 500, 210)),
        'eye_right': (0.30, 0.62, 0.01, (460, 110, 570, 210)),
        'brow_left': (0.30, 0.62, 0.01, (390, 100, 500, 190)),
        'brow_right': (0.30, 0.62, 0.01, (460, 100, 570, 190)),
        'mouth': (0.30, 0.62, 0.01, (430, 150, 540, 240)),
        'nose': (0.25, 0.55, 0.01, (430, 140, 530, 230)),
        'arm_reach': (0.5, 1.2, 0.02, None),
        'hand_book': (0.5, 1.2, 0.02, None),
    }
    out = {}
    for n, (a0, a1, d, reg) in jobs.items():
        r = best(n, a0, a1, d, reg)
        out[n] = {'score': round(r[0], 4), 'scale': r[1], 'left': r[2],
                  'top': r[3], 'w': r[4], 'h': r[5]}
        print(n, out[n], flush=True)
    json.dump(out, open('v3/match_edge.json', 'w'), indent=1)
