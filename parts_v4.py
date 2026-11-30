import cv2, numpy as np, json, os

W, H = 1536, 2752
os.makedirs('assets4', exist_ok=True)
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
    if min(int(c.min()) for c in corners) > 225:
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

def polymask(p):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [p], 255)
    return m

ELBOW = 935
armL_poly = np.array([(610, 400), (700, 430), (690, 560), (620, 760), (520, 930),
                      (470, 1080), (500, 1200), (455, 1330), (330, 1350), (268, 1180),
                      (300, 1000), (400, 860), (490, 660)], np.int32)
armR_poly = np.array([(940, 470), (1030, 480), (1120, 560), (1145, 760), (1200, 960),
                      (1258, 1150), (1300, 1275), (1245, 1345), (1150, 1330), (1075, 1250),
                      (1025, 1100), (1000, 900), (975, 700)], np.int32)
armL_roi = polymask(armL_poly); armL_roi[:ELBOW] = 0
armR_roi = polymask(armR_poly); armR_roi[:ELBOW] = 0
# torso: pack alpha (clean shape) + master colour where the master is unobstructed
hair_cover = cv2.dilate(np.maximum.reduce([back_a, side_a, bangs_a]), np.ones((3, 3), np.uint8))
torso_color = np.where(((master_a > 128) & (hair_cover == 0))[..., None], master, P['torso'][0])
torso_final = torso_a
small = np.zeros((H, W), np.uint8)
save('torso', torso_color, torso_final)

# recompose
parts = ['boots', 'skirt', 'back_hair', 'armL', 'armR', 'torso', 'face', 'side_hair', 'bangs']
canvas = np.zeros((H, W, 3), np.float32)
ca_ = np.zeros((H, W), np.float32)
for nm in parts:
    im = cv2.imread('assets4/%s.png' % nm, -1)
    k = im[..., 3:4].astype(np.float32) / 255.
    canvas = im[..., :3].astype(np.float32) * k + canvas * (1 - k)
    ca_ = np.maximum(ca_, im[..., 3].astype(np.float32))
prev = np.full((H, W, 3), 255, np.float32)
k = ca_[..., None] / 255.
prev = canvas * k + prev * (1 - k)
cv2.imwrite('work/recompose4.jpg', cv2.resize(prev.astype(np.uint8), (768, 1376)))
d = np.abs(prev - master.astype(np.float32)).mean(2)
cov = ca_ > 128
print('recompose: coverage %.1f%%, mean diff %.2f, >30: %.1f%%' % (
    100 * (cov & ma).sum() / ma.sum(), d[ma].mean(), 100 * ((d > 30) & ma).sum() / ma.sum()))
