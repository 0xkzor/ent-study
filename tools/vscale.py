"""ENT book: photos are 1977 px wide, the tools were written for 2852 px. All word boxes are stored at
scale S (raw/vflat, raw/winocr2), and vimg() gives the photo enlarged by the same S, so every tool works unchanged."""
import cv2
S = 2852 / 1977
def vimg(page):
    im = cv2.imread(f"raw/jpg/{int(page):03d}.jpg")
    return cv2.resize(im, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
