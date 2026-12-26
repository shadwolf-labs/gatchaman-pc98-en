"""Contact sheet of the text boxes the automatic player has seen: python -X utf8 tools/boxes.py OUT.png PREFIX [FIRST [COUNT]] [full] (captures/bot/pics; "full" = whole screens)"""
import glob, os, sys, time
from PIL import Image, ImageDraw
full = 'full' in sys.argv; a = [x for x in sys.argv[1:] if x != 'full']; n = int((a[3:] or [48])[0]); k0 = int((a[2:] or [0])[0])
allf = sorted(f for f in glob.glob(f'captures/bot/pics/{a[1]}*.png') if time.time() - os.path.getmtime(f) > 3); f = allf[k0:k0 + n]
W, H, C = (384, 252, 5) if full else (344, 134, 6); s = Image.new('RGB', (C * W, -(-len(f) // C) * H), (120, 0, 120)); d = ImageDraw.Draw(s)
for k, x in enumerate(f):
    im = Image.open(x).convert('RGB'); im = im.resize((380, 238)) if full else im.crop((150, 234, 490, 354)); s.paste(im, (k % C * W, k // C * H + 12)); d.text((k % C * W, k // C * H), os.path.basename(x)[:-4], fill=(255, 255, 255))
s.save(a[0]); print(len(f), 'of', len(allf))
