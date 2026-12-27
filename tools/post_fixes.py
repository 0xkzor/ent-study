"""Run after build_book.py, before make_docs.py. (1) index: an italic t after a page number was read as 1 (4411 -> 441t). (2) exact replacements in tools/post_fixes.json: [{"file":"part of path","old":..,"new":..}] (old must occur exactly once)."""
import re,glob,json,os,sys
n=0
for f in glob.glob('book/13-book-index/index_*.md'):
    s=open(f,encoding='utf-8').read();o=s
    def r(m):
        return m.group(1)+('t' if int(m.group(2))<=566 else m.group(0)[len(m.group(1)):])
    s=re.sub(r"(?<![\d.])()(?!20[12]\d)(\d{3})1(?![\d])",lambda m:(m.group(2)+'t') if int(m.group(2))<=566 else m.group(0),s)
    if s!=o: n+=len(re.findall(r"(?<![\d.])\d{3}1(?!\d)",o));open(f,'w',encoding='utf-8',newline='').write(s)
print('index t fixes',n)
# scan watermark (a Telegram channel stamp on a few pages) is not book text
wm=0
for f in glob.glob('book/**/*.md',recursive=True):
    t=open(f,encoding='utf-8').read();o=t
    t=re.sub(r"\n[ ]*- (Join for|me @mbbsbookstreasury)[ ]*(?=\n)","",t)
    t=t.replace('Join for me @mbbsbookstreasury','')
    if t!=o:
        t=re.sub(r"\n{3,}","\n\n",t);t=re.sub(r"(?m)^ +$","",t);open(f,'w',encoding='utf-8',newline='').write(t);wm+=1
print('watermark removed in',wm,'files')
eb=0
for f in [f for f in glob.glob('book/*/*.md') if '13-book-index' not in f.replace(chr(92),'/')]:
    t=open(f,encoding='utf-8').read();o=t
    t=re.sub(r"\n\n- ?(?=\n\n)","",t)          # a bullet sign that got separated from its text: an empty bullet is noise
    if t!=o:eb+=len(re.findall(r"\n\n- ?(?=\n\n)",o));open(f,'w',encoding='utf-8',newline='').write(t)
print('empty bullets removed',eb)

for f in [f for f in glob.glob('book/*/*.md') if '13-book-index' not in f.replace(chr(92),'/')]:
    t=open(f,encoding='utf-8').read();o=t
    t=re.sub(r"(?m)^(#{1,4}) ?\| ?",r"\1 ",t);t=re.sub(r"(?m)^(#{1,4}) ?☐ ?",r"\1 ",t)   # the dark heading bar was read as a vertical stroke or a box
    if t!=o:open(f,'w',encoding='utf-8',newline='').write(t)
P='tools/post_fixes.json'
if os.path.exists(P):
    # the book is held in memory while the repairs run (reading every file from disk for every entry was slow)
    _C={f:open(f,encoding='utf-8').read() for f in glob.glob('book/**/*.md',recursive=True)};_D=set()
    def _put(f,t): _C[f]=t;_D.add(f)
    for fx in json.load(open(P,encoding='utf-8')):
        fs=[f for f in _C if fx['file'] in f.replace('\\','/')]
        done=False
        if fx['old'] in fx['new'] and any(fx['new'] in _C[f] for f in fs): continue   # already applied (old text sits inside the new text)
        for f in fs:
            if _C[f].count(fx['old'])==1:
                _put(f,_C[f].replace(fx['old'],fx['new']));done=True;break
        if not done:   # the file may have been renamed by a rebuild: look everywhere for a unique match
            hits=[f for f in _C if _C[f].count(fx['old'])==1]
            if len(hits)==1: _put(hits[0],_C[hits[0]].replace(fx['old'],fx['new']));done=True
        if not done and '- ' in fx['old']:   # the hyphen-join block may already have closed an "X- Y" split that this entry still spells out
            _pat = re.compile(re.escape(fx['old']).replace('\\-\\ ', '(?:-\\ |)'))
            for f in fs:
                if len(_pat.findall(_C[f]))==1:
                    _put(f,_pat.sub(lambda m: fx['new'], _C[f], count=1));done=True;break
        if not done and not fx.get('quiet') and os.environ.get('PF_LAST') and not any(fx['new'][:70].strip() in t and fx['new'][-60:].strip() in t for t in _C.values()):print('NOT APPLIED',fx['file'],fx['old'][:50])
    for f in _D: open(f,'w',encoding='utf-8',newline='').write(_C[f])
