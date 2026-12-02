#!/usr/bin/env python3
"""Measure an atlas entry's native frames: occupied 8x8 tiles (= OAM entries without transparent tiles),
unique tiles (with flips), colours. usage: measure_large.py NAME [NAME...]  (needs the private art)"""
import json, os, sys
import numpy as np
import blocks as B
HERE = os.path.dirname(os.path.abspath(__file__))
atlas = json.load(open(os.path.join(HERE, 'atlas.json')))
for n in sys.argv[1:]:
    e = atlas[n]
    for sheet, label in ((2, 'normal'), (4, 'shiny')):
        im = B.load(e['gen'], sheet)
        tot_occ = 0; uniq = set(); cols = set(); rows = []
        for d, frs in e['dirs'].items():
            for r, c, w, h in (frs or []):
                a = np.array(im.crop((c * 16, r * 16, (c + w) * 16, (r + h) * 16)))
                occ = 0
                for ty in range(h * 2):
                    for tx in range(w * 2):
                        t = a[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
                        if t[:, :, 3].any():
                            occ += 1
                            for v in (t, t[:, ::-1], t[::-1], t[::-1, ::-1]):
                                pass
                            uniq.add(t.tobytes())
                            cols |= {tuple(p[:3]) for p in t.reshape(-1, 4) if p[3]}
                rows.append((d, w * 16, h * 16, w * h * 4, occ))
                if d != 'right': tot_occ += occ
        print(n, label, 'frames (dir, w px, h px, tiles in rect, occupied tiles):', rows)
        print('   occupied tiles over down/up/left frames:', tot_occ, 'unique:', len(uniq), 'colours:', len(cols), sorted(cols))
