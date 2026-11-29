#!/usr/bin/env python3
"""Captures the dance-theatre review frames into docs/theatre-screens/ and prints the sprite and frame budget (run from the repository root after `make`).
Map, position and discoveries are placed directly (INJECTED); the seating and the performances are played by input."""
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
from qa.tests import test_theatre as TT

OUT = 'docs/theatre-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/theatre-capture'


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
    g._menu = {'m': False}
    g.hook('VerticalMenu', lambda *a: g._menu.__setitem__('m', True))
    w, l = BudgetWatch(g), LagMeter(g)
    F.teleport(g, *map_ids('DANCE_STAGE'), 8, 12, settle=150)
    shots = [g.pb.screen.image.copy()]
    # a sister's wish, then the three moves of the solution
    for slot, choose in ((1, 1), (4, 2), (2, 4)):
        TT.walk_to(g, TT.sister_x(slot), 9)
        set_facing(g, 'up')
        g.press('a', 4, 30)
        g.tick(40)
        chosen = False
        for i in range(700):
            g.tick(6)
            w.sample()
            running = g.rd('wScriptRunning') != 0
            if g._menu['m']:
                g._menu['m'] = False
                g.tick(20)
                shots.append(g.pb.screen.image.copy())
                if chosen:
                    g.press('b', 4, 30)
                else:
                    for _ in range(choose - 1):
                        g.press('down', 4, 10)
                    g.press('a', 4, 30)
                chosen = True
            elif running and i % 3 == 0:
                g.press('a', 3, 3)
            if running and i % 16 == 0:
                shots.append(g.pb.screen.image.copy())
            if not running and i > 20 and T.flag(g, C['ADVF_THEATRE_DONE']) is not None and (slot != 2 or T.flag(g, C['ADVF_THEATRE_DONE'])):
                break
    montage('rehearsal.png', shots)
    shots.clear()
    # a later performance with every discovery
    for n in ('ADVF_ECHO2_SHAPES', 'ADVF_EMBER_DONE', 'ADVF_STORM_DONE', 'ADVF_COVE_DONE', 'ADVF_VIGIL_DONE', 'ADVF_RUN_DONE', 'ADVF_HALL_LISTENED'):
        T.setflag(g, C[n])
    TT.walk_to(g, 4, 9)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    for i in range(1500):
        g.tick(6)
        w.sample()
        running = g.rd('wScriptRunning') != 0
        if running and i % 3 == 0:
            g.press('a', 3, 3)
        if running and i % 14 == 0:
            shots.append(g.pb.screen.image.copy())
        if not running and i > 30:
            break
    montage('performance.png', shots)
    print('Dance theatre: sprites at most %d of 40, %d of 10 on a line; %d of %d frames missed (%.1f%%)' % (w.max_sprites, w.max_line, l.lag, l.frames, l.percent))


if __name__ == '__main__':
    main()
