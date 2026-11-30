import numpy as np
from PIL import Image, ImageFilter

W, H = 1080, 1920
rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

rad = np.sqrt(((xx - W * 0.5) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.72)) ** 2)
base = np.array([243, 237, 228], np.float32)
warm = np.array([255, 248, 236], np.float32)
t = np.clip(1.0 - rad, 0, 1) ** 1.4
img = base[None, None, :] * (1 - t[..., None]) + warm[None, None, :] * t[..., None]

grain = rng.normal(0, 3.2, (H, W)).astype(np.float32)
grain = np.array(Image.fromarray(((grain + 12) * 10).astype(np.uint8)).filter(
    ImageFilter.GaussianBlur(1.2)), np.float32) / 10 - 12
img += grain[..., None]

sh = np.exp(-(((xx - 540) / 165) ** 2 + ((yy - 1890) / 26) ** 2) * 1.4)[..., None]
img *= (1 - sh * 0.22)

# vignette
vig = 1 - 0.16 * np.clip((rad - 0.55) / 0.6, 0, 1) ** 1.5
img *= vig[..., None]

Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save('v2/bg3.png')
print('ok')
