import numpy as np, cv2
src = r"C:\Users\<user>\.qoder\tmp\C--Users-che-Documents-Qoder-2026-11-11-30f875da\images\30f875da-a15a-4d92-967b-8a67a232d94b\58d265bd-4575-4f08-9225-6702004f8acb.jpg"
bgr = cv2.imread(src)
b,g,r = [bgr[...,i].astype(np.float32) for i in range(3)]
m = np.minimum(r,b) - g
hard = ((m < 32) * 255).astype(np.uint8)
hard = cv2.erode(hard, np.ones((3,3),np.uint8), iterations=1)
alpha = cv2.GaussianBlur(hard, (5,5), 1.0)
out = np.dstack([bgr, alpha]).astype(np.uint8)
cv2.imwrite('work/char_full.png', out)
print('opaque %.3f'%((alpha>250).mean()))
