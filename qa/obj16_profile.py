"""Where the main loop spends its time in a crowded overworld scene (SameBoy; an instruction-count histogram by
routine, split into main-loop and interrupt code; emulator evidence only).

  python3 -m qa.obj16_profile ROM [scenario=bike|walk] [frames=900] [out.json]
Also reports the main loop's work-end scanline (hDelayFrameLY, 144+ = the frame ran over) and wild/large counts."""
import json
import os
import random
import sys

from qa.gb.consts import C
from qa.obj16_sameboy import start
from qa.obj16_validate import species, zig
import qa.large_prototype as P


def run(rom, scenario='bike', frames=900):
    g = start(rom, 'ROUTE_29', 10, 8, '/tmp/sb_prof')
    g.wr('wRepelEffect', 255)
    pl = P.Planter(g, random.Random(5), species=species(), every=40)
    if scenario == 'bike':
        g.wr('wPlayerState', C['PLAYER_BIKE'])
    g.enable_exec_guard()
    g.profile(True)
    ly, n = [], {'f': 0}
    wild = {'sum': 0, 'max': 0}

    def on(game):
        n['f'] += 1
        ly.append(game.rd('hDelayFrameLY'))
        w = len(P.heads(game))
        wild['sum'] += w
        wild['max'] = max(wild['max'], w)
    g.frame_hooks.append(on)
    zig(g, frames, random.Random(4), hold=(4, 8, 12, 16) if scenario == 'bike' else (2, 3, 4, 6, 8))
    g.profile(False, clear=False)
    rep = g.profile_report(40)
    g.close()
    over = sum(1 for v in ly if v in (0, 255) or v >= 144)
    real = [v for v in ly if 0 < v < 144]
    return {'rom': os.path.basename(rom), 'scenario': scenario, 'frames': n['f'], 'planted': pl.planted,
            'work_end_mean_line': round(sum(real) / max(len(real), 1), 1), 'frames_over_pct': round(100 * over / max(len(ly), 1), 1),
            'large_mean': round(wild['sum'] / max(n['f'], 1), 2), 'large_max': wild['max'],
            'top': [{'routine': r[0], 'main': r[1], 'irq': r[2]} for r in rep]}


if __name__ == '__main__':
    rom = sys.argv[1]
    sc = sys.argv[2] if len(sys.argv) > 2 else 'bike'
    fr = int(sys.argv[3]) if len(sys.argv) > 3 else 900
    res = run(rom, sc, fr)
    print(json.dumps({k: v for k, v in res.items() if k != 'top'}))
    tot = sum(t['main'] + t['irq'] for t in res['top'])
    for t in res['top'][:25]:
        print('%-42s main %9d  irq %9d  %5.1f%%' % (t['routine'], t['main'], t['irq'], 100 * (t['main'] + t['irq']) / max(tot, 1)))
    if len(sys.argv) > 4:
        json.dump(res, open(sys.argv[4], 'w'), indent=1)
