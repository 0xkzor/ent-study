"""Second table check: words/numbers the two readers see inside each table box vs the typed table. Prints tables with differences."""
import json,re,os,sys,collections
T=json.load(open('tools/tables.json',encoding='utf8'))
def toks(s):
    s=s.replace('—','-').replace('–','-').replace('−','-')
    return [w.lower() for w in re.findall(r"[A-Za-z]{4,}|\d+(?:\.\d+)?",s)]
out=[]
for tid,t in sorted(T.items()):
    if t.get('skip'): continue
    md=open(f'tables_src/T{tid}.md',encoding='utf8').read()
    md=re.sub(r"\*\(added:.*?\)\*","",md)
    mine=collections.Counter(toks(md+' table '+tid+' '+t.get('caption','')))
    mw=' '.join(mine)
    x0,y0,x1,y1=t['bbox'];pg=t['page']
    seen=collections.Counter();both=collections.Counter()
    rd=[]
    for d in ('raw/vflat','raw/winocr'):
        f=f'{d}/{pg:03d}.json'
        if not os.path.exists(f):continue
        j=json.load(open(f,encoding='utf8'))
        c=collections.Counter()
        W=j['words'] if 'words' in j else [w for l in j['lines'] for w in l]
        for w in W:
            cx,cy=w[1]+w[3]/2,w[2]+w[4]/2
            if x0<=cx<=x1 and y0<=cy<=y1: c.update(toks(w[0]))
        rd.append(c)
    if not rd: continue
    agree=rd[0]&rd[1] if len(rd)>1 else rd[0]
    miss=[w for w in agree if agree[w]>mine.get(w,0) and not (mine.get(w,0)>0 and not re.match(r'\d',w)) and w not in mw and not re.match(r'^0\d$',w)]          # both readers see it, my table has it fewer times
    extra=[w for w in mine if mine[w]>max(r.get(w,0) for r in rd) and not re.match(r'^\d$',w)]
    allr=' '.join(' '.join(r) for r in rd)
    num_extra=[w for w in extra if re.match(r'\d',w) and w not in allr]
    miss=[w for w in miss if re.match(r'\d',w) or len(w)>=6]
    if miss or num_extra: out.append((tid,pg,miss,num_extra,[w for w in extra if not re.match(r'\d',w)][:8]))
for o in out: print(o[0],'pdf',o[1],'| readers see, table lacks:',o[2][:12],'| table numbers readers lack:',o[3][:12],'| words:',o[4])
print(len(out),'of',len(T),'tables to look at')
