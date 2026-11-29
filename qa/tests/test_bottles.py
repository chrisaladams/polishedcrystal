"""Cherrygrove's messages in bottles (decision D28; docs/local-adventures-plan.md): three bottles lie on the shore, in other places at low and high
tide (each tide shows all three: nothing needs waiting for); the third brings Lyra, who runs to a rock; the rock is plain before that; the gap
leads to a hidden cove where the old harbor's last dusk is played; the player can send a bottle back. Played by input; the map, position, clock hour
and earlier flags are placed directly (INJECTED)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, raise_counter, new_game, mash, set_hour, objects_of

PROVENANCE = ('New Game by button input; the map, position, clock hour and earlier flags placed directly (injected); the bottles, Lyra, the rock, the '
              'cove and the last bottle are played by input')
CITY, COVE = 'CHERRYGROVE_CITY', 'CHERRYGROVE_COVE'
LOW = {1: (13, 4), 2: (15, 7), 3: (14, 9)}
HIGH = {1: (12, 5), 2: (11, 7), 3: (16, 11)}


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


def clean(g):
    return g.rd('wCinematicFlags') == 0 and g.rd('wScriptRunning') == 0 and g.rd('wStateFlags') & 0x80 == 0


def enter_city(g, x=14, y=7):
    F.teleport(g, *map_ids('NEW_BARK_TOWN'), 6, 8, settle=60)
    F.teleport(g, *map_ids(CITY), x, y, settle=150)


def visible(g, sprite):
    return [o for o in objects_of(g, sprite) if not o['invisible']]


def act(g, mapname, stand, d, until=lambda g: True, frames=3000, teleport=True):
    if teleport:
        F.teleport(g, *map_ids(mapname), *stand, settle=60)
    set_facing(g, d)
    g.press('a', 4, 30)
    g.tick(40)
    for i in range(frames // 4):
        g.tick(4)
        running = g.rd('wScriptRunning') != 0
        if running and i % 3 == 0:
            g.press('a', 3, 3)
        elif not running and i > 20 and until(g):
            break
    g.tick(60)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.bottles',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def bottles_by_the_tide_lyra_and_the_rock(ctx):
    """Each tide shows all three bottles, in other places; reading them sets their flags and leaves them gone; the third brings Lyra to the rock; the
    rock is plain before that and leads to the cove after."""
    for hour, spots, name in ((6, LOW, 'low'), (12, HIGH, 'high')):
        g = new_game(ctx)
        raise_counter(g, 0, 1)
        set_hour(g, hour)
        enter_city(g)
        ctx.expect(len(visible(g, 'SPRITE_BALL_CUT_TREE')) == 3, '%s tide: three bottles should lie on the shore (%d)' % (name, len(visible(g, 'SPRITE_BALL_CUT_TREE'))))
    # the rock is plain before Lyra
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    set_hour(g, 6)
    enter_city(g, 20, 12)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    mash(g, 300, until=lambda g: g.rd('wScriptRunning') == 0)
    ctx.expect(here(g) == map_ids(CITY), 'the rock should be plain before Lyra has read the bottles')
    # read the bottles (low tide): two quietly, the third brings Lyra
    for k in (1, 2):
        x, y = LOW[k]
        act(g, CITY, (x, y + 1), 'up', until=lambda g, k=k: flag(g, C['ADVF_BOTTLE_%d' % k]), teleport=True)
        ctx.expect(flag(g, C['ADVF_BOTTLE_%d' % k]) and clean(g) and not flag(g, C['ADVF_BOTTLE_LYRA']), 'bottle %d should be read quietly' % k)
    x, y = LOW[3]
    act(g, CITY, (x, y + 1), 'up', until=lambda g: flag(g, C['ADVF_BOTTLE_LYRA']))
    ctx.expect(flag(g, C['ADVF_BOTTLE_3']) and flag(g, C['ADVF_BOTTLE_LYRA']) and flag(g, C['ADVF_NOTE_BOTTLES']) and clean(g), 'the third bottle should bring Lyra, who runs to the rock')
    # back in the city Lyra waits at the gap and the read bottles are gone
    F.teleport(g, *map_ids('NEW_BARK_TOWN'), 6, 8, settle=60)
    F.teleport(g, *map_ids(CITY), 20, 12, settle=150)
    ctx.expect(len(visible(g, 'SPRITE_LYRA')) == 1 and len(visible(g, 'SPRITE_BALL_CUT_TREE')) == 0, 'Lyra should wait at the gap and the read bottles should be gone')
    # the gap, by the rock
    set_facing(g, 'left')
    g.press('a', 4, 30)
    g.tick(40)
    mash(g, 900, until=lambda g: here(g) == map_ids(COVE))
    g.tick(90)
    ctx.expect(here(g) == map_ids(COVE), 'the rock should lead to the cove once Lyra has read the bottles (%r)' % (here(g),))


@qa_test(suites=('general', 'regression', 'full'), covers=('story.bottles',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def bottles_the_cove_and_the_last_bottle(ctx):
    """The first step onto the cove's shore plays the old harbor's last dusk and ends cleanly; the clean bottle then waits at the water; sending it back
    ends the adventure, and the shore bottles never return."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    setflag(g, C['ADVF_BOTTLE_LYRA'])
    F.teleport(g, *map_ids(CITY), 20, 12, settle=90)
    F.teleport(g, *map_ids(COVE), 7, 14, settle=150)
    g.press('up', 15, 20)
    for i in range(1500):
        g.tick(6)
        running = g.rd('wScriptRunning') != 0
        if running and i % 3 == 0:
            g.press('a', 3, 3)
        elif not running and i > 20 and flag(g, C['ADVF_COVE_OLD_SEEN']):
            break
    g.tick(60)
    ctx.expect(flag(g, C['ADVF_COVE_OLD_SEEN']) and flag(g, C['ADVF_NOTE_BOTTLES_COVE']) and clean(g), 'the last dusk should play and end cleanly')
    ctx.expect(len(visible(g, 'SPRITE_BALL_CUT_TREE')) == 1, 'the clean bottle should wait at the water')
    F.teleport(g, *map_ids(COVE), 7, 11, settle=60)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    mash(g, 3000, until=lambda g: g.rd('wPartyCount') == 2)
    mash(g, 1500, until=clean, button='b')
    ctx.expect(flag(g, C['ADVF_BOTTLES_DONE']) and clean(g), 'sending the bottle should end the adventure cleanly')
    ctx.expect(flag(g, C['ADVF_COVE_HORSEA_CLAIMED']) and g.rd('wPartyMon2Species') == C['HORSEA'],
               'sending the bottle should reveal Horsea')
    F.teleport(g, *map_ids('NEW_BARK_TOWN'), 6, 8, settle=60)
    F.teleport(g, *map_ids(CITY), 14, 7, settle=150)
    ctx.expect(len(visible(g, 'SPRITE_BALL_CUT_TREE')) == 0, 'no bottle should return to the shore once the adventure is done')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.bottles',), backends=('pyboy',),
         provenance=PROVENANCE + '; prior completion and party capacity injected', timeout=1800)
