"""pair.py P1 P2 : two printed pages side by side, each 600 px wide (multiply coordinates by 1.5 for addfig)"""
import sys
from PIL import Image, ImageDraw
ims=[]
for a in sys.argv[1:3]:
    im=Image.open(f'pages/p{int(a):03d}.jpg');ims.append(im.resize((600,int(im.height*600/im.width))))
h=max(i.height for i in ims);out=Image.new('RGB',(1200,h),'white')
for k,i in enumerate(ims):out.paste(i,(600*k,0))
d=ImageDraw.Draw(out)
for y in range(0,h,50):d.line([(0,y),(8,y)],fill='red');d.line([(600,y),(608,y)],fill='red')
out.save('C:/Users/ppriy/AppData/Local/Temp/claude/s/141855224592/scratchpad/pair.jpg',quality=80)
