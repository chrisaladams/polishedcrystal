#!/usr/bin/env python3
"""Facing check for the left views. The sheet's side rows face either way depending on the species, while the game's left
frames must face left; the tracked walking sprite of the same species is the reference. `flip_left(name, mask)` says whether the
mask of a new left frame matches the tracked left frame better when mirrored (margin MARGIN, otherwise it is kept as is).
`python3 orient.py` flips the left frames (4, 5) of every gfx/followers_private/<name>.png that needs it (idempotent) and
rewrites orientation.json (names only)."""
import json, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MARGIN = 0.03


def norm(a):
    ys, xs = np.where(a)
    if not len(ys): return None
    c = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return np.array(Image.fromarray((c * 255).astype('uint8')).resize((16, 16), Image.NEAREST)) > 127


def iou(a, b): return (a & b).sum() / max((a | b).sum(), 1)


def old_left(name):
    p = os.path.join(ROOT, 'gfx/followers/%s.png' % name)
    if not os.path.exists(p): return None
    return norm(np.array(Image.open(p).convert('L'))[64:80] != 255)


def flip_left(name, mask):
    o = old_left(name); w = norm(mask)
    if o is None or w is None: return False
    return iou(o, w[:, ::-1]) > iou(o, w) + MARGIN


def majority(a):
    """(dark pixels, light pixels) of a shade array (85 / 170)."""
    return int((a == 85).sum()), int((a == 170).sum())


def old_shades(name):
    p = os.path.join(ROOT, 'gfx/followers/%s.png' % name)
    return majority(np.array(Image.open(p).convert('L'))) if os.path.exists(p) else None


def swap_polarity(name, dark, light):
    """The game's palette pair (LIGHT_DARK) was chosen for the tracked sprite: its dark shade covers the body or the accent.
    The overlay keeps the same assignment: when the larger body shade differs from the tracked sprite's, 85 and 170 trade places."""
    o = old_shades(name)
    if not o or min(sum(o), dark + light) < 12: return False
    return (o[0] >= o[1]) != (dark >= light) and abs(dark - light) > 0.15 * (dark + light) and abs(o[0] - o[1]) > 0.15 * sum(o)


def main():
    d = os.path.join(ROOT, 'gfx/followers_private'); flipped = []; swapped = []
    for f in sorted(os.listdir(d)):
        n = f[:-4]; g = Image.open(os.path.join(d, f)).convert('L'); a = np.array(g)
        ch = False
        if flip_left(n, a[64:80] != 255):
            for k in (4, 5):
                a[16 * k:16 * k + 16] = a[16 * k:16 * k + 16][:, ::-1]
            flipped.append(n); ch = True
        dk, lt = majority(a)
        if swap_polarity(n, dk, lt):
            b = a.copy(); b[a == 85] = 170; b[a == 170] = 85; a = b; swapped.append(n); ch = True
        if ch: Image.fromarray(a, 'L').save(os.path.join(d, f))
    print('flipped now:', len(flipped), 'shades swapped now:', len(swapped), swapped)


if __name__ == '__main__':
    main()
