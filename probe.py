import numpy as np, cv2
body = cv2.imread('work/body.png', cv2.IMREAD_UNCHANGED)
armR = cv2.imread('work/armR.png', cv2.IMREAD_UNCHANGED)
for (x,y) in [(950,777),(920,700),(880,650),(600,500)]:
    print((x,y),'body bgr',body[y,x].tolist(),'armR',armR[y,x].tolist())
ch = cv2.imread('work/char_full.png', cv2.IMREAD_UNCHANGED)
print('char', ch[777,950].tolist())