# a lone full stop that the scan program cut off a sentence or bullet (the words are in the line before)
for f in [f for f in glob.glob('book/*/*.md') if '13-book-index' not in f.replace(chr(92),'/')]:
    t=open(f,encoding='utf-8').read();o=t
    t=re.sub(r"(?m)^(- )?\.[ ]*\n(\n|$)","",t)
    if t!=o:open(f,'w',encoding='utf-8',newline='').write(t)

# list number 1 read as l ("l. Cleft palate" -> "1. Cleft palate")
for f in [f for f in glob.glob('book/*/*.md') if '13-book-index' not in f.replace(chr(92),'/')]:
    t=open(f,encoding='utf-8').read();o=t
    t=re.sub(r"(?m)^l\. (?=[A-Z])","1. ",t)
    if t!=o:open(f,'w',encoding='utf-8',newline='').write(t)

# the degree sign was read as a 0: "300C" = 30°C, "tilted 300 forward" = 30°. Every case was listed (_build/degree_cands.txt) and checked by hand.
DEG=[(r"\b(\d{1,3})0 ?([CF])\b",r"\1°\2"),(r"\bOOC\b","0°C"),
 (r"turns it 450 to","turns it 45° to"),(r"tilted 600 backwards","tilted 60° backwards"),(r"tilted 300 forward","tilted 30° forward"),
 (r"turned 450\b","turned 45°"),(r"side by 450\.","side by 45°."),(r"a 900 rotation","a 90° rotation"),(r"900-rotation","90°-rotation"),
 (r"bent forward by 200\.","bent forward by 20°."),(r"angle of 15(.)300\.",r"angle of 15\g<1>30°."),(r"more than 300 mak","more than 30° mak"),
 (r"angle of 450 with","angle of 45° with"),(r"angle of 10-150\b","angle of 10–15°"),(r"Septum; 10-150;","Septum; 10–15°;"),
 (r"\(00 or 300,","(0° or 30°,"),(r"endoscopes of 00, 300 and 700 angula","endoscopes of 0°, 30° and 70° angula"),(r"rotation by 900\b","rotation by 90°"),
 (r"angle of 900 in males and 1200 in females","angle of 90° in males and 120° in females"),(r"rotated 1800 laterally","rotated 180° laterally"),
 (r"rotated 900 clockwise","rotated 90° clockwise"),(r"\b(0|30|70)0 endoscope",r"\1° endoscope"),(r"raised by 300 to","raised by 30° to"),
 (r"Labels in the figure: 30°C; 44°C; 300;","Labels in the figure: 30°C; 44°C; 30°;")]
for f in [f for f in glob.glob('book/*/*.md') if '13-book-index' not in f.replace(chr(92),'/')]:
    t=open(f,encoding='utf-8').read();o=t
    for a,b in DEG:t=re.sub(a,b,t)
    if t!=o:open(f,'w',encoding='utf-8',newline='').write(t)

# list number with a dot read as a bullet sign ("4• Cosmetic" -> "4. Cosmetic"); " IS " inside a sentence is "is"
for f in [f for f in glob.glob('book/*/*.md') if '13-book-index' not in f.replace(chr(92),'/')]:
    t=open(f,encoding='utf-8').read();o=t
    t=re.sub(r"(?m)^(\d{1,2})• ",r"\1. ",t);t=re.sub(r"(?<=[a-z,]) IS (?=[a-z])"," is ",t)
    if t!=o:open(f,'w',encoding='utf-8',newline='').write(t)

