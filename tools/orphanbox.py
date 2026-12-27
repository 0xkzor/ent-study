"""Blue boxes on any page that no known table caption points to (to catch tables whose caption was misread)."""
import json,cv2,numpy as np
tb=json.load(open('_build/tableboxes.json',encoding='utf8'))
known={}
for k,v in tb.items():
    for e in v:
        if e['raw']: known.setdefault(e['pdf'],[]).append(e['raw'])
res=[]
for n in range(15,561):
    im=cv2.imread(f'raw/jpg/{n:03d}.jpg');im=cv2.resize(im,None,fx=.5,fy=.5).astype(int)
    B,R=im[...,0],im[...,2];mask=((B-R>10)&(B>120)).astype(np.uint8)
    mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    k,lab,st,_=cv2.connectedComponentsWithStats(mask,8)
    for i in range(1,k):
        x,y,w,h,a=[int(v)*2 for v in st[i]]
        if w<500 or h<160 or a/2<0.25*w*h/2: continue
        bb=[x,y,x+w,y+h]
        if any(not(bb[2]<q[0] or bb[0]>q[2] or bb[3]<q[1] or bb[1]>q[3]) for q in known.get(n,[])): continue
        res.append((n,bb))
print(len(res));[print(r) for r in res]
json.dump(res,open('_build/orphans.json','w'))
