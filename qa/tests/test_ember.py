"""Entei's Ember Hollow (decision D5, roadmap R3): the Burned Tower's warm ash opens onto a cave of its own once Entei's tracks
have been followed to the end; three cold hearths are lit with a spark carried from the fire by the steps; Entei then comes out.

Played by input where it can be; the chain of tracks, the map, the position and the story flags are placed directly where a
test says so (INJECTED)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.budget import BudgetWatch, LagMeter
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, raise_counter, new_game, mash, objects_of

PROVENANCE = ('New Game by button input; the map, position and story flags placed directly (injected); the scenes and every '
              'interaction in the hollow are played by input')


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


def press_a_at(g, x, y, direction, frames=900):
    F.teleport(g, *map_ids('EMBER_HOLLOW'), x, y, settle=60)
    set_facing(g, direction)
    g.press('a', 4, 30)
    mash(g, frames, button='a', until=lambda g: g.rd('wScriptRunning') == 0)
    g.tick(60)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.ember',), backends=('pyboy',), provenance=PROVENANCE, timeout=1500)
def ember_hollow_adventure(ctx):
    """The ash is only ash until the chain is complete; then it opens, the hollow can be entered and left, carrying a spark lights
    one hearth at a time, and the third makes Entei come; the notes are written and the scene stays inside the sprite limits."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    F.teleport(g, *map_ids('BURNED_TOWER_1F'), 4, 1, settle=120)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    mash(g, 400, button='b', until=lambda g: g.rd('wScriptRunning') == 0)
    g.tick(60)
    ctx.expect(here(g) == map_ids('BURNED_TOWER_1F'), 'the ash should stay ash until the tracks have been followed (%r)' % (here(g),))
    ctx.expect(not flag(g, C['ADVF_ENTEI_END']), 'the end is not reached yet')
    # INJECTED: Entei's tracks were followed on four maps
    raise_counter(g, C['ADVC_TRAIL_ENTEI'], C['BEAST_CHAIN_LENGTH'] if 'BEAST_CHAIN_LENGTH' in C else 4)
    F.teleport(g, *map_ids('BURNED_TOWER_1F'), 4, 1, settle=120)
    set_facing(g, 'up')
    watch = BudgetWatch(g)
    lag = LagMeter(g)
    g.press('a', 4, 30)
    ok = mash(g, 1500, watch, button='a', until=lambda g: here(g) == map_ids('EMBER_HOLLOW'))
    g.tick(120)
    ctx.expect(ok and here(g) == map_ids('EMBER_HOLLOW'), 'the opened ash should lead down to the Ember Hollow (%r)' % (here(g),))
    ctx.expect(flag(g, C['ADVF_ENTEI_END']) and flag(g, C['ADVF_NOTE_ENTEI_END']), 'the end of the chain is noted')
    # the hollow: seeing it, then the fire and the hearths
    F.teleport(g, *map_ids('EMBER_HOLLOW'), 6, 3, settle=60)
    g.press('down', 8, 8)
    mash(g, 600, button='b', until=lambda g: g.rd('wScriptRunning') == 0)
    ctx.expect(flag(g, C['ADVF_EMBER_SEEN']) and flag(g, C['ADVF_NOTE_EMBER_HOLLOW']), 'stepping into the hollow should note it')
    press_a_at(g, 3, 9, 'up')              # a hearth with no spark
    ctx.expect(not flag(g, C['ADVF_EMBER_H1']), 'a cold hearth should not light without a spark')
    press_a_at(g, 8, 4, 'left')            # the fire by the steps (7, 4) from (8, 4)
    ctx.expect(flag(g, C['ADVF_EMBER_SPARK']), 'the fire should give a spark')
    press_a_at(g, 3, 9, 'up')
    ctx.expect(flag(g, C['ADVF_EMBER_H1']) and not flag(g, C['ADVF_EMBER_SPARK']), 'the spark should light the hearth and be used up')
    press_a_at(g, 12, 9, 'up')
    ctx.expect(not flag(g, C['ADVF_EMBER_H2']), 'a second hearth needs a second spark')
    press_a_at(g, 8, 4, 'left')
    press_a_at(g, 12, 9, 'up')
    ctx.expect(flag(g, C['ADVF_EMBER_H2']), 'the second hearth should light')
    ctx.expect(not flag(g, C['ADVF_EMBER_DONE']), 'Entei should not come before the third hearth')
    press_a_at(g, 8, 4, 'left')
    press_a_at(g, 8, 13, 'up', frames=2400)
    ctx.expect(flag(g, C['ADVF_EMBER_H3']) and flag(g, C['ADVF_EMBER_DONE']) and flag(g, C['ADVF_NOTE_EMBER_ENTEI']), 'the third hearth should bring Entei')
    ctx.note('sprites on screen at most %d of 40, on one scanline at most %d of 10; %d of %d frames missed (%.1f%%)' % (watch.max_sprites, watch.max_line, lag.lag, lag.frames, lag.percent))
    ctx.expect(watch.max_sprites <= 40 and watch.max_line <= 10, 'sprite limits exceeded: %d, %d' % (watch.max_sprites, watch.max_line))
    # leave and come back: the lit hearths and Entei are still there
    F.teleport(g, *map_ids('EMBER_HOLLOW'), 6, 3, settle=60)
    g.press('up', 8, 8)
    g.tick(120)
    ctx.expect(here(g) == map_ids('BURNED_TOWER_1F'), 'the ladder should lead back up to the Burned Tower (%r)' % (here(g),))
    F.teleport(g, *map_ids('EMBER_HOLLOW'), 6, 3, settle=120)
    ents = objects_of(g, 'SPRITE_MON_ICON')
    ctx.expect(any(not o['invisible'] and 0 <= o['x'] < 160 and 0 <= o['y'] < 144 for o in ents), 'Entei should still be by the fire after returning')
