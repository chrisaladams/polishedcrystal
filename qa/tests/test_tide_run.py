"""Beneath the Whirl Islands, the Tide Run (decision D27; docs/story-arcs-design.md section 8): the sealed hall's pool is a stair down once the hall has been
decided; the Run's tide is set from the clock the first time; each channel carries the player one way in a flood and the other in an ebb, and
shoves them back otherwise; the wheels flip the tide; Chuck's three students are brought off their rocks; Lugia then rises beneath the player and
what it does answers the hall choice (disturbed: a storm; left: still water; listened: the sea parts and the channels become floor for good).
Played by input; the map, position, surfing state and earlier flags are placed directly (INJECTED)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, counter, raise_counter, new_game, mash, set_hour, map_block

PROVENANCE = ('New Game by button input; the map, position, surfing state, clock hour and earlier flags (the hall choice) placed directly (injected); the '
              'pool, the channels, the wheels, the students and Lugia are played by input')
RUN = 'WHIRL_ISLAND_TIDE_RUN'


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


def clean(g):
    return g.rd('wCinematicFlags') == 0 and g.rd('wScriptRunning') == 0 and g.rd('wStateFlags') & 0x80 == 0


def run_game(ctx, choice='ADVF_HALL_DISTURBED', hour=None, flood=None):
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    raise_counter(g, C['ADVC_SEA'], 4)
    setflag(g, C[choice])
    setflag(g, C['ADVF_RUN_INIT'])
    if flood:
        setflag(g, C['ADVF_RUN_FLOOD'])
    if hour is not None:
        set_hour(g, hour)
    return g


def surf_at(g, x, y, d='up'):
    F.teleport(g, *map_ids(RUN), x, y, settle=90)
    g.wr('wPlayerState', 4)                                          # INJECTED: PLAYER_SURF
    set_facing(g, d)


def pos(g):
    return (g.rd('wXCoord'), g.rd('wYCoord'))


def step(g, d):
    g.press(d, 14, 20)
    g.tick(60)
    mash(g, 600, until=lambda g: g.rd('wScriptRunning') == 0)   # the shove has a line of text
    g.tick(60)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.tide_run',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def tide_run_pool_tide_channels_and_wheels(ctx):
    """The pool leads down once decided; the first entry sets the tide from the clock (a flood when rising or high); each channel carries one way and
    shoves back the other; a wheel turns the tide."""
    # the pool, decided: a stair down
    g = run_game(ctx)
    F.teleport(g, *map_ids('WHIRL_ISLAND_SEALED_HALL'), 9, 15, settle=90)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    g.tick(40)
    mash(g, 900, until=lambda g: here(g) == map_ids(RUN))
    g.tick(60)
    ctx.expect(here(g) == map_ids(RUN), 'the decided pool should lead down to the Tide Run (%r)' % (here(g),))
    # the tide from the clock, once
    for hour, want in ((6, False), (9, True), (12, True), (15, False)):
        g = new_game(ctx)
        raise_counter(g, 0, 1)
        raise_counter(g, C['ADVC_SEA'], 4)
        setflag(g, C['ADVF_HALL_LEFT'])
        set_hour(g, hour)
        F.teleport(g, *map_ids(RUN), 12, 28, settle=120)
        ctx.expect(flag(g, C['ADVF_RUN_INIT']) and flag(g, C['ADVF_RUN_FLOOD']) == want, 'hour %d: flood should be %s' % (hour, want))
    # the channels: L1 north in a flood, south in an ebb; L2 the other way about
    cases = (
        ('L1 up, flood', dict(flood=True), (10, 22), 'up', (10, 17)),
        ('L1 up, ebb', dict(flood=False), (10, 22), 'up', (10, 22)),
        ('L1 down, ebb', dict(flood=False), (10, 17), 'down', (10, 22)),
        ('L1 down, flood', dict(flood=True), (10, 17), 'down', (10, 17)),
        ('L2 up, ebb', dict(flood=False), (10, 12), 'up', (10, 7)),
        ('L2 up, flood', dict(flood=True), (10, 12), 'up', (10, 12)),
        ('L2 down, flood', dict(flood=True), (10, 7), 'down', (10, 12)),
        ('L2 down, ebb', dict(flood=False), (10, 7), 'down', (10, 7)),
    )
    g = run_game(ctx)
    for name, kw, start, d, want in cases:
        if kw['flood']:
            setflag(g, C['ADVF_RUN_FLOOD'])
        else:
            g.call('AdventureFlagAction', bc=C['RESET_FLAG'] << 8, de=C['ADVF_RUN_FLOOD'])
        surf_at(g, *start, d)
        step(g, d)
        g.tick(120)
        ctx.expect(pos(g) == want, '%s: expected %r, stood at %r' % (name, want, pos(g)))
        ctx.expect(clean(g), '%s: left a scene or movement pending' % name)
    # a wheel turns the tide
    g = run_game(ctx, flood=False)
    F.teleport(g, *map_ids(RUN), 15, 29, settle=120)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    g.tick(40)
    mash(g, 1500, until=lambda g: flag(g, C['ADVF_RUN_FLOOD']))
    mash(g, 600, until=lambda g: g.rd('wScriptRunning') == 0)
    g.tick(60)
    ctx.expect(flag(g, C['ADVF_RUN_FLOOD']) and flag(g, C['ADVF_NOTE_TIDE_RUN']) and clean(g), 'the wheel should turn an ebb into a flood')


def lugia(ctx, choice):
    g = run_game(ctx, choice)
    setflag(g, C['ADVF_RUN_S1'])
    setflag(g, C['ADVF_RUN_S2'])
    surf_at(g, 9, 6, 'up')
    g.press('a', 4, 30)
    g.tick(40)
    mash(g, 4000, until=lambda g: flag(g, C['ADVF_RUN_DONE']))
    g.tick(120)
    return g


@qa_test(suites=('general', 'regression', 'full'), covers=('story.tide_run',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def tide_run_students_and_lugia_by_the_hall_choice(ctx):
    """The last student off a rock brings Lugia, and what it does answers the hall choice; only the song parts the sea; the end state is valid and
    the weather follows the choice and clears."""
    ids = {}
    for choice in ('ADVF_HALL_DISTURBED', 'ADVF_HALL_LEFT', 'ADVF_HALL_LISTENED'):
        g = run_game(ctx, choice)
        F.teleport(g, *map_ids(RUN), 12, 28, settle=150)
        ids[choice] = g.rd('wCurWeather')
        g = lugia(ctx, choice)
        ctx.expect(flag(g, C['ADVF_RUN_S3']) and flag(g, C['ADVF_RUN_DONE']) and flag(g, C['ADVF_NOTE_LUGIA_PASSES']) and flag(g, C['ADVF_NOTE_STUDENTS']), '%s: the last student should bring Lugia' % choice)
        ctx.expect(counter(g, C['ADVC_SEA']) == 5 and clean(g), '%s: the sea counter and a clean end state' % choice)
        parted = flag(g, C['ADVF_RUN_PARTED'])
        ctx.expect(parted == (choice == 'ADVF_HALL_LISTENED'), '%s: only the song should part the sea (parted %s)' % (choice, parted))
        if parted:
            ctx.expect(map_block(g, 10, 8) == 0x09 and map_block(g, 10, 18) == 0x09, 'the channels should have become floor')
        ctx.expect(g.rd('wCurWeather') == 0, '%s: the weather should be clear after Lugia (%d)' % (choice, g.rd('wCurWeather')))
    ctx.note('ambient weather before Lugia, by choice (disturbed, left, listened): %r' % (ids,))
    ctx.expect(ids['ADVF_HALL_DISTURBED'] != ids['ADVF_HALL_LEFT'] and ids['ADVF_HALL_LEFT'] == ids['ADVF_HALL_LISTENED'] and ids['ADVF_HALL_LEFT'] != 0,
               'the storm should depend on the choice: thunder if disturbed, rain otherwise')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.tide_run',), backends=('pyboy',),
         provenance=PROVENANCE + '; earlier Tide Run completion and Bag capacity injected', timeout=1800)
def tide_run_gauge_treasure_is_retryable(ctx):
    g = run_game(ctx, 'ADVF_HALL_LEFT')
    claim = C['ADVF_TIDE_CACHE_CLAIMED']

    def gauge():
        surf_at(g, 8, 6)
        g.press('a', 4, 30)
        mash(g, 1100, until=clean)

    gauge()
    ctx.expect(not flag(g, claim), 'the gauge revealed treasure before the Tide Run')
    setflag(g, C['ADVF_RUN_DONE'])
    F.fill_item_pocket(g)
    gauge()
    ctx.expect(not flag(g, claim), 'the full Bag consumed the treasure claim')
    F.fill_item_pocket(g, slots_available=1)
    gauge()
    gauge()
    count = sum(g.rd('wItems', 2 * i + 1) for i in range(g.rd('wNumItems'))
                if g.rd('wItems', 2 * i) == C['DAMP_ROCK'])
    ctx.expect(flag(g, claim) and count == 1 and clean(g), 'the gauge should award one Damp Rock on retry')
