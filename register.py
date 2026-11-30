import numpy as np, cv2, glob, os, json
src = r"C:\Users\<user>\.qoder\tmp\C--Users-che-Documents-Qoder-2026-11-11-30f875da\images\30f875da-a15a-4d92-967b-8a67a232d94b\58d265bd-4575-4f08-9225-6702004f8acb.jpg"
master = cv2.imread(src)
H, W = master.shape[:2]

def key(path):
    im = cv2.imread(path)
    b,g,r = [im[...,i].astype(np.float32) for i in range(3)]
    m = np.minimum(r,b) - g
    a = ((m < 32)*255).astype(np.uint8)
    a = cv2.erode(a, np.ones((3,3),np.uint8))
    a = cv2.GaussianBlur(a, (5,5), 1.0)
    return im, a

sift = cv2.SIFT_create(nfeatures=6000)
gk, dk = sift.detectAndCompute(cv2.cvtColor(master, cv2.COLOR_BGR2GRAY), None)
flann = cv2.FlannBasedMatcher(dict(algorithm=1, trees=5), dict(checks=80))
bf = cv2.BFMatcher()

res = {}
for f in sorted(glob.glob('layers/*.jpg')):
    name = os.path.basename(f)
    if name.startswith('a7e3'): continue
    im, a = key(f)
    x,y,w,h = cv2.boundingRect((a>60).astype(np.uint8))
    part = im[y:y+h, x:x+w]; pm = (a[y:y+h, x:x+w]>60).astype(np.uint8)*255
    g1 = cv2.cvtColor(part, cv2.COLOR_BGR2GRAY)
    k1, d1 = sift.detectAndCompute(g1, pm)
    if d1 is None or len(k1) < 8:
        res[name] = dict(error='few features', n=0 if d1 is None else len(k1)); print(name,'few features'); continue
    matches = bf.knnMatch(d1, dk, k=2)
    good = [m for m,n in matches if m.distance < 0.72*n.distance]
    if len(good) < 8:
        res[name] = dict(error='few matches', good=len(good)); print(name,'few matches',len(good)); continue
    q = np.float32([k1[m.queryIdx].pt for m in good]).reshape(-1,1,2)
    t = np.float32([gk[m.trainIdx].pt for m in good]).reshape(-1,1,2)
    M, inl = cv2.estimateAffinePartial2D(q, t, method=cv2.RANSAC, ransacReprojThreshold=4.0, maxIters=5000, confidence=0.999)
    if M is None:
        res[name] = dict(error='no homography'); print(name,'no M'); continue
    sc = float(np.sqrt(M[0,0]**2 + M[1,0]**2)); rot = float(np.degrees(np.arctan2(M[1,0], M[0,0])))
    tx, ty = float(M[0,2] - x*sc), float(M[1,2] - y*sc)   # offset of the part's own bbox origin
    n_in = int(inl.sum()) if inl is not None else 0
    res[name] = dict(scale=round(sc,4), rot=round(rot,3), tx=round(tx,2), ty=round(ty,2), inliers=n_in, good=len(good))
    print('%-58s scale=%.3f rot=%+.2f tx=%.1f ty=%.1f inliers=%d/%d' % (name, sc, rot, tx, ty, n_in, len(good)))

json.dump(res, open('work/register.json','w'), indent=2, ensure_ascii=False)
