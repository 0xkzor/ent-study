# python tools/outline.py PRINTED [top bottom] -> scratchpad O.jpg : the full width of the page, only the chosen height band, 1500 px wide
import sys; sys.path.insert(0, 'tools')
import pagemap
from PIL import Image
n = int(sys.argv[1]); p = [p for p in range(1, 600) if pagemap.printed(p) == n][0]
im = Image.open('raw/jpg/%03d.jpg' % p); w, h = im.size
top = int(h * float(sys.argv[2])) if len(sys.argv) > 2 else int(h * .38); bot = int(h * float(sys.argv[3])) if len(sys.argv) > 3 else int(h * .85)
c = im.crop((0, top, w, bot)); c = c.resize((1500, int(c.height * 1500 / c.width)))
c.save('C:/Users/ppriy/AppData/Local/Temp/claude/s/141855224592/scratchpad/O.jpg')
