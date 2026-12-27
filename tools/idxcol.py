# python tools/idxcol.py PRINTED COL(1-3) HALF(1-2) -> scratchpad I.jpg : half of one column of an index page, full resolution
import sys; sys.path.insert(0, 'tools')
import pagemap
from PIL import Image
n, c, hf = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); p = [p for p in range(1, 600) if pagemap.printed(p) == n][0]
im = Image.open('raw/jpg/%03d.jpg' % p); w, h = im.size
xs = [(0.07, 0.385), (0.345, 0.655), (0.625, 0.95)][c - 1]
ys = [(0.17 if n == 567 else 0.07, 0.55 if n != 567 else 0.60), (0.50 if n != 567 else 0.55, 0.93)][hf - 1]
im.crop((int(w * xs[0]), int(h * ys[0]), int(w * xs[1]), int(h * ys[1]))).save('C:/Users/ppriy/AppData/Local/Temp/claude/s/141855224592/scratchpad/I.jpg')
