#!/usr/bin/env python3
"""Link Edition: the persistent rainbow over Route 29 (docs/cinematic-phase2-ho-oh.md).

An analytic arch (six stripes, red outermost, vertical legs) is cut into 8x8 tiles over a 5x3-block canvas of Route 29 (blocks x 23-27, y 3-5: the screen
the player sees at the dawn spot). Tiles that touch the band become new BG tiles (VRAM bank 1, a contiguous free range), drawn with the terrain's flat
color where the band does not cover them, in one of three palettes (BG palettes 3, 4, 6 are unused by Route 29); each 4x4-tile metatile the arch touches
becomes a VARIANT of its base metatile (same tiles elsewhere, same collision) stored under an id no map near Route 29 uses, patched into the decompressed
metatile table and the map's block data at load only while ENGINE_RAINBOW_DAY is set. Writes data/events/rainbow_arch.asm.
"""
import math, sys

W = 30                       # Route 29's width in blocks
BX0, BY0 = 23, 3             # the canvas's first block
CB_W, CB_H = 5, 3            # the canvas, in blocks
CW, CH = CB_W * 32, CB_H * 32
CX, CY = 80.0, 84.0          # the arch's center (canvas pixels)
R_OUT, THICK = 66.0, 14.0       # the band's outer radius and its thickness in pixels (thin)
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
MAX_OPACITY = 1.0
FADE_FROM, FADE_TO = 60.0, 104.0  # canvas rows: the arch is whole above FADE_FROM and has faded away by FADE_TO (the lower ends dissolve into the land)
MIN_PIXELS = 6                   # a tile with fewer band pixels is left as the land
BANK1_FIRST = 0xB0

meta = open('data/tilesets/johto_traditional_metatiles.bin', 'rb').read()
attr = open('data/tilesets/johto_traditional_attributes.bin', 'rb').read()
coll = open('data/tilesets/johto_traditional_collision.bin', 'rb').read()
blk = lambda m: open('maps/%s.ablk' % m, 'rb').read()
route = blk('Route29')
used = set()
for m in ('Route29', 'Route46', 'CherrygroveCity', 'NewBarkTown'):
    used |= set(blk(m))
used_tiles = {((attr[i * 16 + k] >> 3) & 1, meta[i * 16 + k]) for i in used for k in range(16)}
free_ids = [i for i in range(253, 0, -1) if i not in used]
_g0 = open('gfx/tilesets/johto_traditional.johto_common.2bpp.vram0', 'rb').read() if False else open('gfx/tilesets/johto_common.2bpp', 'rb').read()
_g1 = open('gfx/tilesets/johto_traditional.johto_common.2bpp.vram0', 'rb').read()
_g2 = open('gfx/tilesets/johto_traditional.johto_common.2bpp.vram1', 'rb').read()


def base_pixels(bank, tid):
    """The tileset's own 8x8 pixels (shades 0-3) of BG tile tid in VRAM bank `bank`, or None if it is not a tileset tile."""
    if bank == 0 and tid < 128:
        d = _g0[tid * 16:tid * 16 + 16]
    elif bank == 1 and tid < 128:
        d = _g1[tid * 16:tid * 16 + 16]
    elif bank == 1 and tid < 128 + len(_g2) // 16:
        d = _g2[(tid - 128) * 16:(tid - 128) * 16 + 16]
    else:
        return None
    return [[((d[2 * y + 1] >> (7 - x)) & 1) << 1 | ((d[2 * y] >> (7 - x)) & 1) for x in range(8)] for y in range(8)]


