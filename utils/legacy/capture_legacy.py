#!/usr/bin/env python3
"""Captures the Dragon Legacy review frames into docs/legacy-screens/ and prints the sprite and frame budget of the Hall (run from the repository root
after `make`). The map, position and flags are placed directly (INJECTED); the rite, Lance's arrival, the festival and Silver are played by input."""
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

OUT = 'docs/legacy-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/legacy-capture'


def main():
    os.makedirs(OUT, exist_ok=True)
    g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=WORK)
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    T.raise_counter(g, 0, 1)
    watch = BudgetWatch(g)
    lag = LagMeter(g)
    shots = []

    def play(stand, d, every=70, limit=3500, stop=None):
        F.teleport(g, *map_ids('ELDERS_HALL'), *stand, settle=120)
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

    play((7, 3), 'right', every=100)                      # the Elder and the rite
    for n, x in ((2, 9), (1, 4), (3, 15)):
        play((x, 14), 'up', every=120, limit=1500)         # the torches in order
    def montage(name, ims, cols=5):
        n = min(len(ims), 30)
        W = Image.new('RGB', (160 * cols, 144 * ((n + cols - 1) // cols)), (30, 30, 30))
        for k, im in enumerate(ims[:n]):
            W.paste(im.convert('RGB'), (160 * (k % cols), 144 * (k // cols)))
        W.save(os.path.join(OUT, name))
    montage('legacy-rite.png', shots)
    shots.clear()
    for n in ('ADVF_LEGACY_DUEL',):
        T.setflag(g, C[n])
    play((4, 12), 'left', every=90, limit=5000)           # Clair's question and the festival (the first menu option: she stays)
    F.teleport(g, *map_ids('ELDERS_HALL'), 17, 12, settle=120)
    shots.append(g.pb.screen.image.copy())
    montage('legacy-festival.png', shots)
    print('Elders\' Hall: sprites at most %d of 40, %d of 10 on a line; %d of %d frames missed (%.1f%%)' % (watch.max_sprites, watch.max_line, lag.lag, lag.frames, lag.percent))


if __name__ == '__main__':
    main()
