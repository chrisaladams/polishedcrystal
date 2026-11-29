#!/usr/bin/env python3
"""Measures the overworld wild Pokemon's population on representative maps (docs/wild-density.md): how many are visible, where they stand, the sprite budget.
Usage: python3 utils/wild/measure.py ROM.gbc OUT.json [steps_per_hour] [map ...]   (run from the repository root; the ROM's .sym beside it)
Each map is entered at the walkable tile nearest the middle of its largest walkable area, then the player walks random legs for steps_per_hour steps at each
time of day (morning, day, night); the population is sampled after every step. The map and position are placed directly (INJECTED); everything else is played
by input. Encounters (walking into one) are counted and cancelled, so the walk never stops for a battle."""
import json
import os
import sys

sys.path.insert(0, '.')
from qa.gb.emu import Game
from qa.gb import fixtures as F, collision
from qa.gb.consts import C, map_ids
from qa.gb import wildpop
from qa.gb.budget import LagMeter
from qa.tests import test_slice0 as T

MAPS = ['ROUTE_29', 'ROUTE_30', 'ROUTE_32', 'ROUTE_35', 'ROUTE_36', 'ROUTE_38', 'ROUTE_42', 'ILEX_FOREST', 'UNION_CAVE_1F', 'DARK_CAVE_VIOLET_ENTRANCE',
        'LAKE_OF_RAGE', 'ROUTE_41', 'ROUTE_26', 'VIRIDIAN_FOREST', 'ROUTE_1', 'NATIONAL_PARK', 'MOUNT_MORTAR_1F_OUTSIDE']
PROBE_DONE = {}
HOURS = [('morn', 7), ('day', 13), ('nite', 22)]


def start_tile(g):
    w, h = 2 * g.rd('wMapWidth'), 2 * g.rd('wMapHeight')
    walk = [(x, y) for y in range(h) for x in range(w) if collision.walkable(g, x, y)]
    if not walk:
        return None
    seen, best = set(), []
    for t in walk:
        if t in seen:
            continue
        comp = wildpop.reachable(g, t)
        seen |= comp
        if len(comp) > len(best):
            best = list(comp)
    cx = sum(t[0] for t in best) / len(best)
    cy = sum(t[1] for t in best) / len(best)
    return min(best, key=lambda t: (t[0] - cx) ** 2 + (t[1] - cy) ** 2)


def main():
    rom, out = sys.argv[1], sys.argv[2]
    steps = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    maps = sys.argv[4:] or MAPS
    g = Game(rom=rom, workdir='/tmp/wild-measure-%d' % os.getpid())
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    T.raise_counter(g, 0, 1)
    result = {}
    lag = LagMeter(g)
    presence = wildpop.PresenceProbe(g)
    base = g.snap()                                   # every map starts from the same machine state: a battle or a script left by one must not reach the next
    for m in maps:
        try:
            ids = map_ids(m)
        except Exception as e:
            print(m, 'unknown map', e)
            continue
        g.unsnap(base)
        lag.prev = g.rd('hVBlankCounter')
        F.teleport(g, *map_ids('NEW_BARK_TOWN'), 6, 8, settle=60)
        approach = g.snap()
        F.teleport(g, *ids, 0, 0, settle=30)         # (load the map to read its collision)
        st = start_tile(g)
        if st is None:
            print(m, 'no walkable tile')
            continue
        census = wildpop.map_census(g)
        samp = wildpop.Sampler(g, seed=7)
        samp.lag = lag
        samp.presence = presence
        presence.reset()
        entries, retraces = {}, {}
        samp.profile = bool(os.environ.get('WILD_PROBES'))   # lag sorted by what the step did (tried to spawn / placed one)
        for hname, hour in HOURS:
            g.unsnap(approach)
            lag.prev = g.rd('hVBlankCounter')
            T.set_hour(g, hour)
            presence.enabled = True
            before = presence.counts['prefill_spawn_events']
            F.teleport(g, *ids, *st, settle=120)
            presence.enabled = False
            entries[hname] = presence.counts['prefill_spawn_events'] - before
            g.save_point()                               # (after a trainer's sight line or a warp, the walk starts again from here)
            samp.restart = (*ids, *st)
            samp.interruptions = 0
            target = len(samp.samples) + steps
            while len(samp.samples) < target and samp.interruptions <= 40:
                if not samp.walk(target - len(samp.samples)):
                    break
            g.restore_point()
            g.tick(12)
            retraces[hname] = samp.retrace(st)
        summary = samp.summary()
        summary.update(presence.summary())
        summary['covered_prefill'] = entries
        summary['retrace'] = retraces
        g.frame_hooks.remove(samp._zero_bump)
        if samp.by_probe:
            summary['by_probe'] = {k: {'steps': v[0], 'lag_percent': round(100.0 * v[2] / max(1, v[1]), 1)} for k, v in samp.by_probe.items()}
        result[m] = {'census': census, 'start': st, 'walk': summary}
        print('%-28s visible %.2f (max %d)  sprites<=%d line<=%d lag %.2f%% empty %s%% adj %s%%  tiles %s  bumps %d' % (
            m, summary.get('visible_mean', 0), summary.get('visible_max', 0), summary.get('sprites_max', 0), summary.get('line_max', 0), summary.get('lag_percent', 0), summary.get('empty_pct'), summary.get('adjacent_pct'),
            summary.get('tile_share'), summary.get('bumps', 0)), flush=True)
        print('     visible spawn/despawn %d/%d, off-screen activations %d, frame costs %s' % (
            summary['visible_spawn_events'], summary['visible_despawn_events'], summary['offscreen_activation_events'],
            summary['frame_costs_vblanks']), flush=True)
        if summary.get('by_probe'):
            print('     lag by what ran:', summary['by_probe'], flush=True)
    json.dump(result, open(out, 'w'), indent=1, sort_keys=True)


if __name__ == '__main__':
    main()
