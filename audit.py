import numpy as np, cv2
for p in ['body','head','armL','armR']:
    im = cv2.imread(f'work/{p}.png', cv2.IMREAD_UNCHANGED).astype(np.int16)
    b,g,r,a = im[...,0],im[...,1],im[...,2],im[...,3]
    pink = (a>20)&((r-g)>20)&((b-g)>30)
    n = pink.sum()
    print(p,'pink px', n)
    if n:
        ys,xs = np.where(pink)
        print('   bbox', xs.min(),ys.min(),xs.max(),ys.max())
        idx = np.random.choice(len(ys), min(5,len(ys)), replace=False)
        for i in idx: print('   ', xs[i],ys[i], im[ys[i],xs[i]].tolist())
