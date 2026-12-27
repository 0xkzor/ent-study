"""Crop the photo around strange words on a printed page (for retyping damaged spots by eye). usage: badcrop.py PRINTED word1 word2 ..."""
import sys,json,re
sys.path.insert(0,'tools')
from pagemap import printed
from PIL import Image
P=int(sys.argv[1]);W8=set(sys.argv[2:])
n=[p for p in range(1,577) if printed(p)==P][0]
j=json.load(open(f'raw/vflat/{n:03d}.json',encoding='utf8'));W,H=j['w'],j['h']
im=Image.open(f'pages/p{P:03d}.jpg');s=im.width/W
hits=[]
for w in j['words']:
    t=re.sub(r"[^A-Za-z]","",w[0])
    if any(t and (t==x or x in w[0]) for x in W8):hits.append(w)
boxes=[]
for w in hits:
    c=0 if w[1]+w[3]/2<W/2 else 1
    y0,y1=w[2]-170,w[2]+w[4]+170
    for b in boxes:
        if b[0]==c and y0<b[2]+60 and y1>b[1]-60:b[1]=min(b[1],y0);b[2]=max(b[2],y1);break
    else:boxes.append([c,y0,y1])
out='C:/Users/ppriy/AppData/Local/Temp/claude/s/141855224592/scratchpad/bad/'
for k,(c,y0,y1) in enumerate(boxes):
    x0,x1=(0,0.53*W) if c==0 else (0.47*W,W)
    cr=im.crop((int(x0*s),int(max(0,y0)*s),int(x1*s),int(min(H,y1)*s)))
    cr=cr.resize((cr.width*2,cr.height*2));fn=f'{out}p{P}_{k}.jpg';cr.save(fn);print(fn,c,int(y0),int(y1))
if not hits:print('no hits')
