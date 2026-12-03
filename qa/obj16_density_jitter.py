#!/usr/bin/env python3
"""Route 36 / Route 29 wild density across timing offsets (PyBoy).

The density tests walk a fixed route, but the game's random stream follows frame timing, so one run of a few
spawns is one draw. This repeats the walk with the start delayed by 0..N frames and reports the spread for
the ROMs given (QA_ROMS=a.gbc,b.gbc), to tell a systematic difference from a different draw.

  QA_ROMS=/tmp/std.gbc,/tmp/o16e.gbc PYTHONPATH=. python3 qa/obj16_density_jitter.py [offsets=8] [step=7]
"""
import json
import os
import sys

from qa.gb import saves
from qa.gb.consts import map_ids
from qa.gb.emu import Game
from qa.tests import test_wild_density as T


def one(rom, const, offset):
    path = saves.fixture('smoke_base', T.build, rom=rom)
    g = Game(rom=rom, sav=path, workdir='/tmp/obj16_jitter')
    saves.boot_continue(g, saves.fixture_meta(path)['where'])
    g.tick(offset)
    samp, rows = T.walk_map(None, g, const, 70)
    s = samp.summary()
    land = [r for r in rows if r['cls'] == T.LAND]
    grass = sum(1 for r in land if r['tile'] in (0x14, 0x18, 0x1c))
    g.close()
    return {'visible_mean': s['visible_mean'], 'empty_pct': s['empty_pct'], 'sprites_max': s['sprites_max'],
            'land': len(land), 'grass': grass, 'spawns': len(rows)}


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    step = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    for rom in os.environ['QA_ROMS'].split(','):
        for const in os.environ.get('QA_MAPS', 'ROUTE_29,ROUTE_36').split(','):
            rows = [one(rom, const, i * step) for i in range(n)]
            vm = sum(r['visible_mean'] for r in rows) / n
            gr = sum(r['grass'] for r in rows)
            ld = sum(r['land'] for r in rows)
            print(json.dumps({'rom': os.path.basename(rom), 'map': const, 'visible_mean': round(vm, 2),
                              'grass_share': round(gr / ld, 2) if ld else None, 'land': ld,
                              'spawns': sum(r['spawns'] for r in rows)}), flush=True)
