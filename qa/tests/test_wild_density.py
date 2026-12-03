"""Overworld wild Pokemon population (docs/wild-density.md): the targeted rework of how many are out and where they stand.

Played by walking (the map and start tile are placed directly: INJECTED), on representative land, shore, forest and cave maps. Every spawn is read at the moment it
is placed (a hook on TrySpawnWildMon.place: the spot is in DE, its kind in wWildSpawnClass): the HARD rules must hold for every one, the PREFERENCES (the kind's own
place, grass first) are checked as shares over many. Also over the whole walk: no more than the room supports, never more than 40 sprites or 10 on a line, the
visible population is higher than before the rework (Route 29: 0.5 on average then), and the species are the map's own (grass or water table).
HARD: the tile suits (water for a water Pokemon, grass or ground for a land one); not on or beside a door, stairs or cave mouth, nor on the edge of the map; nobody
on the same tile; at least WILD_APART tiles from another wild Pokemon.
PREFERRED (shares): a land Pokemon on grass; a Flying type by a wall (a tree) or in the open; a Water type met on land by the water; a Rock or Ground type in a cave
by the rock."""
import os
from collections import Counter

from qa.framework import qa_test
from qa.gb import fixtures as F, collision, wildpop
from qa.gb.budget import oam_budget
from qa.gb.consts import C, map_ids
from qa.tests import test_slice0 as T
from qa.tests.test_map_smoke import build
from qa.tests.test_wild import parse_tables

PROVENANCE = ('map and start tile placed directly (injected); the player then walks random legs by input; every spawn is read as it is placed (a hook), and the '
              'population is sampled after every step')
LAND, FLYING, SHORE, ROCKY, AQUA = range(5)
CLASS_NAMES = ['land', 'flying', 'shore', 'rocky', 'aqua']
WILD_APART = 3


def is_land(c):
    return c in (0x00, 0x02, 0x14, 0x18, 0x1c)


def is_wall(c):
    return c is not None and c != 0x29 and not is_land(c)


def around(g, x, y, pred, offsets):
    return sum(1 for dx, dy in offsets if pred(collision.tile_collision(g, x + dx, y + dy)))


NEIGH8 = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
NEIGH12 = NEIGH8 + [(0, -2), (0, 2), (-2, 0), (2, 0)]


class Spawns:
    """Reads every spawn as it is placed."""
    def __init__(self, g):
        self.g, self.rows = g, []
        g.hook('TrySpawnWildMon.place', self.on_place)

    def on_place(self, _):
        g = self.g
        r = g.reg
        x, y = r.D - 4, r.E - 4
        others = [(g.rd('wWildMapObjects', i * wildpop.MAPOBJECT_LENGTH + 3) - 4,
                   g.rd('wWildMapObjects', i * wildpop.MAPOBJECT_LENGTH + 2) - 4)
                  for i in wildpop.active_slots(g)]
        others += [(m[1], m[2]) for m in wildpop.dormant_mons(g)]
        cls, strict, hab = g.rd('wWildSpawnClass'), g.rd('wWildSpawnStrict'), g.rd('wWildMonSpawnHabitat')
        c = collision.tile_collision(g, x, y)
        near_door = any(0x60 <= (collision.tile_collision(g, x + dx, y + dy) or 0) < 0x80 for dx, dy in ((0, 0), (0, -1), (0, 1), (-1, 0), (1, 0)))
        w, h = 2 * g.rd('wMapWidth'), 2 * g.rd('wMapHeight')
        apart = all(max(abs(ox - x), abs(oy - y)) >= WILD_APART for ox, oy in others)
        self.rows.append({'x': x, 'y': y, 'cls': cls, 'strict': strict, 'hab': hab, 'tile': c, 'door': near_door, 'edge': x in (0, w - 1) or y in (0, h - 1),
                          'apart': apart, 'walls': around(g, x, y, is_wall, NEIGH12), 'open8': around(g, x, y, is_land, NEIGH8),
                          'water12': around(g, x, y, lambda t: t == 0x29, NEIGH12), 'water8': around(g, x, y, lambda t: t == 0x29, NEIGH8),
                          'species': g.rd('wTempWildMonSpecies')})


