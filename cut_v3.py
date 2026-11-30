import numpy as np, cv2
char = cv2.imread('work/char_full.png', cv2.IMREAD_UNCHANGED)  # BGRA hard-keyed
H,W = char.shape[:2]
rgb = char[...,:3]; a0 = char[...,3].astype(np.float32)
b,g,r = rgb[...,0].astype(np.int16), rgb[...,1].astype(np.int16), rgb[...,2].astype(np.int16)
hair = ((r>110)&((r-b)>45)&((r-g)>18)&(g<190)&(b<150)).astype(np.uint8)*255
hair = cv2.dilate(cv2.morphologyEx(hair, cv2.MORPH_CLOSE, np.ones((5,5),np.uint8)), np.ones((3,3),np.uint8))

def poly(pts):
    m = np.zeros((H,W), np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],255); return m
head = poly([(600,352),(596,300),(628,190),(700,105),(790,66),(880,60),(960,88),(1010,160),(1030,240),(1000,310),(978,352)])
armR = poly([(940,470),(1030,480),(1120,560),(1145,760),(1200,960),(1258,1150),(1300,1275),(1245,1345),(1150,1330),(1075,1250),(1025,1100),(1000,900),(975,700)])
armL = poly([(575,520),(640,600),(600,780),(520,930),(470,1080),(500,1200),(455,1330),(330,1350),(268,1180),(300,1000),(400,860),(480,680)])
armR = cv2.bitwise_and(armR, cv2.bitwise_not(hair)); armL = cv2.bitwise_and(armL, cv2.bitwise_not(hair))
armR = cv2.morphologyEx(armR, cv2.MORPH_OPEN, np.ones((7,7),np.uint8))
armL = cv2.morphologyEx(armL, cv2.MORPH_OPEN, np.ones((7,7),np.uint8))
fg = (a0>40).astype(np.uint8)*255
cnts,_ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
solid = np.zeros_like(fg); cv2.drawContours(solid,[max(cnts,key=cv2.contourArea)],-1,255,-1)
head = cv2.bitwise_and(head, solid); armR = cv2.bitwise_and(armR, solid); armL = cv2.bitwise_and(armL, solid)

def part(mask, grow, name):
    m = cv2.dilate(mask, np.ones((3,3),np.uint8), iterations=grow)
    out = char.copy(); out[...,3] = (a0*(m>0)).astype(np.uint8); out[m==0]=0
    cv2.imwrite(f'work/{name}.png', out)
part(head, 6, 'head'); part(armR, 8, 'armR'); part(armL, 8, 'armL')

holes = cv2.dilate(cv2.bitwise_or(cv2.bitwise_or(head,armR),armL), np.ones((3,3),np.uint8), iterations=5)
holes = cv2.bitwise_and(holes, solid)
# 最近不透明像素填充 -> 无洋红来源
opaque = (a0>=250).astype(np.uint8)
dist, labels = cv2.distanceTransformWithLabels(1-opaque, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
ys,xs = np.where(opaque>0)
lab_of = labels[ys,xs]
lut = np.zeros(labels.max()+1, np.int32); lut[lab_of] = np.arange(len(ys))
idx = lut[labels]
filled = rgb[ys[idx], xs[idx]]
bgr = np.where((holes>0)[...,None], filled, rgb)
bgr = cv2.GaussianBlur(bgr, (0,0), 7)
body = char.copy(); body[...,:3] = np.where((holes>0)[...,None], bgr, rgb); body[...,3] = a0.astype(np.uint8)
cv2.imwrite('work/body.png', body)

comp = np.full((H,W,3),255,np.uint8)
for p in ['body','head','armL','armR']:
    im = cv2.imread(f'work/{p}.png',cv2.IMREAD_UNCHANGED).astype(np.float32); a=im[...,3:4]/255.
    comp=(im[...,:3]*a+comp*(1-a)).astype(np.uint8)
cv2.imwrite('work/parts_preview.jpg', cv2.resize(comp,(768,1376)))
cv2.imwrite('work/holes_zoomed.png', cv2.resize(body[700:1250,850:1350],None,fx=1.2,fy=1.2))
b2,g2,r2 = comp[...,0].astype(int),comp[...,1].astype(int),comp[...,2].astype(int)
sc = np.minimum(r2,b2)-g2
print('max magenta score in composite:', sc.max())
