"""Suicune's cove (decision D5, roadmap R3): once the Quiet Water has cleared, at dawn the flat stones under it lead out to a hidden
cove where Suicune stands on the still water; offered a Fresh Water it drinks; with nothing to offer it lets the player stand near and
nothing is lost. Played by input; the map, position, clock, items and the story flags are placed directly (INJECTED)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, raise_counter, new_game, mash, set_hour

PROVENANCE = ('New Game by button input; the map, position, time of day, items and story flags placed directly (injected); the '
              'path, the cove and the offer are played by input')


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


def water(g):
    """How many Fresh Water the bag holds (drinks sit in the Medicine pocket)."""
    return sum((g.rd('wMedicine', 2 * i + 1) if g.rd('wMedicine', 2 * i) == C['FRESH_WATER'] else 0) for i in range(g.rd('wNumMedicine')))


def give_water(g):
    """INJECTED: one Fresh Water received as the game receives an item (the pocket is found from the item)."""
    g.wr('wCurItem', C['FRESH_WATER'])
    g.wr('wItemQuantityChangeBuffer', 1)
    g.call('ReceiveItem', hl=g.sym['wNumItems'][1])


@qa_test(suites=('general', 'regression', 'full'), covers=('story.cove',), backends=('pyboy',), provenance=PROVENANCE, timeout=1500)
def suicune_cove_adventure(ctx):
    """By day the cleared water is only water; at dawn it opens a path to the cove; with nothing to drink Suicune only watches; with a
    Fresh Water it drinks, the Fresh Water is used once, and the cove remembers."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    setflag(g, C['ADVF_QUIET_DONE'])                       # INJECTED: the water has cleared once already
    set_hour(g, 13)
    F.teleport(g, *map_ids('LAKE_OF_RAGE'), 25, 26, settle=120)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    mash(g, 400, button='b', until=lambda g: g.rd('wScriptRunning') == 0)
    g.tick(60)
    ctx.expect(here(g) == map_ids('LAKE_OF_RAGE'), 'by day the path should not open (%r)' % (here(g),))
    set_hour(g, 6)
    F.teleport(g, *map_ids('LAKE_OF_RAGE'), 25, 26, settle=120)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    ok = mash(g, 800, button='a', until=lambda g: here(g) == map_ids('SUICUNE_COVE'))
    g.tick(150)
    ctx.expect(ok and here(g) == map_ids('SUICUNE_COVE'), 'at dawn the clear water should lead to the cove (%r)' % (here(g),))
    F.teleport(g, *map_ids('SUICUNE_COVE'), 7, 13, settle=60)
    g.press('up', 8, 8)
    mash(g, 600, button='b', until=lambda g: g.rd('wScriptRunning') == 0)
    ctx.expect(flag(g, C['ADVF_COVE_SEEN']) and flag(g, C['ADVF_NOTE_COVE']), 'seeing the cove should be noted')

    def offer():
        F.teleport(g, *map_ids('SUICUNE_COVE'), 7, 10, settle=60)
        set_facing(g, 'up')
        g.press('a', 4, 30)
        mash(g, 1800, button='a', until=lambda g: g.rd('wScriptRunning') == 0)
        g.tick(60)

    offer()
    ctx.expect(not flag(g, C['ADVF_COVE_DONE']), 'with nothing to offer Suicune should only watch')
    give_water(g)
    ctx.expect(water(g) == 1, 'test setup: one Fresh Water in the bag (%d)' % water(g))
    offer()
    ctx.expect(flag(g, C['ADVF_COVE_DONE']) and flag(g, C['ADVF_NOTE_COVE_DRINK']), 'Suicune should drink what it is offered')
    ctx.expect(water(g) == 0, 'the Fresh Water should be used up (%d left)' % water(g))
    give_water(g)
    offer()
    ctx.expect(water(g) == 1, 'the cove should not take a second offering')
