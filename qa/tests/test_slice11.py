"""Slice 11 of The Awakening of Johto: Beneath the Whirl Islands, part 2 (the gap at low tide, the tide cave, the sealed hall)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import PROVENANCE, flag, counter, raise_counter, set_hour, setflag, new_game, mash
from qa.tests.test_slice2 import at

ADVC_SEA = 9
REC_WHIRL, OPENED, DISTURBED, LEFT, LISTENED = 63, 64, 65, 66, 67
CHOICES = {'disturb': (DISTURBED, 'a', 0), 'leave': (LEFT, 'a', 1), 'listen': (LISTENED, 'a', 2)}


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


def go_to_hall(ctx, g):
    """The gap at low tide, the cave's door, the hall: returns once the player stands in the hall."""
    raise_counter(g, ADVC_SEA, 3)
    F.teleport(g, *map_ids('WHIRL_ISLAND_B2F'), 10, 11, settle=150)
    set_hour(g, 6)
    g.tick(120)
    set_facing(g, 'right')
    g.press('a', 4, 30)
    mash(g, 600, until=lambda g: here(g) == map_ids('WHIRL_ISLAND_TIDE_CAVE'), button='b')
    g.tick(100)
    ctx.expect(here(g) == map_ids('WHIRL_ISLAND_TIDE_CAVE'), 'the gap did not open at low tide')
    F.teleport(g, *map_ids('WHIRL_ISLAND_TIDE_CAVE'), 6, 3, settle=100)
    g.tick(80)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    mash(g, 900, until=lambda g: here(g) == map_ids('WHIRL_ISLAND_SEALED_HALL'), button='b')
    g.tick(100)
    ctx.expect(here(g) == map_ids('WHIRL_ISLAND_SEALED_HALL') and flag(g, OPENED), 'the door did not open to the sealed hall')
    ctx.expect(g.rd('wCinematicFlags') == 0, 'the door scene left a scene on')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice11',), backends=('pyboy',), provenance=PROVENANCE, timeout=1500)
def slice11_gap_only_at_low_tide_and_after_the_shadow(ctx):
    """The wall is stone before the shadow was seen and at high tide; at low tide after it, a gap shows and the tide cave opens; its
    glyph record is the sixth and is counted; the cave's exit returns to the landing."""
    g = new_game(ctx)
    F.teleport(g, *map_ids('WHIRL_ISLAND_B2F'), 10, 11, settle=150)
    set_hour(g, 6)
    g.tick(100)
    set_facing(g, 'right')
    g.press('a', 4, 30)
    mash(g, 300, button='b')
    ctx.expect(here(g) == map_ids('WHIRL_ISLAND_B2F'), 'the wall opened before the shadow was seen')
    raise_counter(g, ADVC_SEA, 3)
    set_hour(g, 12)                       # high tide
    set_facing(g, 'right')
    g.press('a', 4, 30)
    mash(g, 300, button='b')
    ctx.expect(here(g) == map_ids('WHIRL_ISLAND_B2F'), 'the wall opened at high tide')
    set_hour(g, 6)                        # low tide
    g.tick(60)
    set_facing(g, 'right')
    g.press('a', 4, 30)
    mash(g, 600, until=lambda g: here(g) == map_ids('WHIRL_ISLAND_TIDE_CAVE'), button='b')
    g.tick(100)
    ctx.expect(here(g) == map_ids('WHIRL_ISLAND_TIDE_CAVE'), 'the gap did not open at low tide')
    # the glyph record (needs the first glyph)
    setflag(g, 15)
    at(g, 'WHIRL_ISLAND_TIDE_CAVE', (3, 4), 'left', frames=900, until=lambda g: flag(g, REC_WHIRL) and g.rd('wScriptRunning') == 0)
    ctx.expect(flag(g, REC_WHIRL) and counter(g, 7) == 1, 'the tide cave record was not read and counted (%d)' % counter(g, 7))
    # leave by the south end
    F.teleport(g, *map_ids('WHIRL_ISLAND_TIDE_CAVE'), 3, 6, settle=100)
    g.tick(60)
    g.press('down', 16, 4)
    g.tick(120)
    ctx.expect(here(g) == map_ids('WHIRL_ISLAND_B2F'), 'the cave\'s exit did not return to the landing')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice11',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def slice11_sealed_hall_choices(ctx):
    """The sealed hall: the door opens once with an earthquake and light; disturb (a Lugia scene, no battle), leave, or listen: each keeps
    its own Field Note, raises the sea to 4, and cannot be redone; leaving by the south returns to the cave."""
    for choice in ('disturb', 'leave', 'listen'):
        g = new_game(ctx)
        go_to_hall(ctx, g)
        flg, btn, down = CHOICES[choice]
        F.teleport(g, *map_ids('WHIRL_ISLAND_SEALED_HALL'), 9, 15, settle=100)
        g.tick(80)
        set_facing(g, 'up')
        g.press('a', 4, 30)
        g.tick(90)
        for _ in range(4):          # the pool's text pages, then the menu
            g.press('a', 4, 30)
            g.tick(40)
        for _ in range(down):
            g.press('down', 4, 12)
        g.press('a', 4, 30)
        mash(g, 1500, until=lambda g, flg=flg: flag(g, flg) and g.rd('wScriptRunning') == 0, button='b')
        g.tick(60)
        ctx.expect(flag(g, flg) and counter(g, ADVC_SEA) == 4, '%s: the choice was not kept (flags %s)' % (choice, [flag(g, f) for f in (DISTURBED, LEFT, LISTENED)]))
        ctx.expect(sum(flag(g, f) for f in (DISTURBED, LEFT, LISTENED)) == 1, '%s: exactly one outcome should be kept' % choice)
        ctx.expect(g.rd('wCinematicFlags') == 0 and g.rd('wBattleMode') == 0, '%s: a scene was left on or a battle started' % choice)
        # it cannot be redone
        set_facing(g, 'up')
        g.press('a', 4, 30)
        mash(g, 300, button='b')
        ctx.expect(sum(flag(g, f) for f in (DISTURBED, LEFT, LISTENED)) == 1, '%s: the choice was redone' % choice)
        # out by the south
        F.teleport(g, *map_ids('WHIRL_ISLAND_SEALED_HALL'), 9, 16, settle=100)
        g.tick(60)
        g.press('down', 16, 4)
        g.tick(120)
        ctx.expect(here(g) == map_ids('WHIRL_ISLAND_TIDE_CAVE'), '%s: the hall\'s exit did not return to the cave' % choice)
