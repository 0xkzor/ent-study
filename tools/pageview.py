"""pagetext.py N : built text of printed page N (from its [p. N] marker to the next one) + a smaller photo in the scratchpad"""
import sys,glob,re
from PIL import Image
N=int(sys.argv[1]);out=[]
for f in sorted(glob.glob('book/*/*.md')):
    if '13-book-index' in f.replace('\\','/'): continue
    t=open(f,encoding='utf8').read()
    for m in re.finditer(r'\[p\. %d\]'%N,t):
        rest=t[m.end():];n=re.search(r'\[p\. \d+\]',rest)
        out.append(f.split('\\')[-1]+'\n'+(rest[:n.start()] if n else rest))
    # pages that start mid-file without a marker are inside the previous file part
txt='\n'.join(out)
txt=re.sub(r'!\[[^\]]*\]\([^)]*\)\n','',txt)
print(txt)
im=Image.open(f'pages/p{N:03d}.jpg');im=im.resize((900,int(im.height*900/im.width)))
im.save(sys.argv[2] if len(sys.argv)>2 else f'C:/Users/ppriy/AppData/Local/Temp/claude/s/141855224592/scratchpad/pg.jpg',quality=80)
