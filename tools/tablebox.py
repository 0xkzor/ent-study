"""Find every 'Table X.Y' caption (reader 1) and the pale blue box around it, from the photo's colour.
Writes _build/tableboxes.json {id:[{pdf, bbox (tools scale), cap}]} and a contact sheet per 12 tables."""
import json,re,cv2,numpy as np,sys,os
sys.path.insert(0,'tools');from vscale import S
out={}
for n in range(15,561):
    j=json.load(open(f'raw/win1/{n:03d}.json',encoding='utf8'));caps=[]
    for l in j['lines']:
        t=' '.join(w[0] for w in l);m=re.match(r'^Table\s*(\d+\.\d+)\b',t)
        if m:caps.append((m[1],l,t))
    if not caps:continue
    im=cv2.imread(f'raw/jpg/{n:03d}.jpg').astype(int);B,G,R=im[...,0],im[...,1],im[...,2]
    mask=((B-R>10)&(B>120)).astype(np.uint8)
    mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    k,lab,st,_=cv2.connectedComponentsWithStats(mask,8)
    for tid,l,t in caps:
        cx=int(l[0][1]+5);cy=int(l[0][2]+l[0][4]//2)
        c=lab[cy,cx]
        if c==0:
            win=lab[max(0,cy-40):cy+40,max(0,cx-40):cx+40];vals=[v for v in np.unique(win) if v]
            c=max(vals,key=lambda v:st[v,4]) if vals else 0
        if c:
            x,y,w,h,a=[int(v) for v in st[c]];bb=[x,y,x+w,y+h]
        else:bb=None
        out.setdefault(tid,[]).append(dict(pdf=n,bbox=[round(v*S) for v in bb] if bb else None,cap=t,raw=bb))
json.dump(out,open('_build/tableboxes.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
print(len(out),'tables;',sum(1 for v in out.values() for e in v if not e['bbox']),'without box')
