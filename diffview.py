import cv2, numpy as np
W,H=1536,2752
master=cv2.imread('work/master.jpg')
gp=master.astype(np.float32)
ma=(((np.minimum(gp[...,2],gp[...,0])-gp[...,1])<32)*255).astype(np.uint8)>128
parts=['boots','skirt','back_hair','armL','armR','torso','face','side_hair','bangs']
canvas=np.zeros((H,W,3),np.float32); ca_=np.zeros((H,W),np.float32)
for nm in parts:
    im=cv2.imread('assets4/%s.png'%nm,-1)
    k=im[...,3:4].astype(np.float32)/255.
    canvas=im[...,:3].astype(np.float32)*k+canvas*(1-k)
    ca_=np.maximum(ca_,im[...,3].astype(np.float32))
prev=np.full((H,W,3),255,np.float32)
k=ca_[...,None]/255.
prev=canvas*k+prev*(1-k)
d=np.abs(prev-master.astype(np.float32)).mean(2)
heat=np.clip(d*2.2,0,255).astype(np.uint8)
heat=cv2.applyColorMap(heat,cv2.COLORMAP_JET)
cv2.imwrite('work/diff4.jpg',cv2.resize(heat,(768,1376)))
# row/col profile of error inside character
ys=np.where(ma.any(1))[0]
print('bad rows (top 12 by count):')
cnt=((d>30)&ma).sum(1)
for y in np.argsort(cnt)[::-1][:12]: print(' y=%4d n=%5d'%(y,cnt[y]))
print('bad cols top 12:')
cnt2=((d>30)&ma).sum(0)
for x in np.argsort(cnt2)[::-1][:12]: print(' x=%4d n=%5d'%(x,cnt2[x]))
