"""Slice 4 of The Awakening of Johto: the Presence layer, version 1 (sightings and rumors for Raikou, Entei, Suicune)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.budget import BudgetWatch, LagMeter
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import PROVENANCE, flag, counter, set_hour, new_game, mash, objects_of

RAIKOU, ENTEI, SUICUNE = 0, 1, 2
SAW = {RAIKOU: 29, ENTEI: 30, SUICUNE: 31}
NOTE = {RAIKOU: 256 + 22, ENTEI: 256 + 23, SUICUNE: 256 + 24}
ADVC_BEASTS = 4
WEATHER_THUNDERSTORM = 3


def roamer(g, beast):
    base = 'wRoamMon%d' % (beast + 1)
    return base


def place(g, beast, group, number, species=None):
    b = roamer(g, beast)
    sp = species or {RAIKOU: C['RAIKOU'], ENTEI: C['ENTEI'], SUICUNE: C['SUICUNE']}[beast]
    g.wr(b + 'Species', sp)
    g.wr(b + 'Level', 40)
    g.wr(b + 'HP', 200)
    g.wr(b + 'MapGroup', group)
    g.wr(b + 'MapNumber', number)


def where(g, beast):
    b = roamer(g, beast)
    return g.rd(b + 'MapGroup'), g.rd(b + 'MapNumber')


def arrive(g, mapname, hour):
    F.teleport(g, *map_ids(mapname), 10, 10, settle=150)
    set_hour(g, hour)
    g.wr('wCurWeather', 0)
    g.tick(60)


def wait_scene(g, until, frames=1500, watch=None):
    return mash(g, frames, watch, until=until, button='b')


def sighting(ctx, beast, hour, weather, mapname='ROUTE_36'):
    g = new_game(ctx)
    arrive(g, mapname, 12)               # daytime, clear: nothing happens
    place(g, beast, *map_ids(mapname))
    g.tick(120)
    ctx.expect(not flag(g, SAW[beast]), 'a beast was sighted outside its own condition')
    set_hour(g, hour)
    g.wr('wCurWeather', weather)
    watch = BudgetWatch(g)
    lag = LagMeter(g)
    ok = wait_scene(g, lambda g: flag(g, SAW[beast]) and g.rd('wScriptRunning') == 0, watch=watch)
    g.tick(60)
    ctx.expect(ok, 'the sighting never played')
    ctx.expect(flag(g, NOTE[beast]) and counter(g, ADVC_BEASTS) >= 1, 'the sighting was not written to the Field Notes')
    ctx.expect(g.rd('wBattleMode') == 0, 'a sighting became a battle')
    ctx.expect(where(g, beast) != map_ids(mapname), 'the beast did not move on after the sighting')
    ctx.expect(g.rd('wCinematicFlags') == 0 and g.rd('wScriptRunning') == 0, 'the sighting left a scene or script on')
    ctx.note('sighting %d: sprites at most %d of 40, %d on one scanline; %d of %d frames missed (%.1f%%)' % (
        beast, watch.max_sprites, watch.max_line, lag.lag, lag.frames, lag.percent))
    ctx.expect(watch.max_sprites <= 40 and watch.max_line <= 10, 'sprite limits exceeded')
    return g


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice4',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def slice4_sightings_follow_the_roamers(ctx):
    """Each beast is sighted once a day, on the map it is really on, under its own condition (Raikou in a thunderstorm, Entei at
    night, Suicune at dawn); never a battle; the beast moves on; a second look the same day sees nothing; another day does;
    a caught beast (no map) never appears."""
    g = sighting(ctx, ENTEI, 22, 0)
    # the same day: nothing again
    day = g.rd('wCurDay')
    # clear the flag with the script command's own routine, put Entei back here, and look again the same day
    g.call('AdventureFlagAction', bc=0 << 8, de=SAW[ENTEI])         # INJECTED: forget that it was ever seen
    place(g, ENTEI, *map_ids('ROUTE_36'))
    g.tick(240)
    ctx.expect(not flag(g, SAW[ENTEI]), 'a second sighting played on the same day')
    # another day (INJECTED: the clock owns wCurDay, so put yesterday in the sighting's own counter instead)
    g.call('SetAdventureCounter', bc=(((day + 6) % 7 + 1) << 8) | 49)
    place(g, ENTEI, *map_ids('ROUTE_36'))
    wait_scene(g, lambda g: flag(g, SAW[ENTEI]) and g.rd('wScriptRunning') == 0)
    ctx.expect(flag(g, SAW[ENTEI]), 'the next day brought no sighting')
    # a caught beast: group N/A
    g.call('AdventureFlagAction', bc=0 << 8, de=SAW[ENTEI])
    g.call('SetAdventureCounter', bc=(((day + 5) % 7 + 1) << 8) | 49)
    g.wr('wRoamMon2MapGroup', 0xff)
    g.tick(240)
    ctx.expect(not flag(g, SAW[ENTEI]), 'a caught beast was sighted')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice4',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def slice4_raikou_in_the_storm(ctx):
    sighting(ctx, RAIKOU, 12, WEATHER_THUNDERSTORM)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice4',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def slice4_suicune_at_dawn(ctx):
    sighting(ctx, SUICUNE, 6, 0)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice4',), backends=('pyboy',), provenance=PROVENANCE, timeout=600)
def slice4_rumor_names_a_real_place(ctx):
    """The Ecruteak rumor tells where a living beast is, by the map it is on; with none out, that nothing has passed."""
    g = new_game(ctx)
    F.teleport(g, *map_ids('ECRUTEAK_CITY'), 15, 22, settle=150)
    g.tick(100)
    set_facing(g, 'right')
    g.press('a', 4, 30)
    mash(g, 400, until=lambda g: False, button='b')
    # none out: nothing to tell (a new game has no roamers); the call returns cleanly and the script finishes
    ctx.expect(g.rd('wScriptRunning') == 0, 'the rumor script never finished')
    place(g, ENTEI, *map_ids('ROUTE_37'))
    g.wr('wCurDay', 1)                     # starts at Entei (weekday mod 3 = 1); read at once, before the clock moves it
    g.call('PresenceRumor')
    ctx.expect(g.rd('hScriptVar') == 2, 'the rumor should be about Entei (%d)' % g.rd('hScriptVar'))
    name = bytes(g.rd('wStringBuffer1', i) for i in range(24))
    ctx.expect(len(name.rstrip(b'\x50')) > 0 and name[0] != 0, 'the rumor named no place')
