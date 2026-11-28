#!/usr/bin/env python3
"""Captures the Slice 6 review frames (Echoes episode 2, The Fire Night) into docs/slice6-screens/ (run from the repository root after `make`)."""
import os
import sys

sys.path.insert(0, '.')
sys.path.insert(0, 'utils/slice0')
import capture
from capture import shot, newgame
from qa.gb import fixtures as F
from qa.gb.consts import map_ids
from qa.gb.sweep import set_facing
from qa.tests import test_slice0 as T

capture.OUT = 'docs/slice6-screens'


def pick(frames, n):
    """The n frames that differ most from the first, in time order (the scene's tints and flashes, not the idle text)."""
    import numpy as np
    top = lambda f: np.asarray(f.convert('RGB'), dtype=int)[:96]            # above the text box
    base = top(frames[0])
    score = [int(np.abs(top(f) - base).sum()) for f in frames]
    order = sorted(range(len(frames)), key=lambda i: -score[i])
    keep, seen = [0], []
    for i in order:
        if all(abs(i - j) > 2 for j in keep):
            keep.append(i)
        if len(keep) >= n:
            break
    keep = sorted(keep)
    return [frames[i] for i in keep]


def go():
    g = newgame()
    T.raise_counter(g, 0, 1)
    T.raise_counter(g, 4, 1)
    shots = []
    F.teleport(g, *map_ids('BURNED_TOWER_B1F'), 11, 14, settle=150)
    T.set_hour(g, 22)
    g.tick(150)
    set_facing(g, 'right')
    g.press('a', 4, 30)
    start = g.rd('wMapNumber')
    k = 0
    while g.rd('wMapNumber') == start and k < 120:
        g.press('a', 4, 6)
        g.tick(6)
        k += 1
        if k % 6 == 0 and len(shots) < 7:
            shots.append(shot(g))
    T.mash(g, 400, button='b')
    g.tick(120)
    shots.append(shot(g))
    capture.montage('slip-entry.png', shots, cols=4)
    for name, pos, d in (('sage', (5, 14), 'left'), ('boy', (11, 14), 'right'), ('trainer', (9, 13), 'up')):
        F.teleport(g, *map_ids('BURNED_TOWER_PAST'), *pos, settle=60)
        g.tick(60)
        set_facing(g, d)
        g.press('a', 4, 30)
        frames = []
        for k in range(110):
            g.press('a', 4, 4)
            for _ in range(3):
                g.tick(2)
                frames.append(shot(g))
        capture.montage('view-%s.png' % name, pick(frames, 8), cols=4)
        T.mash(g, 600, button='b')


if __name__ == '__main__':
    os.makedirs(capture.OUT, exist_ok=True)
    os.makedirs(capture.WORK, exist_ok=True)
    go()
