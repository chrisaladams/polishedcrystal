#!/usr/bin/env python3
"""How many overworld frames of the 8x16 ROM can actually use 8x16 OBJs? (PyBoy; emulator evidence only)

  QA_ROM=polishedcrystal-obj16-3.2.3.gbc PYTHONPATH=. python3 qa/obj16_survey.py [out.json] [limit]

Visits every map, stands on a walkable tile, samples frames, and records per map the share of frames drawn in
8x16 mode and what kept the others in 8x8: a live sprite animation, or an object whose facing has no 8x16 form
(effects, big dolls, boats, trees, ...), with its sprite id.
"""
import json
import os
import random
import sys

from qa import large_prototype as P
from qa.gb import collision, fixtures as F, mapdata
from qa.gb.consts import map_ids

OBJECT_LENGTH = 34


def causes(g):
    out = []
    base = g.sym['wObjectStructs'][1]
    for i in range(13):
        o = base + OBJECT_LENGTH * i
        sprite, facing = g.read(o), g.read(o + 0x0d)
        if sprite and facing != 255 and facing > 15:
            out.append('facing %d (sprite %02x)' % (facing, sprite))
        elif sprite and facing != 255 and g.read(o + 0x05) & 0x80:  # flags2 bit 7: native-size actor
            out.append('large')
    anim = g.sym['wSpriteAnimationStructs'][1]
    if any(g.read(anim + 16 * i) for i in range(10)):
        out.append('sprite animation')
    return out


def main(argv):
    out = argv[1] if len(argv) > 1 else '/home/user/private_footage/obj16/survey.json'
    limit = int(argv[2]) if len(argv) > 2 else None
    g = P.boot('PIDGEY')
    rng = random.Random(3)
    res = {}
    maps = sorted(mapdata.attributes())[:limit]
    for const in maps:
        try:
            gr, nr = map_ids(const)
            F.teleport(g, gr, nr, 2, 2, settle=30)
            w, h = g.rd('wMapWidth') * 2, g.rd('wMapHeight') * 2
            spots = [(x, y) for y in range(h) for x in range(w) if collision.walkable(g, x, y)]
            if not spots:
                res[const] = {'skip': 'no walkable tile'}
                continue
            x, y = rng.choice(spots)
            F.teleport(g, gr, nr, x, y, settle=60)
            g.wr('wRepelEffect', 255)
            n16 = n = 0
            why = {}
            for _ in range(30):
                g.tick(2)
                n += 1
                n16 += (g.rd('hOBJ16') >> 1) & 1
                for c in causes(g):
                    why[c] = why.get(c, 0) + 1
            res[const] = {'frames': n, 'frames16': n16, 'why': why}
        except Exception as e:  # keep sweeping
            res[const] = {'error': repr(e)[:120]}
    g.close()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(res, open(out, 'w'), indent=1)
    ok = [v for v in res.values() if 'frames' in v]
    full = sum(1 for v in ok if v['frames16'] >= 0.9 * v['frames'])
    none = sum(1 for v in ok if v['frames16'] == 0)
    tot = sum(v['frames'] for v in ok)
    t16 = sum(v['frames16'] for v in ok)
    agg = {}
    for v in ok:
        for k, c in v['why'].items():
            agg[k] = agg.get(k, 0) + c
    print({'maps': len(res), 'sampled': len(ok), 'maps_90pct_8x16': full, 'maps_never_8x16': none,
           'frames_8x16_pct': round(100.0 * t16 / tot, 1) if tot else None,
           'top_blockers': sorted(agg.items(), key=lambda t: -t[1])[:12]})


if __name__ == '__main__':
    main(sys.argv)
