"""The Ecruteak dance theatre (decision D28; docs/local-adventures-plan.md): Morty invites the player to the stage; each Kimono Girl says what she
needs; moving a sister swaps her with whoever stands in the slot; only the one arrangement fits all five; then the dance is performed, and again
whenever a sister is asked, with a figure for each discovery (a figure not shown before is welcomed as new). Played by input; the map, position and
earlier discoveries are placed directly (INJECTED)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, raise_counter, new_game, mash

PROVENANCE = ('New Game by button input; the map, position and earlier discoveries (the Fire Night, the beasts, the vigil, the Tide Run) placed directly '
              '(injected); the invitation, the seating and the performances are played by input')
STAGE = 'DANCE_STAGE'


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


def clean(g):
    return g.rd('wCinematicFlags') == 0 and g.rd('wScriptRunning') == 0 and g.rd('wStateFlags') & 0x80 == 0


def stage(ctx):
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    g._menu = {'m': False}
    g.hook('VerticalMenu', lambda *a: g._menu.__setitem__('m', True))
    F.teleport(g, *map_ids(STAGE), 8, 12, settle=150)
    return g


def sister_x(slot):
    return 4 + 2 * slot


def walk_to(g, x, y):
    """Walk along the clear row y = 12 to column x, then up to row y."""
    for _ in range(40):
        px, py = g.rd('wXCoord'), g.rd('wYCoord')
        if (px, py) == (x, y):
            return
        if py < 12 and px != x:
            d = 'down'
        elif px < x:
            d = 'right'
        elif px > x:
            d = 'left'
        elif py > y:
            d = 'up'
        else:
            d = 'down'
        g.press(d, 15, 10)
    g.tick(20)


def seat(g, slot, choose, frames=1500, until=None):
    """Talk to the sister standing in `slot` (from below) and choose menu option `choose` (1-5), or 0 to cancel with B."""
    walk_to(g, sister_x(slot), 9)                # (walking: a teleport would reload the stage and scatter the sisters again)
    set_facing(g, 'up')
    g._menu['m'] = False
    g.press('a', 4, 30)
    g.tick(40)
    chosen = False
    for i in range(frames // 4):
        g.tick(4)
        running = g.rd('wScriptRunning') != 0
        if g._menu['m']:
            g._menu['m'] = False
            g.tick(20)
            if chosen or choose == 0:                # (a second menu is the held A starting another conversation: cancel it)
                g.press('b', 4, 30)
            else:
                for _ in range(choose - 1):
                    g.press('down', 4, 10)
                g.press('a', 4, 30)
            chosen = True
        elif running and i % 3 == 0:
            g.press('a', 3, 3)
        elif not running and i > 20 and (until is None or until(g)):
            break                                   # (no more A presses once the script has ended: they would start another conversation)
    g.tick(60)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.theatre',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def theatre_morty_invites_and_the_sisters_are_seated(ctx):
    """Morty offers the stage in the theatre (yes goes there); cancelling a seating changes nothing; a wrong arrangement does not start the dance; three
    moves put Naoko, Sayo, Miki, Kuni and Zuki where each is happy and the dance is given once, with a clean end state."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    F.teleport(g, *map_ids('DANCE_THEATRE'), 8, 9, settle=120)
    set_facing(g, 'right')
    g.press('a', 4, 30)
    g.tick(40)
    ok = mash(g, 1500, until=lambda g: here(g) == map_ids(STAGE))
    g.tick(90)
    ctx.expect(ok and here(g) == map_ids(STAGE) and flag(g, C['ADVF_THEATRE_ASKED']), 'Morty should take the player to the stage (%r)' % (here(g),))
    g = stage(ctx)
    # cancelling leaves things as they were
    seat(g, 1, 0)
    ctx.expect(not flag(g, C['ADVF_THEATRE_DONE']) and clean(g), 'cancelling the menu should change nothing')
    # Naoko (slot 1) to the far left: Zuki (slot 0) takes slot 1. Not yet right.
    seat(g, 1, 1)
    ctx.expect(not flag(g, C['ADVF_THEATRE_DONE']) and clean(g), 'one move should not finish the dance')
    # Sayo (slot 4) to slot 1 (Left): whoever is there (Zuki) goes to slot 4
    seat(g, 4, 2)
    ctx.expect(not flag(g, C['ADVF_THEATRE_DONE']) and clean(g), 'two moves should not finish the dance')
    # Kuni (slot 2) to slot 3 (Right): Miki goes to slot 2 (the middle): everyone is happy
    seat(g, 2, 4, frames=6000, until=lambda g: flag(g, C['ADVF_THEATRE_DONE']))
    ctx.expect(flag(g, C['ADVF_THEATRE_DONE']) and flag(g, C['ADVF_NOTE_THEATRE']) and flag(g, C['ADVF_NOTE_THEATRE_SHOW']), 'the third move should seat everyone and give the dance')
    ctx.expect(clean(g), 'the dance left a scene or movement pending')
    # nothing discovered yet: no figure was shown as new
    ctx.expect(not any(flag(g, C[n]) for n in ('ADVF_THEATRE_T_FIRE', 'ADVF_THEATRE_T_BEASTS', 'ADVF_THEATRE_T_HOOH', 'ADVF_THEATRE_T_LUGIA')),
               'with nothing discovered no figure should be marked shown')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.theatre',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def theatre_dance_remembers_what_the_player_has_seen(ctx):
    """Once the dance has been given, asking any sister dances it again; each discovery adds its figure (the Fire Night, the beasts, Ho-Oh, Lugia) and a new
    figure is marked shown only once; the end state is valid each time."""
    g = stage(ctx)
    setflag(g, C['ADVF_THEATRE_DONE'])
    F.teleport(g, *map_ids('DANCE_THEATRE'), 8, 9, settle=60)
    F.teleport(g, *map_ids(STAGE), 8, 12, settle=150)
    # the dance with nothing new to show
    seat(g, 0, 1, frames=3000)
    ctx.expect(clean(g), 'a revisit with nothing new should end cleanly')
    # the Fire Night, then the beasts, Ho-Oh and the Tide Run (Lugia, left alone)
    for fl, shown in (('ADVF_ECHO2_SHAPES', 'ADVF_THEATRE_T_FIRE'), ('ADVF_EMBER_DONE', 'ADVF_THEATRE_T_BEASTS'),
                      ('ADVF_VIGIL_DONE', 'ADVF_THEATRE_T_HOOH'), ('ADVF_RUN_DONE', 'ADVF_THEATRE_T_LUGIA')):
        setflag(g, C[fl])
        if fl == 'ADVF_RUN_DONE':
            setflag(g, C['ADVF_HALL_LEFT'])
        ctx.expect(not flag(g, C[shown]), 'test setup: %s should not be shown yet' % shown)
        seat(g, 0, 1, frames=12000, until=lambda g, shown=shown: flag(g, C[shown]))
        ctx.expect(flag(g, C[shown]) and clean(g), '%s: the new discovery should add its figure and end cleanly' % fl)
    # everything shown once: a last dance changes nothing and ends cleanly
    seat(g, 0, 1, frames=12000)
    ctx.expect(clean(g), 'the full dance should end cleanly')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.theatre',), backends=('pyboy',),
         provenance=PROVENANCE + '; earlier show completion and party injected', timeout=1800)
