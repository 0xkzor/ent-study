"""addfig.py PRINTED FIG x0 y0 x1 y1 "caption"   (box in the 900-px-wide page view from pageview.py)
Crops the figure from the scan, saves images/<section>/chNN_pPPP_figN-N.jpg and adds a post_fixes entry that
puts the picture + caption after the paragraph that names it (else right after the [p. PPP] marker)."""
import sys,glob,json,re,os
sys.path.insert(0,'tools');import pagemap
from PIL import Image
pr,fig=int(sys.argv[1]),sys.argv[2];x0,y0,x1,y1=map(float,sys.argv[3:7]);cap=sys.argv[7]
pdf=[p for p in range(1,600) if pagemap.printed(p)==pr][0]
im=Image.open(f'raw/jpg/{pdf:03d}.jpg') if os.path.exists(f'raw/jpg/{pdf:03d}.jpg') else Image.open(f'raw/jpg/{pdf}.jpg')
W=im.size[0]/900;c=im.crop((int(x0*W),int(y0*W),int(x1*W),int(y1*W)))
if c.size[0]>1200:c=c.resize((1200,int(1200*c.size[1]/c.size[0])))
ch=fig.split('.')[0]
# the book file that holds the reference / the page marker
files=[f for f in glob.glob('book/*/*.md') if '13-book-index' not in f.replace('\\','/')]
ref=re.compile(r'\(Figs?\.? [^)]*\b'+re.escape(fig)+r'\b')
cand=[]
for f in files:
    t=open(f,encoding='utf8').read()
    for L in t.split('\n'):
        if ref.search(L) and not L.startswith(('**Fig','![','Labels')):cand.append((f,L))
mk=[f for f in files if f'[p. {pr}]' in open(f,encoding='utf8').read()]
if cand:
    f,L=cand[0];old=L
else:
    f=mk[0];old=f'[p. {pr}]'
sec=f.replace('\\','/').split('/')[1];nm=f'ch{int(ch):02d}_p{pr:03d}_fig{fig.replace(".","-")}.jpg' if ch.isdigit() else f'p{pr:03d}_fig{fig}.jpg'
os.makedirs(f'images/{sec}',exist_ok=True);c.save(f'images/{sec}/{nm}',quality=85)
t=open(f,encoding='utf8').read()
if t.count(old)!=1:print('ANCHOR NOT UNIQUE',f,old[:60]);sys.exit(1)
new=old+f'\n\n![FIGURE {fig}](../../images/{sec}/{nm})\n\n**Fig. {fig} {cap}**'
open(f,'w',encoding='utf8',newline='').write(t.replace(old,new))
P='tools/post_fixes.json';J=json.load(open(P,encoding='utf8'));fp=os.path.basename(f)[:-3]
J.append(dict(file=fp,old=old,new=new));json.dump(J,open(P,'w',encoding='utf8'),ensure_ascii=False,indent=0)
print('added',fig,'->',fp,'| anchor:',old[:70].replace('\n',' '),'| size',c.size)
c.thumbnail((400,400));c.save('C:/Users/ppriy/AppData/Local/Temp/claude/s/141855224592/scratchpad/c.jpg')
