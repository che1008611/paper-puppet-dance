import numpy as np
from PIL import Image
a = np.array(Image.open("original.png").convert("RGBA"))
rgb = a[...,:3].astype(np.float32); al=a[...,3]
x0,y0,x1,y1 = 380,70,660,270
c = rgb[y0:y1, x0:x1]; ca=al[y0:y1]
r,g,b = c[...,0],c[...,1],c[...,2]
v = c.max(2); mn=c.min(2); sat = (v-mn)
skin = (r>150)&(g>95)&(g<210)&(b>80)&(r>g+10)&(g>b+2)
dark = v<95
white = (v>200)&(sat<45)
hair = dark & ~skin
# print ascii at 4px blocks
import sys
for yy in range(0, c.shape[0], 4):
    line=""
    for xx in range(0, c.shape[1], 4):
        blk = slice(yy,yy+4), slice(xx,xx+4)
        op = ca[blk].mean()<60
        if op: line+=" "; continue
        dk = dark[blk].mean(); sk=skin[blk].mean(); wh=white[blk].mean()
        if dk>0.5: line+="#"
        elif wh>0.4: line+="o"
        elif sk>0.4: line+="."
        else: line+=":"
    print(f"{y0+yy:4d} {line}")
print("cols:", "".join(str(((x0+i)//10)%10) for i in range(0,c.shape[1],4)))
