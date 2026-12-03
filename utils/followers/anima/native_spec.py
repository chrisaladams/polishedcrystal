#!/usr/bin/env python3
"""Hand-curated layouts of the Anima_nel sheets for the species that are not in `atlas_regular.json`.

Names and cell coordinates only (no art). Every entry was identified by eye on the private slot sheets and is re-checked on
the old-versus-new gallery (verify_native.py). Coordinates are (row, col) of the slot's first 16 px cell on the sheet.

Regular 16x16 layouts (converted to gfx/followers_private/<name>.png by build_native.py):
  T2   2-row block: row r = down x4 | left x4, row r+1 = up x4 | right x4 (the right frames are not needed: the game mirrors left)
  T2h  half-width 2-row block: row r = down x2 | left x2, row r+1 = up x2 | right x2
  T1   1-row block: down x2, up x2, left x2, right x2

Native-size layouts (frame rectangles (row, col, w, h) in cells, converted by make_large.py; nothing is scaled):
  A4   down x4 | up x4 of 1 x h cells (the two stored frames of each are used); the side view is in a partner slot
  B11  side slot: left x4 | right x4 of 1 x h cells                  B22  alias of B21
  B21  side slot: left x4 | right x4 of 2 x 1 cells (row 0 / row 1)
  T8   one slot: down x2, up x2, left x2, right x2 of 1 x h cells
  CH   Charizard style: down x2, up x2 of 1 x 2 cells, left x2 of 2 x 1 cells (row r faces one way, row r+1 the other)
  explicit {'down': [...], 'up': [...], 'left': [...]} for the odd ones
"""
import json, os

REGULAR = [
    # gen 1
    ('pidgeotto', 1, 'T1', 2, 56), ('pidgeot', 1, 'T1', 2, 72), ('raticate', 1, 'T2', 2, 88),
    ('parasect', 1, 'T1', 8, 72), ('venomoth', 1, 'T1', 8, 88), ('jigglypuff', 1, 'T2', 8, 0), ('wigglytuff', 1, 'T2', 8, 8),
    ('gloom', 1, 'T2', 8, 48), ('vileplume', 1, 'T2', 8, 56), ('machoke', 1, 'T2', 12, 64), ('ponyta', 1, 'T1', 14, 56),
    ('slowbro', 1, 'T2', 14, 80), ('cloyster', 1, 'T1', 16, 80), ('voltorb', 1, 'T2', 18, 72), ('electrode', 1, 'T2', 18, 80),
    ('chansey', 1, 'T2', 22, 0), ('tangela', 1, 'T2', 22, 8), ('goldeen', 1, 'T1', 22, 48), ('seaking', 1, 'T1', 22, 56),
    ('mr__mime', 1, 'T2', 22, 80), ('jynx', 1, 'T2', 24, 0), ('electabuzz', 1, 'T2', 24, 8), ('eevee', 1, 'T2', 24, 80),
    ('vaporeon', 1, 'T2', 24, 88), ('jolteon', 1, 'T2', 26, 0), ('flareon', 1, 'T2', 26, 8), ('kabuto', 1, 'T1', 26, 40),
    ('dratini', 1, 'T1', 28, 8), ('beedrill', 1, 'T1', 2, 40), ('diglett', 1, 'T1', 10, 0), ('dugtrio', 1, 'T1', 10, 8),
    # gen 2
    ('chikorita', 2, 'T2', 0, 0), ('quilava', 2, 'T2', 0, 40), ('hoothoot', 2, 'T1', 2, 32), ('noctowl', 2, 'T1', 3, 40),
    ('ariados', 2, 'T2', 2, 80), ('chinchou', 2, 'T1', 4, 0), ('pichu', 2, 'T2', 4, 16), ('mareep', 2, 'T2', 4, 72),
    ('bellossom', 2, 'T2', 6, 16), ('sudowoodo', 2, 'T2', 6, 40), ('politoed', 2, 'T1', 6, 48), ('sunkern', 2, 'T1', 6, 88),
    ('yanma', 2, 'T1', 8, 8), ('wooper', 2, 'T2', 8, 16), ('espeon', 2, 'T2', 8, 32), ('umbreon', 2, 'T2', 8, 40),
    ('murkrow', 2, 'T1', 8, 48), ('misdreavus', 2, 'T1', 9, 64), ('teddiursa', 2, 'T2', 12, 64), ('octillery', 2, 'T1', 14, 40),
    ('delibird', 2, 'T2', 14, 56), ('skarmory', 2, 'T1', 14, 64), ('houndour', 2, 'T2', 14, 72), ('stantler', 2, 'T2', 16, 40),
    ('smoochum', 2, 'T2', 16, 72), ('pupitar', 2, 'T1', 18, 72), ('sentret', 2, 'T2', 2, 16), ('qwilfish', 2, 'T1', 12, 24),
    ('lanturn', 2, 'T1', 4, 8), ('bellsprout', 1, 'T2h', 12, 88), ('elekid', 2, 'T2h', 16, 80),
]


