#!/usr/bin/env python3
"""Captures the Echoes 1 (The Charcoal Seasons, redesigned) review frames into docs/echo1-screens/ (run from the repository root after `make`).
The map and the position are placed directly (INJECTED); every task is played by input."""
import os
import sys

sys.path.insert(0, '.')
from PIL import Image
from qa.gb.emu import Game
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests import test_slice0 as T

OUT = 'docs/echo1-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/echo1-capture'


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
    shots = []

    def work(pos, d, n=3, gap=60, until=None):
        F.teleport(g, *map_ids('ILEX_CLEARING_PAST'), *pos, settle=90)
        shots.append(g.pb.screen.image.copy())
        set_facing(g, d)
        g.press('a', 4, 30)
        got = 0
        for i in range(1500 // 4):
            g.tick(4)
            if i % 3 == 0:
                g.press('a', 3, 3)
            if i % (gap // 4) == 0 and got < n and g.rd('wScriptRunning'):
                shots.append(g.pb.screen.image.copy())
                got += 1
            if i > 12 and not g.rd('wScriptRunning'):
                break

    work((11, 13), 'right', 2)
    work((4, 8), 'up', 1)
    work((15, 8), 'up', 4, 50)
    work((4, 13), 'up', 1)
    work((10, 4), 'up', 4, 60)
    montage('echo1-day.png', shots[:20])


if __name__ == '__main__':
    main()
