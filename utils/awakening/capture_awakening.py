#!/usr/bin/env python3
"""Captures the Awakening conclusion review frames into docs/awakening-screens/ and prints the sprite and frame budget (run from the repository root after `make`)."""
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


def main():
    os.makedirs('docs/awakening-screens', exist_ok=True)
    g = Game(rom='polishedcrystal-3.2.3.gbc', workdir=sys.argv[1] if len(sys.argv) > 1 else '/tmp/awakening-capture')
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    T.raise_counter(g, 0, 1)
    for n in ('ADVF_FEATHER_RAIN', 'ADVF_RUN_DONE', 'ADVF_HALL_LISTENED', 'ADVF_LEGACY_DONE', 'ADVF_CLAIR_WENT', 'ADVF_ARCHIVE_DONE', 'ADVF_SIGNAL_OFF',
              'ADVF_THEATRE_DONE', 'ADVF_PARK_DONE', 'ADVF_RING_SEEN', 'ADVF_NOTE_KURT_FIXED', 'ADVF_NOTE_SIGNAL', 'ADVF_NOTE_LEGACY_DONE', 'ADVF_NOTE_ARCHIVE'):
        T.setflag(g, C[n])
    w, l = BudgetWatch(g), LagMeter(g)
    shots = []
    F.teleport(g, *map_ids('TIN_TOWER_ROOF'), 6, 9, settle=120)
    T.set_hour(g, 6)
    g.tick(100)
    g.press('up', 16, 4)
    for i in range(1500):
        g.tick(8)
        w.sample()
        running = g.rd('wScriptRunning') != 0
        if running and i % 3 == 0:
            g.press('a', 3, 3)
        if running and i % 10 == 0:
            shots.append(g.pb.screen.image.copy())
        if T.flag(g, C['ADVF_VIGIL_DONE']) and not running and i > 40:
            break
    # Elm presents the Album
    for n in ('ADVF_NOTE_VIGIL', 'ADVF_ELM_R_VIGIL', 'ADVF_ELM_JOURNAL'):
        T.setflag(g, C[n])
    g.wr('wElmsLabSceneID', 2)
    F.teleport(g, *map_ids('ELMS_LAB'), 5, 4, settle=120)
    e = T.objects_of(g, 'SPRITE_ELM')[0]
    px, py = g.rd('wXCoord'), g.rd('wYCoord')
    F.teleport(g, *map_ids('ELMS_LAB'), px + (e['x'] - 64) // 16, py + (e['y'] - 64) // 16 + 1, settle=60)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    for i in range(500):
        g.tick(8)
        w.sample()
        running = g.rd('wScriptRunning') != 0
        if running and i % 3 == 0:
            g.press('a', 3, 3)
        if running and i % 8 == 0:
            shots.append(g.pb.screen.image.copy())
        if not running and i > 30:
            break
    n = min(len(shots), 48)
    W = Image.new('RGB', (160 * 6, 144 * ((n + 5) // 6)), (30, 30, 30))
    for k, im in enumerate(shots[:n]):
        W.paste(im.convert('RGB'), (160 * (k % 6), 144 * (k // 6)))
    W.save('docs/awakening-screens/conclusion.png')
    print('Awakening conclusion: sprites at most %d of 40, %d of 10 on a line; %d of %d frames missed (%.1f%%)' % (w.max_sprites, w.max_line, l.lag, l.frames, l.percent))


if __name__ == '__main__':
    main()
