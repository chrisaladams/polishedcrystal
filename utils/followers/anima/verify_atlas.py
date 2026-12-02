#!/usr/bin/env python3
"""Side-by-side check of atlas entries: existing follower frames (grey) next to the Anima frames.
usage: verify_atlas.py OUT.png   (reads atlas.json; needs the private art)"""
import json, os, sys
from PIL import Image, ImageDraw
import blocks as B
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
atlas = json.load(open(os.path.join(HERE, 'atlas.json')))
Z = 3
names = sorted(atlas)
ims = {1: B.load(1, 2), 2: B.load(2, 2)}
cols = 3; cw = 9 * 16 * Z + 20; ch = 32 * Z + 14
rows = (len(names) + cols - 1) // cols
cv = Image.new('RGB', (cols * cw, rows * ch), (40, 40, 40)); d = ImageDraw.Draw(cv)
for i, n in enumerate(names):
    e = atlas[n]; x, y = (i % cols) * cw, (i // cols) * ch
    p = os.path.join(ROOT, 'gfx/followers/%s.png' % n)
    if os.path.exists(p):
        g = Image.open(p).convert('L')
        for k, fi in enumerate((0, 2, 4)):
            f = g.crop((0, 16 * fi, 16, 16 * fi + 16))
            a = f.point(lambda v: 0 if v == 255 else 255)
            t = Image.new('RGBA', (16, 16), (200, 200, 255, 255)); t.alpha_composite(Image.merge('RGBA', (f, f, f, a)))
            cv.paste(t.convert('RGB').resize((16 * Z, 16 * Z), 0), (x + k * 16 * Z, y + 12))
    xx = x + 3 * 16 * Z + 10
    for dname in ('down', 'up', 'left'):
        fr = e['dirs'][dname]
        if not fr: continue
        r, c, w, h = fr[0]
        t = Image.new('RGBA', (16 * w, 16 * h), (255, 0, 255, 255))
        t.alpha_composite(ims[e['gen']].crop((c * 16, r * 16, (c + w) * 16, (r + h) * 16)))
        cv.paste(t.convert('RGB').resize((16 * w * Z, 16 * h * Z), 0), (xx, y + 12)); xx += 16 * w * Z + 4
    d.text((x + 2, y), '%s %s' % (n, e['confidence']), fill=(255, 255, 0))
cv.save(sys.argv[1]); print(cv.size)