# Direction-independent layouts: the sheet draws these with fewer than six conventional walking frames (floating, rotating or
# front-only poses). Existing frames are reused for the missing facings (no new art, nothing scaled): PNG frames
# down, up, left each take the two listed cells. 'all' = the same two cells for every facing; 'front/side' = the first two cells
# for down and up, the next two for left.
FLOATING = [
    ('abra', 1, 12, 24, 'front/side', (0, 1), (4, 5)), ('geodude', 1, 14, 32, 'front/side', (0, 1), (2, 3)),
    ('haunter', 1, 18, 0, 'front/side', (0, 1), (2, 3)), ('kingler', 1, 18, 56, 'front/side', (0, 1), (2, 3)),
    ('koffing', 1, 20, 56, 'all', (0, 1), None), ('weezing', 1, 20, 64, 'all', (0, 1), None),
    ('horsea', 1, 22, 32, 'front/side', (0, 1), (2, 3)), ('seadra', 1, 22, 40, 'front/side', (0, 1), (2, 3)),
    ('staryu', 1, 22, 64, 'all', (0, 1), None), ('starmie', 1, 22, 72, 'all', (0, 1), None),
    ('magikarp', 1, 24, 48, 'all', (0, 1), None), ('porygon', 1, 26, 16, 'front/side', (0, 1), (2, 3)),
    ('mew', 1, 28, 48, 'front/side', (0, 1), (2, 3)),
]


def floating_cells(r, c, kind, fr, sd):
    f = [(r, c + i) for i in fr]
    return {'down': f, 'up': f, 'left': f if kind == 'all' else [(r, c + i) for i in sd]}


def A4(r, c, h=2):
    return {'down': [[r, c, 1, h], [r, c + 1, 1, h]], 'up': [[r, c + 4, 1, h], [r, c + 5, 1, h]]}


def B11(r, c, h=2):
    return {'left': [[r, c, 1, h], [r, c + 1, 1, h]]}


def B22(r, c):
    return B21(r, c)    # kept as an alias: the sheet's side frames are 2 x 1 cells, one row facing each way


def B21(r, c):
    return {'left': [[r, c, 2, 1], [r, c + 2, 2, 1]]}


def T8(r, c, h=2):
    return {'down': [[r, c, 1, h], [r, c + 1, 1, h]], 'up': [[r, c + 2, 1, h], [r, c + 3, 1, h]],
            'left': [[r, c + 4, 1, h], [r, c + 5, 1, h]]}


def CH(r, c):
    return {'down': [[r, c, 1, 2], [r, c + 1, 1, 2]], 'up': [[r, c + 2, 1, 2], [r, c + 3, 1, 2]],
            'left': [[r, c + 4, 2, 1], [r, c + 6, 2, 1]]}


def CH2(r, c):
    """Down x2, up x2 of 1 x 2 cells, left x2 of 2 x 2 cells (a side view taller than 16 px; the other row holds nothing)."""
    return {'down': [[r, c, 1, 2], [r, c + 1, 1, 2]], 'up': [[r, c + 2, 1, 2], [r, c + 3, 1, 2]],
            'left': [[r, c + 4, 2, 2], [r, c + 6, 2, 2]]}


def T2W(r, c):
    return {'down': [[r, c, 2, 1], [r, c + 2, 2, 1]], 'up': [[r + 1, c, 2, 1], [r + 1, c + 2, 2, 1]],
            'left': [[r, c + 4, 2, 1], [r, c + 6, 2, 1]]}


