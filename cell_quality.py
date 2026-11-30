import cv2, numpy as np, json

master = cv2.imread('work/master.jpg')
H, W = master.shape[:2]
reg = json.load(open('work/cells_reg.json'))

def key(img, th=40):
    b, g, r = [img[..., i].astype(np.float32) for i in range(3)]
    a = (((np.minimum(r, b) - g) < th) * 255).astype(np.uint8)
    return cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))

for nm in ['12_bottoms', '13_background', '01_head_base', '06_accessories', '08_outerwear', '10_lower_limbs']:
    r = reg[nm]
    if 'M' not in r:
        continue
    cell = cv2.imread('work/cells/%s.png' % nm)
    a = key(cell)
    x0, y0, x1, y1 = r['bbox']
    cu = cv2.resize(cell[y0:y1, x0:x1], None, fx=3, fy=3, interpolation=cv2.INTER_LANCZOS4)
    au = cv2.resize(a[y0:y1, x0:x1], None, fx=3, fy=3, interpolation=cv2.INTER_LANCZOS4)
    s = r['scale']; tx = r['tx']; ty = r['ty']
    # compose full transform: p_up -> master
    M = np.array([[s, 0, tx], [0, s, ty]], np.float64)
    warp = cv2.warpAffine(cu, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT)
    wa = cv2.warpAffine(au, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT)
    out = np.dstack([warp, wa])
    cv2.imwrite('work/cellwarp_%s.png' % nm, out)
    print(nm, 'written', wa.shape)
