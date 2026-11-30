import cv2,numpy as np,sys
W,H=1536,2752
D=sys.argv[1] if len(sys.argv)>1 else 'assets5'
order=sys.argv[2].split(',') if len(sys.argv)>2 else ['back_hair','boots','skirt','armL','armR','torso','face','side_hair','bangs']
master=cv2.imread('work/master.jpg').astype(np.float32)
gp=master; ma=(((np.minimum(gp[...,2],gp[...,0])-gp[...,1])<60)*255).astype(np.uint8)>128
canvas=np.zeros((H,W,3),np.float32); ca_=np.zeros((H,W),np.float32)
for nm in order:
    im=cv2.imread('%s/%s.png'%(D,nm),-1)
    k=im[...,3:4].astype(np.float32)/255.
    canvas=im[...,:3].astype(np.float32)*k+canvas*(1-k)
    ca_=np.maximum(ca_,im[...,3].astype(np.float32))
prev=np.full((H,W,3),255,np.float32); k=ca_[...,None]/255.
prev=canvas*k+prev*(1-k)
cv2.imwrite('work/recomp5.jpg',cv2.resize(prev.astype(np.uint8),(768,1376)))
d=np.abs(prev-master).mean(2); cov=ca_>128
print('coverage %.1f%% mean %.2f >30 %.1f%%'%(100*(cov&ma).sum()/ma.sum(),d[ma].mean(),100*((d>30)&ma).sum()/ma.sum()))
np.save('work/prev5.npy',prev)
