#!/usr/bin/env python3
"""Captures the Tide Run review frames into docs/tide-run-screens/ and prints the sprite and frame budget (run from the repository root after `make`).
Map, position, surfing state and the hall choice are placed directly (INJECTED); Chuck, a channel and Lugia's rising (under each hall choice) are
played by input."""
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

OUT = 'docs/tide-run-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/run-capture'
RUN = 'WHIRL_ISLAND_TIDE_RUN'


def montage(name, ims, cols=5):
    n = min(len(ims), 30)
    W = Image.new('RGB', (160 * cols, 144 * ((n + cols - 1) // cols)), (30, 30, 30))
    for k, im in enumerate(ims[:n]):
        W.paste(im.convert('RGB'), (160 * (k % cols), 144 * (k // cols)))
    W.save(os.path.join(OUT, name))


def main():
    os.makedirs(OUT, exist_ok=True)
    watch = lag = None
    first = True
    for choice, tag in (('ADVF_HALL_DISTURBED', 'disturbed'), ('ADVF_HALL_LEFT', 'left'), ('ADVF_HALL_LISTENED', 'listened')):
        g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=WORK + tag)
        F.new_game_to_bedroom(g)
        F.give_mon(g, C['TOTODILE'], 10)
        T.raise_counter(g, 0, 1)
        T.raise_counter(g, C['ADVC_SEA'], 4)
        for n in (choice, 'ADVF_RUN_INIT'):
            T.setflag(g, C[n])
        w, l = BudgetWatch(g), LagMeter(g)
        shots = []
        if first:
            # Chuck, then a channel in a flood
            F.teleport(g, *map_ids(RUN), 9, 29, settle=150)
            shots.append(g.pb.screen.image.copy())
            set_facing(g, 'up')
            g.press('a', 4, 30)
            for i in range(300):
                g.tick(8)
                w.sample()
                if i % 3 == 0:
                    g.press('a', 3, 3)
                if i % 12 == 0 and g.rd('wScriptRunning'):
                    shots.append(g.pb.screen.image.copy())
                if i > 20 and not g.rd('wScriptRunning'):
                    break
            T.setflag(g, C['ADVF_RUN_FLOOD'])
            F.teleport(g, *map_ids(RUN), 10, 22, settle=90)
            g.wr('wPlayerState', 4)
            set_facing(g, 'up')
            g.press('up', 14, 20)
            for i in range(8):
                g.tick(10)
                shots.append(g.pb.screen.image.copy())
            montage('chuck-and-channel.png', shots)
            shots.clear()
            first = False
        for n in ('ADVF_RUN_S1', 'ADVF_RUN_S2'):
            T.setflag(g, C[n])
        F.teleport(g, *map_ids(RUN), 9, 6, settle=150)
        g.wr('wPlayerState', 4)
        shots.append(g.pb.screen.image.copy())
        set_facing(g, 'up')
        g.press('a', 4, 30)
        started = False
        for i in range(700):
            g.tick(6)
            w.sample()
            if g.rd('wScriptRunning'):
                started = True
            if i % 4 == 0:
                g.press('a', 3, 3)
            if started and i % 8 == 0:
                shots.append(g.pb.screen.image.copy())
            if started and i > 20 and not g.rd('wScriptRunning'):
                break
        shots.append(g.pb.screen.image.copy())
        montage('lugia-%s.png' % tag, shots, cols=6)
        print('%s: sprites at most %d of 40, %d of 10 on a line; %d of %d frames missed (%.1f%%)' % (tag, w.max_sprites, w.max_line, l.lag, l.frames, l.percent))


if __name__ == '__main__':
    main()
