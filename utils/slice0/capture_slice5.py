#!/usr/bin/env python3
"""Captures the Slice 5 review frames (Echoes episode 3, The Well Before the Well) into docs/slice5-screens/ (run from the repository root after `make`)."""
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

capture.OUT = 'docs/slice5-screens'


def go():
    g = newgame()
    T.raise_counter(g, 0, 1)
    T.setflag(g, 27)
    shots = []
    F.teleport(g, *map_ids('SLOWPOKE_WELL_B2F'), 7, 11, settle=150)
    T.set_hour(g, 22)
    g.tick(150)
    set_facing(g, 'left')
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
    shots = []
    for pos, d in (((4, 2), 'left'), ((6, 4), 'right'), ((5, 4), 'up'), ((4, 4), 'left')):
        F.teleport(g, *map_ids('SLOWPOKE_WELL_PAST'), *pos, settle=60)
        g.tick(60)
        set_facing(g, d)
        g.press('a', 4, 30)
        g.tick(50)
        shots.append(shot(g))
        if d == 'left' and pos == (4, 4):
            g.press('a', 4, 30)
            g.tick(10)
            for _ in range(4):
                g.tick(15)
                shots.append(shot(g))
        T.mash(g, 700, button='b')
    capture.montage('well-past.png', shots[:8], cols=4)


if __name__ == '__main__':
    os.makedirs(capture.OUT, exist_ok=True)
    os.makedirs(capture.WORK, exist_ok=True)
    go()
