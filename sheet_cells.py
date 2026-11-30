import cv2, numpy as np, json, os

sheet = cv2.imread('layers/a7e36167ef5190840654647ce7b644a522777215.png_776a5eb5.jpg')
H, W = sheet.shape[:2]
cols = [(0, 190), (193, 382), (386, 575), (579, 768)]
rows = [(31, 334), (337, 686), (689, 1038), (1041, 1374)]
names = ['01_head_base', '02_face_features', '03_bangs', '04_side_hair',
         '05_back_hair', '06_accessories', '07_torso', '08_outerwear',
         '09_upper_limbs', '10_lower_limbs', '11_hands_feet', '12_bottoms',
         '13_background']
os.makedirs('work/cells', exist_ok=True)
for i, nm in enumerate(names):
    r, c = divmod(i, 4)
    y0, y1 = rows[r]; x0, x1 = cols[c]
    cell = sheet[y0:y1, x0:x1]
    cv2.imwrite('work/cells/%s.png' % nm, cell)
    print(nm, cell.shape)
