# Three readers per page -> best one into raw/vflat, second best into raw/winocr. Record: tools/reader_pick.json
# Readers: 1 = raw/win1 (x1), 2 = raw/winocr_enh (x1.5), 3 = raw/win3 (x2). Score = agreement with the other two
# (word lists, SequenceMatcher) + share of words the book knows (read the same by two readers elsewhere).
import json,os,sys,re,difflib,collections
sys.path.insert(0,'tools');from vscale import S
SRC={1:('raw/win1',1.0),2:('raw/winocr_enh',1.5),3:('raw/win3',2.0)}
def load(r,n):
    d,f=SRC[r];p=f'{d}/{n:03d}.json'
    if not os.path.exists(p):return None
    j=json.load(open(p,encoding='utf8'));k=S/f
    L=[[[w[0],round(w[1]*k),round(w[2]*k),round(w[3]*k),round(w[4]*k)] for w in l] for l in j['lines']]
    return dict(w=round(j['w']*k),h=round(j['h']*k),lines=L)
def toks(P):return [re.sub(r'\W','',w[0].lower()) for l in P['lines'] for w in l if re.sub(r'\W','',w[0])]
vocab=collections.Counter(json.load(open('tools/vocab_agree.json',encoding='utf8')))
pick={}
for n in range(1,577):
    P={r:load(r,n) for r in SRC};P={r:p for r,p in P.items() if p}
    T={r:toks(p) for r,p in P.items()}
    sc={}
    for r in P:
        ag=[difflib.SequenceMatcher(None,T[r],T[o],autojunk=False).ratio() for o in P if o!=r]
        kn=sum(1 for t in T[r] if vocab.get(t,0)>=2)/max(1,len(T[r]))
        sc[r]=round((sum(ag)/max(1,len(ag)))*0.5+kn*0.5,4)
    order=sorted(sc,key=lambda r:-sc[r])
    pick[n]=dict(order=order,score=sc,words={r:len(T[r]) for r in T})
    best=P[order[0]];sec=P[order[1]] if len(order)>1 else best
    W=[]
    for li,l in enumerate(best['lines']):
        for wi,w in enumerate(l):W.append([w[0],w[1],w[2],w[3],w[4],li,0,wi])
    json.dump(dict(pdf_page=n,w=best['w'],h=best['h'],rect=[0,0,595,842],rot=0,words=W),open(f'raw/vflat/{n:03d}.json','w',encoding='utf8'),ensure_ascii=False)
    json.dump(sec,open(f'raw/winocr/{n:03d}.json','w',encoding='utf8'),ensure_ascii=False)
json.dump(pick,open('tools/reader_pick.json','w',encoding='utf8'),indent=0)
c=collections.Counter(v['order'][0] for v in pick.values());print('main reader',dict(c))
low=sorted(pick,key=lambda n:pick[n]['score'][pick[n]['order'][0]])[:25]
print('lowest',[(n,pick[n]['score'][pick[n]['order'][0]]) for n in low])
