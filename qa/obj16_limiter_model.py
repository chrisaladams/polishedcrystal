"""Equivalence model of WeatherSpriteLimitCheck (pure Python, no ROM): the committed full walk against the
prefiltered walk (Y-bucket histogram, a walk restricted to the crowded buckets, no second pass without
weather particles). Random OAM frames; the sets of entries hidden *because a scanline was full* must be
identical (entries hidden only for being off-screen sideways are drawn nowhere either way, and the
prefilter may leave them alone in frames that cannot overflow).

  python3 -m qa.obj16_limiter_model [frames=200000]
"""
import random
import sys

SCREEN_H, SCREEN_W, TILE = 144, 160, 8


def common(h):
    first = TILE + 1 if h == 8 else 1
    return first, SCREEN_H + h - 1


def reference(oam, h):
    """oam: list of (y, x, tile, attr), 40 entries. -> (overflow_hidden, x_hidden)"""
    first, span = common(h)
    cnt = [11] * (SCREEN_H + 2 * h)
    over, xh = set(), set()
    ys = [e[0] for e in oam]
    for p in (0, 1):
        for i, (y, x, tile, attr) in enumerate(oam):
            if ys[i] == 160:
                continue
            a = y - first
            if not 0 <= a < span:
                continue
            if not 0 <= x - 1 < SCREEN_W + TILE - 1:
                ys[i] = 160
                xh.add(i)
                continue
            weather = (attr & 7) == 6 and tile in (0x6d, 0x6e)
            if int(weather) != p:
                continue
            lines = range(a, a + h)
            bad = False
            taken = []
            for ln in lines:
                cnt[ln] -= 1
                taken.append(ln)
                if cnt[ln] == 0:
                    bad = True
                    break
            if bad:
                for ln in taken:
                    cnt[ln] += 1
                ys[i] = 160
                over.add(i)
    return over, xh


def prefiltered(oam, h):
    first, span = common(h)
    w = h // TILE + 1
    hist = [0] * 32
    for y, *_ in oam:
        a = y - first
        if 0 <= a < span:
            hist[a >> 3] += 1
    kmin = kmax = None
    for k in range(20):
        if sum(hist[k:k + w]) >= 11:
            kmax = k
            if kmin is None:
                kmin = k
    if kmin is None:
        return set(), set()
    lo, hi = 8 * kmin, 8 * (kmax + w)
    cnt = [11] * (SCREEN_H + 2 * h)
    over, xh = set(), set()
    ys = [e[0] for e in oam]
    weather_seen = False
    for p in (0, 1):
        for i, (y, x, tile, attr) in enumerate(oam):
            if ys[i] == 160:
                continue
            a = y - first
            if not 0 <= a < span or not lo <= a < hi:
                continue
            if not 0 <= x - 1 < SCREEN_W + TILE - 1:
                ys[i] = 160
                xh.add(i)
                continue
            weather = (attr & 7) == 6 and tile in (0x6d, 0x6e)
            if weather:
                weather_seen = True
            if int(weather) != p:
                continue
            taken, bad = [], False
            for ln in range(a, a + h):
                cnt[ln] -= 1
                taken.append(ln)
                if cnt[ln] == 0:
                    bad = True
                    break
            if bad:
                for ln in taken:
                    cnt[ln] += 1
                ys[i] = 160
                over.add(i)
        if p == 0 and not weather_seen:
            break
    return over, xh


def frame(rng, h):
    ents = []
    cy = rng.randrange(20, 140)
    for _ in range(rng.randint(1, 9)):
        x0, y0 = rng.randrange(0, 168), (cy if rng.random() < 0.7 else rng.randrange(0, 170))
        for _ in range(rng.choice((2, 4, 4, 6, 8))):
            ents.append((min(y0 + rng.choice((0, 8, 16)) + rng.randint(-3, 3), 255) % 256, rng.choice((x0, x0 + 8, x0 + 16, rng.randrange(0, 176))), rng.choice((0, 36, 0x6d)), rng.choice((0, 1, 2, 6))))
    for _ in range(rng.choice((0, 0, 6, 14))):
        ents.append((rng.randrange(0, 170), rng.randrange(0, 176), 0x6d, 6))
    rng.shuffle(ents) if rng.random() < 0.3 else None
    ents = ents[:40]
    ents += [(0, 0, 0, 0)] * (40 - len(ents))
    return ents


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
    rng = random.Random(2026)
    bad = 0
    stats = {8: [0, 0], 16: [0, 0]}
    for _ in range(n):
        h = rng.choice((8, 16))
        o = frame(rng, h)
        a, _ = reference(o, h)
        b, _ = prefiltered(o, h)
        stats[h][0] += 1
        stats[h][1] += bool(a)
        if a != b:
            bad += 1
            if bad <= 3:
                print('MISMATCH', h, sorted(a), sorted(b))
    print({'frames': n, 'mismatches': bad, 'frames_with_overflow_hides': {k: v[1] for k, v in stats.items()}, 'frames': {k: v[0] for k, v in stats.items()}})
    sys.exit(1 if bad else 0)
