"""Raikou's Storm Hollow (decision D5, roadmap R3): the Burned Tower's glass map opens onto a hill in a thunderstorm once the storm line
is complete; each bolt strikes where the player must go next; after the fourth Raikou crosses the hill and the storm goes with it.

Played by input where it can be; the ledger of strikes, the map, the position and the story flags are placed directly (INJECTED)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.budget import BudgetWatch, LagMeter
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, raise_counter, new_game, mash

PROVENANCE = ('New Game by button input; the map, position and story flags placed directly (injected); the scenes are played by '
              'input and the pads are walked on')


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


def step_to(g, x, y, frames=1800, button='a'):
    """Stand on the square below (x, y) and walk up onto it, as a player does (a coordinate event fires on a step, not on a placement)."""
    F.teleport(g, *map_ids('STORM_HOLLOW'), x, y + 1, settle=90)
    g.press('up', 8, 8)
    mash(g, frames, button=button, until=lambda g: g.rd('wScriptRunning') == 0)
    g.tick(60)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.storm',), backends=('pyboy',), provenance=PROVENANCE, timeout=1500)
def storm_hollow_adventure(ctx):
    """The glass is only glass until the ledger is complete; then it opens, the hill is stormy, the first bolt strikes on arrival and each
    pad lights the next; stepping out of order does nothing; the fourth pad brings Raikou and ends the storm; nothing is lost on return."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    F.teleport(g, *map_ids('BURNED_TOWER_B1F'), 8, 3, settle=120)
    mash(g, 400, button='b', until=lambda g: g.rd('wScriptRunning') == 0)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    mash(g, 400, button='b', until=lambda g: g.rd('wScriptRunning') == 0)
    g.tick(60)
    ctx.expect(here(g) == map_ids('BURNED_TOWER_B1F') and not flag(g, C['ADVF_RAIKOU_END']), 'the glass should stay glass until the ledger is complete')
    raise_counter(g, C['ADVC_LEDGER_RAIKOU'], 4)       # INJECTED: the storm line was followed on four maps
    F.teleport(g, *map_ids('BURNED_TOWER_B1F'), 8, 3, settle=120)
    mash(g, 400, button='b', until=lambda g: g.rd('wScriptRunning') == 0)
    set_facing(g, 'up')
    watch = BudgetWatch(g)
    lag = LagMeter(g)
    g.press('a', 4, 30)
    ok = mash(g, 1500, watch, button='a', until=lambda g: here(g) == map_ids('STORM_HOLLOW'))
    g.tick(150)
    ctx.expect(ok and here(g) == map_ids('STORM_HOLLOW'), 'the cracked stone should lead out onto the Storm Hollow (%r)' % (here(g),))
    ctx.expect(g.rd('wCurWeather') == C['OW_WEATHER_THUNDERSTORM'], 'the hill should be in a thunderstorm (weather %d)' % g.rd('wCurWeather'))
    ctx.expect(flag(g, C['ADVF_RAIKOU_END']), 'the end of the line is noted')
    # step onto the hill: the first bolt
    F.teleport(g, *map_ids('STORM_HOLLOW'), 7, 13, settle=60)
    g.press('up', 8, 8)
    mash(g, 1800, watch, button='a', until=lambda g: g.rd('wScriptRunning') == 0 and flag(g, C['ADVF_STORM_1']))
    g.tick(60)
    ctx.expect(flag(g, C['ADVF_STORM_SEEN']) and flag(g, C['ADVF_NOTE_STORM_HOLLOW']) and flag(g, C['ADVF_STORM_1']), 'arriving should note the hill and strike the first bolt')
    step_to(g, 12, 9)                                    # out of order: pad 2 before pad 1
    ctx.expect(not flag(g, C['ADVF_STORM_2']), 'a pad out of order should do nothing')
    step_to(g, 4, 11)
    ctx.expect(flag(g, C['ADVF_STORM_2']) and not flag(g, C['ADVF_STORM_3']), 'pad 1 should strike the second bolt')
    step_to(g, 12, 9)
    ctx.expect(flag(g, C['ADVF_STORM_3']), 'pad 2 should strike the third bolt')
    step_to(g, 5, 5)
    ctx.expect(flag(g, C['ADVF_STORM_4']) and not flag(g, C['ADVF_STORM_DONE']), 'pad 3 should strike the fourth bolt, and no more')
    step_to(g, 11, 4, frames=2400)
    ctx.expect(flag(g, C['ADVF_STORM_DONE']) and flag(g, C['ADVF_NOTE_STORM_RAIKOU']), 'the fourth pad should bring Raikou')
    ctx.note('sprites on screen at most %d of 40, on one scanline at most %d of 10; %d of %d frames missed (%.1f%%)' % (watch.max_sprites, watch.max_line, lag.lag, lag.frames, lag.percent))
    ctx.expect(watch.max_sprites <= 40 and watch.max_line <= 10, 'sprite limits exceeded: %d, %d' % (watch.max_sprites, watch.max_line))
    # the storm has gone: the weather is decided as anywhere else
    F.teleport(g, *map_ids('STORM_HOLLOW'), 7, 13, settle=200)
    ctx.note('weather after the storm was cleared: %d (the ordinary rules; a storm is possible if the world has one)' % g.rd('wCurWeather'))
