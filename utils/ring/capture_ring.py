#!/usr/bin/env python3
"""Captures the Ilex kiln ring review frames into docs/ring-screens/ and prints the sprite and frame budget (run from the repository root after `make`)."""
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


def main():
    os.makedirs('docs/ring-screens', exist_ok=True)
    g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=sys.argv[1] if len(sys.argv) > 1 else '/tmp/ring-capture')
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    T.raise_counter(g, 0, 1)
    T.raise_counter(g, C['ADVC_ECHOES'], 2)
    for n in ('ADVF_KURT_PIT', 'ADVF_KURT_FIXED'):
        T.setflag(g, C[n])
    w, l = BudgetWatch(g), LagMeter(g)
    shots = []
    for mapname, stand, d in (('ILEX_FOREST', (8, 31), 'up'), ('ILEX_KILN_RING', (12, 12), 'up')):
        F.teleport(g, *map_ids(mapname), *stand, settle=120)
        shots.append(g.pb.screen.image.copy())
        set_facing(g, d)
        g.press('a', 4, 30)
        for i in range(300):
            g.tick(6)
            w.sample()
            if g.rd('wScriptRunning') and i % 3 == 0:
                g.press('a', 3, 3)
            if g.rd('wScriptRunning') and i % 12 == 0:
                shots.append(g.pb.screen.image.copy())
            if not g.rd('wScriptRunning') and i > 20:
                break
    W = Image.new('RGB', (160 * 4, 144 * ((len(shots) + 3) // 4)), (30, 30, 30))
    for k, im in enumerate(shots):
        W.paste(im.convert('RGB'), (160 * (k % 4), 144 * (k // 4)))
    W.save('docs/ring-screens/ring.png')
    print('Ilex kiln ring: sprites at most %d of 40, %d of 10 on a line; %d of %d frames missed (%.1f%%)' % (w.max_sprites, w.max_line, l.lag, l.frames, l.percent))


if __name__ == '__main__':
    main()
