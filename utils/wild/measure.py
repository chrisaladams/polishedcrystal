#!/usr/bin/env python3
"""Measure the overworld population and frame pacing on a symbolized ROM.

Map entry, time and cycle/surf mode are injected. Movement, menus and
connections use input. With --encounters the ROM starts real battles before
the harness restores the route fixture and continues sampling.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, '.')
from qa.gb.emu import Game
from qa.gb import fixtures as F, collision, mapdata
from qa.gb.consts import C, map_ids
from qa.gb import wildpop
from qa.gb.budget import LagMeter
from qa.gb.wildprofile import WildProfile
from qa.tests import test_slice0 as T
from qa.tests.test_connections import DIR, candidates

MAPS = ['ROUTE_29', 'ROUTE_30', 'ROUTE_32', 'ROUTE_35', 'ROUTE_36', 'ROUTE_38', 'ROUTE_42', 'ILEX_FOREST', 'UNION_CAVE_1F', 'DARK_CAVE_VIOLET_ENTRANCE',
        'LAKE_OF_RAGE', 'ROUTE_41', 'ROUTE_26', 'VIRIDIAN_FOREST', 'ROUTE_1', 'NATIONAL_PARK', 'MOUNT_MORTAR_1F_OUTSIDE']
HOURS = [('morn', 7), ('day', 13), ('nite', 22)]


def start_tile(g, passable=collision.walkable):
    w, h = 2 * g.rd('wMapWidth'), 2 * g.rd('wMapHeight')
    walk = [(x, y) for y in range(h) for x in range(w) if passable(g, x, y)]
    if not walk:
        return None
    seen, best = set(), []
    for t in walk:
        if t in seen:
            continue
        comp = wildpop.reachable(g, t, passable)
        seen |= comp
        if len(comp) > len(best):
            best = list(comp)
    cx = sum(t[0] for t in best) / len(best)
    cy = sum(t[1] for t in best) / len(best)
    return min(best, key=lambda t: (t[0] - cx) ** 2 + (t[1] - cy) ** 2)


def measure_connection(g, presence, profiler, base):
    """A real Route 29 → Cherrygrove crossing, with a nearby wild population."""
    src, dst = 'ROUTE_29', 'CHERRYGROVE_CITY'
    direction, offset = next((d, o) for d, _, connected, o in mapdata.attributes()[src]['connections']
                             if connected == dst)
    g.unsnap(base)
    F.teleport(g, *map_ids(src), 2, 2, settle=120)
    edge = candidates(g, src, dst, direction, offset)
    w, h = g.rd('wMapWidth') * 2, g.rd('wMapHeight') * 2
    presence.reset()
    profiler.reset()
    for along in edge:
        g.unsnap(base)
        pos = {'west': (1, along), 'east': (w - 2, along),
               'north': (along, 1), 'south': (along, h - 2)}[direction]
        F.teleport(g, *map_ids(src), *pos, settle=120)
        before = wildpop.active_residents(g)
        presence.enabled = True
        try:
            for _ in range(7):
                g.hold(DIR[direction], 16)
                g.tick(4)
                if F.where(g)[:2] == map_ids(dst) and g.rd('wMapStatus') == 2:
                    return {'crossed': True, 'from': src, 'to': dst, 'initial_live': len(before),
                            'outgoing_live_retained': count_outgoing(g, map_ids(src)),
                            'dormant_cache_after_crossing': len(wildpop.dormant_records(g)),
                            'events': presence.summary(), 'profile': profiler.result()}
                if g.in_battle():
                    break
        finally:
            presence.enabled = False
    return {'crossed': False, 'from': src, 'to': dst, 'candidate_tiles': len(edge)}


def count_outgoing(g, origin):
    if 'wWildActiveOrigins' not in g.sym:
        return 0
    return sum((g.rd('wWildActiveOrigins', 4 * i), g.rd('wWildActiveOrigins', 4 * i + 1)) == origin
               for i in wildpop.active_slots(g))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rom')
    parser.add_argument('out')
    parser.add_argument('steps', type=int, nargs='?', default=200)
    parser.add_argument('maps', nargs='*')
    parser.add_argument('--seed', type=int, default=7)
    parser.add_argument('--mode', choices=('walk', 'run', 'bike', 'surf'), default='walk')
    parser.add_argument('--encounters', action='store_true', help='allow real wild battles before restoring the route fixture')
    parser.add_argument('--connection', action='store_true', help='also walk a real Route 29 map connection')
    parser.add_argument('--frame-oam', action='store_true', help='monitor shadow and DMA OAM every overworld frame')
    args = parser.parse_args()
    rom, out, steps, maps = args.rom, args.out, args.steps, args.maps or MAPS
    g = Game(rom=rom, workdir='/tmp/wild-measure-%d' % os.getpid())
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    T.raise_counter(g, 0, 1)
    if args.mode in ('walk', 'run'):
        g.wr('wOptions2', g.rd('wOptions2') & ~(1 << C['RUNNING_SHOES']))
    result = {}
    lag = LagMeter(g)
    presence = wildpop.PresenceProbe(g)
    profiler = WildProfile(g, presence, every_frame=args.frame_oam)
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
        samp = wildpop.Sampler(g, seed=args.seed, mode=args.mode, allow_encounters=args.encounters)
        st = start_tile(g, samp.passable)
        if st is None:
            g.frame_hooks.remove(samp._zero_bump)
            print(m, 'no walkable tile')
            continue
        census = wildpop.map_census(g)
        samp.lag = lag
        samp.presence = presence
        presence.reset()
        profiler.reset()
        entries, retraces, menus = {}, {}, {}
        samp.profile = bool(os.environ.get('WILD_PROBES'))   # lag sorted by what the step did (tried to spawn / placed one)
        for hname, hour in HOURS:
            g.unsnap(approach)
            lag.prev = g.rd('hVBlankCounter')
            T.set_hour(g, hour)
            state = {'bike': 'PLAYER_BIKE', 'surf': 'PLAYER_SURF'}.get(args.mode)
            if state:
                g.wr('wPlayerState', C[state])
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
            g.restore_point()
            before = presence.counts.copy()
            residents = wildpop.resident_positions(g)
            presence.enabled = True
            g.press('start', hold=4, wait=28)
            g.press('b', hold=4, wait=28)
            presence.enabled = False
            menus[hname] = {'before': len(residents),
                            'retained': len(residents.keys() & wildpop.resident_positions(g).keys()),
                            'events': dict(presence.counts - before)}
        summary = samp.summary()
        summary.update(presence.summary())
        summary['covered_prefill'] = entries
        summary['retrace'] = retraces
        summary['menu_events'] = menus
        summary['profile'] = profiler.result()
        completed = profiler.events['travel.completed_steps']
        battles = profiler.events['encounter.wild_battle_started']
        summary['wild_battles_started'] = battles
        summary['wild_battles_per_100_steps'] = round(100 * battles / completed, 2) if completed else None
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
    if args.connection:
        result['_connection'] = measure_connection(g, presence, profiler, base)
        print('connection', result['_connection'], flush=True)
    with open(out, 'w') as handle:
        json.dump(result, handle, indent=1, sort_keys=True)
    g.close()


if __name__ == '__main__':
    main()
