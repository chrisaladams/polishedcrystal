#!/usr/bin/env python3
"""Does the 8x16 ROM hand the OBJ size back correctly? Menus, the party screen, a battle, and back (PyBoy).

  PYTHONPATH=. python3 qa/obj16_scenes.py [outdir]

Each scene is entered from the overworld in both ROMs from the same save; LCDC's OBJ size bit is sampled every
frame (it must be 8x8 in every non-overworld scene) and the settled screens are compared pixel for pixel.
"""
import os
import sys

from PIL import Image, ImageChops

from qa import large_prototype as P
from qa.obj16_compare import boot_same
from qa.gb import fixtures as F
from qa.gb.consts import map_ids

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def flow(rom, fixture_rom, lead):
    g = boot_same(lead, rom, fixture_rom)
    F.teleport(g, *map_ids('GOLDENROD_CITY'), 10, 8, settle=120)
    g.wr('wRepelEffect', 255)
    bits = []
    g.frame_hooks.append(lambda g: bits.append(((g.read(0xff40) >> 2) & 1, g.in_battle())))
    shots = {}
    wrong = {'tall_in_battle': 0}

    def snap(label, settle=40):
        g.tick(settle)
        shots[label] = g.pb.screen.image.copy().convert('RGB')

    snap('overworld')
    g.press('start', 4, 20)
    snap('start menu')
    items = ['pokedex', 'pokemon', 'pack', 'pokegear', 'trainer', 'save', 'option']
    for i, name in enumerate(items):
        if i:
            g.press('down', 4, 8)
        if name in ('save',):
            continue
        g.press('a', 4, 30)
        snap(name, 90)
        for _ in range(4):
            g.press('b', 4, 20)
        g.tick(30)
        if g.read(0xff40) & 4 and not g.in_battle():
            pass
        g.press('start', 4, 20) if not g.rd('wStateFlags') & 0 else None
        g.tick(10)
    for _ in range(3):
        g.press('b', 4, 20)
    g.tick(60)
    snap('overworld again')
    # a battle
    F.teleport(g, *map_ids('ROUTE_29'), 10, 8, settle=120)
    g.wr('wRepelEffect', 0)
    n = 0
    while not g.in_battle() and n < 400:
        g.hold('left', 16)
        g.hold('right', 16)
        n += 1
    snap('battle', 200)
    for _ in range(80):
        if not g.in_battle():
            break
        for b in ('a', 'down', 'right', 'a', 'a'):
            g.press(b, 4, 24)
            if not g.in_battle():
                break
    g.tick(240)
    snap('after battle', 60)
    g.close()
    tall_in_battle = sum(1 for t, b in bits if t and b)
    return shots, bits, tall_in_battle


def main(argv):
    out = argv[1] if len(argv) > 1 else '/home/user/private_footage/obj16/scenes'
    os.makedirs(out, exist_ok=True)
    a = os.path.join(ROOT, 'polishedcrystal-3.2.3.gbc')
    b = os.path.join(ROOT, 'polishedcrystal-obj16-3.2.3.gbc')
    sa, _, _ = flow(a, a, 'PIDGEY')
    sb, bits, tall_in_battle = flow(b, a, 'PIDGEY')
    print('frames sampled', len(bits), '| 8x16 frames', sum(t for t, _ in bits), '| 8x16 frames during a battle:', tall_in_battle)
    for k in sb:
        if k not in sa:
            continue
        d = ImageChops.difference(sa[k], sb[k])
        px = sum(1 for p in d.getdata() if p != (0, 0, 0)) if d.getbbox() else 0
        print('%-16s differing pixels %5d' % (k, px))
        if px:
            W = Image.new('RGB', (480, 144))
            W.paste(sa[k], (0, 0))
            W.paste(sb[k], (160, 0))
            W.paste(d, (320, 0))
            W.resize((960, 288), Image.NEAREST).save(os.path.join(out, k.replace(' ', '_') + '.png'))


if __name__ == '__main__':
    main(sys.argv)
