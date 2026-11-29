"""Echoes of the Forest, episode 4, The First Scale (decision D7, docs/celebi-design.md): after the Trial of Breath, with the feather, the
Dragon's Den lake remembers its first rite; in the past the young master cannot answer the water until the player counts the beats with her.

Played by input; the map, position and story flags are placed directly (INJECTED); the player's answer is the water's own rhythm."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, counter, raise_counter, new_game, mash
from qa.tests.test_slice12 import answer, give_rising_badge

PROVENANCE = ('New Game by button input; the map, position, badge and story flags placed directly (injected); the entry, the past '
              'and the rhythm are played by input')


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


def talk(g, x, y, d, frames=1500):
    F.teleport(g, *map_ids('DRAGONS_DEN_PAST'), x, y, settle=60)
    set_facing(g, d)
    g.press('a', 4, 30)
    mash(g, frames, button='a', until=lambda g: g.rd('wScriptRunning') == 0)
    g.tick(60)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.echo4',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def echoes_4_the_first_scale(ctx):
    """The lake is plain before the trial and without the feather; after both it offers the first rite; in the past Rin will not try before the
    Elder has been heard, answers the water only with the player's counting, a Dratini rises, Celebi brings the player home, and the present's
    shrine shows the scale-shaped stone."""
    g = new_game(ctx)
    give_rising_badge(g)
    setflag(g, C['ADVF_BREATH_DONE'])                       # INJECTED: the Trial of Breath was passed
    F.teleport(g, *map_ids('DRAGONS_DEN_B1F'), 19, 21, settle=150)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    mash(g, 300, button='b', until=lambda g: g.rd('wScriptRunning') == 0)
    ctx.expect(here(g) == map_ids('DRAGONS_DEN_B1F') and counter(g, C['ADVC_ECHO_SCALE']) == 0, 'without the feather the lake should only be a lake')
    raise_counter(g, 0, 1)                                   # INJECTED: the feather
    F.teleport(g, *map_ids('DRAGONS_DEN_B1F'), 19, 21, settle=150)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    ok = mash(g, 900, button='a', until=lambda g: here(g) == map_ids('DRAGONS_DEN_PAST'))
    g.tick(150)
    ctx.expect(ok and here(g) == map_ids('DRAGONS_DEN_PAST'), 'the water should carry the player to the first rite (%r)' % (here(g),))
    ctx.expect(counter(g, C['ADVC_ECHO_SCALE']) == 1 and flag(g, C['ADVF_ECHO4_ENTERED']), 'the slip should be counted')
    talk(g, 9, 11, 'up')                                     # Rin before the Elder
    ctx.expect(not flag(g, C['ADVF_ECHO4_DONE']), 'Rin should not try before the Elder has been heard')
    talk(g, 7, 14, 'left')                                   # the Elder
    ctx.expect(flag(g, C['ADVF_ECHO4_ELDER']), 'the Elder should have been listened to')
    # Rin: her own try fails; then the player counts. The player's answer starts when BreathListen is called.
    state = {'listen': False}
    g.hook('BreathListen', lambda *a: state.__setitem__('listen', True))
    F.teleport(g, *map_ids('DRAGONS_DEN_PAST'), 9, 11, settle=60)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    for i in range(1500 // 4):
        g.tick(4)
        if state['listen']:
            break
        if i % 3 == 0:
            g.press('a', 3, 3)
    ctx.expect(state['listen'], 'the player should be asked to answer the water')
    answer(g, (70,))                                         # too slow: the water is not answered
    g.tick(150)
    ctx.expect(not flag(g, C['ADVF_ECHO4_DONE']), 'a wrong rhythm should not answer the water')
    state['listen'] = False
    for i in range(1500 // 4):
        g.tick(4)
        if state['listen']:
            break
        if i % 3 == 0:
            g.press('a', 3, 3)
    ctx.expect(state['listen'], 'a second try should be offered and accepted')
    answer(g, (50, 50, 90))                                  # the water's own
    mash(g, 1500, button='b', until=lambda g: flag(g, C['ADVF_ECHO4_DONE']) and g.rd('wScriptRunning') == 0)
    g.tick(60)
    ctx.expect(flag(g, C['ADVF_ECHO4_DONE']) and flag(g, C['ADVF_NOTE_ECHO4_RITE']) and counter(g, C['ADVC_ECHO_SCALE']) == 2, 'the right rhythm should answer the water')
    ctx.expect(g.rd('wCinematicFlags') == 0, 'the scene left a scene on')
    # Celebi brings the player home; the shrine shows the stone
    F.teleport(g, *map_ids('DRAGONS_DEN_PAST'), 8, 18, settle=60)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    ok = mash(g, 900, button='a', until=lambda g: here(g) == map_ids('DRAGONS_DEN_B1F'))
    g.tick(120)
    ctx.expect(ok and here(g) == map_ids('DRAGONS_DEN_B1F'), 'Celebi should bring the player home (%r)' % (here(g),))
    F.teleport(g, *map_ids('DRAGONS_DEN_B1F'), 18, 25, settle=120)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    mash(g, 600, button='b', until=lambda g: g.rd('wScriptRunning') == 0)
    g.tick(60)
    ctx.expect(flag(g, C['ADVF_ECHO4_PRESENT']) and flag(g, C['ADVF_NOTE_ECHO4_NOW']) and counter(g, C['ADVC_ECHO_SCALE']) == 3, 'the shrine should show the scale-shaped stone (counter %d)' % counter(g, C['ADVC_ECHO_SCALE']))
