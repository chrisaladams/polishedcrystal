#!/usr/bin/env python3
"""Captures the Rocket Conspiracy refinement review frames into docs/route-screens/ and docs/rescue-screens/ and prints the sprite and frame budget (run from
the repository root after `make`). Map and position are placed directly (INJECTED); a sight line, a lamp, the three tank rescues and the outlet are played by input."""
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


def montage(path, ims, cols=6):
    n = min(len(ims), 36)
    W = Image.new('RGB', (160 * cols, 144 * ((n + cols - 1) // cols)), (30, 30, 30))
    for k, im in enumerate(ims[:n]):
        W.paste(im.convert('RGB'), (160 * (k % cols), 144 * (k // cols)))
    W.save(path)


def main():
    os.makedirs('docs/route-screens', exist_ok=True)
    os.makedirs('docs/rescue-screens', exist_ok=True)
    g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=sys.argv[1] if len(sys.argv) > 1 else '/tmp/rocket-capture')
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    T.raise_counter(g, 0, 1)
    w, l = BudgetWatch(g), LagMeter(g)
    menu = {'m': False}
    g.hook('VerticalMenu', lambda *a: menu.__setitem__('m', True))
    shots = []

    def session(answers, mapname, stand, d, limit=3000, every=16):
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

    # the route: a lamp, then a tripwire square stepped on
    session([1], 'SMUGGLERS_ROUTE', (1, 24), 'left')
    F.teleport(g, *map_ids('SMUGGLERS_ROUTE'), 5, 21, settle=90)
    shots.append(g.pb.screen.image.copy())
    F.teleport(g, *map_ids('SMUGGLERS_ROUTE'), 8, 14, settle=90)
    shots.append(g.pb.screen.image.copy())
    session([], 'SMUGGLERS_ROUTE', (4, 3), 'up')
    montage('docs/route-screens/route.png', shots)
    shots.clear()
    # the rescues
    session([1], 'ROCKET_STATION_2F', (5, 11), 'down')
    session([2], 'ROCKET_STATION_2F', (8, 11), 'down')
    session([1], 'ROCKET_STATION_2F', (11, 11), 'down', limit=5000)
    for n in ('ADVF_TANK_1', 'ADVF_TANK_2', 'ADVF_TANK_3'):
        T.setflag(g, C[n])
    F.teleport(g, *map_ids('LAKE_OF_RAGE_OUTLET'), 7, 14, settle=120)
    shots.append(g.pb.screen.image.copy())
    g.press('up', 15, 20)
    for i in range(300):
        g.tick(6)
        if g.rd('wScriptRunning') and i % 3 == 0:
            g.press('a', 3, 3)
        if g.rd('wScriptRunning') and i % 10 == 0:
            shots.append(g.pb.screen.image.copy())
        if not g.rd('wScriptRunning') and i > 20:
            break
    montage('docs/rescue-screens/rescue-and-outlet.png', shots)
    print('Rocket refinement: sprites at most %d of 40, %d of 10 on a line; %d of %d frames missed (%.1f%%)' % (w.max_sprites, w.max_line, l.lag, l.frames, l.percent))


if __name__ == '__main__':
    main()
