#!/usr/bin/env python3
"""Side-by-side of the tracked walking sprite (left) and the private overlay sprite (right) for every converted
species, frames down/up/left (private art: keep the output out of the repository).
usage: verify_regular.py OUTPREFIX [per_sheet]"""
import os, sys, json
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
atlas = json.load(open(os.path.join(HERE, 'atlas_native.json')))['regular']
ONLY = set(os.environ['ONLY'].split(',')) if os.environ.get('ONLY') else None
Z = 3; per = int(sys.argv[2]) if len(sys.argv) > 2 else 40; COLS = 4
PAL = {0: (0, 0, 0), 85: (90, 90, 160), 170: (190, 190, 240), 255: (255, 0, 255)}


def frames(p):
    g = Image.open(p).convert('L'); out = []
    for k in (0, 2, 4):
        f = g.crop((0, 16 * k, 16, 16 * k + 16)); t = Image.new('RGB', (16, 16))
        t.putdata([PAL.get(v, (128, 128, 128)) for v in f.getdata()]); out.append(t.resize((16 * Z, 16 * Z), 0))
    return out


cw, th = 6 * 16 * Z + 30, 16 * Z + 14
names = sorted(n for n in atlas if (ONLY is None or n in ONLY))
for part in range(0, len(names), per):
    ch = names[part:part + per]; rows = (len(ch) + COLS - 1) // COLS
    cv = Image.new('RGB', (COLS * cw, rows * th), (40, 40, 40)); d = ImageDraw.Draw(cv)
    for i, n in enumerate(ch):
        x, y = (i % COLS) * cw, (i // COLS) * th
        for j, f in enumerate(frames(os.path.join(ROOT, 'gfx/followers/%s.png' % n))): cv.paste(f, (x + j * 16 * Z, y + 12))
        for j, f in enumerate(frames(os.path.join(ROOT, 'gfx/followers_private/%s.png' % n))): cv.paste(f, (x + 3 * 16 * Z + 10 + j * 16 * Z, y + 12))
        d.text((x + 1, y), '%s g%s %s@%d,%d' % (n, atlas[n]['gen'], atlas[n]['kind'], atlas[n]['row'], atlas[n]['col']), fill=(255, 255, 0))
    cv.save('%s_%d.png' % (sys.argv[1], part // per)); print(cv.size, len(ch))
