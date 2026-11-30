import cv2, numpy as np, json

master = cv2.imread('work/master.jpg')
H, W = master.shape[:2]
mg = cv2.cvtColor(master, cv2.COLOR_BGR2GRAY)

def key(cell, th=40):
    b, g, r = [cell[..., i].astype(np.float32) for i in range(3)]
    a = (((np.minimum(r, b) - g) < th) * 255).astype(np.uint8)
    return cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))

def reg(name, trim, roi, scales, down=4):
    cell = cv2.imread('work/cells/%s.png' % name)
    if trim:
        cell = cell[trim:]
    a = key(cell)
    ys, xs = np.where(a > 0)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    ct = cell[y0:y1, x0:x1]
    at = a[y0:y1, x0:x1]
    rx0, ry0, rx1, ry1 = roi
    scene = mg[ry0:ry1, rx0:rx1]
    ss = cv2.resize(scene, None, fx=1/down, fy=1/down, interpolation=cv2.INTER_AREA).astype(np.float32)
    best = None
    for s in scales:
        tw = max(4, int(round(ct.shape[1] * s / down)))
        th = max(4, int(round(ct.shape[0] * s / down)))
        if tw >= ss.shape[1] or th >= ss.shape[0]:
            continue
        tp = cv2.resize(ct, (tw, th), interpolation=cv2.INTER_AREA).astype(np.float32)
        tp = cv2.cvtColor(tp, cv2.COLOR_BGR2GRAY)
        tk = cv2.resize(at, (tw, th), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.
        res = cv2.matchTemplate(ss, tp, cv2.TM_SQDIFF, mask=tk)
        res[~np.isfinite(res)] = np.inf
        mv, _, ml, _ = cv2.minMaxLoc(res)
        if best is None or mv < best[0]:
            best = (mv, s, ml)
    mv, s, ml = best
    # refine translation at full res around coarse best
    lx = rx0 + ml[0] * down - 8
    ly = ry0 + ml[1] * down - 8
    tp = cv2.resize(ct, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4)
    tk = cv2.resize(at, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4)
    win = mg[max(0, ly):ly + tp.shape[0] + 16, max(0, lx):lx + tp.shape[1] + 16]
    win = win.astype(np.float32)
    tg = cv2.cvtColor(tp, cv2.COLOR_BGR2GRAY).astype(np.float32)
    tkf = tk.astype(np.float32) / 255.
    if win.shape[0] >= tg.shape[0] and win.shape[1] >= tg.shape[1]:
        res = cv2.matchTemplate(win, tg, cv2.TM_SQDIFF, mask=tkf)
        res[~np.isfinite(res)] = np.inf
        mv2, _, ml2, _ = cv2.minMaxLoc(res)
        tx = max(0, lx) + ml2[0]
        ty = max(0, ly) + ml2[1]
    else:
        tx, ty = lx, ly
    print(name, 'scale %.3f tx %d ty %d score %.1f' % (s, tx, ty, mv))
    return {'scale': s, 'tx': tx, 'ty': ty, 'trim': trim,
            'bbox': [int(x0), int(y0), int(x1), int(y1)], 'score': float(mv)}

out = {}
out['01_head_base'] = reg('01_head_base', 0, (380, 40, 1220, 900), np.arange(3.75, 5.01, 0.125))
out['08_outerwear'] = reg('08_outerwear', 32, (250, 300, 1350, 1150), np.arange(4.0, 7.01, 0.25))
json.dump(out, open('work/match_parts.json', 'w'), indent=1)
