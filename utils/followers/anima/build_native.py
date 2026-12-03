#!/usr/bin/env python3
"""Builds the artwork migration from native_spec.py (private output only; art never enters the repository):
  - REGULAR entries -> gfx/followers_private/<name>.png (16x96, the same conversion as build_regular.py);
  - NATIVE entries  -> atlas_native.json (frame rectangles; make_large.py turns them into the large-actor data).
Writes atlas_native.json (names and cell coordinates only) next to this file.
usage: build_native.py [--write]"""
import json, os, sys
import blocks as B
import build_regular as R
import native_spec as S
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


def main():
    write = '--write' in sys.argv
    out = {'regular': {}, 'native': {}}
    outdir = os.path.join(ROOT, 'gfx/followers_private')
    ims = {g: B.load(g, 2) for g in (1, 2)}
    for name, gen, kind, r, c in S.REGULAR:
        k = 2 if kind == 'T2' else 1
        cl = ({'down': [(r, c), (r, c + 1)], 'up': [(r + 1, c), (r + 1, c + 1)], 'left': [(r, c + 2), (r, c + 3)]}
              if kind == 'T2h' else R.cells(k, r, c))
        out['regular'][name] = dict(gen=gen, kind=kind, row=r, col=c)
        if write:
            os.makedirs(outdir, exist_ok=True)
            img, ncol = R.convert(ims[gen], cl)
            img.save(os.path.join(outdir, name + '.png'))
            out['regular'][name]['colours'] = ncol
    for name, gen, r, c, kind, fr, sd in S.FLOATING:
        cl = S.floating_cells(r, c, kind, fr, sd)
        out['regular'][name] = dict(gen=gen, kind='FLOAT:' + kind, row=r, col=c)
        if write:
            img, ncol = R.convert(ims[gen], cl)
            img.save(os.path.join(outdir, name + '.png'))
            out['regular'][name]['colours'] = ncol
    # Celebi update sheet (128x80): rows 3-4 are the no-highlight set; row 3 = down x2 | left x2, row 4 = up x2 | right x2
    from PIL import Image
    cel = Image.open(os.path.join(B.ART, 'CELEBI_UPDATE', 'CELEBI UPDATE.png')).convert('RGBA')
    out['regular']['celebi'] = dict(gen='celebi_update', kind='T2', row=3, col=0)
    if write:
        cl = {'down': [(3, 0), (3, 1)], 'up': [(4, 0), (4, 1)], 'left': [(3, 2), (3, 3)]}
        img, ncol = R.convert(cel, cl)
        os.makedirs(outdir, exist_ok=True)
        img.save(os.path.join(outdir, 'celebi.png')); out['regular']['celebi']['colours'] = ncol
    for name, gen, dirs in S.NATIVE:
        out['native'][name] = dict(gen=gen, dirs=dirs)
    # species already converted by build_regular.py
    reg = json.load(open(os.path.join(HERE, 'atlas_regular.json')))
    for n, v in reg.items():
        out['regular'].setdefault(n, dict(gen=v['gen'], kind=v['kind'], row=v['row'], col=v['col'], from_='build_regular'))
    if write:
        import orient
        orient.main()
    json.dump(out, open(os.path.join(HERE, 'atlas_native.json'), 'w'), indent=0, sort_keys=True)
    print('regular', len(out['regular']), 'native', len(out['native']))


if __name__ == '__main__':
    main()
