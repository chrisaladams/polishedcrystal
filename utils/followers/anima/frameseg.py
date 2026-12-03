#!/usr/bin/env python3
"""Segments an Anima_nel slot into frames: cells are merged when art crosses a cell boundary (8-connected), so every
component is one frame and its cell rectangle (row, col, w, h) is the frame rectangle. Private art stays outside the repo.
usage: frameseg.py [GEN]    prints one signature per slot"""
import sys
import numpy as np
import blocks as B


def components(gen, r0, c0, rows=2, cols=8, sheet=2, im=None):
    im = im or B.load(gen, sheet)
    H = im.size[1] // 16
    a = np.array(im.getchannel('A')) > 0
    cells = [(r, c) for r in range(r0, min(r0 + rows, H)) for c in range(c0, c0 + cols) if a[r * 16:r * 16 + 16, c * 16:c * 16 + 16].any()]
    S = set(cells); parent = {x: x for x in cells}
    def find(x):
        while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for (r, c) in cells:
        for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
            n = (r + dr, c + dc)
            if n not in S: continue
            # art touching across the boundary (8-neighbourhood across it)
            if dc == 1:
                A = a[r * 16:r * 16 + 16, c * 16 + 15]; Bc = a[r * 16:r * 16 + 16, (c + 1) * 16]
                t = any(A[max(0, y - 1):y + 2].any() and Bc[y] for y in range(16))
            elif dr == 1 and dc == 0:
                A = a[r * 16 + 15, c * 16:c * 16 + 16]; Bc = a[(r + 1) * 16, c * 16:c * 16 + 16]
                t = any(A[max(0, x - 1):x + 2].any() and Bc[x] for x in range(16))
            elif dc == 1 or dc == -1:
                ya = r * 16 + 15; xa = c * 16 + (15 if dc == 1 else 0); xb = (c + dc) * 16 + (0 if dc == 1 else 15)
                t = bool(a[ya, xa] and a[ya + 1, xb])
            else: t = False
            if t: parent[find((r, c))] = find(n)
    groups = {}
    for x in cells: groups.setdefault(find(x), []).append(x)
    out = []
    for g in groups.values():
        rs = [x[0] for x in g]; cs = [x[1] for x in g]
        out.append((min(rs), min(cs), max(cs) - min(cs) + 1, max(rs) - min(rs) + 1))
    return sorted(out)


if __name__ == '__main__':
    import align_dex as A
    gen = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    names = A.species()[:151] if gen == 1 else A.species()[151:]
    S = A.slots(gen); res, _ = A.align(S, names, 0.35); im = B.load(gen, 2)
    for i, s in enumerate(S):
        comp = components(gen, s['row'], s['col'], im=im)
        print('%s@%d,%d  %s' % (res.get(i, (None,))[0], s['row'], s['col'], ' '.join('%dx%d@%d,%d' % (w, h, r - s['row'], c - s['col']) for r, c, w, h in comp)))
