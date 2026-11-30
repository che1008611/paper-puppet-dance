from PIL import Image, ImageDraw
im = Image.open('work/char_full.png')
def crop(name, box, scale=1.6):
    c = im.crop(box).convert('RGBA')
    bgc = Image.new('RGBA', c.size, (40,40,40,255)); bgc.alpha_composite(c)
    c = bgc.convert('RGB')
    w,h = c.size; c = c.resize((int(w*scale), int(h*scale)), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    x0,y0 = box[0],box[1]
    for x in range(x0//50*50, box[2], 50):
        X=(x-x0)*scale; d.line([(X,0),(X,c.size[1])], fill=(0,255,0))
        if x%100==0: d.text((X+2,2), str(x), fill=(0,255,0))
    for y in range(y0//50*50, box[3], 50):
        Y=(y-y0)*scale; d.line([(0,Y),(c.size[0],Y)], fill=(0,160,255))
        if y%100==0: d.text((2,Y+1), str(y), fill=(0,200,255))
    c.save(f'work/{name}.png'); print(name, c.size)
crop('armL', (330,400,780,1360))
crop('armR', (880,400,1340,1360))
crop('head', (560,0,1060,520))
