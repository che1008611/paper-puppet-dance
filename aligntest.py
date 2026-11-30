import cv2,numpy as np
W,H=1536,2752
master=cv2.imread('work/master.jpg').astype(np.float32)
im=cv2.imread('layers/Extracting_back_hair_layer_e93d83f0.jpg')
print('pack raw size',im.shape)
up=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
g1=cv2.cvtColor(master.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
g2=cv2.cvtColor(up.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
best=None
for dy in range(-12,13,2):
  for dx in range(-12,13,2):
    M=np.float32([[1,0,dx],[0,1,dy]])
    s=cv2.warpAffine(g2,M,(W,H),borderValue=0)
    # only compare in middle band
    a=g1[600:2200,100:1400]; b=s[600:2200,100:1400]
    e=np.abs(a-b).mean()
    if best is None or e<best[0]: best=(e,dx,dy)
print('best shift',best)
# colour check in a pure hair patch
for nm,arr in [('master',master),('pack',up)]:
    p=arr[1500:1560,760:820]
    print(nm,'BGR mean',p.reshape(-1,3).mean(0))
