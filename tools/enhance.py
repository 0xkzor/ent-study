# Reader 2 input: grey, 1.5x, sharpened copy of every photo -> raw/enh/NNN.jpg. Reader 2 = Windows OCR on these.
import cv2,os
os.makedirs('raw/enh',exist_ok=True)
for f in sorted(os.listdir('raw/jpg')):
    o='raw/enh/'+f
    if os.path.exists(o):continue
    im=cv2.imread('raw/jpg/'+f,cv2.IMREAD_GRAYSCALE);im=cv2.resize(im,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC)
    b=cv2.GaussianBlur(im,(0,0),2);im=cv2.addWeighted(im,1.6,b,-0.6,0);cv2.imwrite(o,im,[cv2.IMWRITE_JPEG_QUALITY,95])
print('enh done')
