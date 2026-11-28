"""Slice 12 of The Awakening of Johto: the Dragon Legacy, the Trial of Breath (rhythm) at the Dragon's Den lake."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import PROVENANCE, flag, counter, new_game, mash
from qa.tests.test_slice2 import at

BREATH_DONE, ADVC_RITE = 68, 10


def give_rising_badge(g):
    g.call('EngineFlagAction', bc=1 << 8, de=C['ENGINE_RISINGBADGE'])      # INJECTED: the badge, as Clair's gym gives it


def offer_and_accept(g):
    g.wr('wCurSFX', 0)             # (the last sound's number lingers after it ends)
    F.teleport(g, *map_ids('DRAGONS_DEN_B1F'), 19, 21, settle=150)
    g.tick(100)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    for _ in range(14):            # the offer's text pages and "Yes": stop as soon as the water's first crest sounds
        g.tick(30)
        if g.rd('wCurSFX') == C['SFX_TALLY']:
            break
        g.press('a', 4, 10)
    g.tick(190 + 30)               # the rest of the water's own pattern


def answer(g, gaps):
    """Press A, then again after each gap (frames between the starts of presses)."""
    for gap in gaps:
        g.press('a', 2, 0)
        g.tick(gap - 2)
    g.press('a', 2, 0)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice12',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def slice12_trial_of_breath(ctx):
    """Plain stone without the Rising Badge; with it, a wrong rhythm is not answered (and may be tried again or left); the water's
    own rhythm (a first beat, then 50, 50 and 90 frames) is answered once, noted and not repeated."""
    g = new_game(ctx)
    at(g, 'DRAGONS_DEN_B1F', (19, 21), 'up', frames=300)
    ctx.expect(not flag(g, BREATH_DONE), 'the trial opened without the Rising Badge')
    give_rising_badge(g)
    offer_and_accept(g)
    answer(g, (70,))                            # too slow (it is judged as soon as the second beat is late)
    g.tick(150)                                 # the failure text, then "Try again?": choose No (a Down is harmless on a text page)
    for _ in range(4):
        g.press('down', 4, 8)
        g.press('a', 4, 30)
    g.tick(60)
    ctx.expect(g.rd('wScriptRunning') == 0, 'declining a second try did not end the script')
    ctx.expect(not flag(g, BREATH_DONE), 'a wrong rhythm passed the trial')
    offer_and_accept(g)
    answer(g, (50, 50, 90))                     # the water's own
    mash(g, 900, until=lambda g: flag(g, BREATH_DONE) and g.rd('wScriptRunning') == 0, button='b')
    g.tick(60)
    ctx.expect(flag(g, BREATH_DONE) and counter(g, ADVC_RITE) == 1 and flag(g, 256 + 49), 'the right rhythm did not pass the trial')
    ctx.expect(g.rd('wCinematicFlags') == 0, 'the trial left a scene on')
    at(g, 'DRAGONS_DEN_B1F', (19, 21), 'up', frames=300)
    ctx.expect(counter(g, ADVC_RITE) == 1, 'the trial ran twice')
