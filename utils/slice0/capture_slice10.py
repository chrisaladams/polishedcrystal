#!/usr/bin/env python3
"""Captures the Slice 10 review frames (beacon, answer, lookout shadow) into docs/slice10-screens/ (run from the repository root after `make`)."""
import os
import sys

sys.path.insert(0, '.')
sys.path.insert(0, 'utils/slice0')
import capture
from capture import shot, newgame
from capture_slice6 import pick
from qa.gb import fixtures as F
from qa.gb.consts import map_ids
from qa.gb.sweep import set_facing
from qa.tests import test_slice0 as T

capture.OUT = 'docs/slice10-screens'


def scene(g, name, mp, stand, d, hour, n=12, secs=70):
    F.teleport(g, *map_ids(mp), *stand, settle=150)
    if hour is not None:
        T.set_hour(g, hour)
    g.tick(120)
    set_facing(g, d)
    g.press('a', 4, 30)
    frames = []
    for k in range(secs):
        g.press('a', 4, 4)
        for _ in range(3):
            g.tick(2)
            frames.append(shot(g))
    capture.montage(name, pick(frames, n), cols=4)


if __name__ == '__main__':
    os.makedirs(capture.OUT, exist_ok=True)
    os.makedirs(capture.WORK, exist_ok=True)
    g = newgame()

    def turns(mp, t):
        for _ in range(t):
            F.teleport(g, *map_ids(mp), 4, 2, settle=150)
            g.tick(100)
            set_facing(g, 'up')
            g.press('a', 4, 30)
            T.mash(g, 300, button='b')
    turns('OLIVINE_LIGHTHOUSE_3F', 2)
    turns('OLIVINE_LIGHTHOUSE_4F', 1)
    turns('OLIVINE_LIGHTHOUSE_5F', 2)
    scene(g, 'beacon.png', 'OLIVINE_LIGHTHOUSE_5F', (4, 2), 'up', None, secs=50)      # the third turn: the mirrors answer
    g2 = newgame()
    T.setflag(g2, 59)
    scene(g2, 'answer.png', 'OLIVINE_LIGHTHOUSE_6F', (10, 2), 'up', 22)
    T.setflag(g2, 60)
    scene(g2, 'shadow.png', 'CIANWOOD_CITY', (23, 35), 'right', 22)
