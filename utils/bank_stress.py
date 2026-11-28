#!/usr/bin/env python3
"""Build ROM images that put the game's code and data in banks $80 and up.

The 4 MiB build only matters if the engine works with bank numbers >= $80. The
normal build is 2 MiB, so nothing in it ever runs above bank $7f. This links the
same object files with two different layouts, so that every section of the
game runs from a bank >= $80 in at least one of them:

  hi   the sections `layout.link` pins to banks $01.. are moved up by $80
       (banks $81-$CA); the floating sections fill $01.. (all below $80).
  lo   the pinned sections stay where they are, filler banks fill $4B-$7F, so
       every floating section (maps, scripts, graphics, text, most of the
       engine) goes to $80 and up.

Usage:  python3 utils/bank_stress.py OUTDIR      (after `make`)
Writes  OUTDIR/hi/stress.gbc, OUTDIR/lo/stress.gbc (+ .sym .map), padded to
4 MiB with the real header. Run the QA suites against them with
`QA_ROM=OUTDIR/hi/stress.gbc QA_CACHE=OUTDIR/cache_hi python3 qa/run.py regression`.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


def make_var(name):
    out = subprocess.run(['make', '-pn'], cwd=ROOT, capture_output=True, text=True).stdout
    m = re.search(r'^%s\s*:?=\s*(.*)$' % name, out, re.M)
    return m.group(1).split() if m else []


def header_vars():
    v = {}
    for line in open(os.path.join(ROOT, 'Makefile')):
        m = re.match(r'(TITLE|MCODE|ROMVERSION|FILLER)\s*:=\s*(\S+)', line)
        if m:
            v[m.group(1)] = m.group(2)
    return v


def main():
    out = os.path.abspath(sys.argv[1])
    objs = make_var('crystal_obj')
    hv = header_vars()
    layout = open(os.path.join(ROOT, 'layout.link')).read()
    os.makedirs(out, exist_ok=True)

    def shifted(m):
        return 'ROMX $%02X' % (int(m.group(1), 16) + 0x80)
    open(os.path.join(out, 'layout_hi.link'), 'w').write(
        re.sub(r'^ROMX \$([0-9A-Fa-f]+)', shifted, layout, flags=re.M))
    with open(os.path.join(out, 'fill.asm'), 'w') as f:
        for n in range(0x4B, 0x80):
            f.write('SECTION "stressfill%02X", ROMX, BANK[$%02X]\n\tds $4000, $FF\n' % (n, n))
    subprocess.check_call(['rgbasm', '-o', os.path.join(out, 'fill.o'), os.path.join(out, 'fill.asm')])

    for name, lay, extra in (('hi', os.path.join(out, 'layout_hi.link'), []),
                             ('lo', os.path.join(ROOT, 'layout.link'), [os.path.join(out, 'fill.o')])):
        d = os.path.join(out, name)
        os.makedirs(d, exist_ok=True)
        rom = os.path.join(d, 'stress.gbc')
        subprocess.check_call(['rgblink', '-Wtruncation=1', '-n', rom[:-4] + '.sym', '-m', rom[:-4] + '.map',
                               '-p', hv['FILLER'], '-l', lay, '-o', rom] + objs + extra, cwd=ROOT)
        subprocess.check_call(['rgbfix', '-csjv', '-t', hv['TITLE'], '-i', hv['MCODE'], '-n', hv['ROMVERSION'],
                               '-p', hv['FILLER'], '-k', '01', '-l', '0x33', '-m', 'MBC5+RAM+BATTERY', '-r', '3', rom])
        data = open(rom, 'rb').read()
        top = max(i for i in range(0, len(data), 0x4000) if any(b != 0xff for b in data[i:i + 0x4000])) // 0x4000
        print('%s: %d bytes, cartridge type %#x, ROM size code %#x, highest non-empty bank $%02X' % (
            name, len(data), data[0x147], data[0x148], top))


if __name__ == '__main__':
    main()
