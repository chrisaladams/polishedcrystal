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
