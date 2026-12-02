#!/usr/bin/env python3
"""Render native-size frames of atlas entries side by side on a 16 px tile grid (private art; output stays out of the repo).
usage: compare_native.py OUT.png NAME [NAME...]"""
import json, os, sys
from PIL import Image, ImageDraw
import blocks as B
HERE = os.path.dirname(os.path.abspath(__file__))
atlas = json.load(open(os.path.join(HERE, 'atlas.json')))
Z = 4
names = sys.argv[2:]
cw = 16 * 11 * Z // 2
cv = Image.new('RGB', (len(names) * 150 * Z // 2 + 10, 110 * Z), (120, 200, 90)); d = ImageDraw.Draw(cv)
x = 5
for n in names:
    e = atlas[n]; ims = B.load(e['gen'], 2)
    xx = x
    for dname in ('down', 'up', 'left'):
        fr = e['dirs'][dname]
        r, c, w, h = fr[0]
        t = ims.crop((c * 16, r * 16, (c + w) * 16, (r + h) * 16))
        y0 = 70 * Z - h * 16 * Z   # feet on a common line: the logical tile is the bottom 16x16
        cv.paste(t.resize((w * 16 * Z, h * 16 * Z), 0), (xx, y0), t.resize((w * 16 * Z, h * 16 * Z), 0))
        d.rectangle([xx, 70 * Z - 16 * Z, xx + 16 * Z - 1, 70 * Z - 1], outline=(255, 255, 255))   # the logical 16x16 cell
        xx += max(w, 1) * 16 * Z + 8
    d.text((x, 4), n, fill=(0, 0, 0))
    x = xx + 12
cv.crop((0, 0, x, 75 * Z)).save(sys.argv[1]); print(x)
