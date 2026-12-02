#!/usr/bin/env python3
"""Generates the legendary passes of The Power of One (engine/events/flyby.asm, maps/ShamoutiShrineRuins.asm): Moltres, Zapdos, Articuno and Lugia's rise, as
generated art and a frame-by-frame timeline, in the same record shape as Ho-Oh's flight (make_ho_oh_flight.py). Reuses the game's own art: each bird is its follower's
side-facing wing frames (4 and 5) doubled with Scale2x, Lugia its front-facing frames (0 and 1) doubled; shadows from ho_oh_flight_art.shadow; particles are small new tiles.

Header (per pass): frames (2), species, form, tile count, element sound, actor columns (4 or 6), particles used (4 or fewer), 4 sprite palettes (32 bytes); then the tiles (2bpp), then the timeline.
Record (19 bytes): actor x+64, actor y+16, pose, shadow x+64, shadow y+16, clip y+16 (0 none: actor rows below it are not drawn, the water's edge), events
(1 cry, 2 thunder, 4 element sound), then four particles (x+64, y+16, tile; tile 0 = none).
Tiles: actor (two poses of cols x 4), shadow (two shapes of 4x1), particles (six); the particles' tile numbers are absolute.
Run from the repository root: python3 utils/cinematic/make_flybys.py"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import make_ho_oh_flight as hf
import ho_oh_flight_art as art

ROOT = hf.ROOT


def rgb(r, g, b):
    return 'RGB %d, %d, %d' % (r, g, b)


def blank():
    return [[0] * 8 for _ in range(8)]


def grid(rows):
    """8 strings of 8 characters ('.' clear, 1-3 shade) -> an 8x8 shade grid."""
    return [[0 if c == '.' else int(c) for c in r] for r in rows]


PART = {
    'ember': [grid(['........', '...22...', '..2112..', '..2112..', '...22...', '........', '........', '........']),
              grid(['........', '........', '...22...', '...12...', '...22...', '........', '........', '........']),
              grid(['........', '........', '........', '...11...', '........', '........', '........', '........']),
              grid(['........', '........', '........', '........', '........', '........', '........', '........']),
              grid(['........', '........', '........', '........', '........', '........', '........', '........']),
              grid(['........', '........', '........', '........', '........', '........', '........', '........'])],
    'spark': [grid(['....11..', '...11...', '..11....', '.1111...', '...11...', '..11....', '.11.....', '1.......']),
              grid(['........', '...11...', '..11....', '...11...', '..11....', '........', '........', '........']),
              grid(['........', '........', '...11...', '...11...', '........', '........', '........', '........']),
              grid(['........', '........', '........', '........', '........', '........', '........', '........']),
              grid(['........', '........', '........', '........', '........', '........', '........', '........']),
              grid(['........', '........', '........', '........', '........', '........', '........', '........'])],
    'snow': [grid(['...11...', '.1.11.1.', '..1111..', '11111111', '..1111..', '.1.11.1.', '...11...', '........']),
             grid(['........', '...22...', '..2112..', '...22...', '........', '........', '........', '........']),
             grid(['........', '........', '........', '...11...', '........', '........', '........', '........']),
             grid(['........', '........', '........', '........', '........', '........', '........', '........']),
             grid(['........', '........', '........', '........', '........', '........', '........', '........']),
             grid(['........', '........', '........', '........', '........', '........', '........', '........'])],
    'spray': [grid(['........', '...11...', '..1221..', '..1221..', '...11...', '........', '........', '........']),
              grid(['........', '........', '...11...', '...11...', '........', '........', '........', '........']),
              grid(['........', '........', '........', '...11...', '........', '........', '........', '........']),
              # ripples: a ring (wide, 2 tiles), growing
              grid(['........', '........', '..1111..', '.1....1.', '.1....1.', '..1111..', '........', '........']),
              grid(['........', '.111111.', '1......1', '1......1', '1......1', '.111111.', '........', '........']),
              grid(['........', '........', '........', '1.1..1.1', '........', '........', '........', '........'])],
}


def tiles_for(actor_frames, shadow_poses, part, cols=4):
    obj = []
    for f in actor_frames:
        obj += hf.tiles_of(f, cols, 4)
    for p in shadow_poses:
        obj += hf.tiles_of([[{0: 0, 1: 3, 2: 2}[v] for v in row] for row in art.shadow(p)], 4, 1)
    for g in PART[part]:
        obj.append(tuple(g[y][x] for y in range(8) for x in range(8)))
    assert len(obj) == 2 * cols * 4 + 8 + 6
    return obj


def pack(t):
    out = []
    for y in range(8):
        lo = sum(((t[y * 8 + x] & 1) << (7 - x)) for x in range(8))
        hi = sum((((t[y * 8 + x] >> 1) & 1) << (7 - x)) for x in range(8))
        out += [lo, hi]
    return out


class Rec:
    def __init__(self):
        self.ax = self.ay = 0
        self.pose = 0
        self.sx = 0
        self.sy = 92
        self.clip = 0
        self.ev = 0
        self.parts = []

    def bytes(self):
        b = [self.ax + 64 if self.ax > -64 else 0, self.ay + 16, self.pose, (self.sx + 64) if self.sx else 0, self.sy + 16, self.clip, self.ev]
        ps = (self.parts + [(0, 0, 0)] * 4)[:4]
        for x, y, t in ps:
            b += [x + 64 if t else 0, y + 16, t]
        return [max(0, min(255, int(v))) for v in b]


PB = 40


def emitter(spawn, life, drift, n_slots=4):
    """Particles as a rotating pool: spawn(t) -> (x, y) or None; each lives `life` frames, drifting by drift(age); tile by age (3 sizes)."""
    live = []
    def step(t):
        s = spawn(t)
        if s:
            live.append([t, s[0], s[1]])
        out = []
        for (t0, x, y) in live[:]:
            age = t - t0
            if age >= life:
                live.remove([t0, x, y]); continue
            dx, dy = drift(age)
            out.append((x + dx, y + dy, PB + min(2, age * 3 // life)))
        return out[-n_slots:]
    return step


def build(name, species, sfx, actor_frames, part, pal, ppal, N, path, part_fn, events, clip_fn=None, shadow=True, shadow_y=92, poses_period=9, cols=4, nparts=4, shadow_when=None):
    recs = []
    pe = part_fn
    for t in range(N):
        r = Rec()
        ax, ay = path(t)
        r.ax, r.ay = int(round(ax)), int(round(ay))
        r.pose = (t // poses_period) % 2
        if shadow:
            r.sx = int(round(ax)) + 0 if ax > -60 else 0
            if shadow_when and not shadow_when(t):
                r.sx = 0
            r.sy = shadow_y
            r.pose |= ((t // poses_period) % 2) << 1   # (shadow width follows the stroke)
        r.parts = pe(t, ax, ay)
        r.ev = events(t)
        r.clip = clip_fn(t) if clip_fn else 0
        recs.append(r)
    return dict(name=name, species=species, sfx=sfx, tiles=tiles_for(actor_frames, (0, 2), part, cols), pal=pal, ppal=ppal, recs=recs, cols=cols, nparts=nparts)


def smooth(a, b, u):
    u = max(0.0, min(1.0, u))
    k = u * u * (3 - 2 * u)
    return a + (b - a) * k


def main():
    def follower(name, frames):
        im = Image.open(os.path.join(ROOT, 'gfx', 'followers', name + '.png')).convert('L')
        return [hf.scale2x(hf.shades(im, 16 * i)) for i in frames]

    SH = [rgb(0, 0, 0), rgb(2, 5, 3), rgb(8, 14, 5), rgb(2, 5, 3)]
    passes = []

    # ---------------- Moltres: a slow, low, fiery sweep from the left; embers fall from it and glow where they land
    N = 300
    def mpath(t):
        u = t / (N - 1.0)
        return 172 - 212 * u, 14 + 36 * math.sin(math.pi * u) ** 1.2 + 4 * math.sin(t / 9.0)
    def mparts(t, ax, ay):
        return mem(t)
    mem = emitter(lambda t: (int(172 - 212 * (t / 299.0)) + 26, int(14 + 36 * math.sin(math.pi * (t / 299.0)) ** 1.2) + 20) if t % 5 == 0 and 10 < t < 280 else None,
                  44, lambda a: (a * 0.3 + 2 * math.sin(a / 5.0), a * 0.9), 4)
    passes.append(build('Moltres', 'MOLTRES', 'SFX_EMBER', follower('moltres', (4, 5)), 'ember',
                        [rgb(0, 0, 0), rgb(31, 25, 6), rgb(31, 8, 1), rgb(0, 0, 0)], [rgb(0, 0, 0), rgb(31, 28, 8), rgb(31, 9, 2), rgb(20, 4, 1)], N, mpath, mparts,
                        lambda t: 1 if t == 12 else (4 if t in (60, 150) else 0), poses_period=11, shadow_y=100))

    # ---------------- Zapdos: fast, aggressive, sharp changes of direction (a zigzag); sparks at the corners, thunder on each
    way = [(172, 24), (120, 78), (156, 34), (84, 80), (118, 22), (36, 70), (70, 18), (-44, 58)]
    N = 230
    seg = [0] + [i * (N - 20) // (len(way) - 1) for i in range(1, len(way))]
    def zpath(t):
        for i in range(len(way) - 1):
            if t <= seg[i + 1]:
                u = (t - seg[i]) / max(1.0, seg[i + 1] - seg[i])
                return way[i][0] + (way[i + 1][0] - way[i][0]) * u, way[i][1] + (way[i + 1][1] - way[i][1]) * u
        return way[-1]
    def zev(t):
        e = 1 if t == 8 else 0
        if t in seg[1:-1]:
            e |= 2
        return e
    zem = emitter(lambda t: (int(zpath(t)[0]) + (t * 7) % 24 - 4, int(zpath(t)[1]) + (t * 5) % 20) if t % 3 == 0 else None, 14,
                  lambda a: (int(4 * math.sin(a * 2.1)), int(3 * math.cos(a * 1.7))), 4)
    passes.append(build('Zapdos', 'ZAPDOS', 'SFX_THUNDERSHOCK', follower('zapdos', (4, 5)), 'spark',
                        [rgb(0, 0, 0), rgb(31, 30, 8), rgb(27, 17, 2), rgb(0, 0, 0)], [rgb(0, 0, 0), rgb(31, 31, 14), rgb(31, 26, 3), rgb(26, 14, 1)], N, zpath,
                        lambda t, ax, ay: zem(t), zev, poses_period=5))

    # ---------------- Articuno: graceful, high; a long sine glide from the right; snow drifts from it and the ice effect sparkles
    N = 290
    def apath(t):
        u = t / (N - 1.0)
        return 172 - 218 * u, 18 + 20 * math.sin(2 * math.pi * u * 1.25)
    aem = emitter(lambda t: (int(apath(t)[0]) + 12, int(apath(t)[1]) + 16) if t % 6 == 0 and t > 6 else None, 70,
                  lambda a: (8 * math.sin(a / 11.0) + a * 0.15, a * 0.55), 4)
    passes.append(build('Articuno', 'ARTICUNO', 'SFX_SHINE', follower('articuno', (4, 5)), 'snow',
                        [rgb(0, 0, 0), rgb(24, 28, 31), rgb(7, 16, 30), rgb(0, 0, 0)], [rgb(0, 0, 0), rgb(31, 31, 31), rgb(18, 26, 31), rgb(10, 18, 30)], N, apath,
                        lambda t, ax, ay: aem(t), lambda t: 1 if t == 14 else (4 if t in (100, 200) else 0), poses_period=14))

    # ---------------- Lugia: rises out of the pond in front of the player (front view, wings out; 48x32, drawn: lugia_flight_art.py), hangs and beats its wings, spray and ripples at the water, then climbs away
    global PB
    N = 380
    WATER = 52 + 16          # the water's front edge on the screen (y+16): rows below it are not drawn
    CX = 64                  # actor x (its left edge): centred over the pond
    PB = 40
    def lpath(t):
        if t < 130:
            return CX, smooth(52, 2, t / 130.0)
        if t > 300:
            return CX + 3 * math.sin(t / 37.0), smooth(4, -56, (t - 300) / 70.0)
        return CX + 3 * math.sin(t / 37.0), 4 + 3 * math.sin(t / 23.0)
    def lclip(t):
        return WATER if t < 150 else 0
    def lsp(t):
        if t % 4 == 0 and 20 < t < 260:
            side = -1 if (t // 4) % 2 else 1
            return (CX + 16 + side * (12 + (t * 5) % 22), 46)
        return None
    sem = emitter(lsp, 30, lambda a: (int((a - 6) * 0.9 * (1 if a % 2 else -1) * 0.5), int(-9 * a / 6.0 + 0.45 * a * a / 6.0)), 2)
    def lparts(t, ax, ay):
        out = sem(t)[:2]
        if 12 <= t < 300:
            k = (t - 12) % 60
            tile = PB + 3 if k < 30 else PB + 4
            out = out + [(CX + 12 + (0 if tile == PB + 3 else -2), 44 + (0 if tile == PB + 3 else 2), tile)]
        return out
    def lev(t):
        e = 0
        if t == 40: e |= 1          # the cry as it breaks the surface
        if t in (140, 195, 250, 305): e |= 4   # the wingbeats' gust
        if t == 150: e |= 2
        return e
    # Lugia is the follower's own art, as the birds are (owner's choice): its side-facing wing frames 4 and 5, doubled. A drawn front view (lugia_flight_art.py) is kept for
    # comparison; the follower's front frames stretched wide read as a cloud with a face and were dropped.
    lug_frames = follower('lugia', (4, 5))
    pl = build('Lugia', 'LUGIA', 'SFX_WHIRLWIND', lug_frames, 'spray',
               [rgb(0, 0, 0), rgb(30, 30, 31), rgb(14, 13, 27), rgb(0, 0, 0)], [rgb(0, 0, 0), rgb(26, 30, 31), rgb(12, 22, 31), rgb(6, 12, 28)], N, lpath, lparts, lev, clip_fn=lclip,
               shadow_y=42, poses_period=18, cols=4, nparts=3, shadow_when=lambda t: 130 <= t <= 330)
    PB = 40
    passes.append(pl)

    for ps in passes:
        ps['n'] = len(ps['recs'])
    # ---- write the data: two files, two ROM banks
    def emit(ps):
        L = ['Flyby%s::' % ps['name'], '\tdw %d' % ps['n'], '\tdb %s, 0' % ps['species'], '\tdb %d' % len(ps['tiles']), '\tdb %s' % ps['sfx'], '\tdb %d' % ps['cols'], '\tdb %d' % ps['nparts']]
        for p in ps['pal'] + SH + ps['ppal'] + [rgb(0, 0, 0)] * 4:
            L.append('\t' + p)
        for t in ps['tiles']:
            b = pack(t)
            L.append('\tdb ' + ', '.join('$%02x' % v for v in b))
        for r in ps['recs']:
            L.append('\tdb ' + ', '.join(str(v) for v in r.bytes()))
        return L
    for fn, group in (('flyby_a.asm', passes[:2]), ('flyby_b.asm', passes[2:])):
        lines = ['; Generated by utils/cinematic/make_flybys.py: the legendary passes (engine/events/flyby.asm). Do not edit by hand.', '']
        for ps in group:
            lines += emit(ps) + ['']
        open(os.path.join(ROOT, 'data', 'events', fn), 'w').write('\n'.join(lines) + '\n')
    print({ps['name']: ps['n'] for ps in passes})


if __name__ == '__main__':
    main()
