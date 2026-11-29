#!/usr/bin/env python3
"""Captures the annex and Archive review frames into docs/archive-screens/ and prints the sprite and frame budget (run from the repository root
after `make`). The map, position and earlier flags are placed directly (INJECTED); the table, the three questions and the answer are played by input
(here under the 'place' reading, with the table laid by menu choices)."""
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

OUT = 'docs/archive-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/archive-capture'


def main():
    os.makedirs(OUT, exist_ok=True)
    g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=WORK)
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    T.raise_counter(g, 0, 1)
    for n in ('ADVF_HALE_MET', 'ADVF_ALPH_INTERP', 'ADVF_INTERP_PLACE'):
        T.setflag(g, C[n])
    watch = BudgetWatch(g)
    lag = LagMeter(g)
    shots = []
    state = {'menu': False, 'queue': []}
    g.hook('VerticalMenu', lambda *a: state.__setitem__('menu', True))

    def play(mapname, stand, d, every=70, limit=3000):
        F.teleport(g, *map_ids(mapname), *stand, settle=120)
        shots.append(g.pb.screen.image.copy())
        set_facing(g, d)
        g.press('a', 4, 30)
        started = False
        for i in range(limit // 4):
            g.tick(4)
            watch.sample()
            if g.rd('wScriptRunning'):
                started = True
            if state['menu'] and state['queue']:
                state['menu'] = False
                g.tick(20)
                shots.append(g.pb.screen.image.copy())
                for _ in range(state['queue'].pop(0) - 1):
                    g.press('down', 4, 10)
                g.press('a', 4, 30)
            elif i % 3 == 0:
                g.press('a', 3, 3)
            if started and i % (every // 4) == 0:
                shots.append(g.pb.screen.image.copy())
            if started and i > 10 and not g.rd('wScriptRunning') and not state['queue']:
                break

    def montage(name, ims, cols=5):
        n = min(len(ims), 30)
        W = Image.new('RGB', (160 * cols, 144 * ((n + cols - 1) // cols)), (30, 30, 30))
        for k, im in enumerate(ims[:n]):
            W.paste(im.convert('RGB'), (160 * (k % cols), 144 * (k // cols)))
        W.save(os.path.join(OUT, name))

    state['queue'] = [5, 1, 1]                         # a wrong try first (Names, Quiet, Quiet)
    play('RUINS_OF_ALPH_ANNEX', (9, 7), 'up', every=120)
    state['queue'] = [5, 4, 3]                         # the place's order: Names, Road, Echo
    play('RUINS_OF_ALPH_ANNEX', (9, 7), 'up', every=120)
    montage('annex-table.png', shots)
    shots.clear()
    T.setflag(g, C['ADVF_TABLE_SOLVED'])
    F.teleport(g, *map_ids('RUINS_OF_ALPH_ARCHIVE'), 9, 19, settle=120)
    shots.append(g.pb.screen.image.copy())
    play('RUINS_OF_ALPH_ARCHIVE', (3, 18), 'right', every=100, limit=600)
    F.teleport(g, *map_ids('RUINS_OF_ALPH_ARCHIVE'), 3, 2, settle=90)
    g.press('left', 14, 20)
    for i in range(60):
        g.tick(30)
        if i % 3 == 0:
            g.press('a', 3, 3)
        if i % 5 == 0:
            shots.append(g.pb.screen.image.copy())
    play('RUINS_OF_ALPH_ARCHIVE', (16, 17), 'up', every=100, limit=2000)
    play('RUINS_OF_ALPH_ARCHIVE', (2, 13), 'up', every=100, limit=800)
    play('RUINS_OF_ALPH_ARCHIVE', (17, 5), 'up', every=100, limit=2000)
    play('RUINS_OF_ALPH_ARCHIVE', (9, 14), 'up', every=100, limit=4000)
    montage('archive.png', shots, cols=6)
    print('Annex and Archive: sprites at most %d of 40, %d of 10 on a line; %d of %d frames missed (%.1f%%)' % (watch.max_sprites, watch.max_line, lag.lag, lag.frames, lag.percent))


if __name__ == '__main__':
    main()
