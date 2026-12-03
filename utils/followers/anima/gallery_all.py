#!/usr/bin/env python3
"""Private old-versus-new gallery of all 251 species (needs the private art and the generated overlay; write the pages
outside the repository). Left of each entry: the tracked walking sprite (down, up, left); right: the overlay (native size for
the large-actor species) or UNCHANGED with the reason from exceptions.json.
usage: gallery_all.py OUTPREFIX [per_page]"""
import json, os, sys
from PIL import Image, ImageDraw
import align_dex as A
import make_large as M
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = M.ROOT
PAL = {0: (0, 0, 0), 85: (90, 90, 160), 170: (190, 190, 240), 255: (70, 70, 90)}
Z = 2; COLS = 4; per = int(sys.argv[2]) if len(sys.argv) > 2 else 48
nat = json.load(open(os.path.join(HERE, 'atlas_native.json')))
exc = json.load(open(os.path.join(HERE, 'exceptions.json')))
large = set(nat['native']) | {'charizard', 'rapidash', 'persian'}


def strip(p):
    g = Image.open(p).convert('L'); out = []
    for k in (0, 2, 4):
        f = g.crop((0, 16 * k, 16, 16 * k + 16)); t = Image.new('RGB', (16, 16)); t.putdata([PAL.get(v, (128, 128, 128)) for v in f.getdata()]); out.append(t)
    return out


def native(name):
    e, pool, frames = M.build(name); out = []
    for d in M.DIRS:
        w, h, ents = frames[(d, 0)]
        im = Image.new('RGB', (w * 8, h * 8), PAL[255]); px = im.load()
        for tx, ty, p, xf, yf in ents:
            g = M.tile_img(pool, p, xf, yf)
            for y in range(8):
                for x in range(8):
                    if g[y, x] != 255: px[tx * 8 + x, ty * 8 + y] = PAL[int(g[y, x])]
        out.append(im)
    return out


names = A.species(); W = 3 * 16 * Z + 8 + 3 * 34 * Z + 12; H = 32 * Z + 14
for part in range(0, len(names), per):
    ch = names[part:part + per]; rows = (len(ch) + COLS - 1) // COLS
    cv = Image.new('RGB', (COLS * W, rows * H), (40, 40, 40)); d = ImageDraw.Draw(cv)
    for i, n in enumerate(ch):
        x0, y0 = (i % COLS) * W, (i // COLS) * H
        dex = names.index(n) + 1
        new = os.path.join(ROOT, 'gfx/followers_private/%s.png' % n)
        status = 'native' if n in large else ('16x16' if os.path.exists(new) else 'UNCHANGED')
        d.text((x0 + 1, y0), '#%03d %s [%s]' % (dex, n, status) + ('' if status != 'UNCHANGED' else ' ' + exc.get(n, '')[:34]), fill=(255, 255, 0) if status != 'UNCHANGED' else (255, 140, 140))
        old = os.path.join(ROOT, 'gfx/followers/%s.png' % n)
        if os.path.exists(old):
            for j, f in enumerate(strip(old)): cv.paste(f.resize((16 * Z, 16 * Z), 0), (x0 + j * 16 * Z, y0 + 12 + 16 * Z))
        if status == 'native': frs = native(n)
        elif status == '16x16': frs = strip(new)
        else: frs = []
        for j, im in enumerate(frs):
            cv.paste(im.resize((im.size[0] * Z, im.size[1] * Z), 0), (x0 + 3 * 16 * Z + 8 + j * 34 * Z, y0 + 12 + 32 * Z - im.size[1] * Z))
    cv.save('%s_%d.png' % (sys.argv[1], part // per)); print(cv.size, len(ch))
