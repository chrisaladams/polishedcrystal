#!/usr/bin/env python3
"""Offline 8x8 vs 8x16 packing cost for native-size species (private art; reads atlas.json, writes nothing).

  PYTHONPATH=utils/followers/anima python3 qa/obj16_pack.py charizard rapidash persian

For each species: the 8x8 numbers (entries and tile pool as the shipped allocator uses them) against an
8x16 packing: per 8-px column, each run of non-blank tiles is cut into vertically adjacent pairs (an odd run
leaves one half blank, on top or bottom, whichever dedups better). Pairs are deduplicated under horizontal
and vertical mirroring (a vertically flipped pair swaps its halves). Reports per facing entries, the worst
scanline load inside the actor's own sprite, and the VRAM pool in tiles (pairs * 2) and structs (24/struct).
"""
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'utils', 'followers', 'anima')
sys.path.insert(0, HERE)
import make_large as ML  # noqa: E402  (module main() is guarded below)


def tile_img(pool, p, xf, yf):
    g = pool[p]
    if xf:
        g = g[:, ::-1]
    if yf:
        g = g[::-1, :]
    return g


def variants(a, b):
    """(key, xflip, yflip) of the four images a pair (top a, bottom b) can be drawn as from a stored pair."""
    h = lambda t: t[:, ::-1]
    v = lambda t: t[::-1, :]
    return [((a.tobytes(), b.tobytes()), 0, 0), ((h(a).tobytes(), h(b).tobytes()), 1, 0),
            ((v(b).tobytes(), v(a).tobytes()), 0, 1), ((h(v(b)).tobytes(), h(v(a)).tobytes()), 1, 1)]


BLANK = np.full((8, 8), 255, np.uint8)


def pack(name):
    e, pool, frames = ML.build(name)
    stored = []                      # unique stored pairs
    index = {}
    report = {}
    n8_total = sum(len(v[2]) for v in frames.values())
    # candidate cuts per column run: decide blank placement greedily by dedup hits
    for (d, f), (w, h, ents) in frames.items():
        grid = {}
        for tx, ty, p, xf, yf in ents:
            grid[(tx, ty)] = tile_img(pool, p, xf, yf)
        out = []
        for tx in range(w):
            ty = 0
            while ty < h:
                if (tx, ty) not in grid:
                    ty += 1
                    continue
                run = 0
                while (tx, ty + run) in grid:
                    run += 1
                y = ty
                left = run
                while left:
                    if left >= 2:
                        a, b = grid[(tx, y)], grid[(tx, y + 1)]
                        used = 2
                    else:
                        a, b = grid[(tx, y)], BLANK
                        used = 1
                        # an odd run: also try the blank on top (the pair then starts one row higher)
                        k_bot = any(v[0] in index for v in variants(a, BLANK))
                        k_top = any(v[0] in index for v in variants(BLANK, a))
                        if k_top and not k_bot:
                            a, b = BLANK, grid[(tx, y)]
                    key = None
                    for vk, xf, yf in variants(a, b):
                        if vk in index:
                            key = vk
                            break
                    if key is None:
                        stored.append((a, b))
                        for vk, xf, yf in variants(a, b):
                            index.setdefault(vk, len(stored) - 1)
                    out.append((tx, y))
                    y += used
                    left -= used
                ty = y
        report[(d, f)] = (len(ents), len(out), out, h)
    return stored, report, n8_total, len(pool), frames


def per_line(entries_y, tall, h_px):
    lines = [0] * (h_px + 16)
    for y in entries_y:
        for l in range(y, y + tall):
            lines[l] += 1
    return max(lines)


def main():
    for name in sys.argv[1:]:
        stored, rep, n8, pool8, frames = pack(name)
        k8 = -(-pool8 // 24)
        pool16 = len(stored) * 2
        k16 = -(-pool16 // 24)
        print('%s: 8x8 pool %d tiles (k=%d)   8x16 pool %d tiles = %d pairs (k=%d)' % (name, pool8, k8, pool16, len(stored), k16))
        for (d, f), (e8, e16, cuts, h) in rep.items():
            ents = frames[(d, f)][2]
            l8 = per_line([ty * 8 for tx, ty, *_ in ents], 8, h * 8)
            l16 = per_line([ty * 8 for tx, ty in cuts], 16, h * 8)
            print('   %-6s%d  entries 8x8 %2d -> 8x16 %2d   worst scanline %2d -> %2d' % (d, f, e8, e16, l8, l16))


if __name__ == '__main__':
    main()
