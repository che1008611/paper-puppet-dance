import numpy as np
from PIL import Image
im = Image.open("original.png").convert("RGBA")
a = np.array(im)
print("size", im.size)
rgb = a[...,:3].astype(np.int16); al = a[...,3]
# alpha check
print("alpha uniq", np.unique(al)[:5], (al<10).mean())
# head crop
H,W = a.shape[:2]
crop = rgb[0:320, 320:700]
# skin mask (peach)
r,g,b = crop[...,0],crop[...,1],crop[...,2]
skin = (r>150)&(r<255)&(g>95)&(g<205)&(b>85)&(b<190)&(r>g+12)&(g>b+4)
ys,xs = np.where(skin)
print("skin bbox in canvas: x", xs.min()+320, xs.max()+320, "y", ys.min(), ys.max(), "count", len(xs))
# vertical profile of skin rows -> face region
rows = np.bincount(ys, minlength=crop.shape[0])
for y in range(0, crop.shape[0], 10):
    print(y, int(rows[y:y+10].sum()))
