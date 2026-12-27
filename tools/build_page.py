"""One page -> clean lines. Base = vFlat reading (order kept); Windows OCR is the second reader; furniture removed; bullets/degree signs fixed."""
import sys,re,json,collections,os
sys.path.insert(0,'tools')
from pagetext import *
HDR=re.compile(r'^(CHAPTER|SECTION)$')
def strip_furniture(L,H):
    """remove running header (SECTION x + title / CHAPTER n + title) and page number: only words in the top band"""
    out=[];info={}
    HRE=re.compile(r'^(\d{1,3}\s+)?(SECTION\s+[IVX]+|CHAPTER\s*\d+)\s*[+✦♦⚫•�◆]?\s*\S')
    TOPRE=re.compile(r'^(\d{1,3}\s+)?(SECTION|CHAPTER|APPENDIX)\b|^[—–-]\s*[A-Z][A-Z ,&/()-]+(\s+\d{1,3})?$|^\d{1,3}$|^[A-Z][A-Z ,&/()-]{6,}\s+\d{1,3}$|^[ivx]{1,5}$')
    for l in L:
        tt=l['t'].strip()
        if l['y0']<0.11*H and TOPRE.search(tt):
            m=re.findall(r'(?:^|\s)(\d{1,3})(?=\s|$)',tt)
            if m:info['num']=int(m[0]) if re.match(r'^\d',tt) else int(m[-1])
            continue
        if l['y0']>0.90*H and re.fullmatch(r'\d{1,3}|[ivx]{1,5}',tt):info['num']=int(tt) if tt.isdigit() else tt;continue
        if l['y0']<0.125*H and HRE.match(l['t'].strip()):
            m=re.findall(r'(?:^|\s)(\d{1,3})(?=\s|$)',l['t']);
            if m:info['num']=int(m[0]) if re.match(r'^\d',l['t'].strip()) else int(m[-1])
            continue
        if l['y0']<0.125*H:
            ws=l['words'];t=[w[0] for w in ws];keep=list(ws)
            k=next((i for i,w in enumerate(t) if HDR.match(w) and i+1<len(t) and (t[i+1] in('+','♦','⚫','•','�','✦','◆','◼') or re.fullmatch(r'\d{1,2}[+♦⚫•�]?',t[i+1]) or re.fullmatch(r'[IVX]+\+?',t[i+1]) or t[i+1].endswith('+'))),None)
            if k is not None:
                end=len(t)
                for i in range(k+2,len(t)):
                    if re.fullmatch(r'\d{1,3}',t[i]) and i>=len(t)-1:end=i+1;info['num']=int(t[i]);break
                keep=ws[:k]+ws[end:]
                if k>0 and re.fullmatch(r'\d{1,3}',t[k-1]):info['num']=int(t[k-1]);keep=ws[:k-1]+ws[end:]
            elif len(t)==1 and re.fullmatch(r'\d{1,3}',t[0]):info['num']=int(t[0]);keep=[]
            if not keep:continue
            l=dict(l);l['words']=keep;l['t']=' '.join(w[0] for w in keep);l['x0']=min(w[1] for w in keep);l['x1']=max(w[1]+w[3] for w in keep)
        out.append(l)
    return out,info
_FIX=None
def fixes_for(n):
    global _FIX
    if _FIX is None:
        _FIX=collections.defaultdict(list)
        for f in ('tools/auto_fixes.json','tools/eye_fixes.json'):
            if os.path.exists(f):
                for x in json.load(open(f,encoding='utf8')):_FIX[x['page']].append(x)
    return _FIX.get(n,[])
_INS=None
def ins_for(n):
    global _INS
    if _INS is None:
        _INS=collections.defaultdict(list)
        if os.path.exists('tools/ins_fixes.json'):
            for x in json.load(open('tools/ins_fixes.json',encoding='utf8')):_INS[x['page']].append(x)
    return _INS.get(n,[])