# single broken words checked by eye in their sentence (2026-12-27)
WORDS={'antimicr0-bials':'antimicrobials','categ0-rize':'categorize','depressi0nS':'depressions','organificati0n':'organification','pr0-ducing':'producing','pre9-nancy':'pregnancy','well-to-d0':'well-to-do','Anti-lgE':'Anti-IgE','brown-iSh':'brownish','conduciBe':'conducive','eXamination':'examination','ofChoking':'of choking','ofT4':'of T4','ofV3':'of V3','pC02':'pCO2','PreoeSOPhageal':'Preoesophageal','staphylOcocci':'staphylococci','streptOCOCCUS':'streptococcus','SUbmUCOUS':'submucous','thyrohYOid':'thyrohyoid','withoUt':'without','microscoPe':'microscope','EncephalocoeleorMeningoencephalocoele':'Encephalocoele or Meningoencephalocoele','Lempert\u2022s':"Lempert's",'Nd\u2022YAG':'Nd:YAG',"Non\u2022Hodgkin's":"Non-Hodgkin's",'po\u00abteroinferior':'posteroinferior','pre\u00abent':'present','sn\u2022elling':'swelling','AlDS':'AIDS','crico-th)T0id':'cricothyroid','V Illth':'VIIIth','more than 300 from the central':'more than 30° from the central','depres-Sion':'depression'}
for f in [f for f in glob.glob('book/*/*.md') if '13-book-index' not in f.replace(chr(92),'/')]:
    t=open(f,encoding='utf-8').read();o=t
    for k,v in WORDS.items(): t=t.replace(k,v)
    if t!=o:open(f,'w',encoding='utf-8',newline='').write(t)

# "The" read as "Tie" (all 8 places checked: none is the word tie)
for f in [f for f in glob.glob('book/*/*.md') if '13-book-index' not in f.replace(chr(92),'/')]:
    t=open(f,encoding='utf-8').read();o=t
    t=re.sub(r"\bTie (?=(nerve|vomer|mass|pack|treatment|basis|fistulous)\b)","The ",t)
    t=t.replace("depres- Sion","depression").replace("\nAN 37 1\n","\n")
    if t!=o:open(f,'w',encoding='utf-8',newline='').write(t)

# The "Th" letters were often read with a quote mark in front: "lhere / 'The -> There / The (only when no closing quote follows soon)
TH={'lhere':'There','lhe':'The','Ihe':'The','Ihis':'This','lhis':'This','Ihey':'They','lhey':'They','Ihere':'There','lhese':'These','Ihese':'These'}
def _th(m):
    w=m.group(2); rest=m.string[m.end():m.end()+160].split('\n')[0]
    if ('"' if m.group(1)=='"' else "'") in rest[:120] and m.group(1)=='"': return m.group(0)
    return TH.get(w,w)
for f in [f for f in glob.glob('book/*/*.md') if '13-book-index' not in f.replace(chr(92),'/')]:
    t=open(f,encoding='utf-8').read();o=t
    t=re.sub(r"""(?:(?<=[.:;] )|(?<=^)|(?<=^\d\. )|(?<=^- ))(["'])(lhere|lhe|Ihe|Ihis|lhis|Ihey|lhey|Ihere|lhese|Ihese|The|There|This|These|They|Those|Thus|Then)\b""",_th,t,flags=re.M)
    t=re.sub(r"\b(?:IO|I0) (?=(mL|mm|cm|days|mg|kg|min|%)\b)","10 ",t)
    t=re.sub(r"\b(lhere|Ihere)\b","There",t)
    t=t.replace('"The external component is called the audio','The external component is called the audio')
    if t!=o:open(f,'w',encoding='utf-8',newline='').write(t)

# a list number that landed inside a broken word ("Sagging of ... oste- 3. itis of bony") goes back to the front of its item
for f in [f for f in glob.glob('book/*/*.md') if '13-book-index' not in f.replace(chr(92),'/')]:
    t=open(f,encoding='utf-8').read();o=t
    t=re.sub(r"(?m)^(?!\d{1,2}\. )([A-Z][^\n]{0,200}?)- (\d{1,2})\. ([a-z])",r"\2. \1\3",t)
    if t!=o:open(f,'w',encoding='utf-8',newline='').write(t)

# a list number printed in the margin landed after the first words of its item ("... providing large 1. surface area") -> front
_LN=re.compile(r"^(?!\d{1,2}\. )([A-Z][^\n|]{3,160}?[a-z,);]) (\d{1,2})\.(?: ([a-z][^\n]*))?$",re.M)
def _ln(m):
    s=m.group(0)
    if s.startswith(('Labels','**')) or 'Chapter' in s[-14:] or len(re.findall(r' \d{1,2}\. ',s+' '))>1: return s
    return f"{m.group(2)}. {m.group(1)}" + (f" {m.group(3)}" if m.group(3) else "")
