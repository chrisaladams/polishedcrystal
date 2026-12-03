"""Controlled limiter benchmark and equivalence check (SameBoy; emulator evidence only).

  SAMEBOY_DIR=... python3 -m qa.obj16_limiter_bench ROM [mode=8|16] [configs=300] [out.json]

The same synthetic OAM frames (fixed seed: a player, N actors of 4 or 8 entries, optional weather
particles, clustered around the player's row) are written to wShadowOAM at DelayFrameHalt and the ROM's own
WeatherSpriteLimitCheck is called. The instructions executed inside the limiter's code are counted per
frame, and the OAM afterwards is recorded, so two ROMs can be compared both for cost and for the exact set
of hidden entries (an optimisation must not change it).
"""
import ctypes as C
import json
import os
import random
import sys

from qa.gb.sameboy import EXEC_CB
from qa.obj16_sameboy import start

PAL_OW_WEATHER = 6


def configs(n, mode, seed=7):
    """n OAM images: lists of (y, x, tile, attr) in OAM order, hidden slots left at y=0."""
    rng = random.Random(seed)
    out = []
    for i in range(n):
        ents = [(88, 80, 0, 0), (88, 88, 1, 0), (96, 80, 2, 0), (96, 88, 3, 0)] if mode == 8 else [(88, 80, 0, 0), (88, 88, 2, 0)]
        for _ in range(rng.choice((0, 1, 2, 3, 3, 4, 5, 6, 7))):
            body = rng.choice((4, 4, 4, 8, 12)) if mode == 8 else rng.choice((2, 2, 2, 4, 6))
            x0 = rng.randrange(8, 150)
            row = rng.randrange(16, 150) if os.environ.get('BENCH_SPREAD') else rng.choice((88, 88, 88, rng.randrange(16, 150)))
            w = 2 if body <= 4 else (4 if body <= 8 else 6)
            per = body // w if mode == 8 else max(body // w, 1)
            for k in range(body):
                col, r = k % w, k // w
                ents.append((min(159, row + 8 * r if mode == 8 else row + 16 * r), min(167, x0 + 8 * col), rng.randrange(255), rng.randrange(0, 5)))
        for _ in range(rng.choice((0, 0, 6, 14))):
            ents.append((rng.randrange(20, 150), rng.randrange(8, 160), 0x6d, PAL_OW_WEATHER))
        out.append(ents[:40])
    return out


def run(rom, mode=8, n=300):
    g = start(rom, 'ROUTE_29', 10, 8, '/tmp/sb_bench')
    sym = g.sym
    bank, lo = sym['WeatherSpriteLimitCheck']
    names = sorted((a, nm) for nm, (b, a) in sym.items() if b == bank and '.' not in nm and a >= lo)
    hi = next((a for a, nm in names if a > lo and not nm.startswith('WeatherSpriteLimitCheck')), lo + 1024)
    cfgs = configs(n, mode)
    oam = sym['wShadowOAM'][1]
    state = {'i': 0, 'armed': False, 'count': 0}
    res = []

    def entry(game):
        # the game's own call of the limiter: swap in the benchmark frame just before it runs
        if state['armed'] or state['i'] >= len(cfgs):
            return
        c = cfgs[state['i']]
        for i in range(40):
            e = c[i] if i < len(c) else (0, 0, 0, 0)
            for j in range(4):
                game.write(oam + 4 * i + j, e[j])
        if 'hOBJ16' in sym:
            game.wr('hOBJ16', 3 if mode == 16 else 1)
        state.update(armed=True, count=0)

    def halt(game):
        # right after the limiter's farcall returned: the OAM it produced, before the game touches it again
        if state['armed'] and state['count']:
            res.append({'instr': state['count'], 'y': [game.read(oam + 4 * i) for i in range(40)]})
            state.update(armed=False, i=state['i'] + 1)

    g.exec_hook('WeatherSpriteLimitCheck', entry)
    g.exec_hook('_ReturnFarCall', halt, replace=False)
    orig = g._exec_keep

    def cb(gb, addr, opcode):
        if state['armed'] and lo <= addr < hi:
            state['count'] += 1
        orig(gb, addr, opcode)
    keep = EXEC_CB(cb)
    g.lib.GB_set_execution_callback(g.gb, keep)
    for _ in range(40 * n):
        if state['i'] >= len(cfgs):
            break
        g.tick(1)
    assert state['i'] >= len(cfgs), 'the limiter ran %d of %d times' % (state['i'], len(cfgs))
    g.close()
    return res


if __name__ == '__main__':
    rom = sys.argv[1]
    mode = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    r = run(rom, mode, n)
    tot = sum(x['instr'] for x in r)
    hid = sum(1 for x in r if any(y == 160 for y in x['y']))
    print(json.dumps({'rom': os.path.basename(rom), 'mode': mode, 'configs': n, 'instr_per_call': round(tot / n, 1), 'max': max(x['instr'] for x in r), 'configs_with_hides': hid}))
    if len(sys.argv) > 4:
        json.dump(r, open(sys.argv[4], 'w'))