def bottles_horsea_retry_and_moves(ctx):
    g = new_game(ctx)
    for name in ('ADVF_BOTTLE_LYRA', 'ADVF_COVE_OLD_SEEN', 'ADVF_BOTTLES_DONE'):
        setflag(g, C[name])
    collected = C['ADVF_COVE_HORSEA_CLAIMED']
    for species in ('SENTRET', 'PIDGEY', 'HOOTHOOT', 'CATERPIE', 'WEEDLE'):
        F.give_mon(g, C[species], 5)
    act(g, COVE, (8, 14), 'up', frames=1800)
    ctx.expect(not flag(g, collected) and g.rd('wPartyCount') == 6, 'a full party consumed the Horsea claim')
    g.wr('wPartyCount', 5)
    F.teleport(g, *map_ids(COVE), 8, 14, settle=60)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    mash(g, 1800, until=lambda g: g.rd('wPartyCount') == 6)
    mash(g, 1200, until=clean, button='b')
    moves = [g.rd('wPartyMon6Moves', i) for i in range(4)]
    ctx.expect(flag(g, collected) and g.rd('wPartyMon6Species') == C['HORSEA'],
               'Lyra should award Horsea to a player with a prior completion')
    ctx.expect(g.rd('wPartyMon6Level') == 5 and C['DISABLE'] in moves, 'Horsea lost its level or inherited move')
    g.wr('wPartyCount', 5)
    act(g, COVE, (8, 14), 'up', frames=900)
    ctx.expect(g.rd('wPartyCount') == 5, 'Lyra gave Horsea twice')
