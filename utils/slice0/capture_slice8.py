#!/usr/bin/env python3
"""Captures the Slice 8 review frames (the Tin Tower dawn vigil) into docs/slice8-screens/ (run from the repository root after `make`)."""
import os
import sys

sys.path.insert(0, '.')
sys.path.insert(0, 'utils/slice0')
import capture
from capture import shot, newgame
from capture_slice6 import pick
from qa.gb import fixtures as F
from qa.gb.consts import map_ids
from qa.tests import test_slice0 as T

capture.OUT = 'docs/slice8-screens'


def vigil(name, full):
    g = newgame()
    T.setflag(g, 52)
    T.raise_counter(g, 0, 1)
    if full:
        for c, v in ((1, 1), (16, 3), (6, 2), (3, 2), (7, 3), (4, 1)):
            T.raise_counter(g, c, v)
        T.setflag(g, 259)
    F.teleport(g, *map_ids('TIN_TOWER_ROOF'), 6, 9, settle=150)
    T.set_hour(g, 6)
    g.tick(100)
    g.press('up', 16, 4)
    frames = []
    for k in range(260 if full else 120):
        g.press('a', 4, 4)
        for _ in range(3):
            g.tick(2)
            frames.append(shot(g))
    capture.montage(name, pick(frames, 12), cols=4)


if __name__ == '__main__':
    os.makedirs(capture.OUT, exist_ok=True)
    os.makedirs(capture.WORK, exist_ok=True)
    vigil('quiet-dawn.png', False)
    vigil('full-dawn.png', True)
