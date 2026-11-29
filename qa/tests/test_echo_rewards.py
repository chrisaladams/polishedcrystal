"""Present-day rewards for the Fire Night and the Well Before the Well."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, mash, new_game, raise_counter

PROVENANCE = ('New Game and discoveries by input. Adventure stage, player position, '
              'Bag capacity and party capacity injected.')


def at(g, name, x, y, direction):
    F.teleport(g, *map_ids(name), x, y, settle=120)
    set_facing(g, direction)
    g.press('a', 4, 30)


def item_quantity(g, name):
    return sum(g.rd('wItems', 2 * i + 1) for i in range(g.rd('wNumItems'))
               if g.rd('wItems', 2 * i) == C[name])


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice2',),
         backends=('pyboy',), provenance=PROVENANCE)
def echo_fire_keepsake_pending_after_full_bag(ctx):
    g = new_game(ctx)
    wall = ('BURNED_TOWER_B1F', 12, 13, 'down')
    collected = C['ADVF_FIRE_KEEPSAKE_CLAIMED']
    present = C['ADVF_ECHO2_PRESENT']
    at(g, *wall)
    mash(g, 600, button='b')
    ctx.expect(not flag(g, collected) and not flag(g, present), 'the beam offered a keepsake before the rescue')
    raise_counter(g, C['ADVC_ECHO_FIRE'], 2)
    F.fill_item_pocket(g)
    at(g, *wall)
    mash(g, 1400, until=lambda g: flag(g, present) and g.rd('wScriptRunning') == 0)
    ctx.expect(flag(g, present) and not flag(g, collected), 'the full Bag lost the keepsake or its discovery')
    F.fill_item_pocket(g, slots_available=1)
    at(g, *wall)
    mash(g, 1400, until=lambda g: flag(g, collected) and g.rd('wScriptRunning') == 0)
    ctx.expect(flag(g, collected) and item_quantity(g, 'SMOKE_BALL') == 1, 'the beam did not grant one Smoke Ball')
    at(g, *wall)
    mash(g, 600, button='b')
    ctx.expect(item_quantity(g, 'SMOKE_BALL') == 1, 'the keepsake was given again')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice2',),
         backends=('pyboy',), provenance=PROVENANCE)
def echo_well_slowpoke_knows_safeguard(ctx):
    g = new_game(ctx)
    lip = ('SLOWPOKE_WELL_B2F', 7, 11, 'left')
    collected = C['ADVF_WELL_SLOWPOKE_CLAIMED']
    at(g, *lip)
    mash(g, 600, button='b')
    ctx.expect(not flag(g, collected) and g.rd('wPartyCount') == 1, 'Slowpoke was available before the historical visit')
    raise_counter(g, C['ADVC_ECHO_WELL'], 2)
    at(g, *lip)
    mash(g, 900, button='b')
    ctx.expect(not flag(g, collected) and g.rd('wPartyCount') == 1, 'declining consumed Slowpoke')
    for species in ('SENTRET', 'PIDGEY', 'HOOTHOOT', 'CATERPIE', 'WEEDLE'):
        F.give_mon(g, C[species], 5)
    at(g, *lip)
    mash(g, 1400)
    ctx.expect(not flag(g, collected) and g.rd('wPartyCount') == 6, 'a full party consumed Slowpoke')
    g.wr('wPartyCount', 5)
    at(g, *lip)
    mash(g, 1400, until=lambda g: g.rd('wPartyCount') == 6)
    mash(g, 1200, until=lambda g: flag(g, collected) and g.rd('wScriptRunning') == 0, button='b')
    ctx.expect(flag(g, collected) and g.rd('wPartyMon6Species') == C['SLOWPOKE'], 'the retry did not grant Slowpoke')
    moves = [g.rd('wPartyMon6Moves', i) for i in range(4)]
    ctx.expect(C['SAFEGUARD'] in moves and g.rd('wPartyMon6Level') == 10, 'the gift lost its level or move')
    g.wr('wPartyCount', 5)
    at(g, *lip)
    mash(g, 600)
    ctx.expect(g.rd('wPartyCount') == 5, 'the Slowpoke was awarded twice')
