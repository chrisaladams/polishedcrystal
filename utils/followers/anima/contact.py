#!/usr/bin/env python3
"""Contact sheets of proposed slot->species assignments for by-eye checking (private art; keep the output out of the repo).
usage: contact.py GEN PROPOSAL.json OUTPREFIX"""
import json, os, sys
from PIL import Image, ImageDraw
import blocks as B
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
gen = int(sys.argv[1]); props = json.load(open(sys.argv[2])); out = sys.argv[3]
im = B.load(gen, 2); Z = 3; PER = 36; COLS = 4
tw, th = 4 * 16 * Z + 16 * Z + 20, 2 * 16 * Z + 14
for part in range(0, len(props), PER):
    ch = props[part:part + PER]; rows = (len(ch) + COLS - 1) // COLS
    cv = Image.new('RGB', (COLS * tw, rows * th), (40, 40, 40)); d = ImageDraw.Draw(cv)
    for i, p in enumerate(ch):
        x, y = (i % COLS) * tw, (i // COLS) * th
        r0, c0 = p['row'], p['col']
        crop = Image.new('RGBA', (64, 32), (255, 0, 255, 255)); crop.alpha_composite(im.crop((c0 * 16, r0 * 16, c0 * 16 + 64, r0 * 16 + 32)))
        cv.paste(crop.convert('RGB').resize((64 * Z, 32 * Z), 0), (x, y + 12))
        if p['name']:
            q = os.path.join(ROOT, 'gfx/followers/%s.png' % p['name'])
            if os.path.exists(q):
                g = Image.open(q).convert('L').crop((0, 0, 16, 16)); a = g.point(lambda v: 0 if v == 255 else 255)
                t = Image.new('RGBA', (16, 16), (200, 200, 255, 255)); t.alpha_composite(Image.merge('RGBA', (g, g, g, a)))
                cv.paste(t.convert('RGB').resize((16 * Z, 16 * Z), 0), (x + 64 * Z + 6, y + 12))
        d.text((x + 1, y), '%d,%d  %s %s' % (r0, c0, p['name'], p['sim']), fill=(255, 255, 0))
    cv.save('%s_%d.png' % (out, part // PER)); print(cv.size, len(ch))
