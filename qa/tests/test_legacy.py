"""The Dragon Legacy, the Elders' Hall (decisions D6, D9; docs/story-arcs-design.md): the shrine elder opens the Hall after the Trial of Breath
and with the Rising Badge; the rite of the torches (2, 1, 3) is a memory puzzle; Lance arrives when it is solved; Clair duels the player and
asks what she should do; the festival ends it; Silver stands at the edge. Played by input; the map, position, badge and story flags are placed
directly (INJECTED); the duel itself is only started (the battle engine has its own tests), its aftermath is entered with the duel flag injected."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, counter, raise_counter, new_game, mash, objects_of
from qa.tests.test_slice12 import give_rising_badge

PROVENANCE = ('New Game by button input; the map, position, badge and story flags placed directly (injected); every conversation, the torches and '
              'the festival are played by input; the duel is started but not fought (its aftermath is entered with the duel flag injected)')


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


def act(g, stand, d, until=lambda g: True, frames=1500, mapname='ELDERS_HALL'):
    F.teleport(g, *map_ids(mapname), *stand, settle=90)
    set_facing(g, d)
    g.press('a', 4, 30)
    g.tick(40)
    mash(g, frames, button='a', until=lambda g: until(g) and g.rd('wScriptRunning') == 0)
    g.tick(60)


def torch(g, n):
    x = {1: 4, 2: 9, 3: 15}[n]
    act(g, (x, 14), 'up')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.legacy',), backends=('pyboy',),
         provenance=PROVENANCE + '; earlier rite and festival completion and party injected', timeout=1800)
def legacy_dragonbreath_needs_all_three_discoveries(ctx):
    g = new_game(ctx)
    F.give_mon(g, C['HORSEA'], 5)
    learned = C['ADVF_DRAGON_LESSON_CLAIMED']
    move = C['DRAGONBREATH']

    def visit():
        F.teleport(g, *map_ids('ELDERS_HALL'), 8, 4, settle=90)
        set_facing(g, 'up')
        g.wr('wPutativeTMHMMove', 0)
        g.wr('wPartyMenuCursor', 1)
        g.press('a', 4, 30)
        if mash(g, 1200, until=lambda g: g.rd('wPutativeTMHMMove') == move):
            return True
        mash(g, 450, until=lambda g: not g.rd('wScriptRunning'), button='b')
        return False

    setflag(g, C['ADVF_LEGACY_DONE'])
    ctx.expect(not visit(), 'the festival alone should not offer a lesson')
    setflag(g, C['ADVF_BREATH_DONE'])
    ctx.expect(not visit(), 'the Trial and festival still need the First Scale')
    setflag(g, C['ADVF_ECHO4_PRESENT'])
    ctx.expect(visit(), 'earlier completions of all three should unlock the lesson')
    g.tick(100)
    g.press('down', 4, 12)
    mash(g, 1400, until=lambda g: flag(g, learned) and not g.rd('wScriptRunning'))
    ctx.expect(flag(g, learned) and move in g.rd_bytes('wPartyMon2Moves', 4),
               'Horsea should learn DragonBreath through the normal tutor')
    ctx.expect(not visit(), 'the Elder should offer only one successful lesson')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.legacy',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def legacy_entry_torches_lance_and_duel(ctx):
    """The shrine elder is only an elder until the trial and the badge; in the Hall the torches are cold until the Elder has shown the rite;
    a wrong torch starts the rite again; the order 2, 1, 3 lights them; Lance arrives; Clair then begins the duel."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    act(g, (7, 9), 'up', frames=600, mapname='DRAGON_SHRINE')
    ctx.expect(here(g) == map_ids('DRAGON_SHRINE'), 'without the trial and the badge the elder only talks')
    setflag(g, C['ADVF_BREATH_DONE'])
    give_rising_badge(g)
    F.teleport(g, *map_ids('DRAGON_SHRINE'), 7, 9, settle=90)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    ok = mash(g, 900, button='a', until=lambda g: here(g) == map_ids('ELDERS_HALL'))
    g.tick(120)
    ctx.expect(ok and here(g) == map_ids('ELDERS_HALL') and counter(g, C['ADVC_LEGACY']) == 1, 'the elder should open the Elders\' Hall (%r)' % (here(g),))
    torch(g, 2)
    ctx.expect(not flag(g, C['ADVF_LEGACY_S1']), 'the torches are cold before the Elder has asked the rite')
    act(g, (7, 3), 'right', until=lambda g: flag(g, C['ADVF_LEGACY_TALKED']), frames=3000)
    ctx.expect(flag(g, C['ADVF_LEGACY_TALKED']) and g.rd('wCinematicFlags') == 0, 'the Elder should ask the rite and show it')
    torch(g, 1)                                                    # wrong first torch
    ctx.expect(not flag(g, C['ADVF_LEGACY_S1']), 'torch 1 first is wrong')
    torch(g, 2)
    ctx.expect(flag(g, C['ADVF_LEGACY_S1']), 'torch 2 first answers')
    torch(g, 3)                                                    # wrong second
    ctx.expect(not flag(g, C['ADVF_LEGACY_S1']) and not flag(g, C['ADVF_LEGACY_S2']), 'a wrong torch starts the rite again')
    torch(g, 2)
    torch(g, 1)
    ctx.expect(flag(g, C['ADVF_LEGACY_S1']) and flag(g, C['ADVF_LEGACY_S2']) and not flag(g, C['ADVF_LEGACY_PUZZLE']), 'two torches answered, not yet done')
    torch(g, 3)
    ctx.expect(flag(g, C['ADVF_LEGACY_PUZZLE']) and counter(g, C['ADVC_LEGACY']) == 2 and flag(g, C['ADVF_NOTE_LEGACY_HALL']), 'the third torch should finish the rite')
    ctx.expect(g.rd('wCinematicFlags') == 0 and g.rd('wStateFlags') & 0x80 == 0, 'the torches left a scene or a movement pending')
    ctx.expect(len(objects_of(g, 'SPRITE_LANCE')) == 1, 'Lance should have arrived')
    # Clair begins the duel
    state = {'battle': False}
    g.hook('StartBattle', lambda *a: state.__setitem__('battle', True))
    F.teleport(g, *map_ids('ELDERS_HALL'), 4, 12, settle=90)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    for i in range(3000 // 4):
        g.tick(4)
        if state['battle']:
            break
        if i % 3 == 0:
            g.press('a', 3, 3)
    ctx.expect(state['battle'], 'Clair should begin the duel after the rite')


def festival(ctx, option, echo4):
    """Enter the duel's aftermath (INJECTED flags), answer Clair's question with menu option 1 to 3, and return the end state."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    if echo4:
        raise_counter(g, C['ADVC_ECHO_SCALE'], 2)
    for n in ('ADVF_LEGACY_TALKED', 'ADVF_LEGACY_PUZZLE', 'ADVF_LEGACY_DUEL'):
        setflag(g, C[n])
    raise_counter(g, C['ADVC_LEGACY'], 3)
    state = {'menu': False}
    g.hook('VerticalMenu', lambda *a: state.__setitem__('menu', True))
    F.teleport(g, *map_ids('ELDERS_HALL'), 4, 12, settle=120)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    g.tick(40)
    for i in range(4000 // 4):
        g.tick(4)
        if state['menu']:
            state['menu'] = False
            g.tick(20)
            for _ in range(option - 1):
                g.press('down', 4, 10)
            g.press('a', 4, 30)
        elif i % 3 == 0:
            g.press('a', 3, 3)
        if flag(g, C['ADVF_LEGACY_DONE']) and g.rd('wScriptRunning') == 0:
            break
    g.tick(90)
    return g


@qa_test(suites=('general', 'regression', 'full'), covers=('story.legacy',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def legacy_clairs_choice_and_the_festival(ctx):
    """Each answer to Clair has its own outcome: take the seat, go travelling, or "I don't know", where she decides by what the player has learned
    (the first rite remembered: she stays; not: she goes). The festival ends the Legacy, Silver appears at the edge and the end state is valid."""
    results = {}
    for option, echo4 in ((1, False), (2, False), (3, False), (3, True)):
        g = festival(ctx, option, echo4)
        stayed, went = flag(g, C['ADVF_CLAIR_STAYED']), flag(g, C['ADVF_CLAIR_WENT'])
        results[(option, echo4)] = (stayed, went)
        ctx.expect(flag(g, C['ADVF_LEGACY_DONE']) and flag(g, C['ADVF_NOTE_LEGACY_DONE']) and counter(g, C['ADVC_LEGACY']) == 4, 'option %d (echo4 %s): the festival should end the Legacy' % (option, echo4))
        ctx.expect(stayed != went, 'option %d (echo4 %s): exactly one outcome (stayed %s, went %s)' % (option, echo4, stayed, went))
        ctx.expect(g.rd('wCinematicFlags') == 0 and g.rd('wScriptRunning') == 0 and g.rd('wStateFlags') & 0x80 == 0, 'option %d: the festival left an invalid state' % option)
        F.teleport(g, *map_ids('ELDERS_HALL'), 17, 12, settle=120)
        ctx.expect(len(objects_of(g, 'SPRITE_RIVAL')) == 1, 'option %d: Silver should be at the edge of the festival' % option)
    ctx.note('outcomes (option, echo4) -> (stayed, went): %r' % (results,))
    ctx.expect(results[(1, False)] == (True, False), 'taking the seat means Clair stays')
    ctx.expect(results[(2, False)] == (False, True), 'going travelling means Clair goes')
    ctx.expect(results[(3, False)] == (False, True), '"I don\'t know" without the first rite: Clair goes')
    ctx.expect(results[(3, True)] == (True, False), '"I don\'t know" with the first rite remembered: Clair stays')