def apply_fixes(L,n):
    for x in ins_for(n):
        li=x['li']
        if li<len(L):L[li]['ins']=L[li].get('ins',[])+[(x['at'],x['text'])]
    for x in fixes_for(n):
        li=x['li'];wl=x['wi']
        if li>=len(L):continue
        ws=list(L[li]['words'])
        for k,wi in enumerate(wl):
            if wi<len(ws):
                t,xx,yy,ww,hh=ws[wi];ws[wi]=(x['new'] if k==0 else '',xx,yy,ww,hh)
        L[li]['words']=ws;L[li]['t']=' '.join(w[0] for w in ws if w[0])
    for l in L:
        if l.get('ins'):
            ws=list(l['words']);out=[]
            for i,w in enumerate(ws):
                for at,tx in l['ins']:
                    if at==i:out.append((tx,w[1],w[2],0,w[4]))
                out.append(w)
            for at,tx in l['ins']:
                if at>=len(ws):out.append((tx,ws[-1][1]+ws[-1][3],ws[-1][2],0,ws[-1][4]))
            l['words']=out;l['t']=' '.join(w[0] for w in out if w[0])
    return L
def regroup(L,W):
    """vFlat sometimes puts the pieces of one printed line in separate entries with the line above's y and odd x: pieces with the SAME y as the entry before (same side of the page) belong to its text, in reading order. A lone bullet starts a new line."""
    out=[];BUL=set('•⚫�◼■▪·')
    for l in L:
        l=dict(l);l['words']=list(l['words'])
        if out:
            c=out[-1];last=c['words'][-1]
            same=abs(l['y0']-last[2])<=3 or (abs(l['y0']-last[2])<28 and l['x0']>=last[1]+last[3]-30 and l['x0']-(last[1]+last[3])<320)
            gutter=(c['x0']<GF*W<=l['x0']) or (l['x0']<GF*W<=c['x0'])
            lone=l['words'][0][0] in BUL or (len(l['words'])==1 and l['words'][0][0]=='.')
            tag=abs(l['y0']-c['y0'])<=30 and is_caps(c['t']) and re.fullmatch(r'([A-Z]{2,3}\s?)?\d{1,2}(\.\d{1,2})?\.?(\s*[,&]\s*([A-Z]{2,3}\s?)?\d{1,2}(\.\d{1,2})?)*',l['t'].strip()) is not None and l['x0']>c['x1']
            if tag:same=True;gutter=False
            if same and not gutter and not lone:
                c['words']+=l['words'];c['t']=' '.join(w[0] for w in c['words'] if w[0]);c['x1']=max(c['x1'],l['x1']);c['y1']=max(c['y1'],l['y1']);continue
        out.append(l)
    return out
def drop_sliver(L,W):
    """The phone photo sometimes caught a strip of the NEXT page at the right edge; those cut-off words are not on this page (that page has its own photo). Drop lines that start past the page's own right text edge, in the outer strip of the photo."""
    long=[l for l in L if (l['x1']-l['x0'])>0.3*W]
    if len(long)<5:return L
    X1=sorted(l['x1'] for l in long)[-2]
    return [l for l in L if not (l['x0']>X1+25 and l['x0']>0.86*W)]
