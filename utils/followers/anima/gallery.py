#!/usr/bin/env python3
"""Gallery of each parsed block's down frame with its (row,col), for naming the blocks by eye."""
import sys
from PIL import Image, ImageDraw
import blocks as B
from frames import frames

gen = int(sys.argv[1]); out = sys.argv[2]
Z = 4; COLS = 10; PER = 60
im = B.load(gen, 2)
bl, left, occ = B.parse(gen, 0.5)
bl = sorted(bl, key=lambda b: (b[1], b[2]))
tw, th = 16 * Z * 2 + 6, 16 * Z + 12
for part in range(0, len(bl), PER):
    ch = bl[part:part + PER]
    rows = (len(ch) + COLS - 1) // COLS
    canvas = Image.new('RGB', (COLS * tw, rows * th), (40, 40, 40)); d = ImageDraw.Draw(canvas)
    for i, (k, r, c) in enumerate(ch):
        x, y = (i % COLS) * tw, (i // COLS) * th
        f = frames(k, r, c)
        for j, key in enumerate(('down', 'left')):
            fr = Image.new('RGBA', (16, 16), (255, 0, 255, 255)); fr.alpha_composite(B.cell(im, *f[key][0]))
            canvas.paste(fr.convert('RGB').resize((16 * Z, 16 * Z), 0), (x + j * 16 * Z, y + 11))
        d.text((x + 1, y), '%d,%d k%d' % (r, c, k), fill=(255, 255, 0))
    canvas.save('%s_%d.png' % (out, part // PER)); print(canvas.size, len(ch))
