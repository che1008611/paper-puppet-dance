import json

import cv2
import numpy as np

SRC = 'C:/Users/<user>/WorkBuddy/2026-11-11-18-27-21/parts_v2/'
ORIG = 'v3/original.png'
PARTS = ['back_hair', 'dress', 'face', 'brow_left', 'brow_right', 'eye_left',
         'eye_right', 'nose', 'mouth', 'front_hair', 'hand_book', 'arm_reach']

o = cv2.imread(ORIG, cv2.IMREAD_UNCHANGED).astype(np.float32)
if o.shape[2] == 4:
    a = o[..., 3:4] / 255.0
    o = o[..., :3] * a
og = cv2.cvtColor(o, cv2.COLOR_BGR2GRAY)

res = {}
for name in PARTS:
    p = cv2.imread(SRC + name + '.png', cv2.IMREAD_UNCHANGED)
    h, w = p.shape[:2]
    pg = cv2.cvtColor(p[..., :3].astype(np.float32), cv2.COLOR_BGR2GRAY)
    pa = p[..., 3]
    best = None
    s = 0.50
    while s <= 1.80001:
        nw, nh = int(round(w * s)), int(round(h * s))
        if nh < 8 or nw < 8:
            s += 0.05
            continue
        t = cv2.resize(pg, (nw, nh), interpolation=cv2.INTER_AREA)
        m = cv2.resize(pa, (nw, nh), interpolation=cv2.INTER_NEAREST)
        m = (m > 64).astype(np.float32)
        if m.mean() < 0.15:
            s += 0.05
            continue
        # normalize: SSD per mask pixel
        r = cv2.matchTemplate(og, t, cv2.TM_SQDIFF, mask=m)
        r = np.nan_to_num(r, nan=1e18, posinf=1e18, neginf=1e18)
        mn, _, mloc, _ = cv2.minMaxLoc(r)
        score = mn / max(m.sum(), 1)
        if best is None or score < best[0]:
            best = (score, round(s, 3), int(mloc[0]), int(mloc[1]), nw, nh)
        s = round(s + 0.05, 4)
    res[name] = {'rmse': round(float(np.sqrt(best[0])), 3), 'scale': best[1],
                 'left': best[2], 'top': best[3], 'w': best[4], 'h': best[5]}
    print(name, res[name], flush=True)

json.dump(res, open('v3/match_ssd.json', 'w'), indent=1)
