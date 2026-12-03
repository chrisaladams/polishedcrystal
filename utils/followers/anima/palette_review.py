#!/usr/bin/env python3
"""Palette review (private output): how far the supplied sheet's two body colours are from the game's normal palette pair
(data/pokemon/overworld_icon_pals.asm) for each migrated 16x16 species. The game pair was chosen for the tracked art and the overlay
keeps its shade polarity (orient.py), so a large distance means the supplied colours differ from the existing palette choice.
Shiny pairs cannot be compared: the sheets carry only the normal colouring.
usage: palette_review.py [OUT.json]"""
import json, os, re, sys
import numpy as np
from PIL import Image
import blocks as B
import build_regular as R
import align_dex as A
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
# day palette body colours (5-bit RGB) in PAL_OW order
rows = [l for l in open(os.path.join(ROOT, 'gfx/overworld/npc_sprites.pal')) if l.strip().startswith('RGB')]
NAMES = 'RED BLUE GREEN PURPLE BROWN GRAY PINK TEAL YELLOW ORANGE AZURE WHITE BLACK TAN'.split()
day = [l for l in rows][28:28 + 14]
RGBN = {}
for n, l in zip(NAMES, day):
    v = [int(x) for x in re.findall(r'\d+', l.split(';')[0])]
    RGBN[n] = tuple(v[6:9][i] * 255 // 31 for i in range(3)) if n != 'TAN' else tuple(v[3:6][i] * 255 // 31 for i in range(3))
PAIRS = {}
names = A.species()
lines = [l for l in open(os.path.join(ROOT, 'data/pokemon/overworld_icon_pals.asm')) if l.strip().startswith('iconpal')]
for n, l in zip(names, lines):
    m = re.findall(r'(\w+)_(\w+),\s*(\w+)_(\w+)', l)[0]
    PAIRS[n] = (m[0], m[1])


def dist(a, b): return float(np.linalg.norm(np.array(a, float) - np.array(b, float)))


def main():
    nat = json.load(open(os.path.join(HERE, 'atlas_native.json')))['regular']
    ims = {g: B.load(g, 2) for g in (1, 2)}
    out = {}
    for n, e in nat.items():
        if not isinstance(e['gen'], int) or n not in PAIRS or e['kind'].startswith('FLOAT'): continue
        p = os.path.join(ROOT, 'gfx/followers_private/%s.png' % n)
        if not os.path.exists(p): continue
        g = np.array(Image.open(p).convert('L'))
        k = 2 if e['kind'] == 'T2' else 1
        cl = ({'down': [(e['row'], e['col']), (e['row'], e['col'] + 1)], 'up': [(e['row'] + 1, e['col']), (e['row'] + 1, e['col'] + 1)],
               'left': [(e['row'], e['col'] + 2), (e['row'], e['col'] + 3)]} if e['kind'] == 'T2h' else R.cells(k, e['row'], e['col']))
        sheet = np.array(ims[e['gen']])
        acc = {85: [], 170: []}
        for fi, (r, c) in enumerate([cl['down'][0], cl['down'][1], cl['up'][0], cl['up'][1]]):
            cell = sheet[r * 16:r * 16 + 16, c * 16:c * 16 + 16]
            f = g[16 * fi:16 * fi + 16]
            for cls in (85, 170):
                m = (f == cls) & (cell[:, :, 3] > 0)
                if m.any(): acc[cls] += [tuple(int(v) for v in x) for x in cell[m][:, :3]]
        if not acc[85] or not acc[170]:
            continue
        mean = {c: tuple(np.mean(acc[c], axis=0)) for c in acc}
        light, dark = PAIRS[n]
        d_l, d_d = dist(mean[170], RGBN[light]), dist(mean[85], RGBN[dark])
        out[n] = {'sheet_light': [int(x) for x in mean[170]], 'sheet_dark': [int(x) for x in mean[85]], 'game': [light, dark], 'dist': round(d_l + d_d, 1)}
    json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else '/dev/stdout', 'w'), indent=0, sort_keys=True)
    ds = sorted(out.items(), key=lambda kv: -kv[1]['dist'])
    print(len(out), 'species compared; median distance', np.median([v['dist'] for v in out.values()]))
    for n, v in ds[:15]: print('%-12s %6.1f sheet %s / %s  game %s' % (n, v['dist'], v['sheet_light'], v['sheet_dark'], v['game']))


main()