for f in [f for f in glob.glob('book/*/*.md') if '13-book-index' not in f.replace(chr(92),'/')]:
    t=open(f,encoding='utf-8').read();o=t
    t=_LN.sub(_ln,t)
    t=t.replace("Mucopus may be seen covering the tonsillar region. 4. Cervical lymphadenopathy is commonly seen. This 5. involves jugulodigastric lymph nodes.","4. Mucopus may be seen covering the tonsillar region.\n\n5. Cervical lymphadenopathy is commonly seen. This involves jugulodigastric lymph nodes.")
    t=t.replace("NO2 (Nitrogen citoxtde)","NO2 (Nitrogen dioxide)").replace("squalnous epithelium","squamous epithelium")
    if t!=o:open(f,'w',encoding='utf-8',newline='').write(t)

# a word split at a line end whose second half was read with a capital ("le- Sion", "sur- Vival"):
# joined only when the joined word is found elsewhere in the book
import glob as _g, re as _r, collections as _c
_W = _c.Counter()
_FS = [f for f in _g.glob('book/*/*.md') if '13-book-index' not in f.replace('\\', '/')]
for _f in _FS: _W.update(w.lower() for w in _r.findall(r"[A-Za-z]{4,}", open(_f, encoding='utf-8').read()))
_n = 0
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    def _j(m):
        global _n
        w = (m.group(1) + m.group(2) + m.group(3)).lower()
        if _W[w] >= 1:
            _n += 1; return m.group(1) + m.group(2).lower() + m.group(3)
        return m.group(0)
    _t2 = _r.sub(r"\b([a-z]{2,})- ([A-Z])([a-z]{2,})\b", _j, _t)
    if _t2 != _t: open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('split words with a wrong capital joined:', _n)

# "ofa" / "Ifa" = two words glued by the reader
_n = 0
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    _t2, _k = _r.subn(r"\b(of|If)a\b(?= [a-z(])", r"\1 a", _t)
    if _k: _n += _k; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('glued "of a" / "If a" split:', _n)

# list number read with a comma ("3, General Symptoms" -> "3. General Symptoms"); (Fig, 64.4) -> (Fig. 64.4)
_n = 0
for _f in _FS:
    if 'front_' in _f or 'ch55_01' in _f: continue   # competency map + Epworth scale use "0, Never" on purpose
    _t = open(_f, encoding='utf-8').read()
    _t2, _k = _r.subn(r"(?m)^(\d{1,2}), (?=[A-Z][a-z])", r"\1. ", _t)
    _t2, _k2 = _r.subn(r"\((Figs?), (\d)", r"(\1. \2", _t2)
    _t2 = _t2.replace('dis• orders', 'disorders')
    if _t2 != _t: _n += _k + _k2; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('list numbers / Fig with a comma fixed:', _n)

# CO2 (carbon dioxide / CO2 laser) read as C-zero; "K TP" / "Nd: YAG" split
_n = 0
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    _t2 = _r.sub(r"\bC02\b", "CO2", _t).replace('K TP', 'KTP').replace('Nd: YAG', 'Nd:YAG')
    if _t2 != _t: _n += 1; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('CO2 / KTP / Nd:YAG fixed in files:', _n)
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    _t2 = _r.sub(r"(\d% )02\b", r"\1O2", _t)
    if _t2 != _t: open(_f, 'w', encoding='utf-8', newline='').write(_t2)

# a line-end hyphen left inside a word ("resculptur-ing"): joined when the joined word is used elsewhere in the book
_W2 = _c.Counter()
for _f in _FS: _W2.update(w.lower() for w in _r.findall(r"(?<![-\w])[A-Za-z]{4,}(?![-\w])", open(_f, encoding='utf-8').read()))
_n = 0
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    def _h(m):
        global _n
        a, b = m.group(1).lower(), m.group(2).lower()
        if a in ('anti','non','pre','post','mid','semi','intra','peri','blow','set','sub','co','re') or b in ('out','up','day','in','off','on','end'): return m.group(0)
        if (_W2[a + b] >= 1 and _W2[b] == 0) or b in ('ing','tion','tions','ment','ments','ly','ted','ted','sion','sions','ous','ity','ness','ence','ance','ble','tive','ized','ised'): _n += 1; return m.group(1) + m.group(2)
        return m.group(0)
    _t2 = _r.sub(r"(?<![-\w/])([a-z]{3,})-([a-z]{2,})(?![-\w])", _h, _t)
    if _t2 != _t: open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('line-end hyphens inside words joined:', _n)
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    _t2 = _t.replace('or teeding problems', 'or feeding problems').replace('Neoplasms of Paranasal\n\nSinuses\n\nCompetencies', 'Competencies')
    if _t2 != _t: open(_f, 'w', encoding='utf-8', newline='').write(_t2)