def band_pixel(x, y):
    """0 = the land shows, 1-3 = rose, lime, periwinkle: a thin soft band, its opacity (an ordered dither) highest in the middle of its width and lowest at both
    edges, and falling to nothing down the legs; its hue (also dithered between neighbours) running from rose on the outside to periwinkle on the inside."""
    dx, dy = x + 0.5 - CX, y + 0.5 - CY
    d = abs(dx) if dy > 0 else math.hypot(dx, dy)
    u = (R_OUT - d) / THICK
    if not 0 <= u < 1:
        return 0
    fade = 1.0 if y <= FADE_FROM else max(0.0, 1.0 - (y - FADE_FROM) / (FADE_TO - FADE_FROM))
    alpha = min(1.0, MAX_OPACITY * 1.15 * (math.sin(math.pi * u) ** 0.38)) * fade
    if (BAYER[y % 4][x % 4] + 0.5) / 16.0 >= alpha:
        return 0
    q = min(u * 2.3, 2.0)
    lo = int(q)
    frac = min(1.0, max(0.0, (q - lo - 0.3) / 0.4))   # crisper hue steps: the dither mixes neighbours only across the middle of each step
    hue = lo + (1 if (BAYER[(y + 1) % 4][(x + 2) % 4] + 0.5) / 16.0 < frac else 0)
    return 1 + min(hue, 2)


def cell_base(c, r):
    bx, by = c // 4, r // 4
    base = route[(BY0 + by) * W + BX0 + bx]
    q = (r % 4) * 4 + (c % 4)
    return attr[base * 16 + q], meta[base * 16 + q]


def make_tile(c, r):
    """A band tile keeps the land's own pixels: the land's light and mid shades (0, 1) become the band where the dither says so, the darker shades stay as the land (as one
    dark shade); the arch fades into the mean of the two land colors. Palettes: 0 = grass + rose/yellow, 1 = grass + yellow/periwinkle, 2 = road (one land color) + rose, yellow, periwinkle. Pixels are 0 land light, 1 land dark, 2 first hue, 3 second."""
    at, tid = cell_base(c, r)
    pal, bank = at & 7, (at >> 3) & 1
    if pal not in (0, 2):
        return None
    base = base_pixels(bank, tid)
    if base is None or sum(1 for row in base for v in row if v >= 2) > 26:
        return None   # a tile with much dark detail (trees): left alone
    band = [[band_pixel(c * 8 + x, r * 8 + y) if base[y][x] <= 1 else 0 for x in range(8)] for y in range(8)]
    n = sum(1 for row in band for v in row if v)
    if n < MIN_PIXELS:
        return None
    has_c = any(v == 3 for row in band for v in row)
    has_a = any(v == 1 for row in band for v in row)
    rows = []
    if pal == 0:
        palette = 2   # the road: one land color (its speckle is dropped inside these tiles) and all three hues
        for y in range(8):
            rows.append([band[y][x] if band[y][x] else 0 for x in range(8)])
        return palette, rows
    palette = 1 if (has_c and not has_a) else 0
    for y in range(8):
        row = []
        for x in range(8):
            v = band[y][x]
            if v:
                if palette == 1:
                    row.append(2 if v == 2 else 3)           # yellow, periwinkle (rose would be yellow)
                else:
                    row.append(2 if v == 1 else 3)           # rose, yellow (periwinkle would be yellow)
            else:
                row.append(0 if base[y][x] == 0 else 1)   # (shades 1-3 of the land: one dark shade)
        rows.append(row)
    return palette, rows


def pack(rows):
    out = []
    for row in rows:
        lo = sum(((v & 1) << (7 - i)) for i, v in enumerate(row))
        hi = sum((((v >> 1) & 1) << (7 - i)) for i, v in enumerate(row))
        out += [lo, hi]
    return bytes(out)

