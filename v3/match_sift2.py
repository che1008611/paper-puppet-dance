import json

import cv2
import numpy as np

SRC = 'C:/Users/<user>/WorkBuddy/2026-11-11-18-27-21/parts_v2/'
ORIG = 'v3/original.png'
PARTS = ['face', 'brow_left', 'brow_right', 'eye_left', 'eye_right', 'nose',
         'mouth', 'hand_book', 'arm_reach', 'back_hair']

o = cv2.imread(ORIG, cv2.IMREAD_UNCHANGED)
og = cv2.cvtColor(o[..., :3], cv2.COLOR_BGR2GRAY)
sift = cv2.SIFT_create(nfeatures=40000, contrastThreshold=0.002,
                       edgeThreshold=20, sigma=1.0)
ko, do = sift.detectAndCompute(og, None)
bf = cv2.BFMatcher()

res = {}
for name in PARTS:
    p = cv2.imread(SRC + name + '.png', cv2.IMREAD_UNCHANGED)
    h, w = p.shape[:2]
    k = max(1, int(round(160 / max(h, w))))
    if k > 1:
        p = cv2.resize(p, (w * k, h * k), interpolation=cv2.INTER_CUBIC)
    pg = cv2.cvtColor(p[..., :3], cv2.COLOR_BGR2GRAY)
    kp, d = sift.detectAndCompute(pg, p[..., 3])
    if d is None or len(kp) < 4:
        print(name, 'too few kp', len(kp))
        continue
    m = bf.knnMatch(d, do, k=2)
    good = [a for a, b in m if a.distance < 0.8 * b.distance]
    if len(good) < 5:
        print(name, 'too few good', len(good))
        continue
    src = np.float32([kp[g.queryIdx].pt for g in good]).reshape(-1, 1, 2) / k
    dst = np.float32([ko[g.trainIdx].pt for g in good]).reshape(-1, 1, 2)
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC,
                                         ransacReprojThreshold=2.0)
    if M is None:
        print(name, 'no model')
        continue
    s = float(np.hypot(M[0, 0], M[1, 0]))
    ang = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
    cc = cv2.transform(np.float32([[[w / 2, h / 2]]]), M)[0, 0]
    res[name] = {'scale': round(s, 4), 'angle': round(ang, 3),
                 'center': [round(float(cc[0]), 2), round(float(cc[1]), 2)],
                 'inliers': int(inl.sum()), 'good': len(good), 'up': k,
                 'size': [w, h]}
    print(name, res[name], flush=True)

json.dump(res, open('v3/match_sift2.json', 'w'), indent=1)
