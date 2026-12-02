#!/usr/bin/env python3
"""Render a labelled window of an Anima sheet for naming blocks by eye.
usage: atlasview.py GEN SHEET COL0 ROW0 NCOLS NROWS ZOOM OUT.png"""
import sys
from PIL import Image, ImageDraw
import blocks as B
gen, sheet, c0, r0, nc, nr, Z = map(int, sys.argv[1:8])
im = B.load(gen, sheet)
bg = Image.new('RGBA', im.size, (255, 0, 255, 255)); bg.alpha_composite(im)
crop = bg.crop((c0*16, r0*16, (c0+nc)*16, (r0+nr)*16)).resize((nc*16*Z, nr*16*Z), 0)
cv = Image.new('RGB', (crop.width+26, crop.height+14), (30, 30, 30)); cv.paste(crop.convert('RGB'), (26, 14))
d = ImageDraw.Draw(cv)
for c in range(nc+1):
    if (c0+c) % 4 == 0:
        d.line([(26+c*16*Z, 14), (26+c*16*Z, cv.height)], fill=(255,255,255) if (c0+c) % 8 == 0 else (120,120,120))
    if (c0+c) % 8 == 0: d.text((28+c*16*Z, 1), str(c0+c), fill=(255,255,0))
for r in range(nr+1):
    d.line([(26, 14+r*16*Z), (cv.width, 14+r*16*Z)], fill=(90,90,90))
    if r < nr: d.text((2, 14+r*16*Z+4), str(r0+r), fill=(255,255,0))
cv.save(sys.argv[8])
