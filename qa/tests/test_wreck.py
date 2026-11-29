"""Olivine's harbor wreck (decision D28; docs/local-adventures-plan.md): once the beacon is lit Jasmine waits at a hatch; in the wreck a plate powers each
door (Amphy's spark), the rusted plate does nothing, and three stranded Pokemon are freed; the third brings Jasmine to the cabin; nothing needs waiting for.
Played by input; the map, position, surfing state and earlier flags are placed directly (INJECTED)."""
from pathlib import Path

from qa.framework import qa_test
from qa.gb import fixtures as F, saves
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, raise_counter, new_game, mash, objects_of, map_block

PROVENANCE = ('New Game by button input; the map, position, surfing state and earlier flags (the beacon) placed directly (injected); Jasmine, the plates, '
              'the doors and the stranded Pokemon are played by input')
CITY, WRECK = 'OLIVINE_CITY', 'OLIVINE_WRECK'


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


def clean(g):
    return g.rd('wCinematicFlags') == 0 and g.rd('wScriptRunning') == 0 and g.rd('wStateFlags') & 0x80 == 0


def visible(g, sprite):
    return [o for o in objects_of(g, sprite) if not o['invisible']]


def act(g, stand, d, until=lambda g: True, frames=3000, mapname=WRECK, surf=False, yes=True):
    F.teleport(g, *map_ids(mapname), *stand, settle=60)
    if surf:
        g.wr('wPlayerState', 4)
    set_facing(g, d)
    g.press('a', 4, 30)
    g.tick(40)
    for i in range(frames // 4):
        g.tick(4)
        running = g.rd('wScriptRunning') != 0
        if running and i % 3 == 0:
            g.press('a' if yes else 'b', 3, 3)
        elif not running and i > 20 and until(g):
            break
    g.tick(60)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.wreck',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def wreck_jasmine_and_the_hatch(ctx):
    """The hatch is plain without Jasmine's invitation; Jasmine is at the hatch only once the beacon is lit; she takes the player down."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    F.teleport(g, *map_ids('NEW_BARK_TOWN'), 6, 8, settle=60)
    F.teleport(g, *map_ids(CITY), 23, 22, settle=150)
    ctx.expect(len(visible(g, 'SPRITE_JASMINE')) == 0, 'before the beacon is lit Jasmine should not be at the hatch')
    act(g, (23, 23), 'down', mapname=CITY, frames=500)
    ctx.expect(here(g) == map_ids(CITY), 'the hatch should be plain before Jasmine has asked')
    setflag(g, C['ADVF_BEACON_LIT'])
    F.teleport(g, *map_ids('NEW_BARK_TOWN'), 6, 8, settle=60)
    F.teleport(g, *map_ids(CITY), 23, 22, settle=150)
    ctx.expect(len(visible(g, 'SPRITE_JASMINE')) == 1, 'once the beacon is lit Jasmine should wait at the hatch')
    F.teleport(g, *map_ids(CITY), 23, 23, settle=60)
    set_facing(g, 'right')
    g.press('a', 4, 30)
    g.tick(40)
    ok = mash(g, 1500, until=lambda g: here(g) == map_ids(WRECK))
    g.tick(90)
    ctx.expect(ok and here(g) == map_ids(WRECK) and flag(g, C['ADVF_WRECK_ASKED']), 'Jasmine should take the player down to the wreck (%r)' % (here(g),))


@qa_test(suites=('general', 'regression', 'full'), covers=('story.wreck',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def wreck_plates_doors_and_the_stranded(ctx):
    """The rusted plate does nothing; the good plates open the doors (the blocks change); each stranded Pokemon is freed once; the third brings Jasmine and Amphy
    to the cabin and the adventure ends cleanly."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    setflag(g, C['ADVF_BEACON_LIT'])
    setflag(g, C['ADVF_WRECK_ASKED'])
    F.teleport(g, *map_ids('NEW_BARK_TOWN'), 6, 8, settle=60)
    F.teleport(g, *map_ids(WRECK), 12, 22, settle=150)
    ctx.expect(map_block(g, 10, 14) == 0x2e and map_block(g, 10, 6) == 0x2e, 'test setup: both doors start shut')
    # the first deck: the Staryu in its net (from the water), then the plate
    act(g, (5, 19), 'left', until=lambda g: flag(g, C['ADVF_WRECK_S1']), surf=True, mapname=WRECK)
    ctx.expect(flag(g, C['ADVF_WRECK_S1']) and clean(g), 'the Staryu should be freed')
    act(g, (11, 19), 'up', until=lambda g: flag(g, C['ADVF_WRECK_P1']), surf=False)
    ctx.expect(flag(g, C['ADVF_WRECK_P1']) and map_block(g, 10, 14) == 0x0f and clean(g), 'the first plate should open the door between the decks')
    # the second deck: the rusted plate does nothing; the Shellder; the good plate
    act(g, (3, 11), 'up', until=lambda g: True, frames=1500)
    ctx.expect(not flag(g, C['ADVF_WRECK_P2']) and clean(g), 'the rusted plate should do nothing')
    act(g, (7, 12), 'left', until=lambda g: flag(g, C['ADVF_WRECK_S2']), surf=True)
    ctx.expect(flag(g, C['ADVF_WRECK_S2']) and clean(g), 'the Shellder should be freed')
    act(g, (17, 11), 'up', until=lambda g: flag(g, C['ADVF_WRECK_P2']))
    ctx.expect(flag(g, C['ADVF_WRECK_P2']) and map_block(g, 10, 6) == 0x09 and clean(g), 'the second plate should open the cabin door')
    # the cabin: the Lanturn brings Jasmine and Amphy
    act(g, (13, 3), 'right', until=lambda g: flag(g, C['ADVF_WRECK_DONE']), frames=5000)
    ctx.expect(flag(g, C['ADVF_WRECK_S3']) and flag(g, C['ADVF_WRECK_DONE']) and flag(g, C['ADVF_NOTE_WRECK_DONE']) and clean(g), 'the third rescue should end the adventure cleanly')
    ctx.expect(flag(g, C['ADVF_WRECK_EGG_CLAIMED']), 'the completed rescue should offer the Egg immediately')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.wreck',), backends=('pyboy',),
         provenance=PROVENANCE + '; existing completion, party size, save, and hatch prep injected',
         timeout=1800)