MKRE=re.compile(r'^(\d{1,2}|[IVX]{1,4}|[ivx]{1,4}|[a-hlA-H])[.)]$|^\((\d{1,2}|[a-z]|[ivx]{1,4})\)$')
def attach_markers(L):
    """A list number printed in the margin ("1.", "IV.", "(a)") comes from the reader as its own line. Put it in front of the text line it sits level with, just to its right; 'l.' is the figure 1."""
    out=[];used=set()
    for i,m in enumerate(L):
        t=m['t'].strip()
        if not MKRE.match(t):continue
        my=(m['y0']+m['y1'])/2;best=None
        for j,l in enumerate(L):
            if j==i or MKRE.match(l['t'].strip()) or j in used:continue
            if not (m['x1']-12<=l['x0']<=m['x1']+170):continue
            if not (l['y0']-14<=my<=l['y1']+6):continue
            d=l['x0']-m['x1']
            if best is None or d<best[0]:best=(d,j)
        if best:
            l=L[best[1]];mw=[list(w) for w in m['words']]
            if t=='l.':mw[0][0]='1.'
            elif t=='l)':mw[0][0]='1)'
            l['words']=mw+list(l['words']);l['t']=' '.join(w[0] for w in l['words'] if w[0]);l['x0']=min(l['x0'],m['x0']);l['y0']=min(l['y0'],m['y0']);used.add(i)
    return [l for i,l in enumerate(L) if i not in used]
_TB=None
def tables_on(n):
    global _TB
    if _TB is None:
        _TB=collections.defaultdict(list)
        if os.path.exists('tools/tables.json'):
            for k,v in json.load(open('tools/tables.json',encoding='utf8')).items():
                _TB[v['page']].append(dict(id=k,**v))
                if 'cont' in v:_TB[v['cont']['page']].append(dict(id=k,page=v['cont']['page'],bbox=v['cont']['bbox'],is_cont=True))
    return _TB.get(n,[])
def reorder(L,W):
    """reading order: full-width lines split the page into bands; inside a band the left column (top to bottom) comes before the right column."""
    def kind(l):
        if l['x0']<(GF-0.01)*W and l['x1']>(GF+0.07)*W:return 'F'
        return 'L' if (l['x0']+l['x1'])/2<0.5*W else 'R'
    if not any(kind(l)=='R' for l in L) or not any(kind(l)=='L' for l in L):
        return sorted(L,key=lambda l:(l['y0'],l['x0']))
    F=sorted([l for l in L if kind(l)=='F'],key=lambda l:l['y0']);out=[];prev=-1
    bounds=[f['y0'] for f in F]+[1e9]
    rest=[l for l in L if kind(l)!='F'];used=set()
    lo=-1
    for bi,f in enumerate(F+[None]):
        hi=f['y0'] if f else 1e9
        band=[l for l in rest if lo<=l['y0']<hi]
        out+=sorted([l for l in band if kind(l)=='L'],key=lambda l:(l['y0'],l['x0']))
        out+=sorted([l for l in band if kind(l)=='R'],key=lambda l:(l['y0'],l['x0']))
        if f:out.append(f)
        lo=hi if f else lo
    return out
def fixchars(t):
    t=re.sub(r'(\d)\s?�',r'\1°',t)
    return t
def bullet(t):
    m=re.match(r'^([•⚫�◼■▪·]|\.(?=[A-Za-z(])|\.\s(?=[A-Z][a-z]))\s?',t)
    return (m is not None, t[m.end():] if m else t)

CAPS=re.compile(r"^[^a-z]*[A-Z][^a-z]*$")
def is_caps(t):
    s=re.sub(r'[^A-Za-z]','',t);return len(s)>=3 and s.isupper() and (len(s)>=7 or (len(t.split())>=2 and len(s)>=5))
GF=0.47
def page_gf(j):
    """the gutter between the two columns of THIS page (pages are shifted by the camera: it is between 0.44 and 0.55 of the width, not always 0.47)"""
    W,H=j['w'],j['h']
    ws=[w for w in j['words'] if w[0].strip() and 0.14*H<w[2]<0.92*H and w[3]<0.42*W]
    cov=[0]*(W+2)
    for w in ws:
        for i in range(int(max(0,w[1])),int(min(W,w[1]+w[3]))+1):cov[i]+=1
    a,b=int(0.36*W),int(0.62*W);best=None;i=a
    while i<b:
        if cov[i]<=1:
            k=i
            while k<b and cov[k]<=1:k+=1
            if best is None or k-i>best[1]-best[0]:best=(i,k)
            i=k
        else:i+=1
    return (best[0]+best[1])/2/W if best and best[1]-best[0]>=22 else 0.47
