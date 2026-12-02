#!/usr/bin/env python3
"""Generates the art and the frame-by-frame timeline of Ho-Oh's in-world flight over Route 29 (engine/events/flight.asm, maps/Route29.asm).

Reuses the game's own art: Ho-Oh's side-facing walking frames (gfx/followers/ho_oh.png, frames 4 and 5, the two wing positions, facing left) doubled with the
pixel-art Scale2x rule (32x32, the follower's own proportions and colors), the Rainbow Feather's sprite (gfx/sprites/scene_props.png) and, for the shadow, the
same two Ho-Oh frames flattened to a 32x8 silhouette. Only the sparkles and the rainbow's two stripe tiles are new.

  gfx/cinematics/flight_obj.png   sprite tiles (bank 1 sprite half): Ho-Oh A/B 0-31, shadow A/B 32-39, sparkles 40-42, feather 43-46
  gfx/cinematics/flight_bg.png    two BG tiles: the rainbow's upper and lower stripes
  data/events/ho_oh_flight.asm    one record per frame (see RECORD)

Run from the repository root:  python3 utils/cinematic/make_ho_oh_flight.py
"""
import math
import os
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
GRAY = [255, 170, 85, 0]
OUT_N = 372


def shades(img, y0, h=16):
    inv = {v: i for i, v in enumerate(GRAY)}
    return [[inv[img.getpixel((x, y0 + y))] for x in range(img.width)] for y in range(h)]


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
            e = [p, p, p, p]
            if lf == up and lf != dn and up != rt:
                e[0] = up
            if up == rt and up != lf and rt != dn:
                e[1] = rt
            if dn == lf and dn != rt and lf != up:
                e[2] = lf
            if rt == dn and rt != up and dn != lf:
                e[3] = dn
            out[2 * y][2 * x], out[2 * y][2 * x + 1], out[2 * y + 1][2 * x], out[2 * y + 1][2 * x + 1] = e
    return out


def tiles_of(a, tw, th):
    return [tuple(a[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8)) for ty in range(th) for tx in range(tw)]


