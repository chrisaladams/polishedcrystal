#!/usr/bin/env python3
"""Captures the Mt. Mortar training review frames into docs/mortar-screens/ and prints the sprite and frame budget (run from the repository root after
`make`). Map and position are placed directly (INJECTED); the invitation, a stone, the sparring and the finale are played by input."""
import os
import sys

sys.path.insert(0, '.')
from PIL import Image
from qa.gb.emu import Game
from qa.gb import fixtures as F, saves
from qa.gb.budget import BudgetWatch, LagMeter
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests import test_slice0 as T

OUT = 'docs/mortar-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/mortar-capture'


def main():
    os.makedirs(OUT, exist_ok=True)
    g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=WORK)
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    T.raise_counter(g, 0, 1)
    w, l = BudgetWatch(g), LagMeter(g)
    shots = []
    menu = {'m': False}
    g.hook('VerticalMenu', lambda *a: menu.__setitem__('m', True))

    def session(answers, mapname, stand, d, limit=3000, every=14):
        queue = list(answers)
        F.teleport(g, *map_ids(mapname), *stand, settle=90)
        shots.append(g.pb.screen.image.copy())
        set_facing(g, d)
        menu['m'] = False
        g.press('a', 4, 30)
        for i in range(limit // 6):
            g.tick(6)
            w.sample()
            running = g.rd('wScriptRunning') != 0
            if menu['m']:
                menu['m'] = False
                g.tick(20)
                shots.append(g.pb.screen.image.copy())
                a = queue.pop(0) if queue else 0
                if a == 0:
                    g.press('b', 4, 30)
                else:
                    for _ in range(a - 1):
                        g.press('down', 4, 10)
                    g.press('a', 4, 30)
            elif running and i % 3 == 0:
                g.press('a', 3, 3)
            if running and i % every == 0:
                shots.append(g.pb.screen.image.copy())
            if not running and i > 20 and not queue:
                break

    session([1], 'MOUNT_MORTAR_B1F', (16, 5), 'up')                      # Kiyo's invitation
    session([1], 'TRAINING_FALLS', (5, 10), 'right')                    # a stone: the right stance
    T.setflag(g, C['ADVF_MORTAR_S1'])
    T.setflag(g, C['ADVF_MORTAR_S2'])
    T.setflag(g, C['ADVF_MORTAR_S3'])
    session([1, 2, 1, 3, 2], 'TRAINING_FALLS', (11, 5), 'up', limit=6000)   # the sparring (a wrong answer first)
    W = Image.new('RGB', (160 * 6, 144 * ((min(len(shots), 36) + 5) // 6)), (30, 30, 30))
    for k, im in enumerate(shots[:36]):
        W.paste(im.convert('RGB'), (160 * (k % 6), 144 * (k // 6)))
    W.save(os.path.join(OUT, 'training.png'))
    # the room, for the Rock Run
    F.teleport(g, *map_ids('TRAINING_FALLS'), 16, 17, settle=120)
    g.pb.screen.image.save(os.path.join(OUT, 'rock-run.png'))
    print('Mt. Mortar training: sprites at most %d of 40, %d of 10 on a line; %d of %d frames missed (%.1f%%)' % (w.max_sprites, w.max_line, l.lag, l.frames, l.percent))


if __name__ == '__main__':
    main()
