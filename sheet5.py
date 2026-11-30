from PIL import Image
import numpy as np
names=['back_hair','bootL','bootR','skirt','armL','armR','torso','face','side_hair','bangs']
cw,ch=260,466; cols=5
sheet=Image.new('RGB',(cols*cw+(cols-1)*6,2*ch+6),(30,30,30))
def checker(w,h,n=16):
    yy,xx=np.mgrid[0:h,0:w]
    c=((((yy//n)+(xx//n))%2)*10+95).astype(np.uint8)
    return np.dstack([c,c,c])
for i,nm in enumerate(names):
    im=Image.open('assets5/%s.png'%nm).convert('RGBA')
    im=im.crop(im.getbbox())
    s=min(cw/im.width,ch/im.height)
    im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.LANCZOS)
    cell=Image.fromarray(checker(cw,ch))
    cell.paste(im,((cw-im.width)//2,(ch-im.height)//2),im)
    sheet.paste(cell,((i%cols)*(cw+6),(i//cols)*(ch+6)))
sheet.save('out/parts2.png')
print('ok',sheet.size)
