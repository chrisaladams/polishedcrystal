#!/usr/bin/env python3
"""Captures the Echoes 3 (The Well Before the Well, redesigned) review frames into docs/echo3-screens/ (run from the repository root after `make`).
The map, position and the first stones' state are placed directly (INJECTED); the last stone and the pebble are played by input."""
import os
import sys

sys.path.insert(0, '.')
from PIL import Image
from qa.gb.emu import Game
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests import test_slice0 as T

OUT = 'docs/echo3-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/echo3-capture'


def main():
    os.makedirs(OUT, exist_ok=True)
    g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=WORK)
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    for n in (C['ADVF_ECHO3_G1'], C['ADVF_ECHO3_G2']):
        T.setflag(g, n)
    shots = []

    def play(pos, d, every=70, limit=3000):
        F.teleport(g, *map_ids('WELL_HILL_PAST'), *pos, settle=120)
        shots.append(g.pb.screen.image.copy())
        set_facing(g, d)
        g.press('a', 4, 30)
        started = False
        for i in range(limit // 4):
            g.tick(4)
            if g.rd('wScriptRunning'):
                started = True
            if i % 3 == 0:
                g.press('a', 3, 3)
            if started and i % (every // 4) == 0:
                shots.append(g.pb.screen.image.copy())
            if started and i > 10 and not g.rd('wScriptRunning'):
                break

    play((5, 13), 'right')
    play((7, 17), 'up', every=90)
    n = min(len(shots), 25)
    W = Image.new('RGB', (160 * 5, 144 * ((n + 4) // 5)), (30, 30, 30))
    for k, im in enumerate(shots[:n]):
        W.paste(im.convert('RGB'), (160 * (k % 5), 144 * (k // 5)))
    W.save(os.path.join(OUT, 'echo3-water.png'))


if __name__ == '__main__':
    main()