# "I cm" / "I week" = 1 (reader took the digit for a capital I); "(Fig. 44. l)" = 44.1; "Ihree" = Three
_n = 0
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    _t2, _k = _r.subn(r"(?<=[a-z,(] )I (?=(cm|mm|mg|month|week|year|day|hour|min|mL)s?\b)", "1 ", _t)
    _t2 = _r.sub(r"\((Figs?)\. (\d+)\. [lI]\)", r"(\1. \2.1)", _t2)
    _t2 = _r.sub(r'"?\bIhree\b', 'Three', _t2).replace('by Three', 'by three').replace('Labels in the figure: $1..\n', '')
    if _t2 != _t: _n += _k; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('"I cm" -> "1 cm" etc:', _n)
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    _t2 = _r.sub(r"\bT([1-4I])NO\b", lambda m: 'T' + ('1' if m.group(1) == 'I' else m.group(1)) + 'N0', _t)
    if _t2 != _t: open(_f, 'w', encoding='utf-8', newline='').write(_t2)

# "removal Of its" -> "of"; "ofpatients" -> "of patients" (reader joined or capitalised the small word)
_n = 0
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    _t2, _k = _r.subn(r"(?<=[a-z,] )Of(?= [a-z(])", "of", _t)
    _t2, _k2 = _r.subn(r"\bof(the|a|patients|treatment|ear|cases)\b", r"of \1", _t2)
    if _t2 != _t: _n += _k + _k2; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('"Of" / "ofthe" fixed:', _n)

# a line-end hyphen read as "_ " ("tym_ panic") -> joined
_n = 0
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    _t2, _k = _r.subn(r"\b([a-z]+)_ ([a-z]+)\b", r"\1\2", _t)
    if _k: _n += _k; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('"_ " inside words joined:', _n)

# list item "I." followed by "2." = "1."; "'Ihese" -> "These"
_n = 0
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    _t2, _k = _r.subn(r"(?m)^I\. (?=[^\n]*\n\n2\. )", "1. ", _t)
    _t2 = _r.sub(r"['\"]?\bIhese\b", "These", _t2)
    if _t2 != _t: _n += _k; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('"I." list starts -> "1.":', _n)

# "Ihus"/"'Ihus" -> "Thus" (scanner reads T as I before h); "ofnormal" -> "of normal"
_words = set()
for _f in _FS: _words.update(_r.findall(r"[a-z]{3,}", open(_f, encoding='utf-8').read()))
_n = 0
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    _t2, _k1 = _r.subn(r"['\"]?\bIh(?=[a-z]{2})", "Th", _t)
    def _of(m):
        w = m.group(1)
        if w.startswith('f') or w == 'loxacin' or w not in _words: return m.group(0)
        return 'of ' + w
    _t2, _k2 = _r.subn(r"\bof([a-z]{4,})\b", _of, _t2)
    if _t2 != _t: _n += _k1 + _k2; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('"Ih"->"Th" and "ofword" split:', _n)

# side headings: "...diphtheria. Clinical Features" at a paragraph end -> own heading; a bare heading line -> "### "
_H = r"(Clinical Features|Aetiology|Treatment|Diagnosis|Investigations|Pathology|Complications|Management)"
_n = 0
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    _t2, _k1 = _r.subn(r"(?m)([a-z\)]\.) " + _H + r"$", r"\1\n\n### \2", _t)
    _t2, _k2 = _r.subn(r"(?m)(^|\n\n)" + _H + r"(?=\n\n)", r"\1### \2", _t2)
    if _t2 != _t: _n += _k1 + _k2; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('side headings made headings:', _n)