tiles = []   # (palette, packed bytes)
cells = {}   # (c, r) -> (tile index, xflip)
for r in range(CH // 8):
    for c in range(CW // 8):
        t = make_tile(c, r)
        if t is None:
            continue
        pal, rows = t
        flip = [row[::-1] for row in rows]
        key, keyf = (pal, pack(rows)), (pal, pack(flip))
        if key in tiles:
            cells[(c, r)] = (tiles.index(key), 0)
        elif keyf in tiles:
            cells[(c, r)] = (tiles.index(keyf), 1)
        else:
            tiles.append(key)
            cells[(c, r)] = (len(tiles) - 1, 0)
n = len(tiles)
assert all(((1, BANK1_FIRST + k) not in used_tiles) for k in range(n)), 'bank 1 range not free'
assert BANK1_FIRST + n <= 0x100
PAL_BG = (3, 4, 6)

variants = {}   # (base id, frozenset of cell edits) -> id
blocks = []
metas = []
vid_iter = iter(free_ids)
for by in range(CB_H):
    for bx in range(CB_W):
        edits = {}
        for q in range(16):
            c, r = bx * 4 + q % 4, by * 4 + q // 4
            if (c, r) in cells:
                ti, fl = cells[(c, r)]
                edits[q] = (BANK1_FIRST + ti, 0x08 | PAL_BG[tiles[ti][0]] | (0x20 if fl else 0))
        if not edits:
            continue
        base = route[(BY0 + by) * W + BX0 + bx]
        key = (base, tuple(sorted(edits.items())))
        if key not in variants:
            vid = next(vid_iter)
            variants[key] = vid
            mt = bytearray(meta[base * 16:base * 16 + 16])
            at = bytearray(attr[base * 16:base * 16 + 16])
            for q, (t, a) in edits.items():
                mt[q] = t
                at[q] = (at[q] & ~0x6f & 0xff) | a if False else a | (at[q] & 0x80)
            metas.append((vid, bytes(mt), bytes(at), coll[base * 4:base * 4 + 4]))
        blocks.append(((BY0 + by + 3) * (W + 6) + BX0 + bx + 3, variants[key], base))

out = ['; Generated by utils/cinematic/make_rainbow_arch.py: the persistent rainbow over Route 29. Do not edit.', '',
       'DEF RAINBOW_TILE_FIRST EQU $%02x ; the first BG tile (VRAM bank 1) of the arch' % BANK1_FIRST, 'DEF RAINBOW_TILE_COUNT EQU %d' % n,
       'DEF RAINBOW_BLOCK_COUNT EQU %d' % len(blocks), 'DEF RAINBOW_META_COUNT EQU %d' % len(metas), 'DEF RAINBOW_CELL_COUNT EQU %d' % len(cells),
       'DEF RAINBOW_CANVAS_ROW0 EQU 2 ; the canvas row shown at the top of the screen at the dawn spot', '',
       'RainbowBlocks: ; wOverworldMapBlocks offset (dw), variant metatile id (db), the original block (db)']
for off, vid, base in blocks:
    out.append('\tdw %d\n\tdb %d, %d' % (off, vid, base))
out += ['', 'RainbowMetatiles: ; id, 16 tiles, 16 attributes, 4 collision bytes']
for vid, mt, at, co in metas:
    out.append('\tdb %d' % vid)
    out.append('\tdb ' + ', '.join(str(b) for b in mt))
    out.append('\tdb ' + ', '.join(str(b) for b in at))
    out.append('\tdb ' + ', '.join(str(b) for b in co))
out += ['', 'RainbowTileGFX: ; 2bpp']
for pal, data in tiles:
    out.append('\tdb ' + ', '.join('$%02x' % b for b in data))
out += ['', 'RainbowCells: ; sorted by column, the rightmost first: column, canvas row, tile id, BG attributes (the flight forms the same arch on the screen)']
for (c, r) in sorted(cells, key=lambda k: (-k[0], k[1])):
    ti, fl = cells[(c, r)]
    out.append('\tdb %d, %d, $%02x, $%02x' % (c, r, BANK1_FIRST + ti, 0x08 | PAL_BG[tiles[ti][0]] | (0x20 if fl else 0)))
open('data/events/rainbow_arch.asm', 'w').write('\n'.join(out) + '\n')
print('tiles', n, 'cells', len(cells), 'blocks', len(blocks), 'variants', len(metas), 'ids from', [m[0] for m in metas][:3])
