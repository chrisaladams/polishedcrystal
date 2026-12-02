#!/usr/bin/env python3
"""Generates the art and data for Ho-Oh's dawn (engine/events/sky_shot.asm, maps/Route29.asm).

Original Ho-Oh art only: its four-level front-view animation frames (gfx/pokemon/ho_oh/front.png) are enlarged 2x with the
pixel-art "Scale2x" rule (colors stay inside the four shades, so every 8x8 tile keeps one 4-color palette), and shrunk for the
far and mid flyers. Writes:

  gfx/cinematics/sky_bg0.png, sky_bg1.png   BG tiles for VRAM bank 0 / 1 (256 tiles each, 16 per row)
  gfx/cinematics/sky_obj.png                sprite tiles (flyers, wind streaks, glints)
  data/events/ho_oh_dawn.asm                the screen maps, palettes and flight paths

Run from the repository root:  python3 utils/cinematic/make_ho_oh_dawn.py
"""
import math
import os
import random
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(ROOT, 'gfx', 'pokemon', 'ho_oh', 'front.png')
GRAY = [255, 170, 85, 0]          # shade 0..3 as the PNGs store them (rgbgfx: lightest = color 0)

HERO_FRAMES = [0, 2]              # two animation frames of the front sprite: the flap (map 1 on BG map 0, map 2 on BG map 1, swapped by LCDC)
HERO_COL, HERO_ROW = 3, 2         # the hero's top-left tile on the 20x18 screen (14x14 tiles = 112x112 px)
def band(row):
    """Four sky bands (BG palettes 0 to 3): rows 0-3, 4-7, 8-11 and 12-17 (the horizon band, tall, so the whole tail sits in one)."""
    return min(3, row // 4)


TAIL_COLS = range(3, 11)           # the tail feathers: hero tile rows 11 to 13 in these columns take palettes 4 (green) and 5 (blue); the rest of the hero, beak and wing tips
                                   # included, keeps the warm plumage whichever band it is over


def shades(img):
    px = img.load()
    inv = {v: i for i, v in enumerate(GRAY)}
    return [[inv[px[x, y]] for x in range(img.width)] for y in range(img.height)]


def hero_shades(frame):
    """Outside white -> 0 (the sky shows), inside white -> 1 (cream), light -> 2, mid and dark -> 3."""
    h, w = len(frame), len(frame[0])
    outside = [[False] * w for _ in range(h)]
    stack = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    while stack:
        x, y = stack.pop()
        if 0 <= x < w and 0 <= y < h and not outside[y][x] and frame[y][x] == 0:
            outside[y][x] = True
            stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    m = {0: 1, 1: 2, 2: 3, 3: 3}
    return [[0 if outside[y][x] else m[frame[y][x]] for x in range(w)] for y in range(h)]


def scale2x(a):
    h, w = len(a), len(a[0])
    out = [[0] * (w * 2) for _ in range(h * 2)]
    for y in range(h):
        for x in range(w):
            p = a[y][x]
            up = a[y - 1][x] if y > 0 else p
            dn = a[y + 1][x] if y < h - 1 else p
            lf = a[y][x - 1] if x > 0 else p
            rt = a[y][x + 1] if x < w - 1 else p
            e1 = e2 = e3 = e4 = p
            if lf == up and lf != dn and up != rt:
                e1 = up
            if up == rt and up != lf and rt != dn:
                e2 = rt
            if dn == lf and dn != rt and lf != up:
                e3 = lf
            if rt == dn and rt != up and dn != lf:
                e4 = dn
            out[2 * y][2 * x], out[2 * y][2 * x + 1], out[2 * y + 1][2 * x], out[2 * y + 1][2 * x + 1] = e1, e2, e3, e4
    return out


def box_down(a, f):
    """Shrink by an integer factor: the average shade, kept to four levels, anything under a quarter coverage transparent."""
    h, w = len(a) // f, len(a[0]) // f
    out = [[0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            cells = [a[y * f + j][x * f + i] for j in range(f) for i in range(f)]
            cover = sum(1 for c in cells if c) / len(cells)
            if cover < 0.34:
                out[y][x] = 0
            else:
                m = sum(c for c in cells if c) / max(1, sum(1 for c in cells if c))
                out[y][x] = max(1, min(3, round(m)))
    return out


def tiles_of(a, tw, th):
    """8x8 tiles (as tuples of 64 shades) of a 2D shade array, row-major."""
    return [[tuple(a[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8)) for tx in range(tw)] for ty in range(th)]


def flip(t, h=False, v=False):
    rows = [t[i * 8:(i + 1) * 8] for i in range(8)]
    if v:
        rows = rows[::-1]
    if h:
        rows = [r[::-1] for r in rows]
    return tuple(x for r in rows for x in r)


class TileBank:
    """Unique tiles, with flip matches; index 0 is the empty tile."""

    def __init__(self):
        self.tiles = [tuple([0] * 64)]
        self.index = {self.tiles[0]: 0}

    def add(self, t):
        """Returns (index, hflip, vflip)."""
        for hf in (False, True):
            for vf in (False, True):
                k = flip(t, hf, vf)
                if k in self.index:
                    return self.index[k], hf, vf
        self.tiles.append(t)
        self.index[t] = len(self.tiles) - 1
        return len(self.tiles) - 1, False, False


def write_sheet(path, tiles, per_row=16, min_tiles=0):
    n = max(len(tiles), min_tiles)
    rows = (n + per_row - 1) // per_row
    img = Image.new('L', (per_row * 8, rows * 8), 255)
    px = img.load()
    for i in range(n):
        t = tiles[i] if i < len(tiles) else tuple([0] * 64)
        for y in range(8):
            for x in range(8):
                px[(i % per_row) * 8 + x, (i // per_row) * 8 + y] = GRAY[t[y * 8 + x]]
    img.save(path)


def rgb(r, g, b):
    return 'RGB %2d, %2d, %2d' % (r, g, b)


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def main():
    sheet = Image.open(SRC).convert('L')
    frames = [shades(sheet.crop((0, 56 * i, 56, 56 * (i + 1)))) for i in range(5)]
    bank = TileBank()                       # BG tiles: the sky's own, then the hero's
    # ---- the sky: tile 0 empty; clouds (color 1 glow, color 2 body) and glints
    rnd = random.Random(29)
    def strip(width, peak, base, seed):
        """A flat-bottomed lens of cloud, `width` px wide, cut into 8x8 tiles (color 1 only)."""
        r2 = random.Random(seed)
        cols = []
        for x in range(width):
            prof = math.sin(math.pi * (x + 0.5) / width) ** 0.8
            cols.append(max(1, round(peak * prof + r2.uniform(-0.6, 0.6))))
        tiles_ = []
        for t in range(width // 8):
            tl = [0] * 64
            for x in range(8):
                for y in range(base - cols[t * 8 + x] + 1, base + 1):
                    if 0 <= y < 8:
                        tl[y * 8 + x] = 1
            tiles_.append(tuple(tl))
        return tiles_
    cloud_sets = [strip(24, 5, 5, 11), strip(24, 4, 6, 12), strip(16, 4, 5, 13), strip(32, 5, 5, 14)]
    cloud_sets = [[bank.add(t)[0] for t in cs] for cs in cloud_sets]
    glint = [0] * 64
    glint[3 * 8 + 3] = 1
    glint_idx = bank.add(tuple(glint))[0]
    sky_map = [[0] * 20 for _ in range(18)]
    sky_attr = [[band(y) for x in range(20)] for y in range(18)]
    # clouds low along the horizon rows and a few high ones, in strings of two to three tiles
    spots = [(1, 14), (9, 15), (15, 13), (0, 9), (17, 6), (6, 1), (13, 2), (2, 4), (16, 16), (8, 17)]
    for (cx, cy) in spots:
        cs = rnd.choice(cloud_sets)
        for k, idx in enumerate(cs):
            if cx + k < 20:
                sky_map[cy][cx + k] = idx
    for _ in range(14):
        sky_map[rnd.randrange(0, 8)][rnd.randrange(0, 20)] = glint_idx if rnd.random() < 0.8 else 0
    # ---- the hero, per flap frame: a full 20x18 map (sky where the hero tile is empty)
    maps = [(sky_map, sky_attr)]
    for f in sorted(set(HERO_FRAMES)):
        big = scale2x(hero_shades(frames[f]))
        tl = tiles_of(big, 14, 14)
        m = [row[:] for row in sky_map]
        a = [row[:] for row in sky_attr]
        for ty in range(14):
            for tx in range(14):
                t = tl[ty][tx]
                if not any(t):
                    continue
                idx, hf, vf = bank.add(t)
                sy, sx = HERO_ROW + ty, HERO_COL + tx
                m[sy][sx] = idx & 0xff
                pal = band(sy)
                if ty >= 11 and tx in TAIL_COLS:
                    pal = 4 if ty <= 12 else 5
                a[sy][sx] = pal | (0x08 if idx > 255 else 0) | (0x20 if hf else 0) | (0x40 if vf else 0)
        maps.append((m, a))
    # a tile index above 255 goes to VRAM bank 1 (attribute bit 3); the map byte is idx & 255
    tiles = bank.tiles
    print('BG tiles:', len(tiles), '(bank 0: %d, bank 1: %d)' % (min(len(tiles), 256), max(0, len(tiles) - 256)))
    assert len(tiles) <= 512
    write_sheet(os.path.join(ROOT, 'gfx', 'cinematics', 'sky_bg0.png'), tiles[:256], min_tiles=256)
    write_sheet(os.path.join(ROOT, 'gfx', 'cinematics', 'sky_bg1.png'), tiles[256:], min_tiles=16)
    # ---- sprite tiles: far flyer (2x2, three wing frames), mid flyer (4x4, three wing frames), wind streak, glint
    obj = TileBank()
    obj.tiles = [tuple([0] * 64)]
    obj.index = {obj.tiles[0]: 0}
    obj_tiles = []
    far_base = mid_base = None

    def alloc(grid):
        base = len(obj_tiles)
        for row in grid:
            for t in row:
                obj_tiles.append(t)
        return base
    wing_src = [0, 1, 2]
    far_frames, mid_frames = [], []
    for f in wing_src:
        h = hero_shades(frames[f])
        mid = box_down(h, 2)[:28]                       # 28x28 -> padded to 32x32
        mid = [r + [0] * 4 for r in mid] + [[0] * 32 for _ in range(4)]
        # mid: shift down 2 px so it is centred
        far = box_down(h, 4)                             # 14x14 -> 16x16
        far = [r + [0] * 2 for r in far] + [[0] * 16 for _ in range(2)]
        mid_frames.append(tiles_of(mid, 4, 4))
        far_frames.append(tiles_of(far, 2, 2))
    far_base = len(obj_tiles)
    for g in far_frames:
        alloc(g)
    mid_base = len(obj_tiles)
    for g in mid_frames:
        alloc(g)
    streak_idx = len(obj_tiles)
    st = [0] * 64
    for x in range(1, 8):
        st[3 * 8 + x] = 1 if x < 3 else 2
    obj_tiles.append(tuple(st))
    glint_obj = len(obj_tiles)
    g = [0] * 64
    for k in range(8):
        g[3 * 8 + k] = 2 if k not in (3, 4) else 3
        g[k * 8 + 3] = 2 if k not in (3, 4) else 3
    obj_tiles.append(tuple(g))
    print('OBJ tiles:', len(obj_tiles))
    assert len(obj_tiles) <= 128
    write_sheet(os.path.join(ROOT, 'gfx', 'cinematics', 'sky_obj.png'), obj_tiles, min_tiles=16)
    # ---- palettes
    def pick4(c):
        return [c[0], c[2], c[3], c[5]]

    def band_set(colors, hero, tail=None):
        """8 BG palettes: 0-3 the four bands (color 0 the band's sky, 1 to 3 the cloud glow / the plumage), 4 and 5 the green and blue tail feathers
        over the horizon band's sky, 6 and 7 spares."""
        colors, hero = pick4(colors), pick4(hero)
        pals = [[colors[b]] + hero[b] for b in range(4)]
        if tail is None:
            tail = [hero[3], hero[3]]
        pals += [[colors[3]] + tail[0], [colors[3]] + tail[1]]
        pals += [pals[3][:], pals[3][:]]
        return pals
    cream, gold, red = (31, 30, 20), (31, 22, 6), (22, 3, 3)
    dark = (3, 2, 6)
    hero_col = [[cream, gold, red]] * 6

    def cloudy(colors):
        return [[lerp(c, (31, 31, 31), 0.55), lerp(c, (0, 0, 8), 0.5), lerp(c, (0, 0, 8), 0.7)] for c in colors]
    # a rainbow of plumage: head and wings gold, the body red, the tail running green to blue
    hero_rainbow = [[(31, 31, 22), (31, 24, 6), (24, 4, 2)]] * 6
    tail_rainbow = [[(26, 31, 22), (8, 26, 10), (4, 12, 8)], [(22, 27, 31), (8, 16, 31), (8, 6, 22)]]
    tail_sil = [[(10, 7, 19), (5, 3, 12), (2, 1, 7)]] * 2
    sil = [[(10, 7, 19), (5, 3, 12), (2, 1, 7)]] * 6
    pre = [(2, 2, 10), (3, 3, 13), (5, 5, 17), (8, 7, 20), (12, 9, 22), (16, 11, 22)]
    warm1 = [(4, 4, 14), (7, 6, 18), (12, 9, 22), (18, 12, 22), (24, 15, 20), (28, 18, 16)]
    sunrise = [(10, 17, 31), (14, 21, 31), (20, 26, 31), (28, 29, 28), (31, 27, 17), (31, 21, 11)]
    peak = [(14, 22, 31), (20, 27, 31), (28, 30, 31), (31, 31, 27), (31, 29, 18), (31, 24, 12)]
    spectrum = [(31, 3, 3), (31, 14, 2), (31, 28, 3), (4, 28, 8), (4, 14, 31), (18, 6, 28)]
    sets = {}
    sets['PRE'] = band_set(pre, cloudy(pre))
    sets['WARM'] = band_set(warm1, cloudy(warm1))
    for k in range(6):
        sets['RAINBOW%d' % k] = band_set([spectrum[(b + k) % 6] for b in range(6)], sil)
    sets['SIL'] = band_set(sunrise, sil, tail_sil)
    sets['REVEAL'] = band_set(sunrise, hero_rainbow, tail_rainbow)
    sets['PEAK'] = band_set(peak, hero_rainbow, tail_rainbow)
    sets['FLASH'] = band_set([(31, 31, 31)] * 6, [[(31, 31, 31)] * 3] * 6, [[(31, 31, 31)] * 3] * 2)
    late = [lerp(c, (31, 31, 26), 0.45) for c in sunrise]
    sets['LATE'] = band_set(late, cloudy(late))
    obj_sets = {}
    obj_sets['SIL'] = [[(0, 0, 0), (6, 4, 12), (4, 2, 9), (2, 1, 6)], [(0, 0, 0), (31, 31, 26), (31, 28, 14), (31, 31, 31)]] + [[(0, 0, 0)] * 4] * 6
    obj_sets['GLOW'] = [[(0, 0, 0), (31, 24, 12), (31, 12, 4), (22, 3, 3)], [(0, 0, 0), (31, 31, 26), (31, 28, 14), (31, 31, 31)]] + [[(0, 0, 0)] * 4] * 6
    # ---- palette tracks: sets (64 bytes each) played one after another, each held for a number of frames
    def mix(pa, pb, t):
        return [[lerp(pa[i][j], pb[i][j], t) for j in range(4)] for i in range(8)]

    def fade_track(a, b, n):
        return [mix(a, b, (k + 1) / n) for k in range(n)]
    spec_ph = [(31, 3, 3), (31, 14, 2), (31, 28, 3), (4, 28, 8), (4, 14, 31), (18, 6, 28)]

    def spectrum_at(x):
        x = x % 6
        i = int(x)
        return lerp(spec_ph[i], spec_ph[(i + 1) % 6], x - i)
    rainbow = []
    for k in range(24):
        amp = min(1.0, (k + 1) / 6) if k < 22 else (24 - k) / 3
        colors = [lerp(warm1[b], spectrum_at(b * 0.9 + k * 0.25), 0.8 * amp) for b in range(6)]
        rainbow.append(band_set(colors, cloudy(colors)))
    tracks = {}
    tracks['APPROACH'] = (fade_track(sets['PRE'], sets['WARM'], 16), 9)
    tracks['RAINBOW'] = (rainbow, 5)
    tracks['BLOOM'] = (fade_track(sets['SIL'], sets['REVEAL'], 16) + fade_track(sets['REVEAL'], sets['PEAK'], 6) + fade_track(sets['PEAK'], sets['REVEAL'], 6), 2)
    tracks['HOVER'] = (fade_track(sets['REVEAL'], sets['PEAK'], 10) + fade_track(sets['PEAK'], sets['REVEAL'], 10), 8)
    tracks['DEPART'] = (fade_track(sets['REVEAL'], sets['LATE'], 20), 7)
    # ---- the flight paths (x, y of the sprite's top-left corner, kind 0 far / 1 mid / 2 hidden, wing frame)
    def wing(frame, period):
        return [0, 1, 2, 1][(frame // period) % 4]
    path_a = []     # approach: a far speck climbs out of the horizon glow and grows
    n = 150
    for i in range(n):
        t = i / (n - 1)
        x = 128 - 40 * t
        y = 96 - 52 * (1 - (1 - t) ** 2)
        kind = 0 if t < 0.55 else 1
        if kind == 1:
            x -= 8
            y -= 6
        path_a.append((round(x), round(y), kind, wing(i, 6 if kind == 0 else 5), round(-10 * t * t)))
    path_b = []     # the rainbow: the mid flyer sweeps to the middle, ready for the reveal
    n = 120
    for i in range(n):
        t = i / (n - 1)
        ease = t * t * (3 - 2 * t)
        x = 72 - 8 * ease - 0
        y = 52 + 6 * ease + 2 * math.sin(i / 7.0)
        path_b.append((round(x), round(y), 1, wing(i, 4), round(-10 + 3 * math.sin(i / 11.0))))
    path_c = []     # the departure: it rises, shrinks to a speck and leaves over the top
    n = 150
    for i in range(n):
        t = i / (n - 1)
        x = 64 + 44 * t + 4 * math.sin(i / 9.0)
        y = 58 - 76 * (t ** 1.6)
        kind = 1 if t < 0.5 else 0
        if kind == 1:
            pass
        else:
            x += 8
            y += 8
        path_c.append((round(x), round(y), kind if y > -16 else 2, wing(i, 6), round(-4 * t)))
    # the flyover: the mid flyer crossing the live map (scene_flyover): left across the row above the player, then right across the row below
    path_d, path_e = [], []
    n = 150
    for i in range(n):
        t = i / (n - 1)
        path_d.append((round(176 - 216 * t), round(40 + 5 * math.sin(i / 10.0)), 1, wing(i, 5), 0))
    n = 100
    for i in range(n):
        t = i / (n - 1)
        path_e.append((round(-40 + 216 * t), round(88 + 4 * math.sin(i / 9.0)), 1, wing(i, 4), 0))
    # ---- write the asm
    lines = ['; Generated by utils/cinematic/make_ho_oh_dawn.py: Ho-Oh\'s dawn (engine/events/sky_shot.asm). Do not edit by hand.', '']
    lines.append('DEF SKY_HERO_FRAMES EQU %d' % (len(maps) - 1))
    lines.append('DEF SKY_FAR_TILE EQU %d' % far_base)
    lines.append('DEF SKY_MID_TILE EQU %d' % mid_base)
    lines.append('DEF SKY_STREAK_TILE EQU %d' % streak_idx)
    lines.append('DEF SKY_GLINT_TILE EQU %d' % glint_obj)
    lines.append('DEF SKY_BG0_TILES EQU %d' % min(len(tiles), 256))
    lines.append('DEF SKY_BG1_TILES EQU %d' % max(0, len(tiles) - 256))
    lines.append('DEF SKY_OBJ_TILES EQU %d' % len(obj_tiles))
    lines.append('DEF SKY_HERO_SEQUENCE EQU %d' % len(HERO_FRAMES))
    lines.append('')
    lines.append('SkyHeroSequence: ; hero map for each step of the flap cycle (0 is the empty sky)')
    seq_map = {f: i + 1 for i, f in enumerate(sorted(set(HERO_FRAMES)))}
    lines.append('\tdb ' + ', '.join(str(seq_map[f]) for f in HERO_FRAMES))
    lines.append('')
    lines.append('SkyMaps: ; per map: 20x18 tiles, then 20x18 attributes')
    for i, (m, a) in enumerate(maps):
        lines.append('.map%d' % i)
        for row in m:
            lines.append('\tdb ' + ', '.join('$%02x' % v for v in row))
        for row in a:
            lines.append('\tdb ' + ', '.join('$%02x' % v for v in row))
    lines.append('')
    for name, pals in sets.items():
        lines.append('SkyPals_%s:' % name)
        for p in pals:
            lines.append('\t' + '\n\t'.join(rgb(*c) for c in p))
    lines.append('')
    for name, pals in obj_sets.items():
        lines.append('SkyObjPals_%s:' % name)
        for p in pals:
            lines.append('\t' + '\n\t'.join(rgb(*c) for c in p))
    lines.append('')
    for name, (seq, hold) in tracks.items():
        lines.append('DEF SKY_TRACK_%s_STEPS EQU %d' % (name, len(seq)))
        lines.append('DEF SKY_TRACK_%s_HOLD EQU %d' % (name, hold))
        lines.append('SkyTrack_%s:' % name)
        for st in seq:
            for p in st:
                lines.append('\t' + '\n\t'.join(rgb(*c) for c in p))
    lines.append('')
    for name, path in (('A', path_a), ('B', path_b), ('C', path_c), ('D', path_d), ('E', path_e)):
        lines.append('SkyPath%s: ; x, y, kind (0 far, 1 mid, 2 hidden), wing frame' % name)
        lines.append('DEF SKY_PATH_%s_LENGTH EQU %d' % (name, len(path)))
        for (x, y, k, w, sc) in path:
            lines.append('\tdb %d, %d, %d, %d, %d' % (max(0, min(255, x + 8)), max(0, min(255, y + 16)), k, w, sc & 0xff))
    lines.append('SkyBobTable: ; the hero\'s slow rise and fall, in scroll pixels (64 frames a cycle)')
    lines.append('\tdb ' + ', '.join(str(round(4 * math.sin(2 * math.pi * i / 64)) & 0xff) for i in range(64)))
    lines.append('SkyShakeTable: ; the tremor of the cry, fading (32 frames)')
    lines.append('\tdb ' + ', '.join(str(round((4 if i % 2 else -4) * (1 - i / 32) * (1 if i < 30 else 0)) & 0xff) for i in range(32)))
    with open(os.path.join(ROOT, 'data', 'events', 'ho_oh_dawn.asm'), 'w') as fh:
        fh.write('\n'.join(lines) + '\n')
    # a preview of the hero frames for review
    prev = Image.new('RGB', (160 * len(maps), 144), (20, 20, 40))
    return maps, tiles


if __name__ == '__main__':
    main()