# a "Labels" line with only a scrap (1-4 chars, e.g. "c.", "i..") says nothing: remove it
_n = 0
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    _t2, _k = _r.subn(r"\n\nLabels in the figure: [^\n]{1,4}(?=\n|$)", "", _t)
    if _t2 != _t: _n += _k; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('scrap label lines removed:', _n)

# C/O/W read as capitals mid-sentence: "are Common in" -> "are common in"
_n = 0
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    _t2, _k = _r.subn(r"(?<=[a-z]) (Common|Other|With|From)\b(?= [a-z])", lambda m: ' ' + m.group(1).lower(), _t)
    if _t2 != _t: _n += _k; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('mid-sentence capitals lowered:', _n)

# "Ifthe" -> "If the"
_n = 0
for _f in _FS:
    _t = open(_f, encoding="utf-8").read()
    _t2, _k = _r.subn(r"\bIf(the|it|there|this|they|any|an)\b", r"If \1", _t)
    if _t2 != _t: _n += _k; open(_f, "w", encoding="utf-8", newline="").write(_t2)
if os.environ.get("PF_LAST"): print("If-word split:", _n)

# section heading "Ill. ORBITAL ..." (I and l look alike) -> "## III. ORBITAL ..."
_n = 0
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    _t2, _k = _r.subn(r"(?m)^(?:## )?I[lI1]l\. ([A-Z][A-Z ,/&\-]+?)\]?$", r"## III. \1", _t)
    if _t2 != _t: _n += _k; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('"Ill." headings:', _n)

# "IO g%" -> "10 g%", "may bc the" -> "may be the"
_n = 0
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    _t2, _k1 = _r.subn(r"(?<=[a-z] )IO(?= [a-z%])", "10", _t)
    _t2, _k2 = _r.subn(r"(?<=[a-z] )bc(?= [a-z])", "be", _t2)
    if _t2 != _t: _n += _k1 + _k2; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('"IO"->10, "bc"->be:', _n)

# nuggets appendix: item number read at the END of the first line ("Tone decay, ... change in 132.\n\nauditory ...")
# -> "132. Tone decay, ... change in auditory ..."
_n = 0
for _f in [f for f in _FS if 'appendix-I_' in f.replace('\\', '/')]:
    _t = open(_f, encoding='utf-8').read()
    def _mv(m):
        head, num, rest = m.group(1), m.group(2), m.group(3)
        if head.endswith('-'): return num + '. ' + head[:-1] + rest
        return num + '. ' + head + ' ' + rest
    _t2, _k = _r.subn(r"(?m)^([A-Z][^\n]*?) (\d{1,3})\.\n\n?([a-z(][^\n]*)", _mv, _t)
    if _t2 != _t: _n += _k; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('nugget numbers moved to the front:', _n)

# Appendix II (instruments) is mostly drawings that were not cut out one by one: show each whole page picture
_n = 0
for _f in [f for f in _FS if 'appendix-II_' in f.replace('\\', '/')]:
    _t = open(_f, encoding='utf-8').read()
    def _pp(m):
        n = int(m.group(1))
        if not os.path.exists('pages/p%03d.jpg' % n): return m.group(0)
        return m.group(0) + '\n\n![Page %d picture (instrument drawings)](../../pages/p%03d.jpg)' % (n, n)
    _t2, _k = _r.subn(r"(?m)^\[p\. (\d+)\](?!\n\n!\[Page)", _pp, _t)
    if _t2 != _t: _n += _k; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('Appendix II page pictures linked:', _n)

# hand-typed whole pages (tools/hand/pNNN.md): replace the page's text from its first heading to the next page marker
for _hp, _chap, _start in [(372, 'ch64_01', '## POSTOPERATIVE CARE\n'), (118, 'ch14_03', '**Fig. 14.13 Hemifacial'), (145, 'ch20_01', '[p. 145]\n')]:
    _new = open('tools/hand/p%d.md' % _hp, encoding='utf-8').read().rstrip('\n')
    for _f in [f for f in _FS if _chap in f]:
        _t = open(_f, encoding='utf-8').read()
        _i = _t.find(_start); _j = _t.find('\n\n[p. %d]' % (_hp + 1), _i)
        if _j < 0 and _i >= 0 and _hp == 118: _j = len(_t.rstrip('\n'))  # last page of its chapter file
        if _i < 0 or _j < 0:
            if os.environ.get('PF_LAST'): print('HAND PAGE NOT PLACED', _hp)
            continue
        if _t[_i:_j] != _new:
            open(_f, 'w', encoding='utf-8', newline='').write(_t[:_i] + _new + _t[_j:])

