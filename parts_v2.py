import cv2, numpy as np, json, os

W, H = 1536, 2752
os.makedirs('assets2', exist_ok=True)
master = cv2.imread('work/master.jpg')
gp = master.astype(np.float32)
master_a = (((np.minimum(gp[..., 2], gp[..., 0]) - gp[..., 1]) < 32) * 255).astype(np.uint8)

def key_pack(name):
    im = cv2.imread('layers/' + name)
    b, g, r = [im[..., i].astype(np.float32) for i in range(3)]
    a = (((np.minimum(r, b) - g) < 32) * 255).astype(np.uint8)
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (5, 5), 1.0)
    up = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    au = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
    return up, au

P = {}
for key_name, fn in {
    'back_hair': 'Extracting_back_hair_layer_e93d83f0.jpg',
    'bangs': 'Extracting_hair_layer_from_image_739c57a3.jpg',
    'side_hair': 'Extract_side_hair_layer_64d86af6.jpg',
    'torso': 'Extracting_torso_layer_from_image_953505ca.jpg',
}.items():
    P[key_name] = key_pack(fn)

hair = np.maximum.reduce([P['back_hair'][1], P['bangs'][1], P['side_hair'][1]])
torso_a = P['torso'][1]
hair_d = cv2.dilate(hair, np.ones((5, 5), np.uint8))

def save(name, bgr, alpha):
    a = np.clip(alpha, 0, 255).astype(np.uint8)
    out = np.dstack([bgr.astype(np.uint8), a])
    cv2.imwrite('assets2/%s.png' % name, out)
    ys, xs = np.where(a > 40)
    print('%-10s px %7d bbox %s' % (name, (a > 40).sum(),
          (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None))
    return out

# --- hair parts (pack, aligned) ---
save('back_hair', P['back_hair'][0], P['back_hair'][1])
save('bangs', P['bangs'][0], P['bangs'][1])

# split side hair into two connected pieces at x=768
sh_c, sh_a = P['side_hair']
sh_bin = (sh_a > 60).astype(np.uint8)
n, lab = cv2.connectedComponents(sh_bin)
print('side_hair components', n - 1)
keep = [(lab == i) for i in range(1, n) if (lab == i).sum() > 500]
if len(keep) >= 2:
    keep = sorted(keep, key=lambda m: np.where(m)[1].mean())
    save('side_hair_L', sh_c, sh_a * keep[0])
    save('side_hair_R', sh_c, sh_a * keep[1])
    sideL, sideR = keep[0], keep[1]
else:
    save('side_hair_L', sh_c, sh_a)
    sideL = sideR = np.ones((H, W), bool)

# --- face: master skin + eyes, minus pack hair ---
face_box = np.zeros((H, W), np.uint8)
face_box[40:470, 560:1060] = 255
face_a = cv2.bitwise_and(master_a, cv2.bitwise_not(hair_d))
face_a = cv2.bitwise_and(face_a, face_box)
face_a = cv2.morphologyEx(face_a, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
save('face', master, face_a)

# --- torso (pack) ---
save('torso', P['torso'][0], torso_a)

# --- arms: master forearms + gloves, outside torso & hair ---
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
# keep only the part below the elbow cuff: pack torso already owns the upper sleeve
arm_base = cv2.bitwise_and(master_a, cv2.bitwise_not(cv2.dilate(torso_a, np.ones((3, 3), np.uint8))))
armL_a = cv2.bitwise_and(arm_base, armL_roi)
armR_a = cv2.bitwise_and(arm_base, armR_roi)
armL_a = cv2.morphologyEx(armL_a, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
armR_a = cv2.morphologyEx(armR_a, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
save('armL', master, armL_a)
save('armR', master, armR_a)

# --- boots: master, below the hem ---
boot_roi = np.zeros((H, W), np.uint8)
boot_roi[2280:2752, :] = 255
boot_a = cv2.bitwise_and(master_a, boot_roi)
boot_a = cv2.bitwise_and(boot_a, cv2.bitwise_not(hair))
boot_a = cv2.morphologyEx(boot_a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
save('boots', master, boot_a)

# --- skirt: complete alpha from aligned 12_bottoms thumb, color = master where visible else thumb ---
reg = json.load(open('work/cells_reg.json'))['12_bottoms']
cell = cv2.imread('work/cells/12_bottoms.png')
b, g, r = [cell[..., i].astype(np.float32) for i in range(3)]
ca = (((np.minimum(r, b) - g) < 40) * 255).astype(np.uint8)
ca = cv2.morphologyEx(ca, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
x0, y0, x1, y1 = reg['bbox']
cu = cv2.resize(cell[y0:y1, x0:x1], None, fx=3, fy=3, interpolation=cv2.INTER_LANCZOS4)
au = cv2.resize(ca[y0:y1, x0:x1], None, fx=3, fy=3, interpolation=cv2.INTER_LANCZOS4)
s = reg['scale']
M = np.array([[s, 0, reg['tx']], [0, s, reg['ty']]], np.float64)
sk_c = cv2.warpAffine(cu, M, (W, H), flags=cv2.INTER_LANCZOS4)
sk_a = cv2.warpAffine(au, M, (W, H), flags=cv2.INTER_LANCZOS4)
sk_a = cv2.GaussianBlur(sk_a, (3, 3), 0)
# do not let the skirt own the boots area
sk_a[2380:] = 0
occ = cv2.dilate(np.maximum.reduce([hair, torso_a, armL_a, armR_a, boot_a]), np.ones((7, 7), np.uint8))
vis = (master_a > 128) & (occ <= 0)
ka = (sk_a.astype(np.float32) / 255.)[..., None]
color = np.where(vis[..., None], master.astype(np.float32), sk_c.astype(np.float32))
skirt = (color * ka + master.astype(np.float32) * (1 - ka)).astype(np.float32)
# feather the boundary between master pixels and thumb fill to hide the seam
blur = cv2.GaussianBlur(skirt, (0, 0), 2.0)
mix = cv2.GaussianBlur(vis.astype(np.float32), (0, 0), 3.0)[..., None]
skirt = np.where(mix > 0.5, skirt, blur)
save('skirt', np.clip(skirt, 0, 255), sk_a)

# --- recompose check ---
parts = [('back_hair',), ('skirt',), ('torso',), ('armL',), ('armR',),
         ('boots',), ('face',), ('side_hair_L',), ('side_hair_R',), ('bangs',)]
canvas = np.zeros((H, W, 3), np.float32)
ca_ = np.zeros((H, W), np.float32)
for (nm,) in parts:
    im = cv2.imread('assets2/%s.png' % nm, -1)
    k = im[..., 3:4].astype(np.float32) / 255.
    canvas = im[..., :3].astype(np.float32) * k + canvas * (1 - k)
    ca_ = np.maximum(ca_, im[..., 3].astype(np.float32))
prev = np.full((H, W, 3), 255, np.float32)
k = ca_[..., None] / 255.
prev = canvas * k + prev * (1 - k)
cv2.imwrite('work/recompose.jpg', cv2.resize(prev.astype(np.uint8), (768, 1376)))
d = np.abs(prev - master.astype(np.float32)).mean(2)
cov = ca_ > 128
mo = master_a > 128
print('recompose: covered %.1f%% of master, mean diff %.2f, px>30: %.1f%%' % (
    100 * (cov & mo).sum() / mo.sum(), d[mo].mean(),
    100 * ((d > 30) & mo).sum() / mo.sum()))
