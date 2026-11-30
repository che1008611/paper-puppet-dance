import cv2, numpy as np, json, os

W, H = 1536, 2752
os.makedirs('assets3', exist_ok=True)
master = cv2.imread('work/master.jpg')
gp = master.astype(np.float32)
master_a = (((np.minimum(gp[..., 2], gp[..., 0]) - gp[..., 1]) < 32) * 255).astype(np.uint8)
ma = master_a > 128

def key_pack(name):
    im = cv2.imread('layers/' + name)
    b, g, r = [im[..., i].astype(np.float32) for i in range(3)]
    a = (((np.minimum(r, b) - g) < 32) * 255).astype(np.uint8)
    h, w = im.shape[:2]
    corners = [im[2, 2], im[2, w - 3], im[h - 3, 2], im[h - 3, w - 3]]
    if min(int(c.min()) for c in corners) > 225:  # white-background sheet
        a = np.full((h, w), 255, np.uint8)
        h, w = im.shape[:2]
        white = (im.min(2) > 235).astype(np.uint8)
        flood = white.copy()
        fm = np.zeros((h + 2, w + 2), np.uint8)
        seeds = [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)] + \
                [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]
        for x, y in seeds:
            if flood[y, x] == 1:
                cv2.floodFill(flood, fm, (x, y), 2)
        a = ((flood != 2) * 255).astype(np.uint8)
        a = cv2.bitwise_and(a, (((np.minimum(r, b) - g) < 32) * 255).astype(np.uint8))
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (5, 5), 1.0)
    up = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    au = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
    return up, au

P = {}
for k, fn in {
    'back_hair': 'Extracting_back_hair_layer_e93d83f0.jpg',
    'bangs': 'Extracting_hair_layer_from_image_739c57a3.jpg',
    'side_hair': 'Extract_side_hair_layer_64d86af6.jpg',
    'torso': 'Extracting_torso_layer_from_image_953505ca.jpg',
}.items():
    P[k] = key_pack(fn)

torso_a = P['torso'][1]
bangs_a = P['bangs'][1]
side_a = P['side_hair'][1]
back_a = P['back_hair'][1]

armL_poly = np.array([(610, 400), (700, 430), (690, 560), (620, 760), (520, 930),
                      (470, 1080), (500, 1200), (455, 1330), (330, 1350), (268, 1180),
                      (300, 1000), (400, 860), (490, 660)], np.int32)
armR_poly = np.array([(940, 470), (1030, 480), (1120, 560), (1145, 760), (1200, 960),
                      (1258, 1150), (1300, 1275), (1245, 1345), (1150, 1330), (1075, 1250),
                      (1025, 1100), (1000, 900), (975, 700)], np.int32)
def polymask(p):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [p], 255)
    return m
armL_roi, armR_roi = polymask(armL_poly), polymask(armR_poly)
arm_roi = cv2.bitwise_or(armL_roi, armR_roi)

