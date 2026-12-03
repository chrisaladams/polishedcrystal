#!/usr/bin/env python3
"""Proposes which sheet slot is which species by aligning the sheet's reading order with the Pokedex order
(monotone alignment on silhouette similarity against the existing walking sprites). A PROPOSAL for the by-eye
atlas, never an assignment: atlas_entries.py is still hand-checked (contact sheets from this tool help).
usage: align_dex.py GEN [OUT.json]   (needs the private art)"""
import json, os, re, sys
import numpy as np
from PIL import Image
import blocks as B
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


def species():
    out, on = [], False
    for line in open(os.path.join(ROOT, 'constants/pokemon_constants.asm')):
        m = re.match(r'\s*const ([A-Z0-9_]+)\s*;\s*([0-9a-f]+)', line)
        if m:
            n = int(m.group(2), 16)
            if len(out) == 0 and n != 1: continue
            if n == len(out) + 1: out.append(m.group(1).lower())
            if len(out) == 251: break
    return out


def norm(mask):
    ys, xs = np.where(mask)
    if not len(ys): return np.zeros((16, 16), bool)
    c = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    im = Image.fromarray((c * 255).astype('uint8')).resize((16, 16), Image.NEAREST)
    return np.array(im) > 127


def sim(a, b):
    u = (a | b).sum()
    return (a & b).sum() / u if u else 0.0


def existing(name):
    p = os.path.join(ROOT, 'gfx/followers/%s.png' % name)
    if not os.path.exists(p): return None
    g = np.array(Image.open(p).convert('L'))
    return norm(g[0:16] != 255)


def slots(gen):
    im = B.load(gen, 2); W, H = im.size; rows, cols = H // 16, W // 16
    out = []
    for b in range(rows // 2):
        for s in range(cols // 8):
            r0, c0 = 2 * b, 8 * s
            top = B.mask(im, r0, c0)
            bot = B.mask(im, r0 + 1, c0) if r0 + 1 < rows else np.zeros((16, 16), bool)
            occ = any(B.mask(im, r, c).any() for r in (r0, r0 + 1) if r < rows for c in range(c0, c0 + 8))
            if not occ: continue
            out.append(dict(band=b, slot=s, row=r0, col=c0, A=norm(top), B=norm(np.vstack([top, bot]))))
    return out


def align(S, names, tau):
    n, m = len(S), len(names)
    ex = [existing(x) for x in names]
    sc = np.zeros((n, m))
    for i, s in enumerate(S):
        for j in range(m):
            if ex[j] is None: continue
            sc[i, j] = max(sim(s['A'], ex[j]), sim(s['B'], ex[j]))
    D = np.zeros((n + 1, m + 1)); P = {}
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            best, how = D[i - 1][j], 'skip_slot'
            if D[i][j - 1] > best: best, how = D[i][j - 1], 'skip_name'
            v = D[i - 1][j - 1] + sc[i - 1][j - 1] - tau
            if v > best: best, how = v, 'match'
            D[i][j], P[i, j] = best, how
    i, j, res = n, m, {}
    while i > 0 and j > 0:
        h = P[i, j]
        if h == 'match': res[i - 1] = (names[j - 1], float(sc[i - 1][j - 1])); i -= 1; j -= 1
        elif h == 'skip_slot': i -= 1
        else: j -= 1
    return res, sc


if __name__ == '__main__':
    gen = int(sys.argv[1])
    names = species()[:151] if gen == 1 else species()[151:]
    S = slots(gen)
    tau = float(os.environ.get('TAU', 0.35))
    res, sc = align(S, names, tau)
    out = []
    for i, s in enumerate(S):
        out.append(dict(band=s['band'], slot=s['slot'], row=s['row'], col=s['col'], name=res.get(i, (None, 0))[0], sim=round(res.get(i, (None, 0))[1], 2)))
    if len(sys.argv) > 2: json.dump(out, open(sys.argv[2], 'w'), indent=0)
    atlas = json.load(open(os.path.join(HERE, 'atlas.json')))
    known = {(a['dirs']['down'][0][0], a['dirs']['down'][0][1]): n for n, a in atlas.items() if a['gen'] == gen and a['dirs'].get('down')}
    ok = bad = 0
    for o in out:
        k = (o['row'], o['col'])
        if k in known:
            if known[k] == o['name']: ok += 1
            else: bad += 1; print('MISMATCH', k, 'atlas', known[k], 'proposed', o['name'], o['sim'])
    print('slots', len(S), 'named', sum(1 for o in out if o['name']), 'known ok', ok, 'bad', bad)
