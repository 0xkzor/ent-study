# Reader 1 (Windows OCR on the original photo) -> raw/vflat/NNN.json in the eye-book format, boxes scaled by S.
# words: [text,x,y,w,h, block, line, word]; one Windows line = one (block,line) key.
import json,os,sys
sys.path.insert(0,'tools');from vscale import S
os.makedirs('raw/vflat',exist_ok=True)
for f in sorted(os.listdir('raw/win1')):
    n=int(f[:3]);o=f'raw/vflat/{n:03d}.json'
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime('raw/win1/'+f):continue
    j=json.load(open('raw/win1/'+f,encoding='utf8'));W=[]
    for li,l in enumerate(j['lines']):
        for wi,w in enumerate(l):W.append([w[0],round(w[1]*S),round(w[2]*S),round(w[3]*S),round(w[4]*S),li,0,wi])
    json.dump(dict(pdf_page=n,w=round(j['w']*S),h=round(j['h']*S),rect=[0,0,595,842],rot=0,words=W),open(o,'w',encoding='utf8'),ensure_ascii=False)
print('vflat',len(os.listdir('raw/vflat')))
