#!/usr/bin/env python3
"""Stacked zoomed crops for by-eye checks. usage: groups.py GEN SHEET OUT.png Z r,c,ncols,nrows [...]"""
import sys
from PIL import Image, ImageDraw
import blocks as B
gen, sheet, out, Z = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
im = B.load(gen, sheet)
specs = [tuple(map(int, s.split(','))) for s in sys.argv[5:]]
W = max(nc for _, _, nc, _ in specs) * 16 * Z + 30
H = sum(nr * 16 * Z + 14 for _, _, _, nr in specs)
cv = Image.new('RGB', (W, H), (30, 30, 30)); d = ImageDraw.Draw(cv); y = 0
for r, c, nc, nr in specs:
    crop = Image.new('RGBA', (nc * 16, nr * 16), (255, 0, 255, 255)); crop.alpha_composite(im.crop((c * 16, r * 16, (c + nc) * 16, (r + nr) * 16)))
    cv.paste(crop.convert('RGB').resize((nc * 16 * Z, nr * 16 * Z), 0), (30, y + 14))
    for k in range(nc + 1):
        x = 30 + k * 16 * Z
        d.line([(x, y + 14), (x, y + 14 + nr * 16 * Z)], fill=(255, 255, 255) if (c + k) % 8 == 0 else (80, 80, 80))
        if (c + k) % 4 == 0 and k < nc: d.text((x + 2, y + 1), str(c + k), fill=(255, 255, 0))
    d.text((1, y + 18), 'r%d' % r, fill=(255, 255, 0))
    y += nr * 16 * Z + 14
cv.save(out); print(cv.size)
