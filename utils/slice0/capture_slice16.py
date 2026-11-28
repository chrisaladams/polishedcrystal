#!/usr/bin/env python3
"""Captures the Slice 16 review frames (the Rocket Research Station) into docs/slice16-screens/ (run from the repository root after `make`)."""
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

capture.OUT = 'docs/slice16-screens'


def scene(g, name, mp, stand, d, n=12, secs=60, weather=None, hits=1):
    F.teleport(g, *map_ids(mp), *stand, settle=150)
    g.tick(100)
    if weather is not None:
        g.wr('wCurWeather', weather)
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
    scene(g, 'storm-door.png', 'LAKE_OF_RAGE', (19, 28), 'left', weather=3)
    g = newgame()
    for f in (76,):
        T.setflag(g, f)
    # B, A, C
    for stand in ((1, 9), (1, 2)):
        F.teleport(g, *map_ids('ROCKET_STATION_1F'), *stand, settle=150)
        g.tick(80)
        set_facing(g, 'left')
        g.press('a', 4, 30)
        T.mash(g, 200, button='b')
    scene(g, 'power.png', 'ROCKET_STATION_1F', (1, 13), 'left')
    g = newgame()
    for f in (76, 77):
        T.setflag(g, f)
    scene(g, 'tank.png', 'ROCKET_STATION_2F', (5, 13), 'up', secs=40)
