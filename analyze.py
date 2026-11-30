from PIL import Image
import numpy as np, glob, os
for f in sorted(glob.glob('layers/*.jpg')):
    im = Image.open(f).convert('RGB')
    a = np.array(im).astype(np.int16)
    r,g,b = a[...,0],a[...,1],a[...,2]
    bg = (r>180)&(b>150)&(g<170)&((r-g)>60)&((b-g)>40)
    fg = ~bg
    ys,xs = np.where(fg)
    if len(ys)==0: print(f,'empty'); continue
    print(os.path.basename(f), im.size, 'fg bbox', xs.min(),ys.min(),xs.max(),ys.max(), 'coverage %.3f'%(fg.mean()))
