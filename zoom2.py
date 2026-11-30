import cv2,numpy as np,sys
W,H=1536,2752
master=cv2.imread('work/master.jpg')
parts=['boots','skirt','back_hair','armL','armR','torso','face','side_hair','bangs']
canvas=np.zeros((H,W,3),np.float32); ca_=np.zeros((H,W),np.float32)
for nm in parts:
    im=cv2.imread('assets4/%s.png'%nm,-1)
    k=im[...,3:4].astype(np.float32)/255.
    canvas=im[...,:3].astype(np.float32)*k+canvas*(1-k)
    ca_=np.maximum(ca_,im[...,3].astype(np.float32))
prev=np.full((H,W,3),255,np.float32); k=ca_[...,None]/255.
prev=canvas*k+prev*(1-k); prev=prev.astype(np.uint8)
crops={'armL':(700,1050,1100,1450),'cuffR':(980,1320,760,1000),'face':(520,1100,0,520),'waist':(400,1150,800,1100)}
for nm,(x0,x1,y0,y1) in crops.items():
    a=master[y0:y1,x0:x1]; b=prev[y0:y1,x0:x1]
    out=np.hstack([a,cv2.copyMakeBorder(np.full((y1-y0,6,3),0,np.uint8),0,0,0,0),b] if False else [a,np.full((y1-y0,6,3),255,np.uint8),b])
    out=np.hstack(out)
    cv2.imwrite('work/z_%s.png'%nm,cv2.resize(out,None,fx=1.6,fy=1.6,interpolation=cv2.INTER_NEAREST))
print('ok')
