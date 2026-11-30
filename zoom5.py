import cv2,numpy as np
prev=np.load('work/prev5.npy').astype(np.uint8)
master=cv2.imread('work/master.jpg')
crops={'shoulderL':(430,760,700,1050),'elbowR':(950,1330,760,1080),'waist':(420,1120,950,1350),'faceL':(520,860,20,420),'boots':(480,1120,2280,2720),'hip':(200,700,1200,1600)}
for nm,(x0,x1,y0,y1) in crops.items():
    a=master[y0:y1,x0:x1]; b=prev[y0:y1,x0:x1]
    out=np.hstack([a,np.full((a.shape[0],8,3),0,np.uint8),b])
    cv2.imwrite('work/j_%s.png'%nm,cv2.resize(out,None,fx=1.3,fy=1.3,interpolation=cv2.INTER_LANCZOS4))
print('ok')
