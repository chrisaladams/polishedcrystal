"""Slice 14 of The Awakening of Johto: reading tracks (the Presence layer's visible trail)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import map_ids
from qa.tests.test_slice0 import PROVENANCE, flag, new_game
from qa.tests.test_slice4 import place, arrive, RAIKOU, ENTEI, SUICUNE

TRACKS = {RAIKOU: 71, ENTEI: 72, SUICUNE: 73}


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice14',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def slice14_tracks_follow_the_beasts(ctx):
    """The ground shows nothing indoors or with no beast near; a beast on this map now leaves fresh tracks, one that has just left cooling ones,
    each of the three recognisably; a caught beast leaves none. The trail is the map the beast was on before its last move."""
    g = new_game(ctx)
    arrive(g, 'ROUTE_36', 12)
    for b in (1, 2, 3):                                              # INJECTED: no roamers at all (a new game may start with some)
        g.wr('wRoamMon%dSpecies' % b, 0)
        g.wr('wRoamMon%dMapGroup' % b, 0xff)
    g.call('PresenceTrailNote')
    g.call('PresenceTracks')
    ctx.expect(g.rd('hScriptVar') == 0, 'tracks with no beast near (%d)' % g.rd('hScriptVar'))
    for beast in (RAIKOU, ENTEI, SUICUNE):
        place(g, beast, *map_ids('ROUTE_36'))
        g.call('PresenceTracks')
        ctx.expect(g.rd('hScriptVar') == beast + 1, 'beast %d here should read as %d (%d)' % (beast, beast + 1, g.rd('hScriptVar')))
        g.wr('wRoamMon%dMapGroup' % (beast + 1), 0xff)               # caught
        g.call('PresenceTrailNote')
        g.call('PresenceTracks')
        ctx.expect(g.rd('hScriptVar') == 0, 'a caught beast left tracks')
    # the trail: the map a beast was on before its move (the routine the roaming calls first)
    place(g, ENTEI, *map_ids('ROUTE_36'))
    g.call('PresenceTrailNote')
    other = map_ids('ROUTE_37')
    g.wr('wRoamMon2MapGroup', other[0])
    g.wr('wRoamMon2MapNumber', other[1])                             # it moves on
    g.call('PresenceTracks')
    ctx.expect(g.rd('hScriptVar') == ENTEI + 4, 'a beast that just left should leave cooling tracks (%d)' % g.rd('hScriptVar'))
    # nothing indoors
    F.teleport(g, *map_ids('ECRUTEAK_POKECENTER_1F'), 5, 4, settle=120)
    g.call('PresenceTracks')
    ctx.expect(g.rd('hScriptVar') == 0, 'tracks indoors')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice14',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def slice14_tracks_from_the_field_book(ctx):
    """The Field Book's sixth entry, Tracks, reads the ground through the menu: with a beast on the map it writes that beast's Field Note."""
    from qa.tests.test_slice0 import mash
    g = new_game(ctx)
    arrive(g, 'ROUTE_36', 12)
    for b in (1, 2, 3):
        g.wr('wRoamMon%dSpecies' % b, 0)
        g.wr('wRoamMon%dMapGroup' % b, 0xff)
    place(g, ENTEI, *map_ids('ROUTE_36'))
    g.press('start', 4, 20)
    g.press('down', 4, 12)
    g.press('down', 4, 12)
    g.press('a', 4, 30)                     # the Field Book
    for _ in range(5):
        g.press('down', 4, 12)
    g.press('a', 4, 30)                     # Tracks
    mash(g, 600, until=lambda g: flag(g, TRACKS[ENTEI]), button='b')
    g.tick(60)
    ctx.expect(flag(g, TRACKS[ENTEI]) and flag(g, 256 + 54), 'reading the tracks from the Field Book did not write Entei\'s note')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice15',), backends=('pyboy',), provenance=PROVENANCE, timeout=1500)
def slice15_beast_chains_and_their_ends(ctx):
    """Reading Entei's tracks on four different maps, one after another, opens the warm ash in the Burned Tower; the same map twice does not count.
    Raikou's chain counts only in a thunderstorm and opens the glass in the Burned Tower's lower hall. Each end shows plain stone before its chain."""
    from qa.tests.test_slice0 import mash, counter, set_facing
    from qa.tests.test_slice2 import at
    g = new_game(ctx)
    arrive(g, 'ROUTE_36', 12)
    for b in (1, 2, 3):
        g.wr('wRoamMon%dSpecies' % b, 0)
        g.wr('wRoamMon%dMapGroup' % b, 0xff)

    def read(beast, mapname):
        F.teleport(g, *map_ids(mapname), 10, 10, settle=150)
        g.tick(60)
        for b in (1, 2, 3):
            g.wr('wRoamMon%dSpecies' % b, 0)
            g.wr('wRoamMon%dMapGroup' % b, 0xff)
        place(g, beast, *map_ids(mapname))
        g.call('PresenceTracks')
        g.call('PresenceTracksChain')
    # Entei: any weather; the same map twice counts once
    maps = ['ROUTE_36', 'ROUTE_36', 'ROUTE_37', 'ROUTE_38', 'ROUTE_39']
    for m in maps:
        read(ENTEI, m)
    ctx.expect(counter(g, 13) == 4, 'Entei\'s chain should be 4 after four different maps (%d)' % counter(g, 13))
    # Raikou: no count without a storm
    g.wr('wCurWeather', 0)
    for m in ('ROUTE_36', 'ROUTE_37', 'ROUTE_38', 'ROUTE_39'):
        read(RAIKOU, m)
    ctx.expect(counter(g, 12) == 0, 'Raikou\'s chain counted without a storm (%d)' % counter(g, 12))
    for m in ('ROUTE_32', 'ROUTE_37', 'ROUTE_38', 'ROUTE_39'):
        F.teleport(g, *map_ids(m), 10, 10, settle=150)
        g.tick(90)
        g.wr('wCurWeather', 3)
        g.wr('hScriptVar', 1)               # INJECTED: what PresenceTracks answers for Raikou on this map (the chain is what is under test)
        g.call('PresenceTracksChain')
    ctx.expect(counter(g, 12) == 4, 'Raikou\'s chain should be 4 after four storm maps (%d)' % counter(g, 12))
    # the ends: plain before, a scene after (the first visit to the tower plays Eusine's own scene, so each place is visited once first)
    from qa.tests.test_slice0 import raise_counter
    g2 = new_game(ctx)
    at(g2, 'BURNED_TOWER_1F', (4, 1), 'up', frames=300)
    ctx.expect(not flag(g2, 74), 'the warm ash showed before the chain')
    raise_counter(g2, 13, 4)
    at(g2, 'BURNED_TOWER_1F', (4, 1), 'up', frames=1200, until=lambda g: flag(g, 74) and g.rd('wScriptRunning') == 0)
    ctx.expect(flag(g2, 74) and flag(g2, 256 + 56), 'Entei\'s place was not found with the full chain')
    ctx.expect(g2.rd('wCinematicFlags') == 0 and g2.rd('wBattleMode') == 0, 'Entei\'s end left a scene on or started a battle')
    g3 = new_game(ctx)
    at(g3, 'BURNED_TOWER_B1F', (8, 3), 'up', frames=600)
    ctx.expect(not flag(g3, 75), 'the glass showed before the chain')
    raise_counter(g3, 12, 4)
    at(g3, 'BURNED_TOWER_B1F', (8, 3), 'up', frames=1200, until=lambda g: flag(g, 75) and g.rd('wScriptRunning') == 0)
    ctx.expect(flag(g3, 75) and flag(g3, 256 + 57), 'Raikou\'s ledger was not found with the full chain')
    ctx.expect(g3.rd('wCinematicFlags') == 0 and g3.rd('wBattleMode') == 0, 'Raikou\'s end left a scene on or started a battle')
