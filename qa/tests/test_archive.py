"""Secrets of Alph part 3, the annex and the Archive (docs/story-arcs-design.md section 6): Hale invites the player to the annex once the reading is
given; the six records are laid in an order that reads (the order depends on the reading); the Archive's three questions are answered by walking,
waiting and carrying; the Archive answers; Hale and Molly remember it. Played by input; the map, position and earlier story flags are placed
directly (INJECTED). Also guards the Elm research talk's forward jump (a build warning found while adding this)."""
from qa.framework import qa_test
from qa.gb import fixtures as F, saves
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, counter, raise_counter, new_game, mash

PROVENANCE = ('New Game by button input; the map, position and earlier story flags (Hale met, the reading given) placed directly (injected); the '
              'table, the stones and the conversations are played by input')

READINGS = {'message': 'ADVF_INTERP_MESSAGE', 'place': 'ADVF_INTERP_PLACE', 'memory': 'ADVF_INTERP_MEMORY'}
RIGHT = {'message': (1, 6, 5), 'place': (5, 4, 3), 'memory': (2, 1, 3)}


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


def after_reading(ctx, reading):
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    for n in ('ADVF_HALE_MET', 'ADVF_ALPH_INTERP', READINGS[reading]):
        setflag(g, C[n])
    return g


def clean(g):
    return g.rd('wCinematicFlags') == 0 and g.rd('wScriptRunning') == 0 and g.rd('wStateFlags') & 0x80 == 0


