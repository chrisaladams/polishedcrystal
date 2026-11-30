"""The National Park cartographer (decision D28; docs/local-adventures-plan.md): the cartographer asks the player to check three places on his map;
each shows what is really there (a Slowpoke, a Snubbull, a Pidgey); a place is plain before he has asked; when all three are checked he redraws his
map; afterwards he talks about it. Played by input; the map and position are placed directly (INJECTED)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, raise_counter, new_game, mash

PROVENANCE = 'New Game by button input; the map and position placed directly (injected); the cartographer and the three places are played by input'
PARK = 'NATIONAL_PARK'
PLACES = (((14, 46), 'up', 'ADVF_PARK_1'), ((29, 38), 'right', 'ADVF_PARK_2'), ((25, 6), 'right', 'ADVF_PARK_3'))   # (where to stand, which way to face, flag)


def clean(g):
    return g.rd('wCinematicFlags') == 0 and g.rd('wScriptRunning') == 0 and g.rd('wStateFlags') & 0x80 == 0


def talk(g, stand, d, until=lambda g: True, frames=2400):
    F.teleport(g, *map_ids(PARK), *stand, settle=60)
    set_facing(g, d)
    g.press('a', 4, 30)
    g.tick(40)
    for i in range(frames // 4):
        g.tick(4)
        running = g.rd('wScriptRunning') != 0
        if running and i % 3 == 0:
            g.press('a', 3, 3)
        elif not running and i > 20 and until(g):
            break
    g.tick(60)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.park',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def park_cartographer_three_places_and_the_redrawn_map(ctx):
    """A place is plain before the cartographer has asked; he asks; each of the three places sets its flag; he waits until all three are checked and then
    redraws his map (once), with a clean end state."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    F.teleport(g, *map_ids('NEW_BARK_TOWN'), 6, 8, settle=60)
    # a place before he has asked: plain
    stand, d, fl = PLACES[0]
    talk(g, stand, d, frames=600)
    ctx.expect(not flag(g, C[fl]) and clean(g), 'a place should be plain before the cartographer has asked')
    # he asks
    talk(g, (16, 44), 'up', until=lambda g: flag(g, C['ADVF_NOTE_PARK']))
    ctx.expect(flag(g, C['ADVF_NOTE_PARK']) and clean(g), 'the cartographer should ask for the places to be checked')
    # too early to be redrawn
    talk(g, (16, 44), 'up', frames=900)
    ctx.expect(not flag(g, C['ADVF_PARK_DONE']), 'he should wait until all three are checked')
    for stand, d, fl in PLACES:
        talk(g, stand, d, until=lambda g, fl=fl: flag(g, C[fl]))
        ctx.expect(flag(g, C[fl]) and clean(g), '%s should be checked' % fl)
    talk(g, (16, 44), 'up', until=lambda g: flag(g, C['ADVF_PARK_DONE']), frames=4000)
    ctx.expect(flag(g, C['ADVF_PARK_DONE']) and clean(g), 'with all three checked he should redraw his map')
    talk(g, (16, 44), 'up', frames=900)
    ctx.expect(flag(g, C['ADVF_PARK_DONE']) and clean(g), 'afterwards he should only talk about it')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.park',), backends=('pyboy',),
         provenance=PROVENANCE + '; earlier map completion, Master Ball and Smoke Ball injected', timeout=1800)
def park_north_meadow_has_one_heracross(ctx):
    g = new_game(ctx)
    caught = C['ADVF_PARK_HERACROSS_CAUGHT']
    seen_menu = {'battle': False}
    g.hook('BattleMenu', lambda _: seen_menu.__setitem__('battle', True))
    stand, direction, _ = PLACES[-1]
    talk(g, stand, direction, frames=800)
    ctx.expect(not seen_menu['battle'] and not flag(g, caught), 'the meadow must wait for the corrected map')
    setflag(g, C['ADVF_PARK_DONE'])
    F.teleport(g, *map_ids(PARK), *stand, settle=90)
    set_facing(g, direction)
    # Exercise the visit reset after a successful escape without depending on
    # a low-level lead winning the ordinary run-away roll on the first try.
    g.wr('wPartyMon1Item', C['SMOKE_BALL'])
    g.wr('wCurItem', C['MASTER_BALL'])
    g.wr('wItemQuantityChangeBuffer', 1)
    g.call('ReceiveItem', hl=g.sym['wNumItems'][1])
    ctx.expect(g.rd_bytes('wNumBalls', 3) == bytes((1, C['MASTER_BALL'], 1)), 'the fixture should start with one Ball')

    def check_roots():
        seen_menu['battle'] = False
        g.press('a', 4, 30)
        return mash(g, 2000, until=lambda g: seen_menu['battle'])

    ctx.expect(check_roots(), 'investigating the marked roots should start the battle')
    species, level = g.rd('wEnemyMonSpecies'), g.rd('wEnemyMonLevel')
    ctx.expect((species, level) == (C['HERACROSS'], 12), f'the meadow should have a level 12 Heracross, got {species} at {level}')
    g.tick(75)
    g.press('down', 4, 20)
    g.press('right', 4, 20)
    g.press('a', 4, 30)
    ctx.expect(mash(g, 2500, until=lambda g: not g.rd('wBattleMode') and clean(g), button='b') and not flag(g, caught),
               'fleeing should leave the Heracross unclaimed')
    ctx.expect(not check_roots(), 'the Heracross should stay hidden until the next visit')
    mash(g, 300, until=clean, button='b')
    F.teleport(g, *map_ids('ROUTE_35_NATIONAL_PARK_GATE'), 4, 3, settle=90)
    F.teleport(g, *map_ids(PARK), *stand, settle=90)
    ctx.expect(F.where(g) == (*map_ids(PARK), *stand) and not g.rd('wEventFlags') & 1,
               're-entering the Park should reset the visit flag')
    set_facing(g, direction)
    ctx.expect(check_roots(), 'returning after fleeing should allow a new encounter')
    g.tick(75)
    g.press('down', 4, 20)
    g.press('a', 4, 75)
    for _ in range(2):  # Items, Medicine, Balls
        g.press('right', 4, 40)
    mash(g, 3000, until=lambda g: flag(g, caught) and clean(g))
    ctx.expect(flag(g, caught) and g.rd('wPartyMon2Species') == C['HERACROSS'], 'the Park encounter should use normal capture rules')
    seen_menu['battle'] = False
    F.teleport(g, *map_ids('ROUTE_35_NATIONAL_PARK_GATE'), 4, 3, settle=90)
    talk(g, stand, direction, frames=900)
    ctx.expect(not seen_menu['battle'] and flag(g, caught), 'the same Heracross should not reappear after capture')
