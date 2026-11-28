#!/usr/bin/env python3
"""Captures the Slice 13 review frames (the Quiet Water) into docs/slice13-screens/ (run from the repository root after `make`)."""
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

capture.OUT = 'docs/slice13-screens'

if __name__ == '__main__':
    os.makedirs(capture.OUT, exist_ok=True)
    os.makedirs(capture.WORK, exist_ok=True)
    g = newgame()
    T.setflag(g, 69)
    starts = []
    bank, addr = g.sym['QuietWait']
    g.pb.hook_register(bank, addr, lambda c: starts.append(g.frame), None)
    F.teleport(g, *map_ids('LAKE_OF_RAGE'), 24, 27, settle=150)
    T.set_hour(g, 6)
    g.tick(100)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    for _ in range(14):
        g.tick(30)
        if starts:
            break
        g.press('a', 4, 10)
    shots = [shot(g)]
    g.tick(580)
    for k in range(120):
        g.tick(4)
        if k % 10 == 0 and len(shots) < 12:
            shots.append(shot(g))
    capture.montage('quiet-water.png', shots, cols=4)
