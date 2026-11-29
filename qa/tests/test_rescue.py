"""The Station's tank rescues and the Lake of Rage's outlet (decisions D27, D28 item 5; docs/rocket-refinement-design.md): each tank is a rescue of its own
(1 soothe, not rush or wait; 2 Cut the cables if the party can, or turn the valve; 3 carry the Magikarp); the drain grating leads to the outlet only when all three
are empty; there the released Pokemon swim and a fisherman has noticed. Played by input; the map and position are placed directly (INJECTED)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, raise_counter, new_game

PROVENANCE = 'New Game by button input; the map and position placed directly (injected); the rescues, the grating and the outlet are played by input'
ST2, OUTLET = 'ROCKET_STATION_2F', 'LAKE_OF_RAGE_OUTLET'


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


def clean(g):
    return g.rd('wCinematicFlags') == 0 and g.rd('wScriptRunning') == 0 and g.rd('wStateFlags') & 0x80 == 0


def session(g, answers, stand, d, mapname=ST2, frames=3000, until=lambda g: True, teleport=True):
    """Talk at `stand` facing d; every menu (yes/no included) takes the next answer (1-based; 0 = B), then A."""
    if not hasattr(g, '_menu'):
        g._menu = {'m': False}
        g.hook('VerticalMenu', lambda *a: g._menu.__setitem__('m', True))
    queue = list(answers)
    if teleport:
        F.teleport(g, *map_ids(mapname), *stand, settle=60)
    set_facing(g, d)
    g._menu['m'] = False
    g.press('a', 4, 30)
    g.tick(40)
    for i in range(frames // 4):
        g.tick(4)
        running = g.rd('wScriptRunning') != 0
        if g._menu['m']:
            g._menu['m'] = False
            g.tick(20)
            a = queue.pop(0) if queue else 0
            if a == 0:
                g.press('b', 4, 30)
            else:
                for _ in range(a - 1):
                    g.press('down', 4, 10)
                g.press('a', 4, 30)
        elif running and i % 3 == 0:
            g.press('a', 3, 3)
        elif not running and i > 20 and not queue and until(g):
            break
    g.tick(60)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.rescue',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def rescue_three_tanks_three_ways(ctx):
    """Tank 1: rushing and waiting fail, soothing frees it. Tank 2: Cut needs a party that knows Cut (this one does not); the valve always works. Tank 3: the Magikarp
    is carried. Each ends cleanly, once."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    session(g, [2], (5, 11), 'down')
    ctx.expect(not flag(g, C['ADVF_TANK_1']) and clean(g), 'rushing the first tank should not free it')
    session(g, [3], (5, 11), 'down')
    ctx.expect(not flag(g, C['ADVF_TANK_1']) and clean(g), 'waiting should not free it either')
    session(g, [1], (5, 11), 'down', until=lambda g: flag(g, C['ADVF_TANK_1']))
    ctx.expect(flag(g, C['ADVF_TANK_1']) and flag(g, C['ADVF_NOTE_RESCUE']) and clean(g), 'soothing should free the first Gyarados')
    session(g, [1], (8, 11), 'down')
    ctx.expect(not flag(g, C['ADVF_TANK_2']) and clean(g), 'Cut should not work without a Pokemon that knows it')
    session(g, [2], (8, 11), 'down', until=lambda g: flag(g, C['ADVF_TANK_2']))
    ctx.expect(flag(g, C['ADVF_TANK_2']) and clean(g), 'the valve wheel should free the second Gyarados')
    session(g, [1], (11, 11), 'down', until=lambda g: flag(g, C['ADVF_TANK_3']), frames=5000)
    ctx.expect(flag(g, C['ADVF_TANK_3']) and clean(g), 'carrying should free the Magikarp')
    session(g, [], (5, 11), 'down')
    ctx.expect(clean(g), 'an empty tank should only be looked at')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.rescue',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def rescue_grating_and_the_outlet(ctx):
    """The grating is shut until all three tanks are empty, then it leads to the outlet; the first step onto the shore shows the released Pokemon swimming; the
    fisherman talks about the lake by whether the signal is off."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    session(g, [], (22, 11), 'down', frames=600)
    ctx.expect(here(g) == map_ids(ST2), 'the grating should be shut while a tank is full')
    for n in ('ADVF_TANK_1', 'ADVF_TANK_2', 'ADVF_TANK_3'):
        setflag(g, C[n])
    session(g, [], (22, 11), 'down', until=lambda g: here(g) == map_ids(OUTLET), frames=1500)
    g.tick(90)
    ctx.expect(here(g) == map_ids(OUTLET), 'the open grating should lead to the outlet (%r)' % (here(g),))
    g.press('up', 15, 20)
    for i in range(1500):
        g.tick(6)
        running = g.rd('wScriptRunning') != 0
        if running and i % 3 == 0:
            g.press('a', 3, 3)
        elif not running and i > 20 and flag(g, C['ADVF_OUTLET_SEEN']):
            break
    g.tick(60)
    ctx.expect(flag(g, C['ADVF_OUTLET_SEEN']) and flag(g, C['ADVF_NOTE_OUTLET']) and clean(g), 'the first step should show the released Pokemon swimming')
    for signal in (False, True):
        g2 = new_game(ctx)
        raise_counter(g2, 0, 1)
        if signal:
            setflag(g2, C['ADVF_SIGNAL_OFF'])
        session(g2, [], (5, 12), 'up', mapname=OUTLET)
        ctx.expect(clean(g2), 'the fisherman should talk cleanly (signal off: %s)' % signal)
