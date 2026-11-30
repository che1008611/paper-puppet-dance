import numpy as np, cv2, glob, os, json
src = r"C:\Users\<user>\.qoder\tmp\C--Users-che-Documents-Qoder-2026-11-11-30f875da\images\30f875da-a15a-4d92-967b-8a67a232d94b\58d265bd-4575-4f08-9225-6702004f8acb.jpg"
master = cv2.imread(src); H,W = master.shape[:2]
bm, gm, rm = [master[...,i].astype(np.float32) for i in range(3)]
master_a = (((np.minimum(rm,bm)-gm) < 32)*255).astype(np.uint8)

def key(path):
    im = cv2.imread(path)
    b,g,r = [im[...,i].astype(np.float32) for i in range(3)]
    a = (((np.minimum(r,b)-g) < 32)*255).astype(np.uint8)
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3,3),np.uint8)), (5,5), 1.0)
    return im, a

order = ['Extracting_back_hair_layer_e93d83f0.jpg','Extracting_torso_layer_from_image_953505ca.jpg',
         'Extract_hands_and_feet_layer_1a5a7a65.jpg','Extracting_upper_limbs_layer_104b4d02.jpg',
         'Extract_side_hair_layer_64d86af6.jpg','Extracting_hair_layer_from_image_739c57a3.jpg',
         'Extract_anime_facial_features_layer_b8e61872.jpg']
canvas = np.zeros((H,W,3), np.uint8); ca = np.zeros((H,W), np.float32)
for f in order:
    im,a = key('layers/'+f)
    up = cv2.resize(im, (W,H), interpolation=cv2.INTER_CUBIC)
    au = cv2.resize(a, (W,H), interpolation=cv2.INTER_LINEAR).astype(np.float32)/255.
    cv2.imwrite('work/reg_'+f.replace('.jpg','.png'), np.dstack([up, (au*255).astype(np.uint8)]))
    k = au[...,None]
    canvas = (up*k + canvas*(1-k)).astype(np.uint8); ca = np.maximum(ca, au)
prev = np.full((H,W,3), 255, np.uint8)
k = ca[...,None]
prev = (canvas*k + prev*(1-k)).astype(np.uint8)
cv2.imwrite('work/assembled_preview.jpg', cv2.resize(prev,(768,1376)))
cov = ca > 0.5
mo = master_a > 128
print('master opaque px %d' % mo.sum())
print('covered by parts %d (%.1f%% of master)' % ((cov&mo).sum(), 100*(cov&mo).sum()/mo.sum()))
miss = mo & ~cov
print('missing px %d (%.1f%%)' % (miss.sum(), 100*miss.sum()/mo.sum()))
vis = prev.copy(); vis[miss] = (0,0,255)
cv2.imwrite('work/missing_map.jpg', cv2.resize(vis,(768,1376)))
