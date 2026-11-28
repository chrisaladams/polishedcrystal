#!/usr/bin/env python3
"""Captures the Slice 0 review frames into docs/slice0-screens/ (run from the repository root after `make`).
Everything is played by input where it can be; positions, flags and the clock are placed directly (see qa/tests/test_slice0.py)."""
import os
import sys

sys.path.insert(0, '.')
from PIL import Image
from qa.gb.emu import Game
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests import test_slice0 as T

OUT = 'docs/slice0-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/slice0-capture'


def montage(name, shots, cols=4, scale=2):
    rows = (len(shots) + cols - 1) // cols
    W = Image.new('RGB', (160 * cols, 144 * rows), (30, 30, 30))
    for k, im in enumerate(shots):
        W.paste(im.convert('RGB'), (160 * (k % cols), 144 * (k // cols)))
    W.resize((160 * cols * scale, 144 * rows * scale), Image.NEAREST).save(os.path.join(OUT, name))


def shot(g):
    return g.pb.screen.image.copy()


def newgame():
    g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=WORK)
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    return g


def press_through(g, frames, button='b'):
    T.mash(g, frames, button=button)


def wall_and_notes():
    g = newgame()
    T.raise_counter(g, 0, 1)
    for n in (256, 257, 258, 259, 260, 261, 262, 263):
        T.setflag(g, n)
    T.setflag(g, 2)
    T.setflag(g, 12)
    g.wr('wElmsLabSceneID', 2)
    F.teleport(g, *map_ids('ELMS_LAB'), 6, 2, settle=150)
    g.tick(60)
    shots = [shot(g)]
    set_facing(g, 'up')
    g.press('a', 4, 40)
    g.tick(30)
    shots.append(shot(g))
    g.press('a', 4, 30)
    g.tick(20)
    shots.append(shot(g))        # the Field Notes menu
    g.press('a', 4, 30)
    g.tick(50)
    shots.append(shot(g))        # the first note
    g.press('a', 4, 30)
    g.tick(40)
    g.press('a', 4, 30)
    g.tick(60)
    shots.append(shot(g))
    montage('research-wall-and-field-notes.png', shots)


def feather():
    g = newgame()
    T.raise_counter(g, 0, 1)
    F.teleport(g, *map_ids('ROUTE_29'), 50, 9, settle=150)
    T.set_hour(g, 6)
    g.tick(120)
    shots = [shot(g)]
    g.press('start', 4, 20)
    g.press('down', 4, 12)
    g.press('down', 4, 12)
    g.press('a', 4, 30)
    for _ in range(4):
        g.press('down', 4, 12)
    g.press('a', 4, 30)
    g.tick(20)
    shots.append(shot(g))        # Notes / Rainbow Feather
    g.press('down', 4, 12)
    g.press('a', 4, 30)
    for k in range(5):
        g.tick(12)
        if k in (1, 4):
            shots.append(shot(g))    # the gold pulse, then the text
    montage('rainbow-feather.png', shots, cols=4)


def bells():
    g = newgame()
    T.raise_counter(g, 0, 1)
    shots = []

    def at(mapname, stand, direction, hour=None):
        F.teleport(g, *map_ids(mapname), *stand, settle=150)
        if hour is not None:
            T.set_hour(g, hour)
        g.tick(150)
        set_facing(g, direction)
        g.press('a', 4, 30)
        g.tick(40)
        shots.append(shot(g))
        T.mash(g, 900, button='b')
        g.tick(60)
    at('SPROUT_TOWER_1F', (6, 12), 'up')
    at('SPROUT_TOWER_3F', (11, 4), 'up')
    at('SPROUT_TOWER_3F', (9, 2), 'up')
    at('SPROUT_TOWER_2F', (10, 14), 'down')
    F.teleport(g, *map_ids('SPROUT_TOWER_1F'), 5, 14, settle=150)
    g.tick(150)
    set_facing(g, 'down')
    g.press('a', 4, 30)
    for k in range(12):
        g.tick(15)
        if k in (3, 7, 11):
            shots.append(shot(g))     # the chime
    montage('sprout-tower-bells.png', shots, cols=4)


def alph():
    g = newgame()
    T.raise_counter(g, 0, 1)
    T.setflag(g, 13)
    shots = []
    F.teleport(g, *map_ids('RUINS_OF_ALPH_RESEARCH_CENTER'), 3, 4, settle=150)
    g.tick(120)
    shots.append(shot(g))
    set_facing(g, 'up')
    g.press('a', 4, 30)
    g.tick(60)
    shots.append(shot(g))                     # Hale
    T.mash(g, 1500, button='b')
    F.teleport(g, *map_ids('RUINS_OF_ALPH_OUTSIDE'), 14, 13, settle=150)
    T.set_hour(g, 22)
    g.tick(150)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    for k in range(8):
        g.tick(25)
        if k in (1, 4, 7):
            shots.append(shot(g))             # the hum at night
    T.mash(g, 900, button='b')
    F.teleport(g, *map_ids('RUINS_OF_ALPH_ENTRANCE_CHAMBER'), 3, 1, settle=150)
    g.tick(150)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    T.mash(g, 200, button='b')
    for k in range(10):
        g.tick(12)
        if k in (1, 3, 5, 7, 9):
            shots.append(shot(g))             # the glyph
    montage('alph-part-1.png', shots, cols=4)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    wall_and_notes()
    feather()
    bells()
    alph()
