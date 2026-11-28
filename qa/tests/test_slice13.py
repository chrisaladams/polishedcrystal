"""Slice 13 of The Awakening of Johto: the Quiet Water (Suicune, Eusine's page) at the Lake of Rage."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import PROVENANCE, flag, counter, set_hour, setflag, new_game, mash
from qa.tests.test_slice2 import at

PAGE, DONE, ADVC_QUIET = 69, 70, 11
QUIET_TICKS = 700


def begin(g, hour=6):
    F.teleport(g, *map_ids('LAKE_OF_RAGE'), 24, 27, settle=150)
    set_hour(g, hour)
    g.tick(100)
    set_facing(g, 'up')
    g.press('a', 4, 30)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice13',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def slice13_page_follows_a_suicune_sighting(ctx):
    """A Suicune sighting also brings Eusine's page (forwarded by Elm) into the Field Notes."""
    from qa.tests.test_slice4 import place, arrive, wait_scene, SAW, SUICUNE
    g = new_game(ctx)
    arrive(g, 'ROUTE_36', 12)
    place(g, SUICUNE, *map_ids('ROUTE_36'))
    set_hour(g, 6)
    wait_scene(g, lambda g: flag(g, SAW[SUICUNE]) and g.rd('wScriptRunning') == 0)
    g.tick(60)
    ctx.expect(flag(g, PAGE) and flag(g, 256 + 50), 'the sighting did not bring Eusine\'s page')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice13',), backends=('pyboy',), provenance=PROVENANCE, timeout=1200)
def slice13_the_water_clears_only_for_those_who_wait(ctx):
    """Plain shore without the page; not at the wrong hour; at dawn with the page, moving breaks it (and is offered again); standing still
    ten seconds clears the water once, with a note, no battle and no scene left on."""
    g = new_game(ctx)
    at(g, 'LAKE_OF_RAGE', (24, 27), 'up', hour=6, frames=300)
    ctx.expect(not flag(g, DONE), 'the water cleared without the page')
    setflag(g, PAGE)
    at(g, 'LAKE_OF_RAGE', (24, 27), 'up', hour=13, frames=300)
    ctx.expect(not flag(g, DONE), 'the water cleared in the day')
    # the waiting routine, watched by a hook on its entry
    starts = []
    bank, addr = g.sym['QuietWait']
    g.pb.hook_register(bank, addr, lambda ctx_: starts.append(g.frame), None)
    begin(g)
    for _ in range(14):                     # the offer's pages and "Yes", until the waiting begins
        g.tick(30)
        if starts:
            break
        g.press('a', 4, 10)
    ctx.expect(len(starts) == 1, 'the waiting did not begin after accepting')
    g.tick(100)
    g.press('left', 4, 4)                   # moves: the water ripples and closes
    g.tick(60)
    ctx.expect(not flag(g, DONE), 'moving did not break the waiting')
    for _ in range(14):                     # the "moved" text, then "Try again?" (default Yes)
        g.tick(30)
        if len(starts) == 2:
            break
        g.press('a', 4, 10)
    ctx.expect(len(starts) == 2, 'the retry did not start')
    g.tick(QUIET_TICKS)                     # standing still: touching nothing
    mash(g, 900, until=lambda g: flag(g, DONE) and g.rd('wScriptRunning') == 0, button='b')
    g.tick(60)
    ctx.expect(flag(g, DONE) and counter(g, ADVC_QUIET) == 1 and flag(g, 256 + 51) and flag(g, 256 + 52), 'standing still did not clear the water')
    ctx.expect(g.rd('wBattleMode') == 0 and g.rd('wCinematicFlags') == 0, 'the water scene started a battle or left a scene on')
