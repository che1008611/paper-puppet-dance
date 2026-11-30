import numpy as np, cv2, os
char = cv2.imread('work/char_full.png', cv2.IMREAD_UNCHANGED)  # BGRA
H,W = char.shape[:2]
rgb = char[...,:3].astype(np.int16); a0 = char[...,3]
b,g,r = rgb[...,0],rgb[...,1],rgb[...,2]
hair = (r>110)&((r-b)>45)&((r-g)>18)&(g<190)&(b<150)
hair = hair.astype(np.uint8)*255
hair = cv2.morphologyEx(hair, cv2.MORPH_CLOSE, np.ones((5,5),np.uint8))
hair = cv2.dilate(hair, np.ones((3,3),np.uint8), iterations=1)

def poly(pts):
    m = np.zeros((H,W), np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
    return m

head = poly([(600,352),(596,300),(628,190),(700,105),(790,66),(880,60),(960,88),(1010,160),(1030,240),(1000,310),(978,352)])
armR = poly([(940,470),(1030,480),(1120,560),(1145,760),(1200,960),(1258,1150),(1300,1275),(1245,1345),(1150,1330),(1075,1250),(1025,1100),(1000,900),(975,700)])
armL = poly([(575,520),(640,600),(600,780),(520,930),(470,1080),(500,1200),(455,1330),(330,1350),(268,1180),(300,1000),(400,860),(480,680)])
armR = cv2.bitwise_and(armR, cv2.bitwise_not(hair)); armL = cv2.bitwise_and(armL, cv2.bitwise_not(hair))
k = np.ones((3,3),np.uint8)
armR = cv2.morphologyEx(armR, cv2.MORPH_OPEN, np.ones((7,7),np.uint8))
armL = cv2.morphologyEx(armL, cv2.MORPH_OPEN, np.ones((7,7),np.uint8))
head = cv2.morphologyEx(head, cv2.MORPH_CLOSE, np.ones((5,5),np.uint8))

fg = (a0>40).astype(np.uint8)*255
# 保留最大连通域再填充，减少碎点
cnts,_ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
big = max(cnts, key=cv2.contourArea); solid = np.zeros_like(fg); cv2.drawContours(solid,[big],-1,255,-1)
head = cv2.bitwise_and(head, solid); armR = cv2.bitwise_and(armR, solid); armL = cv2.bitwise_and(armL, solid)

def part(mask, grow, name):
    m = cv2.dilate(mask, np.ones((3,3),np.uint8), iterations=grow)
    out = char.copy(); out[...,3] = (char[...,3].astype(np.float32) * (m>0)).astype(np.uint8)
    out[m==0] = 0
    cv2.imwrite(f'work/{name}.png', out); return out

head_p = part(head, 6, 'head')
armR_p = part(armR, 8, 'armR')
armL_p = part(armL, 8, 'armL')
holes = cv2.dilate(cv2.bitwise_or(cv2.bitwise_or(head,armR),armL), np.ones((3,3),np.uint8), iterations=24)
body = char.copy()
mask = (holes>0)&(char[...,3]>0)
bgr = char[...,:3].copy()
bgr = cv2.inpaint(bgr, mask.astype(np.uint8)*255, 9, cv2.INPAINT_TELEA)
bgr[char[...,3]==0] = 0
body[...,:3] = bgr; body[...,3] = char[...,3]
cv2.imwrite('work/body.png', body)

# preview on checkerboard
def checker(w,h):
    c = np.indices((h,w)).sum(0)//24%2
    return (np.dstack([c,c,c])*70+60).astype(np.uint8)
prev = checker(W,H)
for p in ['body','head','armL','armR']:
    im = cv2.imread(f'work/{p}.png', cv2.IMREAD_UNCHANGED).astype(np.float32)
    al = im[...,3:4]/255.0
    prev = (im[...,:3]*al + prev*(1-al)).astype(np.uint8)
cv2.imwrite('work/parts_preview.jpg', cv2.resize(prev,(768,1376)))
print('ok')
