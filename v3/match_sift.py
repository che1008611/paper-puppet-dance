import json

import cv2
import numpy as np

SRC = 'C:/Users/<user>/WorkBuddy/2026-11-11-18-27-21/parts_v2/'
ORIG = 'v3/original.png'
PARTS = ['back_hair', 'dress', 'face', 'brow_left', 'brow_right', 'eye_left',
         'eye_right', 'nose', 'mouth', 'front_hair', 'hand_book', 'arm_reach']

o = cv2.imread(ORIG, cv2.IMREAD_UNCHANGED)
og = cv2.cvtColor(o[..., :3], cv2.COLOR_BGR2GRAY)

sift = cv2.SIFT_create(nfeatures=20000, contrastThreshold=0.005)
ko, do = sift.detectAndCompute(og, None)
print('orig kp', len(ko))
bf = cv2.BFMatcher()

res = {}
for name in PARTS:
    p = cv2.imread(SRC + name + '.png', cv2.IMREAD_UNCHANGED)
    pg = cv2.cvtColor(p[..., :3], cv2.COLOR_BGR2GRAY)
    mask = p[..., 3]
    kp, d = sift.detectAndCompute(pg, mask)
    if d is None or len(kp) < 4:
        print(name, 'too few kp', len(kp))
        continue
    m = bf.knnMatch(d, do, k=2)
    good = [a for a, b in m if a.distance < 0.72 * b.distance]
    if len(good) < 6:
        print(name, 'too few good', len(good))
        continue
    src = np.float32([kp[g.queryIdx].pt for g in good]).reshape(-1, 1, 2)
    dst = np.float32([ko[g.trainIdx].pt for g in good]).reshape(-1, 1, 2)
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC,
                                         ransacReprojThreshold=2.0)
    if M is None:
        print(name, 'no model')
        continue
    s = float(np.hypot(M[0, 0], M[1, 0]))
    ang = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
    h, w = pg.shape
    c = np.float32([[[w / 2, h / 2]]])
    cc = cv2.transform(c, M)[0, 0]
    res[name] = {'scale': round(s, 4), 'angle': round(ang, 3),
                 'center': [round(float(cc[0]), 2), round(float(cc[1]), 2)],
                 'inliers': int(inl.sum()), 'good': len(good),
                 'src_center': [w / 2, h / 2], 'size': [w, h]}
    print(name, res[name], flush=True)

json.dump(res, open('v3/match_sift.json', 'w'), indent=1)
