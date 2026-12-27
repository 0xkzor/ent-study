# python tools/cols.py PRINTED  -> scratchpad L.jpg / R.jpg (left / right half of the photo, full size)
import sys; sys.path.insert(0, 'tools')
import pagemap
from PIL import Image
n = int(sys.argv[1]); p = [p for p in range(1, 600) if pagemap.printed(p) == n][0]
im = Image.open('raw/jpg/%03d.jpg' % p); w, h = im.size
sp = 'C:/Users/ppriy/AppData/Local/Temp/claude/s/141855224592/scratchpad/'
top, bot = int(h * float(sys.argv[2]) if len(sys.argv) > 2 else 0), int(h * float(sys.argv[3]) if len(sys.argv) > 3 else h)
im.crop((0, top, int(w * .53), bot)).save(sp + 'L.jpg'); im.crop((int(w * .47), top, w, bot)).save(sp + 'R.jpg')
