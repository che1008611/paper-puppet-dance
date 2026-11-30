import numpy as np, cv2, os
W,H=1080,1920
y = np.linspace(0,1,H)[:,None]
top = np.array([242,249,255],np.float32); bot = np.array([214,231,246],np.float32)  # BGR
img = (top*(1-y)[...,None] + bot*y[...,None])
xx,yy = np.meshgrid(np.arange(W),np.arange(H))
# warm radial glow behind character
d = np.sqrt(((xx-540)/620.)**2 + ((yy-760)/820.)**2)
glow = np.clip(1-d,0,1)**2
img = img + glow[...,None]*np.array([28,18,8],np.float32)
# floor shadow
sh = np.zeros((H,W),np.float32)
cv2.ellipse(sh,(540,1852),(210,26),0,0,360,1.0,-1)
sh = cv2.GaussianBlur(sh,(0,0),22)
img = img*(1-sh[...,None]*0.30) + sh[...,None]*np.array([120,96,78],np.float32)*0.30
# vignette
r = np.sqrt(((xx-540)/760.)**2+((yy-960)/1150.)**2)
v = np.clip((r-0.55)/0.75,0,1)
img = img*(1-v[...,None]*0.13)
img = np.clip(img,0,255).astype(np.uint8)
os.makedirs('assets',exist_ok=True)
cv2.imwrite('assets/bg.png', img)
print('bg ok', img.shape)