def wreck_chinchou_egg_remains_claimable(ctx):
    """An earlier rescue completion permits the Egg after refusal, full party and Continue."""
    g = new_game(ctx)
    paid = C['ADVF_WRECK_EGG_CLAIMED']
    for name in ('ADVF_WRECK_ASKED', 'ADVF_WRECK_P1', 'ADVF_WRECK_P2',
                 'ADVF_WRECK_S1', 'ADVF_WRECK_S2', 'ADVF_WRECK_S3', 'ADVF_WRECK_DONE'):
        setflag(g, C[name])
    cabin = ((8, 5), 'up')
    act(g, *cabin, frames=1000, yes=False)
    ctx.expect(not flag(g, paid) and g.rd('wPartyCount') == 1, 'declining consumed the Egg')

    for species in ('SENTRET', 'PIDGEY', 'HOOTHOOT', 'CATERPIE', 'WEEDLE'):
        F.give_mon(g, C[species], 5)
    act(g, *cabin, frames=1800)
    ctx.expect(clean(g) and not flag(g, paid) and g.rd('wPartyCount') == 6,
               'a full party consumed the Egg')
    where = F.where(g)
    path = Path(ctx.out) / 'wreck-egg-pending.sav'
    path.write_bytes(saves.save_game(g))
    g = ctx.game(sav=str(path))
    saves.boot_continue(g, where)
    g.wr('wPartyCount', 5)
    act(g, *cabin, frames=2000, until=lambda g: flag(g, paid))
    ctx.expect(flag(g, paid) and g.rd('wPartyCount') == 6 and g.rd('wPartyMon6Species') == C['CHINCHOU'],
               'the Egg was not awarded on retry')
    egg_mask = 1 << C['MON_IS_EGG_F']
    ctx.expect(g.rd('wPartyMon6Form') & egg_mask, 'Jasmine must give an Egg')
    moves = [g.rd('wPartyMon6Moves', i) for i in range(4)]
    ctx.expect(C['AGILITY'] in moves, 'the Egg should already know Agility')
    if C['AGILITY'] in moves:
        ctx.expect(g.rd('wPartyMon6PP', moves.index(C['AGILITY'])) == 30, 'Agility PP is incorrect')

    g.wr('wPartyMon6Happiness', 0)
    g.call('OverworldHatchEgg', max_frames=2400, mash='b')
    ctx.expect(not g.rd('wPartyMon6Form') & egg_mask and g.rd('wPartyMon6Species') == C['CHINCHOU'],
               'the Egg did not hatch through the normal engine')
    ctx.expect([g.rd('wPartyMon6Moves', i) for i in range(4)] == moves, 'hatching lost the inherited move')
    g.wr('wPartyCount', 5)
    act(g, *cabin, frames=1000)
    ctx.expect(g.rd('wPartyCount') == 5 and flag(g, paid), 'Jasmine gave the Egg twice')
