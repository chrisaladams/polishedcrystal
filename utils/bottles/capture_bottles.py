#!/usr/bin/env python3
"""Captures the Cherrygrove bottles review frames into docs/bottles-screens/ and prints the sprite and frame budget (run from the repository root
after `make`). Map, position and earlier flags are placed directly (INJECTED); the third bottle (Lyra) and the cove's last dusk are played by input."""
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

OUT = 'docs/bottles-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/bottles-capture'


def montage(name, ims, cols=6):
    n = min(len(ims), 36)
    W = Image.new('RGB', (160 * cols, 144 * ((n + cols - 1) // cols)), (30, 30, 30))
    for k, im in enumerate(ims[:n]):
        W.paste(im.convert('RGB'), (160 * (k % cols), 144 * (k // cols)))
    W.save(os.path.join(OUT, name))


def main():
    os.makedirs(OUT, exist_ok=True)
    g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=WORK)
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    T.raise_counter(g, 0, 1)
    T.setflag(g, C['ADVF_BOTTLE_1'])
    T.setflag(g, C['ADVF_BOTTLE_2'])
    T.set_hour = None
    g.wr('wRTCHours', 6)
    w, l = BudgetWatch(g), LagMeter(g)
    shots = []

    def run(limit, every):
        started = False
        for i in range(limit // 6):
            g.tick(6)
            w.sample()
            running = g.rd('wScriptRunning') != 0
            started = started or running
            if running and i % 3 == 0:
                g.press('a', 3, 3)
            if running and i % every == 0:
                shots.append(g.pb.screen.image.copy())
            if started and not running and i > 20:
                break

    F.teleport(g, *map_ids('NEW_BARK_TOWN'), 6, 8, settle=60)
    F.teleport(g, *map_ids('CHERRYGROVE_CITY'), 14, 10, settle=150)
    shots.append(g.pb.screen.image.copy())
    set_facing(g, 'up')
    g.press('a', 4, 30)
    run(2500, 12)
    montage('lyra.png', shots)
    shots.clear()
    T.setflag(g, C['ADVF_BOTTLE_LYRA'])
    F.teleport(g, *map_ids('CHERRYGROVE_COVE'), 7, 14, settle=150)
    shots.append(g.pb.screen.image.copy())
    g.press('up', 15, 20)
    run(3500, 14)
    montage('cove.png', shots)
    print('Cherrygrove bottles: sprites at most %d of 40, %d of 10 on a line; %d of %d frames missed (%.1f%%)' % (w.max_sprites, w.max_line, l.lag, l.frames, l.percent))


if __name__ == '__main__':
    main()
