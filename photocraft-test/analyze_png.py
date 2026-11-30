import sys, json
from PIL import Image
import numpy as np

p = "out/cut.png"
im = Image.open(p)
print("file:", p)
print("size:", im.size, "mode:", im.mode, "bands:", im.getbands(), "info-keys:", sorted(im.info.keys()))
print("has_alpha_band:", "A" in im.getbands())
rgba = im.convert("RGBA")
a = np.array(rgba)[:, :, 3]
h, w = a.shape
total = a.size
fully_t = int((a == 0).sum())
partial = int(((a > 0) & (a < 255)).sum())
opaque = int((a == 255).sum())
print("total_px:", total)
print("fully_transparent %:", round(100*fully_t/total, 2), fully_t)
print("partial(anti-aliased) %:", round(100*partial/total, 3), partial)
print("opaque %:", round(100*opaque/total, 2), opaque)
# corners alpha
print("corner alphas TL,TR,BL,BR:", int(a[0,0]), int(a[0,-1]), int(a[-1,0]), int(a[-1,-1]))
# background magenta remnants: check colors in fully transparent region
rgb = np.array(rgba)[:, :, :3]
# interior holes: count transparent pixels not connected? simple scanline check
print("alpha unique values count:", int(len(np.unique(a))))
# 200x200 crop at head region (top ~10%)
cx, cy = w//2 - 100, max(0, int(h*0.08))
crop = rgba.crop((cx, cy, cx+200, cy+200))
crop.save("out/cut_crop_200x200.png")
print("crop_path: D:/<projects>/projects/puppet-dance/photocraft-test/out/cut_crop_200x200.png", "at", (cx,cy))
ca = np.array(crop)[:, :, 3]
print("crop transparent %:", round(100*(ca==0).mean(),2), "partial %:", round(100*((ca>0)&(ca<255)).mean(),2))
