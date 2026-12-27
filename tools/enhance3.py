# Reader 3 input: background flattened, strokes darkened (gamma 2.2), 2x -> raw/enh3/NNN.jpg
import cv2,os,numpy as np
os.makedirs('raw/enh3',exist_ok=True)
for f in sorted(os.listdir('raw/jpg')):
    o='raw/enh3/'+f
    if os.path.exists(o):continue
    g=cv2.imread('raw/jpg/'+f,0).astype(np.float32);bg=cv2.GaussianBlur(g,(0,0),25);x=np.clip(g/bg*235,0,255)
    x=cv2.resize(x,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);x=255*((np.clip(x,0,255)/255)**2.2)
    cv2.imwrite(o,np.clip(x,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93])
print('enh3 done')
