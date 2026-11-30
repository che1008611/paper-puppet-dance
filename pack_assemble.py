import cv2, numpy as np

master = cv2.imread('work/master.jpg')
H, W = master.shape[:2]
gp = master.astype(np.float32)
ma = (((np.minimum(gp[..., 2], gp[..., 0]) - gp[..., 1]) < 32) * 255).astype(np.uint8)

order = ['Extracting_back_hair_layer_e93d83f0.jpg',
         'Extracting_torso_layer_from_image_953505ca.jpg',
         'Extract_hands_and_feet_layer_1a5a7a65.jpg',
         'Extracting_upper_limbs_layer_104b4d02.jpg',
         'Extract_side_hair_layer_64d86af6.jpg',
         'Extracting_hair_layer_from_image_739c57a3.jpg',
         'Extract_anime_facial_features_layer_b8e61872.jpg']

def key(path):
    im = cv2.imread('layers/' + path)
    b, g, r = [im[..., i].astype(np.float32) for i in range(3)]
    a = (((np.minimum(r, b) - g) < 32) * 255).astype(np.uint8)
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (5, 5), 1.0)
    return im, a

canvas = np.zeros((H, W, 3), np.float32)
ca = np.zeros((H, W), np.float32)
for f in order:
    im, a = key(f)
    up = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    au = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255.
    k = au[..., None]
    canvas = up * k + canvas * (1 - k)
    ca = np.maximum(ca, au)

prev = np.full((H, W, 3), 255, np.float32)
k = ca[..., None]
prev = canvas * k + prev * (1 - k)
cv2.imwrite('work/pack_only.jpg', cv2.resize(prev.astype(np.uint8), (768, 1376)))

# color difference where pack claims coverage
d = np.abs(prev - master.astype(np.float32)).mean(2)
bad = (d > 40) & (ca > 0.5)
print('pack coverage %.1f%%' % (100 * ((ca > 0.5) & (ma > 128)).sum() / (ma > 128).sum()))
print('of covered px, %.1f%% differ >40' % (100 * bad.sum() / max(1, ((ca > 0.5) & (ma > 128)).sum())))

vis = prev.copy()
vis[(ma > 128) & (ca <= 0.5)] = (0, 0, 255)      # missing = red
vis[bad] = (0, 255, 255)                          # wrong color = yellow
cv2.imwrite('work/pack_diff.jpg', cv2.resize(vis.astype(np.uint8), (768, 1376)))
