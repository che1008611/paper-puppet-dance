import cv2, numpy as np, json, glob, os

master = cv2.imread('work/master.jpg')
H, W = master.shape[:2]
mg = cv2.cvtColor(master, cv2.COLOR_BGR2GRAY)
gp = master.astype(np.float32)
master_a = (((np.minimum(gp[...,2], gp[...,0]) - gp[...,1]) < 32) * 255).astype(np.uint8)

sift = cv2.SIFT_create(nfeatures=8000)
kpm, dm = sift.detectAndCompute(mg, None)
bf = cv2.BFMatcher()

def key(img):
    b, g, r = [img[..., i].astype(np.float32) for i in range(3)]
    a = (((np.minimum(r, b) - g) < 40) * 255).astype(np.uint8)
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    return a

def reg(path):
    cell = cv2.imread(path)
    a = key(cell)
    ys, xs = np.where(a > 0)
    if len(xs) < 20:
        return {'error': 'empty'}
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    a = a[y0:y1, x0:x1]
    cell = cell[y0:y1, x0:x1]
    up = 3
    cellu = cv2.resize(cell, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC)
    au = cv2.resize(a, None, fx=up, fy=up, interpolation=cv2.INTER_NEAREST)
    cg = cv2.cvtColor(cellu, cv2.COLOR_BGR2GRAY)
    cg = cv2.bitwise_and(cg, cg, mask=au)
    kp, d = sift.detectAndCompute(cg, au)
    if d is None or len(d) < 6:
        return {'error': 'few kp', 'kp': 0}
    ms = bf.knnMatch(d, dm, k=2)
    good = [m for m, n in ms if m.distance < 0.8 * n.distance]
    if len(good) < 6:
        return {'error': 'few matches', 'good': len(good), 'kp': len(d)}
    q = np.float32([kp[m.queryIdx].pt for m in good])
    t = np.float32([kpm[m.trainIdx].pt for m in good])
    M, inl = cv2.estimateAffinePartial2D(q, t, method=cv2.RANSAC,
                                         ransacReprojThreshold=6.0, maxIters=8000,
                                         confidence=0.995, refineIters=20)
    if M is None:
        return {'error': 'est fail', 'good': len(good)}
    sc = float(np.sqrt(M[0, 0] ** 2 + M[1, 0] ** 2))
    rot = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
    ninl = int(inl.sum()) if inl is not None else 0
    return {'scale': round(sc, 4), 'rot': round(rot, 3),
            'tx': round(float(M[0, 2]), 2), 'ty': round(float(M[1, 2]), 2),
            'inliers': ninl, 'good': len(good), 'kp': len(d),
            'M': M.tolist(), 'bbox': [int(x0), int(y0), int(x1), int(y1)],
            'up': up}

out = {}
for f in sorted(glob.glob('work/cells/*.png')):
    nm = os.path.basename(f)[:-4]
    out[nm] = reg(f)
    r = {k: v for k, v in out[nm].items() if k not in ('M',)}
    print(nm, r)
json.dump(out, open('work/cells_reg.json', 'w'), indent=1)
