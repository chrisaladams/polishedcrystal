#!/usr/bin/env python3
"""8x16 OBJ feasibility model from real frames (PyBoy shadow OAM; emulator evidence only).

  PYTHONPATH=. python3 qa/obj16_model.py [steps]

Every few frames of gameplay the game's shadow OAM (8x8 mode) is read, and what the same picture would
cost in 8x16 mode is computed by pairing vertically adjacent entries (same x, y+8, same palette/bank/x-flip):
  * entries: pairs + unpaired singles (a single is an 8x16 entry with one blank half)
  * scanline load: every 8x16 entry occupies 16 lines, including a blank half
  * prio_split: pairs whose halves had different BG-priority bits (the feet-in-grass case); in 8x16 mode
    one entry has one priority bit, so these cannot stay independent
The model assumes graphics were repacked so any vertically adjacent pair is available (it is for the
actor sprites; effect tiles need extra blank partner tiles). Nothing here changes the ROM.
"""
import json
import random
import sys

from qa import large_prototype as P
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.tests.test_wild_density import walk_map


def read_oam(g):
    base = g.sym['wShadowOAM'][1]
    out = []
    for i in range(40):
        y, x, t, a = (g.read(base + 4 * i + k) for k in range(4))
        if 0 < y < 160 and 0 < x < 168:
            out.append((y, x, t, a))
    return out


def scan_max(spans):
    lines = [0] * 144
    for top, h in spans:
        for l in range(top - 16, top - 16 + h):
            if 0 <= l < 144:
                lines[l] += 1
    return max(lines), sum(1 for c in lines if c > 10)


def model(ents):
    """-> dict for one frame: 8x8 and modelled 8x16 numbers."""
    used = [False] * len(ents)
    pairs = []
    prio_split = 0
    order = sorted(range(len(ents)), key=lambda i: (ents[i][1], ents[i][0]))
    by = {}
    for i in order:
        by.setdefault((ents[i][1], ents[i][0]), []).append(i)
    for i in order:
        if used[i]:
            continue
        y, x, t, a = ents[i]
        for j in by.get((x, y + 8), []):
            if used[j]:
                continue
            ya, xa, ta, aa = ents[j]
            mask = 0x7f & ~0x80  # compare palette, bank, x-flip (not BG priority)
            if (aa & 0x6f) == (a & 0x6f):
                used[i] = used[j] = True
                pairs.append((y, 16))
                prio_split += (aa & 0x80) != (a & 0x80)
                break
    singles = [(ents[i][0], 16) for i in range(len(ents)) if not used[i]]
    n8 = len(ents)
    l8, over8 = scan_max([(e[0], 8) for e in ents])
    n16 = len(pairs) + len(singles)
    l16, over16 = scan_max(pairs + singles)
    return {'n8': n8, 'n16': n16, 'pairs': len(pairs), 'singles': len(singles), 'line8': l8, 'line16': l16,
            'over8': over8, 'over16': over16, 'prio_split': prio_split}


def sample_run(label, lead, const, steps, planted=False, seed=5, every=6):
    g = P.boot(lead)
    rows = []
    n = {'f': 0}
    P.Planter(g, random.Random(seed)) if planted else None

    def on(g):
        n['f'] += 1
        if n['f'] % every == 0:
            rows.append(model(read_oam(g)))
    g.frame_hooks.append(on)
    walk_map(None, g, const, steps)
    g.close()
    keys = ['n8', 'n16', 'line8', 'line16']
    agg = {k + '_mean': round(sum(r[k] for r in rows) / len(rows), 2) for k in keys}
    agg.update({k + '_max': max(r[k] for r in rows) for k in keys})
    agg['frames_over8_line10'] = sum(1 for r in rows if r['line8'] > 10)
    agg['frames_over16_line10'] = sum(1 for r in rows if r['line16'] > 10)
    agg['frames_n8_ge36'] = sum(1 for r in rows if r['n8'] >= 36)
    agg['frames_n16_ge36'] = sum(1 for r in rows if r['n16'] >= 36)
    agg['prio_split_frames'] = sum(1 for r in rows if r['prio_split'])
    agg['samples'] = len(rows)
    return {'scenario': label, 'lead': lead, 'map': const, **agg}


def main(argv):
    steps = int(argv[1]) if len(argv) > 1 else 70
    cases = [('small follower', 'PIDGEY', 'ROUTE_29', False), ('Charizard follower', 'CHARIZARD', 'ROUTE_29', False),
             ('Charizard + wild Charizard offers', 'CHARIZARD', 'ROUTE_29', True),
             ('Pidgey + wild Charizard offers', 'PIDGEY', 'ROUTE_29', True),
             ('town NPCs, small follower', 'PIDGEY', 'GOLDENROD_CITY', False),
             ('town NPCs, Charizard', 'CHARIZARD', 'GOLDENROD_CITY', False)]
    out = [sample_run(l, lead, m, steps, pl) for l, lead, m, pl in cases]
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main(sys.argv)
