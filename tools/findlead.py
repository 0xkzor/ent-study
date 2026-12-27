import os,re,sys
for root,_,fs in os.walk('book'):
  for fn in fs:
    if not fn.endswith('.md'): continue
    L=open(os.path.join(root,fn),encoding='utf8').read().split('\n')
    for i,l in enumerate(L):
      if not l.startswith('Labels in the figure: '): continue
      # find previous body paragraph before figure/caption
      j=i-1
      while j>=0 and (L[j]=='' or L[j].startswith('![') or L[j].startswith('**Fig') or L[j].startswith('Labels in') or L[j].startswith('*(')): j-=1
      prev=L[j] if j>=0 else ''
      if not prev or prev.startswith('#') or prev.startswith('[p.') : continue
      if re.search(r'[.:?!)\]*]$',prev.strip()): continue
      first=l[22:].split('; ')[0]
      print(fn,i+1,'| PREV:',prev[-60:],'| FIRST:',first[:70])
