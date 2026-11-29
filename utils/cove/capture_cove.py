#!/usr/bin/env python3
"""Captures the Suicune cove review frames into docs/cove-screens/ (run from the repository root after `make`).
The map, clock, items and flags are placed directly (INJECTED); the path and the offer are played by input."""
import os
import sys

sys.path.insert(0, '.')
from PIL import Image
from qa.gb.emu import Game
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests import test_slice0 as T
from qa.tests.test_cove import give_water

OUT = 'docs/cove-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/cove-capture'


def montage(name, shots, cols=5):
    rows = (len(shots) + cols - 1) // cols
    W = Image.new('RGB', (160 * cols, 144 * rows), (30, 30, 30))
    for k, im in enumerate(shots):
        W.paste(im.convert('RGB'), (160 * (k % cols), 144 * (k // cols)))
    W.save(os.path.join(OUT, name))


def main():
    os.makedirs(OUT, exist_ok=True)
    g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=WORK)
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    T.raise_counter(g, 0, 1)
    T.setflag(g, C['ADVF_QUIET_DONE'])
    T.set_hour(g, 6)
    shots = []

    def play(max_frames=1800, every=28, until_map=None):
        started = False
        for i in range(max_frames // 4):
            g.tick(4)
            if g.rd('wScriptRunning'):
                started = True
            if i % 6 == 0:
                g.press('a', 3, 3)
            if started and i % (every // 4) == 0:
                shots.append(g.pb.screen.image.copy())
            if until_map and (g.rd('wMapGroup'), g.rd('wMapNumber')) == until_map:
                break
            if started and not g.rd('wScriptRunning') and i > 10:
                break

    F.teleport(g, *map_ids('LAKE_OF_RAGE'), 25, 26, settle=150)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    play(until_map=map_ids('SUICUNE_COVE'))
    g.tick(120)
    F.teleport(g, *map_ids('SUICUNE_COVE'), 7, 13, settle=90)
    shots.append(g.pb.screen.image.copy())
    g.press('up', 8, 8)
    play()
    give_water(g)
    F.teleport(g, *map_ids('SUICUNE_COVE'), 7, 10, settle=90)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    play(max_frames=2400, every=30)
    montage('cove.png', shots[:20])


if __name__ == '__main__':
    main()
