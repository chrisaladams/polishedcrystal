"""Slice 3 of The Awakening of Johto: Kurt's season (Azalea) and the Slowpoke Well's late echo."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import PROVENANCE, flag, counter, new_game, mash

ADVC_KURT = 17
F_OVEN, F_PIT, F_FIXED, F_WELL, F_PAID = 24, 25, 26, 27, 28


def at(g, mapname, stand, direction, until=None, frames=700):
    F.teleport(g, *map_ids(mapname), *stand, settle=120)
    g.tick(150)
    set_facing(g, direction)
    g.press('a', 4, 30)
    mash(g, frames, until=until, button='b')
    g.tick(60)


def charcoal(g):
    from qa.gb import saves
    return g.rd('wNumItems') and any(g.rd('wItems', 2 * i) == C['CHARCOAL'] for i in range(g.rd('wNumItems')))


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice3',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def slice3_kurts_season(ctx):
    """Kurt's oven fails; the Ilex charcoal pit shows what it needs; the oven then burns, once, and pays once. The
    order of the two observations does not matter and nothing else is needed (no feather, no other adventure)."""
    g = new_game(ctx)
    ox, oy = 14, 3
    # the oven before the pit: the flue is stuck, nothing is fixed
    at(g, 'KURTS_HOUSE', (ox, oy), 'up', until=lambda g: flag(g, F_OVEN))
    ctx.expect(flag(g, F_OVEN) and flag(g, 274) and counter(g, ADVC_KURT) == 1, 'the failing oven was not noted')
    at(g, 'KURTS_HOUSE', (ox, oy), 'up', frames=300)
    ctx.expect(not flag(g, F_FIXED), 'the oven burned before the pit was seen')
    # the pit
    at(g, 'ILEX_FOREST', (8, 31), 'up', until=lambda g: flag(g, F_PIT))
    ctx.expect(flag(g, F_PIT) and counter(g, ADVC_KURT) == 2, 'the charcoal pit was not noted')
    # the oven again: offer, accept
    F.teleport(g, *map_ids('KURTS_HOUSE'), ox, oy, settle=120)
    g.tick(150)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    mash(g, 1500, until=lambda g: flag(g, F_PAID), button='a')
    g.tick(60)
    ctx.expect(flag(g, F_FIXED) and counter(g, ADVC_KURT) == 3, 'the oven did not burn')
    ctx.expect(flag(g, F_PAID) and charcoal(g), 'Kurt\'s thanks (the Charcoal) were not given')
    ctx.expect(g.rd('wCinematicFlags') == 0, 'the oven scene left a scene on')
    n = g.rd('wNumItems')
    at(g, 'KURTS_HOUSE', (ox, oy), 'up', frames=300)
    ctx.expect(g.rd('wNumItems') == n, 'the oven paid twice')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice3',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def slice3_kurts_season_pit_first_and_declining(ctx):
    """The pit first works too, declining the offer changes nothing, and seeing the oven after the pit does not lower the counter."""
    g = new_game(ctx)
    ox, oy = 14, 3
    at(g, 'ILEX_FOREST', (8, 31), 'up', until=lambda g: flag(g, F_PIT))
    ctx.expect(flag(g, F_PIT) and counter(g, ADVC_KURT) == 2, 'the pit before the oven was not noted')
    at(g, 'KURTS_HOUSE', (ox, oy), 'up', until=lambda g: flag(g, F_OVEN))
    ctx.expect(flag(g, F_OVEN) and counter(g, ADVC_KURT) == 2, 'seeing the oven after the pit must not lower the counter')
    F.teleport(g, *map_ids('KURTS_HOUSE'), ox, oy, settle=120)
    g.tick(150)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    g.tick(60)
    mash(g, 200, button='b')                                  # B at the yes/no is "No"
    ctx.expect(not flag(g, F_FIXED), 'declining or backing out must not fix the oven')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice3',), backends=('pyboy',), provenance=PROVENANCE, timeout=600)
def slice3_well_echo(ctx):
    """The Slowpoke Well's lowest water answers a drip late: heard once, noted once, nothing left on."""
    g = new_game(ctx)
    F.teleport(g, *map_ids('SLOWPOKE_WELL_B2F'), 7, 12, settle=150)
    g.tick(120)
    g.press('up', 16, 4)
    mash(g, 600, until=lambda g: flag(g, F_WELL), button='b')
    g.tick(90)
    ctx.expect(flag(g, F_WELL) and flag(g, 277), 'the late echo was not heard and noted')
    ctx.expect(g.rd('wCinematicFlags') == 0, 'the echo left a scene on')
    ctx.expect(g.rd('wScriptRunning') == 0, 'a script is still running after the echo')
