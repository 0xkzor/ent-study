"""print the lines of a printed page that hold strange words. usage: badlines.py P [P...]"""
import glob,re,json,collections,sys
V=json.load(open('tools/vocab_agree.json',encoding='utf8'));V={k.lower() for k in V}
eye=set()
for f in glob.glob('../ophthalmology-study/book/*/*.md'):eye.update(w.lower() for w in re.findall(r"[A-Za-z]+",open(f,encoding='utf8').read()))
files=[f for f in glob.glob('book/*/*.md') if '13-book' not in f.replace('\\','/') and not f.endswith('index.md')]
allw=collections.Counter()
for f in files:allw.update(w.lower() for w in re.findall(r"[A-Za-z]+",open(f,encoding='utf8').read()))
want={int(x) for x in sys.argv[1:]}
for f in files:
    cur=None
    for ln,l in enumerate(open(f,encoding='utf8').read().split('\n')):
        for m in re.finditer(r"\[p\. (\d+)\]",l):cur=int(m[1])
        if cur not in want or l.startswith(('![','<!--')):continue
        bad=[w for w in re.findall(r"[A-Za-z]{3,}",l) if w.lower() not in V and w.lower() not in eye and allw[w.lower()]<=2] + re.findall(r"\S*[»«€•¢£¥©®§¶¤]\S*",l.replace('<br>•',''))
        if bad:print(f"p{cur} {f.replace(chr(92),'/').split('/')[-1][:26]}:{ln+1} {bad}\n   {l[:600]}")
