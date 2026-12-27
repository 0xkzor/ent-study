"""Pages -> chapter markdown files. Python tools/assemble.py [chapter...]"""
import sys,os,re,json,collections;sys.path.insert(0,'tools')
from build_page import *
from pagemap import printed,DUP
CH=json.load(open('tools/chapters.json',encoding='utf8'))
SECDIR={'0':'00-front-matter','I':'01-diseases-of-ear','II':'02-diseases-of-nose-and-paranasal-sinuses','III':'03-diseases-of-oral-cavity-and-salivary-glands','IV':'04-diseases-of-pharynx','V':'05-diseases-of-larynx-and-trachea','VI':'06-thyroid-gland','VII':'07-diseases-of-oesophagus','VIII':'08-recent-advances','IX':'09-clinical-methods-and-neck-masses','X':'10-operative-surgery','XI':'11-aetcom-and-related-topics','A':'12-appendices','X2':'13-book-index'}
IDX=(561,575)
_voc=None
def vocab():
    global _voc
    if _voc is None:
        _voc=collections.Counter(json.load(open('tools/vocab_agree.json',encoding='utf8'))) if os.path.exists('tools/vocab_agree.json') else collections.Counter()
    return _voc
MAN=json.load(open('tools/manual_text.json',encoding='utf8')) if os.path.exists('tools/manual_text.json') else []
CHEM=[(r'\b(Na|K)CI\b',r'\1Cl'),(r'\b(Ca|Mg)CI\b',r'\1Cl'),(r'\b(KCI|NaCI)',lambda m:m[1][:-1]+'l'),(r'\b(Ca|Mg)C[lI]\s?,\s?\(',lambda m:m[1]+'Cl₂ (')]
def tidy(t):
    t=re.sub(r'\(\s+','(',t);t=re.sub(r'\s+\)',')',t);t=re.sub(r'\s+([,;:.])(?=\s|$)',r'\1',t);t=re.sub(r'(\d)\s+%',r'\1%',t);t=re.sub(r'%\s+\.','%.',t)
    for a,b in CHEM:t=re.sub(a,b,t)
    t=re.sub(r'\s{2,}',' ',t)
    return t
def unsoft(t):
    def r(m):
        a,b=m[1],m[2];cand=norm(a+b)
        return (a+b) if vocab().get(cand,0)>=1 and vocab().get(norm(a+'-'+b),0)==0 else a+'-'+b
    return re.sub(r'([A-Za-z]+)-\u00ad([A-Za-z]+)',r,t).replace('\u00ad','')
def index_page(n):
    from idxbuild import index_page_text
    return index_page_text(n,tidy)
def page_items(n):
    if n in DUP:return []          # second scan of the same printed page: the first scan is used
    if IDX[0]<=n<=IDX[1]:
        p=printed(n);return [('marker',p if p else f'pdf {n}'),('block',dict(kind='raw',text=index_page(n),page=n,bullet=False,y0=0,x0=0,col=0))]
    B,info,L,cm=blocks(n);p=printed(n);items=[]
    for b in B:b['page']=n
    order=B
    items.append(('marker',p if p else f'pdf {n}'))
    if 6<=n<=14:items.append(('block',dict(kind='raw',text=f'*(added: this page is a wide table of competencies. The text below is NOT in table order and may be incomplete. Open the page picture `pages/pdf{n:03d}.jpg` to read the table.)*',page=n,bullet=False,y0=0,x0=0,col=0)))
    for b in order:items.append(('block',b))
    return items
def render(blocks_):
    out=[];prev=None
    for it in blocks_:
        if it[0]=='marker':out.append(('m',it[1]));continue
        b=it[1];k=b['kind'];t=b['text'] if k=='raw' else tidy(unsoft(b['text'])).strip()
        for m in MAN:
            if m['page']==b.get('page') and m['find'] in t:t=m['text']
        if k=='p':
            # continuation of the paragraph before (column change or page turn)
            j=len(out)-1;mk=None
            while j>=0 and out[j][0]=='m':mk=out[j][1] if mk is None else mk;j-=1
            if j>=0 and out[j][0]=='p' and not b['bullet'] and (t[:1].islower() or re.match(r'^\d+(\.\d+)?\s+[a-z%\u00b0]',t)) and not re.match(r'^([ivxIVX]{1,5}|[a-z])[.)]\s',t) and not re.search(r'[.:;?!)"\u201d]$',out[j][1].rstrip()):
                mm=[o for o in out[j+1:] if o[0]=='m']
                joined=out[j][1].rstrip()
                joined=(joined[:-1]+t) if joined.endswith('-') and False else joined+' '+(f'[p. {mm[-1][1]}] ' if mm else '')+t
                out=out[:j]+[('p',joined)];continue
            out.append(('p',('- ' if b['bullet'] else '')+t))
        elif k=='h2':out.append(('h',('## ' if True else '')+t))
        elif k=='h3':out.append(('h','### '+t))
        elif k=='cap':
            t=re.sub(r'^[Ff][il1]g[.•·,:]?\s*(?=\d)','Fig. ',t);lab=b.get('labels');s='**'+t+'**'
            mm=re.match(r'^[Ff][il1]g[.•·,:]?\s*(\d+\.\d+)',t)
            if b.get('fig') and mm:s=f"![FIGURE {mm[1]}](@@IMG:fig:{b['page']}:{','.join(map(str,b['fig']))}:{mm[1]}@@)\n\n"+s
            if lab:s+='\n\nLabels in the figure: '+'; '.join(unsoft(x) for x in lab)+'.'
            out.append(('cap',s))
        elif k=='table':
            out.append(('tbl',b['tid']))
        elif k=='raw':out.append(('raw',b['text']))
        elif k=='labels':out.append(('p','Labels in a figure: '+t))
    return out
def chapter_md(first,last):
    items=[]
    for n in range(first,last+1):items+=page_items(n)
    R=render(items);lines=[]
    TT=json.load(open('tools/tables.json',encoding='utf8'))
    for k,t in R:
        if k=='m':lines.append(f'[p. {t}]')
        elif k=='raw':lines.append(t)
        elif k=='tbl':
            md=open(f'tables_src/T{t}.md',encoding='utf8').read().strip('\n')
            cap=TT[t]['caption']
            if t.startswith('box-p'): head=f"**Box (p. {t[5:]}): {cap}**"; alt=f"picture of BOX on p. {t[5:]}"
            elif t[0].isdigit(): head=f"**Table {t}: {cap}**"; alt=f"picture of TABLE {t}"
            else: head=f"**{cap}**"; alt=f"picture of {cap.split(' — ')[0].upper()}"
            pic=f"![{alt}](@@IMG:table:{t}@@)"
            if 'cont' in TT[t]:pic+=f"\n\n![{alt}, continued](@@IMG:tablec:{t}@@)"
            lines.append(f"{head}\n\n{pic}\n\n{md}")
        else:lines.append(t)
    return lines
if __name__=='__main__':
    for c in (sys.argv[1:] or ['8']):
        c=int(c);ch=[x for x in CH['chapters'] if x[0]==c][0];nxt=[x for x in CH['chapters'] if x[0]==c+1]
        print('\n\n'.join(chapter_md(ch[2],(nxt[0][2]-1) if nxt else 560))[:6000])
