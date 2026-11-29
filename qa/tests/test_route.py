"""The smugglers' route (decisions D27, D28 item 6; docs/rocket-refinement-design.md): a freight tunnel from Lake of Rage to the Station. The hatch opens
once the Mahogany base is cleared; four guards watch two stretches by sight lines; being seen starts a battle (once); the lamp breakers blind a stretch;
the sight lines leave a way through (STATIC search); the logbook differs by what became of the records. Played by input; the map, position and earlier flags
are placed directly (INJECTED); the battles are started, not fought."""
import re
from collections import deque

from qa.framework import qa_test
from qa.gb import fixtures as F, saves
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, raise_counter, new_game, mash

PROVENANCE = ('New Game by button input; the map, position and earlier flags placed directly (injected); the hatch, the lamps, the sight lines and the logbook '
              'are played by input; the guards\' battles are started but not fought; the sneaking route is searched on the map as built')
ROUTE = 'SMUGGLERS_ROUTE'


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


def clean(g):
    return g.rd('wCinematicFlags') == 0 and g.rd('wScriptRunning') == 0 and g.rd('wStateFlags') & 0x80 == 0


def walk_probe(g, stand, d, frames=600, answers=()):
    """Teleport to `stand`, take one step d (a walked step: coord events need one), and report whether a battle began."""
    if not hasattr(g, '_rt'):
        g._rt = {'n': 0, 'm': False}
        g.hook('StartBattle', lambda *a: g._rt.__setitem__('n', g._rt['n'] + 1))
        g.hook('VerticalMenu', lambda *a: g._rt.__setitem__('m', True))
    before = g._rt['n']
    F.teleport(g, *map_ids(ROUTE), *stand, settle=90)
    g.press(d, 14, 20)
    for i in range(frames // 4):
        g.tick(4)
        if g._rt['n'] > before:
            return True
        if g.rd('wScriptRunning') and i % 3 == 0:
            g.press('a', 3, 3)
    return g._rt['n'] > before


def talk(g, stand, d, until=lambda g: True, frames=1500):
    if not hasattr(g, '_rt'):
        walk_probe(g, stand, 'up', frames=1)
    g._rt['m'] = False
    F.teleport(g, *map_ids(ROUTE), *stand, settle=90)
    set_facing(g, d)
    g.press('a', 4, 30)
    g.tick(40)
    for i in range(frames // 4):
        g.tick(4)
        running = g.rd('wScriptRunning') != 0
        if g._rt['m']:
            g._rt['m'] = False
            g.tick(20)
            g.press('a', 4, 30)
        elif running and i % 3 == 0:
            g.press('a', 3, 3)
        elif not running and i > 20 and until(g):
            break
    g.tick(60)


def sneaking_path():
    """STATIC: is there a path from the entrance to the exit that never steps on a sight line or into a guard, with the lamps still on?"""
    src = open('maps/SmugglersRoute.asm').read()
    wires = {(int(x), int(y)) for x, y in re.findall(r'coord_event\s+(\d+),\s+(\d+), SCENE_ALWAYS, SmugglersRouteGuard', src)}
    guards = {(int(x), int(y)) for x, y in re.findall(r'object_event\s+(\d+),\s+(\d+), SPRITE_ROCKET', src)}
    floor = {(x, y) for x in range(1, 15) for y in range(1, 27)}
    start, goal = (8, 25), (8, 2)
    seen = {start}
    q = deque([start])
    while q:
        p = q.popleft()
        if p == goal:
            return len(wires), True
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (p[0] + dx, p[1] + dy)
            if n in floor and n not in wires and n not in guards and n not in seen:
                seen.add(n)
                q.append(n)
    return len(wires), False


@qa_test(suites=('general', 'regression', 'full'), covers=('story.route',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def route_hatch_sight_lines_and_lamps(ctx):
    """STATIC: a sneaking path exists with the lamps on. The hatch is plain until the Mahogany base is cleared and leads down after. A sight line starts a
    battle; with the stretch's lamps out it does not; a guard who has been fought does not again; the lamp breakers set their flags."""
    wires, ok = sneaking_path()
    ctx.expect(wires == 20 and ok, 'a sneaking path should exist past the 20 sight-line squares (found %s)' % ok)
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    F.teleport(g, *map_ids('LAKE_OF_RAGE'), 17, 30, settle=90)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    mash(g, 300, until=lambda g: g.rd('wScriptRunning') == 0)
    ctx.expect(here(g) == map_ids('LAKE_OF_RAGE'), 'the hatch should be plain before the Mahogany base is cleared')
    saves.set_event(g, 'EVENT_CLEARED_ROCKET_HIDEOUT')
    F.teleport(g, *map_ids('LAKE_OF_RAGE'), 17, 30, settle=90)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    g.tick(40)
    ok = mash(g, 900, until=lambda g: here(g) == map_ids(ROUTE))
    g.tick(90)
    ctx.expect(ok and here(g) == map_ids(ROUTE), 'the hatch should lead into the tunnel once the base is cleared (%r)' % (here(g),))
    # a sight line: step onto (5, 19) from (5, 20): the first guard sees you
    ctx.expect(walk_probe(g, (5, 20), 'up'), 'a sight line should start a battle')
    ctx.expect(not flag(g, C['ADVF_ROUTE_G1']), 'the guard is fought once it is won, not before')
    # with the stretch's lamps out, nothing happens; with the guard beaten, nothing happens
    setflag(g, C['ADVF_ROUTE_L1'])
    ctx.expect(not walk_probe(g, (5, 20), 'up'), 'with the lamps out the guard should not see')
    g2 = new_game(ctx)
    raise_counter(g2, 0, 1)
    setflag(g2, C['ADVF_ROUTE_G1'])
    ctx.expect(not walk_probe(g2, (5, 20), 'up'), 'a guard who has been fought should not see again')
    # the lamp breaker
    g3 = new_game(ctx)
    raise_counter(g3, 0, 1)
    talk(g3, (1, 24), 'left', until=lambda g: flag(g, C['ADVF_ROUTE_L1']))
    ctx.expect(flag(g3, C['ADVF_ROUTE_L1']) and clean(g3), 'the first lamp breaker should put the lamps out')
    talk(g3, (14, 12), 'right', until=lambda g: flag(g, C['ADVF_ROUTE_L2']))
    ctx.expect(flag(g3, C['ADVF_ROUTE_L2']) and clean(g3), 'the second lamp breaker should put the lamps out')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.route',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def route_logbook_by_the_records_and_the_way_in(ctx):
    """The logbook is read (a note) and differs by what became of the records; the end of the tunnel leads into the Station."""
    seen = {}
    for records in ('ADVF_RECORDS_GIVEN', 'ADVF_RECORDS_DELETED', 'ADVF_RECORDS_LEFT'):
        g = new_game(ctx)
        raise_counter(g, 0, 1)
        setflag(g, C[records])
        talk(g, (4, 3), 'up', until=lambda g: flag(g, C['ADVF_NOTE_ROUTE_LOG']))
        seen[records] = (flag(g, C['ADVF_NOTE_ROUTE_LOG']), clean(g))
    ctx.expect(all(v == (True, True) for v in seen.values()), 'the logbook should be read cleanly under each records outcome: %r' % (seen,))
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    F.teleport(g, *map_ids(ROUTE), 7, 2, settle=90)
    g.press('up', 14, 20)
    g.tick(120)
    ctx.expect(here(g) == map_ids('ROCKET_STATION_1F'), 'the top of the tunnel should lead into the Station (%r)' % (here(g),))