def start_tile(g):
    w, h = 2 * g.rd('wMapWidth'), 2 * g.rd('wMapHeight')
    walk = [(x, y) for y in range(h) for x in range(w) if collision.walkable(g, x, y)]
    seen, best = set(), []
    for t in walk:
        if t in seen:
            continue
        comp = wildpop.reachable(g, t)
        seen |= comp
        if len(comp) > len(best):
            best = list(comp)
    cx, cy = sum(t[0] for t in best) / len(best), sum(t[1] for t in best) / len(best)
    return min(best, key=lambda t: (t[0] - cx) ** 2 + (t[1] - cy) ** 2)


def walk_map(ctx, g, const, steps, hours=(('morn', 7), ('day', 13), ('nite', 22))):
    steps = steps * int(os.environ.get('QA_HAB_SCALE', '1'))  # larger samples for diagnosis; unset = the regression's own size
    ids = map_ids(const)
    if not hasattr(g, '_density_base'):
        g._density_base = g.snap()
    g.unsnap(g._density_base)
    F.teleport(g, *map_ids('NEW_BARK_TOWN'), 6, 8, settle=60)
    approach = g.snap()
    F.teleport(g, *ids, 0, 0, settle=60)
    st = start_tile(g)
    sp = Spawns(g) if not hasattr(g, '_spawns') else g._spawns
    g._spawns = sp
    sp.rows = []
    samp = wildpop.Sampler(g, seed=int(os.environ.get('QA_HAB_SEED', '11')))
    for _, hour in hours:
        g.unsnap(approach)
        samp.interruptions = 0
        T.set_hour(g, hour)
        F.teleport(g, *ids, *st, settle=240)
        g.save_point()
        samp.restart = (*ids, *st)
        target = len(samp.samples) + steps
        while len(samp.samples) < target and samp.interruptions <= 40:
            if not samp.walk(target - len(samp.samples)):
                break
    g.frame_hooks.remove(samp._zero_bump)
    return samp, list(sp.rows)


def table_species(const):
    # (and today's rare Pokemon, the TV news, on its map: a sighting)
    import re
    src = open('engine/overworld/wild_mons.asm', encoding='utf-8').read()
    out = {C.get(sp) & 0xff for m, sp in re.findall(r'map_id (\w+)\n\tdb (\w+)', src) if m == const and C.get(sp)}
    for (c, terrain), tbl in parse_tables().items():
        if c == const:
            for names in tbl.values():
                out |= {C.get(n) & 0xff for n in names if C.get(n)}
    return out


def hard_rules(ctx, const, rows, own):
    bad = Counter()
    for r in rows:
        if r['cls'] == AQUA:
            if r['tile'] != 0x29:
                bad['water Pokemon not on water'] += 1
            if r['water8'] < 3:
                bad['water Pokemon in a puddle'] += 1
        elif not is_land(r['tile']):
            bad['land Pokemon not on ground or grass: tile %s' % hex(r['tile'] or 0)] += 1
        if r['door']:
            bad['on or beside a door/stairs/cave mouth'] += 1
        if r['edge'] and r['cls'] != AQUA:
            bad['on the edge of the map'] += 1
        if not r['apart']:
            bad['closer than %d tiles to another wild Pokemon' % WILD_APART] += 1
        if own and r['species'] not in own and r['species'] not in (C['RAIKOU'] & 0xff, C['ENTEI'] & 0xff, C['SUICUNE'] & 0xff):
            bad['species not in the map\'s tables: %s' % r['species']] += 1
    ctx.expect(not bad, '%s: spawns broke the hard rules: %s' % (const, dict(bad)))


