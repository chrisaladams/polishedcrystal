"""The Ilex kiln ring (decision D28, local adventure 7): once Kurt's oven burns, the charcoal pit's smoke leans west to a gap in the trees; the gap is plain until
the smoke has been read; behind it the old burners' hearth, whose leaning stone is recognised by a player who was in the Charcoal Seasons camp; Kurt, told of it, remembers
what his teachers said. Played by input; the map, position and earlier flags are placed directly (INJECTED)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, counter, raise_counter, new_game, mash

PROVENANCE = 'New Game by button input; the map, position and earlier flags (Kurt, the camp) placed directly (injected); the pit, the gap, the stone and Kurt are played by input'
FOREST, RING, KURT = 'ILEX_FOREST', 'ILEX_KILN_RING', 'KURTS_HOUSE'


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


def clean(g):
    return g.rd('wCinematicFlags') == 0 and g.rd('wScriptRunning') == 0 and g.rd('wStateFlags') & 0x80 == 0


def talk(g, mapname, stand, d, until=lambda g: True, frames=2400):
    F.teleport(g, *map_ids(mapname), *stand, settle=90)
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


@qa_test(suites=('general', 'regression', 'full'), covers=('story.ring',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def ring_smoke_gap_and_the_hearth(ctx):
    """The pit shows its smoke only once the oven burns; the gap is plain before the smoke is read and leads to the clearing after; the leaning stone sets its flag
    and note, and reads differently for a player who was in the camp."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    setflag(g, C['ADVF_KURT_PIT'])
    talk(g, FOREST, (8, 31), 'up', frames=600)
    ctx.expect(not flag(g, C['ADVF_SMOKE_READ']) and clean(g), 'before the oven burns the pit shows no smoke')
    talk(g, FOREST, (4, 30), 'left', frames=600)
    ctx.expect(here(g) == map_ids(FOREST), 'the gap should be plain before the smoke has been read')
    setflag(g, C['ADVF_KURT_FIXED'])
    talk(g, FOREST, (8, 31), 'up', until=lambda g: flag(g, C['ADVF_SMOKE_READ']))
    ctx.expect(flag(g, C['ADVF_SMOKE_READ']) and flag(g, C['ADVF_NOTE_SMOKE']) and clean(g), 'once the oven burns the pit\'s smoke should be read')
    F.teleport(g, *map_ids(FOREST), 4, 30, settle=90)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    g.tick(40)
    ok = mash(g, 900, until=lambda g: here(g) == map_ids(RING))
    g.tick(90)
    ctx.expect(ok and here(g) == map_ids(RING), 'the gap should lead to the clearing once the smoke has been read (%r)' % (here(g),))
    # the leaning stone, by a player who was not in the camp, then one who was
    talk(g, RING, (12, 12), 'up', until=lambda g: flag(g, C['ADVF_RING_SEEN']))
    ctx.expect(flag(g, C['ADVF_RING_SEEN']) and flag(g, C['ADVF_NOTE_RING']) and clean(g), 'the leaning stone should be found')
    raise_counter(g, C['ADVC_ECHOES'], 2)
    talk(g, RING, (12, 12), 'up', frames=900)
    ctx.expect(clean(g), 'the stone should be recognised cleanly by a player who was in the camp')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.ring',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def ring_kurt_remembers(ctx):
    """Kurt's oven says its usual line until the ring has been found; then Kurt tells what he makes of it, once, and afterwards a shorter line."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    for n in ('ADVF_KURT_OVEN', 'ADVF_KURT_PIT', 'ADVF_KURT_FIXED', 'ADVF_KURT_PAID'):
        setflag(g, C[n])
    talk(g, KURT, (14, 3), 'up', frames=900)
    ctx.expect(not flag(g, C['ADVF_RING_KURT']) and clean(g), 'without the ring Kurt should only talk of the oven')
    setflag(g, C['ADVF_RING_SEEN'])
    talk(g, KURT, (14, 3), 'up', until=lambda g: flag(g, C['ADVF_RING_KURT']))
    ctx.expect(flag(g, C['ADVF_RING_KURT']) and clean(g), 'told of the ring, Kurt should say what he makes of it')
    talk(g, KURT, (14, 3), 'up', frames=900)
    ctx.expect(clean(g), 'afterwards a shorter line')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.ring',), backends=('pyboy',),
         provenance=PROVENANCE + '; Apricorn and Ball pockets injected', timeout=1800)
def ring_kurt_permanent_dive_ball_recipe(ctx):
    g = new_game(ctx)
    for name in ('ADVF_KURT_FIXED', 'ADVF_KURT_PAID', 'ADVF_RING_SEEN', 'ADVF_RING_KURT'):
        setflag(g, C[name])
    g.wr('wCurKeyItem', C['APRICORN_BOX'])
    g.call('ReceiveKeyItem')
    color = C['BLU_APRICORN'] - 1
    dive_ball = C['DIVE_BALL']
    g.wr('wApricorns', 4, color)

    def dive_balls():
        return sum(g.rd('wBalls', 2 * i + 1) for i in range(g.rd('wNumBalls'))
                   if g.rd('wBalls', 2 * i) == dive_ball)

    talk(g, KURT, (14, 3), 'up', frames=900)
    ctx.expect(dive_balls() == 0 and g.rd('wApricorns', color) == 4,
               'the recipe should require completion of the Charcoal Seasons')

    raise_counter(g, C['ADVC_ECHOES'], 3)
    F.teleport(g, *map_ids(KURT), 14, 3, settle=120)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    mash(g, 900, button='b')
    ctx.expect(dive_balls() == 0 and g.rd('wApricorns', color) == 4,
               'declining should preserve ingredients')

    count = C['MAX_BALLS']
    g.wr('wNumBalls', count)
    for i in range(count):
        g.wr('wBalls', C['POKE_BALL'], 2 * i)
        g.wr('wBalls', C['MAX_ITEM_STACK'], 2 * i + 1)
    g.wr('wBalls', 0xff, 2 * count)
    talk(g, KURT, (14, 3), 'up', frames=1400)
    ctx.expect(dive_balls() == 0 and g.rd('wApricorns', color) == 4,
               'a full Ball pocket should preserve ingredients')
    g.wr('wNumBalls', count - 1)
    g.wr('wBalls', 0xff, 2 * (count - 1))
    talk(g, KURT, (14, 3), 'up', frames=1600)
    ctx.expect(dive_balls() == 1 and g.rd('wApricorns', color) == 2, 'the recipe should craft at a fixed 2:1 cost')
    talk(g, KURT, (14, 3), 'up', frames=1600)
    ctx.expect(dive_balls() == 2 and g.rd('wApricorns', color) == 0, 'the permanent recipe should allow another paid craft')
    talk(g, KURT, (14, 3), 'up', frames=900)
    ctx.expect(dive_balls() == 2 and g.rd('wApricorns', color) == 0, 'Kurt should refuse a craft without ingredients')
