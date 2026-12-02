#!/usr/bin/env python3
"""Find the walking-sprite blocks in an Anima_nel GBC overworld sheet.

The art is private (purchased; its licence forbids redistribution), so this
module only reads it from a directory given by ANIMA_ART_DIR (default
/root/private_art) and nothing here contains any of it.

Sheet layout (16x16 cells, 96 columns), found by inspection:
  2-row block, 8 columns wide: row r = down x4 | left x4, row r+1 = up x4 | right x4
  1-row block, 8 columns wide: down x2, up x2, left x2, right x2
Large Pokemon (Venusaur, Charizard ...) have 32-pixel side views spread over
neighbouring cells; they match neither and are reported as unparsed.
"""
import os
import numpy as np
from PIL import Image

ART = os.environ.get('ANIMA_ART_DIR', '/root/private_art')
G1 = 'GBC_POKEMON_WORLDWIDE/GBC POKEMON WORLDWIDE'
G2 = 'GBC_POKEMON_WORLDWIDE_GEN2_UPDATED/GBC_POKEMON_WORLDWIDE_GEN2/GBC_POKEMON_WORLDWIDE_GEN2/16'
# sheet numbers: 1 normal+highlight, 2 normal, 3 shiny+highlight, 4 shiny,
# 5-8 the same four standing in grass
SHEET = {1: G1, 2: G2}


def path(gen, n):
    return os.path.join(ART, SHEET[gen], 'POKEMON %d.png' % n)


def load(gen, n):
    return Image.open(path(gen, n)).convert('RGBA')


def cell(im, r, c):
    return im.crop((c * 16, r * 16, c * 16 + 16, r * 16 + 16))


def mask(im, r, c):
    return np.array(cell(im, r, c).getchannel('A')) > 0


def iou(a, b):
    u = (a | b).sum()
    return (a & b).sum() / u if u else 0.0


def parse(gen, thr=0.7):
    """-> (blocks, unparsed cells, occupancy). A block is (kind, row, col), kind 2 or 1.

    Runs of fully occupied 8-column slots stacked vertically are split into 2-row blocks
    (the right view is the mirror of the left view one row down) and 1-row blocks, taking
    as many 2-row blocks as the mirror test allows.
    """
    im = load(gen, 2)
    W, H = im.size
    rows, cols = H // 16, W // 16
    M = {(r, c): mask(im, r, c) for r in range(rows) for c in range(cols)}
    occ = np.array([[M[r, c].any() for c in range(cols)] for r in range(rows)])
    blocks = []
    for c8 in range(0, cols, 8):
        full = [bool(occ[r, c8:c8 + 8].all()) for r in range(rows)]
        r = 0
        while r < rows:
            if not full[r]:
                r += 1
                continue
            r1 = r
            while r1 < rows and full[r1]:
                r1 += 1
            # DP over rows r..r1: best[i] = (score, blocks) for the first i rows of the run
            n = r1 - r
            best = [(0.0, [])] + [(-1e9, [])] * n
            for i in range(1, n + 1):
                cand = []
                sc, bl = best[i - 1]
                cand.append((sc + 0.1, bl + [(1, r + i - 1, c8)]))
                if i >= 2:
                    rr = r + i - 2
                    s2 = iou(M[rr, c8 + 4][:, ::-1], M[rr + 1, c8 + 4])
                    if s2 >= thr:
                        sc, bl = best[i - 2]
                        cand.append((sc + 1.0 + s2, bl + [(2, rr, c8)]))
                best[i] = max(cand, key=lambda t: t[0])
            blocks += best[n][1]
            r = r1
    used = np.zeros_like(occ)
    for k, r, c in blocks:
        used[r:r + k, c:c + 8] = True
    left = [(r, c) for r in range(rows) for c in range(cols) if occ[r, c] and not used[r, c]]
    return sorted(blocks, key=lambda b: (b[1], b[2])), left, occ


if __name__ == '__main__':
    for gen in (1, 2):
        b, left, occ = parse(gen)
        print('gen', gen, 'blocks', len(b), '2-row', sum(k == 2 for k, _, _ in b),
              '1-row', sum(k == 1 for k, _, _ in b), 'cells unparsed', len(left), 'of', int(occ.sum()))
