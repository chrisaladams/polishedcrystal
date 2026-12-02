#!/usr/bin/env python3
"""Pixel comparison of the 8x8 ROM against the 8x16-overworld ROM (PyBoy; emulator evidence only).

  QA_ROM_A=polishedcrystal-3.2.3.gbc QA_ROM_B=polishedcrystal-obj16-3.2.3.gbc \
  PYTHONPATH=. python3 qa/obj16_compare.py [lead] [outdir]

Both ROMs are driven by the same inputs from the same save (each ROM gets its own cached fixture), screenshots
are compared every few frames, and the OBJ size bit is sampled from the ROM that should be switching it.
Differences are expected only where one OBJ carries a single BG-priority bit (feet in tall grass).
"""
import os
import sys

from PIL import Image, ImageChops

from qa import large_prototype as P
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def boot_same(lead, rom, fixture_rom):
    """`rom` continued from the save `fixture_rom` made, so both ROMs start from the same state and clock."""
    from qa.gb import saves
    from qa.gb.emu import Game

    def build(g):
        F.give_mon(g, C[lead], 50, 1)
    build.__doc__ = 'lead %s level 50 (form 1)' % lead
    path = saves.fixture('large_' + lead.lower(), build, rom=fixture_rom)
    g = Game(rom=rom, sav=path, workdir='/tmp/obj16_compare')
    saves.boot_continue(g, saves.fixture_meta(path)['where'])
    return g


def run(rom, lead, plan, fixture_rom, every=2):
    g = boot_same(lead, rom, fixture_rom)
    F.teleport(g, *map_ids(plan['map']), plan['x'], plan['y'], settle=120)
    frames, bits = [], []
    n = {'f': 0}

    def on(g):
        n['f'] += 1
        if n['f'] % every == 0:
            ps = g.sym['wPlayerStruct'][1]
            key = (g.rd('wMapGroup'), g.rd('wMapNumber'), g.rd('wXCoord'), g.rd('wYCoord'),
                   tuple(g.read(ps + 34 * i + o) for i in range(13) for o in (0, 0x0b, 0x0c, 0x0d, 0x17, 0x18)),
                   g.rd('wPlayerBGMapOffsetX'), g.rd('wPlayerBGMapOffsetY'))
            frames.append((key, g.pb.screen.image.copy()))
            bits.append((g.read(0xff40) >> 2) & 1)
    g.frame_hooks.append(on)
    if os.environ.get('REPEL'):
        g.frame_hooks.append(lambda g: g.wr('wRepelEffect', 255))
    for d, k in plan['moves']:
        g.hold(d, k)
    g.close()
    return frames, bits


def grass_probe(a, b, lead, out):
    """Stand and step in tall grass in both ROMs; compare the player's neighbourhood. The only difference
    expected is the single BG-priority bit of an 8x16 OBJ (feet in grass also covers the head)."""
    from qa.gb import collision
    res = {}
    for name, rom in (('A', a), ('B', b)):
        g = boot_same(lead, rom, a)
        gr, nr = map_ids('ROUTE_29')
        F.teleport(g, gr, nr, 2, 2, settle=60)
        w, h = g.rd('wMapWidth') * 2, g.rd('wMapHeight') * 2
        tiles = [(x, y) for y in range(h) for x in range(w) if collision.tile_collision(g, x, y) == 0x18
                 and all(collision.tile_collision(g, x + dx, y + dy) == 0x18 for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)))]
        x, y = tiles[len(tiles) // 2]
        F.teleport(g, gr, nr, x, y, settle=120)
        g.wr('wRepelEffect', 255)
        shots = []
        for d in ('down', 'up', 'left', 'right', 'down'):
            for _ in range(8):
                g.hold(d, 2)
                g.tick(1)
                shots.append((g.pb.screen.image.copy().convert('RGB'), (g.read(0xff40) >> 2) & 1))
        res[name] = shots
        g.close()
    box = (40, 40, 120, 104)
    n = min(len(res['A']), len(res['B']))
    diffs = []
    for i in range(n):
        d = ImageChops.difference(res['A'][i][0].crop(box), res['B'][i][0].crop(box))
        if d.getbbox():
            diffs.append((i, sum(1 for p in d.getdata() if p != (0, 0, 0))))
    print({'grass_frames': n, 'differing': len(diffs), 'worst_px': max((p for _, p in diffs), default=0),
           'obj16_frames_B': sum(v for _, v in res['B'])})
    if out and diffs:
        os.makedirs(out, exist_ok=True)
        for i, px in sorted(diffs, key=lambda t: -t[1])[:4]:
            W = Image.new('RGB', (80 * 3, 64))
            W.paste(res['A'][i][0].crop(box), (0, 0))
            W.paste(res['B'][i][0].crop(box), (80, 0))
            W.paste(ImageChops.difference(res['A'][i][0].crop(box), res['B'][i][0].crop(box)), (160, 0))
            W.resize((W.width * 4, W.height * 4), Image.NEAREST).save(os.path.join(out, 'grass_%03d_%dpx.png' % (i, px)))


def main(argv):
    lead = argv[1] if len(argv) > 1 else 'PIDGEY'
    out = argv[2] if len(argv) > 2 else None
    a = os.environ.get('QA_ROM_A', os.path.join(ROOT, 'polishedcrystal-3.2.3.gbc'))
    b = os.environ.get('QA_ROM_B', os.path.join(ROOT, 'polishedcrystal-obj16-3.2.3.gbc'))
    if os.environ.get('GRASS'):
        return grass_probe(a, b, lead, out)
    plan = {'map': os.environ.get('MAP', 'ROUTE_29'), 'x': 10, 'y': 8,
            'moves': [('down', 16), ('right', 32), ('up', 32), ('left', 48), ('down', 16)] * 8}
    fa, _bits = run(a, lead, plan, a)
    fb, bits = run(b, lead, plan, a)
    # lag differs between the ROMs, so pair frames by the player's state rather than by time, and compare
    # the player's surroundings (random NPCs elsewhere are not the question)
    box = (24, 24, 136, 120)
    ka = {}
    for key, im in fa:
        ka.setdefault(key, im)
    seen, bad, worst = set(), [], 0
    for key, im in fb:
        if key in seen or key not in ka:
            continue
        seen.add(key)
        d = ImageChops.difference(ka[key].convert('RGB').crop(box), im.convert('RGB').crop(box))
        if d.getbbox():
            px = sum(1 for p in d.getdata() if p != (0, 0, 0))
            bad.append((key, px, ka[key], im))
            worst = max(worst, px)
    print({'paired_states': len(seen), 'identical': len(seen) - len(bad), 'different': len(bad), 'worst_px': worst,
           'obj16_frames': sum(bits), 'obj8_frames': len(bits) - sum(bits)})
    if out and bad:
        os.makedirs(out, exist_ok=True)
        for j, (key, px, ia, ib) in enumerate(sorted(bad, key=lambda t: -t[1])[:6]):
            W = Image.new('RGB', (112 * 3, 96))
            W.paste(ia.convert('RGB').crop(box), (0, 0))
            W.paste(ib.convert('RGB').crop(box), (112, 0))
            W.paste(ImageChops.difference(ia.convert('RGB').crop(box), ib.convert('RGB').crop(box)), (224, 0))
            W.resize((W.width * 3, W.height * 3), Image.NEAREST).save(os.path.join(out, 'diff_%d_%dpx.png' % (j, px)))


if __name__ == '__main__':
    main(sys.argv)
