"""Slice 16 of The Awakening of Johto: the Rocket Research Station, part 1."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import PROVENANCE, flag, counter, set_hour, setflag, new_game, mash
from qa.tests.test_slice2 import at

ADVC = 14
FOUND, POWER = 76, 77
TANKS = (78, 79, 80)
EXECS = (81, 82, 83, 84)
REC = (85, 86, 87)


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


def press_at(g, mp, stand, d, frames=500, until=None):
    at(g, mp, stand, d, frames=frames, until=until)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice16',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def slice16_station_found_in_a_storm_and_powered_in_order(ctx):
    """The rock face is plain in clear weather and opens in a thunderstorm; the switches only open the door in the log's order (B, A, C), a wrong one
    starts over; the sealed door needs the power."""
    g = new_game(ctx)
    F.teleport(g, *map_ids('LAKE_OF_RAGE'), 19, 28, settle=150)
    g.tick(100)
    g.wr('wCurWeather', 0)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    mash(g, 300, button='b')
    ctx.expect(here(g) == map_ids('LAKE_OF_RAGE') and not flag(g, FOUND), 'the rock face opened in clear weather')
    F.teleport(g, *map_ids('LAKE_OF_RAGE'), 19, 28, settle=150)
    g.tick(100)
    g.wr('wCurWeather', 3)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    mash(g, 900, until=lambda g: here(g) == map_ids('ROCKET_STATION_1F'), button='b')
    g.tick(100)
    ctx.expect(here(g) == map_ids('ROCKET_STATION_1F') and flag(g, FOUND) and counter(g, ADVC) == 1 and flag(g, 256 + 58), 'the storm did not open the Station')
    # the sealed door without power
    at(g, 'ROCKET_STATION_1F', (3, 16), 'down', frames=300)
    ctx.expect(here(g) == map_ids('ROCKET_STATION_1F'), 'the sealed door opened without power')
    # a wrong order (A first), then the right one (B, A, C)
    for stand, d, y in (((1, 2), 'left', 2), ):
        at(g, 'ROCKET_STATION_1F', stand, d, frames=300)
    ctx.expect(not flag(g, POWER), 'one switch powered the Station')
    for stand in ((1, 9), (1, 2), (1, 13)):                  # B, A, C
        F.teleport(g, *map_ids('ROCKET_STATION_1F'), *stand, settle=100)
        g.tick(60)
        set_facing(g, 'left')
        g.press('a', 4, 30)
        mash(g, 600, until=lambda g: g.rd('wScriptRunning') == 0 and False, button='b')
    mash(g, 600, until=lambda g: flag(g, POWER) and g.rd('wScriptRunning') == 0, button='b')
    ctx.expect(flag(g, POWER) and counter(g, ADVC) == 2, 'the switches in the log\'s order did not restore power')
    ctx.expect(g.rd('wCinematicFlags') == 0, 'the power scene left a scene on')
    at(g, 'ROCKET_STATION_1F', (3, 16), 'down', frames=600, until=lambda g: here(g) == map_ids('ROCKET_STATION_2F'))
    g.tick(100)
    ctx.expect(here(g) == map_ids('ROCKET_STATION_2F'), 'the powered door did not open to the second floor')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice16',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def slice16_tanks_executives_and_records(ctx):
    """On the second floor: each tank may be opened once; the four executives' traces are read and noted together; the records are given, deleted or
    left, once, with the Station's stage reaching 3."""
    g = new_game(ctx)
    for fl in (FOUND, POWER):
        setflag(g, fl)
    for i, x in enumerate((5, 8, 11)):
        press_at(g, 'ROCKET_STATION_2F', (x, 13), 'up', frames=300)
        for _ in range(3):
            if flag(g, TANKS[i]):
                break
            F.teleport(g, *map_ids('ROCKET_STATION_2F'), x, 13, settle=100)
            g.tick(60)
            set_facing(g, 'up')
            if not hasattr(g, '_tank_menu'):
                g._tank_menu = {'m': False}
                g.hook('VerticalMenu', lambda *a: g._tank_menu.__setitem__('m', True))
            g._tank_menu['m'] = False
            g.press('a', 4, 30)
            for k in range(400):            # (batch 27: each tank is a rescue of its own) press through the text to its menu
                g.tick(6)
                if g._tank_menu['m']:
                    g._tank_menu['m'] = False
                    g.tick(20)
                    if i == 1:              # tank 2: no Cut in this party, so the valve wheel (the second choice)
                        g.press('down', 4, 10)
                    g.press('a', 4, 30)     # tank 1: soothe it; tank 3: yes, carry it
                    break
                if g.rd('wScriptRunning') and k % 3 == 0:
                    g.press('a', 3, 3)
            mash(g, 900, until=lambda g, i=i: flag(g, TANKS[i]) and g.rd('wScriptRunning') == 0, button='a')
        ctx.expect(flag(g, TANKS[i]), 'tank %d was not opened' % (i + 1))
    ctx.expect(flag(g, 256 + 59), 'opening a tank did not write the tanks note')
    for i, x in enumerate((14, 16, 18, 20)):
        press_at(g, 'ROCKET_STATION_2F', (x, 13), 'up', frames=500, until=lambda g, i=i: flag(g, EXECS[i]) and g.rd('wScriptRunning') == 0)
        ctx.expect(flag(g, EXECS[i]), 'executive %d\'s trace was not read' % i)
    ctx.expect(flag(g, 256 + 60), 'all four traces did not write the executives note')
    F.teleport(g, *map_ids('ROCKET_STATION_2F'), 22, 13, settle=100)
    g.tick(80)
    set_facing(g, 'right')
    g.press('a', 4, 30)
    for _ in range(6):
        g.tick(40)
        g.press('a', 4, 20)                 # the text pages and the menu's first choice: give to Elm
    mash(g, 600, until=lambda g: any(flag(g, f) for f in REC) and g.rd('wScriptRunning') == 0, button='a')
    g.tick(60)
    ctx.expect(sum(flag(g, f) for f in REC) == 1 and counter(g, ADVC) == 3 and flag(g, 256 + 61), 'the records were not decided exactly once')
    ctx.expect(g.rd('wCinematicFlags') == 0 and g.rd('wBattleMode') == 0, 'the Station left a scene on or started a battle')
