#!/usr/bin/env python3
"""Captures the Adventure Album review frames into docs/album-screens/ (run from the repository root after `make`).
Played by input from the Field Book reader at Elm's lab; the flags, the map and the position are placed directly (INJECTED)."""
import os
import sys

sys.path.insert(0, '.')
from PIL import Image
from qa.gb.emu import Game
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests import test_slice0 as T

OUT = 'docs/album-screens'
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/album-capture'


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
    for n in ('FIRST_LIGHT', 'FEATHER', 'BELLS_SILENT', 'BELLS_RESTORED', 'KURT_OVEN', 'LOST_CLUES', 'SAW_RAIKOU'):
        T.setflag(g, C['ADVF_NOTE_' + n])
    T.setflag(g, 2)
    T.setflag(g, 12)
    g.wr('wElmsLabSceneID', 2)
    F.teleport(g, *map_ids('ELMS_LAB'), 6, 2, settle=150)
    g.tick(60)
    set_facing(g, 'up')
    g.press('a', 4, 40)
    g.tick(30)
    g.press('a', 4, 30)
    g.tick(20)
    g.press('a', 4, 30)          # Notes
    shots = []
    for k in range(30):
        g.tick(50)
        shots.append(g.pb.screen.image.copy())
        g.press('a', 4, 30)       # next screen / Next note
    montage('album-reading.png', shots, cols=6)


if __name__ == '__main__':
    main()
