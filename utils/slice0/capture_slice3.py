#!/usr/bin/env python3
"""Captures the Slice 3 review frames (Kurt's season, the Slowpoke Well echo) into docs/slice3-screens/ (run from the repository root after `make`)."""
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

capture.OUT = 'docs/slice3-screens'


def go():
    g = newgame()
    shots = []
    F.teleport(g, *map_ids('KURTS_HOUSE'), 14, 3, settle=150)
    g.tick(100)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    g.tick(50)
    shots.append(shot(g))                                   # the cold oven
    T.mash(g, 500, button='b')
    F.teleport(g, *map_ids('ILEX_FOREST'), 8, 31, settle=150)
    g.tick(100)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    g.tick(50)
    shots.append(shot(g))                                   # the pit
    T.mash(g, 500, button='b')
    F.teleport(g, *map_ids('KURTS_HOUSE'), 14, 3, settle=150)
    g.tick(100)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    for k in range(60):
        g.press('a', 4, 10)
        g.tick(6)
        if k % 3 == 0 and len(shots) < 8:
            shots.append(shot(g))                           # the offer, the fire, the thanks
    capture.montage('kurts-season.png', shots, cols=4)
    g = newgame()
    shots = []
    F.teleport(g, *map_ids('SLOWPOKE_WELL_B2F'), 7, 12, settle=150)
    g.tick(100)
    g.press('up', 16, 4)
    for k in range(40):
        g.tick(10)
        if k % 4 == 0:
            shots.append(shot(g))                           # the late echo
    capture.montage('well-echo.png', shots[:8], cols=4)


if __name__ == '__main__':
    os.makedirs(capture.OUT, exist_ok=True)
    os.makedirs(capture.WORK, exist_ok=True)
    go()
