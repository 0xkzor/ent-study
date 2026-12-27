"""add exact replacements to tools/post_fixes.json. stdin: blocks 'FILEPART\n<<<\nold\n===\nnew\n>>>' ; checks old occurs once in the CURRENT built book."""
import sys,json,glob,re
P='tools/post_fixes.json';L=json.load(open(P,encoding='utf8'))
src=sys.stdin.read()
ok=0
for m in re.finditer(r"(?ms)^@ (\S+)\n<<<\n(.*?)\n===\n?(.*?)\n?>>>",src):
    fp,old,new=m[1],m[2],m[3]
    fs=[f for f in glob.glob('book/**/*.md',recursive=True) if fp in f.replace('\\','/')]
    cnt=sum(open(f,encoding='utf8').read().count(old) for f in fs)
    if cnt!=1:print('SKIP (found',cnt,')',fp,old[:60]);continue
    for f in fs:
        s=open(f,encoding='utf8').read()
        if s.count(old)==1:open(f,'w',encoding='utf8',newline='').write(s.replace(old,new))
    L.append(dict(file=fp,old=old,new=new));ok+=1
json.dump(L,open(P,'w',encoding='utf8'),ensure_ascii=False,indent=0);print(ok,'added; total',len(L))