# a caption with no cut-out picture: point to the whole page picture (the page the caption sits on)
_n = 0
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    _have = set(_r.findall(r'!\[FIGURE ([\d.]+)\]', _t))
    _out = []; _pg = None; _ch = False
    for _para in _t.split('\n\n'):
        _m = _r.findall(r'\[p\. (\d+)\]', _para)
        _c = _r.match(r'\*\*Fig\. ?(\d+\.\d+)', _para)
        if _c and _c.group(1) not in _have and _pg and os.path.exists('pages/p%03d.jpg' % _pg) and '(no picture cut out' not in _para:
            _para = _para + '\n\n*(no picture cut out for this figure: see the page picture [pages/p%03d.jpg](../../pages/p%03d.jpg))*' % (_pg, _pg)
            _ch = True; _n += 1
        if _m: _pg = int(_m[-1])
        _out.append(_para)
    if _ch: open(_f, 'w', encoding='utf-8', newline='').write('\n\n'.join(_out))
if os.environ.get('PF_LAST'): print('captions pointed to page pictures:', _n)

# "primar- ily" (split word with a space after the hyphen) -> "primarily" when the joined word is in the book
_vl = set()
for _f in _FS: _vl.update(w.lower() for w in _r.findall(r"[A-Za-z]{3,}", open(_f, encoding='utf-8').read()))
_n = 0
for _f in _FS:
    _t = open(_f, encoding='utf-8').read()
    def _hj(m):
        a, b = m.group(1), m.group(2)
        if len(a) < 2 or (a + b).lower() not in _vl: return m.group(0)
        return a + b
    _t2, _k = _r.subn(r"\b([A-Za-z]+)- ([a-z]+)\b", _hj, _t)
    _t2 = _t2.replace('two- dimensional', 'two-dimensional').replace('second- stage', 'second-stage')
    if _t2 != _t: _n += _k; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
if os.environ.get('PF_LAST'): print('"primar- ily" joins:', _n)

# nuggets appendix (pp. 545-550) typed again by hand from the page pictures: replaces everything from [p. 545] to the end
for _f in [f for f in _FS if 'appendix-I_' in f.replace('\\', '/')]:
    _new = open('tools/hand/appendix-I.md', encoding='utf-8').read().rstrip('\n') + '\n'
    _t = open(_f, encoding='utf-8').read(); _i = _t.find('[p. 545]')
    if _i < 0:
        if os.environ.get('PF_LAST'): print('HAND PAGE NOT PLACED appendix-I')
        continue
    if _t[_i:] != _new: open(_f, 'w', encoding='utf-8', newline='').write(_t[:_i] + _new)

# roman numerals read with a small L: "Vlth" -> "VIth", "CN Xl" -> "CN XI"
if os.environ.get('PF_LAST'):
    _n = 0
    for _f in _FS:
        _t = open(_f, encoding='utf-8').read()
        _t2, _k = _r.subn(r'\bVlth\b', 'VIth', _t); _t2, _k2 = _r.subn(r'\bXl\b', 'XI', _t2)
        if _t2 != _t: _n += _k + _k2; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
    if os.environ.get('PF_LAST'): print('Vlth / Xl fixed:', _n)

# "Ménière" is printed with the accent on the first e and a grave on the second; the readers gave "Méniére"
if os.environ.get('PF_LAST'):
    _n = 0
    for _f in _FS:
        _t = open(_f, encoding='utf-8').read()
        _t2 = _t.replace('Méniére', 'Ménière').replace('Méniöre', 'Ménière').replace('Mé-niére', 'Ménière')
        if _t2 != _t: _n += 1; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
    if os.environ.get('PF_LAST'): print('Meniere spelling fixed in files:', _n)

