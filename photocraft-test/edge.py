import numpy as np
from PIL import Image
im = Image.open("out/cut.png").convert("RGBA")
arr = np.array(im).astype(np.int16)
a = arr[:,:,3]
edge = (a>0)&(a<255)
print("edge px:", int(edge.sum()))
# magenta-ish fringe among edge pixels: red&blue high vs green
r,g,b = arr[:,:,0],arr[:,:,1],arr[:,:,2]
mag = edge & (r>g+40) & (b>g+40)
print("magenta-ish edge px:", int(mag.sum()), "of edge", round(100*mag.sum()/max(1,edge.sum()),2), "%")
# among opaque pixels
op = a==255
mag_op = op & (r>g+60) & (b>g+60)
print("magenta-ish opaque px:", int(mag_op.sum()), "of opaque", round(100*mag_op.sum()/op.sum(),3), "%")
# halo: partially transparent pixels average color
print("edge mean RGB:", arr[edge][:,:3].mean(axis=0).round(1) if edge.sum() else None)
print("opaque mean RGB:", arr[op][:,:3].mean(axis=0).round(1))
