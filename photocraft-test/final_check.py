import json
import numpy as np
from PIL import Image

report = {}
for p in ["out/cutout.png", "out/cutout_mcp.png", "out/nosave-test.png"]:
    im = Image.open(p)
    rgba = im.convert("RGBA")
    arr = np.array(rgba)
    a = arr[:, :, 3].astype(np.int16)
    tot = a.size
    r, g, b = arr[:, :, 0].astype(np.int16), arr[:, :, 1].astype(np.int16), arr[:, :, 2].astype(np.int16)
    edge = (a > 0) & (a < 255)
    op = a == 255
    magenta_op = op & (r > g + 60) & (b > g + 60)
    report[p] = {
        "size": im.size, "mode": im.mode, "bands": im.getbands(),
        "has_alpha": "A" in im.getbands(),
        "full_transparent_pct": round(100 * float((a == 0).mean()), 2),
        "semi_transparent_pct": round(100 * float(edge.mean()), 3),
        "opaque_pct": round(100 * float(op.mean()), 2),
        "corner_alpha": [int(a[0, 0]), int(a[0, -1]), int(a[-1, 0]), int(a[-1, -1])],
        "opaque_magenta_pct": round(100 * float(magenta_op.sum() / max(1, op.sum())), 3),
        "alpha_levels": int(len(np.unique(a))),
    }

# 200x200 crops from the final PNG (head region + hair-gap region)
im = Image.open("out/cutout.png").convert("RGBA")
w, h = im.size
for name, (x, y) in {"out/cutout_crop_200x200.png": (w // 2 - 100, int(h * 0.07)),
                     "out/cutout_crop_edge_200x200.png": (w - 320, int(h * 0.22))}.items():
    c = im.crop((x, y, x + 200, y + 200))
    c.save(name)
    ca = np.array(c)[:, :, 3]
    report[name] = {"box": [x, y, x + 200, y + 200],
                    "transparent_pct": round(100 * float((ca == 0).mean()), 2),
                    "semi_pct": round(100 * float(((ca > 0) & (ca < 255)).mean()), 2)}

print(json.dumps(report, ensure_ascii=False, indent=2))
json.dump(report, open("out/alpha-report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
