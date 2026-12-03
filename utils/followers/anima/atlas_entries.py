#!/usr/bin/env python3
"""Hand-curated atlas of the Anima_nel sheets: which block is which Pokemon.

Identification was done by eye (see docs/anima-migration.md); nothing is assigned by
silhouette matching. Every entry is (name, gen, row, col, kind, confidence):
  kind 'T2'  2-row block: row r down x4 | left x4, row r+1 up x4 | right x4 (16x16 frames)
  kind 'T1'  1-row block: down x2, up x2, then four side frames (16x16 frames)
  kind dict  explicit layout, for blocks that do not fit (see BIG below)
  confidence 'sure' (unmistakable), 'likely' (shape and colour agree; check the sheet)
Run `python3 atlas_entries.py` to write atlas.json (names and cell coordinates only).
"""
import json, os

REGULAR = [
    ('bulbasaur', 1, 0, 0, 'T2', 'sure'), ('ivysaur', 1, 0, 8, 'T2', 'sure'),
    ('charmander', 1, 0, 24, 'T2', 'sure'), ('charmeleon', 1, 0, 32, 'T2', 'sure'),
    ('squirtle', 1, 0, 56, 'T2', 'sure'), ('wartortle', 1, 0, 64, 'T2', 'sure'),
    ('caterpie', 1, 2, 0, 'T1', 'sure'), ('metapod', 1, 2, 8, 'T1', 'sure'),
    ('butterfree', 1, 2, 16, 'T1', 'sure'), ('weedle', 1, 2, 24, 'T1', 'likely'),
    ('kakuna', 1, 2, 32, 'T1', 'likely'), ('beedrill', 1, 2, 40, 'T1', 'likely'),
    ('zubat', 1, 8, 16, 'T1', 'likely'),
    ('diglett', 1, 10, 0, 'T1', 'sure'), ('dugtrio', 1, 10, 8, 'T1', 'sure'),
    ('meowth', 1, 10, 16, 'T2', 'likely'),
    ('golduck', 1, 10, 48, 'T2', 'likely'),
    ('mankey', 1, 10, 56, 'T2', 'likely'), ('primeape', 1, 10, 64, 'T2', 'likely'),
]


def frames(kind, r, c):
    """-> {dir: [[row, col, w, h], ...]}; right is the mirror of left in the game."""
    if kind == 'T2':
        return {'down': [[r, c + i, 1, 1] for i in range(4)], 'up': [[r + 1, c + i, 1, 1] for i in range(4)],
                'left': [[r, c + 4 + i, 1, 1] for i in range(4)], 'right': [[r + 1, c + 4 + i, 1, 1] for i in range(4)]}
    if kind == 'T1':
        return {'down': [[r, c + i, 1, 1] for i in range(2)], 'up': [[r, c + 2 + i, 1, 1] for i in range(2)],
                'left': [[r, c + 4 + i, 1, 1] for i in range(2)], 'right': [[r, c + 6 + i, 1, 1] for i in range(2)]}
    return kind


# Large Pokemon: frames are bigger than 16x16 and differ by direction.
# Charizard (sheet 1/2 gen 1, rows 0-1, cols 40-47), measured from the sheet:
#   down  2 frames, 16 wide x 32 high (cols 40,41; rows 0-1)
#   up    2 frames, 16 wide x 32 high (cols 42,43; rows 0-1)
#   left  2 frames, 32 wide x 32 high (cols 44-45 and 46-47; rows 0-1); no right (mirror)
BIG = [
    ('charizard', 1, {'down': [[0, 40, 1, 2], [0, 41, 1, 2]], 'up': [[0, 42, 1, 2], [0, 43, 1, 2]],
                      'left': [[0, 44, 2, 1], [0, 46, 2, 1]], 'right': None}, 'sure',
     'native 16x32 down/up, 32x16 side. The pose is airborne (wings spread, tail out): confirm with the owner whether this is a hover pose or a walking pose before it is used for ordinary walking'),
    # Rapidash (sheet 1/2 gen 1, rows 14-15, cols 64-71): the same tall layout as Charizard
    ('rapidash', 1, {'down': [[14, 64, 1, 2], [14, 65, 1, 2]], 'up': [[14, 66, 1, 2], [14, 67, 1, 2]],
                     'left': [[14, 68, 2, 1], [14, 70, 2, 1]], 'right': None}, 'likely',
     'native 16x32 down/up, 32x16 side (flame mane). Layout test species for the large-actor engine'),
    # Persian (rows 10-11, cols 24-39): down/up are 16x32 (tail above the head), the sides are 32x16
    ('persian', 1, {'down': [[10, 24, 1, 2], [10, 25, 1, 2]], 'up': [[10, 28, 1, 2], [10, 29, 1, 2]],
                    'left': [[10, 32, 2, 1], [10, 34, 2, 1]], 'right': None}, 'likely',
     'native 16x32 down/up, 32x16 side (wide). Layout test species for the large-actor engine'),
]


# Celebi update (CELEBI UPDATE.png, 128x80): per 2-row band, 8 cells = normal (down x2, left x2) then
# shiny (same); rows 1-2 are the highlight version, rows 3-4 the no-highlight one used here.
# Row r = down|left, row r+1 = up|right. Colours are applied by the game's palettes; only
# the shapes and the three-tone ordering matter. Marked 'likely': the colours (orange body) differ
# from canon, so check the shape against the existing sprite.
CELEBI = {'gen': 'celebi_update', 'form': None, 'anim': 'walk', 'confidence': 'likely',
          'dirs': {'down': [[3, 0, 1, 1], [3, 1, 1, 1]], 'up': [[4, 0, 1, 1], [4, 1, 1, 1]],
                   'left': [[3, 2, 1, 1], [3, 3, 1, 1]], 'right': [[4, 2, 1, 1], [4, 3, 1, 1]]},
          'native_cells': [1, 1], 'missing': [], 'shiny_cols_offset': 4}


def build():
    out = {}
    for name, gen, r, c, kind, conf in REGULAR:
        out[name] = {'gen': gen, 'form': None, 'anim': 'walk', 'confidence': conf, 'dirs': frames(kind, r, c),
                     'native_cells': [1, 1], 'missing': [] if kind else []}
    for name, gen, dirs, conf, note in BIG:
        out[name] = {'gen': gen, 'form': None, 'anim': 'walk-large (airborne pose?)', 'confidence': conf, 'dirs': dirs,
                     'native_cells': [2, 2], 'missing': [d for d, v in dirs.items() if not v and d != 'right'], 'note': note}
    out['celebi'] = CELEBI
    return out


if __name__ == '__main__':
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'atlas.json')
    json.dump(build(), open(p, 'w'), indent=1, sort_keys=True)
    print(len(build()), 'entries ->', p)
