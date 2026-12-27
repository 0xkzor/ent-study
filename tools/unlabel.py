"""Book text that the figure finder swallowed into a 'Labels in the figure:' line is moved back out as a
normal paragraph right after it. Labels = short bits; body text = runs of long bits / bits broken at a hyphen.
Log: _build/unlabel.log"""
import glob, re

def words(s): return len(s.split())

def is_body(s): return words(s) >= 5 or (s.endswith('-') and words(s) >= 3)

def join(parts):
    out = ''
    for p in parts:
        p = p.strip()
        if not p: continue
        if re.match(r'^(\d{1,2}|[ivx]{1,4}|[a-h])[.)] ', p) or re.match(r'^\([a-z0-9]{1,4}\) ', p):
            out = out.rstrip() + '\n\n' + p
            continue
        if out.endswith('-') and not out.endswith(' -'):
            if p[:1].islower(): out = out[:-1] + p
            else: out = out + p
        else:
            out = (out + ' ' + p) if out else p
    return out.strip()

DIAGRAM = ('Release of cytokines and recruitment', 'Tonsillar branches of ascending', '• Lever ratio', 'Minimal loss (15', 'Tumour necrosis factor. Helps', 'Stasis of secretion in sinuses', 'Radiofrequency energy passed')
log = []; skipped = []
for f in sorted(glob.glob('book/*/*.md')):
    if '13-book-index' in f.replace('\\', '/'): continue
    L = open(f, encoding='utf-8').read().split('\n'); ch = False
    for k, line in enumerate(L):
        if not line.startswith('Labels in the figure: '): continue
        body = line[len('Labels in the figure: '):]
        if body.endswith('.'): body = body[:-1]
        segs = [s.strip() for s in body.split('; ')]
        start = None
        for i, s in enumerate(segs):
            if not is_body(s): continue
            rest = segs[i:]
            if sum(is_body(x) for x in rest) >= max(2, 0.5 * len(rest)): start = i; break
        if start is None: continue
        keep, move = segs[:start], segs[start:]
        # checked by eye 2026-12-27: these are text inside a drawing (flowchart / diagram), not book text
        if any(move[0].startswith(d) for d in DIAGRAM):
            skipped.append(f"{f}:{k+1} " + '; '.join(move)[:120]); continue
        text = join(move)
        if text and text[-1] not in '.:;?!)': text += '.'
        new = ('Labels in the figure: ' + '; '.join(keep) + '.\n\n' if keep else '') + text
        L[k] = new; ch = True
        log.append(f"{f.split(chr(92))[-1].split('/')[-1]}:{k+1} kept {len(keep)} moved {len(move)}")
    if ch: open(f, 'w', encoding='utf-8', newline='').write('\n'.join(L))
open('_build/unlabel.log', 'w', encoding='utf-8').write('\n'.join(log) + '\n\nLEFT AS LABELS (diagram text):\n' + '\n'.join(skipped))
print('left as labels:', len(skipped))
print('unlabel:', len(log), 'label lines with book text moved out')

# an empty caption whose words were filed as the last label ("...; Antral puncture..") gets them back
n2 = 0
for f in sorted(glob.glob('book/*/*.md')):
    if '13-book-index' in f.replace('\\', '/'): continue
    t = open(f, encoding='utf-8').read()
    def mv(m):
        global n2
        segs = m.group(2).split('; ')
        if len(segs) < 2 or not segs[-1].endswith('..'): return m.group(0)
        n2 += 1
        cap = segs[-1][:-1]
        return f"**Fig. {m.group(1)} {cap}**\n\nLabels in the figure: " + '; '.join(segs[:-1]) + '.'
    t2 = re.sub(r'^\*\*Fig\. (\d+\.\d+)\*\*\n\nLabels in the figure: (.*)$', mv, t, flags=re.M)
    if t2 != t: open(f, 'w', encoding='utf-8', newline='').write(t2)
print('captions taken back from labels:', n2)

# part 3: a sentence cut by a figure, whose end was filed as the FIRST labels ("...is"  ->  "Labels: segmental; therefore ...")
SKIPP = ('<br>', '|')
n3 = []
def body_line(s):
    return s and not (s.startswith('![') or s.startswith('**Fig') or s.startswith('Labels in') or s.startswith('*(') or s.startswith('#') or s.startswith('[p.'))
for f in sorted(glob.glob('book/*/*.md')):
    if '13-book-index' in f.replace('\\', '/'): continue
    L = open(f, encoding='utf-8').read().split('\n'); ch = False
    for k, line in enumerate(L):
        if not line.startswith('Labels in the figure: '): continue
        j = k - 1
        while j >= 0 and (L[j] == '' or L[j].startswith('![') or L[j].startswith('**Fig') or L[j].startswith('Labels in') or L[j].startswith('*(')): j -= 1
        if j < 0 or not body_line(L[j]): continue
        prev = L[j].rstrip()
        if any(x in prev for x in SKIPP) or re.search(r'[.:?!)\]*]$', prev): continue
        segs = line[len('Labels in the figure: '):].split('; ')
        s0 = segs[0]
        if not (re.match(r'[a-z][a-z]{3}', s0) or s0.startswith('(Fig')): continue
        take = []
        for i, s in enumerate(segs[:12]):
            take.append(s)
            if re.search(r'[.]$', s):
                nxt = segs[i + 1] if i + 1 < len(segs) else ''
                if not (re.match(r'[a-z]', nxt) and len(nxt) >= 25): break
        else:
            if len(take) == len(segs[:12]) and not re.search(r'[.]$', take[-1]): continue
        text = prev
        for s in take:
            if text.endswith('-') and re.match(r'[a-z]', s): text = text[:-1] + s
            else: text += ' ' + s
        text = re.sub(r'\.\.$', '.', text)
        rest = segs[len(take):]
        L[j] = text
        L[k] = ('Labels in the figure: ' + '; '.join(rest)) if rest and ''.join(rest).strip(' .') else ''
        ch = True
        n3.append(f"{f.replace(chr(92), '/').split('/')[-1]}:{j+1} +[{' | '.join(take)[:90]}]")
    if ch:
        t = re.sub(r'\n{3,}', '\n\n', '\n'.join(L))
        open(f, 'w', encoding='utf-8', newline='').write(t)
open('_build/unlabel.log', 'a', encoding='utf-8').write('\n\nSENTENCE ENDS TAKEN BACK FROM THE FIRST LABELS:\n' + '\n'.join(n3) + '\n')
print('sentence ends taken back from labels:', len(n3))
