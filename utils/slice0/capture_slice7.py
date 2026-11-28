#!/usr/bin/env python3
"""Captures the Slice 7 review frames (glyph records, Hale's comparison) into docs/slice7-screens/ (run from the repository root after `make`)."""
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

capture.OUT = 'docs/slice7-screens'


def record(name, mp, stand, d, hour):
    g = newgame()
    T.setflag(g, 15)
    T.setflag(g, 27)
    F.teleport(g, *map_ids(mp), *stand, settle=150)
    T.set_hour(g, hour)
    g.tick(150)
    set_facing(g, d)
    g.press('a', 4, 30)
    frames = []
    for k in range(60):
        g.press('a', 4, 4)
        for _ in range(3):
            g.tick(2)
            frames.append(shot(g))
    capture.montage(name, pick(frames, 8), cols=4)


def hale():
    g = newgame()
    for f in (13, 15):
        T.setflag(g, f)
    T.raise_counter(g, 0, 1)
    T.raise_counter(g, 2, 3)
    T.raise_counter(g, 7, 3)
    F.teleport(g, *map_ids('RUINS_OF_ALPH_RESEARCH_CENTER'), 3, 4, settle=150)
    g.tick(120)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    shots = []
    for k in range(5):
        g.tick(50)
        shots.append(shot(g))
        g.press('a', 4, 20)
    capture.montage('hale-reading.png', shots, cols=3)


if __name__ == '__main__':
    os.makedirs(capture.OUT, exist_ok=True)
    os.makedirs(capture.WORK, exist_ok=True)
    record('record-sprout.png', 'SPROUT_TOWER_3F', (4, 1), 'up', 22)
    record('record-well.png', 'SLOWPOKE_WELL_B2F', (10, 11), 'right', 13)
    hale()
