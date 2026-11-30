import json

import cv2
import numpy as np
from PIL import Image

SRC = 'C:/Users/<user>/WorkBuddy/2026-11-11-18-27-21/parts_v2/'
ORIG = 'v3/original.png'
PARTS = ['back_hair', 'dress', 'face', 'brow_left', 'brow_right', 'eye_left',
         'eye_right', 'nose', 'mouth', 'front_hair', 'hand_book', 'arm_reach']

orig = cv2.imread(ORIG, cv2.IMREAD_UNCHANGED)
if orig.shape[2] == 4:
    oa = orig[..., 3] > 16
    oc = cv2.cvtColor(orig[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32)
else:
    oc = cv2.cvtColor(orig, cv2.COLOR_BGR2GRAY).astype(np.float32)
    oa = np.ones(oc.shape, bool)
oc = oc * oa

res = {}
for name in PARTS:
    part = cv2.imread(SRC + name + '.png', cv2.IMREAD_UNCHANGED)
    h, w = part.shape[:2]
    pa = part[..., 3] > 16
    pg = cv2.cvtColor(part[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32)
    pg = pg * pa
    best = None
    lo, hi, step = 0.30, 2.30, 0.02
    s = lo
    while s <= hi + 1e-9:
        nw, nh = int(round(w * s)), int(round(h * s))
        if nw < 6 or nh < 6 or nw > oc.shape[1] or nh > oc.shape[0]:
            s += step
            continue
        t = cv2.resize(pg, (nw, nh), interpolation=cv2.INTER_AREA)
        ta = cv2.resize(pa.astype(np.uint8), (nw, nh), interpolation=cv2.INTER_NEAREST)
        # zero out transparent template pixels
        t = t * ta
        r = cv2.matchTemplate(oc, t, cv2.TM_CCOEFF_NORMED)
        r = np.nan_to_num(r, nan=-1.0, posinf=-1.0, neginf=-1.0)
        _, mx, _, mloc = cv2.minMaxLoc(r)
        if best is None or mx > best[0]:
            best = (float(mx), s, int(mloc[0]), int(mloc[1]), nw, nh)
        s = round(s + step, 4)
    res[name] = {'score': round(best[0], 4), 'scale': round(best[1], 3),
                 'left': best[2], 'top': best[3], 'w': best[4], 'h': best[5]}
    print(name, res[name], flush=True)

json.dump(res, open('v3/match.json', 'w'), indent=1)