def write_sheet(path, tiles, per_row=16):
    rows = (len(tiles) + per_row - 1) // per_row
    img = Image.new('L', (per_row * 8, rows * 8), 255)
    px = img.load()
    for i, t in enumerate(tiles):
        for y in range(8):
            for x in range(8):
                px[(i % per_row) * 8 + x, (i // per_row) * 8 + y] = GRAY[t[y * 8 + x]]
    img.save(path)


def main():
    fol = Image.open(os.path.join(ROOT, 'gfx', 'followers', 'ho_oh.png')).convert('L')
    frames = [scale2x(shades(fol, 16 * i)) for i in (4, 5)]           # the side-facing wing positions, 32x32
    obj = []
    for f in frames:
        obj += tiles_of(f, 4, 4)
    for f in frames:                                                  # the shadow: the same shape, flattened to 8 rows
        flat = [[3 if any(f[4 * r + k][x] for k in range(4)) else 0 for x in range(32)] for r in range(8)]
        obj += tiles_of(flat, 4, 1)
    sp = []
    big = [[0] * 8 for _ in range(8)]
    for i in range(8):
        big[3][i] = big[4][i] = 2
        big[i][3] = big[i][4] = 2
    for (y, x) in ((3, 3), (3, 4), (4, 3), (4, 4)):
        big[y][x] = 1
    sp.append(tuple(big[y][x] for y in range(8) for x in range(8)))
    mid = [[0] * 8 for _ in range(8)]
    for i in range(2, 6):
        mid[3][i] = mid[4][i] = 2
        mid[i][3] = mid[i][4] = 2
    mid[3][3] = mid[3][4] = mid[4][3] = mid[4][4] = 1
    sp.append(tuple(mid[y][x] for y in range(8) for x in range(8)))
    small = [[0] * 8 for _ in range(8)]
    small[3][3] = small[3][4] = small[4][3] = small[4][4] = 3
    sp.append(tuple(small[y][x] for y in range(8) for x in range(8)))
    obj += sp
    props = Image.open(os.path.join(ROOT, 'gfx', 'sprites', 'scene_props.png')).convert('L')
    obj += tiles_of(shades(props, 16), 2, 2)                          # the Rainbow Feather
    assert len(obj) == 47
    write_sheet(os.path.join(ROOT, 'gfx', 'cinematics', 'flight_obj.png'), obj)
    # the rainbow: two tiles of 2-pixel stripes; palette 3 = red, orange, yellow, green; palette 4 = blue, indigo, violet, lavender
    top = tuple(s for s in (0, 0, 1, 1, 2, 2, 3, 3) for _ in range(8))
    bot = tuple(s for s in (0, 0, 1, 1, 2, 2, 3, 3) for _ in range(8))
    write_sheet(os.path.join(ROOT, 'gfx', 'cinematics', 'flight_bg.png'), [top, bot])

    # ---- the timeline
    N = OUT_N
    exit_t = 340
    hx, hy = [], []
    for t in range(N):
        u = min(1.0, t / exit_t)
        hx.append(176 - 226 * (u * (1 - 0.06 * math.sin(math.pi * u))))
        hy.append(24 + 4 * math.sin(2 * math.pi * t / 120) - 3 * math.sin(math.pi * u))
    rec = []
    land_x, land_y = 32, 80                                          # the feather's old resting tile: 2 left of and 1 below the player (screen px)
    t_r = next(t for t in range(N) if hx[t] <= 26)                   # release: Ho-Oh above the landing column
    fall = 118
    spark_spawns = [t for t in range(8, 330, 9)]
    for t in range(N):
        r = {}
        r['hx'] = int(round(hx[t])) + 64
        r['hy'] = int(round(hy[t])) + 16
        r['wing'] = (t // 7) % 2
        sx = int(round(hx[t])) + 8
        r['sx'] = sx + 64
        # rainbow: columns from `col` to 19 shown, behind (to the right of) the bird's middle
        mid_x = hx[t] + 16
        col = int(max(0, min(20, math.ceil(mid_x / 8.0)))) if hx[t] < 176 else 20
        r['col'] = col
        # feather
        fx = fy = 0
        if t >= t_r:
            k = min(1.0, (t - t_r) / fall)
            sx0, sy0 = hx[t_r] + 12, hy[t_r] + 22
            ease = k * k * (3 - 2 * k) * 0.5 + k * 0.5
            x = sx0 + (land_x - sx0) * ease + 7 * math.sin(k * 3 * math.pi) * (1 - k)
            y = sy0 + (land_y - sy0) * ease
            fx, fy = int(round(x)) + 64, int(round(y)) + 16
        r['fx'], r['fy'] = fx, fy
        # sparkles: up to three, from the tail
        sps = [(0, 0, 0)] * 3
        sl = []
        for n, ts in enumerate(spark_spawns):
            age = t - ts
            if 0 <= age < 30:
                ox = hx[ts] + 30 + 3 * math.sin(n * 2.3)
                oy = hy[ts] + 6 + 8 * math.sin(n * 1.7)
                x = ox + age * 0.15 + 2 * math.sin(age / 4.0)
                y = oy + age * 0.35
                tile = 40 if age < 10 else (41 if age < 20 else 42)
                sl.append((n % 3, (int(round(x)) + 64, int(round(y)) + 16, tile)))
        if t >= t_r + fall - 2 and t < t_r + fall + 26:              # the landing: a glint over the feather
            age = t - (t_r + fall - 2)
            sl.append((1, (land_x + 4 + 64, land_y - 4 + 16 - age // 6, 40 if age < 10 else (41 if age < 18 else 42))))
        for slot, v in sl:
            sps[slot] = v
        r['sp'] = sps
        ev = 0
        if t == 14:
            ev |= 1                 # the cry
        if t == 16:
            ev |= 2                 # the music
        if t == t_r:
            ev |= 4                 # the feather lets go
        if t == t_r + fall - 2:
            ev |= 8                 # the feather lands
        r['ev'] = ev
        rec.append(r)
    lines = ['; Generated by utils/cinematic/make_ho_oh_flight.py: Ho-Oh\'s flight over Route 29 (engine/events/flight.asm). Do not edit by hand.', '',
             'DEF FLIGHT_FRAMES EQU %d' % N, 'DEF FLIGHT_RECORD EQU 19', 'DEF FLIGHT_LAND_X EQU %d' % land_x, 'DEF FLIGHT_LAND_Y EQU %d' % land_y, '',
             'FlightTimeline: ; per frame: hoohX+64, hoohY+16, wing, shadowX+64, featherX+64 (0 none), featherY+16, rainbow column (20 none), events, 3 sparkles (x+64, y+16, tile; 0 none)']
    for r in rec:
        b = [r['hx'], r['hy'], r['wing'], r['sx'], r['fx'] if r['fx'] else 0, r['fy'], r['col'], r['ev']]
        for (x, y, tl) in r['sp']:
            b += [x if tl else 0, y, tl]
        b += [0, 0, 0][:max(0, 19 - len(b))]
        assert len(b) == 17 or len(b) == 19
        b = (b + [0] * 19)[:19]
        lines.append('\tdb ' + ', '.join(str(max(0, min(255, v))) for v in b))
    open(os.path.join(ROOT, 'data', 'events', 'ho_oh_flight.asm'), 'w').write('\n'.join(lines) + '\n')
    print('frames', N, 'release at', t_r, 'obj tiles', len(obj))


if __name__ == '__main__':
    main()
