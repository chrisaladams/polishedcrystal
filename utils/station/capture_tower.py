#!/usr/bin/env python3
"""Captures the signal-tower review frames into docs/tower-screens/ and prints the sprite and frame budget (run from the repository root after
`make`). Map, position and earlier Station flags are placed directly (INJECTED); the executives (with the records left, so Silver is there),
the lever and Lance are played by input."""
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

OUT = 'docs/tower-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/tower-capture'


def main():
    os.makedirs(OUT, exist_ok=True)
    g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=WORK)
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    T.raise_counter(g, 0, 1)
    T.raise_counter(g, C['ADVC_STATION'], 3)
    for n in ('ADVF_STATION_POWER', 'ADVF_RECORDS_LEFT'):
        T.setflag(g, C[n])
    watch = BudgetWatch(g)
    lag = LagMeter(g)
    shots = []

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
            if i % 3 == 0:
                g.press('a', 3, 3)
            if started and i % (every // 4) == 0:
                shots.append(g.pb.screen.image.copy())
            if started and i > 10 and not g.rd('wScriptRunning'):
                break

    def montage(name, ims, cols=5):
        n = min(len(ims), 30)
        W = Image.new('RGB', (160 * cols, 144 * ((n + cols - 1) // cols)), (30, 30, 30))
        for k, im in enumerate(ims[:n]):
            W.paste(im.convert('RGB'), (160 * (k % cols), 144 * (k // cols)))
        W.save(os.path.join(OUT, name))

    play('ROCKET_STATION_TOWER', (7, 14), 'left', every=100, limit=1500)    # Petrel
    play('ROCKET_STATION_TOWER', (21, 14), 'right', every=100, limit=1500)  # Proton
    play('ROCKET_STATION_TOWER', (14, 13), 'up', every=100, limit=1500)     # Ariana
    play('ROCKET_STATION_TOWER', (12, 10), 'up', every=90, limit=3000)      # Archer and Silver (the records were left)
    montage('executives.png', shots)
    shots.clear()
    play('ROCKET_STATION_TOWER', (14, 8), 'up', every=80, limit=3000)       # the lever
    play('ROCKET_STATION_2F', (9, 10), 'down', every=90, limit=3000)        # Lance
    montage('signal-and-lance.png', shots)
    print('Signal tower: sprites at most %d of 40, %d of 10 on a line; %d of %d frames missed (%.1f%%)' % (watch.max_sprites, watch.max_line, lag.lag, lag.frames, lag.percent))


if __name__ == '__main__':
    main()
