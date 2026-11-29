#!/usr/bin/env python3
"""Captures the Storm Hollow review frames into docs/storm-screens/ (run from the repository root after `make`).
The ledger of strikes, map, position and flags are placed directly (INJECTED); the pads are walked on."""
import os
import sys

sys.path.insert(0, '.')
from PIL import Image
from qa.gb.emu import Game
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests import test_slice0 as T

OUT = 'docs/storm-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/storm-capture'


def montage(name, shots, cols=4, scale=1):
    rows = (len(shots) + cols - 1) // cols
    W = Image.new('RGB', (160 * cols, 144 * rows), (30, 30, 30))
    for k, im in enumerate(shots):
        W.paste(im.convert('RGB'), (160 * (k % cols), 144 * (k // cols)))
    W.resize((160 * cols * scale, 144 * rows * scale), Image.NEAREST).save(os.path.join(OUT, name))


def main():
    os.makedirs(OUT, exist_ok=True)
    g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=WORK)
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    T.raise_counter(g, 0, 1)
    shots = []

    def play(max_frames=1800, every=28):
        started = False
        for i in range(max_frames // 4):
            g.tick(4)
            if g.rd('wScriptRunning'):
                started = True
            if i % 6 == 0:
                g.press('a', 3, 3)
            if started and i % (every // 4) == 0:
                shots.append(g.pb.screen.image.copy())
            if started and not g.rd('wScriptRunning') and i > 10:
                break

    def walk_up_onto(x, y):
        F.teleport(g, *map_ids('STORM_HOLLOW'), x, y + 1, settle=120)
        shots.append(g.pb.screen.image.copy())
        g.press('up', 8, 8)
        play()
        g.tick(30)

    F.teleport(g, *map_ids('STORM_HOLLOW'), 7, 13, settle=200)
    shots.append(g.pb.screen.image.copy())
    g.press('up', 8, 8)
    play()
    montage('storm-arrival.png', shots[:12], cols=4)
    shots.clear()
    for x, y in ((4, 11), (12, 9), (5, 5)):
        walk_up_onto(x, y)
        g.tick(30)
        shots.append(g.pb.screen.image.copy())
    montage('storm-bolts.png', shots[:20], cols=5)
    shots.clear()
    walk_up_onto(11, 4)
    F.teleport(g, *map_ids('STORM_HOLLOW'), 7, 13, settle=200)
    shots.append(g.pb.screen.image.copy())
    montage('storm-ending.png', shots[:20], cols=5)


if __name__ == '__main__':
    main()
