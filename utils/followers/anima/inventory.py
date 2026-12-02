#!/usr/bin/env python3
"""Write inventory.json: every sprite block found by blocks.parse (coordinates only, no art),
marked identified when atlas.json names it, so remaining work is measurable.
Blocks that parse as neither T1 nor T2 (large, wide or flying layouts) are listed as 'irregular' cell runs."""
import json, os
import numpy as np
import blocks as B

HERE = os.path.dirname(os.path.abspath(__file__))
atlas = json.load(open(os.path.join(HERE, 'atlas.json')))
named = {}
for n, e in atlas.items():
    r, c, w, h = e['dirs']['down'][0]
    named[(e['gen'], r, c - (c % 8))] = n
out = {}
for gen in (1, 2):
    bl, left, occ = B.parse(gen, 0.5)
    ent = []
    for k, r, c in bl:
        ent.append({'row': r, 'col': c, 'kind': 'T%d' % k, 'name': named.get((gen, r, c))})
    # irregular cells grouped per 8-column slot and 2-row band
    slots = {}
    for r, c in left:
        slots.setdefault((r // 2 * 2, c // 8 * 8), []).append([r, c])
    irr = [{'row': r, 'col': c, 'cells': len(v)} for (r, c), v in sorted(slots.items())]
    out['gen%d' % gen] = {'regular_blocks': ent, 'irregular_slots': irr,
                          'identified': sum(1 for e in ent if e['name']), 'total_cells': int(occ.sum())}
    print('gen', gen, 'regular', len(ent), 'identified', out['gen%d' % gen]['identified'], 'irregular slots', len(irr))
json.dump(out, open(os.path.join(HERE, 'inventory.json'), 'w'), indent=1)
