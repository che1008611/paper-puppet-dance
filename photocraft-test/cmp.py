import numpy as np
from PIL import Image
for p in ["out/cut.png","out/cut_v2.png"]:
    im=Image.open(p).convert("RGBA"); arr=np.array(im).astype(np.int16); a=arr[:,:,3]
    tot=a.size; r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
    edge=(a>0)&(a<255)
    mag=edge&(r>g+40)&(b>g+40)
    op=a==255
    magop=op&(r>g+60)&(b>g+60)
    print(p, im.size,
          "| transparent%", round(100*(a==0).mean(),2),
          "| partial%", round(100*edge.mean(),3),
          "| edge magenta%", round(100*mag.sum()/max(1,edge.sum()),1),
          "| opaque magenta%", round(100*magop.sum()/op.sum(),3))
