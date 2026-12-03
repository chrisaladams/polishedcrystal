#!/usr/bin/env python3
"""Private review aid: a slot of the sheet beside the tracked walking sprites of candidate species.
usage: cmpslot.py OUT.png GEN ROW COL name [name ...]"""
import os, sys
from PIL import Image, ImageDraw
import blocks as B
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PAL = {0: (0, 0, 0), 85: (90, 90, 160), 170: (190, 190, 240), 255: (70, 70, 90)}
Z = 4
out, gen, r, c = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
im = B.load(gen, 2); bg = Image.new('RGBA', im.size, (70, 70, 90, 255)); bg.alpha_composite(im)
t = bg.crop((c * 16, r * 16, c * 16 + 128, r * 16 + 32)).resize((128 * Z, 32 * Z), 0).convert('RGB')
cv = Image.new('RGB', (128 * Z, 32 * Z + (16 * Z + 14)), (20, 20, 20)); cv.paste(t, (0, 0)); d = ImageDraw.Draw(cv)
x = 0
for n in sys.argv[5:]:
    p = os.path.join(ROOT, 'gfx/followers/%s.png' % n)
    g = Image.open(p).convert('L')
    for k in (0, 2, 4):
        f = g.crop((0, 16 * k, 16, 16 * k + 16)); tt = Image.new('RGB', (16, 16)); tt.putdata([PAL.get(v, (128, 128, 128)) for v in f.getdata()])
        cv.paste(tt.resize((16 * Z, 16 * Z), 0), (x + k // 2 * 16 * Z, 32 * Z + 12))
    d.text((x, 32 * Z), n, fill=(255, 255, 0)); x += 3 * 16 * Z + 8
cv.save(out)