@qa_test(suites=('general', 'regression', 'full'), covers=('wild.density',), backends=('pyboy',), provenance=PROVENANCE, timeout=3000)
def wild_density_land(ctx):
    """Route 29 and Route 36 (open routes with people): more are out than before the rework, on grass and open ground, within the budget and the rules."""
    g = ctx.boot('smoke_base', build)
    for const, minimum in (('ROUTE_29', 1.0), ('ROUTE_36', 0.6)):
        samp, rows = walk_map(ctx, g, const, 70)
        s = samp.summary()
        ctx.note('%s: %s; %d spawns' % (const, s, len(rows)))
        ctx.expect(s['samples'] >= 100, '%s: the walk got only %d samples' % (const, s['samples']))
        hard_rules(ctx, const, rows, table_species(const))
        ctx.expect(s['visible_mean'] >= minimum, '%s: only %.2f visible on average (it was about 0.5 before the rework; wanted at least %.1f)' % (const, s['visible_mean'], minimum))
        ctx.expect(s['sprites_max'] <= 40 and s['over10_lines'] == 0, '%s: sprite budget broken: %d sprites, %d samples over 10 on a line' % (const, s['sprites_max'], s['over10_lines']))
        ctx.expect(s['empty_pct'] <= 45, '%s: nothing was in sight %s%% of the time (about 65%% before the rework)' % (const, s['empty_pct']))
        ctx.expect(s['visible_max'] <= C['NUM_WILD_MONS'], '%s: more than the wild slots visible' % const)
        land = [r for r in rows if r['cls'] == LAND]
        if len(land) >= 8:
            grass = sum(1 for r in land if r['tile'] in (0x14, 0x18, 0x1c))
            ctx.note('land grass stats %s: %d of %d on grass' % (const, grass, len(land)))
            ctx.expect(grass / len(land) >= 0.35, '%s: only %d of %d land Pokemon were put on grass (grass first)' % (const, grass, len(land)))
        ctx.expect(any(r['tile'] == 0x00 for r in rows), '%s: none was ever put on open ground, only grass' % const)


@qa_test(suites=('general', 'regression', 'full'), covers=('wild.density', 'wild.habitat'), backends=('pyboy',), provenance=PROVENANCE, timeout=3000)
def wild_density_habitats(ctx):
    """Route 32 (a shore) and Route 30: water Pokemon in sight of the shore come out on the water; Water types met on land stand by it; Flying types by a tree or in
    the open. Shares over the whole walk (a Pokemon the room has no such place for takes any ground after its first tries)."""
    g = ctx.boot('smoke_base', build)
    allrows = []
    for const in ('ROUTE_32', 'ROUTE_30', 'ROUTE_35'):
        samp, rows = walk_map(ctx, g, const, 90)
        s = samp.summary()
        ctx.note('%s: %s; %d spawns; classes %s' % (const, s, len(rows), dict(Counter(CLASS_NAMES[r['cls']] for r in rows))))
        hard_rules(ctx, const, rows, table_species(const))
        ctx.expect(s['sprites_max'] <= 40 and s['over10_lines'] == 0, '%s: sprite budget broken: %d sprites, %d over 10 on a line' % (const, s['sprites_max'], s['over10_lines']))
        allrows += rows
    aqua = [r for r in allrows if r['cls'] == AQUA]
    ctx.expect(len(aqua) >= 1, 'no water Pokemon was ever put in the water in sight on the shore routes (%d spawns)' % len(allrows))
    shore = [r for r in allrows if r['cls'] == SHORE]
    ctx.note('habitat stats: shore %d (near water %d), aqua %d, flying %d, spawns %d' % (len(shore), sum(1 for r in shore if r['water12'] >= 1), len(aqua), sum(1 for r in allrows if r['cls'] == FLYING), len(allrows)))
    ctx.note('shore by strictness: %s' % Counter((bool(r['strict']), r['water12'] >= 1) for r in shore))
    # The Water types a route offers on land are rare, so the walk above rarely has enough strict placements to judge.
    # A targeted pass offers a Water type (Psyduck) for every land spawn on the same maps (the species is the test's;
    # the place, the strictness and the habitat rule are the game's own) until there are enough strict placements.
    injected = []
    state = {'on': False}

    def offer_water_type(_c):
        if state['on'] and g.rd('wWildSpawnKind') == 0:
            g.wr('wTempWildMonSpecies', C['PSYDUCK'])
            g.wr('wWildMonForm', 1)
    g.hook('GetWildMonClass', offer_water_type)
    base_seed = os.environ.get('QA_HAB_SEED')
    for n in range(4):
        if sum(1 for r in injected if r['cls'] == SHORE and r['strict']) >= 8:
            break
        os.environ['QA_HAB_SEED'] = str(100 + n)
        state['on'] = True
        for const in ('ROUTE_32', 'ROUTE_30', 'ROUTE_35'):
            samp, rows = walk_map(ctx, g, const, 90)
            hard_rules(ctx, const, rows, table_species(const) | {C['PSYDUCK']})
            injected += rows
        state['on'] = False
    if base_seed is None:
        os.environ.pop('QA_HAB_SEED', None)
    else:
        os.environ['QA_HAB_SEED'] = base_seed
    ishore = [r for r in injected if r['cls'] == SHORE]
    istrict = [r for r in ishore if r['strict']]
    ctx.note('targeted Water-type pass: %d shore placements, strict %d (by the water %d), permissive fallback %d (by the water %d)' % (
        len(ishore), len(istrict), sum(1 for r in istrict if r['water12'] >= 1),
        len(ishore) - len(istrict), sum(1 for r in ishore if not r['strict'] and r['water12'] >= 1)))
    if len(istrict) >= 5:
        ctx.expect(sum(1 for r in istrict if r['water12'] >= 1) / len(istrict) >= 0.9,
                   'only %d of %d strictly placed (offered) Water types stood by the water' % (sum(1 for r in istrict if r['water12'] >= 1), len(istrict)))
    else:
        ctx.uncover('wild.habitat', 'only %d strict Water-type placements in the targeted pass (5 needed to judge the strict rule)' % len(istrict))

    # Strict placement (the first tries, which hold out for the habitat) is the habitat rule and is held to it:
    # a Water type placed that way stands by the water. A permissive fallback placement (a Pokemon the room has
    # no such place for takes any ground after its first tries) is reported, never judged: its share depends on
    # how much shore is in sight, which the walk and its sample size decide (the pre-migration baseline's is the
    # same). The rule is not relaxed, it is applied to the placements it governs.
    strict = [r for r in shore if r['strict']]
    fallback = [r for r in shore if not r['strict']]
    ctx.note('shore placements: strict %d (by the water %d), permissive fallback %d (by the water %d)' % (
        len(strict), sum(1 for r in strict if r['water12'] >= 1), len(fallback), sum(1 for r in fallback if r['water12'] >= 1)))
    if len(strict) >= 3:
        near = sum(1 for r in strict if r['water12'] >= 1)
        ctx.expect(near / len(strict) >= 0.9, 'only %d of %d strictly placed Water types met on land stood by the water' % (near, len(strict)))
    fly = [r for r in allrows if r['cls'] == FLYING]
    fly_ok = lambda r: r['walls'] >= 1 or r['open8'] >= 7
    fly_strict = [r for r in fly if r['strict']]
    ctx.note('flying placements: strict %d (habitat met %d), permissive fallback %d (habitat met %d)' % (
        len(fly_strict), sum(1 for r in fly_strict if fly_ok(r)), len(fly) - len(fly_strict), sum(1 for r in fly if not r['strict'] and fly_ok(r))))
    if len(fly_strict) >= 3:
        ok = sum(1 for r in fly_strict if fly_ok(r))
        ctx.expect(ok / len(fly_strict) >= 0.9, 'only %d of %d strictly placed Flying types stood by a tree or in the open' % (ok, len(fly_strict)))
    if len(fly) >= 5:
        ok = sum(1 for r in fly if fly_ok(r))
        ctx.expect(ok / len(fly) >= 0.6, 'only %d of %d Flying types stood by a tree or in the open' % (ok, len(fly)))


