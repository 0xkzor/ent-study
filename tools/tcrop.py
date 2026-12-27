"""python tools/tcrop.py PDF [x0 y0 x1 y1 (original px)] -> _build/t.jpg (table crop for reading). No box: the found box for that page."""
import cv2,sys,json
a=sys.argv;n=int(a[1])
if len(a)>=6:bb=[int(v) for v in a[2:6]]
else:
    d=json.load(open('_build/tableboxes.json',encoding='utf8'));bb=[e['raw'] for v in d.values() for e in v if e['pdf']==n and e['raw']][int(a[2]) if len(a)>2 else 0]
im=cv2.imread(f'raw/jpg/{n:03d}.jpg');H,W=im.shape[:2];p=12
c=im[max(0,bb[1]-p):min(H,bb[3]+p),max(0,bb[0]-p):min(W,bb[2]+p)]
s=min(1.6,1500/c.shape[1]);c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
cv2.imwrite('_build/t.jpg',c,[cv2.IMWRITE_JPEG_QUALITY,88]);print(bb,c.shape)
