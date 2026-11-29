#!/usr/bin/env python3
"""Captures the Olivine wreck review frames into docs/wreck-screens/ and prints the sprite and frame budget (run from the repository root after `make`).
Map, position, surfing state and earlier flags are placed directly (INJECTED); the plates, the stranded Pokemon and the finale are played by input."""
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

OUT = 'docs/wreck-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/wreck-capture'


def main():
    os.makedirs(OUT, exist_ok=True)
    g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=WORK)
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    T.raise_counter(g, 0, 1)
    for n in ('ADVF_BEACON_LIT', 'ADVF_WRECK_ASKED'):
        T.setflag(g, C[n])
    w, l = BudgetWatch(g), LagMeter(g)
    shots = []

    def act(stand, d, surf=False, every=14, limit=2500, fl=None):
        F.teleport(g, *map_ids('OLIVINE_WRECK'), *stand, settle=90)
        if surf:
            g.wr('wPlayerState', 4)
        shots.append(g.pb.screen.image.copy())
        set_facing(g, d)
        g.press('a', 4, 30)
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
    act((12, 20), 'up', surf=True)                    # toward the plate deck: look at the first deck
    act((5, 19), 'left', surf=True)                   # the Staryu
    act((11, 19), 'up')                               # the first plate and Amphy
    act((3, 11), 'up')                                # the rusted plate
    T.setflag(g, C['ADVF_WRECK_P1'])
    T.setflag(g, C['ADVF_WRECK_P2'])
    T.setflag(g, C['ADVF_WRECK_S1'])
    T.setflag(g, C['ADVF_WRECK_S2'])
    act((13, 3), 'right', limit=4000)                 # the Lanturn, and Jasmine's finale
    W = Image.new('RGB', (160 * 6, 144 * ((min(len(shots), 36) + 5) // 6)), (30, 30, 30))
    for k, im in enumerate(shots[:36]):
        W.paste(im.convert('RGB'), (160 * (k % 6), 144 * (k // 6)))
    W.save(os.path.join(OUT, 'wreck.png'))
    print('Olivine wreck: sprites at most %d of 40, %d of 10 on a line; %d of %d frames missed (%.1f%%)' % (w.max_sprites, w.max_line, l.lag, l.frames, l.percent))


if __name__ == '__main__':
    main()
