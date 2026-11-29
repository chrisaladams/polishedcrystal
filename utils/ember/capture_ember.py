#!/usr/bin/env python3
"""Captures the Ember Hollow review frames into docs/ember-screens/ (run from the repository root after `make`).
The chain of tracks, map, position and flags are placed directly (INJECTED); the interactions are played by input."""
import os
import sys

sys.path.insert(0, '.')
from PIL import Image
from qa.gb.emu import Game
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests import test_slice0 as T

OUT = 'docs/ember-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ember-capture'


def montage(name, shots, cols=4, scale=2):
    rows = (len(shots) + cols - 1) // cols
    W = Image.new('RGB', (160 * cols, 144 * rows), (30, 30, 30))
    for k, im in enumerate(shots):
        W.paste(im.convert('RGB'), (160 * (k % cols), 144 * (k // cols)))
    W.resize((160 * cols * scale, 144 * rows * scale), Image.NEAREST).save(os.path.join(OUT, name))


def main():
    os.makedirs(OUT, exist_ok=True)
    g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=WORK)
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    T.raise_counter(g, 0, 1)
    T.raise_counter(g, C['ADVC_TRAIL_ENTEI'], 4)
    shots = []

    def snap(n=1, gap=20):
        for _ in range(n):
            g.tick(gap)
            shots.append(g.pb.screen.image.copy())

    def play(max_frames=1500, every=24, until_map=None):
        """Press A through the script, taking a frame now and then, until the script ends (or the map changes)."""
        started = False
        for i in range(max_frames // 4):
            g.tick(4)
            if g.rd('wScriptRunning'):
                started = True
            if i % 6 == 0:
                g.press('a', 3, 3)
            if i % (every // 4) == 0 and started:
                shots.append(g.pb.screen.image.copy())
            if until_map and (g.rd('wMapGroup'), g.rd('wMapNumber')) == until_map:
                break
            if started and not g.rd('wScriptRunning') and i > 10:
                break

    F.teleport(g, *map_ids('BURNED_TOWER_1F'), 4, 1, settle=120)
    # Eusine's greeting on the way in (a base scene) is read through first
    for _ in range(120):
        g.tick(4)
        g.press('b', 3, 3)
        if not g.rd('wScriptRunning') and _ > 30:
            break
    shots.clear()
    set_facing(g, 'up')
    g.press('a', 4, 30)
    play(until_map=map_ids('EMBER_HOLLOW'))
    g.tick(60)
    F.teleport(g, *map_ids('EMBER_HOLLOW'), 6, 3, settle=90)
    snap()
    g.press('down', 8, 8)
    play()
    montage('ember-descent.png', shots[:12], cols=4)
    shots.clear()
    def talk(x, y, d):
        F.teleport(g, *map_ids('EMBER_HOLLOW'), x, y, settle=60)
        set_facing(g, d)
        g.press('a', 4, 30)
        play(every=40)
        g.tick(40)
    talk(8, 4, 'left')
    talk(3, 9, 'up')
    talk(8, 4, 'left')
    talk(12, 9, 'up')
    talk(8, 4, 'left')
    F.teleport(g, *map_ids('EMBER_HOLLOW'), 8, 13, settle=60)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    shots.clear()
    play(max_frames=2400, every=28)
    F.teleport(g, *map_ids('EMBER_HOLLOW'), 8, 8, settle=90)
    snap()
    montage('ember-ending.png', shots[:20], cols=5, scale=1)


if __name__ == '__main__':
    main()