def save(name, bgr, alpha):
    a = np.clip(alpha, 0, 255).astype(np.uint8)
    cv2.imwrite('assets3/%s.png' % name, np.dstack([bgr.astype(np.uint8), a]))
    ys, xs = np.where(a > 40)
    print('%-10s px %7d bbox %s' % (name, (a > 40).sum(),
          (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None))
    return a

# hair: pack (aligned, crisp)
save('back_hair', P['back_hair'][0], back_a)
save('side_hair', P['side_hair'][0], side_a)
save('bangs', P['bangs'][0], bangs_a)

# arms: master pixels inside polygons (cuff + forearm + glove), hair removed
fb, fg_, fr = [master[..., i].astype(np.float32) for i in range(3)]
orange = ((fr > 140) & (fg_ < 185) & ((fr - fg_) > 42) & (fb < 150)).astype(np.uint8) * 255
not_hair = cv2.bitwise_not(cv2.dilate(orange, np.ones((5, 5), np.uint8)))
armL_a = cv2.bitwise_and(master_a, cv2.bitwise_and(armL_roi, not_hair))
armR_a = cv2.bitwise_and(master_a, cv2.bitwise_and(armR_roi, not_hair))
armL_a = cv2.morphologyEx(armL_a, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
armR_a = cv2.morphologyEx(armR_a, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
save('armL', master, armL_a)
save('armR', master, armR_a)
arm_mask = cv2.dilate(cv2.bitwise_or(armL_a, armR_a), np.ones((5, 5), np.uint8))

# torso: pack, with arm sockets removed so the swinging arms own those pixels
torso_mask = cv2.bitwise_and(torso_a, cv2.bitwise_not(arm_mask))
save('torso', P['torso'][0], torso_mask)

# face: master skin+eyes above the collar, minus foreground hair and torso
face_box = np.zeros((H, W), np.uint8)
face_box[20:470, 540:1080] = 255
fg_hair = cv2.dilate(np.maximum(bangs_a, side_a), np.ones((3, 3), np.uint8))
face_a = cv2.bitwise_and(master_a, face_box)
face_a = cv2.bitwise_and(face_a, cv2.bitwise_not(fg_hair))
face_a = cv2.bitwise_and(face_a, cv2.bitwise_not(cv2.dilate(torso_a, np.ones((3, 3), np.uint8))))
face_a = cv2.morphologyEx(face_a, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
save('face', master, face_a)

# skirt: master silhouette in the dress zone, hair-covered areas inpainted
sk_zone = np.zeros((H, W), np.uint8)
sk_zone[840:2380, :] = 255
boot_zone = np.zeros((H, W), np.uint8)
boot_zone[2300:2752, :] = 255
sk_a = cv2.bitwise_and(master_a, sk_zone)
sk_a = cv2.bitwise_and(sk_a, cv2.bitwise_not(cv2.bitwise_or(arm_mask, torso_a)))
hair_cover = cv2.bitwise_and(back_a, sk_a)
hair_cover = cv2.dilate(hair_cover, np.ones((5, 5), np.uint8))
hair_cover = cv2.bitwise_and(hair_cover, sk_a)
sk_color = cv2.inpaint(master, hair_cover, 7, cv2.INPAINT_TELEA)
save('skirt', sk_color, sk_a)

# boots: master below the hem, outside the skirt alpha
boot_a = cv2.bitwise_and(master_a, boot_zone)
boot_a = cv2.bitwise_and(boot_a, cv2.bitwise_not(cv2.dilate(sk_a, np.ones((3, 3), np.uint8))))
boot_a = cv2.morphologyEx(boot_a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
save('boots', master, boot_a)

# recompose (z-order matches the reference)
parts = ['boots', 'skirt', 'back_hair', 'torso', 'armL', 'armR', 'face', 'side_hair', 'bangs']
canvas = np.zeros((H, W, 3), np.float32)
ca_ = np.zeros((H, W), np.float32)
for nm in parts:
    im = cv2.imread('assets3/%s.png' % nm, -1)
    k = im[..., 3:4].astype(np.float32) / 255.
    canvas = im[..., :3].astype(np.float32) * k + canvas * (1 - k)
    ca_ = np.maximum(ca_, im[..., 3].astype(np.float32))
prev = np.full((H, W, 3), 255, np.float32)
k = (ca_[..., None] / 255.)
prev = canvas * k + prev * (1 - k)
cv2.imwrite('work/recompose3.jpg', cv2.resize(prev.astype(np.uint8), (768, 1376)))
d = np.abs(prev - master.astype(np.float32)).mean(2)
cov = ca_ > 128
print('recompose: coverage %.1f%%, mean diff %.2f, >30: %.1f%%' % (
    100 * (cov & ma).sum() / ma.sum(), d[ma].mean(), 100 * ((d > 30) & ma).sum() / ma.sum()))
