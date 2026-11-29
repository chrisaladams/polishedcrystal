#!/usr/bin/env python3
"""Captures the Echoes 2 (The Fire Night, redesigned) review frames into docs/echo2-screens/ and prints the sprite and frame budget of the night
(run from the repository root after `make`). The map and position are placed directly (INJECTED); each rescue is played by input."""
import os
import sys

sys.path.insert(0, '.')
from PIL import Image
from qa.gb.emu import Game
from qa.gb import fixtures as F
from qa.gb.budget import BudgetWatch, LagMeter
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests import test_slice0 as T

OUT = 'docs/echo2-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/echo2-capture'


def main():
    os.makedirs(OUT, exist_ok=True)
    g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=WORK)
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    shots = []
    watch = BudgetWatch(g)
    lag = LagMeter(g)

    def rescue(pos, d, every=80, limit=2600):
        F.teleport(g, *map_ids('FIRE_TOWER_PAST'), *pos, settle=120)
        shots.append(g.pb.screen.image.copy())
        set_facing(g, d)
        g.press('a', 4, 30)
        started = False
        for i in range(limit // 4):
            g.tick(4)
            watch.sample()
            if g.rd('wScriptRunning'):
                started = True
            if i % 3 == 0:
                g.press('a', 3, 3)
            if started and i % (every // 4) == 0:
                shots.append(g.pb.screen.image.copy())
            if started and i > 10 and not g.rd('wScriptRunning'):
                break

    rescue((4, 13), 'up')
    rescue((12, 13), 'up')
    rescue((8, 10), 'up', every=60, limit=3600)
    print('fire night: sprites at most %d of 40, %d of 10 on a line; %d of %d frames missed (%.1f%%)' % (watch.max_sprites, watch.max_line, lag.lag, lag.frames, lag.percent))
    n = min(len(shots), 30)
    W = Image.new('RGB', (160 * 6, 144 * ((n + 5) // 6)), (30, 30, 30))
    for k, im in enumerate(shots[:n]):
        W.paste(im.convert('RGB'), (160 * (k % 6), 144 * (k // 6)))
    W.save(os.path.join(OUT, 'echo2-rescue.png'))


if __name__ == '__main__':
    main()
