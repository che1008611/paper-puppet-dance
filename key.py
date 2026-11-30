from PIL import Image, ImageDraw
import numpy as np, os
src = r"C:\Users\<user>\.qoder\tmp\C--Users-che-Documents-Qoder-2026-11-11-30f875da\images\30f875da-a15a-4d92-967b-8a67a232d94b\58d265bd-4575-4f08-9225-6702004f8acb.jpg"
im = Image.open(src).convert('RGB'); a = np.array(im).astype(np.float32)
r,g,b = a[...,0],a[...,1],a[...,2]
bg = (r>170)&(b>140)&(g<175)&((r-g)>50)&((b-g)>30)
# soften edge: alpha ramp
alpha = np.where(bg,0,255).astype(np.uint8)
rgba = np.dstack([a.astype(np.uint8), alpha])
out = Image.fromarray(rgba,'RGBA')
os.makedirs('work',exist_ok=True)
out.save('work/char_full.png')
print('saved', im.size, 'bg frac %.3f'%bg.mean())
# grid overlay for coordinate picking
small = im.resize((768,1376), Image.LANCZOS).convert('RGB')
d = ImageDraw.Draw(small)
for x in range(0,768,64):
    d.line([(x,0),(x,1376)], fill=(0,255,0), width=1)
    d.text((x+2,2), str(x*2), fill=(0,255,0))
for y in range(0,1376,64):
    d.line([(0,y),(768,y)], fill=(0,0,255), width=1)
    d.text((2,y+1), str(y*2), fill=(0,0,255))
small.save('work/grid.png')
print('grid saved')
