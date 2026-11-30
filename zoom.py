import numpy as np, cv2
src = r"C:\Users\<user>\.qoder\tmp\C--Users-che-Documents-Qoder-2026-11-11-30f875da\images\30f875da-a15a-4d92-967b-8a67a232d94b\58d265bd-4575-4f08-9225-6702004f8acb.jpg"
orig = cv2.imread(src)
comp = np.full_like(orig, 255)
for p in ['body','head','armL','armR']:
    im = cv2.imread(f'work/{p}.png', cv2.IMREAD_UNCHANGED).astype(np.float32)
    a = im[...,3:4]/255.
    comp = (im[...,:3]*a + comp*(1-a)).astype(np.uint8)
box = (200,340,700,880)
o = orig[box[1]:box[3], box[0]:box[2]]; c = comp[box[1]:box[3], box[0]:box[2]]
sep = np.full((o.shape[0],8,3),0,np.uint8)
side = np.hstack([o,sep,c])
side = cv2.resize(side, None, fx=1.6, fy=1.6, interpolation=cv2.INTER_NEAREST)
cv2.imwrite('work/zoom_cmp.png', side)
print(side.shape)