def blocks(n):
    """returns (blocks,info). block = dict(kind,text,y0,x0,col,lines=[idx])"""
    global GF
    j=load('vflat',n);W,H=j['w'],j['h'];GF=page_gf(j);L,info=strip_furniture(apply_fixes(vlines(n),n),H);L=drop_sliver(L,W);L=regroup(L,W)
    TB=tables_on(n)
    if TB:
        def inside(l):
            cx=(l['x0']+l['x1'])/2;cy=(l['y0']+l['y1'])/2
            return any(b['bbox'][0]-10<=cx<=b['bbox'][2]+10 and b['bbox'][1]-10<=cy<=b['bbox'][3]+10 for b in TB)
        L=[l for l in L if not inside(l)]
    L=attach_markers(L)
    L=reorder(L,W)
    for l in L:
        l['t']=fixchars(l['t'])
    # column margins from long lines
    def col(l):return 0 if l['x0']<GF*W else 1
    cm={}
    for c in (0,1):
        xs=[l for l in L if col(l)==c and (l['x1']-l['x0'])>0.18*W]
        if len(xs)<4:cm[c]=None;continue
        x0s=sorted(l['x0'] for l in xs);x1s=sorted(l['x1'] for l in xs)
        cm[c]=(x0s[len(x0s)//4],x1s[(len(x1s)*8)//10])
    pitch=sorted(L[i+1]['y0']-L[i]['y0'] for i in range(len(L)-1) if 0<L[i+1]['y0']-L[i]['y0']<150)
    pitch=pitch[len(pitch)//2] if pitch else 55
    labs=[]
    for l in L:l['lab']=False
    CAPRE=re.compile(r'^[Ff][il1]g[.•·,:]?\s*\d+\.\d+')
    for ci,cl in enumerate(L):
        if not CAPRE.match(cl['t']):continue
        wide=(cl['x1']-cl['x0'])>0.55*W;cc=col(cl)
        m=cm[cc] or cm[0] or cm[1]
        if not m:continue
        colw=m[1]-m[0];j=ci-1
        while j>=0:
            l=L[j]
            if CAPRE.match(l['t']):break
            if not wide and col(l)!=cc and not (l['x0']<(GF-0.01)*W and l['x1']>(GF+0.07)*W):j-=1;continue
            width=l['x1']-l['x0']
            if is_caps(l['t']) and width>0.3*colw:break
            if width>=0.55*colw and l['x0']<=m[0]+40:break          # a real text line of the body
            if cl['y0']-l['y0']>2600:break
            l['lab']=True;j-=1
    # labels by place (ENT book): a figure = the space between the last body line above a caption and the caption
    for ci,cl in enumerate(L):
        if not CAPRE.match(cl['t']):continue
        wide=(cl['x1']-cl['x0'])>0.55*W;cc=col(cl);m=cm[cc] or cm[0] or cm[1]
        if not m:continue
        colw=m[1]-m[0]
        fx0,fx1=((cm[0] or m)[0]-70,(cm[1] or m)[1]+70) if wide else (m[0]-70,m[1]+70)
        top=0.105*H
        for l in L:
            if l is cl or l['y1']>=cl['y0']-10 or CAPRE.match(l['t']):continue
            lx=(l['x0']+l['x1'])/2
            if not(fx0<=lx<=fx1):continue
            body=(l['x1']-l['x0'])>=0.55*colw and len(l['t'].split())>=6
            if body or (is_caps(l['t']) and (l['x1']-l['x0'])>0.3*colw):top=max(top,l['y1'])
        for o in L:
            if CAPRE.match(o['t']) and o is not cl and o['y0']<cl['y0']-15 and (wide or fx0<=(o['x0']+o['x1'])/2<=fx1):top=max(top,o['y1']+5)
        for l in L:
            if l is cl or CAPRE.match(l['t']):continue
            cy=(l['y0']+l['y1'])/2;lx=(l['x0']+l['x1'])/2
            if top<cy<cl['y0']-4 and fx0<=lx<=fx1 and cl['y0']-top>140:l['lab']=True
    B=[];cur=None
    def flush():
        nonlocal cur
        if cur:B.append(cur);cur=None
    for i,l in enumerate(L):
        c=col(l);m=cm[c];t=l['t'].strip()
        if not t:continue
        if l['lab'] and cur is not None and cur['kind']=='cap' and i>0 and 0<l['y0']-L[i-1]['y0']<1.9*pitch and not is_caps(t):
            cur['text']+=' '+t;cur['idx'].append(i);continue
        if l['lab']:
            flush();labs.append(dict(text=t,y0=l['y0'],x0=l['x0']));continue
        isb,t2=bullet(t)
        cw=(m[1]-m[0]) if m else 0
        prev=L[i-1] if i>0 else None
        kind='p'
        if is_caps(t2) and len(t2)<95 and (isb or not m or l['x0']>m[0]+6 or len(t2.split())<=8):kind='h2'
        if re.match(r'^[Ff][il1]g[.•·,:]?\s*\d+\.\d+',t):kind='cap'
        elif kind=='p' and not isb and m and len(t2.split())<=7 and l['x0']<m[0]+20 and t2[:1].isupper() and not re.search(r'[.:;,?!]$',t2) and not re.match(r'^\d',t2) and (prev is None or (prev['x1']<(cm[col(prev)] or (0,1e9))[1]-0.07*cw or col(prev)!=c)):
            nxt=L[i+1] if i+1<len(L) else None
            if nxt is not None and not nxt['lab'] and nxt['t'][:1].isupper() and (nxt['x1']-nxt['x0'])>0.4*cw and (l['x1']-l['x0'])<0.55*cw:kind='h3'
        newp=True
        if cur and cur['kind']=='p' and kind=='p' and not isb and prev is not None:
            pm=cm[col(prev)]
            pfull=pm and prev['x1']>=pm[1]-0.07*(pm[1]-pm[0])
            gap=l['y0']-prev['y0']
            cont=(gap<1.7*pitch and col(prev)==c and not isb and kind=='p' and not re.search(r'[.:;?!)"\u201d]$',prev['t'].rstrip()) and (t2[:1].islower() or re.match(r'^\d+(\.\d+)?\s+[a-z%\u00b0]',t2)) and not re.match(r'^([ivxIVX]{1,5}|[a-z])[.)]\s',t))
            if cont:newp=False
            hang=bool(m) and l['x0']>m[0]+22 and col(prev)==c and gap<1.7*pitch and not re.search(r'[.:;?!)"\u201d]$',prev['t'].rstrip()) and not isb and not is_caps(t2) and kind=='p'
            if cont:pass
            elif hang and not re.match(r'^(\d{1,2}|[A-Za-z]|[ivxIVX]{1,5})[.)]\s',t):newp=False
            elif pfull and col(prev)==c and gap<1.7*pitch and not re.match(r'^(\d{1,2}|[A-Za-z]|[ivxIVX]{1,5})[.)]\s',t):newp=False
        if cur and cur['kind']=='cap' and kind=='p' and prev is not None and not isb:
            pm=cm[col(prev)];pfull=pm and prev['x1']>=pm[1]-0.07*(pm[1]-pm[0])
            c0=(L[cur['idx'][0]]['x0']+L[cur['idx'][0]]['x1'])/2;cc=(l['x0']+l['x1'])/2
            f0=L[cur['idx'][0]];cw0=f0['x1']-f0['x0']
            if prev is L[cur['idx'][-1]] and 0<l['y0']-prev['y0']<1.7*pitch and (abs(l['x0']-f0['x0'])<45 or (pfull and col(prev)==c and abs(cc-c0)<110)) and (cw0>0.55*W or col(prev)==c):newp=False;kind='cap'
        if kind=='h2' and cur and cur['kind']=='h2' and col(prev)==c and l['y0']-prev['y0']<1.6*pitch:newp=False
        if newp:
            flush();cur=dict(kind=kind,text=t2,y0=l['y0'],x0=l['x0'],col=c,bullet=isb,idx=[i])
        else:
            a=cur['text']
            if a.endswith('-') and t2[:1].islower():cur['text']=a+'\u00ad'+t2          # hyphen join, decided later
            else:cur['text']=a+' '+t2
            cur['idx'].append(i)
    flush()
    caps=[b for b in B if b['kind']=='cap']
    for lb in labs:
        below=[b for b in caps if b['y0']>=lb['y0']-50];near=min(below or caps,key=lambda b:abs(b['y0']-lb['y0'])) if caps else None
        if near is None:B.append(dict(kind='labels',text=lb['text'],y0=lb['y0'],x0=lb['x0'],col=0,bullet=False,idx=[]));continue
        near.setdefault('labels',[]).append(lb['text'])
    # figure boxes: from the last text line above the caption down to the caption
    H0=0.105*H
    for b in B:
        if b['kind']!='cap' or not b.get('idx'):continue
        cl=[L[i] for i in b['idx']];cx0=min(l['x0'] for l in cl);cx1=max(l['x1'] for l in cl);cy0=min(l['y0'] for l in cl);cy1=max(l['y1'] for l in cl)
        wide=(cx1-cx0)>0.55*W
        c=0 if (cx0+cx1)/2<0.5*W else 1
        if wide:fx0,fx1=(cm[0] or (0.06*W,0.45*W))[0]-70,(cm[1] or cm[0] or (0,0.94*W))[1]+70
        else:
            m=cm[c] or (0.06*W,0.94*W);fx0,fx1=m[0]-70,m[1]+70
        top=H0
        for l in L:
            if l.get('lab') or l['y1']>=cy0-15:continue
            if any(l is cl_ for cl_ in cl):continue
            if (l['x1']-l['x0'])<0.3*((cm[0] or cm[1] or (0,0.4*W))[1]-(cm[0] or cm[1] or (0,0.4*W))[0]) and not is_caps(l['t']):continue
            lx=(l['x0']+l['x1'])/2
            if l['x1']<fx0 or l['x0']>fx1:continue
            if not wide and (lx<fx0 or lx>fx1):continue
            top=max(top,l['y1'])
        for ob in B:
            if ob is b or ob['kind']!='cap' or not ob.get('idx'):continue
            ol=[L[i] for i in ob['idx']]
            oy1=max(l['y1'] for l in ol);ox=(min(l['x0'] for l in ol)+max(l['x1'] for l in ol))/2
            if oy1<cy0-15 and (wide or (fx0<=ox<=fx1)):top=max(top,oy1)
        if cy0-top<140:continue
        b['fig']=[int(max(0,fx0)),int(top+6),int(min(W,fx1)),int(cy1+12)]
    for tb in [t for t in TB if not t.get("is_cont")]:
        bx=tb['bbox'];full=(bx[2]-bx[0])>0.6*W;tc=0 if (bx[0]+bx[2])/2<0.5*W else 1
        blk=dict(kind='table',text=tb['id'],y0=bx[1],x0=bx[0],col=tc,bullet=False,idx=[],tid=tb['id'])
        pos=None
        for i,b in enumerate(B):
            if b['y0']>bx[1] and (full or b['col']==tc):pos=i;break
        if pos is None:
            same=[i for i,b in enumerate(B) if full or b['col']==tc]
            pos=(same[-1]+1) if same else len(B)
        B.insert(pos,blk)
    return B,info,L,cm
