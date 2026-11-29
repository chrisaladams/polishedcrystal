"""Eusine's morning (decision D6, docs/story-arcs-design.md): once Suicune has drunk at its cove Eusine, back in Celadon, hears of it and asks to
see it; he waits at the cove at dawn and meets Suicune. Played by input; the map, position and story flags are placed directly (INJECTED)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, raise_counter, new_game, mash, set_hour, objects_of

PROVENANCE = ('New Game by button input; the map, position, clock and story flags placed directly (injected); the conversations and the '
              'meeting are played by input')


def talk(g, mapname, stand, d, until, frames=1500):
    F.teleport(g, *map_ids(mapname), *stand, settle=90)
    set_facing(g, d)
    g.press('a', 4, 30)
    g.tick(40)                                       # the script has started
    mash(g, frames, button='a', until=lambda g: until(g) and g.rd('wScriptRunning') == 0)
    g.tick(60)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.eusine',), backends=('pyboy',), provenance=PROVENANCE, timeout=1500)
def eusines_morning_at_the_cove(ctx):
    """Eusine in Celadon behaves as in the base game until the cove is done; then he asks to see Suicune once; the next time the player
    enters the cove he is there behind the trees, and talking to him gives his meeting and his notebook once."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    g.call('EventFlagAction', bc=1 << 8, de=C['EVENT_FOUGHT_SUICUNE'])      # INJECTED: Suicune fought: Eusine is home in Celadon
    F.teleport(g, *map_ids('EUSINES_HOUSE'), 2, 4, settle=120)
    ctx.expect(len(objects_of(g, 'SPRITE_EUSINE')) == 1, 'Eusine should be at home in Celadon')
    talk(g, 'EUSINES_HOUSE', (2, 4), 'up', lambda g: True, frames=4000)
    ctx.expect(not flag(g, C['ADVF_EUSINE_ASKED']), 'Eusine should not ask about the cove before the cove is done')
    setflag(g, C['ADVF_COVE_DONE'])                                        # INJECTED: Suicune has drunk at the cove
    talk(g, 'EUSINES_HOUSE', (2, 4), 'up', lambda g: flag(g, C['ADVF_EUSINE_ASKED']))
    ctx.expect(flag(g, C['ADVF_EUSINE_ASKED']), 'Eusine should ask to see the cove once it is done')
    # at dawn the cove has Eusine behind the trees
    set_hour(g, 6)
    F.teleport(g, *map_ids('SUICUNE_COVE'), 7, 13, settle=150)
    ctx.expect(len(objects_of(g, 'SPRITE_EUSINE')) == 1, 'Eusine should be waiting at the cove')
    talk(g, 'SUICUNE_COVE', (5, 12), 'up', lambda g: flag(g, C['ADVF_EUSINE_COVE']), frames=3000)
    ctx.expect(flag(g, C['ADVF_EUSINE_COVE']) and flag(g, C['ADVF_NOTE_EUSINE_COVE']), 'Eusine\'s morning should be noted')
    ctx.expect(g.rd('wCinematicFlags') == 0, 'the meeting left a scene on')
    # in Celadon he is himself again
    talk(g, 'EUSINES_HOUSE', (2, 4), 'up', lambda g: True, frames=4000)
    ctx.expect(len(objects_of(g, 'SPRITE_EUSINE')) == 1, 'Eusine is still at home in Celadon afterwards')
