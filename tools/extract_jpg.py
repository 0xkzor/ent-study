# Save the original JPEG of every PDF page to raw/jpg/NNN.jpg (no re-render). Resumable.
import pymupdf, os, sys
src = sys.argv[1]
d = pymupdf.open(src)
os.makedirs('raw/jpg', exist_ok=True)
for i in range(len(d)):
    out = f'raw/jpg/{i+1:03d}.jpg'
    if os.path.exists(out): continue
    imgs = d[i].get_images(full=True)
    if len(imgs) != 1: print('page', i+1, 'has', len(imgs), 'images')
    info = d.extract_image(imgs[0][0])
    open(out + '.tmp', 'wb').write(info['image']); os.replace(out + '.tmp', out)
print('done', len(d))
