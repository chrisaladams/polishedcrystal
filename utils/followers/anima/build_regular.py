#!/usr/bin/env python3
"""Builds the 16x16 walking sprites (private overlay) for the regular blocks of the Anima_nel sheets.

For each slot the Pokedex-order alignment (align_dex.py) proposes a species; it is used only when the silhouette
agrees with the species' existing sprite (SIM_MIN), the block parses as a regular 16x16 layout (blocks.parse: the
right view mirrors the left) and an owner-reviewed override does not exclude it. Large and irregular blocks are
NOT converted here (they stay on their existing sprite until the large-actor path has their frame rectangles).
Nothing from the sheets is written outside gfx/followers_private/ (git-ignored) and the private contact sheets.

usage: build_regular.py [--write] [--report OUT.json]
  writes gfx/followers_private/<name>.png (16x96, frames down, down walking, up, up walking, left, left walking)
  and atlas_regular.json (names, cell coordinates and similarity only: no art)."""
import json, os, sys
import numpy as np
from PIL import Image
import blocks as B
import align_dex as A
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SIM_MIN = float(os.environ.get('SIM_MIN', 0.78))
# owner-visible exclusions and forced names, decided by eye on the contact sheets: (gen, row, col) -> name | None
OVERRIDE = json.load(open(os.path.join(HERE, 'regular_overrides.json'))) if os.path.exists(os.path.join(HERE, 'regular_overrides.json')) else {}


def layout(gen, im, r0, c0, parsed):
    for k, r, c in parsed:
        if c == c0 and (r == r0 or (k == 1 and r == r0 + 1)):
            return k, r, c
    return None


def isolated(im, kind, r, c):
    """A one-row block must have nothing in the other row of its band over its 8 columns (a taller frame spills into it)."""
    if kind == 2: return True
    other = r + 1 if r % 2 == 0 else r - 1
    return not any(B.mask(im, other, cc).any() for cc in range(c, c + 8) if 0 <= other < im.size[1] // 16)


def cells(kind, r, c):
    if kind == 2:
        return {'down': [(r, c), (r, c + 1)], 'up': [(r + 1, c), (r + 1, c + 1)], 'left': [(r, c + 4), (r, c + 5)]}
    return {'down': [(r, c), (r, c + 1)], 'up': [(r, c + 2), (r, c + 3)], 'left': [(r, c + 4), (r, c + 5)]}


def convert(im, cl):
    """Opaque colours -> the game's shades. The outline (0) is the colour most often next to transparency; of the rest the
    lighter ones become light (170) and the darker dark (85); with exactly one body colour it is dark."""
    frames = [cl['down'][0], cl['down'][1], cl['up'][0], cl['up'][1], cl['left'][0], cl['left'][1]]
    crops = [im.crop((c * 16, r * 16, c * 16 + 16, r * 16 + 16)) for r, c in frames]
    cols, edge = {}, {}
    for f in crops:
        a = np.array(f)
        opaque = a[:, :, 3] > 0
        pad = np.pad(~opaque, 1, constant_values=True)
        for y in range(16):
            for x in range(16):
                if not opaque[y, x]: continue
                col = tuple(int(v) for v in a[y, x, :3])
                cols[col] = cols.get(col, 0) + 1
                if pad[y, x + 1] or pad[y + 2, x + 1] or pad[y + 1, x] or pad[y + 1, x + 2]:
                    edge[col] = edge.get(col, 0) + 1
    lum = lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
    shade = {}
    if cols:
        cand = [c for c in cols if edge.get(c, 0) / cols[c] >= 0.4]
        outline = min(cand, key=lum) if cand else max(cols, key=lambda c: edge.get(c, 0) / cols[c])
        shade[outline] = 0
        rest = sorted((c for c in cols if c != outline), key=lum)
        for i, c in enumerate(rest):
            shade[c] = 170 if (len(rest) > 1 and i >= len(rest) / 2) else 85
    out = Image.new('L', (16, 96), 255)
    for i, f in enumerate(crops):
        g = Image.new('L', (16, 16), 255)
        g.putdata([shade[tuple(px[:3])] if px[3] else 255 for px in f.getdata()])
        out.paste(g, (0, 16 * i))
    return out, len(cols)


def main():
    write = '--write' in sys.argv
    atlas = {}
    outdir = os.path.join(ROOT, 'gfx/followers_private')
    for gen in (1, 2):
        names = A.species()[:151] if gen == 1 else A.species()[151:]
        S = A.slots(gen)
        res, sc = A.align(S, names, 0.35)
        im = B.load(gen, 2)
        parsed, _, _ = B.parse(gen, 0.5)
        for i, s in enumerate(S):
            key = '%d,%d,%d' % (gen, s['row'], s['col'])
            name, sim = res.get(i, (None, 0.0))
            if key in OVERRIDE:
                name = OVERRIDE[key]
                if name is None: continue
                sim = max(sim, 0.0)
            elif not name or sim < SIM_MIN:
                continue
            lay = layout(gen, im, s['row'], s['col'], parsed)
            if not lay or not os.path.exists(os.path.join(ROOT, 'gfx/followers/%s.png' % name)): continue
            k, r, c = lay
            if not isolated(im, k, r, c):
                continue
            atlas[name] = dict(gen=gen, kind='T2' if k == 2 else 'T1', row=r, col=c, sim=round(sim, 2), forced=key in OVERRIDE)
            if write:
                os.makedirs(outdir, exist_ok=True)
                img, ncol = convert(im, cells(k, r, c))
                img.save(os.path.join(outdir, name + '.png'))
                atlas[name]['colours'] = ncol
    print('regular species converted:', len(atlas), ' gen1', sum(1 for v in atlas.values() if v['gen'] == 1), ' gen2', sum(1 for v in atlas.values() if v['gen'] == 2))
    if write:
        import orient
        orient.main()   # left views face left (the sheet's side rows face either way)
    json.dump(atlas, open(os.path.join(HERE, 'atlas_regular.json'), 'w'), indent=0, sort_keys=True)


if __name__ == '__main__':
    main()
