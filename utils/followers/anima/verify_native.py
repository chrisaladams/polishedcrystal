#!/usr/bin/env python3
"""Private review sheet for the native-size species: the tracked 16x16 walking sprite (left, three facings) beside the
native frames as the game will draw them (right: down, up, left; stand and walking frame), drawn from make_large's pool.
usage: verify_native.py OUTPREFIX [names...]   (private art: keep the output out of the repository)"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
import make_large as M
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = M.ROOT
PAL = {0: (0, 0, 0), 85: (90, 90, 160), 170: (190, 190, 240), 255: (70, 70, 90)}
Z = 2


def old(name):
    g = Image.open(os.path.join(ROOT, 'gfx/followers/%s.png' % name)).convert('L'); out = []
    for k in (0, 2, 4):
        f = g.crop((0, 16 * k, 16, 16 * k + 16)); t = Image.new('RGB', (16, 16)); t.putdata([PAL.get(v, (128, 128, 128)) for v in f.getdata()]); out.append(t)
    return out


def frame_img(name, pool, frames, d, f):
    w, h, ents = frames[(d, f)]
    im = Image.new('RGB', (w * 8, h * 8), PAL[255]); px = im.load()
    for tx, ty, p, xf, yf in ents:
        g = M.tile_img(pool, p, xf, yf)
        for y in range(8):
            for x in range(8):
                if g[y, x] != 255: px[tx * 8 + x, ty * 8 + y] = PAL[int(g[y, x])]
    return im


def main():
    names = sys.argv[2:] or list(json.load(open(os.path.join(HERE, 'atlas_native.json')))['native'])
    rows = []
    for n in names:
        e, pool, frames = M.build(n)
        imgs = [frame_img(n, pool, frames, d, f) for d in M.DIRS for f in (0, 1)]
        rows.append((n, e, old(n), imgs))
    cw = 3 * 16 * Z + 8 + sum(max(i.size[0] for i in r[3]) for r in rows[:1]) * 0
    W = 3 * 16 * Z + 10 + 6 * 34 * Z
    per = 8
    for part in range(0, len(rows), per):
        ch = rows[part:part + per]; H = len(ch) * (32 * Z + 14)
        cv = Image.new('RGB', (W, H), (40, 40, 40)); d = ImageDraw.Draw(cv)
        for i, (n, e, o, imgs) in enumerate(ch):
            y = i * (32 * Z + 14)
            d.text((1, y), '%s g%s' % (n, e['gen']), fill=(255, 255, 0))
            for j, f in enumerate(o): cv.paste(f.resize((16 * Z, 16 * Z), 0), (j * 16 * Z, y + 12 + 16 * Z))
            x = 3 * 16 * Z + 10
            for im in imgs:
                cv.paste(im.resize((im.size[0] * Z, im.size[1] * Z), 0), (x, y + 12 + 32 * Z - im.size[1] * Z)); x += 34 * Z
        cv.save('%s_%d.png' % (sys.argv[1], part // per)); print(cv.size, len(ch))


if __name__ == '__main__':
    main()
