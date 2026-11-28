#!/usr/bin/env python3
"""Captures the Slice 11 review frames (the gap, the door, the sealed hall) into docs/slice11-screens/ (run from the repository root after `make`)."""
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

capture.OUT = 'docs/slice11-screens'


def scene(g, name, mp, stand, d, hour=None, n=12, secs=70, extra=None):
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
    T.raise_counter(g, 9, 3)
    scene(g, 'gap.png', 'WHIRL_ISLAND_B2F', (10, 11), 'right', hour=6, secs=40)
    scene(g, 'door.png', 'WHIRL_ISLAND_TIDE_CAVE', (6, 3), 'up', secs=45)
    # the pool: pages, then "Disturb it"
    F.teleport(g, *map_ids('WHIRL_ISLAND_SEALED_HALL'), 9, 15, settle=150)
    g.tick(100)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    for _ in range(4):
        g.tick(40)
        g.press('a', 4, 30)
    g.press('a', 4, 30)
    shots = []
    for k in range(400):
        g.tick(3)
        if 60 <= k <= 300 and k % 22 == 0:
            shots.append(shot(g))          # the scene, evenly sampled: the water, the flash, the figure, the pan back
        if k % 25 == 0:
            g.press('a', 4, 4)
    capture.montage('disturb.png', shots[:12], cols=4)