def join(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


NATIVE = [
    # gen 1 (the three already curated in atlas.json - charizard, rapidash, persian - stay there)
    ('venusaur', 1, {'down': [[0, 16, 1, 2], [0, 17, 1, 2]], 'up': [[0, 18, 1, 2], [0, 19, 1, 2]], 'left': [[0, 20, 2, 1], [0, 22, 2, 1]]}),
    ('blastoise', 1, join(A4(0, 72), B11(0, 80))),
    ('arbok', 1, T8(4, 24)),
    ('nidoqueen', 1, join(A4(6, 0), B11(6, 8))),
    ('nidoking', 1, join(A4(6, 32), B11(6, 40))),
    ('ninetales', 1, join(A4(6, 72), B22(6, 80))),
    ('golbat', 1, {'down': [[8, 24, 2, 1], [8, 26, 2, 1]], 'up': [[8, 28, 2, 1], [8, 30, 2, 1]], 'left': [[8, 32, 1, 2], [8, 33, 1, 2]]}),
    ('arcanine', 1, join(A4(10, 80), B22(10, 88))),
    ('alakazam', 1, join(A4(12, 40), B11(12, 48))),
    ('machamp', 1, join(A4(12, 80), B22(12, 72))),
    ('doduo', 1, T8(16, 16)),
    ('dodrio', 1, T8(16, 24)),
    ('dewgong', 1, {'down': [[16, 40, 1, 2], [16, 41, 1, 2]], 'up': [[16, 42, 1, 2], [16, 43, 1, 2]], 'left': [[17, 44, 2, 1], [17, 46, 2, 1]]}),
    ('exeggcute', 1, T8(20, 0)),
    ('exeggutor', 1, T8(20, 8)),
    ('rhydon', 1, join(A4(20, 80), B11(20, 88))),
    ('kangaskhan', 1, join(A4(22, 16), B11(22, 24))),
    ('tauros', 1, join(A4(24, 32), B22(24, 40))),
    ('aerodactyl', 1, CH(26, 56)),
    ('snorlax', 1, join(A4(26, 64), B11(26, 72))),
    ('articuno', 1, CH(26, 80)),
    ('moltres', 1, CH(28, 0)),
    ('dragonite', 1, T8(28, 24)),
    ('mewtwo', 1, join(A4(28, 32), B11(28, 40))),
    # gen 2
    ('meganium', 2, join(A4(0, 16), B11(0, 24))),
    ('typhlosion', 2, join(A4(0, 48), B11(0, 56))),
    ('feraligatr', 2, join(A4(0, 80), {'left': [[2, 8, 2, 2], [2, 10, 2, 2]]})),
    ('lapras', 1, T8(24, 64)),
    ('zapdos', 1, T2W(26, 88)),
    ('mantine', 2, T2W(14, 48)),
    ('furret', 2, {'down': [[2, 26, 1, 2], [2, 27, 1, 2]], 'up': [[2, 24, 1, 2], [2, 25, 1, 2]], 'left': [[2, 30, 1, 1], [2, 31, 1, 1]]}),
    ('crobat', 2, {'down': [[2, 88, 2, 1], [2, 90, 2, 1]], 'up': [[3, 88, 2, 1], [3, 90, 2, 1]], 'left': [[2, 92, 2, 1], [2, 94, 2, 1]]}),
    ('ampharos', 2, join(A4(6, 0), B11(6, 8))),
    ('steelix', 2, {'down': [[10, 80, 1, 1], [10, 81, 1, 1]], 'up': [[10, 82, 1, 1], [10, 83, 1, 1]], 'left': [[10, 84, 2, 1], [10, 86, 2, 1]]}),
    ('ursaring', 2, join(A4(12, 72), B11(12, 80))),
    ('houndoom', 2, join(A4(14, 80), B21(14, 88))),
    ('tyranitar', 2, join(A4(18, 80), B11(18, 88))),
    ('raikou', 2, CH2(18, 16)),
    ('entei', 2, CH2(18, 32)),
    ('suicune', 2, CH2(18, 48)),
    # 2 x 2 cell frames: down x2, up x2, left x2 (right = the right-facing frames, not needed; the game mirrors left)
    ('ho_oh', 2, {'down': [[20, 0, 2, 2], [20, 2, 2, 2]], 'up': [[20, 4, 2, 2], [20, 6, 2, 2]], 'left': [[20, 8, 2, 2], [20, 10, 2, 2]]}),
    ('lugia', 2, {'down': [[20, 16, 2, 2], [20, 18, 2, 2]], 'up': [[20, 20, 2, 2], [20, 22, 2, 2]], 'left': [[20, 24, 2, 2], [20, 26, 2, 2]]}),
]
