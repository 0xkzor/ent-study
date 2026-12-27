# Reader 2 (Windows OCR on the 1.5x enhanced copy, raw/winocr_enh) -> raw/winocr/NNN.json at the tools' scale (S).
import json,os,sys
sys.path.insert(0,'tools');from vscale import S
k=S/1.5;os.makedirs('raw/winocr',exist_ok=True)
for f in sorted(os.listdir('raw/winocr_enh')):
    o='raw/winocr/'+f
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime('raw/winocr_enh/'+f):continue
    j=json.load(open('raw/winocr_enh/'+f,encoding='utf8'))
    L=[[[w[0],round(w[1]*k),round(w[2]*k),round(w[3]*k),round(w[4]*k)] for w in l] for l in j['lines']]
    json.dump(dict(w=round(j['w']*k),h=round(j['h']*k),lines=L),open(o,'w',encoding='utf8'),ensure_ascii=False)
print('winocr',len(os.listdir('raw/winocr')))
