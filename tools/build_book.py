"""Build book/, images/ (table pictures), pages/ links, indexes. python tools/build_book.py"""
from vscale import vimg
import sys,os,re,json,shutil,cv2,collections;sys.path.insert(0,'tools')
from assemble import *
CHX=CH['chapters']
SEC={s[0]:s for s in CH['sections']}
SECTITLE=[(s[0],s[1],s[2]) for s in CH['sections']]
UNITS=[]
UNITS.append(dict(key='front',num=0,title='Front matter: cover, title page, contents and competency map',first=1,last=14,dir=SECDIR['0'],sec='0'))
secpages={s[2]:s for s in CH['sections']}
for i,c in enumerate(CHX):
    nxt=CHX[i+1][2] if i+1<len(CHX) else 576
    last=nxt-1
    while last in secpages and last>c[2]:last-=1
    if c[0]=='index':continue
    key=f'ch{c[0]:02d}' if isinstance(c[0],int) else ('appendix-'+c[0][3:] if str(c[0]).startswith('app') else 'topic-'+c[0])
    UNITS.append(dict(key=key,num=c[0],title=c[1],first=c[2],last=last,dir=SECDIR[c[3]],sec=c[3]))
for sk,st,sp in CH['sections']:
    UNITS.append(dict(key=f'section-{sk}',num=-1,title=f'Section {sk}: {st} (section title page and chapter list)',first=sp,last=sp,dir=SECDIR[sk],sec=sk))
UNITS.append(dict(key='index',num=-2,title="Index of the book",first=561,last=575,dir=SECDIR['X2'],sec='X2'))
UNITS.append(dict(key='back',num=-3,title='Back cover',first=576,last=576,dir=SECDIR['X2'],sec='X2'))
def isch(u):return isinstance(u['num'],int) and 1<=u['num']<=96
def slug(t,n=48):
    t=re.sub(r'[^a-z0-9]+','-',t.lower()).strip('-');return t[:n].strip('-') or 'part'
def table_picture(tid,tb,outdir,prefix):
    im=vimg(tb['page']);H,W=im.shape[:2];x0,y0,x1,y1=tb['bbox'];p=14
    c=im[max(0,y0-p):min(H,y1+p),max(0,x0-p):min(W,x1+p)]
    if c.shape[1]>1800:c=cv2.resize(c,None,fx=1800/c.shape[1],fy=1800/c.shape[1],interpolation=cv2.INTER_AREA)
    pr=printed(tb['page']);name=f"{prefix}_p{pr:03d}_table{tid.replace('.','-')}.jpg" if pr else f"{prefix}_pdf{tb['page']:03d}_table{tid.replace('.','-')}.jpg"
    os.makedirs(outdir,exist_ok=True);cv2.imwrite(os.path.join(outdir,name),c,[cv2.IMWRITE_JPEG_QUALITY,86]);return name
def fig_picture(page,box,num,outdir,prefix,seen):
    im=vimg(page);H,W=im.shape[:2];x0,y0,x1,y1=box
    c=im[max(0,y0):min(H,y1),max(0,x0):min(W,x1)]
    if c.shape[1]>1500:c=cv2.resize(c,None,fx=1500/c.shape[1],fy=1500/c.shape[1],interpolation=cv2.INTER_AREA)
    pr=printed(page);base=f"{prefix}_p{pr:03d}_fig{num.replace('.','-')}" if pr else f"{prefix}_pdf{page:03d}_fig{num.replace('.','-')}"
    k=seen.get(base,0);seen[base]=k+1;name=base+(chr(97+k) if k else '')+'.jpg'
    os.makedirs(outdir,exist_ok=True);cv2.imwrite(os.path.join(outdir,name),c,[cv2.IMWRITE_JPEG_QUALITY,84]);return name
def build():
    TT=json.load(open('tools/tables.json',encoding='utf8'))
    if os.path.exists('book'):shutil.move('book',f'_old/book.{int(os.path.getmtime("book"))}')
    allfiles=[];manifest={}
    for u in UNITS:
        lines=chapter_md(u['first'],u['last'])
        text='\n\n'.join(lines)
        sd=u['dir'];bdir=f'book/{sd}';idir=f'images/{sd}';os.makedirs(bdir,exist_ok=True)
        prefix=u['key']
        def img(m):
            tid=m[1];nm=table_picture(tid,TT[tid],idir,prefix);return f'../../images/{sd}/{nm}'
        text=re.sub(r'@@IMG:table:([\w.\-]+)@@',img,text)
        def cimg(m):
            tid=m[1];c=TT[tid]['cont'];nm=table_picture(tid+'-cont',dict(page=c['page'],bbox=c['bbox']),idir,prefix);return f'../../images/{sd}/{nm}'
        text=re.sub(r'@@IMG:tablec:([\w.\-]+)@@',cimg,text)
        seen={}
        def fimg(m):
            pg=int(m[1]);box=[int(v) for v in m[2].split(',')];nm=fig_picture(pg,box,m[3],idir,prefix,seen);return f'../../images/{sd}/{nm}'
        text=re.sub(r'@@IMG:fig:(\d+):([\d,]+):([\d.]+)@@',fimg,text)
        paras=text.split('\n\n')
        # split into parts at '## ' headings once a part is big enough
        parts=[[]];size=0;lastmark=None
        for p in paras:
            if p.startswith('## ') and size>14000:
                parts.append([]);size=0
                if lastmark and not p.startswith('[p. '):parts[-1].append(f'[p. {lastmark}]')
            parts[-1].append(p);size+=len(p)
            for mm in re.findall(r'\[p\. ([^\]]+)\]',p):lastmark=mm
        for k,pt in enumerate(parts,1):
            h=next((p[3:] for p in pt if p.startswith('## ')),u['title'])
            fn=f"{prefix}_{k:02d}_{slug(h if k>1 else u['title'])}.md"
            pages=[m for p in pt for m in re.findall(r'^\[p\. ([^\]]+)\]$',p,re.M)]
            hd=f"<!-- Diseases of Ear, Nose and Throat & Head and Neck Surgery (PL Dhingra, Shruti Dhingra), 8th ed. {('Chapter '+str(u['num'])+': ') if isch(u) else ''}{u['title']}. Part {k} of {len(parts)}. Text read from phone-scan pages by program and checked against the page pictures (see CLAUDE_INSTRUCTIONS.md). -->\n\n"
            body=f"# {('Chapter '+str(u['num'])+' ') if isch(u) else ''}{u['title']}\n\n" if k==1 else ''
            open(f'{bdir}/{fn}','w',encoding='utf8',newline='\n').write(hd+body+'\n\n'.join(pt)+'\n')
            heads=[re.sub(r'\*+','',p[3:]) for p in pt if p.startswith('## ')][:8]
            allfiles.append(dict(unit=u['key'],num=u['num'],title=u['title'],dir=sd,file=fn,pages=pages,heads=heads,pdf=(u['first'],u['last']),sec=u['sec']))
    json.dump(allfiles,open('tools/book_files.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
    print(len(allfiles),'files')
if __name__=='__main__':build()
