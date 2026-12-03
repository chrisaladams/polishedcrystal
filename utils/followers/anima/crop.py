#!/usr/bin/env python3
"""Private review aid: crop a block of a sheet with a cell grid. usage: crop.py OUT.png GEN ROW COL ROWS COLS [ZOOM]"""
import sys
from PIL import Image, ImageDraw
import blocks as B
out, gen, r, c, nr, nc = sys.argv[1], int(sys.argv[2]), *map(int, sys.argv[3:7])
Z = int(sys.argv[7]) if len(sys.argv) > 7 else 4
im = B.load(gen, 2); bg = Image.new('RGBA', im.size, (70, 70, 90, 255)); bg.alpha_composite(im)
t = bg.crop((c * 16, r * 16, (c + nc) * 16, (r + nr) * 16)).resize((nc * 16 * Z, nr * 16 * Z), 0).convert('RGB')
d = ImageDraw.Draw(t)
for i in range(nc + 1):
    d.line([(i * 16 * Z, 0), (i * 16 * Z, nr * 16 * Z)], fill=(200, 60, 60) if (c + i) % 8 == 0 else (60, 60, 90))
    if i < nc and (c + i) % 4 == 0: d.text((i * 16 * Z + 2, 2), str(c + i), fill=(255, 255, 0))
for j in range(nr + 1):
    d.line([(0, j * 16 * Z), (nc * 16 * Z, j * 16 * Z)], fill=(60, 60, 90))
    if j < nr: d.text((2, j * 16 * Z + 2), str(r + j), fill=(0, 255, 255))
t.save(out)
