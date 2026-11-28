"""Slice 8 of The Awakening of Johto: the Tin Tower dawn vigil."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import map_ids
from qa.gb.budget import BudgetWatch, LagMeter
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import PROVENANCE, flag, counter, raise_counter, set_hour, setflag, new_game, mash, objects_of

VIGIL, RAIN, ADVC_DAWN = 53, 52, 8


def walk_in(g, hour):
    F.teleport(g, *map_ids('TIN_TOWER_ROOF'), 6, 9, settle=120)
    set_hour(g, hour)
    g.tick(100)
    g.press('up', 16, 4)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice8',), backends=('pyboy',), provenance=PROVENANCE, timeout=1200)
def slice8_dawn_vigil(ctx):
    """The roof is as before unless the feather is held, it has been held in the rain, and it is morning; then the vigil plays once, from
    whatever the player has found, without a battle; the roof's Ho-Oh is given back to the map as it decided."""
    g = new_game(ctx)
    walk_in(g, 6)
    mash(g, 200, button='b')
    ctx.expect(not flag(g, VIGIL), 'the vigil played without the feather')
    raise_counter(g, 0, 1)
    walk_in(g, 6)
    mash(g, 200, button='b')
    ctx.expect(not flag(g, VIGIL), 'the vigil played before the feather had been in the rain')
    setflag(g, RAIN)
    walk_in(g, 13)
    mash(g, 200, button='b')
    ctx.expect(not flag(g, VIGIL), 'the vigil played in the day')
    # a player who found nothing else: the quiet dawn
    F.teleport(g, *map_ids('TIN_TOWER_ROOF'), 6, 9, settle=120)
    set_hour(g, 6)
    g.tick(100)
    watch = BudgetWatch(g)
    lag = LagMeter(g)
    g.press('up', 16, 4)
    ok = mash(g, 3000, watch, until=lambda g: flag(g, VIGIL) and g.rd('wScriptRunning') == 0, button='a')
    g.tick(60)
    ctx.expect(ok, 'the quiet dawn never finished')
    ctx.expect(counter(g, ADVC_DAWN) == 1 and flag(g, 256 + 38), 'the vigil was not noted')
    ctx.expect(g.rd('wBattleMode') == 0 and g.rd('wCinematicFlags') == 0, 'the vigil started a battle or left a scene on')
    ctx.note('quiet dawn: sprites at most %d of 40, %d on one scanline; %d of %d frames missed (%.1f%%)' % (watch.max_sprites, watch.max_line, lag.lag, lag.frames, lag.percent))
    ctx.expect(watch.max_sprites <= 40 and watch.max_line <= 10, 'sprite limits exceeded')
    # the same dawn again: nothing
    walk_in(g, 6)
    mash(g, 300, button='b')
    ctx.expect(counter(g, ADVC_DAWN) == 1, 'the vigil ran twice')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice8',), backends=('pyboy',), provenance=PROVENANCE, timeout=1500)
def slice8_full_dawn(ctx):
    """With everything found the vigil is longer, still ends the same way, and measures within the sprite limits."""
    g = new_game(ctx)
    for fl in (RAIN, 3):
        setflag(g, fl)
    for c, v in ((0, 1), (1, 1), (16, 3), (6, 2), (3, 2), (7, 3), (4, 1)):
        raise_counter(g, c, v)
    setflag(g, 256 + 3)          # Lyra saw it too
    F.teleport(g, *map_ids('TIN_TOWER_ROOF'), 6, 9, settle=120)
    set_hour(g, 6)
    g.tick(100)
    watch = BudgetWatch(g)
    lag = LagMeter(g)
    g.press('up', 16, 4)
    ok = mash(g, 6000, watch, until=lambda g: flag(g, VIGIL) and g.rd('wScriptRunning') == 0, button='a')
    g.tick(60)
    ctx.expect(ok and counter(g, ADVC_DAWN) == 1, 'the full dawn never finished')
    ctx.expect(g.rd('wBattleMode') == 0 and g.rd('wCinematicFlags') == 0, 'the full dawn started a battle or left a scene on')
    ctx.note('full dawn: sprites at most %d of 40, %d on one scanline; %d of %d frames missed (%.1f%%)' % (watch.max_sprites, watch.max_line, lag.lag, lag.frames, lag.percent))
    ctx.expect(watch.max_sprites <= 40 and watch.max_line <= 10 and lag.percent < 10, 'limits exceeded in the full dawn')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice8',), backends=('pyboy',), provenance=PROVENANCE, timeout=600)
def slice8_feather_in_the_rain_opens_the_vigil(ctx):
    """Holding the feather up in rain (or a storm) remembers it for the vigil; in clear weather it does not."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    F.teleport(g, *map_ids('ROUTE_29'), 50, 9, settle=120)
    set_hour(g, 13)
    g.wr('wCurWeather', 0)
    g.call('RainbowFeatherLook')
    ctx.expect(not flag(g, RAIN), 'the feather remembered rain in clear weather')
    F.teleport(g, *map_ids('ROUTE_30'), 10, 10, settle=120)
    g.wr('wCurWeather', 1)
    g.call('RainbowFeatherLook')
    ctx.expect(flag(g, RAIN), 'the feather did not remember the rain')
