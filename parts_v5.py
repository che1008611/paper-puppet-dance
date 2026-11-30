import cv2, numpy as np, os
W, H = 1536, 2752
os.makedirs('assets5', exist_ok=True)
master = cv2.imread('work/master.jpg').astype(np.float32)

def unmix(c):
    """c: float BGR image on magenta. returns (decontaminated colour, soft alpha)"""
    m = np.minimum(c[..., 2], c[..., 0]) - c[..., 1]
    a = np.clip(1.0 - m / 90.0, 0, 1)
    out = np.where(a[..., None] > 0.35, (c - (1 - a[..., None]) * 255.0) / np.maximum(a[..., None], 1e-3), c)
    return np.clip(out, 0, 255), a

mcol, msoft = unmix(master)
master_a = (msoft > 0.5)

def key_pack(name):
    im = cv2.imread('layers/' + name).astype(np.float32)
    c, a = unmix(im)
    h, w = im.shape[:2]
    corners = [im[2, 2], im[2, w - 3], im[h - 3, 2], im[h - 3, w - 3]]
    if max(int(x.min()) for x in corners) > 225:
        # white-background sheet: the body silhouette is magenta, the real background is white
        a = a * (im.min(2) < 240).astype(np.float32)
    a = cv2.erode((a * 255).astype(np.uint8), np.ones((3, 3), np.uint8))
    a = cv2.GaussianBlur(a, (5, 5), 1.0)
    au = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.resize(c, (W, H), interpolation=cv2.INTER_LANCZOS4), np.clip(au, 0, 255).astype(np.uint8)

PK = {}
for k, fn in {
    'back_hair': 'Extracting_back_hair_layer_e93d83f0.jpg',
    'bangs': 'Extracting_hair_layer_from_image_739c57a3.jpg',
    'side_hair': 'Extract_side_hair_layer_64d86af6.jpg',
    'torso': 'Extracting_torso_layer_from_image_953505ca.jpg',
}.items():
    PK[k] = key_pack(fn)

def save(name, alpha, colour=None):
    a = (np.clip(alpha, 0, 255) * (msoft > 0.3)).astype(np.uint8)
    c = mcol if colour is None else colour
    cv2.imwrite('assets5/%s.png' % name, np.dstack([np.clip(c, 0, 255).astype(np.uint8), a]))
    ys, xs = np.where(a > 40)
    print('%-10s px %7d bbox %s' % (name, int((a > 40).sum()),
          (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None))
    return a

back_a, bangs_a, side_a, torso_a = PK['back_hair'][1], PK['bangs'][1], PK['side_hair'][1], PK['torso'][1]

# ---- hair: pack silhouette, master colour (aligned art) ----
save('back_hair', back_a)
save('bangs', bangs_a)
save('side_hair', side_a)
save('torso', torso_a)

# ---- arms: master pixels below the elbow, hair strands excluded ----
b_, g_, r_ = master[..., 0], master[..., 1], master[..., 2]
orange = ((r_ > 140) & (g_ < 185) & ((r_ - g_) > 42) & (b_ < 150)).astype(np.uint8) * 255
not_hair = cv2.bitwise_not(cv2.dilate(orange, np.ones((5, 5), np.uint8)))
mas = (master_a * 255).astype(np.uint8)

def polymask(p):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [p], 255); return m

ELBOW = 935
armL_poly = np.array([(610,400),(700,430),(690,560),(620,760),(520,930),(470,1080),
                      (500,1200),(455,1330),(330,1350),(268,1180),(300,1000),(400,860),(490,660)], np.int32)
armR_poly = np.array([(940,470),(1030,480),(1120,560),(1145,760),(1200,960),(1258,1150),
                      (1300,1275),(1245,1345),(1150,1330),(1075,1250),(1025,1100),(1000,900),(975,700)], np.int32)
armL_roi = polymask(armL_poly); armL_roi[:ELBOW] = 0
armR_roi = polymask(armR_poly); armR_roi[:ELBOW] = 0
armL_a = cv2.bitwise_and(mas, cv2.bitwise_and(armL_roi, not_hair))
armR_a = cv2.bitwise_and(mas, cv2.bitwise_and(armR_roi, not_hair))
armL_a = cv2.morphologyEx(armL_a, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
armR_a = cv2.morphologyEx(armR_a, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
save('armL', armL_a); save('armR', armR_a)

# ---- face ----
face_box = np.zeros((H, W), np.uint8); face_box[20:470, 540:1080] = 255
fh = cv2.dilate(np.maximum(bangs_a, side_a), np.ones((3, 3), np.uint8))
face_a = cv2.bitwise_and(mas, face_box)
face_a = cv2.bitwise_and(face_a, cv2.bitwise_not(fh))
face_a = cv2.bitwise_and(face_a, cv2.bitwise_not(cv2.dilate((torso_a > 128).astype(np.uint8) * 255, np.ones((3, 3), np.uint8))))
face_a = cv2.morphologyEx(face_a, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
save('face', face_a)

# ---- skirt: silhouette of the dress; front hair strands left to side_hair ----
sk_zone = np.zeros((H, W), np.uint8); sk_zone[840:2380, :] = 255
sk_a = cv2.bitwise_and(mas, sk_zone)
sk_a = cv2.bitwise_and(sk_a, cv2.bitwise_not((torso_a > 128).astype(np.uint8) * 255))
sk_a = cv2.bitwise_and(sk_a, cv2.bitwise_not(cv2.dilate((side_a > 128).astype(np.uint8) * 255, np.ones((3, 3), np.uint8))))
sk_a = cv2.morphologyEx(sk_a, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
save('skirt', sk_a)

# ---- boots ----
boot_zone = np.zeros((H, W), np.uint8); boot_zone[2300:2752, :] = 255
boot_a = cv2.bitwise_and(mas, boot_zone)
boot_a = cv2.bitwise_and(boot_a, cv2.bitwise_not(cv2.dilate((sk_a > 128).astype(np.uint8) * 255, np.ones((3, 3), np.uint8))))
boot_a = cv2.morphologyEx(boot_a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
save('boots', boot_a)
bootL = boot_a.copy(); bootL[:, 784:] = 0
bootR = boot_a.copy(); bootR[:, :784] = 0
save('bootL', bootL); save('bootR', bootR)

# ---- back hair, final pass: master colour where visible, pack hair where occluded ----
covered = np.zeros((H, W), np.uint8)
for x in (boot_a, sk_a, armL_a, armR_a, torso_a, face_a, side_a, bangs_a):
    covered = cv2.bitwise_or(covered, (x > 128).astype(np.uint8) * 255)
pack_col = PK['back_hair'][0]
back_col = np.where((covered == 0)[..., None], mcol, pack_col)
save('back_hair', back_a, back_col)