def theatre_encore_lesson_retries_an_incompatible_choice(ctx):
    g = stage(ctx)
    setflag(g, C['ADVF_THEATRE_DONE'])
    F.give_mon(g, C['POLIWAG'], 5)
    F.teleport(g, *map_ids('DANCE_THEATRE'), 8, 9, settle=60)
    F.teleport(g, *map_ids(STAGE), 4, 9, settle=120)
    lesson = C['ADVF_THEATRE_LESSON_CLAIMED']
    encore = C['ENCORE']

    def offer():
        set_facing(g, 'up')
        g._menu['m'] = False
        g.wr('wPutativeTMHMMove', 0)
        g.press('a', 4, 30)
        if not mash(g, 900, until=lambda g: g._menu['m']):
            return False
        g.tick(30)
        g.press('down', 4, 12)
        g.press('a', 4, 30)
        return mash(g, 900, until=lambda g: g.rd('wPutativeTMHMMove') == encore)

    ctx.expect(offer(), 'a sister should offer Encore after the performance')
    g.tick(100)
    g.press('a', 4, 30)
    mash(g, 900, until=clean, button='b')
    ctx.expect(not flag(g, lesson) and encore not in g.rd_bytes('wPartyMon1Moves', 4),
               'an incompatible Pokémon should leave the lesson pending')
    ctx.expect(offer(), 'the declined lesson should be available again')
    g.tick(100)
    g.press('down', 4, 12)
    mash(g, 1200, until=lambda g: flag(g, lesson) and clean(g))
    ctx.expect(flag(g, lesson) and encore in g.rd_bytes('wPartyMon2Moves', 4), 'Poliwag should learn Encore once')

    # Once taught, talk directly to a sister to replay as before.
    g.wr('wPutativeTMHMMove', 0)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    mash(g, 2400, until=clean)
    ctx.expect(g.rd('wPutativeTMHMMove') == 0 and clean(g), 'the spent lesson should leave the normal replay prompt')