def lay(g, cards):
    """Face the annex table and lay the given cards (menu choices 1-6, or 'b' to cancel) in order."""
    queue = list(cards)
    if not hasattr(g, '_menu_state'):
        g._menu_state = {'menu': False}
        g.hook('VerticalMenu', lambda *a: g._menu_state.__setitem__('menu', True))
    state = g._menu_state
    state['menu'] = False
    F.teleport(g, *map_ids('RUINS_OF_ALPH_ANNEX'), 9, 7, settle=90)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    g.tick(40)
    for i in range(3600 // 4):
        g.tick(4)
        if state['menu'] and queue:
            state['menu'] = False
            g.tick(20)
            c = queue.pop(0)
            if c == 'b':
                g.press('b', 4, 30)
            else:
                for _ in range(c - 1):
                    g.press('down', 4, 10)
                g.press('a', 4, 30)
        elif i % 3 == 0:
            g.press('a', 3, 3)
        if not queue and g.rd('wScriptRunning') == 0 and i > 30:
            break
    g.tick(60)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.archive',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def archive_table_reads_by_the_players_reading(ctx):
    """Under each reading only its own order of the six cards reads; a wrong order costs nothing and can be tried again; cancelling the menu
    leaves nothing set; a correct order sets the note and leaves no scene or movement pending."""
    for reading, right in RIGHT.items():
        g = after_reading(ctx, reading)
        lay(g, ('b',))
        ctx.expect(not flag(g, C['ADVF_TABLE_SOLVED']) and clean(g), '%s: cancelling the first card should leave nothing set' % reading)
        wrong = tuple((c % 6) + 1 for c in right)
        lay(g, wrong)
        ctx.expect(not flag(g, C['ADVF_TABLE_SOLVED']) and clean(g), '%s: a wrong order should not solve it' % reading)
        for other, o in RIGHT.items():
            if other != reading:
                lay(g, o)
                ctx.expect(not flag(g, C['ADVF_TABLE_SOLVED']) and clean(g), '%s: the order for a %s should not read' % (reading, other))
        lay(g, right)
        ctx.expect(flag(g, C['ADVF_TABLE_SOLVED']) and flag(g, C['ADVF_NOTE_DECODED']), '%s: the right order should solve it' % reading)
        ctx.expect(clean(g), '%s: the sentence left a scene or movement pending' % reading)


def step(g, d, frames=14):
    g.press(d, frames, 20)
    g.tick(40)


def act(g, stand, d, mapname='RUINS_OF_ALPH_ARCHIVE', until=lambda g: True, frames=1200):
    F.teleport(g, *map_ids(mapname), *stand, settle=90)
    set_facing(g, d)
    g.press('a', 4, 30)
    g.tick(40)
    mash(g, frames, until=lambda g: until(g) and g.rd('wScriptRunning') == 0)
    g.tick(60)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.archive',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def archive_three_questions_and_the_answer(ctx):
    """The annex stairs open only once the table is solved; in the Archive the road, the hum and the letter each answer by action; the tall
    stone waits until all three are done and then answers in the reading's own words; Hale and Molly remember it in the Research Center."""
    g = after_reading(ctx, 'place')
    F.teleport(g, *map_ids('RUINS_OF_ALPH_ANNEX'), 17, 10, settle=90)
    step(g, 'down')
    ctx.expect(here(g) == map_ids('RUINS_OF_ALPH_ANNEX'), 'the stairs should stay shut until the table is solved')
    setflag(g, C['ADVF_TABLE_SOLVED'])
    F.teleport(g, *map_ids('RUINS_OF_ALPH_ANNEX'), 17, 10, settle=90)
    step(g, 'down')
    ctx.expect(here(g) == map_ids('RUINS_OF_ALPH_ARCHIVE'), 'the stairs should lead to the Archive once the table is solved (%r)' % (here(g),))
    # the tall stone waits
    act(g, (9, 14), 'up')
    ctx.expect(not flag(g, C['ADVF_ARCHIVE_DONE']), 'the tall stone should wait for three answers')
    # the road (walk), the hum (wait), the letter (carry)
    F.teleport(g, *map_ids('RUINS_OF_ALPH_ARCHIVE'), 3, 2, settle=90)
    step(g, 'left')
    g.tick(240)
    mash(g, 900, until=lambda g: flag(g, C['ADVF_ARCHIVE_ROAD']) and g.rd('wScriptRunning') == 0)
    ctx.expect(flag(g, C['ADVF_ARCHIVE_ROAD']) and clean(g), 'walking to the corner should answer the road')
    act(g, (16, 17), 'up', until=lambda g: flag(g, C['ADVF_ARCHIVE_HUM']))
    ctx.expect(flag(g, C['ADVF_ARCHIVE_HUM']) and clean(g), 'waiting at the stone should answer the hum')
    act(g, (17, 5), 'up')
    ctx.expect(not flag(g, C['ADVF_ARCHIVE_LETTER']), 'the pedestal takes nothing before the letter is carried')
    act(g, (2, 13), 'up', until=lambda g: flag(g, C['ADVF_ARCHIVE_CARRY']))
    ctx.expect(flag(g, C['ADVF_ARCHIVE_CARRY']), 'the stand should give the letter')
    act(g, (17, 5), 'up', until=lambda g: flag(g, C['ADVF_ARCHIVE_LETTER']))
    ctx.expect(flag(g, C['ADVF_ARCHIVE_LETTER']) and not flag(g, C['ADVF_ARCHIVE_CARRY']) and clean(g), 'the pedestal should take the letter')
    act(g, (9, 14), 'up', until=lambda g: flag(g, C['ADVF_ARCHIVE_DONE']), frames=2400)
    ctx.expect(flag(g, C['ADVF_ARCHIVE_DONE']) and flag(g, C['ADVF_NOTE_ARCHIVE']), 'the tall stone should answer when all three are done')
    ctx.expect(clean(g), 'the Archive left a scene or movement pending')
    # leaving by the south edge returns to the annex
    F.teleport(g, *map_ids('RUINS_OF_ALPH_ARCHIVE'), 9, 20, settle=90)
    step(g, 'down')
    ctx.expect(here(g) == map_ids('RUINS_OF_ALPH_ANNEX'), 'the Archive\'s south edge should lead back to the annex (%r)' % (here(g),))


@qa_test(suites=('general', 'regression', 'full'), covers=('story.archive',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def archive_hale_invites_and_remembers(ctx):
    """Once the reading is given Hale offers the annex (yes goes there; he offers again later); once the table is solved he points to the stairs;
    after the Archive he says what it meant, by the reading."""
    g = after_reading(ctx, 'message')
    F.teleport(g, *map_ids('RUINS_OF_ALPH_RESEARCH_CENTER'), 4, 3, settle=120)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    g.tick(40)
    ok = mash(g, 2400, until=lambda g: here(g) == map_ids('RUINS_OF_ALPH_ANNEX'))
    g.tick(90)
    ctx.expect(ok and here(g) == map_ids('RUINS_OF_ALPH_ANNEX'), 'Hale should take the player to the annex (%r)' % (here(g),))
    # solved: Hale in the Research Center points to the stairs and does not offer again
    setflag(g, C['ADVF_TABLE_SOLVED'])
    F.teleport(g, *map_ids('RUINS_OF_ALPH_RESEARCH_CENTER'), 4, 3, settle=120)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    g.tick(40)
    mash(g, 900, until=lambda g: g.rd('wScriptRunning') == 0)
    g.tick(60)
    ctx.expect(here(g) == map_ids('RUINS_OF_ALPH_RESEARCH_CENTER') and clean(g), 'once the table is solved Hale should just point to the stairs')
    # after the Archive
    setflag(g, C['ADVF_ARCHIVE_DONE'])
    F.teleport(g, *map_ids('RUINS_OF_ALPH_RESEARCH_CENTER'), 4, 3, settle=120)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    g.tick(40)
    mash(g, 900, until=lambda g: g.rd('wScriptRunning') == 0)
    g.tick(60)
    ctx.expect(here(g) == map_ids('RUINS_OF_ALPH_RESEARCH_CENTER') and clean(g), 'after the Archive Hale should talk, not warp')


def fossil_count(g):
    return sum(g.rd('wItems', 2 * i + 1) for i in range(g.rd('wNumItems'))
               if g.rd('wItems', 2 * i) == C['HELIX_FOSSIL'])


@qa_test(suites=('general', 'regression', 'full'), covers=('story.archive',), backends=('pyboy',),
         provenance=PROVENANCE + '; earlier completion and Bag capacity injected', timeout=1800)
def archive_exhibit_and_fossil_drawer(ctx):
    g = after_reading(ctx, 'place')
    center = 'RUINS_OF_ALPH_RESEARCH_CENTER'
    collected = C['ADVF_ARCHIVE_FOSSIL_CLAIMED']
    menu = {'opens': 0}

    def opened(*args):
        menu['opens'] += 1

    g.hook('VerticalMenu', opened)

    def exhibit():
        F.teleport(g, *map_ids(center), 2, 3, settle=90)
        set_facing(g, 'left')
        menu['opens'] = 0
        g.press('a', 4, 30)
        return mash(g, 900, until=lambda g: menu['opens'] > 0)

    def choose(option):
        g.tick(30)
        for _ in range(option - 1):
            g.press('down', 4, 12)
        g.press('a', 4, 30)

    ctx.expect(not exhibit() and fossil_count(g) == 0, 'the fossil computer should keep its original paper before Archive completion')
    mash(g, 400, until=clean, button='b')
    setflag(g, C['ADVF_ARCHIVE_DONE'])
    ctx.expect(exhibit(), 'an earlier completion should unlock the exhibit')
    choose(2)
    mash(g, 1000, until=lambda g: menu['opens'] == 2)
    g.tick(30)
    g.press('b', 4, 30)
    mash(g, 500, until=clean, button='b')
    n = C['EVENT_WALL_OPENED_IN_KABUTO_CHAMBER']
    ctx.expect(here(g) == map_ids(center) and clean(g) and fossil_count(g) == 0
               and not (g.rd('wEventFlags', n >> 3) & (1 << (n & 7))),
               'the guide must leave the player, fossil and sealed wall as they were')

    F.fill_item_pocket(g)
    ctx.expect(exhibit(), 'the exhibit must remain available')
    choose(3)
    mash(g, 1200, until=clean)
    ctx.expect(not flag(g, collected) and fossil_count(g) == 0, 'a full Bag consumed the fossil claim')
    F.fill_item_pocket(g, slots_available=1)
    ctx.expect(exhibit(), 'the exhibit should reopen after a full Bag')
    choose(3)
    mash(g, 1200, until=lambda g: flag(g, collected) and clean(g))
    ctx.expect(flag(g, collected) and fossil_count(g) == 1, 'the drawer must grant one usable Helix Fossil on retry')
    ctx.expect(exhibit(), 'taking the fossil should leave the exhibit open to visitors')
    choose(3)
    mash(g, 800, until=clean)
    ctx.expect(fossil_count(g) == 1, 'the exhibit awarded the fossil twice')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.archive',), backends=('pyboy',),
         provenance=PROVENANCE + '; full party and box directory injected', timeout=1800)
def archive_fossil_revival_waits_for_space(ctx):
    g = new_game(ctx)
    saves.set_event(g, 'EVENT_RUINS_OF_ALPH_CLIMAX_DONE')
    g.wr('wCurItem', C['HELIX_FOSSIL'])
    g.wr('wItemQuantityChangeBuffer', 1)
    g.call('ReceiveItem', hl=g.sym['wNumItems'][1])
    for species in ('SENTRET', 'PIDGEY', 'HOOTHOOT', 'CATERPIE', 'WEEDLE'):
        F.give_mon(g, C[species], 5)
    for box in range(1, C['NUM_BOXES'] + 1):
        bank, addr = g.sym[f'sNewBox{box}Entries']
        for slot in range(C['MONS_PER_BOX']):
            g.mem[bank, addr + slot] = 1

    def scientist():
        F.teleport(g, *map_ids('RUINS_OF_ALPH_RESEARCH_CENTER'), 1, 4, settle=90)
        set_facing(g, 'left')
        g.press('a', 4, 30)

    scientist()
    mash(g, 2300)
    mash(g, 500, until=clean, button='b')
    ctx.expect(clean(g) and g.rd('wPartyCount') == 6 and fossil_count(g) == 1,
               'when the party and PC are full revival must leave the fossil usable')
    g.wr('wPartyCount', 5)
    scientist()
    mash(g, 2200, until=lambda g: g.rd('wPartyCount') == 6)
    mash(g, 800, until=clean, button='b')
    ctx.expect(clean(g) and g.rd('wPartyMon6Species') == C['OMANYTE']
               and g.rd('wPartyMon6Level') == 20 and fossil_count(g) == 0,
               'revival should succeed and consume one fossil once the party has room')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.archive',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def archive_elm_talk_before_the_dawn_ends_cleanly(ctx):
    """ElmResearchTalk's first branch jumped more than 255 bytes ahead (the linker warned of a truncated distance; the build now fails on that:
    Makefile -Werror=truncation). Before the dawn has been seen, Elm's usual talk must run to its end without asking for the journal."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    g.wr('wElmsLabSceneID', 2)
    F.teleport(g, *map_ids('ELMS_LAB'), 5, 4, settle=120)
    from qa.tests.test_slice0 import objects_of
    e = objects_of(g, 'SPRITE_ELM')[0]
    px, py = g.rd('wXCoord'), g.rd('wYCoord')
    ex, ey = px + (e['x'] - 64) // 16, py + (e['y'] - 64) // 16
    F.teleport(g, *map_ids('ELMS_LAB'), ex, ey + 1, settle=60)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    g.tick(40)
    mash(g, 900, until=lambda g: g.rd('wScriptRunning') == 0)
    g.tick(60)
    ctx.expect(not flag(g, C['ADVF_ELM_JOURNAL']) and clean(g), 'Elm asked for the journal before the dawn was seen, or the talk did not end')
