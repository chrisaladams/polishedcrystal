#!/usr/bin/env python3
"""Large-actor survey over every native-size species in the private table (PyBoy).

  python3 qa/large_species.py survey [outdir]   each species as the lead: walk Route 29 in all four
                                                directions, check the span invariants every frame, write
                                                a facing montage (private: outdir stays out of the repo)
  python3 qa/large_species.py multi             several large Pokemon at once: a lead plus wild ones of the
                                                other species offered together; max simultaneous, drops

The art is private; this script only reads the table the overlay build was made from.
"""
import json
import os
import random
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from qa import large_prototype as P
from qa.gb import fixtures as F
from qa.gb.budget import LagMeter, oam_budget
from qa.gb.consts import C, map_ids


def species():
    path = os.path.join(ROOT, 'data', 'sprites', 'large_private.asm')
    out = []
    for m in re.finditer(r'^\tdb (\w+), \w+, (\d+), (\d+), (\d+), ', open(path).read(), re.M):
        out.append({'name': m.group(1), 'k': int(m.group(2)), 'maxents': int(m.group(3)), 'pool': int(m.group(4))})
    return out


def survey(outdir):
    from PIL import Image
    os.makedirs(outdir, exist_ok=True)
    res = []
    for sp in species():
        g = P.boot(sp['name'])
        F.teleport(g, *map_ids('ROUTE_29'), 10, 8, settle=180)
        req = {'calls': 0, 'tiles': 0}
        lag = LagMeter(g)
        bad = []
        g.frame_hooks.append(lambda g: bad.append(g.frame) if not P.invariant_ok(g) else None)
        shots = {}
        # walk each way for a while, then capture a frame while the follower trails
        for d in ('down', 'right', 'up', 'left'):
            for _ in range(2):
                g.hold(d, 16)
            for _ in range(3):
                g.hold(d, 16)
                g.tick(1)
                shots.setdefault(d, []).append(g.pb.screen.image.copy())
        hs = P.heads(g)
        row = {'species': sp['name'], 'k': sp['k'], 'pool': sp['pool'], 'widest_entries': sp['maxents'],
               'heads': hs, 'invariant_violations': len(bad), 'lag_pct': round(lag.percent, 3)}
        res.append(row)
        # montage: follower crops are not isolated here, so keep whole frames (2 per direction)
        W = Image.new('RGB', (160 * 4, 144 * 2))
        for i, d in enumerate(('down', 'right', 'up', 'left')):
            for j, im in enumerate(shots[d][:2]):
                W.paste(im.convert('RGB'), (i * 160, j * 144))
        W.save(os.path.join(outdir, sp['name'].lower() + '_facings.png'))
        g.close()
    print(json.dumps(res, indent=1))
    return res


def multi():
    names = [s['name'] for s in species()]
    out = []
    for lead in names:
        others = [n for n in names if n != lead]
        for const in ('ROUTE_29', 'ROUTE_30', 'NEW_BARK_TOWN'):
            g = P.boot(lead)
            F.teleport(g, *map_ids(const), 10, 8, settle=180)
            planter = P.Planter(g, random.Random(7), species=names, every=24)
            peak = {'heads': 0, 'frames': 0, 'bad': 0, 'max_oam': 0, 'max_line': 0}
            drops = {'n': 0}
            if 'InitSprites.full' in g.sym:
                g.hook('InitSprites.full', lambda _: drops.__setitem__('n', drops['n'] + 1))

            def watch(g):
                peak['frames'] += 1
                peak['heads'] = max(peak['heads'], len(P.heads(g)))
                if not P.invariant_ok(g):
                    peak['bad'] += 1
            g.frame_hooks.append(watch)
            from qa.tests.test_wild_density import walk_map
            samp, rows = walk_map(None, g, const, 700)
            s = samp.summary()
            out.append({'lead': lead, 'map': const, 'planted': planter.planted, 'peak_large': peak['heads'],
                        'invariant_violations': peak['bad'], 'dropped_draws': drops['n'],
                        'visible_mean': s.get('visible_mean'), 'sprites_max': s.get('sprites_max'),
                        'line_max': s.get('line_max')})
            print(json.dumps(out[-1]))
            g.close()
    return out


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'survey'
    if cmd == 'survey':
        survey(sys.argv[2] if len(sys.argv) > 2 else '/home/user/private_footage/species')
    elif cmd == 'multi':
        multi()
