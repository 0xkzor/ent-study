"""Run after post_fixes.py. A word that is in no word list (both readers' agreed words, the eye book, words used 5+ times in this book) is changed ONLY if exactly one common scan mix-up (l/t, rn/m, c/e, i/l, ...) turns it into a known common word. Every change is logged in _build/autocorrect.log."""
import glob,re,json,collections,itertools
V=json.load(open('tools/vocab_agree.json',encoding='utf8'));VA={k.lower() for k in V}
eye=collections.Counter()
for f in glob.glob('../ophthalmology-study/book/*/*.md'):eye.update(w.lower() for w in re.findall(r"[A-Za-z]+",open(f,encoding='utf8').read()))
files=[f for f in glob.glob('book/*/*.md') if not f.endswith('index.md')]
ent=collections.Counter()
for f in files:ent.update(w.lower() for w in re.findall(r"[A-Za-z]+",open(f,encoding='utf8').read()))
idx=collections.Counter()
for f in glob.glob('book/13-book-index/*.md'):idx.update(w.lower() for w in re.findall(r"[A-Za-z]+",open(f,encoding='utf8').read()))
ENG=set('bombs rail slump son tat sca'.split())
def known(w):return w in VA or eye[w]>0 or ent[w]>=5 or idx[w]>0 or w in ENG
def strong(w):return (ent[w]>=5 or eye[w]>=3) and len(w)>=2
SUB=[('l','t'),('t','l'),('rn','m'),('m','rn'),('c','e'),('e','c'),('i','l'),('l','i'),('n','u'),('u','n'),('ii','u'),('li','h'),('h','li'),('cl','d'),('vv','w'),('f','t'),('t','f'),('1','l'),('0','o'),('o','c'),('c','o'),('a','o'),('o','a'),('s','e'),('I','l'),('I','t'),('j','i'),('n','h'),('h','n'),('tn','m'),('ni','m'),('r','t'),('Il','n'),('lI','h'),('S','s'),('i','r'),('v','y'),('y','v')]
FIX={'lhe':'the','Ihe':'The',"'Ihe":'The','thc':'the','Thc':'The','"Ihe':'The','lhis':'this','Ihis':'This','lhornwaldt':'Thornwaldt','Ihey':'They','lhey':'they','Io':'to','tlie':'the','tbe':'the','aud':'and','ot':'of'}
def cands(w):
    out=set()
    for a,b in SUB:
        for m in re.finditer(re.escape(a),w):
            out.add(w[:m.start()]+b+w[m.end():])
    return out
log=[];cache={}
def fix(m):
    w=m.group(0);ln=m.string
    if (m.start()>0 and ln[m.start()-1] in '-\u00ad\u2014\u2013') or (m.end()<len(ln) and ln[m.end()] in '-\u00ad\u2014\u2013'):return w
    if sum(ch.isupper() for ch in w)>=2 and w not in FIX:return w
    if w in FIX:
        r=FIX[w];pre=ln[:m.start()].rstrip()
        if r[0].islower() and (pre=='' or pre[-1] in '.!?:' or re.search(r'(^|\s)(\d+|[a-z]|[ivx]+)[.)]$|^- ?$|\*\*$',pre)):r=r[0].upper()+r[1:]
        log.append((w,r));return r
    lw=w.lower()
    if len(w)<3 or known(lw) or re.match(r"^[A-Z]{2,}$",w):return w
    if lw not in cache:
        c={x for x in cands(w) if strong(x.lower())}
        cache[lw]=c
    c=cache[lw]
    if len(c)!=1:return w
    n=next(iter(c))
    if w[0].isupper() and n[0].islower():n=n[0].upper()+n[1:]
    log.append((w,n));return n
for f in files:
    if '13-book-index' in f.replace('\\','/'):continue
    t=open(f,encoding='utf8').read()
    out=[]
    for line in t.split('\n'):
        if line.startswith(('![','<!--')) or 'http' in line:out.append(line);continue
        out.append(re.sub(r"'?[A-Za-z0-9]+",lambda m:fix(m) if re.search('[A-Za-z]',m.group(0)) else m.group(0),line))
    n='\n'.join(out)
    if n!=t:open(f,'w',encoding='utf8',newline='').write(n)
c=collections.Counter(log)
with open('_build/autocorrect.log','w',encoding='utf8') as g:
    for (a,b),k in c.most_common():g.write(f"{k}\t{a}\t{b}\n")
print('autocorrect:',len(log),'changes,',len(c),'different')
