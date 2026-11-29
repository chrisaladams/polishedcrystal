#!/usr/bin/env python3
"""Captures the Echoes 4 (The First Scale) review frames into docs/echo4-screens/ (run from the repository root after `make`).
The map, badge and flags are placed directly (INJECTED); the conversations and the rhythm are played by input."""
import os
import sys

sys.path.insert(0, '.')
from PIL import Image
from qa.gb.emu import Game
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests import test_slice0 as T
from qa.tests.test_slice12 import answer, give_rising_badge

OUT = 'docs/echo4-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/echo4-capture'


def montage(name, shots, cols=5):
    rows = (len(shots) + cols - 1) // cols
    W = Image.new('RGB', (160 * cols, 144 * rows), (30, 30, 30))
    for k, im in enumerate(shots):
        W.paste(im.convert('RGB'), (160 * (k % cols), 144 * (k // cols)))
    W.save(os.path.join(OUT, name))


def main():
    os.makedirs(OUT, exist_ok=True)
    g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=WORK)
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    give_rising_badge(g)
    T.raise_counter(g, 0, 1)
    T.setflag(g, C['ADVF_BREATH_DONE'])
    shots = []
    state = {'listen': False}
    g.hook('BreathListen', lambda *a: state.__setitem__('listen', True))

    def play(max_frames=1500, every=36, stop_on_listen=False):
        started = False
        for i in range(max_frames // 4):
            g.tick(4)
            if g.rd('wScriptRunning'):
                started = True
            if stop_on_listen and state['listen']:
                return
            if i % 3 == 0:
                g.press('a', 3, 3)
            if started and i % (every // 4) == 0:
                shots.append(g.pb.screen.image.copy())
            if started and not g.rd('wScriptRunning') and i > 10 and not stop_on_listen:
                break

    F.teleport(g, *map_ids('DRAGONS_DEN_B1F'), 19, 21, settle=150)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    play(max_frames=900)
    g.tick(120)
    F.teleport(g, *map_ids('DRAGONS_DEN_PAST'), 7, 17, settle=120)
    shots.append(g.pb.screen.image.copy())
    F.teleport(g, *map_ids('DRAGONS_DEN_PAST'), 7, 14, settle=60)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    play(every=60)
    montage('echo4-entry.png', shots[:10])
    shots.clear()
    F.teleport(g, *map_ids('DRAGONS_DEN_PAST'), 9, 11, settle=60)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    play(stop_on_listen=True, every=60)
    answer(g, (50, 50, 90))
    play(max_frames=1800, every=44)
    montage('echo4-rite.png', shots[:20])


if __name__ == '__main__':
    main()