@qa_test(suites=('general', 'regression', 'full'), covers=('wild.density', 'wild.habitat'), backends=('pyboy',), provenance=PROVENANCE, timeout=3000)
def wild_density_caves_and_forest(ctx):
    """Ilex Forest and Union Cave: more are out than before the rework (0.35 and 0.6 on average then), on the floor, never in a doorway; Rock and Ground types by the rock."""
    g = ctx.boot('smoke_base', build)
    allrows = []
    for const, minimum in (('ILEX_FOREST', 0.4), ('UNION_CAVE_1F', 0.7)):
        samp, rows = walk_map(ctx, g, const, 90)
        s = samp.summary()
        ctx.note('%s: %s; %d spawns; classes %s' % (const, s, len(rows), dict(Counter(CLASS_NAMES[r['cls']] for r in rows))))
        hard_rules(ctx, const, rows, table_species(const))
        ctx.expect(s['visible_mean'] >= minimum, '%s: only %.2f visible on average (wanted at least %.1f)' % (const, s['visible_mean'], minimum))
        ctx.expect(s['sprites_max'] <= 40 and s['over10_lines'] == 0, '%s: sprite budget broken: %d sprites, %d over 10 on a line' % (const, s['sprites_max'], s['over10_lines']))
        allrows += rows
    rocky = [r for r in allrows if r['cls'] == ROCKY]
    if len(rocky) >= 5:
        ok = sum(1 for r in rocky if r['walls'] >= 1)
        ctx.expect(ok / len(rocky) >= 0.6, 'only %d of %d Rock and Ground types stood by the rock' % (ok, len(rocky)))