# page running heads that were read as headings ("DISEASES OF NOSE AND PARANASAL SINUSES" etc.): delete those lines
if os.environ.get('PF_LAST'):
    _RH = {'## SECT!ON I - DISEASES OF', '## DISEASES OF EAR', '## I ION I — DISEASES OF EAR', '## DISEASES OF NOSE AND PARANASAL SINUSES',
           '## AND PARANASAL SINUSES', '## NOSE AND PARANASAL SINUSES', '## 488 SECT!ON -', '## II — INSTRUMENTS'}
    _n = 0
    for _f in _FS:
        if '00-front-matter' in _f.replace('\\', '/') or 'back_' in _f: continue
        _t = open(_f, encoding='utf-8').read()
        _ls = _t.split('\n'); _o = [l for l in _ls if l.strip() not in _RH]
        if len(_o) != len(_ls):
            _n += len(_ls) - len(_o); _t2 = _r.sub(r'\n{3,}', '\n\n', '\n'.join(_o)); open(_f, 'w', encoding='utf-8', newline='').write(_t2)
    if os.environ.get('PF_LAST'): print('running-head headings removed:', _n)

# number ranges: the readers gave an em dash ("40—60"), the book prints an en dash ("40–60")
if os.environ.get('PF_LAST'):
    _n = 0
    for _f in _FS:
        _t = open(_f, encoding='utf-8').read()
        _t2, _k = _r.subn(r'(?<=\d)—(?=\d)', '–', _t)
        if _t2 != _t: _n += _k; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
    if os.environ.get('PF_LAST'): print('em dash in number ranges -> en dash:', _n)

# word-internal end-of-line hyphens still left (checked one by one against the photos / book vocabulary)
if os.environ.get('PF_LAST'):
    _HJ = json.load(open('tools/hyphen_joins.json', encoding='utf-8'))
    _n = 0
    for _f in _FS:
        _t = open(_f, encoding='utf-8').read(); _t2 = _t
        for _a, _b in _HJ: _t2 = _t2.replace(_a, _b)
        if _t2 != _t: _n += 1; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
    if os.environ.get('PF_LAST'): print('hyphen list joined in files:', _n)


# section title pages: the "SECTION OUTLINE" lists (two or three columns read in a jumble) typed again by hand from the photos
_SO = json.load(open('tools/hand/section_outlines.json', encoding='utf-8'))
for _key, _v in _SO.items():
    for _f in [f for f in _FS if '/' + _key in f.replace('\\', '/')]:
        _t = open(_f, encoding='utf-8').read(); _m = '[p. %d]\n\n' % _v['page']; _i = _t.find(_m)
        if _i < 0:
            if os.environ.get('PF_LAST'): print('HAND PAGE NOT PLACED section', _key)
            continue
        _new = _t[:_i + len(_m)] + _v['text']
        if _new != _t: open(_f, 'w', encoding='utf-8', newline='').write(_new)

# the book's own subject index (pp. 567-581) typed again by hand from the page pictures (tools/hand/index/NNN.md)
_NOTE = ('*(added: this index was typed again by hand from the page pictures. The printed index itself is wrong for the two appendices: '
         'it gives pp. 522-527 for the "Memorable Nuggets", which are really printed on pp. 545-550, and pp. 528-543 for the instruments, '
         'which are really on pp. 551-566. For those entries add 23 to the page. The numbers are kept as printed.)*')
_IX = {'index_01': range(567, 572), 'index_02': range(572, 582)}
for _key, _rng in _IX.items():
    for _f in glob.glob('book/13-book-index/' + _key + '*.md'):
        _t = open(_f, encoding='utf-8').read(); _i = _t.find('[p. ')
        if _i < 0:
            if os.environ.get('PF_LAST'): print('HAND PAGE NOT PLACED', _key)
            continue
        _new = _t[:_i] + _NOTE + '\n\n' + '\n\n'.join(open('tools/hand/index/%d.md' % p, encoding='utf-8').read().strip() for p in _rng) + '\n'
        _new = _new.replace(_NOTE + '\n\n' + _NOTE, _NOTE)
        if _new != _t: open(_f, 'w', encoding='utf-8', newline='').write(_new)

# the Greek beta was read as a German sharp s ("ß-haemolytic")
if os.environ.get('PF_LAST'):
    _n = 0
    for _f in _FS:
        _t = open(_f, encoding='utf-8').read(); _t2 = _r.sub(r'(?<![A-Za-z])ß', 'β', _t)
        if _t2 != _t: _n += 1; open(_f, 'w', encoding='utf-8', newline='').write(_t2)
    print('sharp s -> beta in files:', _n)
