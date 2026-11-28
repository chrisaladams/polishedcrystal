#!/usr/bin/env python3
"""Captures the Slice 2 review frames (Echoes of the Forest, episode 1) into docs/slice2-screens/ (run from the repository root after `make`)."""
import os
import sys

sys.path.insert(0, '.')
sys.path.insert(0, 'utils/slice0')
from capture import montage, shot, newgame
import capture
from qa.gb import fixtures as F
from qa.gb.consts import map_ids
from qa.gb.sweep import set_facing
from qa.tests import test_slice0 as T

capture.OUT = 'docs/slice2-screens'


def go():
    g = newgame()
    T.raise_counter(g, 0, 1)
    shots = []
    F.teleport(g, *map_ids('ILEX_FOREST'), 10, 25, settle=150)
    T.set_hour(g, 6)
    g.tick(150)
    shots.append(shot(g))                                  # the shrine at first light
    set_facing(g, 'up')
    g.press('a', 4, 30)
    g.tick(60)
    shots.append(shot(g))                                  # the offer
    start = g.rd('wMapNumber')
    k = 0
    while g.rd('wMapNumber') == start and k < 120:
        g.press('a', 4, 6)
        g.tick(6)
        k += 1
        if k % 6 == 0 and len(shots) < 7:
            shots.append(shot(g))                          # the offer, then the slip
    T.mash(g, 400, button='b')
    g.tick(120)
    shots.append(shot(g))                                  # the charcoal days
    capture.montage('slip-entry.png', shots, cols=4)
    shots = []
    for pos, d in (((10, 25), 'right'), ((9, 25), 'left'), ((5, 26), 'left'), ((9, 25), 'up'), ((3, 24), 'down'), ((7, 25), 'down')):
        F.teleport(g, *map_ids('ILEX_FOREST_PAST'), *pos, settle=60)
        g.tick(60)
        set_facing(g, d)
        g.press('a', 4, 30)
        g.tick(50)
        shots.append(shot(g))
        T.mash(g, 700, button='b')
    capture.montage('charcoal-days.png', shots, cols=3)
    shots = []
    F.teleport(g, *map_ids('ILEX_FOREST_PAST'), 10, 27, settle=60)
    g.tick(60)
    set_facing(g, 'down')
    g.press('a', 4, 30)
    g.tick(40)
    shots.append(shot(g))
    for k in range(12):
        g.tick(14)
        if k in (3, 7, 11):
            shots.append(shot(g))
    T.mash(g, 400, button='a')
    g.tick(150)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    g.tick(50)
    shots.append(shot(g))
    capture.montage('return-and-present.png', shots, cols=3)


if __name__ == '__main__':
    os.makedirs(capture.OUT, exist_ok=True)
    os.makedirs(capture.WORK, exist_ok=True)
    go()
